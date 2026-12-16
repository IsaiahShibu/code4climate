from backend.realmap import load_buildings


def test_buildings_have_heights():
    buildings = load_buildings()
    assert len(buildings) == 8
    # D Block and friends: a 20-floor building at 3 m a floor is 60 m.
    assert max(b["height"] for b in buildings) == 60


def test_tall_towers_lean_further_than_low_buildings():
    # Roofs are drawn where they appear in the photo: west of the tower's base.
    def shift(building):
        west = [min(lon for lon, _ in building[key]) for key in ("outline", "roof")]
        return (west[0] - west[1]) * 108_500  # metres in a degree of longitude here

    buildings = load_buildings()
    tall, low = buildings[7], buildings[5]  # a 20-floor tower and the small hut
    assert 20 < shift(tall) < 35
    assert 0 <= shift(low) < 5
