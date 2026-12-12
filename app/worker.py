"""Run the durable task worker as a separate, restartable process.

Start with: python -m app.worker
Use --once for a single poll (useful for health checks and tests).
"""
from __future__ import annotations

import argparse
import logging
import signal
import socket
import threading
import time
from typing import Any

from app.core.jobs import JobStore, Worker
from app.core.orchestrator import orchestrator
from app.core.config import settings
from app.models.schemas import PlanRequest

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("ai_factory.worker")


def build_blueprint(payload: dict[str, Any]) -> dict[str, Any]:
    request = PlanRequest.model_validate(payload)
    return orchestrator.build_blueprint(request).model_dump(mode="json")


def create_worker() -> Worker:
    return Worker(
        JobStore(settings.database_path),
        {"factory.blueprint": build_blueprint},
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Software Factory background worker")
    parser.add_argument("--once", action="store_true", help="Process at most one job and exit")
    parser.add_argument("--poll-seconds", type=float, default=2.0)
    args = parser.parse_args()
    worker_id = f"{socket.gethostname()}-{__import__('os').getpid()}"
    runner = create_worker()

    if args.once:
        processed = runner.run_once(worker_id)
        logger.info("Single poll finished; processed=%s", processed)
        return

    stop = threading.Event()

    def request_stop(signum: int, frame: Any) -> None:
        logger.info("Received signal %s; stopping after current job", signum)
        stop.set()

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    logger.info("Worker %s started; polling every %.1f seconds", worker_id, args.poll_seconds)
    while not stop.is_set():
        try:
            processed = runner.run_once(worker_id)
            if not processed:
                stop.wait(max(0.2, args.poll_seconds))
        except Exception:
            logger.exception("Worker loop error; will retry after a short delay")
            stop.wait(max(1.0, args.poll_seconds))


if __name__ == "__main__":
    main()
