from xml.etree import ElementTree as ET

import pytest
from conftest import svg_document

from svg2hpgl import ConversionError, hpgl_to_svg, svg_to_hpgl
from svg2hpgl.hpgl import read_hpgl


@pytest.mark.parametrize("rule,command", [("evenodd", b"FP0;"), ("nonzero", b"FP1;")])
def test_compound_fill_precedes_open_strokes(rule, command):
    svg = svg_document(f'<path fill="red" fill-rule="{rule}" d="M1 1H9V9H1 M3 3H7V7H3Z"/>')
    data = svg_to_hpgl(svg)
    assert data.count(b"PM0;") == data.count(b"PM1;") == data.count(b"PM2;") == 1
    assert command in data
    paths = ET.fromstring(hpgl_to_svg(data, page_size_mm=(20, 10)))
    assert len(paths) == 3
    assert paths[0].get("fill") == "#ff0000"
    assert paths[0].get("fill-rule") == rule
    assert paths[0].get("d").count("Z") == 2
    assert paths[1].get("d") == "M 1 1 L 9 1 L 9 9 L 1 9"
    assert paths[2].get("d").endswith("Z")


def test_solid_rectangle_retains_pen_location_and_buffer():
    data = b"SP2;PU40,80;RR160,120;SP1;EP;PR;PD40,0;"
    paths = ET.fromstring(hpgl_to_svg(data, page_size_mm=(20, 10)))
    assert [p.get("fill") for p in paths] == ["#ff0000", "none", "none"]
    assert paths[0].get("d") == paths[1].get("d")
    assert paths[-1].get("d") == "M 1 8 L 2 8"


def test_solid_area_intersects_window_even_if_all_vertices_are_outside():
    data = b"SP1;SC0,40,0,40,2;IW2,2,7,5;PU0,0;RA10,10;"
    root = ET.fromstring(hpgl_to_svg(data))
    assert (root.get("width"), root.get("height")) == ("5mm", "3mm")
    assert root[0].get("fill") == "black"


def test_hatch_strokes_skip_holes_and_have_explicit_spacing():
    svg = svg_document(
        '<path stroke="none" fill="black" fill-rule="evenodd" d="M1 1H9V9H1Z M3 3H7V7H3Z"/>'
    )
    plot = svg_to_hpgl(svg, hatch_spacing_mm=1)
    assert b"FP" not in plot
    strokes = read_hpgl(plot).strokes
    assert sorted(sorted((a[0], b[0])) for a, b in strokes if a[1] == b[1] == 5) == [[1, 3], [7, 9]]
    with pytest.raises(ConversionError, match="spacing"):
        svg_to_hpgl(svg, hatch_spacing_mm=0)


def test_native_cross_hatch_spacing_is_measured_in_current_units():
    plot = b"SP1;SC0,40,0,40,2;FT4,2,0;PU1,1;RA9,9;"
    lines = read_hpgl(plot).strokes
    assert sorted(a[0] for a, b in lines if a[0] == b[0]) == [2, 4, 6, 8]
    assert sorted(a[1] for a, b in lines if a[1] == b[1]) == [2, 4, 6, 8]


def test_wedge_outlines_and_polygon_circles():
    assert read_hpgl(b"SP1;PU160,160;EW80,0,90,90;").strokes == [((4, 4), (6, 4), (4, 6), (4, 4))]
    root = ET.fromstring(hpgl_to_svg(b"SP1;PU160,160;WG80,0,360,90;PM0;CI40,90;PM2;FP;"))
    assert len(root) == 2 and root.get("width") == "4mm"
    assert [path.get("d").count("L") for path in root] == [3, 3]


def test_relative_fill_and_stroke_have_separate_colors():
    root = ET.fromstring(hpgl_to_svg(b"SP2;PU40,40;RR120,160;SP5;EP;"))
    assert (root[0].get("fill"), root[1].get("stroke")) == ("#ff0000", "#0000ff")


def test_stored_polygon_rotates_with_the_coordinate_system():
    data = b"SP1;PU40,40;PM0;PD200,40,200,120,40,120;PM2;RO90;FP;"
    root = ET.fromstring(hpgl_to_svg(data, page_size_mm=(20, 10)))
    assert root[0].get("d") == "M 19 9 L 19 5 L 17 5 L 17 9 Z"


def test_hatch_spacing_survives_scale_reset():
    plot = b"SP1;SC0,40,0,40,2;FT3,2,0;SC;PU40,40;RA360,360;"
    assert sorted(a[1] for a, b in read_hpgl(plot).strokes) == [2, 4, 6, 8]


def test_polygon_stores_pen_up_edges_but_only_outlines_pen_down_lines():
    plot = b"SP1;PU40,40;PM0;PD200,40;PU200,200;PD40,200,40,40;PM2;FP;EP;"
    root = ET.fromstring(hpgl_to_svg(plot, page_size_mm=(10, 10)))
    assert len(root) == 3
    assert root[0].get("fill") == "black"
    assert root[1].get("d") == "M 1 9 L 5 9"
    assert root[2].get("d") == "M 5 5 L 1 5 L 1 9"


@pytest.mark.parametrize(
    "body", [b"PM1", b"PM0;FP", b"PM0;PD40,80", b"PM0;SC", b"FT10", b"RR1", b"PM3", b"FP2"]
)
def test_invalid_polygon_programs_fail(body):
    with pytest.raises(ConversionError):
        hpgl_to_svg(b"SP1;PD40,40;PU;" + body + b";")
