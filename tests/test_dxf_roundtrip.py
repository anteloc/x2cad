"""Verify plotted geometry and rendered ink across the entire HPGL example set."""

import json
import warnings
from pathlib import Path

import pytest

from svg2hpgl import dxf_to_hpgl, hpgl_to_dxf
from svg2hpgl.geometry import UNITS_PER_MM, Frame, Trace
from svg2hpgl.hpgl import read_hpgl
from svg2hpgl.preview import _drawing_image, _dxf_player, _hpgl_player

pytestmark = pytest.mark.preview
ImageChops = pytest.importorskip("PIL.ImageChops")
EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
PLOTS = sorted(EXAMPLES.rglob("*.hgl", case_sensitive=False))
DPI = 254  # 10 pixels per mm


def compare_ink(reference, image, destination):
    # Take the strongest RGB difference at each pixel so colored strokes count too.
    r, g, b = ImageChops.difference(reference, image).split()
    delta = ImageChops.lighter(r, ImageChops.lighter(g, b))
    delta.save(destination, dpi=(DPI, DPI))
    histogram = delta.histogram()
    r, g, b = reference.split()
    ink = ImageChops.invert(ImageChops.darker(r, ImageChops.darker(g, b)))
    assert ink.getbbox(), "Blank reference"
    # Normalize by the amount of ink so white margins cannot dilute errors.
    error = sum(i * n for i, n in enumerate(histogram))
    total = sum(i * n for i, n in enumerate(ink.histogram()))
    return {
        "max_delta": delta.getextrema()[1],
        "relative_error": error / total,
        "fraction_over_16": sum(histogram[17:]) / (image.width * image.height),
    }


def strokes(data, page=None):
    # Pen dots and fills (including glyph outlines) become DXF hatches.
    for item in read_hpgl(data, page).items:
        if isinstance(item, Trace) and len(set(item.points)) > 1:
            yield item


def check_strokes(original, returned, page):
    count = vertices = 0
    max_delta = 0.0
    for a, b in zip(strokes(original, page), strokes(returned), strict=True):
        assert (a.pen.index, a.pen.rgb) == (b.pen.index, b.pen.rgb)
        # The arrow in labels.hgl uses a non-standard DXF lineweight.
        assert b.pen.width == (0.8 if a.pen.width == 0.85 else a.pen.width)
        count += 1
        for (x, y), (u, v) in zip(a.points, b.points, strict=True):
            vertices += 1
            max_delta = max(max_delta, abs(x - u), abs(y - v))
    assert max_delta <= 0.5 / UNITS_PER_MM + 1e-10
    return {"strokes": count, "vertices": vertices, "max_vertex_delta_mm": max_delta}


def edges(ink):
    return ink.x, ink.y, ink.x + ink.width, ink.y + ink.height


@pytest.mark.parametrize("source", PLOTS, ids=lambda p: str(p.relative_to(EXAMPLES)))
def test_dxf_roundtrip(source, tmp_path):
    size = (100, 60) if source.name == "alpine-lake.hgl" else None
    page = Frame.page(size) if size else None
    original = source.read_bytes()
    cad = tmp_path / "drawing.dxf"
    plot = tmp_path / "returned.hgl"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", UserWarning)
        cad.write_bytes(hpgl_to_dxf(original, page_size_mm=size))
    plot.write_bytes(dxf_to_hpgl(cad.read_bytes()))
    returned = plot.read_bytes()

    before, ink = _hpgl_player(original, page)
    # Keep one physical origin for all three renders, with room for mitered corners.
    frame = page or Frame(ink.x - 2, ink.y - 2, ink.width + 4, ink.height + 4)
    reference = _drawing_image(before, frame, DPI)
    reference.save(tmp_path / "original.png", dpi=(DPI, DPI))
    report = {
        "source": str(source.relative_to(EXAMPLES)),
        "dpi": DPI,
        "frame_mm": vars(frame),
        "pixel_size": reference.size,
        "warnings": [str(w.message) for w in caught if issubclass(w.category, UserWarning)],
    }
    for name, drawing in [
        ("dxf", _dxf_player(cad.read_bytes(), None)[0]),
        ("returned", _hpgl_player(returned)[0]),
    ]:
        image = _drawing_image(drawing, frame, DPI)
        image.save(tmp_path / f"{name}.png", dpi=(DPI, DPI))
        report[name] = compare_ink(reference, image, tmp_path / f"{name}-difference.png")
        # Check unclipped extents too. Additional ink can lie outside the source frame.
        assert edges(drawing.ink_frame()) == pytest.approx(edges(ink), abs=0.02), name
    report.update(check_strokes(original, returned, page))
    (tmp_path / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    for stage in ("dxf", "returned"):
        assert report[stage]["max_delta"] < 128, stage
        assert report[stage]["relative_error"] < 0.02, stage

    expected = []
    if source.name == "labels.hgl":
        expected = ["Rounded DXF lineweights (mm): 0.85 → 0.8"]
    assert report["warnings"] == expected
