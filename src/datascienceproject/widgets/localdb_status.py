from textual.reactive import reactive
from textual.widgets import Static
from textual.widget import Widget
from rich.text import Text

from ..db_control import async_db_status


class LocalStatusDependent(Widget):
	"""Base Textual Widget with reactive components to create widgets that rely
	on the local database status.
	"""

	status: reactive[int] = reactive(3)
	status_text: reactive[str] = reactive("Not running")
	status_colors: dict[int, str] = {
		0: "green",
		3: "red",
	}
	text_mapping: dict[int, str] = {
		0: "✓ Running!",
		3: "✕ Not running!",
	}

	async def on_mount(self) -> None:
		self.loading = True
		status_code: int | Exception = await async_db_status()
		self.loading = False

		if isinstance(status_code, Exception):
			self.status = 1
			self.status_text = str(status_code)

		self.status = status_code
		self.status_text = self.text_mapping.get(status_code, f"⚠ Код {status_code}")

	def watch_status(self, new_status: int) -> None:
		self.status_text = self.text_mapping.get(new_status, f"⚠ Код {new_status}")
		self.styles.color = self.status_colors.get(new_status, "white")

class LocalStatusText(Static, LocalStatusDependent):
	"""Custom widget that supports displaying database status"""

	status_colors: dict[int, str] = {
		0: "green",
		3: "red",
		4: "crimson",
	}
	text_mapping: dict[int, str] = {
		0: "✓ Running!",
		3: "✕ Not running!",
		4: "⚠ PGDATA inaccessible or invalid!",
	}

	async def on_mount(self) -> None:
		await super().on_mount()
		self.update(Text(
			self.status_text,
			style=self.status_colors.get(self.status, "white"),
		))

	def watch_status(self, new_status: int) -> None:
		super().watch_status(new_status)
		self.update(Text(
			self.status_text,
			style=self.status_colors.get(new_status, "white"),
		))

