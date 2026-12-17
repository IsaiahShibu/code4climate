"""The cleaning alert, on a page of its own: any place, live dust and rain, and a reminder."""

from datetime import date, timedelta

import altair as alt
import pandas as pd
import streamlit as st

from backend.dust import advice, cost_of_dust, dry_days, dust_by_day, power_lost
from backend.numbers import DUST_LINK, MAP_PLACES, RAIN_CLEANS_MM
from backend.place import find_place
from backend.reminder import CALENDARS, REPEATS, calendar_file, google_link, likely_calendar, outlook_link
from backend.roof import demo_roof_kw
from backend.surroundings import read_surroundings
from backend.weather import live_weather, sample_weather

RUST, BLUE, INK = "#B5532F", "#2F7FB5", "#16302B"
QUICK = ["Next to metro construction", "Heavy main-road traffic", "Dirt road outside", "Flowering trees over the roof", "Lots of pigeons", "Quiet, green area"]


@st.cache_data(ttl="1h", max_entries=200, show_spinner="Checking the weather and dust...")
def weather_at(latitude, longitude):
    return live_weather(latitude, longitude)


@st.cache_data(ttl="1d", max_entries=200, show_spinner="Finding the place...")
def spot_for(text):
    return find_place(text)


def choose_place():
    """(latitude, longitude, name, kW) from the box, the roof drawn on the map, or the sample block."""
    roof = st.session_state.get("marked_roof")  # left here by Measure your roof
    left, right = st.columns([3, 1], vertical_alignment="bottom")
    typed = left.text_input("Where are the panels?", key="cleaning_place", max_chars=600, placeholder="Any society, address or Google Maps link", help="Press Enter after typing.")
    kw = right.number_input("Plant size (kW)", 1.0, 5000.0, float(round(roof["kw"], 1)) if roof else float(demo_roof_kw()), step=1.0)
    if typed.strip():
        spot = spot_for(typed)
        if spot:
            return spot[0], spot[1], spot[2], kw
        st.warning("We couldn't find that place. Try the building's name with its area and city, or paste its Google Maps link.", icon=":material/wrong_location:")
    if roof:
        return roof["lat"], roof["lon"], "the roof you marked on the map", kw
    return *MAP_PLACES["Kengeri"], "Kengeri, Bengaluru", kw


def cleaning_log(today):
    """The dates the panels were cleaned, newest first. They are kept in the page's
    address, so saving the page as a bookmark saves the log too."""
    dates = []
    for text in st.query_params.get("cleaned", "").split(",")[:50]:
        try:
            dates.append(date.fromisoformat(text))
        except ValueError:
            continue
    left, right = st.columns([3, 1], vertical_alignment="bottom")
    picked = left.date_input("Last cleaned on", value=None, max_value=today, format="DD/MM/YYYY")
    if right.button("Save date", icon=":material/check:", width="stretch", disabled=picked is None) and picked:
        dates.append(picked)
    dates = sorted({day for day in dates if day <= today}, reverse=True)
    if dates:
        kept = st.multiselect("Cleaning log", dates, default=dates, format_func=lambda day: f"{day:%d %b %Y}", help="Remove a date if it was a mistake. Bookmark this page to keep the log.")
        dates = sorted(kept, reverse=True)
        st.query_params["cleaned"] = ",".join(str(day) for day in dates)
    elif "cleaned" in st.query_params:
        del st.query_params["cleaned"]
    return dates


def add_quick_words():
    """A tag was clicked: add its words to the description."""
    words = st.session_state.quick_words
    if words:
        text = st.session_state.get("around", "").strip()
        st.session_state.around = f"{text}, {words.lower()}" if text else words
    st.session_state.quick_words = None


def describe_surroundings():
    """How many times the usual dust, from the person's own words."""
    text = st.text_area("What is around your building?", key="around", max_chars=600, height=90,
                        placeholder="In your own words, like: next to metro construction, heavy main-road traffic, and flowering trees")
    st.pills("Or tap to add", QUICK, key="quick_words", on_change=add_quick_words, wrap=True)
    factor, noticed, tips = read_surroundings(text)
    if noticed:
        seen = ", ".join(f"**{name}**{f' ({strength})' if strength else ''}" for name, strength in noticed)
        st.write(f"We noticed {seen}. So we count **{factor:g} times** the area's usual dust.")
    elif text.strip():
        st.write("We didn't recognise anything dusty in that, so we use the area's usual dust.")
    for tip in tips:
        st.caption(tip)
    return factor


