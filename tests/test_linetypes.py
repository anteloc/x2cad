import pytest

from x2cad import ConversionError, Plot
from x2cad.hpgl import commands, read_hpgl
from x2cad.linetypes import dash
from x2cad.sections import Program


def spans(pieces):
    """Each piece as (first x, last x), for pieces along the X axis."""
    return [(round(p[0][0], 6), round(p[-1][0], 6)) for p in pieces]


def strokes(data: bytes):
    return [
        tuple((round(x, 3), round(y, 3)) for x, y in item.points) for item in read_hpgl(data).items
    ]


def test_dash_splits_lines_into_pen_down_pieces_and_returns_the_residue():
    line = [(0, 0), (10, 0)]
    pieces, phase = dash(line, [2, 1])
    assert spans(pieces) == [(0, 2), (3, 5), (6, 8), (9, 10)]
    assert phase == pytest.approx(1)
    assert spans(dash(line, [2, 1], 2.5)[0])[:2] == [(0.5, 2.5), (3.5, 5.5)]
    assert spans(dash([(0, 0), (3, 0)], [2, 1])[0]) == [(0, 2)]  # No dash only touching the end.
    assert spans(dash([(0, 0), (3, 0)], [0, 1])[0]) == [(0, 0), (1, 1), (2, 2), (3, 3)]  # Dots.


def test_a_dash_turns_corners_with_the_line():
    (first, *_), _ = dash([(0, 0), (1, 0), (1, 3)], [2, 1])
    assert first == ((0, 0), (1, 0), (1, 1))


def test_fixed_types_carry_the_residue_until_a_restart():
    # LT2 at 4 mm: 2 down, 2 up. The second line continues the first one's pattern.
    assert strokes(b"IN;SP1;LT2,4,1;PU0,0;PD200,0;PU0,400;PD200,400;") == [
        ((0, 0), (2, 0)),
        ((4, 0), (5, 0)),
        ((0, 10), (1, 10)),  # 1 mm of the dash was left over.
        ((3, 10), (5, 10)),
    ]
    assert strokes(b"IN;SP1;LT2,4,1;PU0,0;PD200,0;SP1;PU0,400;PD200,400;")[2] == ((0, 10), (2, 10))


def test_adaptive_types_fit_whole_patterns_and_end_on_half_dashes():
    # LT-2 at 4 mm on 10 mm: two 5 mm patterns of 25 down, 50 up, 25 down.
    assert strokes(b"IN;SP1;LT-2,4,1;PU0,0;PD400,0;") == [
        ((0, 0), (1.25, 0)),
        ((3.75, 0), (6.25, 0)),
        ((8.75, 0), (10, 0)),
    ]


def test_user_patterns_dots_and_relative_lengths():
    assert strokes(b"IN;SP1;UL1,1,3;LT1,8,1;PU0,0;PD400,0;") == [
        ((0, 0), (2, 0)),
        ((8, 0), (10, 0)),
    ]
    assert len(strokes(b"IN;SP1;LT0;PU0,0;PD200,0,200,200;")) == 3  # A dot at each point.
    assert strokes(b"IN;SP1;IP0,0,4000,3000;LT2,4;PU0,0;PD200,0;") == [((0, 0), (2.5, 0))]
    with pytest.raises(ConversionError, match="requires IP"):
        read_hpgl(b"IN;SP1;LT2;PU0,0;PD200,0;")


def test_circles_and_polygon_edges_are_dashed_but_labels_stay_solid():
    dashed = read_hpgl(b"IN;SP1;LT2,2,1;PU400,400;CI200;PU0,0;ER400,200;LBA\x03;")
    solid = read_hpgl(b"IN;SP1;PU400,400;CI200;PU0,0;ER400,200;LBA\x03;")
    assert len(dashed.items) > len(solid.items)
    assert dashed.items[-1] == solid.items[-1]  # The label's glyph.


@pytest.mark.parametrize(
    "program",
    [b"LT9;", b"LT2.5;", b"LT2,0;", b"LT2,4,2;", b"UL0,1;", b"UL9;", b"UL1,-1,2;", b"UL1,0,0;"],
)
def test_invalid_line_types_are_rejected(program):
    with pytest.raises(ConversionError):
        commands(program)


def test_lt99_resumes_only_at_the_same_position():
    base = b"SP1;LT2,4,1;PD200,0;LT;"
    assert spans(strokes(base + b"EA400,400;LT99;PD400,0;"))[-2:] == [(5, 6), (8, 10)]
    for cmd in (b"SP1;", b"PW1;", b"PU240,0;"):
        assert spans(strokes(base + cmd + b"LT99;PD400,0;"))[-1] in [(5, 10), (6, 10)]
    with pytest.raises(ConversionError):
        commands(b"LT99,2;")


