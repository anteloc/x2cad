import math

import pytest

np = pytest.importorskip("numpy")
shapely = pytest.importorskip("shapely")
pytest.importorskip("contourpy")
pytest.importorskip("scipy")
Image = pytest.importorskip("PIL.Image")

from PIL import ImageDraw, ImageFilter

from x2cad import ConversionError, Plot, cli
from x2cad import photo as p
from x2cad.camera import Camera
from x2cad.sections import Program

SIZE = (800, 600)
DOOR = (300, 200, 420, 500)


def save(path, *boxes, holes=(), size=SIZE):
    """A light photo with dark boxes, whose edges run between pixels."""
    image = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(image)
    for fill, found in (("black", boxes), ("white", holes)):
        for left, top, right, bottom in found:
            draw.rectangle((left, top, right - 1, bottom - 1), fill=fill)
    image.save(path)
    return path


@pytest.fixture
def sam(monkeypatch):
    """Stands in for the model: what is dark is in the part. It records its prompts."""
    prompts = []

    def segment(image, box, points, labels):
        prompts.append((box, points, labels))
        gray = np.asarray(image.convert("L").resize((256, 256), Image.Resampling.BOX), float)
        return (127.5 - gray) / 10, segment.score

    segment.prompts, segment.score = prompts, 0.95
    monkeypatch.setattr(p, "_sam", lambda: segment)
    return segment


@pytest.fixture
def photo(tmp_path, sam):
    return p.Photo(save(tmp_path / "house.png", DOOR))


# ------------------------------------------------------------------------------ tracing


@pytest.mark.parametrize(
    "part, box",
    [
        (DOOR, DOOR),
        (DOOR, (290, 190, 430, 510)),
        ((0, 0, 100, 60), (0, 0, 105, 65)),  # In a corner, where the crop is cut off.
        ((700, 450, 800, 600), (690, 440, 800, 600)),
        ((0, 0, 800, 300), (0, 0, 800, 310)),  # As wide as the photo.
    ],
)
def test_a_part_is_traced_where_it_is(tmp_path, sam, part, box):
    photo = p.Photo(save(tmp_path / "house.png", part), mm_per_px=5)
    shape = photo.trace("door", box)
    left, top, right, bottom = part
    cell = 5 * p.CONTEXT * max(box[2] - box[0], box[3] - box[1]) / 256
    assert shape.is_valid
    assert shape.bounds == pytest.approx(
        (5 * left, 5 * (600 - bottom), 5 * right, 5 * (600 - top)), abs=1.1 * cell
    )
    assert shapely.get_num_coordinates(shape) < 40


def test_checkered_scores_give_a_straight_edge(photo, monkeypatch):
    # As SAM scores the cells where an edge is soft.
    rows, columns = np.indices((256, 256))
    scores = (100.3 - columns) / 10 + 0.4 * (-1.0) ** (rows + columns)
    monkeypatch.setattr(p, "_sam", lambda: lambda *_: (scores, 1))
    assert shapely.get_num_coordinates(photo.trace("wall", DOOR)) < 10


def test_specks_and_pinholes_go_but_openings_stay(tmp_path, sam):
    glass, pinhole, speck = (320, 220, 400, 300), (350, 400, 354, 404), (440, 300, 444, 304)
    photo = p.Photo(save(tmp_path / "house.png", DOOR, speck, holes=[glass, pinhole]))
    shape = photo.trace("door", DOOR)
    assert shape.geom_type == "Polygon"
    assert [shapely.Polygon(hole).area for hole in shape.interiors] == [pytest.approx(6400, 0.05)]


def test_sam_gets_the_box_and_the_points_as_pixels_of_the_crop(photo, sam):
    photo.trace("door", DOOR, include=[(360, 350)], exclude=[(300, 200), (420, 500)])
    ((box, points, labels),) = sam.prompts
    # The crop is 450 pixels wide and high around the center of the door.
    assert box == pytest.approx([1024 * v / 450 for v in (165, 75, 285, 375)])
    assert points == [pytest.approx([512, 512]), pytest.approx(box[:2]), pytest.approx(box[2:])]
    assert labels == [1, 0, 0]


