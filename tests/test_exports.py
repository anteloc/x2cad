"""Unedited outputs of external writers. See tools/generate_exports.py."""

from itertools import groupby
from xml.etree import ElementTree as ET

import pytest

from svg2hpgl import UnsupportedFeatureError, hpgl_to_svg, svg_to_hpgl
from svg2hpgl.hpgl import read_hpgl


@pytest.mark.parametrize(
    "svg, hpgl, page, count, first, last",
    [
        ("vpype-peaks.svg", "vpype-peaks.hpgl", (297, 210), 10, (25, 67), (193, 37)),
        ("cairo-boat.svg", "chiplotle-boat.hgl", (80, 50), 9, (18, 17), (47, 4)),
    ],
)
def test_export_pairs_agree_on_every_plotted_stroke(fixtures, svg, hpgl, page, count, first, last):
    exports = fixtures / "exports"
    plotted = svg_to_hpgl((exports / svg).read_text())
    source = (exports / hpgl).read_bytes()
    strokes = read_hpgl(plotted).strokes
    expected = read_hpgl(source).strokes
    assert len(strokes) == len(expected) == count
    assert strokes[0][0] == first
    assert strokes[-1][-1] == last
    for actual, reference in zip(strokes, expected, strict=True):
        # Chiplotle repeats the starting point after lowering the pen.
        assert actual == tuple(point for point, _ in groupby(reference))

    reconstructed = hpgl_to_svg(source, page_size_mm=page)
    root = ET.fromstring(reconstructed)
    assert (root.get("width"), root.get("height")) == (f"{page[0]}mm", f"{page[1]}mm")
    assert len(root) == count
    assert read_hpgl(svg_to_hpgl(reconstructed)).strokes == expected


def test_vpype_profile_and_empty_definitions_are_harmless(fixtures):
    svg = (fixtures / "exports/vpype-peaks.svg").read_text()
    assert svg_to_hpgl(svg).startswith(b"IN;SP1;PA;PU1000,2680;PD3600,5920,5240,4040,6760,6680,")
    with pytest.raises(UnsupportedFeatureError):
        svg_to_hpgl(svg.replace("<defs/>", "<defs><style>line{display:none}</style></defs>"))


def test_vpype_relative_moves_and_parking_position(fixtures):
    hpgl = (fixtures / "exports/vpype-peaks.hpgl").read_bytes()
    root = ET.fromstring(hpgl_to_svg(hpgl, page_size_mm=(297, 210)))
    assert root[0].get("d") == "M 25 143 L 90 62 L 131 109 L 169 43 L 248 143 Z"
    assert root[-1].get("d") == "M 125 173 L 193 173"
    fitted = ET.fromstring(hpgl_to_svg(hpgl))
    assert fitted.get("width") == "234.35mm"
    assert fitted.get("height") == "130.35mm"


def test_unsupported_exports_identify_the_feature(fixtures):
    exports = fixtures / "exports"
    with pytest.raises(UnsupportedFeatureError, match="Curved path"):
        svg_to_hpgl((exports / "cairo-curve.svg").read_text())
    with pytest.raises(UnsupportedFeatureError, match="command PS"):
        hpgl_to_svg((exports / "vpype-hp7475a.hpgl").read_bytes())
