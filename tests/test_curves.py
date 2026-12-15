import math
from itertools import pairwise
from xml.etree import ElementTree as ET

import pytest
from conftest import svg_document

from svg2hpgl import ConversionError, UnsupportedFeatureError, hpgl_to_svg, svg_to_hpgl
from svg2hpgl.hpgl import read_hpgl
from svg2hpgl.svg import read_svg


def distance_to_stroke(point, stroke):
    def distance(a, b):
        x, y = point[0] - a[0], point[1] - a[1]
        u, v = b[0] - a[0], b[1] - a[1]
        if not (u or v):
            return math.hypot(x, y)
        t = min(1, max(0, (x * u + y * v) / (u * u + v * v)))
        return math.hypot(x - u * t, y - v * t)

    return min(distance(a, b) for a, b in pairwise(stroke))


def check_curve(svg, point_at, intervals=500):
    for drawing, tolerance in [(read_svg(svg), 0.02), (read_hpgl(svg_to_hpgl(svg)), 0.038)]:
        (stroke,) = drawing.strokes
        worst = max(
            distance_to_stroke(point_at(i / intervals), stroke) for i in range(intervals + 1)
        )
        assert worst <= tolerance


def test_cairo_cubic_error_in_physical_units(fixtures):
    svg = (fixtures / "exports/cairo-curve.svg").read_text()

    def point_at(t):
        # Translated Cairo control points in mm, measured from the lower left.
        return 6 + 57 * t + 33 * t**2 - 22 * t**3, 25 + 63 * t * (1 - t) * (1 - 2 * t)

    check_curve(svg, point_at, intervals=10_000)
    (stroke,) = read_hpgl(svg_to_hpgl(svg)).strokes
    assert (stroke[0], stroke[-1]) == ((6, 25), (74, 25))
    assert max(y for _, y in stroke) == pytest.approx(25 + 21 * math.sqrt(3) / 6, abs=0.0125)


def test_circle_direction_and_closure():
    (stroke,) = read_hpgl(svg_to_hpgl(svg_document('<circle cx="10" cy="5" r="3"/>'))).strokes
    assert stroke[0] == stroke[-1] == (13, 5)
    assert stroke[1][1] < 5
    assert {(10, 2), (7, 5), (10, 8)} <= set(stroke)
    assert all(abs(math.dist((10, 5), p) - 3) <= 0.018 for p in stroke)
    assert all(a != b for a, b in pairwise(stroke))


def test_transformed_ellipse_extrema_and_error_after_shear_and_reflection():
    svg = svg_document(
        '<ellipse rx="2" ry="1" transform="matrix(-20 4 9 12 60 40)"/>',
        width="120mm",
        height="80mm",
        viewbox="0 0 120 80",
    )

    def point_at(t):
        c, s = math.cos(t * math.tau), math.sin(t * math.tau)
        return 60 - 40 * c + 9 * s, 40 - 8 * c - 12 * s

    check_curve(svg, point_at)
    (stroke,) = read_svg(svg).strokes
    assert max(x for x, _ in stroke) == pytest.approx(101)
    assert min(y for _, y in stroke) == pytest.approx(40 - math.hypot(8, 12))


@pytest.mark.parametrize("sweep,sign", [(0, -1), (1, 1)])
def test_arc_sweep_radii_correction_and_relative_endpoint(sweep, sign):
    svg = svg_document(f'<path d="M4 5 a3 2 0 0 {sweep} 12 0"/>')
    check_curve(
        svg, lambda t: (10 - 6 * math.cos(math.pi * t), 5 + sign * 4 * math.sin(math.pi * t))
    )


def test_rotated_large_elliptical_arc_with_nonuniform_scale():
    svg = svg_document(
        '<path d="M10 9 A4 2 90 1 1 12 5" transform="scale(2 1)"/>',
        width="40mm",
        height="10mm",
        viewbox="0 0 40 10",
    )
    check_curve(
        svg, lambda t: (20 - 4 * math.sin(1.5 * math.pi * t), 5 - 4 * math.cos(1.5 * math.pi * t))
    )


def test_curve_bounds_apply_after_large_transforms():
    svg = svg_document('<path d="M0 0 Q1 2 2 0" transform="scale(200 80)"/>')
    check_curve(svg, lambda t: (400 * t, 10 - 320 * t * (1 - t)))
    with pytest.raises(ConversionError):
        svg_to_hpgl(svg_document('<circle r="1e25"/>'))


def test_smooth_relative_beziers_and_disconnected_subpaths():
    shorthand = "M1 5 q2 -4 4 0 t4 0 M10 5 c1 -4 3 -4 4 0 s3 4 4 0"
    expanded = "M1 5 Q3 1 5 5 Q7 9 9 5 M10 5 C11 1 13 1 14 5 C15 9 17 9 18 5"
    data = svg_to_hpgl(svg_document(f'<path d="{shorthand}"/>'))
    assert data == svg_to_hpgl(svg_document(f'<path d="{expanded}"/>'))
    quad, cubic = read_hpgl(data).strokes
    assert {(3, 7), (7, 3)} <= set(quad)
    assert {(12, 8), (16, 2)} <= set(cubic)


def test_rounded_rect_and_missing_ellipse_radius():
    rect, ellipse = read_hpgl(
        svg_to_hpgl(
            svg_document(
                '<rect x="1" y="2" width="8" height="4" rx="10"/><ellipse cx="15" cy="5" ry="2"/>'
            )
        )
    ).strokes
    assert rect[0] == rect[-1] == (5, 8)
    assert {(9, 6), (5, 4), (1, 6)} <= set(rect)
    assert (17, 5) in ellipse


