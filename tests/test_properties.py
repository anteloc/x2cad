from itertools import pairwise

from conftest import svg_document
from hypothesis import given
from hypothesis import strategies as st

from svg2hpgl import hpgl_to_svg, svg_to_hpgl
from svg2hpgl.hpgl import read_hpgl
from svg2hpgl.svg import read_svg


@given(
    st.lists(
        st.tuples(st.integers(-10000, 10000), st.integers(-10000, 10000)), min_size=2, max_size=30
    )
)
def test_absolute_and_relative_coordinates_are_equivalent(points):
    absolute = (
        "IN;SP1;PA;PU"
        + ",".join(map(str, points[0]))
        + ";PD"
        + ",".join(str(v) for p in points[1:] for v in p)
        + ";PU;"
    )
    relative = (
        "IN;SP1;PA;PU"
        + ",".join(map(str, points[0]))
        + ";PR;PD"
        + ",".join(str(v) for a, b in pairwise(points) for v in (b[0] - a[0], b[1] - a[1]))
        + ";PU;"
    )
    assert read_hpgl(absolute.encode()).strokes == read_hpgl(relative.encode()).strokes


@given(st.lists(st.tuples(st.integers(1, 7999), st.integers(1, 3999)), min_size=2, max_size=20))
def test_round_trip_on_plotter_grid_is_stable(points):
    data = (
        "IN;SP1;PA;PU"
        + ",".join(map(str, points[0]))
        + ";PD"
        + ",".join(str(v) for p in points[1:] for v in p)
        + ";PU;"
    ).encode()
    regenerated = svg_to_hpgl(hpgl_to_svg(data, page_size_mm=(200, 100)))
    assert read_hpgl(regenerated).strokes == read_hpgl(data).strokes
    assert svg_to_hpgl(hpgl_to_svg(regenerated, page_size_mm=(200, 100))) == regenerated


@given(
    st.floats(0.001, 19, allow_nan=False, allow_infinity=False),
    st.floats(0.001, 9, allow_nan=False, allow_infinity=False),
)
def test_quantization_error_bound(x, y):
    source = svg_document(f'<line x1="{x}" y1="{y}" x2="19.5" y2="9.5"/>')
    original = [(x, 10 - y), (19.5, 0.5)]
    result = read_hpgl(svg_to_hpgl(source)).strokes[0]
    for before, after in zip(original, result, strict=True):
        assert max(abs(a - b) for a, b in zip(before, after)) <= 0.0125 + 1e-10


def test_millimeter_grid_sweep():
    """Reproduce the measurement in the feasibility report without the SVG reader as oracle."""
    points = [(i / 1000, (1001 - i) / 1000) for i in range(1, 1001)]
    coordinates = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
    encoded = svg_to_hpgl(svg_document(f'<polyline points="{coordinates}"/>'))
    plotted = read_hpgl(encoded).strokes[0]
    worst = max(
        max(abs(x - u), abs(10 - y - v)) for (x, y), (u, v) in zip(points, plotted, strict=True)
    )
    assert worst <= 0.0125


@given(st.lists(st.tuples(st.integers(-20, 20), st.integers(-20, 20)), min_size=3, max_size=3))
def test_cubic_extrema_enclose_the_curve(controls):
    coordinates = " ".join(f"{x},{y}" for x, y in controls)
    svg = svg_document(
        f'<path d="M0 0 C{coordinates}" stroke-linecap="round" transform="matrix(2 -1 1 3 2 4)"/>'
    )
    (stroke,) = read_svg(svg).strokes
    xs, ys = zip(*stroke)
    for i in range(101):
        t = i / 100
        x, y = (
            3 * t * (1 - t) ** 2 * a + 3 * t * t * (1 - t) * b + t**3 * c
            for a, b, c in zip(*controls)
        )
        assert min(xs) - 1e-8 <= 2 * x + y + 2 <= max(xs) + 1e-8
        assert min(ys) - 1e-8 <= 6 + x - 3 * y <= max(ys) + 1e-8
