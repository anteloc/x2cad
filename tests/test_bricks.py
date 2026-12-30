import math
import re

import pytest

np = pytest.importorskip("numpy")
shapely = pytest.importorskip("shapely")

from x2cad import ConversionError, Plot
from x2cad import bricks as b
from x2cad import drafting as d
from x2cad._vendor import ldraw2svg
from x2cad.cli import main
from x2cad.geometry import Fill, Frame, Trace
from x2cad.hpgl import read_hpgl

REAL_LIBRARY = ldraw2svg.find_ldraw_dir(None)
PARTS = ("3001", "3701", "3040b", "3062b", "32316", "60596", "2851", "3706", "3020", "3648b")
CONFIG = """0 LDraw.org Configuration File
0 !COLOUR Black CODE 0 VALUE #1B2A34 EDGE #2B4354
0 !COLOUR Red CODE 4 VALUE #B40000 EDGE #333333
0 !COLOUR Light_Bluish_Grey CODE 71 VALUE #969696 EDGE #333333
0 !COLOUR Trans_Clear CODE 47 VALUE #FCFCFC EDGE #C3C3C3 ALPHA 128
"""


def box(low, high, *, inward=False, skip=()):
    """LDraw lines for a box: its six faces, wound to look outward or inward, and its edges."""
    lines = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        for side, end in ((-1, low), (1, high)):
            if (axis, side) in skip:
                continue
            corners = []
            for p, q in ((low, low), (high, low), (high, high), (low, high)):
                point = [0, 0, 0]
                point[axis], point[u], point[v] = end[axis], p[u], q[v]
                corners.append(point)
            if (side < 0) != inward:
                corners.reverse()
            lines.append("4 16 " + " ".join(f"{c:g}" for point in corners for c in point))
    corners = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    for i, p in enumerate(corners):
        for q in corners[i + 1 :]:
            if sum(a != b for a, b in zip(p, q)) == 1:
                ends = [(low, high)[c][k] for point in (p, q) for k, c in enumerate(point)]
                lines.append("2 24 " + " ".join(f"{c:g}" for c in ends))
    return lines


def rim(outer, inner, y):
    """Four faces looking down (+y), between two rectangles of half sizes (x, z)."""
    (a, c), (e, g) = outer, inner
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    lines = []
    for (x0, z0), (x1, z1) in zip(ring, ring[1:] + ring[:1]):
        points = [(x0 * a, z0 * c), (x1 * a, z1 * c), (x1 * e, z1 * g), (x0 * e, z0 * g)]
        lines.append("4 16 " + " ".join(f"{x:g} {y:g} {z:g}" for x, z in points))
    return lines


