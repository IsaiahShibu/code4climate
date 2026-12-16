from solar.societies import co2_text, load_societies, societies_html


def test_every_society_has_a_source():
    for society in load_societies():
        assert society["link"].startswith("https://")
        assert society["kw"] > 0 and society["source"]


def test_co2_by_hand():
    # SNN Raj Greenbay: 5,50,000 units x 0.710 kg = 3,90,500 kg = 390 tonnes (390.5).
    greenbay = load_societies()[0]
    assert co2_text(greenbay) == ("390 t", "our estimate")
    assert co2_text({"units_a_year": None}) == ("Not reported", "")


def test_city_filter_and_escaping():
    assert "Raheja Vistas" in societies_html("Mumbai")
    assert "Raheja Vistas" not in societies_html("Pune")
    assert "<script" not in societies_html("All")
