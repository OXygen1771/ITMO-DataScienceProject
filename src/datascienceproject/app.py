import logging
import os

from dotenv import load_dotenv
from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Footer, Header, TabbedContent, TabPane

from datascienceproject.db_control import DBClient
from datascienceproject.tabs import DBViewTab, SetupDBTab, RiderTab
from datascienceproject.widgets import ConnectionStatus

logger = logging.getLogger(__name__)


class DBApp(App):
    """
    TUI app with tabs to control the database and use the taxi service.
    """

    TITLE = "ITMO Data Science Project"

    BINDINGS = [
        ("q", "quit", "Выход"),
    ]
    CSS_PATH = [
        "styles/app.tcss",
        "styles/localdb.tcss",
        "styles/dbview.tcss",
        "styles/setupdb.tcss",
        "styles/rider.tcss",
    ]

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        load_dotenv()

    def compose(self) -> ComposeResult:
        db_client: DBClient = DBClient()

        yield Header()

        with Vertical(id="main-window"):
            yield ConnectionStatus(db_client, id="connection-status")
            with TabbedContent(id="all-tabs"):
                with TabPane("Rider", classes="tab", id="rider-tab"):
                    yield RiderTab(db_client)

                if os.getenv("USE_LOCAL_DB").lower() == "true":
                    from .tabs import LocalDBTab as LocalDBTab

                    with TabPane("Local DB", classes="tab", id="localdb-tab"):
                        yield LocalDBTab()

                with TabPane("Set up DB", classes="tab", id="setupdb-tab"):
                    yield SetupDBTab()

                with TabPane("DB View", classes="tab", id="dbview-tab"):
                    yield DBViewTab(db_client)

        yield Footer()

    def on_mount(self):
        self.theme = "catppuccin-mocha"
