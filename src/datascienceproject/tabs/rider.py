import asyncio
import logging

from textual.app import ComposeResult, on
from textual.containers import Grid, Horizontal, Vertical, VerticalScroll
from textual.reactive import reactive
from textual.widgets import (
    Placeholder,
    Select,
    Static,
    TabPane,
    TabbedContent,
)

from ..db_control import DBClient
from ..widgets import RideInfoRecord, RideInfoTab

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class RiderTab(Static):
    """Widget to call a taxi"""

    BINDINGS = [("r", "reload_riders", "Reload riders list")]

    current_rider_id: reactive[int | None] = reactive(None)
    current_ride: reactive[dict | None] = reactive(None)  # Информация о текущем заказе

    def __init__(self, client: DBClient, *args, **kwargs) -> None:
        """Constructor for a rider tab

        :param client: DBClient to use when performing queries
        :type client: DBClient
        """
        super().__init__(*args, **kwargs)

        self.client: DBClient = client

    def compose(self) -> ComposeResult:
        with Grid(id="rider-window"):
            yield Select(
                options=[],
                prompt="Select rider person",
                allow_blank=True,
                type_to_search=True,
                id="rider-person-selector",
            )

            with Vertical(id="rider-right-side-box"):
                yield TabbedContent(id="rider-ride-info-box")
                with VerticalScroll(id="rider-rides-log-box"):
                    yield Static("Your ride history", id="rider-rides-log-label")

            with Vertical(id="rider-person-info-box"):
                yield Static("No rider selected", id="rider-person-info-label")
                yield Static("No info to display", id="rider-person-info-text")

            with Vertical(id="rider-address-box"):
                yield Placeholder(id="rider-address-origin")
                yield Placeholder(id="rider-address-destination")

            with Horizontal(id="rider-buttons-box"):
                yield Placeholder(id="rider-button-call")
                yield Placeholder(id="rider-button-cancel")

    async def action_reload_riders(self) -> None:
        """Action to reload riders in the selector widget"""

        asyncio.create_task(self.reload_all_riders())

    async def reload_all_riders(self) -> None:
        """Populate the selector widget with client names"""

        logger.debug("Populating selector options with client names")

        selector: Select = self.query_one(Select)
        options = []
        async for client in self.client.query.fetch_riders():
            options.append(client[::-1])
            logger.debug(client[::-1])

        selector.set_options(options)

    @on(Select.Changed)
    async def load_rider(self, message: Select.Changed) -> None:
        """An event handler that loads all information related to a given rider"""

        if message.value == Select.BLANK:
            return

        self.current_rider_id = message.value
        logger.debug(f"Loading client info: {self.current_rider_id}")

        await self._load_rider_info(self.current_rider_id)

    async def _load_rider_info(self, rider_id: reactive[int]) -> None:
        """Load information about a given rider: name, contacts, rating, etc.

        :param rider_id: ID of the rider
        :type rider_id: int
        """

        logger.debug("Loading rider info for rider %s", rider_id)

        info: dict = await self.client.query.fetch_rider_info(rider_id)

        name_widget: Static = self.query_one("#rider-person-info-label", Static)
        info_widget: Static = self.query_one("#rider-person-info-text", Static)

        name_widget.update(info["name"], layout=True)
        info_widget.update(
            f"[b]Name:[/b] {info['name']}\n"
            f"[b]E-mail:[/b] {info['email']}\n"
            f"[b]Phone:[/b] {info['phone']}\n"
            f"[b]Rating:[/b] {info['rating']}\n",
            layout=True,
        )

        await self._load_last_rides(rider_id)

        logger.debug("Loaded rider info successfully")

    async def _load_last_rides(self, rider_id: reactive[int]) -> None:
        """Load the given rider's last rides.

        :param rider_id: ID of the rider
        :type rider_id: int
        """

        logger.debug("Loading last rides for rider %s", rider_id)

        current_ride_tabs: TabbedContent = self.query_one(TabbedContent)
        await current_ride_tabs.clear_panes()

        ride_log: VerticalScroll = self.query_one(VerticalScroll)
        await ride_log.remove_children(RideInfoRecord)

        async for ride_info in self.client.query.fetch_ride_info(rider_id):
            if ride_info["status"] == "active":
                await self._create_current_ride_tab(current_ride_tabs, ride_info)
            else:
                new_ride_info_widget = RideInfoRecord(ride_info)
                await ride_log.mount(new_ride_info_widget, after=1)

                new_ride_info_widget.scroll_visible()

    async def _create_current_ride_tab(
        self, tabs: TabbedContent, ride_info: dict
    ) -> None:
        """Create a tab for the currently active ride. May be invoked multiple times"""

        logger.debug(f"Creating tab for currently active ride №{ride_info['id']}")

        ride_tab: TabPane = TabPane(
            f"Ride №{ride_info['id']}",
            RideInfoTab(ride_info),
            id=f"tab-{ride_info['id']}",
        )
        await tabs.add_pane(ride_tab)
