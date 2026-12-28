import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import typer

MIN_SECONDS = 60


@dataclass(frozen=True)
class Cup:
    tea: str
    finished_at: datetime


class HistoryFileError(Exception):
    pass


def history_path() -> Path:
    return Path(typer.get_app_dir("mazaj")) / "history.jsonl"


def record_cup(tea: str, seconds: int, now: datetime | None = None) -> bool:
    if seconds < MIN_SECONDS:
        return False
    finished_at = now or datetime.now().astimezone()
    line = json.dumps({"tea": tea, "finished_at": finished_at.isoformat(timespec="seconds")})
    path = history_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as file:
        file.write(line + "\n")
    return True


def load_history() -> list[Cup]:
    path = history_path()
    if not path.exists():
        return []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        items = [json.loads(line) for line in lines if line.strip()]
        return [
            Cup(tea=item["tea"], finished_at=datetime.fromisoformat(item["finished_at"]))
            for item in items
        ]
    except (ValueError, KeyError, TypeError) as error:
        raise HistoryFileError(f"Could not read your history file: {path}") from error
