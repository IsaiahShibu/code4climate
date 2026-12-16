"""Saves votes in one small database file that every phone shares.

Votes are kept separately for each plant size, because changing the size
changes what every flat pays and gets.
"""

import os
import sqlite3
from pathlib import Path

import pandas as pd

CHOICES = ["Happy", "OK", "No"]

DEFAULT_FILE = Path(__file__).parent.parent / "votes.db"


def _open():
    """Open the votes file, making the table the first time."""
    # "timeout" makes a phone wait its turn if another one is saving.
    database = sqlite3.connect(os.environ.get("VOTES_FILE", DEFAULT_FILE), timeout=10)
    database.execute(
        """CREATE TABLE IF NOT EXISTS votes (
               plant_kw INTEGER, flat TEXT, split TEXT, choice TEXT,
               PRIMARY KEY (plant_kw, flat, split)
           )"""
    )
    return database


def save_vote(plant_kw, flat, choices):
    """Save one flat's answers, such as {"Equal": "No", ...}.

    Voting again replaces the flat's earlier answers, so no flat counts twice.
    """
    database = _open()
    with database:
        database.executemany(
            "INSERT OR REPLACE INTO votes VALUES (?, ?, ?, ?)",
            [(plant_kw, flat, split, choice) for split, choice in choices.items()],
        )
    database.close()


def load_votes(plant_kw):
    """Every saved answer for this plant size: flat, split, choice."""
    database = _open()
    votes = pd.read_sql_query(
        "SELECT flat, split, choice FROM votes WHERE plant_kw = ?",
        database,
        params=(plant_kw,),
    )
    database.close()
    return votes


def clear_votes(plant_kw):
    database = _open()
    with database:
        database.execute("DELETE FROM votes WHERE plant_kw = ?", (plant_kw,))
    database.close()


def count_votes(votes, splits):
    """One row per split, with how many flats said Happy, OK and No."""
    counts = pd.DataFrame(0, index=list(splits), columns=CHOICES)
    for split, choice in zip(votes["split"], votes["choice"]):
        if split in counts.index:
            counts.loc[split, choice] += 1
    return counts


def pick_winner(counts, building_savings):
    """Fewest No votes wins. Ties go to most Happy, then to the bigger saving."""
    return min(
        counts.index,
        key=lambda split: (
            counts.loc[split, "No"],
            -counts.loc[split, "Happy"],
            -building_savings[split],
        ),
    )
