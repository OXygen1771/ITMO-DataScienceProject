import logging

logger = logging.getLogger(__name__)


def main() -> None:
    """
    Main function to launch the application
    """

    logger.info("Welcome to DBApp! Starting...")

    from .app import DBApp

    app: DBApp = DBApp()
    app.run()

    logger.debug("Now, stopping...")
