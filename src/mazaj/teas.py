"""Load the built-in teas and look them up by name."""

import json
from dataclasses import dataclass
from importlib import resources


@dataclass(frozen=True)
class Tea:
    """One kind of tea and how to brew it."""

    name: str
    minutes: float
    temperature: int  # water temperature in Celsius


def load_teas() -> dict[str, Tea]:
    """Read teas.json from inside the package and return teas keyed by name."""
    # importlib.resources finds the file even after mazaj is installed
    # with pip, wherever Python puts it on disk.
    text = resources.files("mazaj").joinpath("teas.json").read_text(encoding="utf-8")
    return {item["name"]: Tea(**item) for item in json.loads(text)}


def get_tea(name: str) -> Tea | None:
    """Return the tea with this name (case-insensitive), or None if unknown."""
    return load_teas().get(name.strip().lower())
