"""Command-line interface for mazaj."""

import typer
from rich.console import Console
from rich.table import Table

from mazaj.teas import load_teas

app = typer.Typer(
    help="mazaj: a tiny tea timer for your terminal.",
    no_args_is_help=True,  # plain `mazaj` shows help instead of doing nothing
)
console = Console()


@app.callback()
def main() -> None:
    """mazaj: a tiny tea timer for your terminal."""
    # An empty callback tells Typer this app has sub-commands. Without it,
    # an app with a single command runs that command directly, and
    # `mazaj list` would fail with "unexpected extra argument".


@app.command("list")
def list_teas() -> None:
    """Show the available teas."""
    table = Table(title="Teas")
    table.add_column("Tea", style="bold")
    table.add_column("Minutes", justify="right")
    table.add_column("Water (°C)", justify="right")

    for tea in load_teas().values():
        # :g prints 4 instead of 4.0, and 2.5 stays 2.5
        table.add_row(tea.name, f"{tea.minutes:g}", str(tea.temperature))

    console.print(table)
