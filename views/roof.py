import plotly.graph_objects as go
import streamlit as st

from solar.flats import biggest_shared_plant_kw, load_flats
from solar.numbers import (
    DEMO_NEIGHBOUR,
    DEMO_ROOF,
    DEMO_TANK,
    MIN_SHARED_PLANT_KW,
    ROOF_M2_PER_KW,
    SEASONS,
)
from solar.remember import remember
from solar.roof import neighbour_box, study_roof, tank_box

CORNERS = ["North-west", "North-east", "South-west", "South-east"]
SIDES = ["South", "North", "East", "West"]
ALL_YEAR = "Any of the three"

st.title("How much solar fits on the roof?")
st.caption("The starting measurements are made up for the demo building. Change them to match a real roof.")


def metres(column, label, name, default, low, high):
    return column.number_input(label, min_value=low, max_value=high, **remember(name, default))


roof, tank_part, next_door = st.columns(3)
roof.markdown("**Roof**")
length = metres(roof, "Length, east to west (m)", "roof_length", DEMO_ROOF["length"], 5, 60)
width = metres(roof, "Width, north to south (m)", "roof_width", DEMO_ROOF["width"], 5, 60)

tank_part.markdown("**Water tank**")
corner = tank_part.selectbox("Corner", CORNERS, **remember("tank_corner", DEMO_TANK["corner"]))
size = metres(tank_part, "Side of the tank (m)", "tank_size", DEMO_TANK["size"], 0, 10)
tank_height = metres(tank_part, "Tank height (m)", "tank_height", DEMO_TANK["height"], 0, 10)

next_door.markdown("**Neighbouring building**")
side = next_door.selectbox("Which side", SIDES, **remember("next_side", DEMO_NEIGHBOUR["side"]))
gap = metres(next_door, "Distance from our roof (m)", "next_gap", DEMO_NEIGHBOUR["gap"], 0, 50)
extra = metres(next_door, "Height above our roof (m)", "next_height", DEMO_NEIGHBOUR["extra_height"], 0, 50)

tank = tank_box(length, width, corner, size, tank_height)
neighbour = neighbour_box(length, width, side, gap, extra)
squares, shade, fits = study_roof(length, width, tank, neighbour)

legal = biggest_shared_plant_kw(load_flats())
biggest = min(fits, legal)

columns = st.columns(3)
columns[0].metric("Fits on this roof", f"{fits} kW")
columns[1].metric("Legal limit for the flats", f"{legal} kW")
columns[2].metric("Shade-free roof", f"{len(set(squares) - set().union(*shade.values()))} m²")
st.caption(f"One kW needs about {ROOF_M2_PER_KW} m² of roof with no shade from 9 AM to 3 PM.")

if biggest < MIN_SHARED_PLANT_KW:
    st.error(
        f"A shared plant must be at least {MIN_SHARED_PLANT_KW} kW, and this roof is too small or too shaded. "
        "The other pages still show the last plant size."
    )
else:
    if st.session_state["plant_kw"] > biggest:
        st.session_state["plant_kw"] = biggest
        st.info(f"The plant size is now {biggest} kW, the most this building can have.")
    if biggest > MIN_SHARED_PLANT_KW:
        st.slider(
            "Plant size (kW)",
            min_value=MIN_SHARED_PLANT_KW,
            max_value=biggest,
            **remember("plant_kw"),
        )
    else:
        st.session_state["plant_kw"] = biggest
        st.write(f"The plant size is {biggest} kW, the only size possible.")

st.subheader("Shade on the roof, seen from above")
season = st.radio("Shade on", [ALL_YEAR, *SEASONS], horizontal=True, **remember("season", ALL_YEAR))
shaded = set().union(*shade.values()) if season == ALL_YEAR else shade[season]

# One colour per kind of square: edge strip, sunny, shaded, tank.
EDGE, SUNNY, SHADED, TANK = 0, 1, 2, 3
grid = [[EDGE] * length for _ in range(width)]
for row in range(width):
    for column in range(length):
        x, y = column + 0.5, row + 0.5
        if tank[0] < x < tank[1] and tank[2] < y < tank[3]:
            grid[row][column] = TANK
for x, y in squares:
    grid[int(y)][int(x)] = SHADED if (x, y) in shaded else SUNNY

names = ["Clear strip", "Sunny", "Shaded", "Water tank"]
colors = ["#E6EBE8", "#F2C14E", "#5B6B7A", "#2F6DB5"]
chart = go.Figure(
    go.Heatmap(
        z=grid,
        x=[column + 0.5 for column in range(length)],
        y=[row + 0.5 for row in range(width)],
        zmin=-0.5,
        zmax=3.5,
        colorscale=[[(i + end) / 4, color] for i, color in enumerate(colors) for end in (0, 1)],
        showscale=False,
        xgap=1,
        ygap=1,
        customdata=[[names[kind] for kind in line] for line in grid],
        hovertemplate="%{customdata}<extra></extra>",
    )
)
for name, color in zip(names, colors):
    chart.add_scatter(x=[None], y=[None], mode="markers", name=name, marker=dict(color=color, symbol="square", size=12))
chart.update_layout(
    height=420,
    margin=dict(l=0, r=0, t=30, b=0),
    legend=dict(orientation="h", y=1.1, x=0),
    xaxis=dict(title="Metres, west to east", showgrid=False, zeroline=False, constrain="domain"),
    yaxis=dict(title="Metres, south to north", showgrid=False, zeroline=False, scaleanchor="x", constrain="domain"),
)
st.plotly_chart(chart, width="stretch", config={"displayModeBar": False})
st.caption(f"North is at the top. The neighbouring building is on the {side.lower()} side.")

columns = st.columns(len(SEASONS))
for column, (name, lost) in zip(columns, shade.items()):
    column.metric(f"Shaded on {name}", f"{len(lost)} m²")
