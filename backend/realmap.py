"""L&T South City's roofs, for the flat satellite map in the real examples."""

import json
from pathlib import Path

from backend.numbers import FLOOR_HEIGHT_M, GUESSED_FLOORS

BUILDINGS_FILE = Path(__file__).parent.parent / "data" / "southcity.json"


def load_buildings():
    """Each building with its height. If the map has no floor count, we guess."""
    buildings = json.loads(BUILDINGS_FILE.read_text())["buildings"]
    for building in buildings:
        building["height"] = (building["floors"] or GUESSED_FLOORS) * FLOOR_HEIGHT_M
    return buildings
