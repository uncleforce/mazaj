"""The countdown timer with a live progress bar."""

import time
from collections.abc import Callable

from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn


def format_time(seconds: int) -> str:
    """Format seconds as MM:SS, e.g. 245 -> '04:05'."""
    minutes, secs = divmod(seconds, 60)
    return f"{minutes:02d}:{secs:02d}"


def countdown(
    total_seconds: int,
    description: str,
    console: Console | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> None:
    """Count down from total_seconds to zero, updating a progress bar every second.

    `sleep` is a parameter so tests can pass a fake one and finish instantly
    instead of really waiting.
    """
    columns = (
        TextColumn("{task.description}"),
        BarColumn(),
        TextColumn("{task.fields[remaining]}"),  # our own MM:SS, see below
    )
    with Progress(*columns, console=console) as progress:
        task = progress.add_task(
            description, total=total_seconds, remaining=format_time(total_seconds)
        )
        for elapsed in range(1, total_seconds + 1):
            sleep(1)
            progress.update(
                task,
                completed=elapsed,
                remaining=format_time(total_seconds - elapsed),
            )
