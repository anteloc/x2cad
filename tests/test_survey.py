import math

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
Image = pytest.importorskip("PIL.Image")
shapely = pytest.importorskip("shapely")

from x2cad import ConversionError, Plot
from x2cad import survey as s
from x2cad.cli import main

SIZE = (4000, 2400)
ANGLES = {"side": 4, "front": 55, "rear": -50}
# A thing 4000 mm long and 1800 wide, whose ends bulge: positions on its near side.
POINTS = {
    "rear-hub": (0, 850, 340),
    "front-hub": (2500, 850, 340),
    "rear-ground": (0, 880, 0),
    "front-ground": (2500, 880, 0),
    "door-top": (1300, 700, 950),
    "roof-corner": (1500, 550, 1250),
    "hood-corner": (3000, 600, 700),
    "lamp": (2900, 750, 600),
    "lid-corner": (-700, 600, 800),
    "tail-lamp": (-600, 750, 650),
    "badge": (3300, 0, 650),
    "handle": (700, 860, 750),
}
FRONT = {"hood-corner", "lamp", "roof-corner"}
REAR = {"lid-corner", "tail-lamp"}


def shot(name):
    a = math.radians(ANGLES[name])
    position = np.array([1200, 0, 1300]) + 6000 * np.array([math.sin(a), math.cos(a), 0])
    tilt = s.Rotation.from_rotvec([-0.1, 0.02, 0.01]).as_matrix()
    return s.Shot(tilt @ s._facing(ANGLES[name]), position, 4400, np.array([2000, 1200]))


def seen(name, points, far=False):
    points = np.atleast_2d(np.array(points, float))
    return [tuple(p) for p in shot(name).pixels(points * s.FAR if far else points).tolist()]


def marks():
    hidden = {"front": REAR | {"handle"}, "rear": FRONT | {"badge"}, "side": {"badge"}}
    near = {n: {k: seen(k, p)[0] for k in ANGLES if n not in hidden[k]} for n, p in POINTS.items()}
    far = {n: {"front": seen("front", POINTS[n], far=True)[0]} for n in FRONT}
    far |= {n: {"rear": seen("rear", POINTS[n], far=True)[0]} for n in REAR}
    near["badge"]["side"] = seen("side", POINTS["badge"])[0]
    return near, far


@pytest.fixture(scope="module")
def photos(tmp_path_factory):
    folder = tmp_path_factory.mktemp("photos")
    for name in ANGLES:
        Image.new("RGB", SIZE, "gray").save(folder / f"{name}.png")
    return folder


@pytest.fixture
def car(photos):
    # The angles are only roughly known.
    car = s.Survey(
        photos, {"side": ("side.png", 0), "front": ("front.png", 45), "rear": ("rear.png", -60)}
    )
    near, far = marks()
    car.solve(
        near, far=far, middle=["badge"], ground=["rear-ground", "front-ground"],
        origin="rear-hub", scale=("rear-hub", "front-hub", 2500),
    )  # fmt: skip
    return car


def bow(y, x, z=700, depth=250):
    """A line across the front, which bulges."""
    y = np.asarray(y, float)
    return np.column_stack([x - depth * (y / 700) ** 2, y, np.full(len(y), z)])


def test_the_cameras_and_the_points_are_found(car):
    for name, position in POINTS.items():
        assert car.points[name] == pytest.approx(position, abs=4)
    for name in ANGLES:
        assert car._shots[name].position == pytest.approx(shot(name).position, abs=25)
    assert not car._problems


def test_a_wrong_pixel_is_named(photos):
    near, far = marks()
    near["handle"]["side"] = tuple(v + 90 for v in near["handle"]["side"])
    car = s.Survey(photos, {name: (f"{name}.png", angle) for name, angle in ANGLES.items()})
    car.solve(
        near,
        far=far,
        ground=["rear-ground"],
        origin="rear-hub",
        scale=("rear-hub", "front-hub", 2500),
    )
    assert "'handle'" in car._problems[0]


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda near, far: near["handle"].pop("rear"), "'handle' needs its pixel in a second"),
        (lambda near, far: far.update(roof={}), "'roof' is not one of"),
        (lambda near, far: near["lamp"].update(top=(1, 1)), "No photo is named 'top'"),
    ],
)
def test_bad_points_are_explained(photos, change, message):
    near, far = marks()
    change(near, far)
    car = s.Survey(photos, {name: (f"{name}.png", angle) for name, angle in ANGLES.items()})
    with pytest.raises(ConversionError, match=message):
        car.solve(near, far=far, origin="rear-hub", scale=("rear-hub", "front-hub", 2500))


