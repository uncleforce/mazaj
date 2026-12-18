import json
from dataclasses import dataclass
from importlib import resources


@dataclass(frozen=True)
class Tea:
    name: str
    minutes: float
    temperature: int


def load_teas() -> dict[str, Tea]:
    text = resources.files("mazaj").joinpath("teas.json").read_text(encoding="utf-8")
    return {item["name"]: Tea(**item) for item in json.loads(text)}


def get_tea(name: str) -> Tea | None:
    return load_teas().get(name.strip().lower())
