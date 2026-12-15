"""Independent hp2xx and librsvg renders, required in the preview CI job."""

import os
import shutil
import subprocess

import pytest

from svg2hpgl import svg_to_hpgl
from svg2hpgl.preview import render_hpgl

pytestmark = [pytest.mark.preview, pytest.mark.reference]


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


def render_reference(data, page_mm, tmp_path):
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
            "0",
            "-X",
            str(page_mm[0] * 40),
            "-y",
            "0",
            "-Y",
            str(page_mm[1] * 40),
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
