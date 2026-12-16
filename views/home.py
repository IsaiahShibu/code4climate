import altair as alt
import pandas as pd
import streamlit as st

from solar.area import covered_area, power_from_area
from solar.areamap import area_map, outline_map
from solar.bars import bar_pair
from solar.icons import icon_html, logo_link
from solar.money import parking_kw
from solar.place import find_place
from solar.photos import as_data_link, credit, photo_path
from solar.numbers import (
    CO2_KG_PER_UNIT,
    DEMO_PARKING_BAYS,
    MAP_PLACES,
    MONTHLY_UNITS_PER_KW,
    PANEL_WATTS,
    SOUTH_CITY_COMMON_BILL_A_MONTH,
    SOUTH_CITY_NET_COST,
    SOUTH_CITY_PAYBACK_YEARS,
    SOUTH_CITY_SAVING_A_YEAR,
    SOUTH_CITY_SUBSIDY,
    SOUTH_CITY_UNITS_A_MONTH,
    ROOF_M2_PER_KW,
    USABLE_SHARE,
    REAL_EXAMPLE_FLATS,
    REAL_EXAMPLE_KW,
    REAL_EXAMPLE_LINK,
    RETAIL_RATE,
)
from solar.neighbourhood import build_place, fetch_map, neighbourhood_html, start_place
from solar.realmap import load_buildings
from solar.roof import demo_roof_kw
from solar.societies import societies_html
from views.cleaning import cleaning_alert

# Each card: the moving picture (see icons.py), heading, text.
BENEFITS = [
    ("piggy", "Smaller bills", "Every unit the sun gives you is one you don't have to buy."),
    ("lift", "Cheaper shared costs", "Run lifts and pumps on sunshine and the common charges can come down."),
    ("years", "Works for years", "Panels are planned for 25 years, with mostly cleaning and checks."),
    ("car", "Cooler cars", "Panels over the parking mean no more oven-hot seats at lunchtime."),
    ("cool", "A cooler top floor", "Panels shade the roof, so less daytime heat gets into the flats below."),
    ("roof", "Idle space at work", "The roof and parking start earning without taking any new land."),
    ("charge", "Ready for electric cars", "Charge in the daytime with power made right above the car."),
    ("leaf", "Cleaner air", "Less coal gets burnt for your building, so less smoke and carbon."),
    ("bolt", "Less lost on the way", "Power made on your roof doesn't travel far to reach you."),
]

@st.fragment  # drawing on the map redraws only this part of the page
def measure():
    shapes = area_map(MAP_PLACES["Kengeri"], MAP_PLACES)
    st.caption(
        "Type your address, press **My location**, or paste a link shared from Google Maps. Then click each corner of a roof and click the first corner again to finish, "
        "or press **Auto outline a building** and click a roof. Auto outline only works for buildings someone has "
        "drawn on OpenStreetMap, and may not match it exactly, so **drag any corner** to fit the roof. Needs the internet."
    )
    share = st.slider("How much of the outline can take panels?", 30, 100, round(100 * USABLE_SHARE), format="%d%%") / 100
    area = covered_area(shapes)
    kw, months = power_from_area(area, share)
    if area:
        show_power(area, kw, months)
    else:
        st.info("Mark at least three corners to see the power.", icon=":material/draw:")

    st.space("large")
    section_name("cleaning", "Cleaning alert")
    st.header("Is dust eating your sunshine?", anchor=False)
    if area:
        corners = [corner for shape in shapes for corner in shape]
        middle = [sum(values) / len(corners) for values in zip(*corners)]
        cleaning_alert(kw, *middle, "on the roof you marked")
    else:
        cleaning_alert(demo_roof_kw(), *MAP_PLACES["Kengeri"], "on our sample block in Kengeri. Mark your own roof above to use it instead")


