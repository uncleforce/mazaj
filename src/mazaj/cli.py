"""Command-line interface for mazaj."""

from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from mazaj.alerts import alert
from mazaj.teas import get_tea, load_teas
from mazaj.timer import countdown

app = typer.Typer(
    help="mazaj: a tiny tea timer for your terminal.",
    no_args_is_help=True,  # plain `mazaj` shows help instead of doing nothing
)
console = Console()
# Errors go to stderr, so they still show up if someone redirects normal output.
err_console = Console(stderr=True)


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


@app.command()
def start(
    tea: Annotated[str, typer.Argument(help="Name of the tea, e.g. black.")],
    minutes: Annotated[
        float | None,
        typer.Option("--minutes", "-m", help="Brew for this many minutes instead."),
    ] = None,
) -> None:
    """Start a countdown for a tea."""
    found = get_tea(tea)
    if found is None:
        available = ", ".join(load_teas())
        err_console.print(f"[red]Unknown tea:[/red] {tea}")
        err_console.print(f"Available teas: {available}")
        raise typer.Exit(code=1)

    brew_minutes = found.minutes if minutes is None else minutes
    if brew_minutes <= 0:
        err_console.print("[red]Minutes must be more than 0.[/red]")
        raise typer.Exit(code=1)

    # Whole seconds keep the countdown simple (0.1 * 60 is 6.000000000000001
    # in floating point). At least 1 second, so tiny values still run.
    total_seconds = max(1, round(brew_minutes * 60))

    console.print(f"Boil water to [bold]{found.temperature}°C[/bold].")
    try:
        countdown(total_seconds, f"Brewing {found.name}", console=console)
    except KeyboardInterrupt:
        console.print("\n[yellow]Timer stopped.[/yellow]")
        # 130 is the usual exit code for "stopped with Ctrl+C".
        raise typer.Exit(code=130)

    console.print(f"[green]Your {found.name} tea is ready! 🍵[/green]")
    alert("mazaj", f"Your {found.name} tea is ready! 🍵")
