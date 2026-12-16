"""Opens the one small database file that every phone shares."""

import os
import sqlite3
from pathlib import Path

DEFAULT_FILE = Path(__file__).parent.parent / "votes.db"


def open_database():
    """Open the file, making the tables the first time."""
    # "timeout" makes a phone wait its turn if another one is saving.
    database = sqlite3.connect(os.environ.get("VOTES_FILE", DEFAULT_FILE), timeout=10)
    database.execute(
        """CREATE TABLE IF NOT EXISTS votes (
               plant_kw INTEGER, flat TEXT, split TEXT, choice TEXT,
               PRIMARY KEY (plant_kw, flat, split)
           )"""
    )
    database.execute("CREATE TABLE IF NOT EXISTS wrong_tries (who TEXT, at REAL)")
    return database
