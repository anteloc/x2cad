"""Independent GNU hp2xx reference, required in the preview CI job."""

import os
import shutil
import subprocess

import pytest

from svg2hpgl import svg_to_hpgl

pytestmark = [pytest.mark.preview, pytest.mark.reference]


def test_hp2xx_renders_export_at_true_size(fixtures, tmp_path):
    executable = os.environ.get("HP2XX") or shutil.which("hp2xx")
    if not executable:
        pytest.skip("hp2xx is required for the independent reference test")
    Image = pytest.importorskip("PIL.Image")
    data = svg_to_hpgl((fixtures / "line.svg").read_text())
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
            "800",
            "-y",
            "0",
            "-Y",
            "400",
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
    assert 200 <= image.width <= 216
    assert 100 <= image.height <= 116
    ImageChops = pytest.importorskip("PIL.ImageChops")
    x0, y0, x1, y1 = ImageChops.invert(image).getbbox()
    assert abs((x1 - x0) - 160) <= 6
    assert abs((y1 - y0) - 40) <= 8
    assert max(image.getpixel((100, 50))) < 128
    assert max(image.getpixel((60, 40))) < 128
    assert image.getpixel((100, 10)) == (255, 255, 255)
