import logging

from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Collapsible, Rule, Static


logger = logging.getLogger(__name__)


class RideInfoRecord(Static):
    """Widget to display information about a given ride"""

    def __init__(self, ride_info: dict, *args, **kwargs) -> None:
        """Initialize a RideInfo widget"""

        self.ride_info: dict = ride_info
        self.ride_completed: str = (
            "ride-completed" if ride_info["status"] == "completed" else ""
        )

        super().__init__(*args, **kwargs)

    def compose(self) -> ComposeResult:
        ri: dict = self.ride_info

        with Collapsible(
            title=f"Ride №{ri['id']}",
            collapsed=True,
            id=f"rideinforecord-{ri['id']}",
        ):
            yield Static(
                f"Ride №{ri['id']}",
                classes="rideinforecord rideno " + self.ride_completed,
            )
            yield Static(
                f"From {(ri['origin'])} to {(ri['destination'])}",
                classes="rideinforecord coords",
            )
            yield Static(
                f"Status: {ri['status']}",
                classes="rideinforecord status " + self.ride_completed,
            )


class RideInfoTab(Static):
    """Widget to display information about a currently happening ride"""

    def __init__(self, ride_info: dict, *args, **kwargs) -> None:
        """Initialize a RideInfo widget"""

        self.ride_info: dict = ride_info

        super().__init__(*args, **kwargs)

    def compose(self) -> ComposeResult:
        ri: dict = self.ride_info

        with VerticalScroll(id=f"rideinfotab-{ri['id']}"):
            yield Static(f"[b]Ride №:[/b] {ri['id']}", classes="rideinfotab")
            yield Static(
                f"[b]Status:[/b] {ri['status'].capitalize()}", classes="rideinfotab"
            )
            yield Rule()

            yield Static(
                f"[b]From[/b] ({ri['origin'][0]:.3f}, {ri['origin'][1]:.3f})",
                classes="rideinfotab coords",
            )
            yield Static(
                f"[b]To[/b] ({ri['destination'][0]:.3f}, {ri['destination'][1]:.3f})",
                classes="rideinfotab coords",
            )
            yield Static(f"[b]Created:[/b] {ri['created_at']}", classes="rideinfotab")
            yield Static(f"[b]Finished:[/b] {ri['finished_at']}", classes="rideinfotab")
            yield Rule()

            yield Static(
                f"[b]Your driver:[/b] {ri['driver_name']}", classes="rideinfotab"
            )
            yield Static(f"[b]Price:[/b] {ri['price']}", classes="rideinfotab")
