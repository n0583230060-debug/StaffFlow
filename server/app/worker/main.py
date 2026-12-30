"""The background worker. No jobs yet: it stays alive so the compose stack is complete."""

import logging
import signal
import threading

log = logging.getLogger("worker")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    log.info("worker started")
    while not stop.wait(60):
        log.info("worker alive")
    log.info("worker stopped")


if __name__ == "__main__":
    main()