def brick(name, w, h, l):
    """A hollow brick with walls and a top 4 thick, and a stud over every 20 x 20."""
    x, z = w / 2, l / 2
    lines = [f"0 {name}", "0 BFC CERTIFY CCW", *box((-x, 0, -z), (x, h, z), skip=[(1, 1)])]
    lines += box((4 - x, 4, 4 - z), (x - 4, h, z - 4), inward=True, skip=[(1, 1)])
    lines += rim((x, z), (x - 4, z - 4), h)
    for i in range(w // 20):
        for j in range(l // 20):
            lines.append(
                f"1 16 {10 - x + 20 * i:g} 0 {10 - z + 20 * j:g} 1 0 0 0 1 0 0 0 1 stud.dat"
            )
    return "\n".join(lines) + "\n"


def rod(half, radius):
    """A round bar along x, with lines around its ends but none along it."""
    ring = [(math.cos(i * math.pi / 8), math.sin(i * math.pi / 8)) for i in range(16)]
    lines = ["0 Rod", "0 BFC CERTIFY CCW"]
    for (y0, z0), (y1, z1) in zip(ring, ring[1:] + ring[:1]):
        p, q = f"{radius * y0} {radius * z0}", f"{radius * y1} {radius * z1}"
        lines.append(f"4 16 {-half} {q} {-half} {p} {half} {p} {half} {q}")
        lines.append(f"3 16 {half} 0 0 {half} {q} {half} {p}")
        lines.append(f"3 16 {-half} 0 0 {-half} {p} {-half} {q}")
        lines += [f"2 24 {x} {p} {x} {q}" for x in (-half, half)]
    return "\n".join(lines) + "\n"


@pytest.fixture
def library(tmp_path, monkeypatch):
    root = tmp_path / "ldraw"
    (root / "parts").mkdir(parents=True)
    (root / "p").mkdir()
    files = {
        "LDConfig.ldr": CONFIG,
        "p/stud.dat": "\n".join(["0 Stud", "0 BFC CERTIFY CCW", *box((-6, -4, -6), (6, 0, 6))]),
        "parts/3001.dat": brick("Brick  2 x  4", 80, 24, 40),
        "parts/3003.dat": brick("Brick  2 x  2", 40, 24, 40),
        "parts/3023b.dat": brick("Plate  1 x  2", 40, 8, 20),
        "parts/3023.dat": "0 ~Moved to 3023b\n1 16 0 0 0 1 0 0 0 1 0 0 0 1 3023b.dat\n",
        # A bar along x, which has one end painted black, and a panel with a missing face.
        "parts/bar.dat": "\n".join(
            ["0 Bar  4L", "0 BFC CERTIFY CCW", *box((-40, -4, -4), (40, 4, 4), skip=[(0, 1)])]
            + ["4 0 40 -4 -4 40 4 -4 40 4 4 40 -4 4"]
        ),
        "parts/rod.dat": rod(40, 10),
        "parts/open.dat": "\n".join(
            ["0 Panel", "0 BFC CERTIFY CCW", *box((-20, 0, -20), (20, 24, 20), skip=[(0, 1)])]
        ),
    }
    for name, text in files.items():
        (root / name).write_text(text)
    monkeypatch.setenv("LDRAWDIR", str(root))
    fresh()
    yield root
    monkeypatch.undo()
    fresh()


def fresh():
    for cached in (b._library, b._colors, b._color_names, b._loader, b._shape, b._box, b.describe):
        cached.cache_clear()
    b._EMBEDDED.clear()


def sheet() -> Plot:
    plot = Plot(297, 210)
    d.pens(plot, 0.5)
    return plot


def view(scale=1, look="front") -> b.View:
    return b.View(sheet(), (100, 100), scale, look)


def ink(plot, width=None) -> float:
    """The length of the lines drawn, or of those of one pen width."""
    items = [i for i in read_hpgl(plot.hpgl()).items if isinstance(i, Trace)]
    return sum(
        math.dist(p, q)
        for i in items
        if width is None or math.isclose(i.pen.width, width)
        for p, q in zip(i.points, i.points[1:])
    )


def painted(plot) -> dict:
    """The area of each color filled, in square mm."""
    areas = {}
    for item in read_hpgl(plot.hpgl()).items:
        if isinstance(item, Fill):
            rings = [shapely.Polygon(r) for r in item.contours]
            area = rings[0].area - sum(r.area for r in rings[1:])
            areas[item.pen.rgb] = areas.get(item.pen.rgb, 0) + area
    return areas


def texts(plot) -> list[str]:
    return [label.text for label in plot._labels]


def problems(plot) -> list[str]:
    return [line for line in plot.summary().splitlines() if "WARNING" in line]


# Placing


@pytest.mark.parametrize(
    ("up", "studs"),
    [
        ("up", (0, -1, 0)),
        ("down", (0, 1, 0)),
        ("front", (0, 0, -1)),
        ("back", (0, 0, 1)),
        ("left", (-1, 0, 0)),
        ("right", (1, 0, 0)),
    ],
)
@pytest.mark.parametrize("turn", [0, 90, 200])
def test_studs_face_up_whatever_the_turn(library, up, studs, turn):
    matrix = np.array(b.part("3001", (0, 0, 0), turn=turn, up=up).matrix)
    assert np.allclose(matrix @ (0, -1, 0), studs)
    assert np.isclose(np.linalg.det(matrix), 1)


def test_turns_go_counterclockwise_from_above(library):
    matrix = np.array(b.part("3001", (0, 0, 0), turn=90).matrix)
    assert np.allclose(matrix @ (1, 0, 0), (0, 0, 1))  # From the right to the back.


def test_a_matrix_is_written_as_in_ldraw_files(library):
    flat = b.part("3001", (0, 0, 0), matrix=(0, 0, 1, 0, 1, 0, -1, 0, 0))
    assert b.bounds(flat) == ((-20, 0, -40), (20, 24, 40))
    with pytest.raises(ConversionError, match="either a matrix"):
        b.part("3001", (0, 0, 0), turn=90, matrix=(1, 0, 0, 0, 1, 0, 0, 0, 1))


def test_bounds_leave_out_studs(library):
    parts = [b.part("3001", (40, -24, 0)), b.part("3003", (20, -48, 0))]
    assert b.bounds(parts) == ((0, -48, -20), (80, 0, 20))


def test_mistakes_say_what_to_use_instead(library):
    with pytest.raises(ConversionError, match=r"x2cad parts"):
        b.part("9999", (0, 0, 0))
    with pytest.raises(ConversionError, match="such as Light Bluish Grey"):
        b.part("3001", (0, 0, 0), "light blueish gray")
    with pytest.raises(ConversionError, match="up must be one of up, down"):
        b.part("3001", (0, 0, 0), up="top")
    with pytest.raises(ConversionError, match="look must be one of iso"):
        view(look="rear")
    with pytest.raises(ConversionError, match="no parts"):
        view().draw([])


def test_a_missing_library_explains_the_setup(monkeypatch):
    monkeypatch.delenv("LDRAWDIR", raising=False)
    monkeypatch.setattr(ldraw2svg, "COMMON_LDRAW_DIRS", [])
    fresh()
    with pytest.raises(ConversionError, match=r"Download https://.*complete\.zip .*LDRAWDIR"):
        b.part("3001", (0, 0, 0))
    fresh()


def test_models_place_their_sub_models(library, tmp_path):
    (tmp_path / "wall.mpd").write_text(
        "0 FILE wall.ldr\n"
        "1 4 0 -24 0 1 0 0 0 1 0 0 0 1 3001.dat\n"
        "1 71 100 0 0 0 0 1 0 1 0 -1 0 0 pair.ldr\n"
        "0 FILE pair.ldr\n"
        "1 16 0 -24 0 1 0 0 0 1 0 0 0 1 3003.dat\n"
        "1 0 40 -24 0 1 0 0 0 1 0 0 0 1 own.dat\n"
        "0 FILE own.dat\n0 Own Part\n4 16 0 0 0 9 0 0 9 9 0 0 9 0\n"
    )
    parts = b.model(tmp_path / "wall.mpd", (10, 0, 0))
    assert [(p.number, p.at, p.color) for p in parts] == [
        ("3001", (10, -24, 0), 4),
        ("3003", (110, -24, 0), 71),  # Color 16 takes the color of the sub-model's line.
        ("own", (110, -24, -40), 0),
    ]
    assert b.describe("own") == "Own Part"
    assert [p.at for p in b.model(tmp_path / "wall.mpd", name="Pair")] == [
        (0, -24, 0),
        (40, -24, 0),
    ]
    with pytest.raises(ConversionError, match=r"It has: wall\.ldr, pair\.ldr"):
        b.model(tmp_path / "wall.mpd", name="roof")
    with pytest.raises(ConversionError, match="No model file"):
        b.model(tmp_path / "none.ldr")


# Views


@pytest.mark.parametrize(
    ("look", "sheet_offset", "flat"),
    [
        ("front", (10, 20), (10, -20)),  # Across is x, and up is -y.
        ("back", (-10, 20), (10, -20)),
        ("right", (30, 20), (30, -20)),  # From the right, the back is on the right.
        ("left", (-30, 20), (30, -20)),
        ("top", (10, 30), (10, 30)),  # From above, the back is at the top of the sheet.
        ("bottom", (10, -30), (10, 30)),
    ],
)
def test_views_show_ldraw_points_in_place(look, sheet_offset, flat):
    v = view(1 / 2, look)
    expected = [100 + 0.4 / 2 * offset for offset in sheet_offset]
    assert v((10, -20, 30)) == pytest.approx(expected)
    assert v(flat) == pytest.approx(expected)
    assert v.ratio == "1:2"


def test_pictorial_views_need_points_in_space_and_take_no_dimensions():
    v = view(look="iso")
    with pytest.raises(ConversionError, match=r"\(x, y, z\)"):
        v((10, 20))
    with pytest.raises(ConversionError, match="pictorial"):
        v.linear((0, 0, 0), (80, 0, 0), 10)


def test_dimensions_are_in_ldu_at_any_scale():
    for scale in (2, 1 / 5):
        v = view(scale)
        v.linear((0, 0, 0), (80, 0, 0), -10, axis="x")
        v.linear((0, 0), (0, -24), -10, axis="y")
        v.linear((0, 0), (12.5, 0), -20, axis="x")
        assert texts(v.plot) == ["80", "24", "12.5"]


def test_dimensions_can_be_in_studs_bricks_and_plates():
    for scale in (2, 1 / 5):
        v = view(scale)
        v.linear((0, 0), (12 * b.STUD, 0), -10, axis="x", text="{} = {studs} STUDS")
        v.chain([(0, 0), (0, -7 * b.BRICK), (0, -160 - 168)], 9, axis="y", text="{bricks} BRICKS")
        v.linear((0, 0), (0, -160), 9, text="{plates} PLATES")
        v.linear((0, 0), (0, -104), 9, axis="y", text="{bricks}", decimals=1)
        assert texts(v.plot)[0] == "240 = 12 STUDS"
        assert texts(v.plot)[1:3] == ["7 BRICKS", "6.67 BRICKS"]
        assert texts(v.plot)[3:] == ["20 PLATES", "4.3"]
        assert not [line for line in problems(v.plot) if "measure" in line]
    with pytest.raises(ConversionError, match="{stud}.*{studs}, {bricks}, {plates}"):
        view().linear((0, 0), (20, 0), -10, text="{stud}")


def test_units_on_the_wrong_side_of_a_brick_are_reported():
    v = view()
    v.chain([(0, 0), (60, 0), (120, 0)], -10, text="{bricks} BRICKS")
    v.linear((0, 0), (0, -48), -10, axis="y", text="{studs} STUDS")
    top = b.View(v.plot, (100, 50), 1, "top")
    top.linear((0, 0), (0, 48), -10, axis="y", text="{plates}")
    top.linear((0, 0), (0, 40), -20, axis="y", text="{studs}")  # A depth.
    assert [line for line in problems(v.plot) if "measure" in line] == [
        "WARNING: {bricks} measures heights, but is on a width or depth",
        "WARNING: {studs} measures widths and depths, but is on a height",
        "WARNING: {plates} measures heights, but is on a width or depth",
    ]


def test_hidden_lines_are_left_out(library):
    v = view()
    v.draw(b.part("3001", (0, 0, 0)))
    # The body's outline, and the sides and top of four studs, whose feet are on the body.
    assert ink(v.plot) == pytest.approx(0.4 * (2 * (80 + 24) + 4 * (12 + 2 * 4)), abs=0.2)
    v = view()
    v.draw([b.part("3001", (0, 0, 0)), b.part("3003", (0, 0, 80))], studs=False)
    assert ink(v.plot) == pytest.approx(0.4 * 2 * (80 + 24), abs=0.2)


def test_round_parts_have_outlines_that_their_files_miss(library):
    for look, width, height in (("front", 80, 20), ("top", 80, 20), ("left", 20, None)):
        v = view(look=look)
        v.draw(b.part("rod", (0, 0, 0)))
        around = 2 * (width + height) if height else 16 * 20 * math.sin(math.pi / 16)
        assert ink(v.plot, 0.5) == pytest.approx(0.4 * around, abs=0.2), look


def test_lines_are_thick_around_the_parts_and_thin_between_them(library):
    v = view()
    v.draw([b.part("3001", (0, 0, 0)), b.part("3001", (80, 0, 0))], studs=False)
    assert ink(v.plot, 0.5) == pytest.approx(0.4 * 2 * (160 + 24), abs=0.2)
    assert ink(v.plot, 0.25) == pytest.approx(0.4 * 24, abs=0.1)


def test_small_scales_leave_out_studs(library):
    for scale, look, shown in (
        (1 / 2, "front", True),
        (1 / 4, "front", False),
        (1 / 4, "top", True),
        (1 / 20, "top", False),
    ):
        v = view(scale, look)
        v.draw(b.part("3001", (0, 0, 0)))
        body = 80 + (24 if look == "front" else 40)
        assert (ink(v.plot) > 0.4 * scale * 2 * body + 0.5) == shown, (scale, look)


def test_fill_shows_the_visible_colors(library):
    v = view()
    red, gray = b.part("3001", (0, 0, 0), "red"), b.part("3003", (40, -24, 60), "LIGHT_bluish-grey")
    v.draw([red, gray], fill=True, studs=False)
    areas = painted(v.plot)
    assert areas[(180, 0, 0)] == pytest.approx(0.16 * 80 * 24, rel=0.01)
    assert areas[(150, 150, 150)] == pytest.approx(0.16 * 40 * 24, rel=0.01)
    v = view(look="right")
    v.draw(b.part("bar", (0, 0, 0), "red"), fill=True)
    assert list(painted(v.plot)) == [(27, 42, 52)]  # The painted end hides the red.


def test_the_same_picture_gives_the_same_lines(library):
    # So the summary lists a section only when it looks different. Turned by 180 degrees, the
    # brick seen through the gap has the same lines, but in the other direction.
    drawings = set()
    for turn in (0, 180):
        front = view()
        gate = [b.part("3001", (x, 0, 0), 4) for x in (-60, 60)]
        front.draw([*gate, b.part("3001", (0, 7, 80), 71, turn=turn)], fill=True)
        drawings.add(front.plot.hpgl())
    assert len(drawings) == 1


def test_a_layer_is_hidden_by_the_whole_build(library):
    low, high = b.part("3001", (0, 0, 0), "red"), b.part("3003", (20, -24, 0), "black")
    v = view(look="top")
    v.draw(low, among=[low, high], fill=True, studs=False)
    areas = painted(v.plot)
    assert set(areas) == {(180, 0, 0)}
    assert areas[(180, 0, 0)] == pytest.approx(0.16 * 40 * 40, rel=0.01)


def test_fit_picks_the_largest_usual_scale(library):
    parts = [b.part("3001", (40 + 80 * i, -24, 0)) for i in range(4)]  # 128 x 11.2 mm.
    plot = sheet()
    for width, ratio in ((130, "1:1"), (127, "1:2"), (50, "1:3"), (700, "5:1")):
        area = Frame(20, 30, width, 100)
        v = b.fit(plot, area, parts)
        assert v.ratio == ratio
        middle = v((160, -14, 0))  # Studs count, so that they fit as well.
        assert middle == pytest.approx((20 + width / 2, 80))
    assert b.fit(plot, Frame(20, 30, 100, 100), parts, "top", scale=1 / 5).ratio == "1:5"
    with pytest.raises(ConversionError, match=r"128.0 x 11.2 mm at 1:1.*not fit in 100 x 100"):
        b.fit(plot, Frame(20, 30, 100, 100), parts, scale=1)


# Sections


def hatched(plot, spacing) -> float:
    """The area that hatch lines cover, from their length and spacing."""
    items = [i for i in read_hpgl(plot.hpgl()).items if isinstance(i, Trace)]
    ends = [(i.points[0], i.points[-1]) for i in items if math.isclose(i.pen.width, 0.25)]
    slanted = [(p, q) for p, q in ends if abs(p[0] - q[0]) > 0.05 and abs(p[1] - q[1]) > 0.05]
    return spacing * sum(math.dist(p, q) for p, q in slanted)


def test_a_section_hatches_walls_or_whole_bricks(library):
    whole, walls = 80 * 40, 80 * 40 - 72 * 32
    for scale, solid, area in ((2, None, walls), (1 / 2, None, whole), (2, True, whole)):
        v = view(scale, "top")
        v.section(b.part("3001", (0, 0, 0)), 12, solid=solid, spacing=0.2)
        assert hatched(v.plot, 0.2) == pytest.approx(area * (0.4 * scale) ** 2, rel=0.03)
        assert not problems(v.plot)


def test_sections_drop_what_is_in_front_and_draw_what_lies_beyond(library):
    low, high = b.part("3001", (0, 0, 0)), b.part("3003", (0, -24, 0))
    v = view(look="top")
    v.section([low, high], -12, studs=False, solid=True, spacing=0.2)
    assert ink(v.plot, 0.5) == pytest.approx(0.4 * 2 * (80 + 40 + 40), abs=0.3)
    v = view(look="top")
    v.section([low, high], 12, studs=False, solid=True)
    assert ink(v.plot, 0.5) == pytest.approx(0.4 * 2 * (80 + 40), abs=0.3)
    with pytest.raises(ConversionError, match="cuts no part"):
        view(look="top").section(low, 100)
    with pytest.raises(ConversionError, match="needs a view from"):
        view(look="iso").section(low, 12)


def test_a_section_can_cover_a_cut_part_with_others(library):
    # At stud height, the plates on top cover all the studs of the brick.
    plates = [b.part("3023b", (x, -8, z)) for x in (-20, 20) for z in (-10, 10)]
    v = view(look="top")
    v.section([b.part("3001", (0, 0, 0)), *plates], -2, studs=True, solid=True, spacing=0.2)
    assert hatched(v.plot, 0.2) == pytest.approx(80 * 40 * 0.4**2, rel=0.03)
    assert not problems(v.plot)


def test_uncut_parts_stay_whole(library):
    beam, axle = b.part("3003", (0, 0, 0)), b.part("bar", (0, 12, 0))
    v = view(2)
    v.section([beam, axle], 0, uncut=[axle], studs=False, spacing=0.2)
    parts = [p.number for p in v._scenes.popitem()[1].parts]
    walls = 40 * 24 - 32 * 20 - 2 * 4 * 8  # Less where the axle passes through them.
    assert parts == ["3003", "bar"]
    assert hatched(v.plot, 0.2) == pytest.approx(walls * 0.8**2, rel=0.1)


def test_open_cut_faces_are_reported_with_their_section(library):
    v = view(look="top")
    v.plot.comment("Floor plan", id="plan")
    v.section([b.part("open", (0, 0, 0)), b.part("3001", (100, 0, 0))], 12)
    assert problems(v.plot) == [
        "WARNING: cut faces that are not closed, so check their hatching: open in plan"
    ]


# Grids, numbers, lists and checks


def test_the_stud_grid_has_ldraw_coordinates(library):
    v = view(2)
    v.stud_grid([b.part("3001", (0, -24, 0)), b.part("3023", (0, -32, 0))])
    across = ["X-40", "X-20", "X0", "X20", "X40"]
    assert texts(v.plot) == [*across, "Y-32", "Y-24", "Y-16", "Y-8", "Y0"]
    v = view(1 / 2, "top")
    v.stud_grid([b.part("3003", (10, -24, 0))])  # Its edges are off the multiples of 20.
    assert texts(v.plot) == ["X10", "Z-20", "Z0", "Z20"]


def test_the_stud_grid_can_count_studs_and_bricks_or_plates(library):
    wall = [b.part("3001", (0, -24, 0)), b.part("3001", (0, -48, 0))]
    across = ["-2", "-1", "0", "1", "2", "X STUDS"]
    for units, up in (
        ("bricks", ["2", "1", "0", "BRICKS"]),
        ("plates", ["6", "5", "4", "3", "2", "1", "0", "PLATES"]),
    ):
        v = view(2)  # With a line for every plate.
        v.stud_grid(wall, units=units)
        assert texts(v.plot) == [*across, *up]
        assert not problems(v.plot)
    v = view(1 / 2, "top")  # Both ways in studs, with room for every second X.
    v.stud_grid([b.part("3001", (0, -24, 0), turn=90)], units="bricks")
    assert texts(v.plot) == ["0", "X STUDS", "-2", "-1", "0", "1", "2", "Z STUDS"]
    with pytest.raises(ConversionError, match="bricks.*plates"):
        v.stud_grid(wall, units="studs")


def test_numbers_match_the_parts_list(library):
    red, black = b.part("3001", (0, 0, 0), "red"), b.part("3001", (80, 0, 0), "black")
    tiny = b.part("3023", (0, -8, 0))
    build = [red, black, tiny, b.part("3001", (160, 0, 0), "red")]
    v = view()
    b.parts_list(v.plot, (10, 200), build)
    assert texts(v.plot) == [
        *("ITEM", "1", "2", "3", "QTY", "2", "1", "1", "PART", "3001", "3001", "3023"),
        *("DESCRIPTION", "Brick 2 x 4", "Brick 2 x 4", "Plate 1 x 2", "COLOR", "Red", "Black"),
    ]
    v = view()
    v.draw(build, fill=True, studs=False)
    v.number(build)
    assert sorted(texts(v.plot)) == ["1", "1", "2", "3"]
    v = view()
    v.draw(build[:2], studs=False)
    v.number(build[1], build)
    assert texts(v.plot) == ["2"]
    with pytest.raises(ConversionError, match="Draw the parts in this view before"):
        v.number(tiny, build)


def test_numbers_without_room_need_a_rail(library):
    parts = [b.part("3001", (0, 0, 0), "red"), b.part("3023", (0, -8, 0))]
    v = view(1 / 3)
    v.draw(parts)
    v.number(parts)
    assert problems(v.plot) == ["WARNING: no room for the numbers of items 2: give a rail y= or x="]
    v = view(1 / 3)
    v.draw(parts)
    v.number(parts, y=150)
    assert len(v.plot._annotations) == 1  # The leader of one balloon.
    assert sorted(texts(v.plot)) == ["1", "2"]
    assert v.plot._annotations[0].b == pytest.approx(v((0, -4, 0)), abs=0.5)


def test_every_kind_of_part_can_have_a_balloon(library):
    parts = [b.part("3001", (80 * i, 0, 0), "red") for i in range(2)] + [
        b.part("3003", (160, 0, 0))
    ]
    v = view()
    v.draw(parts)
    v.number(parts, y=150, balloons=True)
    assert sorted(texts(v.plot)) == ["1", "2"]
    assert len(v.plot._annotations) == 2


def test_hidden_parts_without_numbers_are_reported(library):
    front, behind = b.part("3001", (0, 0, 0)), b.part("3003", (0, 0, 60))
    v = view()
    v.plot.comment("Front", id="front")
    v.draw([front, behind], studs=False)
    v.number([front, behind])
    assert texts(v.plot) == ["1"]
    assert problems(v.plot) == ["WARNING: not numbered, as other parts hide them: items 2 in front"]


def test_check_reports_overlaps_and_loose_parts(library):
    ground = [b.part("3001", (0, -24, 0), "red"), b.part("3001", (80, -24, 0), "red")]
    held = [
        b.part("3001", (40, -48, 0)),
        b.part("bar", (40, -60, 0)),
        b.part("3003", (160, -48, 0)),
    ]
    plot = sheet()
    b.check(plot, [*ground, *held[:2]])
    assert not plot._warnings
    b.check(plot, [*ground, *held, b.part("3003", (20, -24, 20))])
    assert plot._warnings == [
        "Red 3001 at (0, -24, 0) overlaps 3003 at (20, -24, 20)",
        "3003 at (160, -48, 0) rests on nothing",
    ]


def test_check_reports_parts_off_the_studs(library):
    base, plot = b.part("3001", (0, -24, 0)), sheet()
    b.check(plot, [base, b.part("3003", (20, -48, 0)), b.part("3003", (-20, -48, 20), turn=90)])
    assert not plot._warnings
    b.check(plot, [base, b.part("3003", (10, -48, 0))])
    assert plot._warnings == ["3003 at (10, -48, 0) is off the studs of 3001 at (0, -24, 0)"]


def test_gears_mesh_where_their_pitch_circles_touch():
    v = view(2)
    v.pitch_circle((0, 0, 0), 8)
    v.pitch_circle((40, 0, 0), 24)
    radii = [float(r) for r in re.findall(rb"CI(\d+)", v.plot.hpgl())]
    assert sum(radii) / 40 == pytest.approx(v.length(40))


def test_find_parts_from_the_command_line(library, capsys):
    main(["parts", "brick", "2x4"])
    out = capsys.readouterr().out.splitlines()
    assert out[1].split("  ") == [
        "3001",
        "Brick 2 x 4",
        "80 x 24 x 40",
        "-40 to 40, 0 to 24, -20 to 20",
    ]
    main(["parts", "--limit", "1", "2"])
    assert capsys.readouterr().out.splitlines()[-1].startswith("and 2 more")
    with pytest.raises(SystemExit):
        main(["parts", "castle"])
    assert "No part has all those words" in capsys.readouterr().err


# Against the real library


@pytest.mark.skipif(REAL_LIBRARY is None, reason="needs the LDraw parts library")
@pytest.mark.parametrize("look", ["front", "top", "iso"])
def test_visible_lines_match_ldraw2svg(look):
    fresh()
    for number in PARTS:
        loader = b._loader(True)
        faces, lines, conditional = loader.flatten(loader.get(f"{number}.dat"), 4)
        size, looked = 4000, np.array(ldraw2svg.view_matrix(*ldraw2svg.VIEWS[look]))
        svg = ldraw2svg.render(
            faces, lines, conditional, loader.colors, size, "hidden", ldraw2svg.VIEWS[look]
        )[0]
        points = (np.array([p for face in faces for p in face[0]]) @ looked.T)[:, :2]
        scale = (size - 16) / np.ptp(points, axis=0).max()
        path = re.findall(r"M([-\d.]+),([-\d.]+) ?L([-\d.]+),([-\d.]+)", svg.split('id="edges"')[1])
        theirs = (np.array(path, float).reshape(-1, 2, 2) - 8) / scale + points.min(0)
        ours = b.View(sheet(), (0, 0), 1, look)._scene((b.part(number, (0, 0, 0)),), True).lines
        theirs, ours = (
            shapely.union_all(shapely.linestrings(s), grid_size=0.02) for s in (theirs, ours)
        )
        assert theirs.difference(ours.buffer(0.15)).length < 0.5, number
        # Ours has more only where part files miss outlines, such as at the ends of axles.
        flat = np.array([[f[0][0], *f[0][k : k + 2]] for f in faces for k in (1, len(f[0]) - 2)])
        shadow = shapely.polygons((flat @ looked.T)[:, :, :2])
        shadow = shapely.union_all(shadow[shapely.area(shadow) > 1e-3])
        extra = ours.difference(theirs.buffer(0.15))
        assert extra.difference(shadow.boundary.buffer(0.15)).length < 0.5, number


def test_scenes_share_only_matching_projections(library):
    from x2cad.metrics import measure_caches

    plot = sheet()
    parts = [b.part("3001", (0, -24, 0), "red")]
    front, top = b.layout(plot, Frame(20, 25, 250, 140), parts)
    assert front.scale == top.scale
    with measure_caches() as counts:
        front.draw(parts, studs=True)
        other = b.View(plot, (50, 150))
        other.draw(parts, studs=True)
        assert front._drawn is other._drawn
        top.draw(parts, studs=True)
        other.draw(parts, studs=False)
    assert counts == {"scene_hits": 1, "scene_misses": 3}
