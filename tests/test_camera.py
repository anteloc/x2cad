import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")

from x2cad import ConversionError
from x2cad import camera as c

SIZE = (4000, 2000)
CAMERA = c.Camera(
    np.array([1300.0, 950, -5200]), np.array([0.03, -0.06, 0.01]), 4400, np.array([2000, 1000])
)
CAR = (4500, 1850, 1350)  # Length, width and height.
TAIL = -1000
POINTS = {
    "rear-hub": (0, 350, 0),
    "front-hub": (2500, 340, 0),
    "rear-ground": (0, 0, 0),
    "front-ground": (2500, 0, 0),
    "roof": (1000, 1350, 925),
}
UNKNOWN = {"rear-hub": (0, None, 0), "front-hub": (2500, None, 0), "roof": (None, 1350, 925)}


def marks(**changes):
    """The points as marks, with what a data sheet does not say left out."""
    seen = {name: tuple(CAMERA.pixels(np.array([at], float))[0]) for name, at in POINTS.items()}
    return {name: (seen[name], UNKNOWN.get(name, at)) for name, at in POINTS.items()} | changes


def car():
    """Its ends are the outermost pixels of its side, as seen from above."""
    x, depth = c.Car(None, None, *CAR).plan(TAIL)
    outline = np.column_stack([x, np.full(len(x), 500), depth])
    pixels = CAMERA.pixels(outline)
    order = pixels[:, 0].argsort()
    return c.Car(tuple(pixels[order[0]]), tuple(pixels[order[-1]]), *CAR)


def test_the_camera_and_what_is_not_known_are_found():
    found = c.solve(marks(), SIZE, car())
    assert found.camera.position == pytest.approx(CAMERA.position, abs=60)
    assert found.camera.focal == pytest.approx(CAMERA.focal, rel=0.02)
    assert found.start == pytest.approx(TAIL, abs=5)
    assert found.found["rear-hub"] == pytest.approx(POINTS["rear-hub"], abs=5)
    assert found.found["roof"] == pytest.approx(POINTS["roof"], abs=10)
    assert max(found.off.values()) < 1 and not found.unsure


def test_a_known_lens_replaces_the_ends():
    alone = c.solve(marks(), SIZE, lens=CAMERA.focal)
    assert alone.camera.position == pytest.approx(CAMERA.position, abs=5)
    assert not alone.unsure


def test_marks_on_one_plane_do_not_tell_the_distance():
    flat = {name: (pixel, (*POINTS[name][:2], 0)) for name, (pixel, _) in marks().items()}
    del flat["roof"]
    assert c.solve(flat, SIZE).unsure


def test_a_mark_in_the_wrong_place_stands_out():
    (x, y), known = marks()["front-hub"]
    off = c.solve(marks(**{"front-hub": ((x + 100, y), known)}), SIZE, car(), CAMERA.focal).off
    assert max(off, key=off.get) == "front-hub" and off["front-hub"] > 40


def test_pixels_and_positions_are_each_others_inverse():
    points = np.array([(0, 0, 0), (2500, 340, 700), (-900, 1300, 300)], float)
    for point in points:
        pixel = CAMERA.pixels(point[None])
        assert CAMERA.positions(pixel, point[2])[0] == pytest.approx(point[:2])


@pytest.mark.parametrize("height", [300, 1000, 1250])
def test_points_on_the_side_of_a_car_are_put_back_there(height):
    known = car()
    camera = c.solve(marks(), SIZE, known).camera
    plan = known.seen(camera, TAIL)
    x = np.linspace(TAIL + 400, TAIL + 4100, 9)
    y = np.full(9, float(height))
    points = np.column_stack([x, y, known.side(plan, x, y)])
    back = camera.positions(CAMERA.pixels(points), lambda x, y: known.side(plan, x, y))
    assert back == pytest.approx(points[:, :2], abs=12)


def test_the_ends_of_a_car_are_as_far_apart_as_it_is_long():
    known = car()
    found = c.solve(marks(), SIZE, known)
    plan = known.seen(found.camera, found.start)
    ends = found.camera.positions(
        np.array([known.left, known.right]), lambda x, y: known.outline(plan, x, y)
    )
    assert ends[:, 0] == pytest.approx([found.start, found.start + 4500], abs=5)


def test_bad_marks_are_explained():
    with pytest.raises(ConversionError, match="needs its pixel and its depth"):
        c.solve(marks(roof=((2000, 300), (None, 1350, None))), SIZE)
    mirrored = {name: ((4000 - x, y), known) for name, ((x, y), known) in marks().items()}
    with pytest.raises(ConversionError, match="is not left of 'front-"):
        c.solve(mirrored, SIZE, car())
    same = {name: (pixel, (0, 0, at[2])) for name, (pixel, at) in marks().items()}
    with pytest.raises(ConversionError, match="different known positions"):
        c.solve(same, SIZE)


def test_too_few_marks_are_explained():
    few = {name: marks()[name] for name in ("rear-hub", "front-hub", "roof")}
    with pytest.raises(ConversionError, match="Numbers still missing: 3"):
        c.solve(few, SIZE, car())
    with pytest.raises(ConversionError, match="left of the right end"):
        c.solve(marks(), SIZE, c.Car((3000, 900), (200, 900), *CAR))