def test_a_line_in_two_photos_gets_its_place(car):
    t = np.linspace(0, 1, 12)
    door = np.column_stack([1000 + 200 * np.sin(3 * t), 860 - 160 * t**2, 300 + 650 * t])
    # The other photo shows less of it.
    line = car.line("door", side=seen("side", door), front=seen("front", door[2:]))
    off = [shapely.LineString(line[30:]).distance(shapely.Point(p)) for p in door[3:]]
    assert (
        max(off) < 10
        and shapely.LineString(line[:, [0, 2]]).hausdorff_distance(
            shapely.LineString(door[:, [0, 2]])
        )
        < 15
    )
    assert not car.parts["door"].problems


def test_a_line_passes_through_its_points(car):
    pixels = seen("side", [(1350, 660, 1050), (1430, 600, 1160)])
    line = car.line(
        "pillar",
        side=["door-top", *pixels, "roof-corner"],
        on=["door-top", "roof-corner", "handle"],
    )
    assert line[0] == pytest.approx(car.points["door-top"], abs=0.1)
    assert line[-1] == pytest.approx(car.points["roof-corner"], abs=0.1)


def test_a_line_across_the_middle_keeps_its_near_half(car):
    edge = bow(np.linspace(600, -600, 13), 3180)
    line = car.line(
        "hood", mirror=True, front=["hood-corner", *seen("front", edge[1:-1]), "far hood-corner"],
        side=seen("side", edge[:5]),
    )  # fmt: skip
    assert line[-1] == pytest.approx((3180, 0, 700), abs=30)
    assert line[0] == pytest.approx(car.points["hood-corner"], abs=5)


def test_what_one_photo_shows_needs_a_surface(car):
    flap = [(2000, 850, 700), (2150, 850, 760), (2100, 850, 640)]
    with pytest.raises(ConversionError, match="in one photo only"):
        car.line("flap", side=seen("side", flap), closed=True)
    on = car.line(
        "flap", side=seen("side", flap), closed=True, on=["front-hub", "rear-hub", "handle"]
    )
    flat = car.line("flap-2", side=seen("side", flap), closed=True, y=850)
    assert on[0] == pytest.approx(flap[0], abs=12)
    assert flat[0] == pytest.approx(flap[0], abs=3)


def test_the_outline_is_where_the_middle_is(car):
    # The nose of a body whose front bulges like the bow, as the camera at the side sees it.
    car.put("edge", bow(np.linspace(700, 0, 30), 3300), mirror=True)
    heights = np.linspace(300, 700, 9)
    pixels = []
    for z in heights:
        body = shot("side").pixels(bow(np.linspace(-700, 700, 400), 3300, z))
        pixels.append(tuple(body[body[:, 0].argmax()]))
    nose = car.outline("nose", side=pixels, over="edge")
    assert nose[:, 0] == pytest.approx(np.full(len(nose), 3300), abs=12)
    assert nose[[0, -1], 2] == pytest.approx([300, 700], abs=12)
    assert (nose[:, 1] == 0).all()


def test_joined_lines_end_where_they_cross(car):
    car.put("floor", [(0, 0, 0), (110, 0, 0)])
    car.put("wall", [(100, 0, 100), (100, 0, -10)])
    car.put("ramp", [(100, 0, 100), (0, 0, 0)])
    area = shapely.Polygon(car.join("body", "floor", "wall", "ramp")[:, [0, 2]])
    assert area.is_valid
    assert area.area == pytest.approx(5000)


