import pytest

from backend import weather


@pytest.fixture(autouse=True)
def no_internet(monkeypatch):
    """Tests never call the weather service, so they pass anywhere."""
    def down(*_):
        raise OSError("tests don't use the internet")

    monkeypatch.setattr(weather, "_get", down)