def test_photos_are_turned_as_their_camera_says(tmp_path, sam):
    upright = Image.open(save(tmp_path / "upright.png", DOOR))
    exif = Image.Exif()
    exif[0x0112] = 6  # Stored lying on its side.
    path = tmp_path / "phone.jpg"
    upright.transpose(Image.Transpose.ROTATE_90).save(path, exif=exif, quality=95)
    photo = p.Photo(path)
    assert photo.image.size == SIZE
    assert photo.trace("door", DOOR).bounds == pytest.approx((300, 100, 420, 400), abs=2)


@pytest.mark.parametrize(
    "box, options, message",
    [
        ((420, 200, 300, 500), {}, "left, top, right, bottom"),
        ((300, 200, 420), {}, "left, top, right, bottom"),
        ((300, 200, 420, 601), {}, "800 x 600"),
        (DOOR, {"include": [(700, 300)]}, "in its box"),
        ((600, 50, 700, 150), {}, "found nothing"),
    ],
)
def test_bad_prompts_are_explained(photo, box, options, message):
    with pytest.raises(ConversionError, match=message):
        photo.trace("door", box, **options)


def test_parts_need_distinct_ids_and_a_drawing_needs_parts(photo):
    with pytest.raises(ConversionError, match="Trace a part"):
        photo.fit(Plot(210, 297))
    photo.trace("door", DOOR)
    with pytest.raises(ConversionError, match="already traced"):
        photo.trace("door", DOOR)
    with pytest.raises(ConversionError, match="mm_per_px"):
        p.Photo("house.png", mm_per_px=0)


# ------------------------------------------------------------------------------ drawing


def drawn(photo, **options):
    plot = Plot(210, 297)
    view = photo.fit(plot, **options)
    photo.draw(view)
    return plot, view


def test_the_parts_fill_the_page_inside_its_margin(photo):
    photo.trace("door", DOOR)
    plot, _ = drawn(photo, margin=20)
    ink = Program.read(plot.hpgl()).items(Program.read(plot.hpgl()).sections[0])[0].points
    xs, ys = zip(*ink)
    assert (min(ys), max(ys)) == pytest.approx((20, 277), abs=0.1)
    assert min(xs) + max(xs) == pytest.approx(210, abs=0.1)


def test_a_known_size_gives_a_drawing_to_scale(tmp_path, sam):
    photo = p.Photo(save(tmp_path / "house.png", DOOR), mm_per_px=2100 / 300)
    photo.trace("door", DOOR)
    _, view = drawn(photo, scale=1 / 20)
    assert view.ratio == "1:20"
    top, bottom = view(photo.at(360, 200)), view(photo.at(360, 500))
    assert math.dist(top, bottom) == pytest.approx(105)


def test_each_part_is_a_section(photo):
    photo.trace("door", DOOR, title="Main door")
    photo.trace("leaf", DOOR)
    plot, _ = drawn(photo)
    sections = Program.read(plot.hpgl()).sections
    assert [(s.id, s.title) for s in sections] == [("door", "Main door"), ("leaf", "leaf")]
    assert "WARNING" not in plot.summary()


def test_the_summary_names_the_outlines_to_check(photo, sam):
    sam.score = 0.5
    photo.trace("door", DOOR)
    sam.score = 0.95
    photo.trace("knob", (380, 340, 480, 440))  # The door around it is as dark.
    summary = drawn(photo)[0].summary()
    assert "WARNING: SAM is unsure of the outline, 0.50 of 1, in door" in summary
    assert "pixels past its box in knob" in summary