def show_power(area, kw, months):
    """What the marked roof could make: four figures and a chart by month."""
    first, second, third, fourth = st.columns(4)
    fourth.metric("Panels", f"{int(kw * 1000 // PANEL_WATTS):,}", help=f"{PANEL_WATTS} W each", border=True)
    first.metric("Area you marked", f"{area:,.0f} m²", border=True)
    second.metric("Solar plant that fits", f"{kw:,.1f} kW", border=True)
    third.metric("Units made a year", f"{sum(months):,.0f}", border=True)
    names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    table = pd.DataFrame({"Month": names, "Units": [round(units) for units in months]})
    chart = alt.Chart(table).mark_bar(color="#0F766E", cornerRadius=5).encode(
        x=alt.X("Month", sort=None, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Units", title="Units made"),
        tooltip=["Month", "Units"],
    )
    st.altair_chart(chart, height=280, width="stretch")
    st.caption(
        f"An estimate: {ROOF_M2_PER_KW} m² for each kW, and PVGIS sunlight for Bengaluru, so it is less accurate "
        "far from the city. Overlapping shapes are counted once. It doesn't check shade, so measure the real roof "
        "before deciding."
    )


@st.cache_data(ttl="1d", max_entries=60, show_spinner=False)
def place_scene(text):
    """(the scene, a problem to show) for whatever was typed or pasted."""
    spot = find_place(text)
    if not spot:
        return None, "We couldn't find that place. Try the building's name with its area and city, or paste its Google Maps link."
    lat, lon, name, _ = spot
    elements = fetch_map(round(lat, 5), round(lon, 5))
    if elements is None:
        return None, "The free map servers didn't answer. Please try again in a minute."
    scene = build_place(lat, lon, name.split(",")[0] if len(name) > 70 else name, elements)
    if not scene:
        return None, f"We found {name}, but nobody has drawn its buildings on OpenStreetMap yet, so there are no real shapes to build. You can outline your roof yourself in Measure your roof."
    return scene, None


def build_typed_place():
    st.session_state.wanted_place = st.session_state.typed_place


@st.fragment  # building a place redraws only this part of the page
def neighbourhood_view():
    """A real neighbourhood in 3D, for any address or Google Maps link."""
    st.write("Paste a Google Maps link, or type any society or address. We build its real streets and buildings, and find the roofs.")
    with st.form("place", border=False):
        box, button = st.columns([4, 1], vertical_alignment="bottom")
        box.text_input("Google Maps link or address", key="typed_place", max_chars=600, placeholder="https://maps.app.goo.gl/...  or  Prestige Shantiniketan, Whitefield")
        button.form_submit_button("Build in 3D", type="primary", width="stretch", on_click=build_typed_place)

    place = None
    wanted = (st.session_state.get("wanted_place") or "").strip()
    if wanted:
        with st.spinner("Finding the place and building it in 3D..."):
            place, problem = place_scene(wanted)
        if problem:
            st.warning(problem, icon=":material/wrong_location:")
    place = place or start_place()
    st.iframe(neighbourhood_html(place), height=680, alt=f"3D model of the real buildings around {place['name']}, with and without solar panels.")
    known = sum(building["known"] for building in place["buildings"])
    st.caption(
        f"The shapes of the {len(place['buildings'])} buildings and the streets are real, © OpenStreetMap contributors. Heights are real for {known} of them, "
        "and guessed from the size for the rest. Walls, trees, lamps and traffic are drawn for illustration. "
        f"Panels keep a clear strip round the edge and leave the middle {1 - USABLE_SHARE:.0%} of each roof free for stairs and tanks. "
        "This is the most the roofs could hold. Societies often build less, to match what they use: South City's real plant is 500 kW. "
        f"Savings assume the building uses all the power at ₹{RETAIL_RATE:.2f} a unit. Building a place sends what you typed to OpenStreetMap and Esri."
    )


def section_name(anchor, name):
    """The section's name, worded as in the menu. Menu links jump to this spot."""
    st.html(f'<div class="section-name" id="{anchor}">{name}</div>')


# --- Welcome ---
# A real photo behind the headline, darkened on the left so the words stay readable.
st.html(
    "<style>.st-key-hero { background: linear-gradient(90deg, rgba(11, 43, 40, 0.95), rgba(11, 43, 40, 0.55)), "
    f"url({as_data_link('apartments-dhaka.jpg')}) center 70% / cover; }}</style>"
)
with st.container(key="hero"):
    st.html(f'<div class="brand"><img src="{logo_link()}" alt="SolarSabha logo"><span>Solar<b>Sabha</b></span></div>')
    st.title("Welcome to SolarSabha", anchor="welcome")
    st.header("Your roof is wasting sunshine. Let's fix that.", anchor=False)
    st.markdown(
        "#### Turn an empty rooftop and a baking car park into your building's own power station."
    )
    with st.container(key="down"):
        st.html('<a class="down" href="#space">Scroll down<span></span></a>')
with st.container(key="credit"):
    st.caption(credit("apartments-dhaka.jpg"))

# --- The space ---
st.space("large")
section_name("space", "Your space")
st.header("The power hiding in your building", anchor=False)
st.write("Here is what a sample block of 20 flats is sitting on.")
# Photo, then its card, then the credit, so the two cards always sit level.
spaces = [
    ("rooftop-gujarat.jpg", "Solar panels raised on frames over a flat roof in a town.",
     "roof", "On the rooftop, room for about", demo_roof_kw()),
    ("carport-usa.jpg", "A car park with a steel roof carrying solar panels.",
     "car", f"Over {DEMO_PARKING_BAYS} parking bays, about", parking_kw(DEMO_PARKING_BAYS)),
]
for column, (photo, description, icon, label, kw) in zip(st.columns(2), spaces):
    column.image(photo_path(photo), width="stretch", alt=description)
    column.html(f'<div class="space-card">{icon_html(icon, '130px')}<div><span>{label}</span><b>{kw} kW</b><span>about {kw * 1000 // PANEL_WATTS} panels of {PANEL_WATTS} W</span></div></div>')
    column.caption(credit(photo))
# --- Benefits ---
st.space("large")
section_name("benefits", "Benefits")
st.header("What's in it for you?", anchor=False)
for start in range(0, len(BENEFITS), 3):  # three cards to a row
    for column, (number, benefit) in zip(st.columns(3), list(enumerate(BENEFITS))[start : start + 3]):
        icon, heading, text = benefit
        with column.container(border=True, height="stretch", key=f"card-{number}"):
            st.html(icon_html(icon))
            st.subheader(heading, anchor=False)
            st.write(text)
if st.button("See your benefit month by month", type="primary", icon=":material/calendar_month:"):
    st.switch_page("views/monthly.py")

# --- 3D block ---
st.space("large")
section_name("see-it", "See it in 3D")
st.header("See your own street with solar", anchor=False)
neighbourhood_view()
if st.button("Compare with and without solar", type="primary", icon=":material/compare_arrows:"):
    st.switch_page("views/compare.py")

# --- Measure ---
st.space("large")
section_name("measure", "Measure your roof")
st.header("Measure your own roof", anchor=False)
st.write("Find your building on the satellite view, outline the space, and see the power it could make.")
measure()

# --- Real example ---
st.space("large")
section_name("real-example", "Real examples")
st.header("Your neighbours across town already did it", anchor=False)
with st.container(border=True):
    st.subheader(":material/apartment: L&T South City, Bengaluru", anchor=False)
    low, high = SOUTH_CITY_SAVING_A_YEAR
    before = 12 * SOUTH_CITY_COMMON_BILL_A_MONTH
    after = before - (low + high) / 2
    columns = st.columns(4)
    columns[0].metric("Flats", f"{REAL_EXAMPLE_FLATS:,}")
    columns[1].metric("Rooftop plant", f"{REAL_EXAMPLE_KW} kW")
    columns[2].metric("Units a month", f"{SOUTH_CITY_UNITS_A_MONTH:,}")
    columns[3].metric("Saved a year, about", f"₹{(low + high) // 2_00_000} lakh")
    st.markdown("**What they pay for lifts, pumps and common lights, a year**")
    bar_pair("South City common-area bill (₹ lakh)", before / 1_00_000, after / 1_00_000)
    columns = st.columns(4)
    columns[0].metric("Cost after subsidy", f"₹{SOUTH_CITY_NET_COST / 1_00_00_000:.2f} crore")
    columns[1].metric("Subsidy received", f"₹{SOUTH_CITY_SUBSIDY // 1_00_000} lakh")
    columns[2].metric("Paid back in about", f"{SOUTH_CITY_PAYBACK_YEARS} years")
    columns[3].metric("Per flat a year, about", f"₹{round((low + high) / 2 / REAL_EXAMPLE_FLATS, -2):,.0f}")
    st.caption(
        f"These are reported estimates, not meter readings: savings of ₹{low // 1_00_000} to {high // 1_00_000} lakh. Our check: PVGIS predicts about "
        f"{REAL_EXAMPLE_KW * sum(MONTHLY_UNITS_PER_KW) / 12:,.0f} units a month for {REAL_EXAMPLE_KW} kW, close to "
        f"their {SOUTH_CITY_UNITS_A_MONTH:,}. The article says the bill fell 30 to 40%, but ₹45 to 55 lakh out of "
        f"₹{before / 1_00_00_000:.1f} crore is 25 to 31%. The 'with solar' bar uses the middle of the saving range."
    )
    outline_map([[(lat, lon) for lon, lat in building["roof"]] for building in load_buildings()])
    st.caption(
        "The real place from above. Drag to move and use + to zoom in. The yellow lines mark the roofs. They started as "
        "OpenStreetMap outlines, and we lined them up with the photo by eye, because tall towers lean in satellite "
        "photos. The photo may be older than the panels."
    )
    st.write("Switched on in June 2025, it runs the lifts, pumps and common lights.")
    st.caption(
        f"Reported by [Mercom India]({REAL_EXAMPLE_LINK}), March 2026. The figures are theirs and we "
        "haven't checked them ourselves. It's a far bigger place than ours, so don't compare the totals."
    )

st.subheader("More societies across India", anchor=False)
st.write("Six that went solar, and one where it went wrong.")
city = st.pills("City", ["All", "Bengaluru", "Mumbai", "Pune", "Delhi NCR", "Hyderabad", "Chennai"], default="All", required=True)
st.html(societies_html(city))
st.caption(
    "Figures are from the linked news reports, and most savings are estimates by the society or its installer. "
    f"Where we worked out CO₂ ourselves, we used {CO2_KG_PER_UNIT} kg for each unit of electricity."
)
