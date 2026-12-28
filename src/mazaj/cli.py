from datetime import date
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from mazaj.alerts import alert
from mazaj.history import HistoryFileError, load_history, record_cup, summarize
from mazaj.teas import (
    TeaFileError,
    add_tea,
    get_tea,
    load_builtin_teas,
    load_teas,
    load_user_teas,
    remove_tea,
)
from mazaj.timer import countdown

app = typer.Typer(
    help="mazaj: a tiny tea timer for your terminal.",
    no_args_is_help=True,
)
console = Console()
err_console = Console(stderr=True)


@app.callback()
def main() -> None:
    """mazaj: a tiny tea timer for your terminal."""


@app.command("list")
def list_teas() -> None:
    """Show the available teas."""
    table = Table(title="Teas")
    table.add_column("Tea", style="bold")
    table.add_column("Minutes", justify="right")
    table.add_column("Water (°C)", justify="right")
    table.add_column("Source")

    builtin = load_builtin_teas()
    yours = load_user_teas()
    for tea in {**builtin, **yours}.values():
        table.add_row(
            tea.name,
            f"{tea.minutes:g}",
            str(tea.temperature),
            _source(tea.name, builtin, yours),
        )

    console.print(table)


def _source(name: str, builtin: dict, yours: dict) -> str:
    if name not in yours:
        return "built-in"
    if name in builtin:
        return "[cyan]yours[/cyan] (replaces built-in)"
    return "[cyan]yours[/cyan]"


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

    total_seconds = max(1, round(brew_minutes * 60))

    console.print(f"Boil water to [bold]{found.temperature}°C[/bold].")
    try:
        countdown(total_seconds, f"Brewing {found.name}", console=console)
    except KeyboardInterrupt:
        console.print("\n[yellow]Timer stopped.[/yellow]")
        raise typer.Exit(code=130)

    console.print(f"[green]Your {found.name} tea is ready! 🍵[/green]")
    try:
        record_cup(found.name, total_seconds)
    except OSError:
        err_console.print("[yellow]Could not save this cup to your history.[/yellow]")
    alert("mazaj", f"Your {found.name} tea is ready! 🍵")


@app.command()
def add(
    name: Annotated[str, typer.Argument(help="Name of the tea, e.g. mint.")],
    minutes: Annotated[float, typer.Argument(help="Brewing time in minutes.")],
    temperature: Annotated[
        int, typer.Argument(help="Water temperature in °C.")
    ] = 100,
) -> None:
    """Add your own tea, or change one."""
    key = name.strip().lower()
    was_builtin = key in load_builtin_teas()
    was_yours = key in load_user_teas()

    try:
        tea = add_tea(name, minutes, temperature)
    except ValueError as error:
        err_console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1)

    details = f"{tea.name}: {tea.minutes:g} min at {tea.temperature}°C."
    if was_yours:
        console.print(f"[green]Updated[/green] {details}")
    elif was_builtin:
        console.print(f"[green]Added[/green] {details} It replaces the built-in {tea.name}.")
    else:
        console.print(f"[green]Added[/green] {details}")


@app.command()
def remove(
    name: Annotated[str, typer.Argument(help="Name of a tea you added.")],
) -> None:
    """Remove a tea you added."""
    try:
        tea = remove_tea(name)
    except ValueError as error:
        err_console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=1)

    console.print(f"[green]Removed[/green] {tea.name}.")
    builtin = load_builtin_teas().get(tea.name)
    if builtin is not None:
        console.print(
            f"The built-in {tea.name} is back: "
            f"{builtin.minutes:g} min at {builtin.temperature}°C."
        )


@app.command()
def stats() -> None:
    """Show how many cups you made."""
    cups = load_history()
    if not cups:
        console.print("No cups yet. Make your first one with: mazaj start karak")
        return

    summary = summarize(cups, date.today())
    label = "Favorite tea" if len(summary.favorites) == 1 else "Favorite teas"
    console.print(f"Cups today: {summary.today}")
    console.print(f"Cups this week: {summary.this_week}")
    console.print(f"Cups in total: {summary.total}")
    console.print(f"{label}: [bold]{', '.join(summary.favorites)}[/bold]")

    table = Table(title="Your cups")
    table.add_column("Tea", style="bold")
    table.add_column("Cups", justify="right")
    for tea, count in summary.by_tea:
        table.add_row(tea, str(count))
    console.print(table)


def run() -> None:
    try:
        app()
    except (TeaFileError, HistoryFileError) as error:
        err_console.print(f"[red]{error}[/red]", soft_wrap=True)
        err_console.print("Fix the file or delete it to start over.")
        raise SystemExit(1)