def test_the_overlay_shows_the_plotted_lines_on_the_photo(tmp_path, photo):
    photo.trace("door", DOOR)
    plot, view = drawn(photo)
    plot.line(view(photo.at(310, 350)), view(photo.at(410, 350)))  # By hand.
    crop = (280, 180, 440, 520)
    path = tmp_path / "over.png"
    path.write_bytes(plot._overlays["photo"](plot.hpgl(), crop))
    image = Image.open(path)
    assert max(image.size) == p.VIEW_PX
    _, place = p._gridded(photo.image, crop)

    def inked(x, y):
        x, y = map(round, place(x, y))
        around = image.crop((x - 5, y - 5, x + 6, y + 6))
        return (255, 0, 212) in {color for _, color in around.getcolors()}

    assert inked(300, 400) and inked(420, 300) and inked(360, 500)  # Edges of the door.
    assert inked(360, 350)
    assert not inked(360, 420)
    path.write_bytes(plot._overlays["photo"](plot.hpgl(), (320, 300, 400, 400)))  # Inside the door.
    margin = Image.open(path).crop((0, 0, p.VIEW_PX, p.MARGIN_PX))
    assert (255, 0, 212) not in {color for _, color in margin.getcolors(9999)}


def test_draw_writes_the_overlay_next_to_the_other_previews(tmp_path, sam, monkeypatch, capsys):
    monkeypatch.setattr(
        cli, "sheet_previews", lambda *_, **__: (b"", b"")
    )  # It needs the preview extra.
    save(tmp_path / "house.png", DOOR)
    script = tmp_path / "door.py"
    script.write_text(
        "from pathlib import Path\n"
        "from x2cad import Plot\n"
        "from x2cad import photo as p\n"
        "house = p.Photo(Path(__file__).with_name('house.png'))\n"
        f"house.trace('door', {DOOR})\n"
        "plot = Plot(210, 297)\n"
        "house.draw(house.fit(plot))\n"
    )
    cli.main(["draw", str(script)])
    whole = (tmp_path / "door-photo.png").read_bytes()
    assert f"photo {tmp_path / 'door-photo.png'}" in capsys.readouterr().out
    cli.main(["draw", str(script), "--photo-crop", "300", "200", "400", "300"])
    assert (tmp_path / "door-photo.png").read_bytes() != whole
    script.write_text("from x2cad import Plot\nplot = Plot(9, 9)\nplot.line((1, 1), (8, 8))\n")
    with pytest.raises(SystemExit):
        cli.main(["draw", str(script), "--photo-crop", "0", "0", "9", "9"])
    assert "traces a photo" in capsys.readouterr().err


def test_photo_grid(tmp_path, capsys):
    source, target = save(tmp_path / "house.png", DOOR), tmp_path / "grid.png"
    cli.main(["photo-grid", str(source), "-o", str(target)])
    assert max(Image.open(target).size) == p.VIEW_PX
    cli.main(["photo-grid", str(source), "-o", str(target), "--crop", "300", "200", "301", "201"])
    assert Image.open(target).size == (p.VIEW_PX, p.VIEW_PX)
    for bad in ([str(source), "-o", str(source)], [str(tmp_path / "none.jpg"), "-o", str(target)]):
        with pytest.raises(SystemExit):
            cli.main(["photo-grid", *bad])
    assert "must be different" in capsys.readouterr().err


# ------------------------------------------------------------------------------ measuring

CAMERA = Camera(
    np.array([1000.0, 900, -5000]), np.array([0.03, -0.06, 0.01]), 1700, np.array([800, 500])
)
NEAR = (300, 200, 1300, 900)  # A panel in millimeters: left, bottom, right, top.
MARKS = {"a": (0, 0, 0), "b": (2000, 0, 0), "c": (0, 1200, 0), "d": (2000, 1200, 0)}
MARKS |= {"e": (200, 1500, 900), "f": (1800, 1500, 900)}


def seen(x, y, depth=0):
    return tuple(CAMERA.pixels(np.array([(x, y, depth)], float))[0])


def panel(box, depth=0):
    """The corners of a panel in pixels, and a box around them."""
    left, bottom, right, top = box
    corners = [
        seen(*at, depth) for at in ((left, bottom), (right, bottom), (right, top), (left, top))
    ]
    xs, ys = zip(*corners)
    return corners, (min(xs) - 5, min(ys) - 5, max(xs) + 5, max(ys) + 5)


