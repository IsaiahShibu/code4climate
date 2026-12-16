from solar.numbers import PANEL_SIZE_M
from solar.realblock import block_kw, block_panels, panel_spots, real_block_html


def test_panels_on_a_small_roof_by_hand():
    # A 10 m square roof with 1 m left clear gives 8 m x 8 m to use.
    # Across: 8 / 2.302 = 3 panels. Down: rows every 1.9 m, 3 or 4 of them.
    spots = panel_spots([(0, 0), (10, 0), (10, 10), (0, 10)])
    rows = {y for _, y in spots}
    assert len(rows) in (3, 4)
    assert len(spots) == 3 * len(rows)


def test_panels_never_overlap():
    spots = block_panels()
    for x, y in spots[:150]:
        clash = [1 for a, b in spots if (a, b) != (x, y) and abs(a - x) < PANEL_SIZE_M[0] and abs(b - y) < PANEL_SIZE_M[1]]
        assert not clash


def test_real_block_page_is_complete():
    page = real_block_html()
    assert "__" not in page.split('type="importmap"')[0]
    assert "__DATA__" not in page and "__BAR__" not in page
    assert 100 < block_kw() < 600
