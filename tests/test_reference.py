"""Independent hp2xx and librsvg renders, required in the preview CI job."""

import os
import shutil
import subprocess
from xml.sax.saxutils import escape

import font_roboto
import pytest

from svg2hpgl import hpgl_to_svg, svg_to_hpgl
from svg2hpgl.preview import render_hpgl

pytestmark = [pytest.mark.preview, pytest.mark.reference]


def test_ticket_type_matches_independent_font_layout(fixtures, tmp_path):
    executable = shutil.which("rsvg-convert")
    if not executable:
        pytest.skip("rsvg-convert is required for the independent SVG test")
    Image = pytest.importorskip("PIL.Image")
    source = fixtures.parents[1] / "examples/ticket.svg"
    expected, actual = tmp_path / "source.png", tmp_path / "plot.png"
    # Explicit fontconfig selection prevents CoreText falling back to a system font.
    config = tmp_path / "fonts.conf"
    config.write_text(
        f"<fontconfig><dir>{escape(font_roboto.font_directory)}</dir>"
        f"<cachedir>{escape(str(tmp_path))}</cachedir></fontconfig>"
    )
    subprocess.run(
        [executable, "-d", "254", "-p", "254", "-b", "white", "-o", expected, source],
        env=dict(os.environ, FONTCONFIG_FILE=str(config), PANGOCAIRO_BACKEND="fc"),
        check=True,
    )
    plot = svg_to_hpgl(source.read_text())
    actual.write_bytes(render_hpgl(plot, dpi=254, page_size_mm=(90, 45)))
    masks = []
    for png in (expected, actual):
        with Image.open(png) as image:
            masks.append(image.convert("L").point(lambda k: 255 if k < 100 else 0))
    for area in [
        (210, 50, 500, 130),
        (70, 160, 287, 278),
        (370, 155, 650, 282),
        (80, 320, 350, 380),
    ]:
        before, after = (mask.crop(area).getbbox() for mask in masks)
        assert before and after
        assert after == pytest.approx(before, abs=2)


def test_original_compass_matches_converted_plot(fixtures, tmp_path):
    """Render the raw source without passing through our SVG preprocessing."""
    executable = shutil.which("rsvg-convert")
    if not executable:
        pytest.skip("rsvg-convert is required for the independent SVG test")
    Image = pytest.importorskip("PIL.Image")
    ImageChops = pytest.importorskip("PIL.ImageChops")
    ImageFilter = pytest.importorskip("PIL.ImageFilter")
    source = fixtures.parents[1] / "examples/compass.svg"
    expected, actual = tmp_path / "librsvg.png", tmp_path / "hpgl.png"
    subprocess.run(
        [executable, "-d", "254", "-p", "254", "-b", "white", "-o", expected, source],
        check=True,
    )
    plot = svg_to_hpgl(source.read_text())
    actual.write_bytes(render_hpgl(plot, dpi=254, page_size_mm=(80, 80)))
    masks = []
    for path in (expected, actual):
        with Image.open(path) as image:
            assert image.size == (800, 800)
            mask = image.convert("L").point(lambda value: 255 if value < 128 else 0)
            assert mask.getbbox() == (48, 48, 752, 752)
            masks.append(mask)
    before, after = masks
    for source_mask, target_mask in ((before, after), (after, before)):
        nearby = target_mask.filter(ImageFilter.MaxFilter(3))
        assert ImageChops.subtract(source_mask, nearby).getbbox() is None


def test_color_and_solid_fills_match_raw_svg(fixtures, tmp_path):
    executable = shutil.which("rsvg-convert")
    if not executable:
        pytest.skip("rsvg-convert is required for the independent SVG test")
    Image = pytest.importorskip("PIL.Image")
    ImageChops = pytest.importorskip("PIL.ImageChops")
    source = fixtures.parents[1] / "examples/record.svg"
    expected, actual = tmp_path / "source.png", tmp_path / "plot.png"
    subprocess.run(
        [executable, "-d", "254", "-p", "254", "-b", "white", "-o", expected, source], check=True
    )
    plot = svg_to_hpgl(source.read_text())
    actual.write_bytes(render_hpgl(plot, dpi=254, page_size_mm=(70, 46)))
    with Image.open(expected) as a, Image.open(actual) as b:
        assert a.size == b.size == (700, 460)
        assert b.getpixel((460, 230)) == (255, 255, 255)
        assert b.getpixel((580, 230)) == (32, 44, 67)
        delta = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
        for channel in delta.split():
            assert sum(channel.histogram()[32:]) < 0.01 * 700 * 460


