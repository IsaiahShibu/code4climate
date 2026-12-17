import json

import pytest

from backend import place
from frontend.components.page3d import neighbourhood_html
from backend.neighbourhood import build_place, find_roofs, floors_of, panel_spots, read_map, size_of, start_place


def small_map(name="Test Heights"):
    """A 40 m by 20 m building around the spot, and a street, as OpenStreetMap sends them."""
    up, along = 10 / 111_320, 20 / 111_320  # on the equator, so degrees are equal both ways
    corners = [(-up, -along), (-up, along), (up, along), (up, -along)]
    nodes = [{"type": "node", "id": i, "lat": lat, "lon": lon} for i, (lat, lon) in enumerate(corners)]
    street = [{"type": "node", "id": 10, "lat": -0.0003, "lon": -0.001}, {"type": "node", "id": 11, "lat": -0.0003, "lon": 0.001}]
    return nodes + street + [
        {"type": "way", "id": 1, "nodes": [0, 1, 2, 3, 0], "tags": {"building": "apartments", "building:levels": "7", "name": name}},
        {"type": "way", "id": 2, "nodes": [10, 11], "tags": {"highway": "residential"}},
    ]


def test_map_is_read_in_metres():
    found = read_map(small_map(), 0, 0)
    building = found["buildings"][0]
    assert size_of(building["outline"]) == pytest.approx(800)  # 40 m x 20 m
    assert building["floors"] == 7 and building["known"]
    assert len(found["streets"]) == 1


def test_panels_by_hand():
    # A 10 m square with 1 m left clear is 8 m wide: 8 / 2.302 = 3 panels across.
    spots = panel_spots([(0, 0), (10, 0), (10, 10), (0, 10)])
    rows = {y for _, y in spots}
    assert len(rows) in (3, 4) and len(spots) == 3 * len(rows)


def test_roof_is_found_and_picked():
    scene = build_place(0, 0, "Here", small_map())
    assert scene["buildings"][0]["picked"] and len(scene["buildings"][0]["panels"]) > 50
    assert build_place(0, 0, "Nothing here", small_map()[:6]) is None  # no buildings mapped


def test_floors():
    assert floors_of({"building:levels": "12"}, 500) == (12, True)
    assert floors_of({"height": "30 m"}, 500) == (10, True)
    assert floors_of({"building:levels": "lots"}, 700) == (5, False)


def test_a_nasty_name_cannot_run_code():
    page = neighbourhood_html(build_place(0, 0, "</script><script>alert(1)</script>", small_map("<img src=x onerror=alert(1)>")))
    assert "alert(1)</script>" not in page and "<img src=x" not in page


def test_start_place_is_south_city():
    scene = start_place()
    picked = [b for b in scene["buildings"] if b.get("picked")]
    assert scene["name"].startswith("L&T South City")
    assert sum(b["floors"] == 20 for b in picked) >= 3  # its tall towers are chosen by themselves


@pytest.mark.parametrize("text", [
    "12.8873, 77.5898",
    "https://www.google.com/maps/place/South+City/@12.9,77.4,17z/data=!3m1!8m2!3d12.8873!4d77.5898",
    "https://www.google.com/maps?q=12.8873,77.5898",
    "https://www.google.com/maps/@12.8873,77.5898,18z",
])
def test_links_and_coordinates_need_no_search(text, monkeypatch):
    monkeypatch.setattr(place, "get_json", lambda *a, **k: pytest.fail("no search needed"))
    assert place.find_place(text)[:2] == (12.8873, 77.5898)


def test_short_link_is_opened(monkeypatch):
    monkeypatch.setattr(place, "open_short_link", lambda link: "12.5, 77.5")
    assert place.find_place("maps.app.goo.gl/abc")[:2] == (12.5, 77.5)


def test_address_search_and_no_answer(monkeypatch):
    def answer(link, values, timeout=10):
        if "nominatim" in link:
            return []
        return {"candidates": [{"score": 91, "address": "1 Test Road", "location": {"x": 77.1, "y": 12.1}, "attributes": {"Addr_type": "PointAddress"}}]}

    monkeypatch.setattr(place, "get_json", answer)
    assert place.find_place("1 Test Road, Bengaluru") == (12.1, 77.1, "1 Test Road", True)
    monkeypatch.setattr(place, "get_json", lambda *a, **k: (_ for _ in ()).throw(OSError()))
    assert place.find_place("1 Test Road, Bengaluru") is None
    assert place.find_place("x") is None


def test_typed_places_are_searched_in_india_only(monkeypatch):
    asked = []
    monkeypatch.setattr(place, "get_json", lambda link, values, timeout=10: asked.append(values) or ([] if "nominatim" in link else {"candidates": []}))
    place.find_place("600028")
    assert asked[0]["countrycodes"] == "in" and asked[-1]["countryCode"] == "IND"



def test_the_match_with_more_of_your_words_comes_first():
    far = (12.93, 77.60, "Christ University, S.G Palya", True)
    near = (12.86, 77.43, "Chirst University - Kengeri Campus", True)
    rough = (12.90, 77.50, "Kengeri Campus Road", False)
    assert place.best_first([rough, far, near, near], "christ university kengeri campus") == [near, far, rough]


def test_a_searched_building_is_picked_even_if_it_is_not_a_home():
    def box(x, size, home):
        outline = [(x - size, -size), (x + size, -size), (x + size, size), (x - size, size)]
        return {"outline": outline, "home": home, "area": (2 * size) ** 2, "floors": 3}

    college, flats = box(0, 15, False), box(100, 30, True)
    roofs = find_roofs([flats, college])
    assert roofs[0] is college and college["picked"] and college["searched"]


def test_unrelated_results_are_not_shown():
    assert place.looks_like("Brigade Petunia", "Brigade Petunia, Banashankari")
    assert not place.looks_like("Brigade Petunia", "Petu Cafe, Mandla")
    assert place.looks_like("christ university kengeri campus", "Chirst University - Kengeri Campus")
    assert not place.looks_like("zzqxv blorp bangalore", "Bangalore, Karnataka")


def test_a_search_selects_only_the_building_at_the_spot():
    def box(x, size):
        outline = [(x - size, -size), (x + size, -size), (x + size, size), (x - size, size)]
        return {"outline": outline, "home": True, "area": (2 * size) ** 2, "floors": 3}

    mine, big_neighbour = box(0, 8), box(80, 30)
    find_roofs([big_neighbour, mine], searched_spot=True)
    assert mine["picked"] and not big_neighbour["picked"]

    far = box(200, 30)
    find_roofs([far], searched_spot=True)
    assert not far["picked"]  # nothing close by, so nothing is selected
