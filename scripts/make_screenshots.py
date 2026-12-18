"""Regenerate the terminal screenshots used in the README.

Run from the project root, inside the virtual environment:

    python scripts/make_screenshots.py

It runs the real mazaj commands, records what they print with rich, and
saves each recording as an SVG image in docs/images/.
"""

import io
from pathlib import Path

from rich.console import Console
from rich.terminal_theme import MONOKAI

from mazaj import cli
from mazaj.timer import countdown

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "images"


def recording_console() -> Console:
    # record=True keeps everything printed so we can export it.
    # file=StringIO stops it from also printing to your real terminal.
    return Console(record=True, width=64, file=io.StringIO())


def save(console: Console, filename: str, title: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    console.save_svg(str(OUT_DIR / filename), title=title, theme=MONOKAI)
    print(f"saved docs/images/{filename}")


def shot_list() -> None:
    console = recording_console()
    console.print("[dim]$[/dim] mazaj list")
    cli.console = console  # make the real command print into our recorder
    cli.list_teas()
    save(console, "list.svg", "mazaj list")


class _Pause(Exception):
    """Raised by the fake sleep to freeze the countdown halfway through."""


def shot_brewing() -> None:
    console = recording_console()
    console.print("[dim]$[/dim] mazaj start green")
    cli.console = console

    seconds_slept = 0

    def sleep_then_pause(_seconds: float) -> None:
        nonlocal seconds_slept
        seconds_slept += 1
        # Stop on the 72nd sleep. The bar was last updated after 71 seconds,
        # so the picture shows about 40% done with 01:49 left.
        if seconds_slept == 72:
            raise _Pause

    cli.countdown = lambda total, desc, console: countdown(
        total, desc, console=console, sleep=sleep_then_pause
    )
    try:
        cli.start("green", None)
    except _Pause:
        pass
    save(console, "brewing.svg", "mazaj start green")


def shot_ready() -> None:
    console = recording_console()
    console.print("[dim]$[/dim] mazaj start karak")
    cli.console = console
    cli.countdown = lambda total, desc, console: countdown(
        total, desc, console=console, sleep=lambda _seconds: None
    )
    cli.alert = lambda title, message: None  # no real sound or notification
    cli.start("karak", None)
    save(console, "ready.svg", "mazaj start karak")


if __name__ == "__main__":
    shot_list()
    shot_brewing()
    shot_ready()
