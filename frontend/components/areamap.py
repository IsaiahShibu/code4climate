"""The satellite map: search, draw on it, or just look. The drawing part is in areamap.js."""

from pathlib import Path

import streamlit as st

from backend.area import safe_shapes
from backend.mapslink import open_short_link

_MAP = st.components.v2.component(
    "solar_area_map",
    html="""
<div class="wrap">
  <div class="search draw">
    <input type="text" aria-label="Search for your building, area or address" autocomplete="off"
           placeholder="Type your full address, or paste a Google Maps link">
    <button data-do="locate">My location</button>
    <ul></ul>
  </div>
  <div class="map">
  <canvas aria-label="Satellite map. Click to mark the corners of a roof or car park."></canvas>
  <div class="note draw" role="status"></div>
  <div class="bar">
    <button data-do="in" aria-label="Zoom in">+</button><button data-do="out" aria-label="Zoom out">−</button>
    <button class="draw" data-do="auto" aria-pressed="false">Auto outline a building</button>
    <button class="draw" data-do="next">Finish shape</button>
    <button class="draw" data-do="undo">Undo</button><button class="draw" data-do="clear">Clear</button>
    <button class="view" data-do="outlines" aria-pressed="true">Show / hide building outlines</button>
  </div>
  <div class="credit">Imagery © Esri, Maxar, Earthstar Geographics · Search © OpenStreetMap, Esri · Outlines © OpenStreetMap</div>
  </div>
</div>
""",
    css="""
.wrap { font-family: system-ui; }
.map { position: relative; border-radius: 14px; overflow: hidden; }
canvas { display: block; width: 100%; height: 540px; cursor: crosshair; touch-action: none; }
.viewing canvas { cursor: grab; }
@media (max-width: 900px) { canvas { height: 400px; } button { min-height: 44px; } .credit { bottom: auto !important; top: 4px; left: 8px; } }
.viewing .draw, .wrap:not(.viewing) .view { display: none; }
.searching canvas, .searching .bar, .searching .credit { display: none; }
.searching .search { margin-bottom: 0; }
.searching .map { overflow: visible; }
.searching .note { position: static; display: inline-block; margin-top: 8px; }
.searching .note:empty { display: none; }
.search { position: relative; margin-bottom: 10px; z-index: 5; display: flex; gap: 8px; align-items: center; }
.search button { flex: none; background: #0F766E; color: #fff; box-shadow: none; padding: 12px 18px; }
input { flex: 1; min-width: 0; box-sizing: border-box; border: 1px solid #C9C5B8; border-radius: 10px; padding: 12px 14px;
        font-size: 16px; background: #fff; color: #16302B; }
ul { list-style: none; margin: 4px 0 0; padding: 0; border-radius: 10px; overflow: hidden; background: #fff; color: #16302B;
     position: absolute; top: 100%; left: 0; right: 0; box-shadow: 0 8px 24px rgba(0,0,0,.3); }
li { padding: 8px 14px; cursor: pointer; }
li span { display: block; font-size: 12px; color: #5b6b67; }
li.picked, li:hover { background: #FDE68A; }
.note { position: absolute; left: 12px; bottom: 62px; padding: 6px 12px; border-radius: 8px; font-size: 14px;
        background: #16302B; color: #fff; }
.note:empty { display: none; }
.bar { position: absolute; left: 12px; bottom: 12px; display: flex; gap: 8px; flex-wrap: wrap; }
button { border: 0; border-radius: 999px; padding: 8px 16px; font: 700 15px system-ui; cursor: pointer;
         background: #fff; color: #16302B; box-shadow: 0 3px 12px rgba(0,0,0,.35); }
button[aria-pressed="true"] { background: #FBBF24; }
.credit { position: absolute; right: 8px; bottom: 2px; font-size: 11px; color: #fff; text-shadow: 0 0 4px #000; }
""",
    js=(Path(__file__).parent / "areamap.js").read_text(),
)


def area_map(centre, places):
    """A map you can search and draw on. Returns the shapes drawn on it, and what
    the map says about the building that was selected (or None).

    `places` is {name: (latitude, longitude)}, offered before anything is typed.
    """
    offered = [{"name": name, "detail": "", "lat": lat, "lon": lon} for name, (lat, lon) in places.items()]
    # A pasted short link is opened here, and the answer goes back to the map.
    link = st.session_state.get("area-map", {}).get("link")
    opened = {"link": link, "found": open_short_link(link)} if link else None
    result = _MAP(key="area-map", data={"centre": list(centre), "places": offered, "opened": opened},
                  default={"shapes": [], "link": "", "found": None}, on_shapes_change=lambda: None,
                  on_link_change=lambda: None, on_found_change=lambda: None)
    return safe_shapes(result.shapes), result.found


def place_search(centre):
    """The same search box without a map. Returns the place picked, or None."""
    link = st.session_state.get("place-search", {}).get("link")
    opened = {"link": link, "found": open_short_link(link)} if link else None
    result = _MAP(key="place-search", data={"centre": list(centre), "places": [], "opened": opened, "searchOnly": True},
                  default={"picked": None, "link": ""}, on_picked_change=lambda: None, on_link_change=lambda: None,
                  on_shapes_change=lambda: None, on_found_change=lambda: None)
    return result.picked


def outline_map(outlines, zoom=17):
    """A view-only satellite map with building outlines, each a list of (latitude, longitude)."""
    points = [point for outline in outlines for point in outline]
    latitudes, longitudes = zip(*points)
    centre = [(min(latitudes) + max(latitudes)) / 2, (min(longitudes) + max(longitudes)) / 2]
    _MAP(key="outline-map", data={"centre": centre, "zoom": zoom, "viewOnly": True, "outlines": outlines, "places": []})
