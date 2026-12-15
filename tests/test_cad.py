import math
import runpy
from pathlib import Path

import pytest

bd = pytest.importorskip("build123d")

from svg2hpgl import ConversionError, Plot, cad
from svg2hpgl import drafting as d
from svg2hpgl.geometry import Drawing, Trace
from svg2hpgl.hpgl import ENCODING, commands, read_hpgl

EXAMPLES = Path(__file__).parents[1] / "examples"
ISOMETRIC = ((1, 1, -1), (0, 0, 1))


def sheet_view(scale=1.0) -> d.View:
    plot = Plot(300, 200)
    d.pens(plot, 0.5)
    return d.View(plot, (150, 100), scale)


def names(view: d.View) -> list[str]:
    return [c.name for c in commands(view.plot.hpgl())]


@pytest.mark.parametrize("look", [*cad.LOOKS, ISOMETRIC], ids=str)
def test_project_matches_the_kernels_view_frame(look):
    part = bd.Pos(30, 20, 10) * bd.Box(4, 6, 8)  # Off center, so every axis and sign shows.
    direction, up, _ = cad._look(look)
    visible, _ = part.drawing_view(direction * -1000, up, (0, 0, 0))
    ends = [(p.X, p.Y) for e in visible for p in (e.start_point(), e.end_point())]
    corners = [
        cad.project((30 + i * 2, 20 + j * 3, 10 + k * 4), look)
        for i in (-1, 1)
        for j in (-1, 1)
        for k in (-1, 1)
    ]
    for axis in (0, 1):
        assert min(p[axis] for p in ends) == pytest.approx(min(c[axis] for c in corners))
        assert max(p[axis] for p in ends) == pytest.approx(max(c[axis] for c in corners))


@pytest.mark.parametrize("look", list(cad.LOOKS))
def test_a_box_has_four_visible_edges_in_every_standard_view(look):
    view = sheet_view()
    cad.view(view, bd.Box(40, 30, 20), look)
    assert names(view).count("PD") == 4 and "LT2" not in view.plot.hpgl().decode(ENCODING)


def test_holes_show_as_hidden_lines_and_native_circles():
    part = bd.Box(40, 30, 20) - bd.Cylinder(5, 20)  # A vertical through hole.
    front, top = sheet_view(), sheet_view()
    cad.view(front, part, "front")
    cad.view(top, part, "top")
    hidden = front.plot.hpgl().decode(ENCODING).split("LT2,", 1)[1]
    assert hidden.count("PD") == 2  # The hole's two sides, dashed.
    assert "CI200;" in top.plot.hpgl().decode(ENCODING)  # A 5 mm circle, natively.
    plain = sheet_view()
    cad.view(plain, part, "front", hidden=False)
    assert "LT2" not in plain.plot.hpgl().decode(ENCODING)


def test_half_circles_become_native_arcs():
    slot = bd.Box(40, 20, 10) + bd.Pos(20, 0, 0) * bd.Cylinder(10, 10)
    view = sheet_view()
    cad.view(view, slot, "top")
    assert "AA" in names(view)
    drawing = read_hpgl(view.plot.hpgl())
    assert drawing.ink_frame().x + drawing.ink_frame().width == pytest.approx(150 + 30, abs=0.3)


def test_sections_hatch_the_cut_faces_within_their_outline():
    view = sheet_view()
    cad.section(view, [bd.Cylinder(10, 40)], "front", 0, spacing=2)
    thin = [
        i for i in read_hpgl(view.plot.hpgl()).items if isinstance(i, Trace) and i.pen.index == 2
    ]
    frame = Drawing(thin).ink_frame()
    assert len(thin) > 10
    assert (frame.x, frame.y) == pytest.approx((140, 80), abs=0.2)  # The 20 x 40 cut face.
    assert (frame.width, frame.height) == pytest.approx((20, 40), abs=0.3)
    angles = {
        round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180)
        for a, b in (t.points for t in thin)
    }
    assert angles == {45}


def test_parts_alternate_hatch_angles_and_none_leaves_a_part_plain():
    left, right = bd.Pos(-10, 0, 0) * bd.Box(20, 20, 20), bd.Pos(10, 0, 0) * bd.Box(20, 20, 20)
    view = sheet_view()
    cad.section(view, [left, right], "front", 0)
    thin = [
        i.points
        for i in read_hpgl(view.plot.hpgl()).items
        if isinstance(i, Trace) and i.pen.index == 2
    ]
    slopes = {round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180) for a, b in thin}
    assert slopes == {45, 135}
    plain = sheet_view()
    cad.section(plain, [(left, None), (right, -45)], "front", 0)
    thin = [
        i.points
        for i in read_hpgl(plain.plot.hpgl()).items
        if isinstance(i, Trace) and i.pen.index == 2
    ]
    assert all(min(a[0], b[0]) >= 150 - 0.01 for a, b in thin)  # Only the right part.


def test_sections_draw_every_piece_that_lies_beyond_the_plane():
    # A U-shaped part opening to the back: beyond the cut at y = 0, its arms are two solids.
    u_part = bd.Box(60, 40, 20) - bd.Pos(0, 10, 0) * bd.Box(30, 40, 30)
    plane = bd.Plane(origin=(0, 0, 0), z_dir=(0, 1, 0))
    assert len(u_part.split(plane, keep=bd.Keep.TOP)) == 2
    view = sheet_view()
    cad.section(view, [u_part], "front", 0)
    assert read_hpgl(view.plot.hpgl()).ink_frame().width == pytest.approx(60, abs=0.6)


def test_invalid_looks_and_empty_assemblies_are_errors():
    with pytest.raises(ConversionError, match="look must be"):
        cad.project((0, 0, 0), "above")
    with pytest.raises(ConversionError, match="not parallel"):
        cad.project((0, 0, 0), ((0, 0, 1), (0, 0, 2)))
    with pytest.raises(ConversionError, match="no shapes"):
        cad.view(sheet_view(), [], "front")


def test_the_bracket_example_matches_its_committed_output():
    plot = runpy.run_path(str(EXAMPLES / "cad-bracket.py"))["plot"]
    assert plot.hpgl() == (EXAMPLES / "cad-bracket.hgl").read_bytes()
    assert "WARNING" not in plot.summary()
