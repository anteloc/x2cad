from xml.etree import ElementTree as ET

import pytest
from conftest import svg_document

from svg2hpgl import ConversionError, hpgl_to_svg, svg_to_hpgl


def paths(data):
    return ET.fromstring(hpgl_to_svg(data, page_size_mm=(20, 10)))


def test_rgb_palette_and_pen_specific_widths_survive_round_trip():
    data = b"IN;NP8;PC5,10,90,200;PW1,5;SP5;PU40,80;PD80,80;SP2;PD120,80;SP5;PD160,80;"
    root = paths(data)
    assert [p.get("stroke") for p in root] == ["#0a5ac8", "#ff0000", "#0a5ac8"]
    assert [p.get("stroke-width") for p in root] == ["1", "0.35", "1"]
    assert [p.get("data-hpgl-pen") for p in root] == ["5", "2", "5"]
    assert root[1].get("d") == "M 2 8 L 3 8"
    again = svg_to_hpgl(ET.tostring(root, encoding="unicode"))
    assert b"PC5,10,90,200;" in again
    assert [p.attrib for p in paths(again)] == [p.attrib for p in root]


def test_svg_allocates_colors_once_and_scales_widths_in_mm():
    plot = svg_to_hpgl(
        svg_document("""
        <g transform="scale(2)" color="#1e90ff" stroke="currentColor">
          <line x2="2" stroke-width=".4"/>
          <line y1="1" x2="3" y2="1" stroke="red"/>
          <line y1="2" x2="4" y2="2" style="stroke: rgb(30,144,255)"/>
        </g>""")
    )
    assert plot.count(b"PC2,30,144,255;") == 1
    assert plot.count(b"SP2;") == 2
    assert b"PW0.8,2;" in plot
    assert [p.get("stroke-width") for p in paths(plot)] == ["0.8", "0.7", "0.7"]


def test_width_change_while_drawing_and_width_unit_resets():
    data = (
        b"SP1;IP0,0,120,160;WU1;PW10;PU40,40;PD80,40;DF;PD120,40;"
        b"IP0,0,240,320;PD160,40;WU0;PD200,40;PW2;IN;PD240,40;"
    )
    root = paths(data)
    assert [p.get("stroke-width") for p in root] == ["0.5", "1", "0.35", "0.35"]
    assert root[0].get("d") == "M 1 9 L 2 9 L 3 9"


def test_preview_and_svg_fit_use_each_strokes_own_width():
    data = b"SP1;PW2;PU40,40;PD80,40;PU;PW1;PU360,40;PD400,40;"
    root = ET.fromstring(hpgl_to_svg(data))
    assert (root.get("width"), root.get("height")) == ("10.5mm", "2mm")


@pytest.mark.parametrize("cmd", [b"SP256", b"SP1.5", b"NP3", b"PC1,10,260,5", b"PW-1", b"WU2"])
def test_invalid_pens(cmd):
    with pytest.raises(ConversionError, match=cmd[:2].decode()):
        hpgl_to_svg(b"SP1;" + cmd + b";PD40,40;")


def test_relative_pen_requires_diagonal():
    with pytest.raises(ConversionError, match="page-size-mm"):
        hpgl_to_svg(b"SP1;WU1;PD40,40;")
