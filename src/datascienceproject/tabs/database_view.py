import asyncio

from textual.app import ComposeResult
from textual.widgets import DataTable, Static, TabbedContent, TabPane

from ..db_control import DBClient


class DBViewTab(Static):
	def __init__(self, client: DBClient, *args, **kwargs) -> None:
		super().__init__(*args, **kwargs)
		self.client = client

		self._tables: dict[str, DataTable] = {}

	def compose(self) -> ComposeResult:
		yield TabbedContent(id="db-tabs")

	async def on_mount(self) -> None:
		asyncio.create_task(self._wait_for_connection())

	async def on_tabbed_content_tab_activated(
			self,
			message: TabbedContent.TabActivated,
	) -> None:
		tab_name: str = str(message.tab.label)
		dt = self._tables.get(tab_name)
		if not dt:
			return

		await self._load_table(tab_name, dt)

	async def _wait_for_connection(self) -> None:
		await self.client.connected_event.wait()
		await self._create_tabs()

	async def _create_tabs(self) -> None:
		tables: list[str] | None = await self.client.fetch_tables()

		if not tables:
			return

		tabbed_content: TabbedContent = self.query_one("#db-tabs", TabbedContent)

		for table in tables:
			dt: DataTable = DataTable(id=f"dt-{table}")
			self._tables[table] = dt

			tab: TabPane = TabPane(table, dt, id=f"{table}-tab")
			await tabbed_content.add_pane(tab)
			asyncio.create_task(self._load_table(table, dt))

	async def _load_table(self, table: str, dt: DataTable) -> None:
		data = await self.client.fetch_rows(table)

		if not data["columns"] or not data["rows"]:
			return

		dt.clear(columns=True)

		for col in data["columns"]:
			dt.add_column(col)

		dt.add_rows(data["rows"])
		dt.refresh()
