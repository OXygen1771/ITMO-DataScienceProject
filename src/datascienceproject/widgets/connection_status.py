import logging

from textual.widgets import Static

from ..db_control import DBClient


logger = logging.getLogger(__name__)


class ConnectionStatus(Static):
    def __init__(self, client: DBClient, *args, **kwargs) -> None:
        self.connected_text: dict[bool, str] = {
            True: "✓ Connected",
            False: "✕ Not connected",
        }

        super().__init__(content=self.connected_text[False], *args, **kwargs)
        self.client = client
        client.register_status_callback(self._on_status_change)

    def _on_status_change(self, connected: bool) -> None:
        """Event handler for changing the display of connection status

        :param connected: True if the connection has been established, False otherwise
        :type connected: bool
        """

        logger.debug("Connection status changed! Changing status text!")

        if connected:
            self.add_class("connected")
        else:
            self.remove_class("connected")

        self.update(self.connected_text[connected])
        self.notify(self.content, severity="information" if connected else "error")
