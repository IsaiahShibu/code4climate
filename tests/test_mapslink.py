from solar.mapslink import open_short_link, place_in_link


def test_pin_is_used_rather_than_the_screen_centre():
    link = "https://www.google.com/maps/place/Somewhere/@12.9,77.4,17z/data=!3m1!8m2!3d12.9345!4d77.6060"
    assert place_in_link(link) == "12.9345, 77.6060"


def test_links_with_only_a_position_or_a_name():
    assert place_in_link("https://maps.google.com/?q=12.9345%2C77.6060") == "12.9345, 77.6060"
    assert place_in_link("https://www.google.com/maps/place/Christ+University/data=!4m2") == "Christ University"
    assert place_in_link("https://maps.google.com/?q=Christ+University&ftid=0x1") == "Christ University"


def test_other_websites_are_never_opened():
    assert open_short_link("https://example.com/abc") == ""
