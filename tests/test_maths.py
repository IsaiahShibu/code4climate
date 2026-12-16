"""Checks the money and split maths against answers worked out by hand."""

import pytest

from solar.flats import load_flats
from solar.money import (
    common_area_subsidy,
    monthly_saving,
    payback_years,
    plant_cost,
    units_per_month,
)
from solar.split import SPLITS, split_results


def test_30_kw_plant():
    assert plant_cost(30) == 18_75_000  # 30 x 62,500
    assert units_per_month(30) == 3_500  # 30 x 1,400 / 12


def test_left_over_units_earn_less():
    # 100 used at 5.80, then 50 left over at 2.31
    assert monthly_saving(150, 100) == pytest.approx(580 + 115.5)
    assert monthly_saving(80, 100) == pytest.approx(464)


def test_subsidy_stops_at_3_kw_per_flat():
    assert common_area_subsidy(30, 20) == 5_40_000
    assert common_area_subsidy(100, 20) == 10_80_000  # only 60 kW counts


def test_payback():
    # Upkeep is 1,000 a year, so a 100,000 plant saving 11,000 nets about 10,000.
    # Wear pushes it slightly past 10 years.
    assert 10 < payback_years(1_00_000, 11_000) < 10.5
    assert payback_years(1_00_000, 2_000) is None


@pytest.mark.parametrize("name", SPLITS)
def test_every_split_shares_out_the_whole_plant(name):
    result = split_results(load_flats(), 30, name)
    assert result["share"].sum() == pytest.approx(1)
    assert result["cost"].sum() == pytest.approx(plant_cost(30))
    assert (result["used"] + result["left_over"]).sum() == pytest.approx(3_500)


def test_equal_split_for_one_flat():
    # Flat 404 uses 30 units but gets 175, so 145 are left over.
    result = split_results(load_flats(), 30, "Equal").set_index("flat").loc["404"]
    assert result["left_over"] == pytest.approx(145)
    assert result["yearly_saving"] == pytest.approx(12 * (30 * 5.80 + 145 * 2.31))


def test_splitting_by_use_wastes_nothing_at_30_kw():
    assert split_results(load_flats(), 30, "By electricity use")["left_over"].sum() == pytest.approx(0)


def test_roof_rent_for_two_flats():
    # An equal share of 30 kW is 1.5 kW. The building uses 4,400 units a month.
    # Flat 404 uses 30, so takes 0.205 kW: 1.295 kW less, so it gets about 1,295.
    # Flat 503 uses 510, so takes 3.477 kW: 1.977 kW more, so it pays about 1,977.
    result = split_results(load_flats(), 30, "By use + roof rent").set_index("flat")
    assert result.loc["404", "rent"] == pytest.approx(-1_295, abs=1)
    assert result.loc["503", "rent"] == pytest.approx(1_977, abs=1)


@pytest.mark.parametrize("kw", [5, 30, 47, 69])
def test_roof_rent_adds_up_to_zero_and_building_loses_nothing(kw):
    flats = load_flats()
    by_use = split_results(flats, kw, "By electricity use")
    with_rent = split_results(flats, kw, "By use + roof rent")
    assert with_rent["rent"].sum() == 0
    assert with_rent["yearly_saving"].sum() == pytest.approx(by_use["yearly_saving"].sum())


def test_roof_rent_moves_payback():
    flats = load_flats()
    by_use = split_results(flats, 30, "By electricity use").set_index("flat")
    with_rent = split_results(flats, 30, "By use + roof rent").set_index("flat")
    assert with_rent.loc["404", "payback"] < by_use.loc["404", "payback"]
    assert with_rent.loc["503", "payback"] > by_use.loc["503", "payback"]
