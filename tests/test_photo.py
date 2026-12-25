import math

import pytest

np = pytest.importorskip("numpy")
shapely = pytest.importorskip("shapely")
pytest.importorskip("contourpy")
Image = pytest.importorskip("PIL.Image")

from PIL import ImageDraw, ImageFilter

from x2cad import ConversionError, Plot, cli
from x2cad import photo as p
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
    path.write_bytes(plot._overlay(plot.hpgl(), crop))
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
    path.write_bytes(plot._overlay(plot.hpgl(), (320, 300, 400, 400)))  # Inside the door.
    margin = Image.open(path).crop((0, 0, p.VIEW_PX, p.MARGIN_PX))
    assert (255, 0, 212) not in {color for _, color in margin.getcolors(9999)}


def test_draw_writes_the_overlay_next_to_the_other_previews(tmp_path, sam, monkeypatch, capsys):
    monkeypatch.setattr(cli, "render_hpgl", lambda *_, **__: b"")  # It needs the preview extra.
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


# ------------------------------------------------------------------------------ the model


def test_sam_finds_known_outlines(tmp_path):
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
