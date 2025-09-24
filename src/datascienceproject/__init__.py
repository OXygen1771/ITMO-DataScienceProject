import logging
import logging.handlers
import os
from queue import Queue


log_queue: Queue = Queue(-1)  # no limit on size

# Create log paths if they do not exist
script_path: str = os.path.dirname(os.path.abspath(__file__))
log_dir_path: str = os.path.join(script_path, "..", "..", "logs")
if not os.path.exists(log_dir_path):
    os.makedirs(log_dir_path)
log_file_path = os.path.join(log_dir_path, "app.log")

# Set up handlers and formatters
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
# Sends a LogRecord to the log_queue, not blocking execution
queue_handler: logging.handlers.QueueHandler = logging.handlers.QueueHandler(log_queue)


# Configure logger and add handlers
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)
logger.addHandler(queue_handler)


def launch() -> None:
    """Launches the project application."""

    queue_listener.start()  # Start the listener right away

    # Import the main function only after setting up the loggers
    from .main import main

    main()

    queue_listener.stop()  # Stop listener to catch all not yet processed messages
