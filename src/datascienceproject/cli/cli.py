import typer

from dotenv import load_dotenv
import os

from .commands import query

load_dotenv()

cli: typer.Typer = typer.Typer()

# Add commands
cli.add_typer(query.query_cmd, name="query")

# Add command for local db only if the setting is set
if os.getenv("USE_LOCAL_DB"):
	from .commands import localdb_cmd
	cli.add_typer(localdb_cmd, name="localdb")


def main() -> None:
	cli()
