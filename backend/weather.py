"""Live weather and dust from Open-Meteo, which needs no key.

If the internet is down or the service is busy, we return None and the page uses
sample data, clearly marked.
"""

import json
from datetime import date, timedelta
from urllib.parse import urlencode
from urllib.request import Request, urlopen

WEATHER = "https://api.open-meteo.com/v1/forecast"
AIR = "https://air-quality-api.open-meteo.com/v1/air-quality"
DAYS_BACK, DAYS_AHEAD = 60, 5


def _get(link, values):
    request = Request(f"{link}?{urlencode(values)}", headers={"User-Agent": "SolarSabha-student-project"})
    with urlopen(request, timeout=8) as reply:
        return json.load(reply)


def daily_average(hourly, name):
    """Turn hourly readings into one average for each date, skipping gaps."""
    readings = {}
    for time, value in zip(hourly["time"], hourly[name]):
        if value is not None:
            readings.setdefault(time[:10], []).append(value)
    return {day: sum(values) / len(values) for day, values in readings.items()}


def join_days(weather, air):
    """One dictionary for each day that has both weather and dust readings."""
    fine, coarse = daily_average(air["hourly"], "pm2_5"), daily_average(air["hourly"], "pm10")
    daily = weather["daily"]
    return [
        {"date": date.fromisoformat(day), "rain": rain or 0, "chance": chance or 0, "pm25": fine[day], "pm10": coarse[day]}
        for day, rain, chance in zip(daily["time"], daily["precipitation_sum"], daily["precipitation_probability_max"])
        if day in fine and day in coarse
    ]


def live_weather(latitude, longitude):
    """{"now": readings, "days": list} for a place, or None if it can't be reached.

    The place is rounded to about 1 km, so we never send anyone's exact roof.
    """
    place = {"latitude": round(latitude, 2), "longitude": round(longitude, 2), "timezone": "auto", "past_days": DAYS_BACK, "forecast_days": DAYS_AHEAD}
    try:
        weather = _get(WEATHER, {**place, "daily": "precipitation_sum,precipitation_probability_max", "current": "temperature_2m,relative_humidity_2m"})
        air = _get(AIR, {**place, "hourly": "pm2_5,pm10", "current": "pm2_5,pm10,us_aqi"})
        now = {
            "temperature": weather["current"]["temperature_2m"],
            "humidity": weather["current"]["relative_humidity_2m"],
            "pm10": air["current"]["pm10"],
            "pm25": air["current"]["pm2_5"],
            "aqi": air["current"]["us_aqi"],
            "today": date.fromisoformat(weather["current"]["time"][:10]),
        }
        days = join_days(weather, air)
    except (OSError, ValueError, LookupError, TypeError):
        return None
    return {"now": now, "days": days} if days and None not in now.values() else None


def sample_weather(today):
    """A made-up dry and dusty spell, for demos and for when we are offline."""
    days = [
        {"date": today + timedelta(days=n), "rain": 18 if n == -48 else 0, "chance": 5, "pm25": 62, "pm10": 170 - (25 if n == 2 else 0)}
        for n in range(-DAYS_BACK, DAYS_AHEAD)
    ]
    return {"now": {"temperature": 31, "humidity": 38, "pm10": 170, "pm25": 62, "aqi": 158, "today": today}, "days": days}
