"""A real apartment block in Kengeri in 3D, from true building outlines.

The shapes are from OpenStreetMap and saved in data/kengeri.json, in metres
east and north of the block's middle. Floors, colours and trees are not real.
"""

import json
from pathlib import Path

from solar.area import inside
from solar.numbers import FLOOR_HEIGHT_M, KENGERI_FLOORS, PANEL_ROW_GAP_M, PANEL_SIZE_M, PANEL_WATTS, ROOF_EDGE_M
from solar.scene3d import fill_page

MAP_FILE = Path(__file__).parent.parent / "data" / "kengeri.json"
PAGE = Path(__file__).parent / "realblock.html"


def fits(x, y, outline):
    """Does a whole panel, with clear space around it, sit inside the roof?"""
    half_width, half_depth = PANEL_SIZE_M[0] / 2 + ROOF_EDGE_M, PANEL_SIZE_M[1] / 2 + ROOF_EDGE_M
    return all(
        inside(x + dx, y + dy, outline)
        for dx in (-half_width, 0, half_width)
        for dy in (-half_depth, 0, half_depth)
    )


def panel_spots(outline):
    """Middles of the panels that fit on a roof, in rows facing south."""
    easts, norths = zip(*outline)
    spots = []
    y = min(norths)
    while y < max(norths):
        x = min(easts)
        while x < max(easts):
            if fits(x, y, outline):
                spots.append((round(x, 2), round(y, 2)))
                x += PANEL_SIZE_M[0] + 0.03  # the next panel touches this one
            else:
                x += 0.5
        y += PANEL_ROW_GAP_M
    return spots


def block_panels():
    """Every panel spot on the block's two roofs."""
    return [spot for outline in json.loads(MAP_FILE.read_text())["block"] for spot in panel_spots(outline)]


def block_kw():
    return len(block_panels()) * PANEL_WATTS / 1000


def real_block_html():
    data = json.loads(MAP_FILE.read_text())
    data.update(panels=block_panels(), panelSize=PANEL_SIZE_M, floors=KENGERI_FLOORS, floorHeight=FLOOR_HEIGHT_M)
    return fill_page(PAGE, data)
