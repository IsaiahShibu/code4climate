import pytest

from backend.area import covered_area, safe_shapes, area_m2, power_from_area


def test_square_at_the_equator_by_hand():
    # 0.001 degrees is 111.32 m, so the square is 111.32 x 111.32 = 12,392.14 m2.
    square = [(0, 0), (0, 0.001), (0.001, 0.001), (0.001, 0)]
    assert area_m2(square) == pytest.approx(12_392.14, abs=0.01)


def test_two_corners_have_no_area():
    assert area_m2([(12.9, 77.5), (12.91, 77.51)]) == 0


def test_power_from_area_by_hand():
    # 500 m2, 70% usable = 350 m2, at 10 m2 per kW = 35 kW.
    kw, months = power_from_area(500, 0.7)
    assert kw == pytest.approx(35)
    assert sum(months) == pytest.approx(35 * 1519.11)


SQUARE = [(0, 0), (0, 0.001), (0.001, 0.001), (0.001, 0)]


def test_drawing_the_same_shape_twice_does_not_grow():
    assert covered_area([SQUARE, SQUARE]) == area_m2(SQUARE)


def test_half_overlapping_squares():
    shifted = [(lat, lon + 0.0005) for lat, lon in SQUARE]
    assert abs(covered_area([SQUARE, shifted]) / area_m2(SQUARE) - 1.5) < 0.01


def test_courtyard_is_subtracted():
    # A square with a square hole half as wide: three quarters of the area is left.
    outer = [(0, 0), (0, 0.001), (0.001, 0.001), (0.001, 0)]
    hole = [(0.00025, 0.00025), (0.00075, 0.00025), (0.00075, 0.00075), (0.00025, 0.00075)]
    shape = outer + [outer[0]] + hole + [hole[0]]
    assert abs(area_m2(shape) / area_m2(outer) - 0.75) < 1e-9


def test_bad_outlines_from_the_browser_are_dropped():
    good = [[12.9, 77.5], [12.9, 77.501], [12.901, 77.501]]
    bad = ["hello", [["a", 1]], [[float("nan"), 77]], [[12.9, 77.5], [40, 2]], [[999, 999]], None, [], 7]
    assert safe_shapes([good, *bad]) == [[tuple(c) for c in good]]
    assert safe_shapes("nonsense") == [] and safe_shapes(None) == []
    assert len(safe_shapes([good] * 1000)) == 30
    assert len(safe_shapes([[[12.9, 77.5]] * 5000])[0]) == 300


def test_building_description_is_short_plain_text():
    from backend.area import describe_building

    found = {"name": "Tower A", "address": "Arekere", "kind": "apartments", "floors": "14"}
    assert describe_building(found) == ["Building: Tower A", "Where: Arekere", "Type: apartments", "Floors: 14"]
    assert describe_building({"kind": "yes", "name": 7}) == ["Building: no name on the map", "Floors: not on the map"]
    assert describe_building("junk") == []


def test_picked_search_result_is_checked():
    from backend.area import picked_spot

    assert picked_spot({"lat": 12.9, "lon": 77.5, "name": "Tower  A"}) == (12.9, 77.5, "Tower A", True)
    assert picked_spot({"missing": True}) is None
    assert picked_spot({"lat": "nan", "lon": 1, "name": "x"}) is None
    assert picked_spot(None) is None
