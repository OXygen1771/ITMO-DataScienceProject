import typer
from rich import print

from psycopg2 import sql

from ..panels import *
from ...db_control import ConnectionContextManager

query_cmd: typer.Typer = typer.Typer(
	help="Query the taxi database."
)


@query_cmd.command()
def select_all_tables():
	with ConnectionContextManager() as conn:
		if conn is None:
			print(ErrorPanel("Unable to connect to database"))
			# return

		with conn.cursor() as cursor:
			cursor.execute(
				sql.SQL("select * from information_schema.tables")
			)
			print(cursor.fetchall())
