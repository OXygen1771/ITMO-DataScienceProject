from dotenv import load_dotenv
import os

from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Header, Footer, TabbedContent, TabPane

from datascienceproject.tabs import DBViewTab
from datascienceproject.widgets import ConnectionStatus
from datascienceproject.db_control import DBClient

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
		db_client: DBClient = DBClient()

		yield Header()

		with Vertical(id="main-window"):
			yield ConnectionStatus(db_client, id="connection-status")
			with TabbedContent(id="all-tabs"):
				if os.getenv('USE_LOCAL_DB').lower() == 'true':
					from .tabs import LocalDBTab
					with TabPane("Local DB", classes="tab", id="localdb-tab"):
						yield LocalDBTab()

				with TabPane("DB View", classes="tab", id="dbview-tab"):
					yield DBViewTab(db_client)

		yield Footer()

	def on_mount(self):
		self.theme = "catppuccin-mocha"