def day_chart(days, dust, limit, today):
    """Power the panels still make each day, the rain that washed them, and the alert line."""
    table = pd.DataFrame({
        "Date": pd.to_datetime([day["date"] for day in days]),
        "Power left (%)": [100 - 100 * power_lost(grams) for grams in dust],
        "Rain (mm)": [day["rain"] for day in days],
        "When": ["So far" if day["date"] <= today else "Forecast" for day in days],
    })
    low = min(table["Power left (%)"].min(), 100 - limit * 100)
    x = alt.X("Date:T", title=None, axis=alt.Axis(format="%d %b", labelOverlap=True))
    rain = alt.Chart(table[table["Rain (mm)"] >= RAIN_CLEANS_MM]).mark_rule(color=BLUE, strokeWidth=3, opacity=0.5).encode(x=x, tooltip=["Date:T", alt.Tooltip("Rain (mm):Q", format=".0f")])
    line = alt.Chart(table).mark_line(color=RUST, strokeWidth=3).encode(
        x=x, y=alt.Y("Power left (%):Q", title="Power left (%)", scale=alt.Scale(domain=[low - (100 - low) * 0.25, 100])),
        strokeDash=alt.StrokeDash("When:N", sort=["So far", "Forecast"], legend=alt.Legend(orient="top", title=None)), tooltip=["Date:T", alt.Tooltip("Power left (%):Q", format=".1f")])
    alert = alt.Chart(pd.DataFrame({"y": [100 - limit * 100]})).mark_rule(color=INK, strokeDash=[4, 4]).encode(y=alt.Y("y:Q", title="Power left (%)"))
    st.altair_chart(rain + line + alert, height=260, width="stretch")


def dust_chart(grams):
    """Efficiency against dust, with a dot for these panels today."""
    top = max(grams * 2.5, 1.5)
    curve = pd.DataFrame([{"Dust": top * n / 40, "Power left (%)": 100 - 100 * power_lost(top * n / 40)} for n in range(41)])
    here = pd.DataFrame([{"Dust": grams, "Power left (%)": 100 - 100 * power_lost(grams), "Label": "Your panels today"}])
    x, y = alt.X("Dust:Q", title="Dust on each square metre (grams)"), alt.Y("Power left (%):Q", title="Power left (%)", scale=alt.Scale(zero=False))
    dot = alt.Chart(here).encode(x=x, y=y, tooltip=[alt.Tooltip("Dust:Q", format=".2f"), alt.Tooltip("Power left (%):Q", format=".1f")])
    st.altair_chart(alt.Chart(curve).mark_line(color=BLUE, strokeWidth=3).encode(x=x, y=y) + dot.mark_circle(color=RUST, size=170) + dot.mark_text(align="left", dx=12, dy=-8, color=INK).encode(text="Label"), height=260, width="stretch")


def reminder(day, today, kw):
    st.subheader("Put it in everyone's calendar", anchor=False)
    left, right = st.columns(2)
    chosen = left.date_input("Cleaning day", value=max(day, today), min_value=today, max_value=date(2050, 12, 31), format="DD/MM/YYYY",
                             help="Pick today or any later date. Choose the month and year at the top of the calendar, or type it as DD/MM/YYYY.")
    repeat = right.selectbox("Repeat", list(REPEATS))
    likely = likely_calendar(st.context.headers.get("User-Agent", ""))
    columns = st.columns(3)
    for column, name in zip(columns, sorted(CALENDARS, key=lambda name: name != likely)):  # theirs goes first
        style = "primary" if name == likely else "secondary"
        with column:
            if name == "Google Calendar":
                st.link_button(name, google_link(chosen, kw, repeat), icon=":material/calendar_add_on:", type=style, width="stretch")
            elif name == "Outlook":
                st.link_button(name, outlook_link(chosen, kw), icon=":material/calendar_add_on:", type=style, width="stretch")
            else:
                st.download_button(name, calendar_file(chosen, kw, repeat), "clean-solar-panels.ics", "text/calendar", icon=":material/calendar_add_on:", type=style, on_click="ignore", width="stretch")
    st.caption(
        f"We put {likely} first because it suits your device. The Apple button gives a calendar file that any calendar app can open, with alarms the evening before and 30 minutes before. "
        "Google and Outlook use your own usual reminder." + (" Outlook's button adds one day only, so use the file for a repeat." if REPEATS[repeat] else "")
    )