@pytest.fixture
def scene(tmp_path, sam):
    """A calibrated photo of panels."""

    def take(*panels, marks=MARKS, exif=None):
        image = Image.new("RGB", (1600, 1000), "white")
        for box, depth in panels:
            ImageDraw.Draw(image).polygon(panel(box, depth)[0], fill="black")
        image.save(tmp_path / "scene.png", exif=exif)
        photo = p.Photo(tmp_path / "scene.png")
        photo.calibrate({name: (seen(*at), at) for name, at in marks.items()})
        return photo

    return take


@pytest.mark.parametrize("depth", [0, 400, 900])
def test_parts_have_their_real_size_at_any_depth(scene, depth):
    photo = scene((NEAR, depth))
    shape = photo.trace("panel", panel(NEAR, depth)[1], depth=depth)
    assert shape.bounds == pytest.approx(NEAR, abs=15)
    assert shape.area == pytest.approx(1000 * 700, rel=0.02)
    assert photo.at(*seen(700, 500, depth), depth) == pytest.approx((700, 500), abs=2)


def test_smooth_lines_keep_their_corners(scene):
    photo = scene((NEAR, 0))
    shape = photo.trace("panel", panel(NEAR)[1])
    corners = [(300, 200), (1300, 200), (1300, 900), (300, 900)]
    vertices = shapely.MultiPoint(shape.exterior.coords)
    assert max(vertices.distance(shapely.Point(at)) for at in corners) < 25
    assert shape.symmetric_difference(shapely.box(*NEAR)).area < 0.03 * shape.area


def test_a_smooth_circle_has_no_wobble():
    angles = np.linspace(0, 2 * np.pi, 400)
    wobble = 100 + 0.5 * np.sin(40 * angles)
    ring = np.column_stack([wobble * np.cos(angles), wobble * np.sin(angles)])
    ring[-1] = ring[0]
    smooth = shapely.Polygon(p._smooth(ring, 1))
    assert smooth.symmetric_difference(shapely.Point(0, 0).buffer(100)).area < 0.02 * smooth.area
    assert smooth.area == pytest.approx(smooth.convex_hull.area, rel=1e-3)


def test_the_summary_gives_the_camera_and_the_size_of_the_parts(scene):
    photo = scene((NEAR, 0))
    photo.trace("panel", panel(NEAR)[1])
    summary = drawn(photo, scale=1 / 20)[0].summary()
    assert "camera 5.0 m away; marks miss by 0 pixels at most" in summary
    (line,) = (line for line in summary.splitlines() if line.startswith("  panel"))
    width, _, height, _ = line.split()[-4:]
    assert (float(width), float(height)) == pytest.approx((1000, 700), abs=20)
    assert "WARNING" not in summary


def test_the_summary_names_a_mark_in_the_wrong_place(tmp_path, scene):
    photo = scene((NEAR, 0))
    marks = {name: (seen(*at), at) for name, at in MARKS.items()}
    x, y = marks["d"][0]
    photo.calibrate(marks | {"d": ((x + 60, y), MARKS["d"])})
    photo.trace("panel", panel(NEAR)[1])
    assert "WARNING: mark 'd' is" in drawn(photo)[0].summary()


@pytest.mark.parametrize("lens, zoom, warned", [(37, 1, False), (25, 1.5, False), (90, 1, True)])
def test_the_lens_in_the_data_of_the_photo_checks_the_marks(scene, lens, zoom, warned):
    exif = Image.Exif()
    exif[p.IFD.Exif] = {p.Base.FocalLengthIn35mmFilm: lens, p.Base.DigitalZoomRatio: zoom}
    photo = scene((NEAR, 0), exif=exif)
    photo.trace("panel", panel(NEAR)[1])
    assert ("but the data in the photo says 90 mm" in drawn(photo)[0].summary()) == warned


def test_marks_that_do_not_give_the_distance_are_a_warning(scene):
    photo = scene((NEAR, 0), marks={name: MARKS[name] for name in "abcd"})
    photo.trace("panel", panel(NEAR)[1])
    assert "do not tell how far away" in drawn(photo)[0].summary()


