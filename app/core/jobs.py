"""Durable SQLite-backed task queue and bounded worker runner.

Handlers are explicitly registered by the application. Job payloads are data only;
the worker never evaluates code or executes shell commands from a job.
"""
from __future__ import annotations

import json
import sqlite3
import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _after(seconds: int) -> str:
    return (datetime.now(UTC) + timedelta(seconds=seconds)).isoformat()


@dataclass(frozen=True)
class Job:
    id: str
    task_type: str
    payload: dict[str, Any]
    status: str
    attempts: int
    max_attempts: int
    created_at: str
    updated_at: str
    worker_id: str | None = None
    lease_expires_at: str | None = None
    result: dict[str, Any] | None = None
    last_error: str | None = None


class JobStore:
    """SQLite source of truth for jobs; safe to reopen across process restarts."""

    def __init__(self, database_path: str | None = None) -> None:
        self.database_path = Path(database_path or "data/projects.db")
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    task_type TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    status TEXT NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    max_attempts INTEGER NOT NULL DEFAULT 3,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    worker_id TEXT,
                    lease_expires_at TEXT,
                    result TEXT,
                    last_error TEXT,
                    idempotency_key TEXT UNIQUE
                )"""
            )
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(jobs)").fetchall()}
            if "idempotency_key" not in columns:
                connection.execute("ALTER TABLE jobs ADD COLUMN idempotency_key TEXT")
            connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_jobs_idempotency "
                "ON jobs(idempotency_key) WHERE idempotency_key IS NOT NULL"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_jobs_status_created ON jobs(status, created_at)"
            )
            connection.execute(
                """CREATE TABLE IF NOT EXISTS workers (
                    worker_id TEXT PRIMARY KEY,
                    last_seen_at TEXT NOT NULL,
                    current_job_id TEXT,
                    status TEXT NOT NULL
                )"""
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    @staticmethod
    def _to_job(row: sqlite3.Row) -> Job:
        return Job(
            id=row["id"],
            task_type=row["task_type"],
            payload=json.loads(row["payload"]),
            status=row["status"],
            attempts=row["attempts"],
            max_attempts=row["max_attempts"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            worker_id=row["worker_id"],
            lease_expires_at=row["lease_expires_at"],
            result=json.loads(row["result"]) if row["result"] else None,
            last_error=row["last_error"],
        )

    def enqueue(
        self, task_type: str, payload: dict[str, Any], max_attempts: int = 3,
        idempotency_key: str | None = None,
    ) -> Job:
        if not task_type.strip():
            raise ValueError("task_type must not be empty")
        if not 1 <= max_attempts <= 20:
            raise ValueError("max_attempts must be between 1 and 20")
        import uuid

        idempotency_key = idempotency_key.strip() if idempotency_key else None
        idempotency_key = idempotency_key or None
        now = _now()
        job_id = str(uuid.uuid4())
        with self._connect() as connection:
            connection.execute(
                """INSERT OR IGNORE INTO jobs
                (id, task_type, payload, status, max_attempts, created_at, updated_at,
                 idempotency_key)
                VALUES (?, ?, ?, 'queued', ?, ?, ?, ?)""",
                (job_id, task_type, json.dumps(payload), max_attempts, now, now, idempotency_key),
            )
            if idempotency_key:
                existing = connection.execute(
                    "SELECT id FROM jobs WHERE idempotency_key = ?", (idempotency_key,)
                ).fetchone()
                if existing is not None:
                    job_id = existing["id"]
        return self.get(job_id)

    def get(self, job_id: str) -> Job:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if row is None:
            raise KeyError(job_id)
        return self._to_job(row)

    def list(self, limit: int = 100) -> list[Job]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (max(1, min(limit, 500)),)
            ).fetchall()
        return [self._to_job(row) for row in rows]

    def heartbeat_worker(
        self, worker_id: str, current_job_id: str | None = None, status: str = "idle"
    ) -> None:
        with self._connect() as connection:
            connection.execute(
                """INSERT INTO workers (worker_id, last_seen_at, current_job_id, status)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(worker_id) DO UPDATE SET
                last_seen_at = excluded.last_seen_at,
                current_job_id = excluded.current_job_id,
                status = excluded.status""",
                (worker_id, _now(), current_job_id, status),
            )

    def runtime_status(self) -> dict[str, Any]:
        now = datetime.now(UTC)
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT status, COUNT(*) AS total FROM jobs GROUP BY status"
            ).fetchall()
            workers = connection.execute(
                "SELECT worker_id, last_seen_at, current_job_id, status FROM workers "
                "ORDER BY last_seen_at DESC"
            ).fetchall()
        counts = {row["status"]: row["total"] for row in rows}
        worker_data = []
        for row in workers:
            last_seen = datetime.fromisoformat(row["last_seen_at"])
            online = (now - last_seen).total_seconds() <= 30
            worker_data.append({
                "worker_id": row["worker_id"],
                "status": row["status"] if online else "offline",
                "online": online,
                "last_seen_at": row["last_seen_at"],
                "current_job_id": row["current_job_id"],
            })
        return {
            "queue": {
                "queued": counts.get("queued", 0),
                "running": counts.get("running", 0),
                "paused": counts.get("paused", 0),
                "completed": counts.get("completed", 0),
                "failed": counts.get("failed", 0),
                "cancelled": counts.get("cancelled", 0),
            },
            "workers": worker_data,
        }

    def claim(self, worker_id: str, lease_seconds: int = 60) -> Job | None:
        if not worker_id.strip():
            raise ValueError("worker_id must not be empty")
        now = _now()
        lease_until = _after(max(5, lease_seconds))
        with self._connect() as connection:
            connection.execute("BEGIN IMMEDIATE")
            expired = connection.execute(
                "SELECT id, attempts, max_attempts FROM jobs "
                "WHERE status = 'running' AND lease_expires_at < ?",
                (now,),
            ).fetchall()
            for row in expired:
                next_status = "queued" if row["attempts"] < row["max_attempts"] else "failed"
                connection.execute(
                    """UPDATE jobs SET status = ?, worker_id = NULL, lease_expires_at = NULL,
                    last_error = 'Worker lease expired', updated_at = ? WHERE id = ?""",
                    (next_status, now, row["id"]),
                )
            row = connection.execute(
                "SELECT id FROM jobs WHERE status = 'queued' ORDER BY created_at LIMIT 1"
            ).fetchone()
            if row is None:
                connection.commit()
                return None
            connection.execute(
                """UPDATE jobs SET status = 'running', worker_id = ?, attempts = attempts + 1,
                lease_expires_at = ?, updated_at = ? WHERE id = ? AND status = 'queued'""",
                (worker_id, lease_until, now, row["id"]),
            )
            connection.commit()
        return self.get(row["id"])

    def pause(self, job_id: str) -> Job:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE jobs SET status = 'paused', updated_at = ? WHERE id = ? AND status = 'queued'",
                (_now(), job_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Only queued jobs can be paused")
        return self.get(job_id)

    def resume(self, job_id: str) -> Job:
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE jobs SET status = 'queued', updated_at = ? WHERE id = ? AND status = 'paused'",
                (_now(), job_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Only paused jobs can be resumed")
        return self.get(job_id)

    def cancel(self, job_id: str) -> Job:
        with self._connect() as connection:
            cursor = connection.execute(
                """UPDATE jobs SET status = 'cancelled', worker_id = NULL,
                lease_expires_at = NULL, updated_at = ?
                WHERE id = ? AND status IN ('queued', 'paused', 'running')""",
                (_now(), job_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Job cannot be cancelled in its current state")
        return self.get(job_id)

    def heartbeat(self, job_id: str, worker_id: str, lease_seconds: int = 60) -> Job:
        with self._connect() as connection:
            cursor = connection.execute(
                """UPDATE jobs SET lease_expires_at = ?, updated_at = ?
                WHERE id = ? AND status = 'running' AND worker_id = ?""",
                (_after(max(5, lease_seconds)), _now(), job_id, worker_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Job is not leased by this worker")
        return self.get(job_id)

    def complete(self, job_id: str, result: dict[str, Any], worker_id: str) -> Job:
        with self._connect() as connection:
            cursor = connection.execute(
                """UPDATE jobs SET status = 'completed', result = ?, worker_id = NULL,
                lease_expires_at = NULL, updated_at = ?
                WHERE id = ? AND status = 'running' AND worker_id = ?""",
                (json.dumps(result), _now(), job_id, worker_id),
            )
            if cursor.rowcount != 1:
                raise ValueError("Job is not leased by this worker")
        return self.get(job_id)

    def fail(
        self, job_id: str, error: str, worker_id: str, retry: bool = True
    ) -> Job:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT attempts, max_attempts FROM jobs "
                "WHERE id = ? AND status = 'running' AND worker_id = ?",
                (job_id, worker_id),
            ).fetchone()
            if row is None:
                raise ValueError("Job is not leased by this worker")
            status = "queued" if retry and row["attempts"] < row["max_attempts"] else "failed"
            connection.execute(
                """UPDATE jobs SET status = ?, last_error = ?, worker_id = NULL,
                lease_expires_at = NULL, updated_at = ? WHERE id = ?""",
                (status, error[:4000], _now(), job_id),
            )
        return self.get(job_id)


Handler = Callable[[dict[str, Any]], dict[str, Any]]


class Worker:
    """Executes only application-registered handlers, one bounded job per call."""

    def __init__(
        self, store: JobStore, handlers: dict[str, Handler], lease_seconds: int = 60
    ) -> None:
        self.store = store
        self.handlers = dict(handlers)
        self.lease_seconds = max(5, lease_seconds)

    def run_once(self, worker_id: str) -> bool:
        job = self.store.claim(worker_id, lease_seconds=self.lease_seconds)
        if job is None:
            self.store.heartbeat_worker(worker_id, status="idle")
            return False
        self.store.heartbeat_worker(worker_id, current_job_id=job.id, status="busy")
        handler = self.handlers.get(job.task_type)
        if handler is None:
            self.store.fail(
                job.id, f"No handler registered for task type: {job.task_type}",
                worker_id, retry=False,
            )
            self.store.heartbeat_worker(worker_id, status="idle")
            return True

        heartbeat_stop = threading.Event()

        def keep_lease_alive() -> None:
            interval = max(1.0, self.lease_seconds / 3)
            while not heartbeat_stop.wait(interval):
                try:
                    self.store.heartbeat(job.id, worker_id, self.lease_seconds)
                    self.store.heartbeat_worker(worker_id, current_job_id=job.id, status="busy")
                except ValueError:
                    return

        heartbeat_thread = threading.Thread(
            target=keep_lease_alive, name=f"job-heartbeat-{job.id[:8]}", daemon=True
        )
        heartbeat_thread.start()
        try:
            result = handler(job.payload)
            if not isinstance(result, dict):
                raise TypeError("Job handlers must return a dictionary result")
            heartbeat_stop.set()
            heartbeat_thread.join(timeout=2)
            self.store.complete(job.id, result, worker_id)
            self.store.heartbeat_worker(worker_id, status="idle")
        except Exception as exc:  # noqa: BLE001 - isolate handler failures from the worker loop
            heartbeat_stop.set()
            heartbeat_thread.join(timeout=2)
            try:
                self.store.fail(job.id, f"{type(exc).__name__}: {exc}", worker_id)
                self.store.heartbeat_worker(worker_id, status="idle")
            except ValueError:
                # Lease was cancelled or reclaimed; never overwrite the new owner/state.
                pass
        return True