def test_what_is_drawn_first_hides_the_rest(car):
    plot = Plot(420, 297)
    square = lambda x, y, r: [
        (x - r, y, 500 - r),
        (x + r, y, 500 - r),
        (x + r, y, 500 + r),
        (x - r, y, 500 + r),
    ]
    corners = lambda points: [p for p in points for _ in range(2)]
    car.put("lamp-glass", corners(square(3000, 600, 100)), closed=True)
    car.put("body", corners(square(3000, 800, 400)), closed=True, single=True)
    car.put("seam", [(3000, 600, 0), (3000, 600, 1000)])
    view = car.view(plot, "side", (20, 20), 1 / 20)
    view.draw("lamp-glass", "seam")
    view.draw("body", weight="outline")
    assert view._drawn.length == pytest.approx(800 + 800 + 3200, abs=5)
    front = car.view(plot, "right", (300, 20), 1 / 20)
    assert [round(shape.centroid.x) for shape in front.shapes("lamp-glass")] == [-600, 600]
    assert len(front.shapes("body")) == 1
    front.draw("lamp-glass")  # Flat, and seen edge-on.
    assert front._drawn.length == pytest.approx(400, abs=5)
    front.draw(shapely.box(-100, 0, 100, 200), within=shapely.box(0, 0, 900, 900), id="plate")
    assert front._drawn.length == pytest.approx(400 + 400, abs=5)
    assert (
        "side: lamp-glass" in plot.hpgl().decode() and "right: lamp-glass" in plot.hpgl().decode()
    )


def test_turned_parts_go_around(car):
    car.put("hole", s.circle((100, 850, 340), 10), closed=True)
    car.turned("holes", "hole", "rear-hub", 4)
    middles = [line[:-1].mean(0) for line in car.parts["holes"].lines]
    around = np.array(middles)[:, [0, 2]] - car.points["rear-hub"][[0, 2]]
    assert around.mean(0) == pytest.approx((0, 0), abs=0.5)
    assert np.ptp(np.linalg.norm(around, axis=1)) < 0.1


@pytest.mark.preview
def test_draw_writes_a_check_picture_per_photo(photos, tmp_path, capsys):
    near, far = marks()
    script = tmp_path / "car.py"
    script.write_text(
        "from x2cad import Plot, survey as s\n"
        f"car = s.Survey({str(photos)!r}, {{n: (n + '.png', a) for n, a in {ANGLES}.items()}})\n"
        f"car.solve({near}, far={far}, ground=['rear-ground'], origin='rear-hub',\n"
        "          scale=('rear-hub', 'front-hub', 2500))\n"
        "car.put('tire', s.circle((0, 850, 340), 340), closed=True)\n"
        "plot = Plot(297, 210)\n"
        "car.view(plot, 'side', (50, 50), 1 / 20).draw('tire')\n"
    )
    main(["draw", str(script)])
    printed = capsys.readouterr().out
    assert "photo side: taken from" in printed and "  front-hub " in printed
    assert {p.name for p in tmp_path.glob("*-photo-*")} == {f"car-photo-{n}.png" for n in ANGLES}
    main(["draw", str(script), "--photo", "side", "--photo-crop", "500", "500", "2500", "1800"])
    assert "car-photo-side.png" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["draw", str(script), "--photo-crop", "500", "500", "2500", "1800"])
    assert "--photo, one of" in capsys.readouterr().err


def test_line_matches_are_reused_until_pixels_change(car, monkeypatch, tmp_path):
    pytest.importorskip("joblib")
    from x2cad.metrics import measure_caches

    monkeypatch.setattr(s, "CACHE", tmp_path)
    door = [(1000, 800, 400), (1100, 800, 700), (1200, 800, 1000)]
    pixels = {name: seen(name, door) for name in ("side", "front")}
    with measure_caches() as counts:
        original = car.line("door", **pixels)
        np.testing.assert_array_equal(original, car.line("copy", **pixels))
        x, y = pixels["side"][1]
        pixels["side"][1] = (x + 1, y)
        car.line("edit", **pixels)
    assert counts == {"match_hits": 1, "match_misses": 2}
