import subprocess
import sys

import pytest
from conftest import run


def test_cli_both_directions(fixtures, tmp_path):
    hpgl = tmp_path / "line.hgl"
    svg = tmp_path / "line.svg"
    assert run("to-hpgl", fixtures / "line.svg", "-o", hpgl).returncode == 0
    result = run("to-svg", hpgl, "-o", svg, "--page-size-mm", 20, 10)
    assert result.returncode == 0, result.stderr
    assert 'width="20mm"' in svg.read_text()


def test_cli_accepts_a_viewbox_without_explicit_dimensions(tmp_path):
    source, target = tmp_path / "drawing.svg", tmp_path / "drawing.hgl"
    source.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 900">'
        '<path d="M0 0L900 900" fill="none" stroke="black"/></svg>'
    )
    result = run("to-hpgl", source, "-o", target)
    assert result.returncode == 0, result.stderr
    # 900 CSS pixels at 96 per inch span 9,525 plotter units.
    assert b"PU0,9525;PD9525,0;" in target.read_bytes()


def test_rotated_plot_requires_page_and_preserves_its_margins(fixtures, tmp_path):
    source = fixtures / "drawings/alpine-lake.hgl"
    target = tmp_path / "lake.svg"
    missing = run("to-svg", source, "-o", target)
    assert missing.returncode == 1
    assert "--page-size-mm" in missing.stderr
    assert not target.exists()
    result = run("to-svg", source, "-o", target, "--page-size-mm", 100, 60)
    assert result.returncode == 0, result.stderr
    svg = target.read_text()
    assert 'width="100mm" height="60mm"' in svg
    assert 'd="M 94 54 L 94 6 L 6 6 L 6 54 Z"' in svg


def test_cli_failure_preserves_existing_output(tmp_path):
    source, target = tmp_path / "invalid.svg", tmp_path / "output.hgl"
    source.write_text("<invalid/>")
    target.write_bytes(b"existing contents")
    result = run("to-hpgl", source, "-o", target)
    assert result.returncode == 1
    assert "SVG" in result.stderr
    assert "Traceback" not in result.stderr
    assert target.read_bytes() == b"existing contents"


def test_cli_filesystem_and_usage_errors(fixtures, tmp_path):
    assert run("to-hpgl", tmp_path / "missing.svg", "-o", tmp_path / "x.hgl").returncode == 1
    assert run("to-hpgl").returncode == 2
    assert (
        run("to-hpgl", fixtures / "line.svg", "-o", tmp_path / "missing" / "x.hgl").returncode == 1
    )


def test_cli_hatch_option(fixtures, tmp_path):
    source = fixtures / "drawings/record.svg"
    target = tmp_path / "hatched.hgl"
    result = run("to-hpgl", source, "-o", target, "--hatch-spacing-mm", 0.3)
    assert result.returncode == 0, result.stderr
    data = target.read_bytes()
    assert data.count(b"PD") > 100 and b"FP" not in data


@pytest.mark.preview
def test_preview_commands(fixtures, tmp_path):
    pytest.importorskip("PIL")
    for suffix in ("svg", "hgl"):
        result = run(
            "render", fixtures / f"line.{suffix}", "-o", tmp_path / f"{suffix}.png", "--dpi", 96
        )
        assert result.returncode == 0, result.stderr
        assert (tmp_path / f"{suffix}.png").read_bytes().startswith(b"\x89PNG")
    result = run(
        "compare",
        fixtures / "line.svg",
        fixtures / "line.hgl",
        "--output-dir",
        tmp_path / "compare",
    )
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "compare" / "report.json").exists()


def test_core_does_not_import_optional_packages(fixtures):
    code = """
import sys
class Block:
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {
            'PIL', 'cairosvg', 'ezdxf', 'pymupdf', 'build123d', 'OCP', 'numpy', 'shapely',
            'contourpy', 'torch', 'transformers'
        }:
            raise ImportError('Optional dependency intentionally unavailable')
sys.meta_path.insert(0, Block())
from x2cad import svg_to_hpgl, render_svg, PreviewError, drafting, sections, dxf_to_hpgl, ConversionError
try:
    dxf_to_hpgl(b"")
except ConversionError as exc:
    assert "x2cad[dxf]" in str(exc)
else:
    raise AssertionError('Missing DXF dependencies were not reported')
try:
    import x2cad.cad
except ImportError as exc:
    assert 'cad extra' in str(exc)
else:
    raise AssertionError('x2cad.cad imported without build123d')
try:
    import x2cad.photo
except ImportError as exc:
    assert 'photo extra' in str(exc)
else:
    raise AssertionError('x2cad.photo imported without its extra')
svg = open(sys.argv[1]).read()
assert svg_to_hpgl(svg).startswith(b'IN;')
try:
    render_svg(svg)
except PreviewError as exc:
    assert 'preview' in str(exc)
else:
    raise AssertionError('Missing preview dependencies were not reported')
"""
    result = subprocess.run(
        [sys.executable, "-c", code, str(fixtures / "line.svg")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
