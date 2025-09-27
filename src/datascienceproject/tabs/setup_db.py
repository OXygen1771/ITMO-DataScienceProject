import logging
from pathlib import Path

from textual import on, work
from textual.app import ComposeResult
from textual.containers import Grid
from textual.reactive import reactive
from textual.widgets import Button, Select, Static, TextArea

from ..screens import ConfirmModal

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
    file_content_original_hash: reactive[int | None] = reactive(None)

    async def on_mount(self) -> None:
        selector: Select = self.query_one(Select)

        logger.debug(
            "Populating selector options with files from path: %s",
            self.DB_SETUP_DATA_VALUES,
        )

        # Populate selector options with all the txt files
        self.call_after_refresh(
            selector.set_options,
            ((f.name, f.name) for f in self.DB_SETUP_DATA_VALUES.glob("*.tsv")),
        )

    def compose(self) -> ComposeResult:
        with Grid(id="setup-window"):
            yield Static(
                "Here you can edit the sources for data generation.",
                id="setup-label",
                classes="setup-2wide",
            )

            yield TextArea(id="setup-textarea")  # On the right side

            yield Select(
                options=[],
                prompt="Select the file to edit",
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

    @staticmethod
    async def read_file_from_disk(file: Path) -> str:
        """Read specified file from disk and return its contents

        :param file: Path to the file
        :type file: Path
        :return: Content of file
        :rtype: str
        """

        with open(file, "r", encoding="utf-8") as f:
            return f.read()

    @staticmethod
    async def write_to_file(file: Path, contents: str) -> None:
        """Write content to specified file

        :param file: Path to the file
        :type file: Path
        :param contents: Content to write
        :type contents: str
        """

        with open(file, "w", encoding="utf-8") as f:
            f.write(contents)

    @on(Select.Changed)
    @work
    async def open_in_textarea(self, message: Select.Changed) -> None:
        """Open the selected file in the TextArea"""

        # No option selected - do not change the file
        if message.value == Select.BLANK:
            return

        if self.selected_file is not None and self.selected_file != message.value:
            logger.debug(
                "User wants to change file from %s to %s",
                self.selected_file,
                message.value,
            )
            if self.file_content_original_hash == hash(self.query_one(TextArea).text):
                logger.debug("File hasn't changed, can switch safely")

            elif await self.app.push_screen_wait(
                ConfirmModal(
                    "Are you sure you want to open another file? The changes in the current file "
                    "[bold $error]will be discarded[/bold $error]!",
                    "Save file and open",
                    "Discard changes and open",
                )
            ):
                self.save_text()

        self.selected_file = message.value
        path: Path = self.DB_SETUP_DATA_VALUES / str(self.selected_file)

        logger.debug("Opening file: %s", path)

        try:
            self.file_content = await self.read_file_from_disk(path)

            textarea: TextArea = self.query_one(TextArea)
            textarea.text = self.file_content
            self.file_content_original_hash = hash(self.file_content)

            logger.debug(
                "Opened file successfully! Hash: %s", self.file_content_original_hash
            )

        except Exception as e:
            logger.exception("Failed to open file %s: %s", path, e)

    @on(Button.Pressed, "#setup-text-save-button")
    @work
    async def save_text(self, message: Button.Pressed | None = None) -> None:
        """Save the contents of TextArea back to the original file"""

        logger.debug("Save button pressed...")

        if self.selected_file is None:
            logger.debug("No file selected, skipping save")
            return

        text: str = self.query_one(TextArea).text
        textarea_hash: int = hash(text)

        # We assume the file hasn't been changed
        new_file_hash: int = textarea_hash
        path: Path = self.DB_SETUP_DATA_VALUES / str(self.selected_file)
        try:
            # Check the file for changes
            new_file_hash = hash(await self.read_file_from_disk(path))
        except FileNotFoundError:
            logger.info("Original file has been deleted, definitely saving")
            await self.write_to_file(path, text)
            self.file_content_original_hash = textarea_hash
            return

        # If the file hasn't been edited at all
        if (
            textarea_hash == self.file_content_original_hash
            and textarea_hash == new_file_hash
        ):
            logger.debug("File has not changed, skipping save")
            self.notify(
                f"File {self.selected_file} saved!",
                title=self.selected_file,
                severity="information",
            )
            self.file_content_original_hash = textarea_hash
            return

        if new_file_hash != self.file_content_original_hash:
            logger.debug("Original file has been edited externally. Prompting user...")

            if await self.app.push_screen_wait(
                ConfirmModal(
                    "[bold $error]Warning![/bold $error] The contents of the file have been changed externally! "
                    "Do you really want to save? This [bold]will overwrite[/bold] the external changes.",
                    "Yes, overwrite the file",
                    "Do not save",
                )
            ):
                logger.info("User decided to overwrite the file!")
            else:
                logger.debug("User decided not to save the file")
                return

        # Finally, we save the file and update the hash
        await self.write_to_file(path, text)
        self.file_content_original_hash = textarea_hash
        logger.info("Saved file %s successfully!", path)

        self.notify(
            f"File {self.selected_file} saved!",
            title=self.selected_file,
            severity="information",
        )

    @on(Button.Pressed, "#setup-text-load-button")
    @work
    async def load_text(self, message: Button.Pressed | None = None) -> None:
        """Load the contents of selected file from disk to the TextArea"""

        logger.debug("Load button pressed...")

        if self.selected_file is None:
            logger.debug("No file selected, skipping load")
            return

        textarea: TextArea = self.query_one(TextArea)
        textarea_hash: int = hash(textarea.text)

        # We assume the file hasn't been changed
        new_file_hash: int = textarea_hash
        path: Path = self.DB_SETUP_DATA_VALUES / str(self.selected_file)
        try:
            # Check the file for changes
            content = await self.read_file_from_disk(path)
            new_file_hash = hash(content)
        except FileNotFoundError:
            logger.info(
                "Original file has been deleted, aborting load and writing it instead"
            )
            await self.write_to_file(path, textarea.text)
            self.notify(
                "Couldn't find the specified file, saved the current input area instead!",
                title="File not found!",
                severity="warning",
            )

            return

        if new_file_hash != textarea_hash:
            logger.debug("Original file has been edited externally. Prompting user...")
            if await self.app.push_screen_wait(
                ConfirmModal(
                    "[bold $error]Warning![/bold $error] The contents of the file have been changed externally! "
                    "Do you really want to load it from disk? This [bold]will overwrite[/bold] your changes to the file.",
                    "Yes, overwrite my changes",
                    "Do not load from disk",
                )
            ):
                logger.info("User decided to overwrite the file!")
            else:
                logger.debug("User decided not to load the file!")
                return

        # Finally, we load the file and update the hash
        textarea.text = content
        self.file_content_original_hash = new_file_hash
        logger.info("Loaded file %s successfully!", path)

        self.notify(
            f"Loaded file {self.selected_file} from disk successfully!",
            title=self.selected_file,
            severity="information"
        )
