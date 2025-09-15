from dotenv import load_dotenv
import os

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, TabbedContent, TabPane

from datascienceproject.tabs import DBViewTab

load_dotenv()

class DBApp(App):
	"""TUI app with tabs to control the database and use the taxi service.
	"""

	TITLE = "ITMO Data Science Project"

	BINDINGS = [
		("q", "quit", "Выход"),
	]
	CSS_PATH = "styles/grid.tcss"

	def compose(self) -> ComposeResult:
		yield Header()
		yield Footer()

		with TabbedContent(id="all-tabs"):
			if os.getenv('USE_LOCAL_DB').lower() == 'true':
				from .tabs import LocalDBTab
				with TabPane("Local DB", classes="tab", id="localdb-tab"):
					yield LocalDBTab()

			with TabPane("DB View", classes="tab", id="dbview-tab"):
				yield DBViewTab()

	def on_mount(self):
		self.theme = "catppuccin-mocha"
