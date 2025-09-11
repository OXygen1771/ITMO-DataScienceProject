import typer

from .commands import db_cmd

cli: typer.Typer = typer.Typer()

# Add commands
cli.add_typer(db_cmd, name="db")


def main() -> None:
	cli()
