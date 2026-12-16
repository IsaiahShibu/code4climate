"""How much power dust is costing, and the best day to clean.

Each day a little dust settles on the panels. Enough rain, or a cleaning, takes
it back to zero. A "day" here is a dictionary with the keys date, rain (mm),
chance (of rain, %), pm25 and pm10 (micrograms in a cubic metre of air).
"""

from math import cos, erf, radians

from backend.numbers import (
    COARSE_DUST_SPEED,
    DUSTIEST_G_M2,
    FINE_DUST_SPEED,
    MONTHLY_UNITS_PER_KW,
    PANEL_TILT_DEGREES,
    RAIN_CLEANS_MM,
    RETAIL_RATE,
)

SECONDS_A_DAY = 24 * 60 * 60


def dust_in_a_day(pm25, pm10):
    """Grams of dust that settle on one square metre of panel in a day."""
    fine, coarse = pm25 / 1_000_000, max(pm10 - pm25, 0) / 1_000_000  # micrograms to grams
    falling = fine * FINE_DUST_SPEED + coarse * COARSE_DUST_SPEED
    return falling * SECONDS_A_DAY * cos(radians(PANEL_TILT_DEGREES))


def power_lost(dust):
    """Share of the power lost under this much dust (grams on a square metre)."""
    return 0.3437 * erf(0.17 * min(dust, DUSTIEST_G_M2) ** 0.8473)


def dust_by_day(days, surroundings=1, cleaned=()):
    """Grams of dust on each square metre at the end of each day.

    Days before this list starts are unknown, so we begin with clean panels.
    """
    dust, grams = 0.0, []
    for day in days:
        dust += dust_in_a_day(day["pm25"], day["pm10"]) * surroundings
        if day["rain"] >= RAIN_CLEANS_MM or day["date"] in cleaned:
            dust = 0.0
        grams.append(dust)
    return grams


def dry_days(days, cleaned, today):
    """(days since the panels were last washed, (the date, by what)). The second part
    is None if we can't see a wash that far back."""
    washes = [(day["date"], "rain") for day in days if day["rain"] >= RAIN_CLEANS_MM and day["date"] <= today]
    washes += [(day, "your cleaning") for day in cleaned if day <= today]
    if not washes:
        return (today - days[0]["date"]).days, None
    last = max(washes)
    return (today - last[0]).days, last


def advice(days, losses, today, limit):
    """What the society should do: ("fine", "wait" or "clean", the day to act, why)."""
    coming = [(day, loss) for day, loss in zip(days, losses) if day["date"] >= today]
    now = coming[0][1]
    rain = next((day for day, _ in coming if day["rain"] >= RAIN_CLEANS_MM and day["chance"] >= 60), None)
    if now < limit:
        crossing = next((day["date"] for day, loss in coming if loss >= limit), None)
        return "fine", crossing, "The panels are clean enough for now."
    if rain:
        return "wait", rain["date"], f"About {rain['rain']:.0f} mm of rain is likely, which should wash them for free."
    dry = [day for day, _ in coming[1:] if day["rain"] < 1] or [day for day, _ in coming]
    best = min(dry, key=lambda day: day["pm10"])  # the least dusty air, so they stay clean longer
    return "clean", best["date"], "No cleaning rain is coming, and the air should be least dusty that day."


def cost_of_dust(kw, loss, month):
    """Units and rupees lost in one day, at the home electricity rate."""
    units = kw * MONTHLY_UNITS_PER_KW[month - 1] / 30 * loss
    return units, units * RETAIL_RATE
