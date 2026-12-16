# SolarSabha

Helps the people in an apartment block agree on how to share rooftop solar.

Built at Code4Climate (AAVARTAN 2026), 16-17 December 2026, for Problem 10: Rooftop Solar Feasibility and Community Decision Support.

## Status

The Money, Split, Vote and Result pages work. Roof shading is still being built.

## Set up and run

You need Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501.

Run the tests with `python -m pytest`.

## Where things are

| Path | What it does |
|---|---|
| `app.py` | Starts the app and sets up the menu |
| `views/` | One file per page: Roof, Money, Split, Vote, Result |
| `solar/numbers.py` | Every fixed number, with its source |
| `solar/flats.py` | Loads the demo building |
| `solar/money.py` | Cost, savings and payback |
| `solar/split.py` | The three ways to share the plant |
| `solar/votes.py` | Saves votes and picks the winner |
| `data/flats.csv` | The 20 flats |
| `tests/` | Automatic checks |

## Data

The 20 flats are **simulated**. We made them up to show a realistic mix of small, large and nearly empty homes.

Sources for rates and rules are listed in `solar/numbers.py` and on the app's Money page.

## AI use

Claude was used as a development aid.