def test_a_car_has_its_length(scene):
    marks = {name: (seen(*at), at) for name, at in MARKS.items()}
    photo = scene((NEAR, 0))
    ends = seen(-600, 500, 300), seen(2600, 500, 300)
    at = photo.calibrate(marks, ends=ends, size=(3200, 1800, 1500))
    assert at["right"][0] - at["left"][0] == pytest.approx(3200)
    assert at["b"] == pytest.approx((2000, 0), abs=30)
    with pytest.raises(ConversionError, match="both ends and size"):
        photo.calibrate(marks, ends=ends)
    line = photo.line("belt", ends, depth="edge")
    assert line.bounds[2] - line.bounds[0] == pytest.approx(3200, abs=5)


def test_lines_by_hand_are_parts(scene):
    photo = scene((NEAR, 0))
    at = [seen(300, 200), seen(800, 900), seen(1300, 200)]
    line = photo.line("arch", at)
    assert line.geom_type == "LineString"
    assert max(line.distance(shapely.Point(x, y)) for x, y in ((300, 200), (800, 900))) < 1
    assert photo.line("flap", at, closed=True).geom_type == "Polygon"
    with pytest.raises(ConversionError, match="two distinct pixels"):
        photo.line("dot", at[:1])
    assert [s.id for s in Program.read(drawn(photo)[0].hpgl()).sections] == ["arch", "flap"]


def test_only_the_lines_in_the_box_to_keep_are_drawn(scene):
    photo = scene((NEAR, 0))
    _, box = panel(NEAR)
    left, top, right, bottom = box
    shape = photo.trace("top", box, keep=(left, top, right, (top + bottom) / 2))
    assert "Line" in shape.geom_type
    assert shape.bounds[1] > 500 and shape.bounds[3] == pytest.approx(900, abs=15)
    with pytest.raises(ConversionError, match="No line of 'middle'"):
        photo.trace("middle", box, keep=(left + 90, top + 90, left + 99, top + 99))


def test_an_edge_that_parts_share_is_drawn_once(scene):
    wall, door = (100, 100, 1900, 1100), (100, 100, 700, 800)
    photo = scene((wall, 0))
    photo.trace("wall", panel(wall)[1])
    corners, _ = panel(door)
    photo.line("door", [corner for corner in corners for _ in range(2)], closed=True)
    plot, _ = drawn(photo, scale=1 / 20)
    length = sum(
        math.dist(a, b) * 20
        for _, item in Program.read(plot.hpgl()).drawn()
        for a, b in zip(item.points, item.points[1:])
    )
    assert length == pytest.approx(2 * (1800 + 1000) + 600 + 700, rel=0.03)


def test_a_shared_edge_at_two_depths_is_a_warning(scene):
    photo = scene((NEAR, 0))
    marks = {name: (seen(*at), at) for name, at in MARKS.items()}
    ends = seen(-600, 500, 300), seen(2600, 500, 300)
    photo.calibrate(marks, ends=ends, size=(3200, 1800, 1500))
    hood = [seen(x, 900 - x / 20, 200) for x in (1600, 1900, 2200)]
    photo.line("hood", hood, depth="edge")
    photo.line("lamp", hood)
    assert "'lamp' and 'hood' share an edge on the photo" in drawn(photo)[0].summary()
    photo._parts.pop("lamp")
    photo.line("lamp", hood, depth="edge")
    assert "share an edge" not in drawn(photo)[0].summary()


def test_an_edge_stays_where_another_part_only_comes_near():
    wall = shapely.LineString([(0, 0), (1000, 0)])
    # On the wall at first, and then along it at a distance.
    trim = shapely.LineString([(0, 1), (300, 1), (310, 15), (1000, 15)])
    left, _, right, _ = p._once(wall, trim, 10).bounds
    assert left == pytest.approx(300, abs=25) and right == 1000
    assert p._once(wall, shapely.LineString([(0, 15), (1000, 15)]), 10).equals(wall)
    crossing = shapely.LineString([(500, -100), (500, 100)])
    assert p._once(wall, crossing, 10).equals(wall)


