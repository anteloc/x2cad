from xml.etree import ElementTree as ET

import pytest
from conftest import svg_document

from svg2hpgl import ConversionError, UnsupportedFeatureError, hpgl_to_svg, svg_to_hpgl
from svg2hpgl.hpgl import commands, read_hpgl
from svg2hpgl.svg import read_svg


def test_unicode_svg_text_anchors_and_outlines():
    body = '<text fill="navy" stroke="none" x="10" y="6" font-size="4" text-anchor="middle">Café</text>'
    svg = svg_document(body)
    plot = svg_to_hpgl(svg)
    assert b"PM0;" in plot and b"FP1;" in plot
    bounds = read_hpgl(plot).ink_frame()
    assert bounds.x + bounds.width / 2 == pytest.approx(10, abs=0.15)
    assert bounds.y == pytest.approx(4, abs=0.1)
    assert bounds.height > 2.9
    root = ET.fromstring(hpgl_to_svg(plot, page_size_mm=(20, 10)))
    assert all(p.get("fill") == "#000080" for p in root)


def test_tspan_paint_and_position_with_transform_and_css():
    body = """
      <style>text { font-size: 4px; fill: #000; stroke: none } .accent { fill: red }</style>
      <text x="1" y="5" transform="translate(2 1)">A<tspan x="10" dy="2" class="accent">H</tspan></text>
    """
    a, b = read_svg(svg_document(body)).items
    assert a.pen.rgb == (0, 0, 0) and b.pen.rgb == (255, 0, 0)
    assert min(y for ring in a.contours for _, y in ring) == pytest.approx(4)
    assert min(y for ring in b.contours for _, y in ring) == pytest.approx(2)
    assert min(x for ring in b.contours for x, _ in ring) > 12


def test_anchored_spans_collapse_spaces_across_element_boundaries():
    def label(content):
        body = f'<text x="10" y="6" font-size="4" text-anchor="middle">{content}</text>'
        return svg_to_hpgl(svg_document(body))

    compact = label('A <tspan fill="red">B</tspan>')
    assert label('  A  <tspan fill="red">  B  </tspan>\n   ') == compact
    assert label('A\n  <tspan fill="red">B</tspan>  ') == compact


def test_missing_glyph_is_reported_instead_of_printing_a_box():
    with pytest.raises(UnsupportedFeatureError, match="glyph"):
        svg_to_hpgl(svg_document('<text font-size="4">漢</text>'))


def test_label_payload_is_literal_and_dt_mode_and_reset_are_honored():
    tokens = commands(b"DT@;LBPA1,2;IN;SP0;@DT#,0;LBHi#;DF;LBz\x03;")
    assert [t.text for t in tokens if t.name == "LB"] == ["PA1,2;IN;SP0;", "Hi#", "z"]


def test_label_physical_size_advance_and_pen_state():
    source = b"SP2;SI.3,.5;PU40,80;LBHH\x03;PR;PD40,0;"
    result = read_hpgl(source)
    assert result.strokes == [((7, 2), (8, 2))]
    assert result.ink_frame().height == pytest.approx(5.175)
    assert result.items[0].pen.rgb == (255, 0, 0)
    assert read_hpgl(b"SP1;SI.3,.5;PU40,80;LBH\x03;").ink_frame().height == pytest.approx(5)


def test_centered_label_rotates_about_anchor_and_restores_position():
    data = b"SP1;LO5;DI0,1;SI.3,.5;PU400,200;LBHH\x03;"
    box = read_hpgl(data).ink_frame()
    assert box.width == pytest.approx(5)
    assert (box.x + box.width / 2, box.y + box.height / 2) == pytest.approx((10, 5), abs=0.05)
    assert read_hpgl(data + b"PR;PD40,0;").strokes == [((10, 5), (11, 5))]


def test_relative_label_dimensions_and_carriage_return():
    data = b"SP1;IP0,0,800,400;SR10,30;PU80,280;LBH\x03;LBH\r\nH\x03;PR;PD40,0;"
    assert read_hpgl(data).strokes[0][0][0] == pytest.approx(4)
    assert read_hpgl(data).ink_frame().height > 6
    with pytest.raises(ConversionError, match="page-size-mm"):
        hpgl_to_svg(b"SP1;SR10,10;LBH\x03;")


@pytest.mark.parametrize(
    "source", [b"LBmissing;", b"DT#,5;", b"SI1;", b"DI0,0;", b"LO10;", b"LBX\x0eY\x03;"]
)
def test_invalid_or_unsupported_label_features_fail(source):
    with pytest.raises(ConversionError):
        hpgl_to_svg(b"SP1;PD40,40;PU;" + source)


def test_fixed_cells_extra_space_and_character_plot():
    data = b"SP1;SI.2,.4;ES.5;PU40,400;DT#;LBHI#;CP1,-1;PR;PD40,0;"
    assert read_hpgl(data).strokes == [((10, 4), (11, 4))]


def test_fixed_cells_center_punctuation_without_stretching_it():
    box = read_hpgl(b"SP1;SI.4,.4;PU40,40;LB:\x03;").ink_frame()
    assert box.width < 1
    assert box.x + box.width / 2 == pytest.approx(3, abs=0.2)


def test_character_plot_checks_derived_coordinates_before_drawing():
    with pytest.raises(ConversionError, match="coordinate"):
        hpgl_to_svg(b"SP1;SI32767,1;CP32767,0;LBH\x03;")


def test_hatched_text_rejects_out_of_range_ink_before_intersection():
    label = '<text x="100000000" y="6" fill="red" stroke="none" font-size="4">H</text>'
    with pytest.raises(ConversionError, match="coordinate range"):
        svg_to_hpgl(svg_document(label), hatch_spacing_mm=10)


def test_relative_direction_slant_and_window_clipping():
    plot = b"SP1;IP0,0,800,400;DR1,2;SI.2,.3;SL.2;PU400,200;LBH\x03;PR;PD40,0;"
    start = read_hpgl(plot).strokes[0][0]
    assert start == pytest.approx((10 + 2**0.5, 5 + 2**0.5))
    clipped = read_hpgl(plot.replace(b"LBH", b"IW400,0,800,400;LBH"))
    assert clipped.ink_frame().x == pytest.approx(10)


def test_text_outlines_stay_stable_on_svg_round_trip(fixtures):
    source = (fixtures.parents[1] / "examples/ticket.svg").read_text()
    plotted = svg_to_hpgl(source)
    recovered = hpgl_to_svg(plotted, page_size_mm=(90, 45))
    assert svg_to_hpgl(recovered) == plotted
