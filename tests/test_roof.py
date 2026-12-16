"""Checks the shade maths against answers worked out by hand."""

import pytest
from streamlit.testing.v1 import AppTest

from solar.roof import blocks_sun, demo_roof_kw, study_roof, sun_direction

NOTHING = (0, 0, 0, 0, 0)  # a box with no size


def test_noon_sun_in_december_and_june():
    # Height at noon = 90 - latitude - 23.45 = 53.58 degrees in December,
    # and it is in the south. In June it is 79.5 degrees, in the north.
    _, north, up = sun_direction("21 December", 12)
    assert up == pytest.approx(0.8047, abs=0.001)
    assert north < 0
    _, north, up = sun_direction("21 June", 12)
    assert up == pytest.approx(0.9833, abs=0.001)
    assert north > 0


def test_morning_sun_is_in_the_east():
    assert sun_direction("21 March", 9)[0] > 0
    assert sun_direction("21 March", 15)[0] < 0


def test_length_of_a_noon_shadow():
    # A 2 m high box at December noon throws a shadow 2 / tan(53.58) = 1.48 m
    # to the north. The box's north face is at y = 1.
    box = (0, 1, 0, 1, 2)
    sun = sun_direction("21 December", 12)
    assert blocks_sun(box, 0.5, 2.4, sun)
    assert not blocks_sun(box, 0.5, 2.6, sun)


def test_empty_roof():
    # 12 x 12 m with a 1 m strip leaves 10 x 10 = 100 m2, so 10 kW.
    squares, shade, fits = study_roof(12, 12, NOTHING, NOTHING)
    assert len(squares) == 100
    assert not any(shade.values())
    assert fits == 10


def test_demo_roof_can_take_the_30_kw_example():
    assert demo_roof_kw() >= 30


def test_smaller_roof_lowers_the_plant_size():
    app = AppTest.from_file("../app.py").run()
    app.switch_page("views/roof.py").run()
    app.number_input(key="roof_length_widget").set_value(15).run()
    assert not app.exception
    assert app.session_state["plant_kw"] < 30


@pytest.mark.parametrize("length", [5, 9])
def test_tiny_roof_does_not_crash(length):
    app = AppTest.from_file("../app.py").run()
    app.switch_page("views/roof.py").run()
    app.number_input(key="roof_length_widget").set_value(length).run()
    app.number_input(key="roof_width_widget").set_value(9).run()
    assert not app.exception
