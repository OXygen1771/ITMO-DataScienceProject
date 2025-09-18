from collections.abc import Callable

from dotenv import load_dotenv
import os

import asyncio

import psycopg2
from psycopg2 import sql
from psycopg2.pool import ThreadedConnectionPool


class DBClient:
	def __init__(
		self,
		minconn: int = 1,
		maxconn: int = 3,
		retry_delay: float = 5.0,
		connection_check_interval: float = 10.0,
	) -> None:
		self.minconn = minconn
		self.maxconn = maxconn
		self.retry_delay = retry_delay
		self.connection_check_interval = connection_check_interval

		load_dotenv()

		env_var_names: dict[str, str] = {
			"host": "DATABASE_HOST",
			"port": "DATABASE_PORT",
			"user": "DATABASE_USER",
			"password": "DATABASE_PASSWORD",
			"dbname": "DATABASE_NAME",
		}

		local: bool = os.getenv("USE_LOCAL_DB").lower() == "true"

		if local:
			for k, v in env_var_names.items():
				env_var_names[k] = "L" + v

		self.credentials: dict[str, str] = {
			k: os.getenv(v) for k, v in env_var_names.items()
		}
		self.pool: ThreadedConnectionPool | None = None
		self.connected_event: asyncio.Event = asyncio.Event()

		self._status_callbacks: list[Callable[[bool], None]] = []

		self._connect_task: asyncio.Task = asyncio.create_task(self._ensure_pool())
		self._healthcheck_task: asyncio.Task = asyncio.create_task(self._healthcheck())

	async def _ping(self) -> None:
		def _ping_sync():
			with self._get_conn() as conn, conn.cursor() as cur:
				cur.execute("SELECT 1")
				return cur.fetchone()[0]

		try:
			await asyncio.to_thread(_ping_sync)
			if not self.connected_event.is_set():
				self.connected_event.set()
				for callback in self._status_callbacks:
					callback(True)
		except Exception as e:
			if self.connected_event.is_set():
				self.connected_event.clear()
				for callback in self._status_callbacks:
					callback(False)
			raise e

	async def _ensure_pool(self) -> None:
		while self.pool is None:
			try:
				conn = psycopg2.connect(**self.credentials, async_=True)
				conn.close()
				self.pool = ThreadedConnectionPool(
					minconn=self.minconn,
					maxconn=self.maxconn,
					**self.credentials,
				)
				await self._ping()
			except:
				await asyncio.sleep(self.retry_delay)

	async def _healthcheck(self) -> None:
		await self.connected_event.wait()
		while True:
			await asyncio.sleep(self.connection_check_interval)

			try:
				await self._ping()
			except Exception:
				self._close_pool()

	def _close_pool(self) -> None:
		if self.pool is not None:
			try:
				self.pool.closeall()
			except Exception as e:
				raise e
			finally:
				self.pool = None

		asyncio.create_task(self._ensure_pool())

	def _get_conn(self) -> psycopg2.extensions.connection:
		return self.pool.getconn()

	def _put_conn(self, conn: psycopg2.extensions.connection) -> None:
		self.pool.putconn(conn)

	def register_status_callback(self, callback: Callable[[bool], None]) -> None:
		self._status_callbacks.append(callback)

	async def fetch_tables(self) -> list[str] | None:
		def _fetch_tables_sync() -> list[str] | None:
			conn: psycopg2.extensions.connection = self._get_conn()
			cur: psycopg2.extensions.cursor = conn.cursor()

			cur.execute("""
					SELECT table_name
					FROM information_schema.tables
					WHERE table_schema = 'public'
					AND table_type = 'BASE TABLE';
				""")

			tables: list[str] | None = [row[0] for row in cur.fetchall()]
			cur.close()
			self._put_conn(conn)
			return tables

		return await asyncio.to_thread(_fetch_tables_sync)

	async def fetch_rows(self, table: str):
		def _fetch_rows_sync():
			conn: psycopg2.extensions.connection = self._get_conn()
			cur: psycopg2.extensions.cursor = conn.cursor()

			query: sql.Composed = sql.SQL("SELECT * FROM {table}").format(table=sql.Identifier(table))
			cur.execute(query)

			columns = [desc[0] for desc in cur.description]
			rows = cur.fetchall()
			cur.close()
			self._put_conn(conn)

			return {"columns": columns, "rows": rows}

		return await asyncio.to_thread(_fetch_rows_sync)