@pytest.mark.parametrize("reset", [b"IN;", b"DF;"])
def test_finish_before_reset(reset):
    assert spans(strokes(b"SP1;LT2,4,1;PD400,0;" + reset)) == [(0, 2), (4, 6), (8, 10)]


def test_plot_line_types_follow_iso_proportions_of_the_pen_width():
    plot = Plot(100, 60)
    plot.pen(2, width=0.25)
    plot.line_type("center")
    plot.line((0, 10), (50, 10))
    plot.pen(3, width=0.5)
    plot.circle((50, 30), 10)
    plot.line_type()
    plot.line((0, 0), (10, 0))
    program = plot.hpgl().decode()
    assert "UL4,78.688525,9.836066,1.639344,9.836066;LT4,7.625,1;PU0,400;" in program
    assert "LT4,15.25,1;PU2000,1200;CI400;" in program  # Restarted, at twice the width.
    assert program.endswith("LT;PU0,0;PD400,0;PU;PU;SP0;\n")
    assert program.count("UL4") == 1


def test_plot_line_type_arguments_are_checked():
    with pytest.raises(ConversionError, match="line type must be solid"):
        Plot(10, 10).line_type("dash-dot")
    with pytest.raises(ConversionError, match="scale"):
        Plot(10, 10).line_type("hidden", scale=0)


def test_spline_passes_through_its_points_as_native_beziers():
    plot = Plot(100, 60)
    plot.spline([(10, 10), (20, 20), (30, 10)])
    program = plot.hpgl().decode()
    # PU's pair, then one BZ with two spans of six values.
    assert program.count("BZ") == 1 and program.count(",") == 12
    points = read_hpgl(plot.hpgl()).strokes[0]
    for x, y in [(10, 10), (20, 20), (30, 10)]:
        assert min(abs(px - x) + abs(py - y) for px, py in points) < 0.03
    corner = Plot(100, 60)
    corner.spline([(10, 10), (20, 20), (20, 20), (30, 10)])
    assert "BZ" in corner.hpgl().decode()
    closed = Plot(100, 60)
    closed.fill_style("hatch", spacing=1)
    closed.spline([(10, 10), (20, 20), (30, 10)], closed=True, fill=True)
    assert "PM0;PD;BZ" in closed.hpgl().decode() and "FP;EP;" in closed.hpgl().decode()


def test_spline_does_not_overshoot_unevenly_spaced_points():
    # A short span next to a long one. A uniform Catmull-Rom spline rises 1.6 mm above 27.75.
    plot = Plot(100, 60)
    plot.spline([(30, 26), (57.5, 27.75), (62, 27), (63, 0)])
    assert max(y for x, y in read_hpgl(plot.hpgl()).strokes[0]) < 27.85


@pytest.mark.parametrize(
    "draw",
    [
        lambda p: p.spline([(0, 0)]),
        lambda p: p.spline([(0, 0), (0, 0)]),
        lambda p: p.spline([(0, 0), (1, 1)], fill=True),
        lambda p: p.spline([(0, 0), (1, 1)], outline=False),
    ],
)
def test_spline_arguments_are_checked(draw):
    with pytest.raises(ConversionError):
        draw(Plot(100, 60))


def test_section_stubs_keep_line_types():
    plot = Plot(100, 60)
    plot.comment("Setup", id="setup")
    plot.line_type("hidden")
    plot.comment("Hidden edge", id="edge")
    plot.line((0, 10), (50, 10))
    sections = Program.read(plot.hpgl())
    edge = sections.select("edge")[0]
    assert sections.items(edge) == read_hpgl(plot.hpgl()).items


@pytest.mark.preview
def test_preview_dashes_like_the_reader():
    pytest.importorskip("ezdxf")
    from x2cad.preview import _hpgl_player

    data = b"IN;SP1;UL3,40,10,0,10,40;LT3,6,1;PU0,0;PD2000,0,2000,800;PU;PD0,800;LT-2,4,1;PU0,1600;PD2000,1600;LT2,3,1;PU0,0;ER1200,400;PU3000,1000;CI400;"
    preview = [
        tuple((round(x, 2), round(y, 2)) for x, y in i.points) for i in _hpgl_player(data)[0].items
    ]
    reader = [tuple((round(x, 2), round(y, 2)) for x, y in i.points) for i in read_hpgl(data).items]
    assert preview == reader
