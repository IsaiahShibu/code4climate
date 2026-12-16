import json
from pathlib import Path

from backend.compare import compare, one_month, twelve_months
from backend.numbers import MONTHLY_UNITS_PER_KW


def test_bill_without_solar_by_hand():
    # 200 units, 2 kW: energy 1160 + fixed 300 + surcharge 70 + tax 104.40.
    assert round(one_month(200, 0, 2)["bill_without"], 2) == 1634.40


def test_left_over_units_are_credited():
    month = one_month(4400, 5000, 69)
    # Nothing bought, so only the fixed charge (69 x 150 = 10350),
    # less 600 units x Rs 2.31 = 1386.
    assert month["left_over"] == 600
    assert round(month["bill_with"], 2) == 8964


def test_average_of_twelve_months():
    months = twelve_months(4400, 31, 69)
    assert len(months) == 12
    assert round(months[0]["made"], 2) == 4788.57  # January: 31 x 154.47
    assert round(compare(4400, 31, 69)["made"], 2) == 3924.37  # 31 x 1519.11 / 12


def test_monthly_figures_match_the_pvgis_file():
    file = Path(__file__).parent.parent / "data" / "pvgis-bengaluru.json"
    monthly = json.loads(file.read_text())["outputs"]["monthly"]["fixed"]
    assert MONTHLY_UNITS_PER_KW == [month["E_m"] for month in monthly]
