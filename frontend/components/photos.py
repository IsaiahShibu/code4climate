"""Real photos from Wikimedia Commons, with the credit each licence asks for."""

import base64
from pathlib import Path

PHOTO_FOLDER = Path(__file__).parent.parent.parent / "photos"
COMMONS = "https://commons.wikimedia.org/wiki/File:"
BY_SA = "[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)"
BY = "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)"

# file name: (what it shows, who took it, page on Commons, licence)
PHOTOS = {
    "apartments-dhaka.jpg": (
        "Solar rooftops among apartment blocks in Dhaka, Bangladesh",
        "A S M Jobaer",
        "Rooftop_solar_photovoltaic_array_and_apartment_buildings_in_Bashundhara_Residential_Area,_Dhaka.jpg",
        BY_SA,
    ),
    "rooftop-gujarat.jpg": (
        "Panels raised over a home's roof in Mehsana, Gujarat",
        "Nizil Shah",
        "Rooftop_Solar_panels_on_homes_in_Mehsana,_Gujarat,_India.jpg",
        BY_SA,
    ),
    "carport-usa.jpg": (
        "A solar roof over a car park in the United States",
        "G. Edward Johnson",
        "American_Public_University_solar_carport_2022-08-07_13-40-16.jpg",
        BY,
    ),
}


def photo_path(name):
    return str(PHOTO_FOLDER / name)


def credit(name):
    shows, who, page, licence = PHOTOS[name]
    return f"{shows}. Photo: [{who}]({COMMONS}{page}), {licence}, cropped."


def as_data_link(name):
    """The photo packed into a link, so CSS can use it as a background."""
    code = base64.b64encode((PHOTO_FOLDER / name).read_bytes()).decode()
    return f"data:image/jpeg;base64,{code}"
