import time
from collections.abc import Callable

from rich.console import Console
from rich.progress import BarColumn, Progress, TextColumn


def format_time(seconds: int) -> str:
    minutes, secs = divmod(seconds, 60)
    return f"{minutes:02d}:{secs:02d}"


def countdown(
    total_seconds: int,
    description: str,
    console: Console | None = None,
    sleep: Callable[[float], None] = time.sleep,
) -> None:
    columns = (
        TextColumn("{task.description}"),
        BarColumn(),
        TextColumn("{task.fields[remaining]}"),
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
