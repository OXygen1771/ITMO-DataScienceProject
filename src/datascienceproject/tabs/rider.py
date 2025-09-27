import logging

from textual.app import ComposeResult, on
from textual.containers import Grid, Horizontal, Vertical
from textual.reactive import reactive
from textual.widgets import Placeholder, Select, Static

from ..db_control import DBClient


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

    async def on_mount(self) -> None:
        self.call_after_refresh(self.action_reload_riders)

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
                with Vertical(id="rider-ride-info-box"):
                    yield Placeholder(id="rider-ride-info-label")
                    yield Placeholder(id="rider-ride-info-text")
                with Vertical(id="rider-rides-log-box"):
                    yield Placeholder(id="rider-rides-log-label")
                    yield Placeholder(id="rider-rides-log")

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
        """Populate the selector widget with client names"""

        logger.debug("Populating selector options with client names")
        await self.client.connected_event.wait()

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
