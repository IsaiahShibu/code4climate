"""The cleaning alert: live dust and rain, the power lost, and a reminder."""

from datetime import date, timedelta

import altair as alt
import pandas as pd
import streamlit as st

from solar.dust import advice, cost_of_dust, loss_by_day
from solar.numbers import DUST_LINK, RAIN_CLEANS_MM, SURROUNDINGS
from solar.reminder import REPEATS, calendar_file
from solar.weather import live_weather, sample_weather


@st.cache_data(ttl="1h", max_entries=200, show_spinner="Checking the weather and dust...")
def weather_at(latitude, longitude):
    return live_weather(latitude, longitude)


def loss_chart(days, losses, limit, today):
    """Power lost each day, with the rain that washed it off and the alert line."""
    table = pd.DataFrame({
        "Date": pd.to_datetime([day["date"] for day in days]),
        "Power lost (%)": [loss * 100 for loss in losses],
        "Rain (mm)": [day["rain"] for day in days],
        "When": ["So far" if day["date"] <= today else "Forecast" for day in days],
    })
    top = max(table["Power lost (%)"].max(), limit * 100) * 1.25
    date_axis = alt.X("Date:T", title=None, axis=alt.Axis(format="%d %b", labelOverlap=True))
    rain = alt.Chart(table[table["Rain (mm)"] >= RAIN_CLEANS_MM]).mark_rule(color="#2F7FB5", strokeWidth=3, opacity=0.5).encode(
        x=date_axis, tooltip=["Date:T", alt.Tooltip("Rain (mm):Q", format=".0f")])
    line = alt.Chart(table).mark_line(color="#B5532F", strokeWidth=3).encode(
        x=date_axis, y=alt.Y("Power lost (%):Q", title="Power lost (%)", scale=alt.Scale(domain=[0, top])),
        strokeDash=alt.StrokeDash("When:N", sort=["So far", "Forecast"], legend=alt.Legend(orient="top", title=None)),
        tooltip=["Date:T", alt.Tooltip("Power lost (%):Q", format=".1f")])
    alert = alt.Chart(pd.DataFrame({"y": [limit * 100]})).mark_rule(color="#16302B", strokeDash=[4, 4]).encode(y=alt.Y("y:Q", title="Power lost (%)"))
    st.altair_chart(rain + line + alert, height=260, width="stretch")
    st.caption(f"Blue lines are days with {RAIN_CLEANS_MM} mm of rain or more, enough to wash the panels. The dashed line is your alert.")


def cleaning_alert(kw, latitude, longitude, place):
    """Everything below the 'Cleaning alert' heading, for one plant in one place."""
    demo = st.toggle("Show a made-up dusty spell instead (for a demo)")
    live = None if demo else weather_at(round(latitude, 2), round(longitude, 2))
    weather = live or sample_weather(date.today())
    if not live:
        st.warning("These are made-up readings." if demo else "We can't reach the weather service, so these are made-up readings.", icon=":material/science:")
    now, days = weather["now"], weather["days"]
    today = now["today"]

    st.write(f"For a **{kw:,.0f} kW** plant {place}.")
    first, second, third, fourth = st.columns(4)
    first.metric("Dust in the air (PM10)", f"{now['pm10']:.0f} µg/m³")
    second.metric("Air quality (US AQI)", f"{now['aqi']:.0f}")
    third.metric("Humidity", f"{now['humidity']:.0f}%")
    fourth.metric("Temperature", f"{now['temperature']:.0f} °C")

    left, middle, right = st.columns(3, vertical_alignment="bottom")
    around = left.selectbox("What is around the building?", list(SURROUNDINGS))
    cleaned = middle.date_input("Last cleaned (if you remember)", value=None, min_value=days[0]["date"], max_value=today, format="DD/MM/YYYY")
    limit = right.slider("Alert me when dust takes away", 1, 10, 3, format="%d%%") / 100

    losses = loss_by_day(days, SURROUNDINGS[around], cleaned)
    loss = losses[[day["date"] for day in days].index(today)]
    state, day, why = advice(days, losses, today, limit)
    units, money = cost_of_dust(kw, loss, today.month)
    when = f"{day:%A, %d %B}" if day else ""

    if state == "clean":
        st.error(f"Dust is taking away about {loss:.1%} of your power. Best day to clean: **{when}**, early in the morning. {why}", title="Time to clean the panels", icon=":material/cleaning_services:")
        st.html('<i data-sound="alert"></i>')
    elif state == "wait":
        st.info(f"Dust is taking away about {loss:.1%} of your power, but hold on until **{when}**. {why}", title="Wait for the rain", icon=":material/rainy:")
        st.html('<i data-sound="done"></i>')
    else:
        later = f" They may need it around {when}." if day else " No cleaning is needed in the next few days."
        st.success(f"Dust is taking away only about {loss:.1%} of your power.{later}", title="Panels are clean enough", icon=":material/check_circle:")
    st.write(f"That dust costs about **{units:,.1f} units a day**, worth **₹{money:,.0f}** at the home rate.")

    loss_chart(days, losses, limit, today)

    st.markdown("**Set a reminder on the committee's phones**")
    left, middle, right = st.columns(3, vertical_alignment="bottom")
    suggested = day if state == "clean" else today + timedelta(days=1)
    chosen = left.date_input("Cleaning day", value=max(suggested, today), min_value=today, format="DD/MM/YYYY")
    repeat = middle.selectbox("Repeat", list(REPEATS))
    right.download_button("Add to calendar", calendar_file(chosen, kw, repeat), "clean-solar-panels.ics", "text/calendar",
                          icon=":material/alarm_add:", on_click="ignore", width="stretch")
    st.caption(
        "The file works with Google, Apple and Outlook calendars, and rings the evening before and 30 minutes before. "
        f"An estimate, not a measurement: weather and dust are from [Open-Meteo](https://open-meteo.com) (dust from Copernicus CAMS), for an area, not your street. "
        f"The power loss uses a [published dust model]({DUST_LINK}) that counts settling dust only, not bird droppings. "
        "How dusty each surrounding is, and that 6 mm of rain is enough, are our assumptions."
    )