def test_the_overlay_puts_deep_parts_where_the_photo_has_them(tmp_path, scene):
    photo = scene((NEAR, 900))
    photo.trace("panel", panel(NEAR, 900)[1], depth=900)
    plot, _ = drawn(photo)
    crop = (0, 0, 1600, 1000)
    path = tmp_path / "over.png"
    path.write_bytes(plot._overlays["photo"](plot.hpgl(), crop))
    x, y = map(round, p._gridded(photo.image, crop)[1](*seen(800, 200, 900)))
    colors = Image.open(path).crop((x - 4, y - 4, x + 5, y + 5)).getcolors()
    assert (255, 0, 212) in {color for _, color in colors}


def test_depth_needs_a_calibrated_photo_and_calibrating_comes_first(photo):
    with pytest.raises(ConversionError, match="Call calibrate first"):
        photo.trace("door", DOOR, depth=100)
    photo.trace("leaf", DOOR)
    with pytest.raises(ConversionError, match="before you trace"):
        photo.calibrate({})


def test_the_center_of_a_part_is_a_pixel(photo, sam):
    assert photo.center(DOOR) == pytest.approx((360, 350), abs=1)
    sam.score = 0.5
    photo.center(DOOR)
    photo.trace("door", DOOR)
    assert "SAM is unsure of the outline, 0.50 of 1, in the center of" in drawn(photo)[0].summary()


# ------------------------------------------------------------------------------ the model


def test_drawing_again_does_not_need_the_model(tmp_path, monkeypatch):
    pytest.importorskip("joblib")
    calls = []

    def segment(image, box, points, labels, revision):
        calls.append(box)
        return np.where(image[::4, ::4, 0] < 128, 5.0, -5.0), 0.95

    monkeypatch.setattr(p, "CACHE", tmp_path / "cache")
    monkeypatch.setattr(p, "_segment", segment)
    p._sam.cache_clear()
    try:
        for _ in range(2):
            photo = p.Photo(save(tmp_path / "house.png", DOOR))
            photo.trace("door", DOOR)
        assert len(calls) == 1
        photo.trace("other", (290, 190, 430, 510))
        assert len(calls) == 2
    finally:
        p._sam.cache_clear()


def test_sam_finds_known_outlines(tmp_path, monkeypatch):
    monkeypatch.setattr(p, "CACHE", tmp_path / "cache")
    pytest.importorskip("torch")
    pytest.importorskip("transformers")
    from huggingface_hub import try_to_load_from_cache

    if not try_to_load_from_cache(p.MODEL, "model.safetensors", revision=p.REVISION):
        pytest.skip("SAM is not downloaded yet")
    door = shapely.Polygon([(620, 380), (850, 392), (842, 960), (628, 968)])
    window = shapely.Point(300, 400).buffer(70)
    large = Image.new("RGB", (6400, 4800), "#b9ad98")
    draw = ImageDraw.Draw(large)
    for shape, color in ((door, "#6b4a35"), (window, "#53687a")):
        draw.polygon([(4 * x, 4 * y) for x, y in shape.exterior.coords], fill=color)
    soft = large.resize((1600, 1200), Image.Resampling.LANCZOS)
    soft.filter(ImageFilter.GaussianBlur(1)).save(tmp_path / "house.png")
    photo = p.Photo(tmp_path / "house.png")
    for id, shape in (("door", door), ("window", window)):
        left, top, right, bottom = shape.bounds
        found = photo.trace(id, (left - 6, top - 5, right + 5, bottom + 6))
        true = shapely.transform(shape, lambda xy: np.column_stack(photo.at(*xy.T)))
        assert found.intersection(true).area / found.union(true).area > 0.97
    assert not any(part.problems for part in photo._parts.values())
    from x2cad.metrics import measure_caches

    with measure_caches() as counts:
        for i in range(2):
            corrected = photo.trace(
                f"revised-{i}",
                (left - 6, top - 5, right + 5, bottom + 6),
                include=[(300, 400)],
                refine=True,
                candidates=True,
            )
            assert corrected.intersection(true).area / corrected.union(true).area > 0.95
    assert counts["features_hits"] == 1
    assert counts["masks_hits"] == 1
