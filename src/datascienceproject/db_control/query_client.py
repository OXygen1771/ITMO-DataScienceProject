import logging
from collections.abc import Iterable, AsyncGenerator

from psycopg2.sql import Composed, Identifier, Literal, SQL

from db_client import DBClient


logger = logging.getLogger(__name__)


class QueryClient:
    """A client for querying the database. Does not manage connections."""

    def __init__(self, db_client: DBClient) -> None:
        """Initialize a QueryClient.

        :param db_client: An instance of DBClient.
        :type db_client: DBClient
        """

        logger.debug("Initializing QueryClient.")

        self.__db_client: DBClient = db_client
        self.__cur = self.__db_client.connection_cursor_context_manager

    @staticmethod
    async def desync(iterator: Iterable) -> AsyncGenerator[...]:
        """De-synchronize an iterable into a generator"""

        for i in iterator:
            yield i

    async def fetch_tables(self) -> AsyncGenerator[str]:
        """Fetch all table names from the database."""

        logger.debug("Fetching all table names from the database.")

        async with self.__cur() as cur:
            query: SQL = SQL(
                """
                SELECT table_name
                FROM information_schema.tables
                    WHERE table_schema = current_user
                    AND table_type = 'BASE TABLE'
                """
            )
            cur.execute(query)

            async for record in self.desync(cur):
                yield record[0]

    async def fetch_columns(self, table_name: str) -> AsyncGenerator[str]:
        """Fetch all column names from the selected table."""

        logger.debug("Fetching all columns from table: %s", table_name)

        async with self.__cur as cur:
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
            cur.execute(query)

            async for row in self.desync(cur):
                yield row[0]

    async def fetch_rows(self, table_name: str) -> AsyncGenerator[str]:
        """Fetch all rows from the selected table without the column names."""

        logger.debug("Fetching all rows from table: %s", table_name)

        async with self.__cur as cur:
            query: Composed = SQL(
                """
                SELECT *
                FROM {table_name}
			    """
            ).format(table_name=Identifier(table_name))
            cur.execute(query)

            logger.debug(
                "Query executed, now fetching all rows from table: %s", table_name
            )
            async for row in self.desync(cur):
                yield row
