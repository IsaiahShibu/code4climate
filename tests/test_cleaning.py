from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from backend import weather
from backend.dust import advice, cost_of_dust, dry_days, dust_by_day, dust_in_a_day, power_lost
from backend.reminder import calendar_file, google_link, likely_calendar, outlook_link
from backend.surroundings import read_surroundings

TODAY = date(2026, 12, 17)


def spell(rain_on=None, rain=20, chance=90):
    """40 dusty days, then 5 days of forecast, with rain on one day if asked."""
    return [
        {"date": TODAY + timedelta(days=n), "rain": rain if n == rain_on else 0, "chance": chance, "pm25": 60, "pm10": 160 + n}
        for n in range(-40, 5)
    ]


def losses_of(days, surroundings=1, cleaned=()):
    return [power_lost(grams) for grams in dust_by_day(days, surroundings, cleaned)]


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
    losses = losses_of(days)
    assert losses[30] == 0 and losses[29] > 0 and losses[31] > 0
    assert losses_of(days, cleaned=[TODAY])[40] == 0


def test_advice():
    dusty = spell()
    losses = losses_of(dusty, 2)
    state, day, _ = advice(dusty, losses, TODAY, 0.03)
    assert state == "clean" and day == TODAY + timedelta(days=1)  # the least dusty day after today
    rainy = spell(rain_on=2)
    assert advice(rainy, losses_of(rainy, 2), TODAY, 0.03)[:2] == ("wait", TODAY + timedelta(days=2))
    doubtful = spell(rain_on=2, chance=20)  # rain that probably won't come
    assert advice(doubtful, losses_of(doubtful, 2), TODAY, 0.03)[0] == "clean"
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


def open_page(**session):
    app = AppTest.from_file("../app.py", default_timeout=30)
    for name, value in session.items():
        app.session_state[name] = value
    app.run()
    return app.switch_page("frontend/views/cleaning.py").run()


def test_page_still_works_offline():
    app = open_page()
    assert not app.exception
    assert any("can't reach the weather service" in w.value for w in app.warning)


def test_dusty_demo_raises_the_alarm_and_a_cleaning_clears_it():
    app = open_page()
    app.toggle[0].set_value(True).run()
    assert app.error and "Best day to clean" in app.error[0].value
    app.date_input[0].set_value(date.today()).run()
    next(b for b in app.button if b.label == "Save date").click().run()
    assert not app.exception and not app.error
    assert "only about 0.0%" in app.success[0].value


def test_dry_days_by_hand():
    days = spell(rain_on=-10)
    assert dry_days(days, [], TODAY) == (10, (TODAY - timedelta(days=10), "rain"))
    assert dry_days(days, [TODAY - timedelta(days=3)], TODAY)[0] == 3
    assert dry_days(spell(), [], TODAY) == (40, None)


def test_surroundings_in_their_own_words():
    factor, noticed, tips = read_surroundings("Next to metro construction, heavy main-road traffic, and flowering trees")
    # 1 + 2.0 x 1.5 (next to) + 1.0 x 1.5 (heavy) + 0.3 = 5.8
    assert factor == 5.8
    assert [name for name, _ in noticed] == ["building or metro work", "traffic", "trees and flowers"]
    assert "shade" in tips[0]


@pytest.mark.parametrize("text, expected", [
    ("", 1.0),
    ("quiet street near a lake", 0.8),
    ("no construction, no traffic", 1.0),
    ("the metro work is finished", 1.0),
    ("a small factory far away", 2.0),
    ("ಮೆಟ್ರೋ", 3.0),
    ("निर्माण चल रहा है", 3.0),
    ("<script>alert(1)</script>", 1.0),
    ("heavy construction, quarry, dirt road, traffic, burning garbage", 6.0),
])
def test_surroundings_examples(text, expected):
    assert read_surroundings(text)[0] == expected


def test_calendar_links():
    link = google_link(TODAY, 31, "Every month")
    assert link.startswith("https://calendar.google.com/calendar/render?") and "20261217T063000%2F20261217T083000" in link and "RRULE" in link
    assert outlook_link(TODAY, 31).startswith("https://outlook.live.com/calendar/0/deeplink/compose?")
    assert "startdt=2026-12-17T06%3A30%3A00" in outlook_link(TODAY, 31)


@pytest.mark.parametrize("agent, expected", [
    ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)", "Apple Calendar"),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)", "Apple Calendar"),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) Edg/130", "Outlook"),
    ("Mozilla/5.0 (Linux; Android 15; Pixel 9)", "Google Calendar"),
    ("Mozilla/5.0 (X11; Linux x86_64)", "Google Calendar"),
    ("", "Google Calendar"),
])
def test_calendar_fits_the_device(agent, expected):
    assert likely_calendar(agent) == expected
