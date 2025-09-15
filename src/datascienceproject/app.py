from dotenv import load_dotenv
import os

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Label, TabbedContent, TabPane

load_dotenv()

class DBApp(App):
	TITLE = "ITMO Data Science Project"

	BINDINGS = [
		("q", "quit", "Выход"),
	]
	CSS_PATH = "grid.tcss"

	def compose(self) -> ComposeResult:
		yield Header()
		yield Footer()

		with TabbedContent():
			if os.getenv('USE_LOCAL_DB').lower() == 'true':
				from .tabs import LocalDBTab
				with TabPane("Local DB", classes="tab", id="localdb-tab"):
					yield LocalDBTab()

	def on_mount(self):
		self.theme = "catppuccin-mocha"
