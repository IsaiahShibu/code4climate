import pytest

from solar.finance import money_answer, society_plan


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
    text = money_answer("What is the payback for 60 kW with 40 flats?")
    assert "60 kW" in text and "40 flats" in text
    assert money_answer("is solar good?") is None
    assert money_answer("0 kw") is None and money_answer("99999999 kw") is None
    assert "flats" not in money_answer("cost of 10kw for 0 flats").split("This assumes")[0]
