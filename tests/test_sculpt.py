import math

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("contourpy")

from svg2hpgl import ConversionError, Plot
from svg2hpgl import sculpt as s
from svg2hpgl.hpgl import read_hpgl


def field(shape, *points):
    xs, ys = np.array(points, float).T
    return shape(xs, ys).round(6).tolist()


def drawn(draw, page=(40, 30)):
    plot = Plot(*page)
    draw(plot)
    return read_hpgl(plot.hpgl()).items


def test_primitive_fields_are_signed_distances():
    assert field(s.circle((0, 0), 2), (0, 0), (2, 0), (5, 0)) == [-2, 0, 3]
    assert field(s.box((0, 0), (4, 2)), (0, 0), (3, 0), (3, 2)) == [-1, 1, round(math.sqrt(2), 6)]
    assert field(s.box((0, 0), (4, 4), round=1), (2, 0), (3, 3)) == [0, round(2 * 2**0.5 - 1, 6)]
    assert field(s.capsule((0, 0), (10, 0), 1), (5, 2), (12, 0), (-3, 0)) == [1, 1, 2]
    assert field(s.capsule((0, 0), (10, 0), 3, 1), (0, 3), (5, 0)) == [0, -2]
    assert field(s.polygon([(0, 0), (10, 0), (0, 10)]), (2, 2), (8, 8)) == [
        -2,
        round(math.sqrt(18), 6),
    ]
    assert field(s.ellipse((0, 0), 4, 2), (4, 0), (0, 2), (0, 0)) == [0, 0, -2]


def test_set_operations_and_smooth_union_laws():
    a, b = s.circle((0, 0), 2), s.circle((3, 0), 2)
    points = [(x, y) for x in np.linspace(-3, 6, 10) for y in (-1, 0, 1.5)]
    union, both, cut = field(a | b, *points), field(a & b, *points), field(a - b, *points)
    for u, i, c, da, db in zip(union, both, cut, field(a, *points), field(b, *points)):
        assert u == min(da, db) and i == max(da, db) and c == max(da, -db)
    blended = field(s.smooth_union(a, b, k=2), *points)
    assert all(m <= u + 1e-9 for m, u in zip(blended, union))  # Never shrinks either part.
    assert field(s.smooth_union(a, b, k=2), (1.5, 1.6))[0] < 0 < field(a | b, (1.5, 1.6))[0]


def test_transforms_and_offsets():
    c = s.circle((5, 0), 1)
    assert field(c.move(0, 3), (5, 3)) == [-1]
    assert field(c.rotate(90, (0, 0)), (0, 5)) == [-1]
    assert field(c.scale(2, (5, 0)), (7, 0)) == [0]
    assert field(c.grow(1), (7, 0)) == [0]
    assert field(c.shell(0.5), (6, 0), (5, 0)) == [-0.25, 0.75]


def test_outline_traces_a_closed_circle_within_the_grid_step():
    (ring,) = drawn(lambda plot: s.outline(plot, s.circle((20, 15), 8)))
    assert ring.points[0] == ring.points[-1]
    assert all(abs(math.dist(p, (20, 15)) - 8) < s.STEP / 10 for p in ring.points)


def test_hatching_skips_holes_and_stays_inside():
    lines = drawn(lambda plot: s.hatch(plot, s.circle((20, 15), 8).shell(4), 1.0, 30))
    points = [p for line in lines for p in line.points]
    assert len(lines) > 10
    assert all(5.9 < math.dist(p, (20, 15)) < 10.1 for p in points)


def test_contours_nest_inside_the_outline():
    rings = drawn(lambda plot: s.contours(plot, s.circle((20, 15), 8), 2, 3))
    radii = sorted(round(math.dist(r.points[0], (20, 15))) for r in rings)
    assert radii == [2, 4, 6]


def test_pull_moves_material_locally():
    c = s.circle((20, 15), 6)
    pulled = c.pull((26, 15), (3, 0), 3)
    assert field(pulled, (29, 15))[0] == pytest.approx(0, abs=0.3)
    assert field(pulled, (14, 15)) == field(c, (14, 15))


def test_shapes_beyond_the_page_are_not_outlined_along_its_border():
    big = s.circle((20, -50), 60)
    for item in drawn(lambda plot: s.outline(plot, big)):
        assert not all(y == 0 for _, y in item.points)


def test_wobble_is_deterministic_and_stroke_joins_segments():
    a = field(s.circle((0, 0), 5).wobble(1, 4, seed=7), (5, 0), (0, 5))
    assert a == field(s.circle((0, 0), 5).wobble(1, 4, seed=7), (5, 0), (0, 5))
    assert a != field(s.circle((0, 0), 5).wobble(1, 4, seed=8), (5, 0), (0, 5))
    limb = s.stroke([(0, 0), (10, 0), (10, 10)], [4, 3, 2])
    assert field(limb, (5, 0), (10, 5), (10, 11)) == [-1.75, -1.25, 0]


@pytest.mark.parametrize(
    "make",
    [
        lambda: s.circle((0, 0), 0),
        lambda: s.circle((0, "a"), 1),
        lambda: s.ellipse((0, 0), 1, -1),
        lambda: s.box((0, 0), (4, 2), round=2),
        lambda: s.polygon([(0, 0), (1, 1)]),
        lambda: s.stroke([(0, 0)], 1),
        lambda: s.stroke([(0, 0), (1, 1)], [1, 2, 3]),
        lambda: s.smooth_union(s.circle((0, 0), 1), k=0),
        lambda: s.union(),
        lambda: s.circle((0, 0), 1).pull((0, 0), (1, 0), 0),
        lambda: s.circle((0, 0), 1).shell(0),
        lambda: s.hatch(Plot(10, 10), s.circle((5, 5), 2), 0),
    ],
)
def test_invalid_arguments_fail_clearly(make):
    with pytest.raises(ConversionError):
        make()
