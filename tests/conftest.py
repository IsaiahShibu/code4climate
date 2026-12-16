import pytest


@pytest.fixture(autouse=True)
def separate_votes_file(tmp_path, monkeypatch):
    """Tests use their own votes file, so they never touch real votes."""
    monkeypatch.setenv("VOTES_FILE", str(tmp_path / "votes.db"))
