import logging
import logging.handlers
import os
from queue import Queue

from .app import DBApp

log_queue: Queue = Queue(-1)  # no limit on size

script_path: str = os.path.dirname(os.path.abspath(__file__))
log_file_path: str = os.path.join(script_path, "logs", "app.log")
file_handler: logging.handlers.RotatingFileHandler = (
    logging.handlers.RotatingFileHandler(
        filename=log_file_path,
        maxBytes=5242880,  # 5 MB limit
        backupCount=5,
        mode="w",
        encoding="utf-8",
    )
)

formatter: logging.Formatter = logging.Formatter(
    fmt="%(asctime)s %(levelname)s | %(funcName)s - %(thread)d | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# Listens to the log_queue and sends to file_handler in a separate thread
queue_listener: logging.handlers.QueueListener = logging.handlers.QueueListener(
    log_queue, file_handler
)
queue_listener.start()  # Start the listener right away

# Sends a LogRecord to the log_queue, not blocking execution
queue_handler: logging.handlers.QueueHandler = logging.handlers.QueueHandler(log_queue)


# Configure logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)
logger.addHandler(queue_handler)


def main() -> None:
    logger.info("Welcome to DBApp! Starting...")

    app: DBApp = DBApp()
    app.run()

    logger.debug("Now, stopping...")
    # Stop listening to ensure all buffered logs are processed
    queue_listener.stop()


if __name__ == "__main__":
    main()
