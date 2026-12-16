"""Where the shade falls on the roof, and how many kW of panels fit.

We cut the roof into squares of 1 m x 1 m. x is metres going east, y is metres
going north, and (0, 0) is the south-west corner of the roof.
A box is (west, east, south, north, height), with height measured from our roof.
"""

from math import cos, radians, sin

from backend.numbers import (
    BENGALURU_LATITUDE,
    DEMO_NEIGHBOUR,
    DEMO_ROOF,
    DEMO_TANK,
    NEIGHBOUR_DEPTH_M,
    ROOF_EDGE_M,
    ROOF_M2_PER_KW,
    SEASONS,
    SHADE_FREE_HOURS,
)


def sun_direction(season, hour):
    """Which way the sun is: how much east, how much north, how much up."""
    lat = radians(BENGALURU_LATITUDE)
    tilt = radians(SEASONS[season])
    turn = radians(15 * (hour - 12))  # the sun moves 15 degrees an hour
    east = -cos(tilt) * sin(turn)
    north = cos(lat) * sin(tilt) - sin(lat) * cos(tilt) * cos(turn)
    up = sin(lat) * sin(tilt) + cos(lat) * cos(tilt) * cos(turn)
    return east, north, up


def blocks_sun(box, x, y, sun):
    """Does this box stand between the point (x, y) on the roof and the sun?

    Walk from the point towards the sun. The box blocks it if we pass through
    the box's outline before we have climbed above its top.
    """
    west, east_side, south, north_side, height = box
    east, north, up = sun
    start, end = 0, height / up  # after `end` steps we are above the box
    for position, step, low, high in [(x, east, west, east_side), (y, north, south, north_side)]:
        if step == 0:
            if not low <= position <= high:
                return False
        else:
            first, second = sorted([(low - position) / step, (high - position) / step])
            start, end = max(start, first), min(end, second)
    return start <= end


def tank_box(length, width, corner, size, height):
    west = 0 if "west" in corner else max(length - size, 0)
    south = 0 if "South" in corner else max(width - size, 0)
    return (west, west + size, south, south + size, height)


def neighbour_box(length, width, side, gap, extra_height):
    """The building next door, as long as that whole side of our roof."""
    depth = NEIGHBOUR_DEPTH_M
    boxes = {
        "South": (0, length, -gap - depth, -gap),
        "North": (0, length, width + gap, width + gap + depth),
        "West": (-gap - depth, -gap, 0, width),
        "East": (length + gap, length + gap + depth, 0, width),
    }
    return (*boxes[side], extra_height)


def panel_squares(length, width, tank):
    """Centres of the squares that could take panels: not edge strip, not tank."""
    west, east, south, north, _ = tank
    squares = []
    for column in range(ROOF_EDGE_M, length - ROOF_EDGE_M):
        for row in range(ROOF_EDGE_M, width - ROOF_EDGE_M):
            x, y = column + 0.5, row + 0.5
            if not (west < x < east and south < y < north):
                squares.append((x, y))
    return squares


def shaded_squares(squares, boxes, season):
    """The squares that are in shade at any of the shade-free hours."""
    suns = [sun_direction(season, hour) for hour in SHADE_FREE_HOURS]
    return {
        (x, y)
        for x, y in squares
        if any(blocks_sun(box, x, y, sun) for box in boxes for sun in suns)
    }


def study_roof(length, width, tank, neighbour):
    """Returns the panel squares, the shaded ones per season, and kW that fit."""
    squares = panel_squares(length, width, tank)
    shade = {season: shaded_squares(squares, [tank, neighbour], season) for season in SEASONS}
    never_shaded = set(squares) - set().union(*shade.values())
    return squares, shade, len(never_shaded) // ROOF_M2_PER_KW


def demo_roof_kw():
    length, width = DEMO_ROOF["length"], DEMO_ROOF["width"]
    tank = tank_box(length, width, **DEMO_TANK)
    neighbour = neighbour_box(length, width, **DEMO_NEIGHBOUR)
    return study_roof(length, width, tank, neighbour)[2]
