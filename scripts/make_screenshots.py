import io
import tempfile
from pathlib import Path

from rich.console import Console
from rich.terminal_theme import MONOKAI

from mazaj import cli, teas
from mazaj.timer import countdown

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "images"


def recording_console() -> Console:
    return Console(record=True, width=64, file=io.StringIO())


def save(console: Console, filename: str, title: str) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    console.save_svg(str(OUT_DIR / filename), title=title, theme=MONOKAI)
    print(f"saved docs/images/{filename}")


def shot_list() -> None:
    console = recording_console()
    console.print("[dim]$[/dim] mazaj list")
    cli.console = console
    cli.list_teas()
    save(console, "list.svg", "mazaj list")


class _Pause(Exception):
    pass


def shot_brewing() -> None:
    console = recording_console()
    console.print("[dim]$[/dim] mazaj start green")
    cli.console = console

    seconds_slept = 0

    def sleep_then_pause(_seconds: float) -> None:
        nonlocal seconds_slept
        seconds_slept += 1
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
    cli.alert = lambda title, message: None
    cli.record_cup = lambda tea, seconds: False
    cli.start("karak", None)
    save(console, "ready.svg", "mazaj start karak")


if __name__ == "__main__":
    empty_dir = Path(tempfile.mkdtemp())
    teas.user_teas_path = lambda: empty_dir / "teas.json"
    shot_list()
    shot_brewing()
    shot_ready()
