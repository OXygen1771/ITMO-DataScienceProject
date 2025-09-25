import asyncio
import logging

from textual.app import ComposeResult, on
from textual.widgets import DataTable, Static, TabbedContent, TabPane

from ..db_control import DBClient


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class DBViewTab(Static):
    """Widget to display the contents of the selected database."""

    def __init__(
        self, client: DBClient, tab_update_delay: float = 1, *args, **kwargs
    ) -> None:
        """Constructor for a database viewer tab

        :param client: DBClient to use when performing queries
        :type client: DBClient
        :param tab_update_delay: Delay between tab updates in seconds. 1 by default
        :type tab_update_delay: float
        """
        super().__init__(*args, **kwargs)

        self.client = client
        self.tab_update_delay = tab_update_delay

        # Currently displayed tables
        self._tables: dict[str, DataTable] = {}

        # Tab update task
        self.__tab_update_task: asyncio.Task | None = None

        # Tab that was activated last
        self.__last_tab_msg: TabbedContent.TabActivated | None = None

    def compose(self) -> ComposeResult:
        yield TabbedContent(id="db-tabs")

    async def on_mount(self) -> None:
        """Called when the application enters application mode."""
        self.__tab_update_task = asyncio.create_task(self.__delayed_update_tabs())

    @on(TabbedContent.TabActivated)
    async def switch_tab(self, message: TabbedContent.TabActivated) -> None:
        """Event handler for switching (activating) tabs"""
        self.__last_tab_msg = message

        # If the update task is not finished, just replace it
        if self.__tab_update_task and not self.__tab_update_task.done():
            logger.debug("Cancelling tab switch update: %s", message.tab.label)
            self.__tab_update_task.cancel()

        # Schedule a new task to update tabs
        self.__tab_update_task = asyncio.create_task(self.__delayed_update_tabs())

        tab_name: str = str(message.tab.label)
        logger.debug("Switched to tab: %s. Loading its contents", tab_name)

        # Wait for the last tab event to finish
        await self.__tab_update_task

        # Will be None if there is no such table
        dt: DataTable = self._tables.get(tab_name)
        if dt:
            await self.__load_tab_content(dt, tab_name)

    async def __delayed_update_tabs(self) -> None:
        """Update tabs using debounce"""
        try:
            # Wait for the delay
            await asyncio.sleep(self.tab_update_delay)
            if self.__last_tab_msg is not None:
                logger.debug(
                    "Debounced update for tab: %s", self.__last_tab_msg.tab.label
                )

            await self.__update_tabs()
        except asyncio.CancelledError:
            # Task was cancelled - ignore that
            pass

    async def __update_tabs(self) -> None:
        """Create all present tabs and remove excessive tabs upon connecting to the database or changing tabs."""

        logger.debug("Creating tabs that are currently in database public schema")
        await self.client.connected_event.wait()

        tabbed_content: TabbedContent = self.query_one(TabbedContent)
        existing_tables: set[str] = set()

        async for table in self.client.fetch_tables():
            existing_tables.add(table)
            if table not in self._tables:
                logger.debug("Creating new tab for table %s", table)
                dt: DataTable = DataTable(
                    id=f"dt-{table}", fixed_columns=1, zebra_stripes=True
                )
                self._tables[table] = dt
                tab: TabPane = TabPane(table, dt, id=f"tab-{table}")
                await tabbed_content.add_pane(tab)

        for table in list(self._tables.keys()):
            if table not in existing_tables:
                logger.debug("Removing tab for unavailable table: %s", table)
                del self._tables[table]
                await tabbed_content.remove_pane(f"tab-{table}")

    async def __load_tab_content(self, dt: DataTable, table_name: str) -> None:
        """Load current tab contents. Called when switching tabs."""

        logger.debug("Loading content for tab: %s", table_name)

        dt.clear(columns=True)

        async for column in self.client.fetch_columns(table_name):
            dt.add_column(column)

        logger.debug("Columns for tab %s loaded, now loading rows", table_name)

        async for row in self.client.fetch_rows(table_name):
            dt.add_row(*row)
