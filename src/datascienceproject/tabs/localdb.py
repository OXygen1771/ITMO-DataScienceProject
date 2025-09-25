import logging

from textual import on
from textual.app import ComposeResult
from textual.containers import Container, Grid, Vertical
from textual.reactive import reactive
from textual.widgets import Button, Static

from ..db_control import PGCTLController
from ..widgets import LocalStatusText

logger = logging.getLogger(__name__)


class LocalDBTab(Static):
    """Widget to control the local Postgres database."""

    running: reactive[bool] = reactive(False)

    def __init__(self, refresh_delay: float = 10.0, *args, **kwargs) -> None:
        """Initialize a LocalDB tab.

        :param refresh_delay: How many seconds to wait before refreshing the running reactive attribute
        :type refresh_delay: float
        """

        super().__init__(*args, **kwargs)

        self.__pgctl_controller: PGCTLController = PGCTLController()
        self._refresh_delay = refresh_delay

    def compose(self) -> ComposeResult:
        with Grid(id="localdb-grid"):
            with Vertical(id="localdb-status-box", classes="localdb-region"):
                yield Static("Status", classes="localdb-label")
                yield LocalStatusText(
                    id="localdb-status", classes="localdb-content"
                ).data_bind(LocalDBTab.running)

            with Vertical(id="localdb-info-box", classes="localdb-region"):
                yield Static("Database Info", classes="localdb-label")

            with Container(id="localdb-button-box", classes="localdb-region"):
                yield Button(
                    "Start",
                    variant="success",
                    id="localdb-start",
                    classes="localdb-button",
                )
                yield Button(
                    "Stop", variant="error", id="localdb-stop", classes="localdb-button"
                )

    async def on_mount(self) -> None:
        """Called when the application enters application mode."""

        self.call_after_refresh(self.__refresh_status)
        self.set_interval(self._refresh_delay, self.__refresh_status)

    async def __refresh_status(self) -> None:
        """Refresh the running reactive attribute"""

        logger.debug("Refreshing local database status")
        new_running: bool = await self.__pgctl_controller.is_running

        if new_running != self.running:
            await self.__refresh_buttons(new_running)
            self.running = new_running

    async def __refresh_buttons(self, new_running: bool) -> None:
        """Refresh buttons with an updated running status"""
        logger.debug("Updating start/stop buttons")

        if new_running:
            self.add_class("started")
        else:
            self.remove_class("started")

    @on(Button.Pressed, "#localdb-start")
    async def start_db(self, message: Button.Pressed) -> None:
        """Event handler for the start button.
        Starts the local Postgres database, updates the running attribute and hides the button.

        :param message: Textual Message
        :type message: Button.Pressed
        """

        logger.debug("Start button pressed, starting db")

        await self.__pgctl_controller.db_start()
        self.add_class("started")
        self.running = True

        self.notify("Database started successfully!")

    @on(Button.Pressed, "#localdb-stop")
    async def stop_db(self, message: Button.Pressed) -> None:
        """Event handler for the stop button.
        Stops the local Postgres database, updates the running attribute and hides the button.

        :param message: Textual Message
        :type message: Button.Pressed
        """
        logger.debug("Stop button pressed, stopping db")

        await self.__pgctl_controller.db_stop()
        self.remove_class("started")
        self.running = False

        self.notify("Database stopped successfully!")
