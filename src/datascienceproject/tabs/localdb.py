from textual.app import ComposeResult
from textual.containers import CenterMiddle, Grid, Vertical
from textual.reactive import reactive
from textual.widgets import Button, Static

from ..db_control import async_db_status, db_start, db_stop
from ..widgets import LocalStatusText


class LocalDBTab(Static):
	"""Control the local Postgres database."""

	status: reactive[int | Exception] = reactive(3)
	running: reactive[bool] = reactive(False)

	def compose(self) -> ComposeResult:
		with Grid(classes="localdb-grid"):
			with Vertical(classes="localdb-status"):
				yield Static("Status", id="localdb-status-label")
				yield LocalStatusText(id="localdb-status-text").data_bind(LocalDBTab.status)

			with Vertical(classes="localdb-info"):
				yield Static("Database Info", id="localdb-info-label")
				yield Static("AAAA", id="localdb-info-text")

			with CenterMiddle(classes="localdb-switch"):
				yield Button(id="localdb-startstop-button")

	async def on_mount(self) -> None:
		self.call_after_refresh(self._setup_button)

	async def on_button_pressed(self, event: Button.Pressed):
		if self.query_one(Button).id != "localdb-startstop-button":
			return

		await self._refresh_status()

		if self.running:
			status_code: int | Exception = db_stop()
			match status_code:
				case 0:
					self.notify("Database stopped successfully!")
					self.running = False
					event.button.label = "Start"
				case _:
					self.notify(
						"An unexpected error occurred!\n" + str(status_code),
						severity="error",
					)
		else:
			status_code: int | Exception = db_start()
			match status_code:
				case 0:
					self.notify("Database started successfully!")
					self.running = True
					event.button.label = "Stop"
				case _:
					self.notify(
						"An unexpected error occurred!\n" + str(status_code),
						severity="error",
					)

		await self._update_button(event.button)

	async def _setup_button(self) -> None:
		button = self.query_one("#localdb-startstop-button", Button)
		button.active_effect_duration = 2

		await self._update_button(button)
		self.set_interval(20, self._refresh_status)

	async def _update_button(self, button: Button) -> None:
		"""Updates the button label and color.

		:param button: The button to update
		:type button: Button
		"""

		# TODO: Implement StatusDependent Button

		await self._refresh_status()
		if self.status == 0:
			self.running = True
			button.variant = "error"
			button.label = "■ Stop"
		else:
			self.running = False
			button.variant = "success"
			button.label = "▶ Start"

	async def _refresh_status(self) -> None:
		"""Refreshes reactive status variable based on db_status()."""

		self.status = await async_db_status()
