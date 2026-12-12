"""Restart supervisor for the dedicated background worker process.

Run with: python -m app.supervisor
The supervisor restarts a crashed worker with bounded exponential backoff.
For production 24/7 operation, run the supervisor under systemd, Windows Service,
or a managed process platform so the supervisor itself is restarted after host reboot.
"""
from __future__ import annotations

import logging
import signal
import subprocess
import sys
import threading
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger("ai_factory.supervisor")


def main() -> None:
    stop = threading.Event()
    child: subprocess.Popen[bytes] | None = None

    def request_stop(signum: int, frame: object) -> None:
        logger.info("Received signal %s; stopping worker", signum)
        stop.set()
        if child is not None and child.poll() is None:
            child.terminate()

    signal.signal(signal.SIGINT, request_stop)
    signal.signal(signal.SIGTERM, request_stop)
    restart_delay = 1.0
    logger.info("Worker supervisor started")

    while not stop.is_set():
        child = subprocess.Popen(
            [sys.executable, "-m", "app.worker"],
            close_fds=True,
        )
        exit_code = child.wait()
        if stop.is_set():
            break
        logger.error("Worker exited with code %s; restarting in %.1f seconds", exit_code, restart_delay)
        stop.wait(restart_delay)
        restart_delay = min(restart_delay * 2, 60.0)

    if child is not None and child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=10)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
    logger.info("Worker supervisor stopped")


if __name__ == "__main__":
    main()
