from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from solar import weather
from solar.dust import advice, cost_of_dust, dust_in_a_day, loss_by_day, power_lost
from solar.reminder import calendar_file

TODAY = date(2026, 12, 17)


def spell(rain_on=None, rain=20, chance=90):
    """40 dusty days, then 5 days of forecast, with rain on one day if asked."""
    return [
        {"date": TODAY + timedelta(days=n), "rain": rain if n == rain_on else 0, "chance": chance, "pm25": 60, "pm10": 160 + n}
        for n in range(-40, 5)
    ]


def test_dust_by_hand():
    # 60 and 160 micrograms: 60 fine + 100 coarse.
    # (0.00006 x 0.0009 + 0.0001 x 0.004) x 86,400 s x cos 10 = 0.03863 g a day.
    assert dust_in_a_day(60, 160) == pytest.approx(0.03863, abs=0.0001)


def test_power_lost_matches_the_published_limits():
    # pvlib: 10 g on a square metre gives a soiling ratio of about 0.6875.
    assert power_lost(0) == 0
    assert 1 - power_lost(10) == pytest.approx(0.6875, abs=0.001)


def test_rain_and_cleaning_take_the_dust_away():
    days = spell(rain_on=-10)
    losses = loss_by_day(days)
    assert losses[30] == 0 and losses[29] > 0 and losses[31] > 0
    assert loss_by_day(days, cleaned_on=TODAY)[40] == 0


def test_advice():
    dusty = spell()
    losses = loss_by_day(dusty, surroundings=2)
    state, day, _ = advice(dusty, losses, TODAY, 0.03)
    assert state == "clean" and day == TODAY + timedelta(days=1)  # the least dusty day after today
    rainy = spell(rain_on=2)
    assert advice(rainy, loss_by_day(rainy, 2), TODAY, 0.03)[:2] == ("wait", TODAY + timedelta(days=2))
    doubtful = spell(rain_on=2, chance=20)  # rain that probably won't come
    assert advice(doubtful, loss_by_day(doubtful, 2), TODAY, 0.03)[0] == "clean"
    assert advice(dusty, losses, TODAY, 0.5)[0] == "fine"


def test_cost_by_hand():
    # 30 kW in March: 158.98 x 30 / 30 = 158.98 units a day. 10% of that is 15.9, x 5.80 = 92.21.
    units, money = cost_of_dust(30, 0.10, 3)
    assert units == pytest.approx(15.898) and money == pytest.approx(92.21, abs=0.01)


def test_no_internet_gives_none(monkeypatch):
    def down(*_):
        raise OSError("no internet")

    monkeypatch.setattr(weather, "_get", down)
    assert weather.live_weather(12.9, 77.5) is None
    monkeypatch.setattr(weather, "_get", lambda *_: {"error": True})
    assert weather.live_weather(12.9, 77.5) is None


def test_calendar_file():
    text = calendar_file(TODAY, 31, "Every month")
    assert "DTSTART:20261217T063000" in text and "RRULE:FREQ=MONTHLY" in text
    assert text.count("BEGIN:VALARM") == 2
    assert "RRULE" not in calendar_file(TODAY, 31, "Just this once")


def test_page_still_works_offline(monkeypatch):
    import streamlit as st

    st.cache_data.clear()
    monkeypatch.setattr(weather, "_get", lambda *_: (_ for _ in ()).throw(OSError()))
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not app.exception
    assert any("can't reach the weather service" in w.value for w in app.warning)
    st.cache_data.clear()
