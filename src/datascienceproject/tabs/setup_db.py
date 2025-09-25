import logging

from textual.app import ComposeResult
from textual.containers import Grid
from textual.widgets import Placeholder, Static


logger = logging.getLogger(__name__)


class SetupDBTab(Static):
    """Widget to set up and populate the Postgres database with data."""

    def compose(self) -> ComposeResult:
        with Grid(id="setup-window"):
            yield Placeholder(id="setup-label")  # Top left
            yield Placeholder(id="setup-textarea")  # Right
            yield Placeholder(id="setup-data-selector")  # Middle left
            yield Placeholder(id="setup-data-repopulate")  # Bottom 
