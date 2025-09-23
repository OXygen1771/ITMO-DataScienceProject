import asyncio
import logging
import os
from subprocess import DETACHED_PROCESS, CREATE_NEW_PROCESS_GROUP, CREATE_NO_WINDOW

from dotenv import load_dotenv

logger = logging.getLogger(__name__)


class PGCTLController:
    """A controller class for a local Postgres database."""

    def __init__(self) -> None:
        """Initialize a local Postgres controller"""

        self.running = False

        load_dotenv()
        self.__PG_CTL_PATH = os.getenv("PG_CTL_PATH")
        self.__PGDATA_PATH = os.getenv("PGDATA_PATH")

    async def db_start(self) -> None:
        """
        Start a local Postgres database with the specified PG_CTL and PGDATA paths.
        By default, creates a logfile for the database inside the PGDATA directory.
        """

        logger.info("Starting local Postgres DB")

        command: list[str] = [
            self.__PG_CTL_PATH,
            "-D",
            self.__PGDATA_PATH,
            "-l",
            os.path.join(self.__PGDATA_PATH, "log.txt"),
            "start",
        ]

        logger.debug("Executing pgctl command: %s", *command)

        process: asyncio.subprocess.Process = await asyncio.create_subprocess_exec(
            *command,
            creationflags=DETACHED_PROCESS
            | CREATE_NO_WINDOW
            | CREATE_NEW_PROCESS_GROUP,
        )

        # Let it start uo
        await asyncio.sleep(3)

        logger.debug("Checking pgctl process return code")

        # If there is no return code, or it's 0, the process hasn't exited yet
        if process.returncode in [None, 0]:
            logger.info(
                "Local Postgres instance started successfully! (PID=%s)", process.pid
            )
            self.running = True
        else:
            # Get stdout and stderr of the process if there's any returncode
            stdout, stderr = await process.communicate()

            msg: str = "pgctl failed with return code %s\nstdout: %s\nstderr: %s" % (
                process.returncode,
                stdout,
                stderr,
            )

            logger.error(msg)
            raise RuntimeError(msg)

    async def db_stop(self) -> None:
        """Stop the local Postgres database."""

        logger.info("Stopping local Postgres DB")

        command: list[str] = [self.__PG_CTL_PATH, "-D", self.__PGDATA_PATH, "stop"]

        logger.debug("Executing pgctl command: %s", command)

        # We have to run pg_ctl stop to do this, instead of just terminating the
        # already running process, in order to guarantee a clean-ish disconnect
        process: asyncio.subprocess.Process = (
            await asyncio.subprocess.create_subprocess_exec(
                *command,
                creationflags=DETACHED_PROCESS
                | CREATE_NO_WINDOW
                | CREATE_NEW_PROCESS_GROUP,
            )
        )

        logger.debug("Stop command sent, waiting for it to finish...")
        await process.wait()
        logger.debug("Stopped local database successfully!")

        self.running = False

    async def db_status(self) -> int:
        """Check the local Postgres database status.

        :return: Pgctl exit code (0 if running, 3 if not running, 4 if PGDATA is invalid)
        :rtype: int
        """

        logger.debug("Checking local Postgres database status")

        command: list[str] = [
            self.__PG_CTL_PATH,
            "-D",
            self.__PGDATA_PATH,
            "status",
        ]

        logger.debug("Executing pgctl command: %s", *command)

        process: asyncio.subprocess.Process = await asyncio.create_subprocess_exec(
            *command,
            creationflags=DETACHED_PROCESS
            | CREATE_NO_WINDOW
            | CREATE_NEW_PROCESS_GROUP,
        )

        logger.debug("Status command sent, waiting for it to finish...")
        await process.wait()

        code: int = process.returncode

        self.running = True if code == 0 else False
        return code

    @property
    async def is_running(self) -> bool:
        """Check if the local Postgres database is running.

        :return: Is the local Postgres database running
        :rtype: bool
        """

        return await self.db_status() == 0
