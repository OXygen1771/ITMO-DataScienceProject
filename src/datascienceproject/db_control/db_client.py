import asyncio
import logging
import os
from collections.abc import AsyncGenerator, Callable, Iterable
from contextlib import asynccontextmanager

import psycopg2
from dotenv import load_dotenv
from psycopg2.pool import ThreadedConnectionPool
from psycopg2.sql import Composed, Identifier, Literal, SQL

logger = logging.getLogger(__name__)


class DBClient:
    """
    A client which manages connections to a local or remote Postgres database.
    """

    class QueryClient:
        """A client for querying the database. Does not manage connections."""

        def __init__(self, db_client) -> None:
            """Initialize a QueryClient.

            :param db_client: An instance of DBClient.
            :type db_client: DBClient
            """

            logger.debug("Initializing QueryClient.")

            self.__db_client: DBClient = db_client

        @staticmethod
        async def desync(iterator: Iterable) -> AsyncGenerator[...]:
            """De-synchronize an iterable into a generator

            :param iterator: Synchronous iterable of any values
            :type iterator: Iterable
            :return: An asynchronous generator over said iterable
            :rtype: AsyncGenerator[...]
            """

            for i in iterator:
                yield i

        async def fetch_tables(self) -> AsyncGenerator[str]:
            """Fetch all table names from the database.

            :return: A collection of table names
            :rtype: AsyncGenerator[str]
            """

            logger.debug("Fetching all table names from the database.")
            await self.__db_client.connected_event.wait()

            async with self.__db_client.connection_cursor_context_manager() as cur:
                query: SQL = SQL(
                    """
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = current_user
                      AND table_type = 'BASE TABLE'
                    """
                )
                await asyncio.to_thread(cur.execute, query)

                async for record in self.desync(cur):
                    yield record[0]

        async def fetch_columns(self, table_name: str) -> AsyncGenerator[str]:
            """Fetch all column names from the selected table.

            :param table_name: The name of the table to fetch columns from.
            :type table_name: str
            :return: A collection of column names
            :rtype: AsyncGenerator[str]
            """

            logger.debug("Fetching all columns from table: %s", table_name)
            await self.__db_client.connected_event.wait()

            async with self.__db_client.connection_cursor_context_manager() as cur:
                query: Composed = SQL(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = current_user
                      AND table_name = {table_name}
                    """
                ).format(
                    table_name=Literal(table_name),
                )
                await asyncio.to_thread(cur.execute, query)

                async for row in self.desync(cur):
                    yield row[0]

        async def fetch_rows(self, table_name: str) -> AsyncGenerator[list]:
            """Fetch all rows from the selected table without the column names.

            :param table_name: The table to fetch rows from.
            :type table_name: str
            :return: A collection of rows
            :rtype: AsyncGenerator[list]
            """

            logger.debug("Fetching all rows from table: %s", table_name)
            await self.__db_client.connected_event.wait()

            async with self.__db_client.connection_cursor_context_manager() as cur:
                query: Composed = SQL(
                    """
                    SELECT *
                    FROM {table_name}
                    """
                ).format(table_name=Identifier(table_name))
                await asyncio.to_thread(cur.execute, query)

                logger.debug(
                    "Query executed, now fetching all rows from table: %s", table_name
                )
                async for row in self.desync(cur):
                    yield row

        async def fetch_riders(self) -> AsyncGenerator[tuple[int, str]]:
            """Fetch all riders

            :return A collection of (id, name) pairs
            :rtype: AsyncGenerator[tuple[int, str]]
            """

            logger.debug("Fetching all clients.")
            await self.__db_client.connected_event.wait()

            # TODO: implement DB

            async with self.__db_client.connection_cursor_context_manager() as cur:
                yield 0, "Петр Петрович"
                yield 1, "Виктор Викторович"
                yield 2, "Терентий Троицкий"
                yield 3, "Чёрт Чёртович"

        async def fetch_rider_info(self, rider_id: int) -> dict[str, str | int | float]:
            """Fetch rider info

            :param rider_id: The unique rider ID
            :type rider_id: int
            :return: Dictionary containing client info
            :rtype: dict[str, str | int | float]
            """

            logger.debug("Fetching info for rider with ID: %s", rider_id)
            await self.__db_client.connected_event.wait()

            # TODO: implement DB

            async with self.__db_client.connection_cursor_context_manager() as cur:
                return {
                    "id": rider_id,
                    "name": "Имя Фамилия",
                    "email": "namesurname@example.com",
                    "phone": "+7 921 123-45-67",
                    "rating": 1.23,
                }

        async def fetch_ride_info(
            self, rider_id: int, n: int = 10, offset: int = 0
        ) -> AsyncGenerator[dict]:
            """Fetch information about the specified rider's rides"""

            logger.debug(
                "Fetching %s(+%s) rides for rider with ID: %s", n, offset, rider_id
            )
            await self.__db_client.connected_event.wait()

            # TODO: implement db

            async with self.__db_client.connection_cursor_context_manager() as cur:
                yield {
                    "id": 1000,
                    "status": "active",
                    "origin": (60.000, 60.000),
                    "destination": (69.420, 69.420),
                    "created_at": "2025-09-27T14:00:00",
                    "finished_at": None,
                    "driver_id": 2001,
                    "driver_name": "Ryan Gosling",
                    "price": 123.456,
                    "vehicle_id": 3000,
                }

                yield {
                    "id": 1001,
                    "status": "completed",
                    "origin": (59.9249, 59.2394),
                    "destination": (59.92324, 59.2394),
                    "created_at": "2025-09-27T12:00:00",
                    "finished_at": "2025-09-27T12:20:00",
                    "driver_id": 2001,
                    "driver_name": "Ryan Gosling",
                    "price": 10.00,
                    "vehicle_id": 3000,
                }

                yield {
                    "id": 1002,
                    "status": "cancelled",
                    "origin": (59.9248, 59.2494),
                    "destination": (59.2324, 59.234),
                    "start": "2025-09-26T11:00:00",
                    "end": "2025-09-26T11:00:10",
                    "driver_id": 2001,
                    "driver_name": "Ryan Gosling",
                    "price": 0.00,
                    "vehicle_id": 3000,
                }

    def __init__(
        self,
        minconn: int = 1,
        maxconn: int = 10,
        retry_connection_delay: float = 10.0,
        ping_delay: float = 20.0,
    ) -> None:
        """Initialize a DBClient.

        :param minconn: Minimum number of connections in the pool.
        :type minconn: int
        :param maxconn: Maximum number of connections in the pool.
        :type maxconn: int
        :param retry_connection_delay: Delay between database connection attempts.
        :type retry_connection_delay: float
        :param ping_delay: Delay between pings. Do not set too low.
        :type ping_delay: float
        """

        logger.debug("Initializing DBClient")

        self._minconn: int = minconn
        self._maxconn: int = maxconn
        self._retry_connection_delay: float = retry_connection_delay
        self._ping_delay: float = ping_delay

        self.__credentials: dict[str, str] = self.__load_credentials()

        # The pool being threaded might be unnecessary, but I'm not quite sure
        self.__pool: ThreadedConnectionPool | None = None

        # Will be set when a connection pool is established and un-set when
        # the connection is lost
        self._connected_event: asyncio.Event = asyncio.Event()

        # Callbacks to call on connection status change. The callback parameter
        # is a bool, an answer to the question "is the client connected to db?"
        self.__status_callbacks: list[Callable[[bool], None]] = []

        # Tasks to complete after some time
        # The connection task will be re-created on reconnection
        self.__connect_task: asyncio.Task = asyncio.create_task(self.__ensure_pool())
        # None because it will be set AFTER creating a connection pool, not to
        # attempt queries without connection
        self.__healthcheck_task: asyncio.Task | None = None

        # Lock to prevent race conditions on reconnecting
        self.__reconnection_lock: asyncio.Lock = asyncio.Lock()

        self.query = self.create_query_client()

    def create_query_client(self) -> QueryClient:
        logger.warning("Creating query client")
        return DBClient.QueryClient(self)

    @staticmethod
    def __load_credentials() -> dict[str, str]:
        """Load database credentials from a .env file.

        :return: Dictionary with credentials
        :rtype: dict[str, str]
        """

        logger.debug("Loading database credentials")

        load_dotenv()
        env_var_names: dict[str, str] = {
            "host": "DATABASE_HOST",
            "port": "DATABASE_PORT",
            "dbname": "DATABASE_NAME",
            "user": "DATABASE_USER",
            "password": "DATABASE_PASSWORD",
        }

        local: bool = os.getenv("USE_LOCAL_DB").lower() == "true"
        if local:
            logger.debug("USE_LOCAL_DB detected")
            for k, v in env_var_names.items():
                env_var_names[k] = "L" + v

        credentials: dict[str, str] = {
            k: os.getenv(v) for k, v in env_var_names.items()
        }

        logger.debug("Loaded database credentials, checking them")
        for record in credentials.values():
            if record == "":
                e: KeyError = KeyError(
                    "Could not load all database credentials: %s "
                    "Perhaps you did not specify the value?"
                )
                logger.critical(e, record, exc_info=True)
                raise e

        return credentials

    def register_status_callback(self, callback: Callable[[bool], None]) -> None:
        """Register a callback to be called when connection status changes.

        :param callback: Callback to be called when connection status changes.
        :type callback: Callable[[bool], None]
        """

        logger.debug("Registering status callback: %s", callback.__name__)
        self.__status_callbacks.append(callback)

    async def __create_pool(self) -> ThreadedConnectionPool:
        return await asyncio.to_thread(
            ThreadedConnectionPool,
            minconn=self._minconn,
            maxconn=self._maxconn,
            **self.__credentials,
        )

    async def __ensure_pool(self) -> None:
        """Ensure the DBClient has a connection pool after initialization."""

        logger.debug("Ensuring database connection pool")

        while self.__pool is None:
            try:
                logger.debug("Attempting a threaded connection")
                self.__pool = await self.__create_pool()
                logger.info("Threaded connection successful!")

            except (psycopg2.OperationalError, asyncio.TimeoutError):
                logger.warning(
                    "Could not establish a database connection pool. "
                    "Retrying in %s seconds",
                    self._retry_connection_delay,
                )
                await asyncio.sleep(self._retry_connection_delay)

        # Ping after creating connection to update the status
        await self.__ping()

        # We need to start the healthcheck task, if it is not started
        if (
            self.__healthcheck_task is None
            or self.__healthcheck_task.done()
            or self.__healthcheck_task.cancelled()
        ):
            logger.info("Starting the healthcheck loop")
            self.__healthcheck_task = asyncio.create_task(self.__healthcheck_loop())

    async def __close_pool(self) -> None:
        """Close the connection pool."""

        logger.warning("Closing database connection pool")

        # If the pool is not already closed, we need to close it
        if self.__pool is not None and not self.__pool.closed:
            try:
                await asyncio.to_thread(self.__pool.closeall)
                logger.debug("Closed all pool connections successfully!")
            except Exception as e:
                logger.exception(
                    "Could not properly close database connection pool: %s",
                    e,
                    stack_info=True,
                )
                raise e
            finally:
                self.__pool = None
                logger.debug("Pool set to None. Cancelling healthcheck task")
                self.__healthcheck_task.cancel()
                logger.debug("Healthcheck task cancelled. Cancelling connection task")
                self.__connect_task.cancel()

                logger.debug("Canceled all DBClient tasks and closed all connections!")

    async def __ping(self) -> None:
        """Ping the database, checking and updating connection status in callbacks."""

        logger.debug("Pinging database")

        async with self.connection_cursor_context_manager() as cur:
            try:
                # psycopg2 has no "ping", so we have to perform a query
                await asyncio.to_thread(cur.execute, "SELECT 1")
            except psycopg2.OperationalError as e:
                # Ignore inability to connect if the program knows it is not connected
                if self._connected_event.is_set():
                    logger.warning(
                        "Could not connect to the database! %s",
                        e,
                        exc_info=True,
                    )
                    logger.info("Disconnected from the database!")
                    # Set all statuses to "disconnected" and update them
                    self._connected_event.clear()
                    for callback in self.__status_callbacks:
                        if asyncio.iscoroutinefunction(callback):
                            await callback(False)
                            continue
                        await asyncio.to_thread(callback, False)

                    # After that, raise the error for it to be handled by
                    # _healthcheck()
                    logger.info("All status set to inactive, raising error...")
                    raise e
            else:
                # If the query was performed successfully, update the status
                if not self._connected_event.is_set():
                    logger.info("Connected successfully!")
                    self._connected_event.set()
                    for callback in self.__status_callbacks:
                        if asyncio.iscoroutinefunction(callback):
                            await callback(True)
                            continue
                        await asyncio.to_thread(callback, True)

    async def __healthcheck_loop(self) -> None:
        """Perform a connection health check (ping) in a loop."""

        try:
            while True:
                await asyncio.sleep(self._ping_delay)
                await self.__ping()
        # The task may be cancelled only if the app is shutting down
        # TODO: implement task cancellation on shutdown
        except asyncio.CancelledError:
            pass
        # BUT if ping catches an error related to psycopg2, we need to reconnect
        except psycopg2.OperationalError:
            logger.warning("Health check failed! Trying to reconnect")
            await self.__reconnect()

    async def __reconnect(self) -> None:
        """Reconnect to the database when losing connection."""

        logger.debug("Reconnecting... Getting reconnection lock...")
        async with self.__reconnection_lock:
            logger.debug("Reconnection lock acquired")
            if self.__pool is not None:
                logger.debug("Closing pool...")
                await self.__close_pool()
            logger.debug("Pool closed. Scheduling __ensure_pool()...")
            self.__connect_task = asyncio.create_task(self.__ensure_pool())

    async def _get_conn(self) -> psycopg2.extensions.connection:
        """Get an available connection from the pool."""
        return await asyncio.to_thread(self.__pool.getconn)

    async def _put_conn(self, conn: psycopg2.extensions.connection) -> None:
        """Put an open connection back into the pool"""
        await asyncio.to_thread(self.__pool.putconn, conn)

    @asynccontextmanager
    async def connection_cursor_context_manager(
        self,
    ) -> AsyncGenerator[psycopg2.extensions.cursor, type]:
        """
        An asynchronous context manager that gets a connection from the pool and
        creates a new cursor, then closing it and putting the connection away.

        :return: A cursor to interact with the database.
        :rtype: AsyncGenerator[psycopg2.extensions.cursor, type]
        """

        if self.__pool is None:
            e: RuntimeError = RuntimeError("Could not access database connection pool.")
            logger.exception(
                "Pool is not opened! Aborting connection attempt: %s",
                e,
                stack_info=True,
            )
            raise e

        logger.debug("Getting connection...")
        conn: psycopg2.extensions.connection = await self._get_conn()

        try:
            logger.debug("Getting cursor from connection")
            cur: psycopg2.extensions.cursor = conn.cursor()
            yield cur
        except psycopg2.OperationalError as e:
            logger.exception("An error occurred: %s", e, stack_info=True)
            raise e
        finally:
            logger.debug("Putting connection away...")
            await self._put_conn(conn)

    @property
    def connected_event(self) -> asyncio.Event:
        return self._connected_event
