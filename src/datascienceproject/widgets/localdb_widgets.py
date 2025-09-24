import logging

from textual.reactive import reactive
from textual.widgets import Static


logger = logging.getLogger(__name__)


class LocalStatusText(Static):
    """Custom widgets that displays local database status."""

    text_mapping: dict[bool, str] = {
        False: "✕ Not running :(",
        True: "✓ Running!",
    }

    running: reactive[bool] = reactive(False)
    status_text: str = text_mapping[False]

    async def on_mount(self) -> None:
        """Called when the application enters application mode."""
        self.call_after_refresh(self.update, self.status_text)

    def watch_running(self, new_running: bool) -> None:
        """Watcher for the running reactive attribute.

        :param new_running: New value for the running attribute
        :type new_running: bool
        """
        logger.debug("Updating LocalDB status text")
        self.status_text = self.text_mapping[new_running]
        self.update(self.status_text)
