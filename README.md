# SolarSabha

A website that helps people in an apartment see if rooftop solar is worth it, decide who pays what, and vote on it.

Built at Code4Climate (AAVARTAN 2026), 16-17 December 2026, for Problem 10: Rooftop Solar Feasibility and Community Decision Support.

## The problem

Apartments have roof space for solar, but residents often can't agree to pay for it. They don't know what it costs, what they'd save, or what their own flat's share would be.

## What it does

1. **A real story:** a Bengaluru apartment's power bill before and after solar, plus three more real examples.
2. **Your apartment:** type in the flats, units, bill and roof space. See the cost, the monthly saving and when the cost is earned back. It says so when solar isn't worth it.
3. **Who pays what:** each flat's cost and saving, split equally or by flat size.
4. **Vote:** each flat votes yes or not yet, and says what's stopping them. Results update live on every phone, with a suggestion for each worry.

## Set up and run

You need Python 3.12 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

It opens at http://localhost:8501. Run the checks with `python -m pytest`.

## Files

| File | What it does |
|---|---|
| `app.py` | Starts the website and sets up the menu |
| `calculator.py` | All the numbers and maths |
| `votes.py` | Saves and loads votes |
| `views/` | One file for each page |
| `data/apartments.csv` | Real Bengaluru apartments, with sources |
| `tests/` | Automatic checks |

## How the calculation works

1. Plant size = roof space ÷ 108 sq ft, but never more than the building needs
2. Cost = size × ₹62,500, minus a subsidy of ₹18,000 for each kW
3. Yearly saving = size × 1,400 units × ₹5.80
4. Add up the savings each year, take away upkeep, and find when the cost is earned back

## Where the numbers come from

- ₹5.80 a unit: KERC tariff for LT-1, 2026-27
- Subsidy: PM Surya Ghar, for shared areas of housing societies
- Cost and units made: SolarSquare
- Roof space: MNRE rule of thumb
- Apartments: YourStory, Mercom India and Citizen Matters (links in `data/apartments.csv`)
- Upkeep of 1% and panel wear of 0.5% a year are our own assumptions

The starting roof size and flat types are made up, and the website says so.

## What it doesn't do yet

- Work out shade for you. People enter the roof space that has no shade.
- Check who is voting. Anyone with the link can vote for any flat.
- Count power the building can't use. We assume it uses every unit the panels make.

## AI use

Claude was used as a development aid.
