"""Independent GNU hp2xx reference, required in the preview CI job."""

import os
import shutil
import subprocess

import pytest

from svg2hpgl import svg_to_hpgl

pytestmark = [pytest.mark.preview, pytest.mark.reference]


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