def render_reference(data, page_mm, tmp_path, origin_mm=(0, 0)):
    executable = os.environ.get("HP2XX") or shutil.which("hp2xx")
    if not executable:
        pytest.skip("hp2xx is required for the independent reference test")
    Image = pytest.importorskip("PIL.Image")
    tmp_path.mkdir(exist_ok=True)
    source, target = tmp_path / "plot.hgl", tmp_path / "reference.pbm"
    source.write_bytes(data)
    result = subprocess.run(
        [
            executable,
            "-m",
            "pbm",
            "-t",
            "-d",
            "254",
            "-p",
            "4",
            "-x",
            str(origin_mm[0] * 40),
            "-X",
            str((origin_mm[0] + page_mm[0]) * 40),
            "-y",
            str(origin_mm[1] * 40),
            "-Y",
            str((origin_mm[1] + page_mm[1]) * 40),
            "-f",
            target.name,
            source.name,
        ],
        cwd=tmp_path,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")
    image = Image.open(target).convert("RGB")
    # hp2xx adds pen padding and pads PBM rows to byte boundaries.
    for mm, pixels in zip(page_mm, image.size, strict=True):
        assert mm * 10 <= pixels <= mm * 10 + 16
    return image


@pytest.mark.parametrize(
    "commands, origin",
    [
        (b"IP80,40,720,360;SC0,16,0,8;PU1,1;PD15,1,15,7,1,7,1,1;", (0, 0)),
        (b"IP80,40,720,360;SC0,16,0,8;IW2,1,14,7;PU0,2;PD16,2,16,6,0,6;", (0, 0)),
        (b"IW80,40,320,240;PU0,80;PD400,80,400,200,0,200;", (0, 0)),
        (b"IP0,0,800,400;SC0,10,0,10,1;PU1,1;PD9,1,9,9;", (0, 0)),
        (b"SC0,40,0,40,2;PU2,2;PD18,2,18,8;", (0, 0)),
        # hp2xx rotates about (0, 0). The page frame supplies the corner offset.
        (b"RO90;PU40,80;PD280,80,280,560;", (-20, 0)),
        (b"RO180;PU40,80;PD280,80,280,360;", (-20, -10)),
        (b"RO270;PU40,80;PD280,80,280,560;", (0, -10)),
    ],
)
def test_hp2xx_configuration_survives_svg_round_trip(tmp_path, commands, origin):
    ImageChops = pytest.importorskip("PIL.ImageChops")
    page = (20, 10)
    source = b"IN;SP1;" + commands + b"PU;SP0;"
    flattened = svg_to_hpgl(hpgl_to_svg(source, page_size_mm=page))
    before = render_reference(source, page, tmp_path / "source", origin)
    after = render_reference(flattened, page, tmp_path / "roundtrip")
    assert ImageChops.invert(before).getbbox()
    assert before.size == after.size
    assert ImageChops.difference(before, after).getbbox() is None


def test_hp2xx_renders_export_at_true_size(fixtures, tmp_path):
    data = svg_to_hpgl((fixtures / "line.svg").read_text())
    image = render_reference(data, (20, 10), tmp_path)
    ImageChops = pytest.importorskip("PIL.ImageChops")
    x0, y0, x1, y1 = ImageChops.invert(image).getbbox()
    assert abs((x1 - x0) - 160) <= 6
    assert abs((y1 - y0) - 40) <= 8
    assert max(image.getpixel((100, 50))) < 128
    assert max(image.getpixel((60, 40))) < 128
    assert image.getpixel((100, 10)) == (255, 255, 255)


@pytest.mark.parametrize(
    "svg, hpgl, page, ink_size",
    [
        ("vpype-peaks.svg", "vpype-peaks.hpgl", (297, 210), (234, 130)),
        ("cairo-boat.svg", "chiplotle-boat.hgl", (80, 50), (68, 41)),
    ],
)
def test_hp2xx_matches_independent_plot_files(fixtures, tmp_path, svg, hpgl, page, ink_size):
    ImageChops = pytest.importorskip("PIL.ImageChops")
    exports = fixtures / "exports"
    original = render_reference((exports / hpgl).read_bytes(), page, tmp_path / "external")
    converted = render_reference(
        svg_to_hpgl((exports / svg).read_text()), page, tmp_path / "converted"
    )
    x0, y0, x1, y1 = ImageChops.invert(original).getbbox()
    assert abs((x1 - x0) - ink_size[0] * 10) <= 6
    assert abs((y1 - y0) - ink_size[1] * 10) <= 8
    assert original.size == converted.size
    assert ImageChops.difference(original, converted).getbbox() is None


def test_hp2xx_reads_flattened_camera_at_true_size(fixtures, tmp_path):
    source = fixtures.parents[1] / "examples/camera.svg"
    image = render_reference(svg_to_hpgl(source.read_text()), (90, 60), tmp_path)
    ImageChops = pytest.importorskip("PIL.ImageChops")
    x0, y0, x1, y1 = ImageChops.invert(image).getbbox()
    # Measure centerline spans by removing the actual footprint of the pen
    # on the vertical and horizontal sections of the body.
    pen_width = sum(image.getpixel((x, 340))[0] == 0 for x in range(60, 90))
    pen_height = sum(image.getpixel((450, y))[0] == 0 for y in range(40, 70))
    assert abs((x1 - x0 - pen_width) - 760) <= 1
    assert abs((y1 - y0 - pen_height) - 490) <= 1
    # Three lens rings, an arc reflection and the peak of the quadratic trace.
    for x, y in [(280, 340), (320, 340), (390, 340), (450, 240), (665, 325)]:
        assert image.crop((x - 5, y - 5, x + 6, y + 6)).getextrema()[0][0] == 0
    assert image.getpixel((450, 340)) == (255, 255, 255)
