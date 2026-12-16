"""Saves votes in one small file that every phone shares. One vote per flat."""

import os
import sqlite3

import pandas as pd


def open_file():
    file = sqlite3.connect(os.environ.get("VOTES_FILE", "votes.db"), timeout=10)
    file.execute(
        "CREATE TABLE IF NOT EXISTS answers "
        "(flat INTEGER PRIMARY KEY, choice TEXT, worry TEXT, sharing TEXT)"
    )
    return file


def save_vote(flat, choice, worry, sharing):
    """Voting again replaces the flat's old vote."""
    file = open_file()
    with file:
        file.execute("INSERT OR REPLACE INTO answers VALUES (?, ?, ?, ?)", (flat, choice, worry, sharing))
    file.close()


def load_votes():
    file = open_file()
    votes = pd.read_sql_query("SELECT * FROM answers", file)
    file.close()
    return votes
