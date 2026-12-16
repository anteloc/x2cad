import re
import runpy
from itertools import combinations, pairwise
from pathlib import Path

import pytest

from svg2hpgl import ConversionError, Plot
from svg2hpgl import drafting as d
from svg2hpgl.geometry import Drawing, Frame, Trace, segments_cross
from svg2hpgl.hpgl import ENCODING, commands, read_hpgl

EXAMPLES = Path(__file__).parents[1] / "examples"


def labels(plot: Plot) -> list[str]:
    return [c.text for c in commands(plot.hpgl()) if c.name == "LB"]


def view(scale=1.0, origin=(50, 50)) -> d.View:
    return d.View(Plot(200, 150), origin, scale)


def test_text_takes_roman8_symbols_for_dimensions():
    plot = Plot(60, 20)
    plot.text((5, 5), "Ø84 H7 ±0.05 30°")
    assert b"LB\xd284 H7 \xfe0.05 30\xb3\x03" in plot.hpgl()
    assert labels(plot) == ["Ø84 H7 ±0.05 30°"]
    for bad in ("x²", "5×3", "a\xa0b"):
        with pytest.raises(ConversionError):
            plot.text((5, 5), bad)


@pytest.mark.parametrize(
    "data", [b"IN;SP1;PU\xd20,0;", b'IN;SP1;CO "\xd2";', b"IN;SP1;LBA\xff\x03;"]
)
def test_roman8_is_only_for_labels(data):
    with pytest.raises(ConversionError):
        commands(data)


def test_centered_labels_keep_symbols_in_place():
    left, centered = Plot(60, 20), Plot(60, 20)
    left.text((10, 10), "Ø30 k6")
    centered.text((10, 10), "Ø30 k6", anchor="center")
    widths = [read_hpgl(p.hpgl()).ink_frame().width for p in (left, centered)]
    assert widths[0] == pytest.approx(widths[1])


def test_views_map_model_millimeters_to_the_sheet_at_a_scale():
    side = view(1 / 20, (30, 205))
    assert side(2271, 1320) == pytest.approx((143.55, 271))
    assert side.points([(0, 0)]) == [(30, 205)]
    assert side.length(400) == 20
    assert [view(s).ratio for s in (1 / 20, 1, 2, 2.5)] == ["1:20", "1:1", "2:1", "2.5:1"]
    with pytest.raises(ConversionError):
        d.View(Plot(10, 10), (0, 0), 0)


def test_linear_dimensions_write_model_values_on_the_offset_side():
    side = view(1 / 20)
    side.linear((0, 0), (2271, 0), -8, axis="x")
    side.linear((0, 0), (0, 1320), 6, axis="y", text="{} MAX")
    side.linear((0, 0), (300, 400), 5, decimals=1)
    assert labels(side.plot) == ["2271", "1320 MAX", "500"]
    ink = read_hpgl(side.plot.hpgl()).ink_frame()
    assert ink.y < 50 - 8 + 1 and ink.x + ink.width > 50 + 6  # Below, and to the right.


def test_chains_baselines_radii_diameters_and_angles():
    part = view(1)
    part.chain([(0, 0), (28, 0), (70, 0)], -10)
    part.baseline([(0, 0), (28, 0), (70, 0)], 10)
    part.radius((0, 0), 12)
    part.diameter((0, 0), 12, decimals=1)
    part.angular((0, 0), 0, 45, 15)
    assert labels(part.plot) == ["28", "42", "28", "70", "R12", "Ø24", "45°"]


def test_leaders_point_at_their_target_with_the_note_on_a_shoulder():
    part = view(1)
    part.leader((10, 10), (30, 80), "4 X Ø10")
    part.leader((10, 10), (90, 80), "FACE", dot=True)
    assert labels(part.plot) == ["4 X Ø10", "FACE"]
    program = part.plot.hpgl().decode(ENCODING)
    assert program.count("FP;") == 2  # The arrowhead, and the dot.
    lines = [t.points for t in read_hpgl(part.plot.hpgl()).items if isinstance(t, Trace)]
    shoulders = [p for p in lines if p[0][1] == p[-1][1] == 80]
    assert shoulders[0][-1][0] < 30 and shoulders[1][-1][0] > 90  # Away from the target.


def test_short_dimensions_put_their_arrows_and_text_outside():
    part = view(1)
    part.linear((0, 0), (2, 0), -8, axis="x")
    drawing = read_hpgl(part.plot.hpgl())
    assert drawing.ink_frame().width > 2 + 2 * part.arrow  # Lines run past both ends.


def test_marks_use_iso_line_types_and_leave_lines_solid():
    part = view(1)
    part.center_mark((0, 0), 10)
    part.cutting_plane((0, -20), (0, 20), "A", look="right")
    part.plot.line((0, 0), (10, 0))
    program = part.plot.hpgl().decode(ENCODING)
    assert program.count("UL4,") == 1 and program.count("LT4,") == 5
    assert program.rsplit("LT", 1)[1].startswith(";")  # The last line type set is solid.
    assert program.endswith("PU0,0;PD400,0;PU;PU;SP0;\n")
    assert labels(part.plot) == ["A", "A"]
    with pytest.raises(ConversionError, match="look"):
        part.cutting_plane((0, 0), (1, 0), "B", look="up")


