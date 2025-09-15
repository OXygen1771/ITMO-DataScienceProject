from textual.widgets import Static

from ..db_control import DBClient

class ConnectionStatus(Static):
	def __init__(self, client: DBClient, *args, **kwargs) -> None:
		self.connected_text: dict[bool, str] = {
			True: "[green]✓ Connected[/green]",
			False: "[red]✕ Not connected[/red]"
		}

		super().__init__(content=self.connected_text[False], *args, **kwargs)
		self.client = client
		client.register_status_callback(self._on_status_change)

	def _on_status_change(self, connected: bool) -> None:
		self.update(self.connected_text[connected])
		self.notify(self.content, severity="information" if connected else "error")
