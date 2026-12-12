from app.core.jobs import JobStore


def test_job_queue_persists_and_claims_once(tmp_path) -> None:
    path = tmp_path / "jobs.db"
    store = JobStore(str(path))
    created = store.enqueue("demo.echo", {"message": "hello"})

    claimed = store.claim("worker-a")
    assert claimed is not None
    assert claimed.id == created.id
    assert claimed.status == "running"
    assert claimed.attempts == 1
    assert store.claim("worker-b") is None

    reopened = JobStore(str(path))
    assert reopened.get(created.id).status == "running"


def test_failed_job_retries_then_becomes_failed(tmp_path) -> None:
    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("demo.echo", {}, max_attempts=2)

    first = store.claim("worker-a")
    assert first is not None
    retried = store.fail(first.id, "temporary error", worker_id="worker-a")
    assert retried.status == "queued"
    assert retried.attempts == 1

    second = store.claim("worker-b")
    assert second is not None
    failed = store.fail(second.id, "permanent error", worker_id="worker-b")
    assert failed.status == "failed"
    assert failed.attempts == 2
    assert failed.last_error == "permanent error"


def test_worker_runs_only_registered_handlers(tmp_path) -> None:
    from app.core.jobs import Worker

    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("demo.echo", {"value": 7})
    worker = Worker(store, {"demo.echo": lambda payload: {"result": payload["value"] * 2}})

    assert worker.run_once("worker-test") is True
    job = store.list()[0]
    assert job.status == "completed"
    assert job.result == {"result": 14}


def test_unknown_handler_is_failed_without_executing_arbitrary_code(tmp_path) -> None:
    from app.core.jobs import Worker

    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("system.shell", {"command": "echo unsafe"})
    worker = Worker(store, {})

    assert worker.run_once("worker-test") is True
    job = store.list()[0]
    assert job.status == "failed"
    assert "No handler registered" in (job.last_error or "")
    runtime = store.runtime_status()
    assert runtime["workers"][0]["status"] == "idle"
    assert runtime["workers"][0]["current_job_id"] is None


def test_jobs_can_be_paused_resumed_and_cancelled(tmp_path) -> None:
    store = JobStore(str(tmp_path / "jobs.db"))
    paused = store.enqueue("demo.echo", {"v": 1})
    paused = store.pause(paused.id)
    assert paused.status == "paused"
    assert store.claim("worker-a") is None

    resumed = store.resume(paused.id)
    assert resumed.status == "queued"
    claimed = store.claim("worker-a")
    assert claimed is not None

    cancelled = store.cancel(claimed.id)
    assert cancelled.status == "cancelled"
    assert store.get(claimed.id).worker_id is None


def test_running_job_can_refresh_lease(tmp_path) -> None:
    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("demo.echo", {})
    claimed = store.claim("worker-a", lease_seconds=5)
    assert claimed is not None
    refreshed = store.heartbeat(claimed.id, "worker-a", lease_seconds=30)
    assert refreshed.lease_expires_at is not None
    assert refreshed.status == "running"


def test_idempotency_key_prevents_duplicate_jobs(tmp_path) -> None:
    store = JobStore(str(tmp_path / "jobs.db"))
    first = store.enqueue("demo.echo", {"v": 1}, idempotency_key="order-123")
    second = store.enqueue("demo.echo", {"v": 1}, idempotency_key="order-123")
    assert first.id == second.id
    assert len(store.list()) == 1


def test_long_running_handler_keeps_its_lease_alive(tmp_path) -> None:
    import time

    from app.core.jobs import Worker

    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("demo.slow", {})
    worker = Worker(store, {"demo.slow": lambda payload: (time.sleep(6), {"ok": True})[1]}, lease_seconds=5)

    assert worker.run_once("worker-heartbeat") is True
    job = store.list()[0]
    assert job.status == "completed"
    assert job.result == {"ok": True}


def test_worker_registry_reports_online_and_job_queue_counts(tmp_path) -> None:
    store = JobStore(str(tmp_path / "jobs.db"))
    store.enqueue("demo.echo", {})
    store.heartbeat_worker("worker-online", status="idle")
    status = store.runtime_status()
    assert status["queue"]["queued"] == 1
    assert status["queue"]["running"] == 0
    assert status["workers"][0]["worker_id"] == "worker-online"
    assert status["workers"][0]["status"] == "idle"
