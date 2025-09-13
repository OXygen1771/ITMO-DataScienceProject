import time

import typer
from rich import print

from ..panels import *
from ...db_control import *

localdb_cmd: typer.Typer = typer.Typer(
	help="Control the local Postgres database."
)


@localdb_cmd.command()
def start() -> None:
	"""
	Start a local Postgres database process with a specified PG_CTL and PGDATA variables.
	"""
	if is_running():
		print(ErrorPanel("Database is already running. Re-running is not yet supported."))
		return

	status_code: int | Exception = db_start()
	match status_code:
		case 0:
			print(OKPanel("Database started successfully in specified PGDATA.", subtitle=f"Exit code: {status_code}"))
		case _:
			text = f"An unexpected error occurred!"
			text += "" if type(status_code) is int else f"\n[bold red]Error[/bold red]:\n{status_code}"
			subtitle = f"Exit code: {status_code}" if type(status_code) is int else None
			print(ErrorPanel(text, subtitle=subtitle))
			raise typer.Exit(code=status_code)


@localdb_cmd.command()
def stop() -> None:
	"""
	Stop an already running local Postgres database process.
	"""
	if not is_running():
		print(ErrorPanel("Database is currently not running."))

	status_code: int | Exception = db_stop()
	match status_code:
		case 0:
			print(OKPanel("Database stopped successfully.", subtitle=f"Exit code: {status_code}"))
		case _:
			print(ErrorPanel(f"An unexpected error occurred!\n[bold red]Error[/bold red]:\n{status_code}"))
			raise typer.Exit(code=status_code)


@localdb_cmd.command()
def status() -> None:
	"""
	Check the status of the local Postgres database process.
	"""
	status_code: int | Exception = db_status()
	match status_code:
		case 0:
			print(OKPanel("Database is running!", subtitle=f"Exit code: {status_code}"))
		case 3:
			print(WarningPanel("Database is [red]NOT[/red] running!", subtitle=f"Exit code: {status_code}"))
		case 4:
			print(ErrorPanel("PGDATA is inaccessible or invalid!", subtitle=f"Exit code: {status_code}"))
		case _:
			text = f"An unexpected error occurred!"
			text += "" if type(status_code) is int else f"\n[bold red]Error[/bold red]:\n{status_code}"
			subtitle = f"Exit code: {status_code}" if type(status_code) is int else None
			print(ErrorPanel(text, subtitle=subtitle))
			raise typer.Exit(code=status_code)
