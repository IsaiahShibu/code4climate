# SolarSabha

Helps the people in an apartment block agree on how to share rooftop solar.

Built at Code4Climate (AAVARTAN 2026), 16-17 December 2026, for Problem 10: Rooftop Solar Feasibility and Community Decision Support.

## Status

The Why solar, Roof, Money, Split, Vote and Result pages work. The 3D roof view is still to come.

## Set up and run

You need Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 setup_login.py
streamlit run app.py
```

The app opens at http://localhost:8501.

`setup_login.py` makes a random committee password, prints it, and saves it in `.streamlit/secrets.toml`. That file stays on your computer.

To vote: sign in on the Committee page to see each flat's code, then use a flat and its code on the Vote page.

Run the tests with `python -m pytest`.

## Where things are

| Path | What it does |
|---|---|
| `app.py` | Starts the app and sets up the menu |
| `views/` | One file per page: Why solar, Roof, Money, Split, Vote, Result, Committee |
| `solar/numbers.py` | Every fixed number, with its source |
| `solar/flats.py` | Loads the demo building |
| `solar/money.py` | Cost, savings and payback |
| `solar/roof.py` | Shade on the roof and how many kW fit |
| `solar/split.py` | The four ways to share the plant |
| `solar/login.py` | Flat codes, committee password, limit on wrong tries |
| `solar/votes.py` | Saves votes and picks the winner |
| `data/flats.csv` | The 20 flats |
| `tests/` | Automatic checks |

## Data

The 20 flats are **simulated**. We made them up to show a realistic mix of small, large and nearly empty homes.

Sources for rates and rules are listed in `solar/numbers.py` and on the app's Money page.

## AI use

Claude was used as a development aid.
