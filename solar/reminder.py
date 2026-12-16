"""Makes a calendar file (.ics) that sets an alarm on any phone or computer."""

from datetime import datetime, timezone

REPEATS = {"Just this once": "", "Every 2 weeks": "FREQ=WEEKLY;INTERVAL=2", "Every month": "FREQ=MONTHLY"}


def calendar_file(day, kw, repeat):
    """A 6:30 AM cleaning event on `day`, with alarms the evening before and at 6 AM."""
    rule = REPEATS[repeat]
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//SolarSabha//Cleaning reminder//EN",
        "BEGIN:VEVENT",
        f"UID:clean-{day:%Y%m%d}-{kw:.0f}@solarsabha",
        f"DTSTAMP:{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}",
        f"DTSTART:{day:%Y%m%d}T063000",
        f"DTEND:{day:%Y%m%d}T083000",
        "SUMMARY:Clean the solar panels",
        f"DESCRIPTION:{kw:.0f} kW plant. Use soft cloths and plain water while the panels are cool. Never step on them.",
        *([f"RRULE:{rule}"] if rule else []),
        "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Solar panel cleaning tomorrow morning", "TRIGGER:-PT12H", "END:VALARM",
        "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Solar panel cleaning in 30 minutes", "TRIGGER:-PT30M", "END:VALARM",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return "\r\n".join(lines) + "\r\n"
