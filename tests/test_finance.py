import pytest

from backend.finance import size_answer, society_plan


def test_100_kw_by_hand():
    plan = society_plan(100, 100)
    assert plan["cost"] == 62_50_000  # 100 x 62,500
    assert plan["subsidy"] == 18_00_000  # 100 x 18,000
    assert plan["net"] == 44_50_000
    assert plan["saving"] == pytest.approx(8_81_084, abs=1)  # 1,51,911 units x 5.80
    # First year leaves 8,81,084 - 62,500 = 8,18,584. 44,50,000 / 8,18,584 = 5.44,
    # and a little longer because the panels slowly make less.
    assert 5.4 < plan["payback"] < 5.6


def test_subsidy_stops_at_500_kw():
    assert society_plan(800)["subsidy"] == 90_00_000


def test_questions_with_a_size_are_worked_out():
    text = size_answer("What is the payback for 60 kW with 40 flats?")
    assert "60 kW" in text and "40 flats" in text
    assert size_answer("is solar good?") is None
    assert size_answer("0 kw") is None and size_answer("99999999 kw") is None
    assert "flats" not in size_answer("cost of 10kw for 0 flats").split("This assumes")[0]


def test_units_and_roof_sizes_by_hand():
    # 4,000 units x 12 = 48,000 a year. 48,000 / 1,519.11 = 31.6 kW.
    assert "31.6 kW" in size_answer("we use 4,000 units a month, 50 flats")
    assert "50 flats" in size_answer("we use 4,000 units a month, 50 flats")
    # 5,000 sq ft = 464.5 m2. 70% of it at 10 m2 each is 32.5 kW.
    assert "32.5 kW" in size_answer("our roof is 5,000 sq ft")
    assert "7.0 kW" in size_answer("100 square metres terrace")
    assert size_answer("we are 40 families, should we do it?") is None
