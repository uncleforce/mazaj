import json
import re
from dataclasses import asdict, dataclass
from importlib import resources
from pathlib import Path

import typer

NAME_PATTERN = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


@dataclass(frozen=True)
class Tea:
    name: str
    minutes: float
    temperature: int


class TeaFileError(Exception):
    pass


def user_teas_path() -> Path:
    return Path(typer.get_app_dir("mazaj")) / "teas.json"


def _parse(text: str) -> dict[str, Tea]:
    return {item["name"]: Tea(**item) for item in json.loads(text)}


def load_builtin_teas() -> dict[str, Tea]:
    text = resources.files("mazaj").joinpath("teas.json").read_text(encoding="utf-8")
    return _parse(text)


def load_user_teas() -> dict[str, Tea]:
    path = user_teas_path()
    if not path.exists():
        return {}
    try:
        return _parse(path.read_text(encoding="utf-8"))
    except (ValueError, KeyError, TypeError) as error:
        raise TeaFileError(f"Could not read your teas file: {path}") from error


def save_user_teas(teas: dict[str, Tea]) -> None:
    path = user_teas_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [asdict(tea) for tea in teas.values()]
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def load_teas() -> dict[str, Tea]:
    return {**load_builtin_teas(), **load_user_teas()}


def get_tea(name: str) -> Tea | None:
    return load_teas().get(name.strip().lower())


def add_tea(name: str, minutes: float, temperature: int = 100) -> Tea:
    name = name.strip().lower()
    if not NAME_PATTERN.fullmatch(name):
        raise ValueError("Tea names can only use English letters, numbers, and dashes.")
    if minutes <= 0:
        raise ValueError("Minutes must be more than 0.")
    if not 1 <= temperature <= 100:
        raise ValueError("Temperature must be between 1 and 100°C.")
    if float(minutes).is_integer():
        minutes = int(minutes)

    tea = Tea(name=name, minutes=minutes, temperature=temperature)
    teas = load_user_teas()
    teas[name] = tea
    save_user_teas(teas)
    return tea


def remove_tea(name: str) -> Tea:
    name = name.strip().lower()
    teas = load_user_teas()
    if name not in teas:
        if name in load_builtin_teas():
            raise ValueError(f"{name} is a built-in tea and can't be removed.")
        raise ValueError(f"No tea named {name}.")

    removed = teas.pop(name)
    save_user_teas(teas)
    return removed
