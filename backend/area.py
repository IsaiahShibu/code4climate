"""How big an outline drawn on the map is, and the solar power it could give."""

from math import cos, radians

from backend.numbers import MONTHLY_UNITS_PER_KW, ROOF_M2_PER_KW

METRES_PER_DEGREE = 111_320  # one degree of latitude, roughly


def area_m2(corners):
    """Area inside the corners, each given as (latitude, longitude).

    The corners are turned into metres, then measured with the shoelace formula.
    """
    if len(corners) < 3:
        return 0.0
    squeeze = cos(radians(corners[0][0]))  # degrees of longitude get narrower away from the equator
    first_lat, first_lon = corners[0]
    points = [
        ((lon - first_lon) * METRES_PER_DEGREE * squeeze, (lat - first_lat) * METRES_PER_DEGREE)
        for lat, lon in corners
    ]
    total = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def power_from_area(area, usable_share):
    """Plant size in kW and the units it makes in each month."""
    kw = area * usable_share / ROOF_M2_PER_KW
    return kw, [kw * units for units in MONTHLY_UNITS_PER_KW]


def inside(x, y, corners):
    """Is the point inside the outline? Count the sides a line to the right crosses."""
    yes = False
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            yes = not yes
    return yes


def safe_shapes(shapes, most_shapes=30, most_corners=300):
    """Keep only sensible outlines. They come from the visitor's browser, so a
    broken or hostile one must not be able to crash or slow down the site."""
    clean = []
    for shape in (shapes if isinstance(shapes, list) else [])[:most_shapes]:
        try:
            corners = [(float(lat), float(lon)) for lat, lon in shape[:most_corners]]
        except (TypeError, ValueError):
            continue
        near = all(abs(lat) <= 80 and abs(lon) <= 180 and abs(lat - corners[0][0]) < 0.1 and abs(lon - corners[0][1]) < 0.1 for lat, lon in corners)
        if corners and near:  # also drops "not a number" and outlines many kilometres wide
            clean.append(corners)
    return clean


def describe_building(found):
    """Plain sentences about the selected building. The details come from the
    visitor's browser, so only short text is accepted."""
    if not isinstance(found, dict):
        return []
    def clean(key):
        value = found.get(key)
        return " ".join(value.split())[:150] if isinstance(value, str) else ""
    name, address, kind, floors = clean("name"), clean("address"), clean("kind"), clean("floors")
    lines = [f"Building: {name or 'no name on the map'}"]
    if address:
        lines.append(f"Where: {address}")
    if kind and kind != "yes":
        lines.append(f"Type: {kind.replace('_', ' ')}")
    lines.append(f"Floors: {floors or 'not on the map'}")
    return lines


def picked_spot(picked):
    """(latitude, longitude, name, True) for a place picked in the search box, or
    None. It comes from the visitor's browser, so it is checked first."""
    try:
        lat, lon, name = float(picked["lat"]), float(picked["lon"]), str(picked["name"])
    except (TypeError, KeyError, ValueError):
        return None
    if not (abs(lat) <= 80 and abs(lon) <= 180):  # also drops "not a number"
        return None
    return lat, lon, " ".join(name.split())[:150], True


def covered_area(shapes, steps=120):
    """Area covered by all the shapes, counting overlapping ground only once.

    For each shape we lay a fine grid over it and check how much of it an
    earlier shape already covers.
    """
    total, earlier = 0.0, []
    for shape in [shape for shape in shapes if len(shape) >= 3]:
        new_share = 1.0
        if earlier:
            lats, lons = zip(*shape)
            points = [
                (min(lats) + (max(lats) - min(lats)) * (i + 0.5) / steps,
                 min(lons) + (max(lons) - min(lons)) * (j + 0.5) / steps)
                for i in range(steps)
                for j in range(steps)
            ]
            mine = [point for point in points if inside(*point, shape)]
            fresh = [point for point in mine if not any(inside(*point, other) for other in earlier)]
            new_share = len(fresh) / len(mine) if mine else 0.0
        total += area_m2(shape) * new_share
        earlier.append(shape)
    return total
