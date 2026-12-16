"""Loads the 20 flats in our demo building. The data is made up by us."""

from pathlib import Path

import pandas as pd

FLATS_FILE = Path(__file__).parent.parent / "data" / "flats.csv"


def load_flats():
    """Return one row per flat: size, monthly electricity use, allowed load."""
    return pd.read_csv(FLATS_FILE, dtype={"flat": str})


def biggest_shared_plant_kw(flats):
    """The rules cap a shared plant at the flats' combined sanctioned load."""
    return int(flats["sanctioned_load_kw"].sum())
