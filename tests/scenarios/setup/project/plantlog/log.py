"""The watering log: a JSON file that maps plant names to their schedule."""
import json
from datetime import date
from pathlib import Path


class LogError(Exception):
    """A request the log cannot carry out; the message is for the user."""


def load(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, plants: dict) -> None:
    path.write_text(json.dumps(plants, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def add(plants: dict, name: str, every: int, today: date) -> None:
    if name in plants:
        raise LogError(f"{name} is already in the log")
    if every < 1:
        raise LogError("--every must be at least 1")
    plants[name] = {"every": every, "watered": today.isoformat()}


def water(plants: dict, name: str, on: date, today: date) -> None:
    if name not in plants:
        raise LogError(f"no plant called {name}")
    if on > today:
        raise LogError("the date is in the future")
    plants[name]["watered"] = on.isoformat()


def due(plants: dict, today: date) -> list:
    """Return (name, days overdue) for plants due today or earlier, worst first."""
    result = []
    for name, plant in plants.items():
        overdue = (today - date.fromisoformat(plant["watered"])).days - plant["every"]
        if overdue >= 0:
            result.append((name, overdue))
    return sorted(result, key=lambda item: -item[1])
