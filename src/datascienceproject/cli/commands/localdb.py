import time

import typer
from rich import print

from ..panels import *
from ...db_control import db_status

localdb_cmd: typer.Typer = typer.Typer()


@localdb_cmd.command()
def start() -> None:
	print("Database starting...")
	time.sleep(3)
	print("Database started!")

@localdb_cmd.command()
def stop() -> None:
	print("Database stopping...")
	time.sleep(3)
	print("Database stopped!")

@localdb_cmd.command()
def status() -> None:
	status_code: int = db_status()
	match status_code:
		case 0:
			print(OKPanel("Database is running!", subtitle=f"Exit code: {status_code}"))
		case 3:
			print(WarningPanel("Database is [red]NOT[/red] running!", subtitle=f"Exit code: {status_code}"))
		case 4:
			print(ErrorPanel("PGDATA is inaccessible or invalid!", subtitle=f"Exit code: {status_code}"))
		case _:
			typer.Exit(code=status_code)
