import logging

from textual.app import ComposeResult
from textual.containers import Grid, Horizontal, Vertical
from textual.widgets import Placeholder, Static


logger = logging.getLogger(__name__)


class RiderTab(Static):
    """Widget to call a taxi"""

    def compose(self) -> ComposeResult:
        with Grid(id="rider-window"):
            yield Placeholder(id="rider-person-selector")

            with Vertical(id="rider-right-side-box"):
                with Vertical(id="rider-ride-info-box"):
                    yield Placeholder(id="rider-ride-info-label")
                    yield Placeholder(id="rider-ride-info-text")
                with Vertical(id="rider-rides-log-box"):
                    yield Placeholder(id="rider-rides-log-label")
                    yield Placeholder(id="rider-rides-log")

            with Vertical(id="rider-person-info-box"):
                yield Placeholder(id="rider-person-info-label")
                yield Placeholder(id="rider-person-info-text")

            with Vertical(id="rider-address-box"):
                yield Placeholder(id="rider-address-origin")
                yield Placeholder(id="rider-address-destination")

            with Horizontal(id="rider-buttons-box"):
                yield Placeholder(id="rider-button-call")
                yield Placeholder(id="rider-button-cancel")
