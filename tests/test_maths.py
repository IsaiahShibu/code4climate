"""Checks the money maths against answers worked out by hand."""

import pytest

from backend.money import monthly_saving, payback_years, plant_cost, units_per_month


def test_30_kw_plant():
    assert plant_cost(30) == 18_75_000  # 30 x 62,500
    assert units_per_month(30) == pytest.approx(3_797.775)  # 30 x 1,519.11 / 12


def test_left_over_units_earn_less():
    # 100 used at 5.80, then 50 left over at 2.31
    assert monthly_saving(150, 100) == pytest.approx(580 + 115.5)
    assert monthly_saving(80, 100) == pytest.approx(464)


def test_payback():
    # Upkeep is 1,000 a year, so a 100,000 plant saving 11,000 nets about 10,000.
    # Wear pushes it slightly past 10 years.
    assert 10 < payback_years(1_00_000, 11_000) < 10.5
    assert payback_years(1_00_000, 2_000) is None
