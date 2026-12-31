"""The background worker. No jobs yet: it stays alive so the compose stack is complete."""

import logging
import signal
import threading

from app.infrastructure.logging import configure_logging

log = logging.getLogger("worker")


def main() -> None:
    configure_logging()
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    log.info("worker started")
    while not stop.wait(60):
        log.info("worker alive")
    log.info("worker stopped")


if __name__ == "__main__":
    main()
