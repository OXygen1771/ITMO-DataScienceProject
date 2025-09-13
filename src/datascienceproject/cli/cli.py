import typer

from dotenv import load_dotenv
import os

load_dotenv()

cli: typer.Typer = typer.Typer()

# Add commands

# Add command for local db only if the setting is set
if os.getenv("USE_LOCAL_DB"):
	from .commands import localdb_cmd
	cli.add_typer(localdb_cmd, name="localdb")


def main() -> None:
	cli()
