from backend.mapslink import open_short_link, place_in_link


def test_pin_is_used_rather_than_the_screen_centre():
    link = "https://www.google.com/maps/place/Somewhere/@12.9,77.4,17z/data=!3m1!8m2!3d12.9345!4d77.6060"
    assert place_in_link(link) == "12.9345, 77.6060"


def test_links_with_only_a_position_or_a_name():
    assert place_in_link("https://maps.google.com/?q=12.9345%2C77.6060") == "12.9345, 77.6060"
    assert place_in_link("https://www.google.com/maps/place/Christ+University/data=!4m2") == "Christ University"
    assert place_in_link("https://maps.google.com/?q=Christ+University&ftid=0x1") == "Christ University"


def test_other_websites_are_never_opened():
    assert open_short_link("https://example.com/abc") == ""


def test_tricky_addresses_are_refused(monkeypatch):
    import http.client

    def never(*_, **__):
        raise AssertionError("no connection should be made")

    monkeypatch.setattr(http.client, "HTTPSConnection", never)
    for link in ["http://localhost/goo.gl", "https://goo.gl.evil.com/x", "https://evil.com@127.0.0.1/", "file:///etc/passwd", "https://maps.app.goo.gl.evil.com/a"]:
        assert open_short_link(link) == ""
