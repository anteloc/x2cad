"""Images have the size asked for, and readable lines, whatever the size of the drawing."""

from io import BytesIO, StringIO

import pytest

from x2cad import ConversionError, dxf_to_img, hpgl_to_img, render_hpgl, svg_to_img
from x2cad.cli import main

pytestmark = pytest.mark.preview
ezdxf = pytest.importorskip("ezdxf")
Image = pytest.importorskip("PIL.Image")
ImageChops = pytest.importorskip("PIL.ImageChops")

METERS, MILLIMETERS, UNITLESS = 6, 4, 0


def read(png):
    return Image.open(BytesIO(png))


def plan(units=METERS, size=1):
    """A 12 x 8 room with a round table."""
    doc = ezdxf.new("R2010", units=units)
    model = doc.modelspace()
    walls = [(0, 0), (12 * size, 0), (12 * size, 8 * size), (0, 8 * size)]
    model.add_lwpolyline(walls, close=True, dxfattribs={"lineweight": 50})
    model.add_circle((6 * size, 4 * size), size, dxfattribs={"lineweight": 25})
    stream = StringIO()
    doc.write(stream)
    return stream.getvalue().encode()


def wall_svg(width="12000mm", height="8000mm", viewbox="0 0 12000 8000"):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="{viewbox}"><g transform="scale(10)">'
        '<path d="M0 400H1200" stroke="black" stroke-width="0.05"/></g></svg>'
    )


# The same 12 m wall, far beyond the 64 million pixels that 300 DPI would need.
WALL_HPGL = b"IN;SP1;PU0,0;PD480000,0,480000,320000,0,320000,0,0;PU0,160000;PD480000,160000;PU;"


@pytest.mark.parametrize(
    "image",
    [
        lambda: dxf_to_img(plan()),
        lambda: dxf_to_img(plan(UNITLESS)),
        lambda: hpgl_to_img(WALL_HPGL),
        lambda: svg_to_img(wall_svg()),
        lambda: svg_to_img('<svg viewBox="0 0 24 16"><path d="M0 0H24V16H0Z"/></svg>'),
    ],
    ids=["dxf-meters", "dxf-unitless", "hpgl", "svg", "svg-icon-without-size"],
)
def test_an_image_is_3000_pixels_long_for_any_drawing(image):
    size = read(image()).size
    assert size[0] == 3000
    assert size[1] == pytest.approx(2000, abs=5)  # Line widths reach past the walls.


def test_units_do_not_change_an_image_sized_in_pixels():
    meters = read(dxf_to_img(plan(), width_px=1200))
    for same in (plan(MILLIMETERS, 1000), plan(UNITLESS)):
        difference = ImageChops.difference(meters, read(dxf_to_img(same, width_px=1200)))
        assert max(high for _, high in difference.getextrema()) < 64


def test_width_and_height_in_pixels():
    data = b"SP1;PU0,0;EA4000,2000;"  # 100 x 50 mm, plus the pen width.
    page = {"page_size_mm": (100, 50)}
    assert read(hpgl_to_img(data, width_px=640, **page)).size == (640, 320)
    assert read(hpgl_to_img(data, height_px=640, **page)).size == (1280, 640)
    exact = read(hpgl_to_img(data, width_px=400, height_px=400, **page))
    assert exact.size == (400, 400)
    # The drawing is 200 pixels high, with 100 white pixels above and below.
    ink = ImageChops.invert(exact.convert("L")).getbbox()
    assert ink == (0, 100, 400, 300)


def test_scale_sets_the_size_of_the_print():
    image = read(hpgl_to_img(WALL_HPGL, page_size_mm=(12000, 8000), scale=1 / 50, dpi=127))
    assert image.size == (1200, 800)  # 240 x 160 mm at 5 pixels per mm.
    assert image.info["dpi"] == pytest.approx((127, 127), abs=0.1)
    true_size = read(svg_to_img(wall_svg("60mm", "40mm"), dpi=254))
    assert true_size.size == (600, 400)


def test_thin_lines_of_huge_drawings_do_not_fade():
    page = (12000, 8000)
    faded = read(render_hpgl(WALL_HPGL, dpi=5, page_size_mm=page)).convert("L")
    assert min(faded.getpixel((1200, y)) for y in range(780, 795)) > 200
    for png in (hpgl_to_img(WALL_HPGL, page_size_mm=page), svg_to_img(wall_svg())):
        image = read(png).convert("L")
        assert min(image.getpixel((1500, y)) for y in range(990, 1010)) < 100


def test_cad_line_widths_are_sheet_sizes_at_any_scale():
    def wall_px(**size):
        image = read(dxf_to_img(plan(), **size)).convert("L")
        return next(x for x in range(image.width) if image.getpixel((x, image.height // 4)) > 127)

    # A 0.5 mm lineweight is 5 pixels at 254 DPI.
    assert wall_px(scale=1 / 50, dpi=254) == wall_px(scale=1 / 100, dpi=254) == 5
    # In pixels, it keeps its proportion to the image.
    assert (wall_px(width_px=3000), wall_px(width_px=1500)) == (6, 3)


@pytest.mark.parametrize(
    "size, message",
    [
        ({"width_px": 0}, "positive"),
        ({"scale": float("nan")}, "positive"),
        ({"width_px": 100, "scale": 1}, "not both"),
        ({"width_px": 9000, "height_px": 9000}, "64 million"),
        ({"scale": 1}, "64 million"),
    ],
)
def test_invalid_sizes(size, message):
    with pytest.raises(ConversionError, match=message):
        hpgl_to_img(WALL_HPGL, **size)


def test_to_img_command(fixtures, tmp_path, capsys):
    source, target = tmp_path / "plan.dxf", tmp_path / "plan.png"
    source.write_bytes(plan(UNITLESS))
    main(["to-img", str(source), "-o", str(target), "--width-px", "800"])
    assert Image.open(target).width == 800
    scaled = ["--scale", "1:100", "--dxf-units", "m", "--page-size-mm", "12700", "8000"]
    main(["to-img", str(source), "-o", str(target), *scaled])
    assert Image.open(target).size == (1500, 945)
    for name in ("line.svg", "line.hgl"):
        main(["to-img", str(fixtures / name), "-o", str(target)])
        assert Image.open(target).width == 3000

    def fails(*args):
        with pytest.raises(SystemExit):
            main(["to-img", str(source), "-o", *map(str, args)])
        return capsys.readouterr().err

    assert "--dxf-units" in fails(target, "--scale", "1:100")
    assert ".png" in fails(tmp_path / "plan.jpg")
    assert "such as 1:50" in fails(target, "--scale", "1:0")
