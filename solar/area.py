"""How big an outline drawn on the map is, and the solar power it could give."""

from math import cos, radians

from solar.numbers import MONTHLY_UNITS_PER_KW, ROOF_M2_PER_KW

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


def covered_area(shapes, steps=200):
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