st.html("<style>.menu { display: none; } @media (min-width: 901px) { [data-testid='stMainBlockContainer'] { padding-right: 5rem; } }</style>")
if st.button("Back to home", icon=":material/arrow_back:"):
    st.switch_page("frontend/views/home.py")
st.title("Cleaning alert")
st.write("Dust quietly eats your power. See how much, and the best day to clean.")

latitude, longitude, name, kw = choose_place()
demo = st.toggle("Show a made-up dusty spell instead (for a demo)")
live = None if demo else weather_at(round(latitude, 2), round(longitude, 2))
weather = live or sample_weather(date.today())
now, days = weather["now"], weather["days"]
today = now["today"]
if not live:
    st.warning("These are made-up readings." if demo else "We can't reach the weather service, so these are made-up readings.", icon=":material/science:")

st.subheader(f"Right now near {', '.join(name.split(', ')[:2])[:70]}" if live else "Made-up readings", anchor=False)
figures = [("Dust (PM10)", f"{now['pm10']:.0f} µg/m³"), ("Fine dust (PM2.5)", f"{now['pm25']:.0f} µg/m³"), ("Air quality (US AQI)", f"{now['aqi']:.0f}"),
           ("Humidity", f"{now['humidity']:.0f}%"), ("Temperature", f"{now['temperature']:.0f} °C"), ("Rain, next 5 days", f"{sum(day['rain'] for day in days if day['date'] >= today):.0f} mm")]
for row in (figures[:3], figures[3:]):
    for column, (label, value) in zip(st.columns(3), row):
        column.metric(label, value)

left, right = st.columns(2, gap="large")
with left:
    factor = describe_surroundings()
with right:
    log = cleaning_log(today)
    limit = st.slider("Alert me when dust takes away", 1, 10, 3, format="%d%%") / 100

dust = dust_by_day(days, factor, log)
grams = dust[[day["date"] for day in days].index(today)]
loss = power_lost(grams)
state, day, why = advice(days, [power_lost(g) for g in dust], today, limit)
units, money = cost_of_dust(kw, loss, today.month)
when = f"{day:%A, %d %B}" if day else ""
if state == "clean":
    st.error(f"Dust is taking away about {loss:.1%} of your power. Best day to clean: **{when}**, early in the morning. {why}", title="Time to clean the panels", icon=":material/cleaning_services:")
    st.html('<i data-sound="alert"></i>')
elif state == "wait":
    st.info(f"Dust is taking away about {loss:.1%} of your power, but hold on until **{when}**. {why}", title="Wait for the rain", icon=":material/rainy:")
    st.html('<i data-sound="done"></i>')
else:
    st.success(f"Dust is taking away only about {loss:.1%} of your power." + (f" They may need it around {when}." if day else " No cleaning is needed in the next few days."), title="Panels are clean enough", icon=":material/check_circle:")

dry, since = dry_days(days, log, today)
first, second, third = st.columns(3)
first.metric("Dry days since the last wash", f"{dry}{'+' if since is None else ''}", help="Since a cleaning you logged, or the last rain strong enough to wash them.")
second.metric("Power lost today", f"{units:,.1f} units")
third.metric("Worth, at the home rate", f"₹{money:,.0f} a day")
if since:
    st.caption(f"Last washed by {since[1]} on {since[0]:%d %B}.")

left, right = st.columns(2, gap="large")
with left:
    st.markdown("**Day by day**")
    day_chart(days, dust, limit, today)
    st.caption(f"Blue lines are days with {RAIN_CLEANS_MM} mm of rain or more, enough to wash the panels. The dashed line is your alert.")
with right:
    st.markdown("**Efficiency against dust**")
    dust_chart(grams)
    st.caption("The dirtier the panels, the less power they make. The dot moves with your place, your cleaning dates and your description.")

reminder(day if state == "clean" else today + timedelta(days=1), today, kw)
st.caption(
    "An estimate, not a measurement. Weather and dust are from [Open-Meteo](https://open-meteo.com) (dust from Copernicus CAMS), for an area of some kilometres, not your street. "
    f"The power loss uses a [published dust model]({DUST_LINK}) that counts settling dust only, not bird droppings. How much each thing in your description counts, and that {RAIN_CLEANS_MM} mm of rain is enough, are our assumptions. "
    "We look back 60 days. A place you type is sent to OpenStreetMap and Esri to find it, and its rough position to Open-Meteo."
)