def test_degenerate_curves_and_disabled_shapes():
    svg = svg_document(
        '<circle r="0"/><ellipse ry="2" rx="0"/><path d="M2 5 A0 4 0 0 0 7 5 A3 3 0 1 1 7 5"/>'
    )
    assert svg_to_hpgl(svg) == svg_to_hpgl(svg_document('<path d="M2 5 L7 5"/>'))


@pytest.mark.parametrize(
    "body",
    [
        '<circle r="-3"/>',
        '<ellipse rx="-1" ry="2"/>',
        '<path d="M1 1 C2 3 4"/>',
        '<path d="M1 1 A2 2 0 2 1 3 4"/>',
        '<path d="M1 1 Q2 3 4"/>',
    ],
)
def test_invalid_curve_data(body):
    with pytest.raises(ConversionError):
        svg_to_hpgl(svg_document(body))


def test_hpgl_circle_is_separate_and_restores_position_and_pen_state():
    data = b"IN;SP1;PU200,200;CI-80,90;PA400,200;PD440,200;CI40;PR80,0;PU;"
    diamond, line, circle, continuation = read_hpgl(data).strokes
    assert diamond == ((3, 5), (5, 3), (7, 5), (5, 7), (3, 5))
    assert line == ((10, 5), (11, 5))
    assert len(circle) == 73
    assert circle[0] == circle[-1] == (12, 5)
    assert continuation == ((11, 5), (13, 5))
    root = ET.fromstring(hpgl_to_svg(b"IN;SP1;PU200,200;CI80;"))
    assert root.get("width") == root.get("height") == "4.35mm"


@pytest.mark.parametrize(
    "command",
    [
        b"AA200,200,180,45",
        b"AR-120,0,180,45",
        b"AT200,320,80,200,45",
        b"RT-120,120,-240,0,45",
    ],
)
def test_hpgl_arc_direction_and_relative_continuation(command):
    data = b"IN;SP1;PU320,200;PR;PD;" + command + b";PD0,-80;"
    (arc,) = read_hpgl(data).strokes
    assert len(arc) == 6
    assert arc[0] == (8, 5)
    assert arc[2] == pytest.approx((5, 8))
    assert arc[-2] == pytest.approx((2, 5))
    assert arc[-1] == pytest.approx((2, 3))


def test_hpgl_pen_up_arc_and_bezier_are_moves_only():
    data = b"IN;SP1;PU320,200;AA200,200,-90;BR40,0,80,0,120,0;PD400,80;"
    assert read_hpgl(data).strokes == [((8, 2), (10, 2))]


def test_hpgl_clockwise_major_arc_and_short_sweep():
    (arc,) = read_hpgl(b"SP1;PU320,200;PD;AR-120,0,-270,90;").strokes
    assert arc == ((8, 5), (5, 2), (2, 5), (5, 8))
    (tiny,) = read_hpgl(b"SP1;PU320,200;PD;AA200,200,1;").strokes
    assert len(tiny) == 2
    assert tiny[1][1] > 5


def test_full_turn_returns_exactly_to_a_fractional_start():
    source = b"SP1;PU0.1,0.2;PD;AA400,400,360;"
    path = ET.fromstring(hpgl_to_svg(source))[0]
    assert path.get("d").endswith(" Z")


def test_explicit_repeated_closing_vertex_survives_round_trip():
    source = b"IN;SP1;PA;PU40,40;PD80,40,40,40,40,40;PU;SP0;\n"
    assert svg_to_hpgl(hpgl_to_svg(source, page_size_mm=(20, 10))) == source


def test_hpgl_three_point_arc_degeneracies():
    line, circle, dot = read_hpgl(
        b"SP1;PU40,40;PD;AT80,40,120,40;PU200,40;PD;RT80,0,0,0;PU40,80;PD;AT40,80,40,80;"
    ).strokes
    assert line == ((1, 1), (3, 1))
    assert circle[0] == circle[-1] == (5, 1)
    assert (7, 1) in circle
    assert all(p == (1, 2) for p in dot)
    with pytest.raises(UnsupportedFeatureError, match="window"):
        hpgl_to_svg(b"SP1;PU40,40;PD;AT160,40,120,40;")


def test_hpgl_polybezier_relative_groups_use_the_previous_endpoint():
    absolute = b"SP1;PU40,80;PD;BZ40,240,200,240,200,80,200,-80,360,-80,360,80;PR40,0;"
    relative = b"SP1;PU40,80;PD;BR0,160,160,160,160,0,0,-160,160,-160,160,0;PR40,0;"
    assert hpgl_to_svg(absolute) == hpgl_to_svg(relative)
    (stroke,) = read_hpgl(absolute).strokes
    assert {(3, 5), (5, 2), (7, -1)} <= set(stroke)
    assert stroke[-1] == (10, 2)
    root = ET.fromstring(hpgl_to_svg(absolute))
    assert root.get("height") == "6.35mm"
    assert (
        max(
            distance_to_stroke((1 + 12 * t * t - 8 * t**3, 2 + 12 * t * (1 - t)), stroke)
            for t in (i / 500 for i in range(501))
        )
        <= 0.02
    )


@pytest.mark.parametrize(
    "command",
    [
        b"CI",
        b"CI1,2,3",
        b"AA0,0",
        b"AR0,0,360,0",
        b"AT1,2,3",
        b"RT1,2,3,4,181",
        b"AA0,0,32768",
        b"BR",
        b"BZ0,0,1,1,2",
        b"BR8388608,0,0,0,1,1",
        b"BZ8388607.5,0,0,0,1,1",
    ],
)
def test_bad_hpgl_curve_parameters(command):
    with pytest.raises(ConversionError, match=command[:2].decode()):
        hpgl_to_svg(b"IN;SP1;PD40,40;" + command + b";")
