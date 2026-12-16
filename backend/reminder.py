"""Puts the cleaning day into Google, Outlook or Apple Calendar."""

from datetime import datetime, timezone
from urllib.parse import urlencode

REPEATS = {"Just this once": "", "Every 2 weeks": "FREQ=WEEKLY;INTERVAL=2", "Every month": "FREQ=MONTHLY"}
TITLE = "Clean the solar panels"
CALENDARS = ["Google Calendar", "Apple Calendar", "Outlook"]


def note(kw):
    return f"{kw:.0f} kW plant. Use soft cloths and plain water while the panels are cool. Never step on them."


def likely_calendar(user_agent):
    """The calendar this visitor most likely uses, judged from their browser."""
    agent = user_agent.lower()
    if "android" in agent or "cros" in agent:
        return "Google Calendar"
    if any(name in agent for name in ("iphone", "ipad", "macintosh")):
        return "Apple Calendar"
    return "Outlook" if "windows" in agent else "Google Calendar"


def google_link(day, kw, repeat, time_zone="Asia/Kolkata"):
    values = {"action": "TEMPLATE", "text": TITLE, "dates": f"{day:%Y%m%d}T063000/{day:%Y%m%d}T083000", "ctz": time_zone, "details": note(kw)}
    if REPEATS[repeat]:
        values["recur"] = f"RRULE:{REPEATS[repeat]}"
    return "https://calendar.google.com/calendar/render?" + urlencode(values)


def outlook_link(day, kw):
    """Outlook's link can't hold a repeat, so it adds one day only."""
    values = {"path": "/calendar/action/compose", "rru": "addevent", "subject": TITLE, "startdt": f"{day}T06:30:00", "enddt": f"{day}T08:30:00", "body": note(kw)}
    return "https://outlook.live.com/calendar/0/deeplink/compose?" + urlencode(values)


def calendar_file(day, kw, repeat):
    """An .ics file, which every calendar can open: 6:30 AM, with two alarms."""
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
        f"SUMMARY:{TITLE}",
        f"DESCRIPTION:{note(kw)}",
        *([f"RRULE:{rule}"] if rule else []),
        "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Solar panel cleaning tomorrow morning", "TRIGGER:-PT12H", "END:VALARM",
        "BEGIN:VALARM", "ACTION:DISPLAY", "DESCRIPTION:Solar panel cleaning in 30 minutes", "TRIGGER:-PT30M", "END:VALARM",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return "\r\n".join(lines) + "\r\n"
