"""Puts a 3D page together: the three.js library, our shared code and the data.

Our copy of three.js is in vendor/, so the 3D view doesn't need it from the internet.
"""

import base64
import json
from pathlib import Path

HERE = Path(__file__).parent
LIBRARY = {
    "three": HERE / "vendor" / "three.module.js",
    "OrbitControls": HERE / "vendor" / "OrbitControls.js",
    "RoomEnvironment": HERE / "vendor" / "RoomEnvironment.js",
    "scenekit": HERE / "scenekit.js",
}


def library_links():
    """Pack each code file into a link the page can import without a server."""
    links = {name: "data:text/javascript;base64," + base64.b64encode(file.read_bytes()).decode() for name, file in LIBRARY.items()}
    return json.dumps({"imports": links})


def fill_page(page, data):
    """Put the library links and our data into a 3D page.

    Building names come from a public map, so every "<" is written in code. That
    way a name can never close our script and run as one of its own.
    """
    text = page.read_text().replace("__IMPORTS__", library_links())
    return text.replace("__DATA__", json.dumps(data).replace("<", "\\u003c"))
