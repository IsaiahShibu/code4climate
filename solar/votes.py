"""Saves votes, counts them and picks the winner.

Votes are kept separately for each plant size, because changing the size
changes what every flat pays and gets.
"""

import pandas as pd

from solar.database import open_database

CHOICES = ["Happy", "OK", "No"]


def save_vote(plant_kw, flat, choices):
    """Save one flat's answers, such as {"Equal": "No", ...}.

    Voting again replaces the flat's earlier answers, so no flat counts twice.
    """
    database = open_database()
    with database:
        database.executemany(
            "INSERT OR REPLACE INTO votes VALUES (?, ?, ?, ?)",
            [(plant_kw, flat, split, choice) for split, choice in choices.items()],
        )
    database.close()


def load_votes(plant_kw):
    """Every saved answer for this plant size: flat, split, choice."""
    database = open_database()
    votes = pd.read_sql_query(
        "SELECT flat, split, choice FROM votes WHERE plant_kw = ?",
        database,
        params=(plant_kw,),
    )
    database.close()
    return votes


def clear_votes(plant_kw):
    database = open_database()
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
