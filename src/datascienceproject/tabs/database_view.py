import asyncio

from textual.app import ComposeResult
from textual.widgets import DataTable, Static, TabbedContent, TabPane

from ..db_control import ConnectionContextManager


class DBViewTab(Static):
	def compose(self) -> ComposeResult:
		yield TabbedContent(id="db-tabs")

	async def on_mount(self) -> None:
		self.call_after_refresh(self._create_tabs)

	async def _create_tabs(self) -> None:
		tables: list[str] | None = await asyncio.create_task(asyncio.to_thread(self._get_table_names))
		if tables is None:
			return

		tabbed_content: TabbedContent = self.query_one("#db-tabs", TabbedContent)

		for table in tables:
			dt: DataTable = DataTable(id=f"dt-{table}")
			await tabbed_content.add_pane(TabPane(table, dt, id=f"{table}-tab"))

	async def _load_table(self, table: str, dt: DataTable) -> None:
		...

	@staticmethod
	def _get_table_names() -> list[str] | None:
		with ConnectionContextManager() as con:
			cur = con.cursor()
			cur.execute(
				"""
				SELECT table_name
				FROM information_schema.tables
				WHERE table_schema = 'public'
					AND table_type = 'BASE TABLE';
				"""
			)
			return [row[0] for row in cur.fetchall()]
		return None

	def _fetch_rows(self, table: str):
		...

