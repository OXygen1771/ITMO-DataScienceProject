import logging
from pathlib import Path

from textual.app import ComposeResult
from textual.containers import Grid
from textual.reactive import reactive
from textual.widgets import Button, Select, Static, TextArea

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class SetupDBTab(Static):
    """Widget to set up and populate the Postgres database with data."""

    # First one should be in the parent directory of src
    DB_SETUP_DATA_VALUES: Path = Path(
        Path(__file__).parents[3], "db_setup/data_values/"
    )

    selected_file: reactive[str | None] = reactive(None)  # Currently selected file
    file_content: reactive[str] = reactive("")  # Contents inside TextArea
    file_content_hash: reactive[int | None] = reactive(None)

    async def on_mount(self) -> None:
        selector: Select = self.query_one(Select)

        logger.debug(
            "Populating selector options with files from path: %s",
            self.DB_SETUP_DATA_VALUES,
        )

        # Populate selector options with all the txt files
        self.call_after_refresh(
            selector.set_options,
            ((f.name, f.name) for f in self.DB_SETUP_DATA_VALUES.glob("*.txt")),
        )

    def compose(self) -> ComposeResult:
        with Grid(id="setup-window"):
            yield Static(id="setup-label", classes="setup-2wide")

            yield TextArea(id="setup-textarea")  # On the right side

            yield Select(
                options=[],
                allow_blank=True,
                type_to_search=True,
                id="setup-data-selector",
                classes="setup-2wide",
            )

            yield Button(
                "Re-populate DB",
                variant="warning",
                id="setup-data-repopulate-button",
                classes="setup-2tall setup-button",
            )
            yield Button(
                "Save File",
                variant="success",
                id="setup-text-save-button",
                classes="setup-button",
            )
            yield Button(
                "Load from Disk",
                variant="primary",
                id="setup-text-load-button",
                classes="setup-button",
            )