def test_balloon_leaders_never_cross_and_balloons_do_not_overlap():
    part = view(1, (100, 20))
    # Spreading pushes the deep target's balloon right, so sorting by x alone crosses
    # its leader with the last one.
    items = [(1, (0, 95)), (2, (1, 95)), (3, (2, 95)), (4, (3, -20)), (5, (4, 95))]
    part.balloons(items, y=120)
    circles = [c for c in commands(part.plot.hpgl()) if c.name == "CI" and c.values[0] > 40]
    assert len(circles) == 5
    centers = re.findall(r"PU(-?\d+),(-?\d+);CI100;", part.plot.hpgl().decode(ENCODING))
    xs = sorted(int(x) / 40 for x, _ in centers)
    assert all(b - a >= 2 * part.size for a, b in pairwise(xs))
    items = read_hpgl(part.plot.hpgl()).items
    leaders = [t.points for t in items if isinstance(t, Trace) and len(t.points) == 2]
    for (a, b), (c, e) in combinations(leaders, 2):
        assert not segments_cross(a, b, c, e)
    with pytest.raises(ConversionError, match="rail"):
        part.balloons(items)


def test_sheets_follow_iso_5457_margins_and_zones():
    a3 = d.sheet(Plot(420, 297))
    assert a3.frame == Frame(20, 10, 390, 277)
    assert (a3.columns, a3.rows) == (8, 6)
    assert a3.zone((25, 280)) == "A1" and a3.zone((405, 15)) == "F8"
    a4 = d.sheet(Plot(210, 297))
    assert (a4.columns, a4.rows) == (4, 6)
    a1 = d.sheet(Plot(841, 594))
    assert (a1.columns, a1.rows) == (16, 12) and a1.zone((830, 15)) == "M16"
    with pytest.raises(ConversionError, match="too small"):
        d.sheet(Plot(100, 80))


def test_tables_and_title_blocks_fit_their_frames():
    plot = Plot(420, 297)
    frame = d.sheet(plot).frame
    parts = d.table(plot, (230, 80), [("ITEM", 14, "center"), ("NAME", 60)], [["1", "SHAFT"]])
    assert parts == Frame(230, 68, 74, 12)
    block = d.title_block(plot, frame, "SHAFT", {"SCALE": "1:1", "SHEET": "1 OF 1"})
    assert (block.x + block.width, block.y, block.width) == (410, 10, 180)
    assert {"SHAFT", "SCALE", "1:1", "PROJECTION"} <= set(labels(plot))


@pytest.mark.parametrize(("first_angle", "circles_right"), [(True, True), (False, False)])
def test_projection_symbols_place_the_end_view_by_method(first_angle, circles_right):
    plot = Plot(60, 40)
    d.projection_symbol(plot, (30, 20), 10, first_angle=first_angle)
    circle = next(c for c in commands(plot.hpgl()) if c.name == "CI")
    *_, x = (
        c for c in commands(plot.hpgl()) if c.name == "PU" and c.offset < circle.offset and c.values
    )
    cone = read_hpgl(plot.hpgl()).items[0].points
    assert (x.values[-2] / 40 > max(p[0] for p in cone)) == circles_right


def test_simplified_springs_threads_bearings_and_breaks():
    part = view(1)
    part.spring((0, 0), (60, 0), 20, 5)
    spring = read_hpgl(part.plot.hpgl()).items[0]
    assert len(spring.points) == 11 and abs(spring.points[0][1] - 40) == pytest.approx(0)
    part.thread((0, 0), (30, 0), 20)
    part.bearing((50, 30), 16, 16)
    part.break_line((0, -20), (0, 20))
    assert len(read_hpgl(part.plot.hpgl()).items) == 1 + 5 + 3 + 1


def test_radius_text_can_sit_outside_the_arc():
    part = view(1)
    part.radius((0, 0), 20, angle=0, outside=True)
    (label,) = part.plot._labels
    assert label.start[0] > 50 + 20  # Beyond the arc, which ends at x 70.


def test_small_views_keep_their_labels_readable():
    plot = Plot(200, 150)
    small = d.View(plot, (20, 20), 1 / 20, size=1.5)
    small.grid(500, (0, 2000), (0, 1000))
    small.title((20, 140), "SIDE", "A SUBTITLE")
    assert not [w for w in plot.summary().splitlines() if "below 1.8 mm" in w]


def test_grid_labels_sit_beside_datum_lines():
    side = view(1 / 20, (40, 40))
    side.grid(500, (0, 1000), (0, 500))
    plot = side.plot
    plot.line((40, 30), (40, 90))  # Lines along X0 and Z0, such as an extension line
    plot.line((20, 40), (120, 40))  # and the ground line.
    assert not [w for w in plot.summary().splitlines() if "crossed" in w]


def test_grids_label_model_coordinates():
    side = view(1 / 20)
    side.grid(200, (0, 600), (0, 400), names=("X", "Z"))
    assert labels(side.plot) == ["X0", "X200", "X400", "X600", "Z0", "Z200", "Z400"]


def test_the_drafting_example_matches_its_committed_output():
    pytest.importorskip("fontTools")
    plot = runpy.run_path(str(EXAMPLES / "drafting.py"))["plot"]
    assert plot.hpgl() == (EXAMPLES / "drafting.hgl").read_bytes()
    assert "WARNING" not in plot.summary()
    assert isinstance(read_hpgl(plot.hpgl()), Drawing)
