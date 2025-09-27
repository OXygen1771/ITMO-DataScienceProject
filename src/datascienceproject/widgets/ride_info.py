import logging

from textual.app import ComposeResult
from textual.widgets import Collapsible, Static


logger = logging.getLogger(__name__)


class RideInfo(Static):
    """Widget to display information about a given ride"""

    def __init__(self, ride_info: dict, *args, **kwargs) -> None:
        """Initialize a RideInfo widget"""

        self.ride_info: dict = ride_info
        self.ride_completed: str = (
            "ride-completed" if ride_info["status"] == "completed" else ""
        )

        super().__init__(*args, **kwargs)

    def compose(self) -> ComposeResult:
        with Collapsible(
            title=f"Ride №{self.ride_info['id']}",
            collapsed=True,
            id=f"rideinfo-{self.ride_info['id']}",
        ):
            yield Static(
                f"Ride №{self.ride_info['id']}",
                classes="rideinfo rideno " + self.ride_completed,
            )
            yield Static(
                f"From {(self.ride_info['origin'])} to {(self.ride_info['destination'])}",
                classes="rideinfo coords",
            )
            yield Static(
                f"Status: {self.ride_info['status']}",
                classes="rideinfo status " + self.ride_completed,
            )
