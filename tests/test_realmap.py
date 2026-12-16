from solar.realmap import load_buildings, load_neighbours, metres, south_city_html


def test_buildings_have_heights():
    buildings = load_buildings()
    assert len(buildings) == 8
    # D Block and friends: a 20-floor building at 3 m a floor is 60 m.
    assert max(b["height"] for b in buildings) == 60


def test_middle_of_the_photo_is_zero_and_the_page_is_filled_in():
    assert metres(77.59025, 12.88725) == (0, 0)  # halfway across and halfway up
    page = south_city_html()
    assert "__DATA__" not in page and "__IMPORTS__" not in page


def test_neighbours_are_low_buildings():
    around = load_neighbours()
    assert len(around) > 1000
    assert min(b["height"] for b in around) >= 3


def test_tall_towers_lean_further_than_low_buildings():
    # Roofs are drawn where they appear in the photo: west of the tower's base.
    def shift(building):
        west = [min(lon for lon, _ in building[key]) for key in ("outline", "roof")]
        return (west[0] - west[1]) * 108_500  # metres in a degree of longitude here

    buildings = load_buildings()
    tall, low = buildings[7], buildings[5]  # a 20-floor tower and the small hut
    assert 20 < shift(tall) < 35
    assert 0 <= shift(low) < 5
