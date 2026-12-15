import pytest
from conftest import svg_document

from svg2hpgl import ConversionError, UnsupportedFeatureError, hpgl_to_svg, svg_to_hpgl
from svg2hpgl.hpgl import read_hpgl


def strokes(body):
    return read_hpgl(svg_to_hpgl(svg_document(body))).strokes


def test_compass_preserves_all_strokes_on_page_round_trip(fixtures):
    source = fixtures.parents[1] / "examples/compass.svg"
    plot = svg_to_hpgl(source.read_text())
    # 72 ticks, 8 small circles, 4 sets of 5 blade strokes and 5 concentric rings.
    assert len(read_hpgl(plot).strokes) == 105
    recovered = hpgl_to_svg(plot, page_size_mm=(80, 80))
    assert svg_to_hpgl(recovered) == plot


def test_forward_references_draw_at_each_use_in_document_order():
    actual = strokes("""
        <use href="#tick" x="6" y="1"/>
        <line x2="1" id="tick"/>
        <defs><line x2="5"/><path id="spare" d="M1 1L4 2"/></defs>
        <use href="#tick" x="2" y="4"/>
    """)
    assert actual == [((6, 9), (7, 9)), ((0, 10), (1, 10)), ((2, 6), (3, 6))]


def test_nested_transforms_apply_the_use_offset_before_rotation():
    actual = strokes("""
        <defs>
          <path id="tick" d="M0 0 H2" transform="translate(1 0)"/>
          <g id="pair" transform="translate(0 1)">
            <use href="#tick"/>
            <use href="#tick" y="3"/>
          </g>
        </defs>
        <g transform="translate(12 1)">
          <use href="#pair" transform="rotate(90)" x="2" y="1" width="8" height="auto"/>
        </g>
    """)
    assert actual == [((10, 6), (10, 4)), ((7, 6), (7, 4))]


def test_absolute_offsets_and_xlink_fallback_with_href_precedence():
    source = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
                     width="2in" height="1in" stroke="black">
        <defs><line id="dash" x2="1cm"/></defs>
        <use xlink:href="#dash" x="1in" y="2mm"/>
        <use xlink:href="#missing" href="#dash" x="1mm" y="1cm"/>
    </svg>"""
    assert read_hpgl(svg_to_hpgl(source)).strokes == [
        ((25.4, 23.4), (35.4, 23.4)),
        ((1, 15.4), (11, 15.4)),
    ]


def test_instance_inherits_from_host_and_matches_only_cloned_ancestors():
    actual = strokes("""
        <style>
          defs .mark, .outer line, use line { stroke: red }
          .mark > .fixed { stroke: black }
          use.off { stroke: none }
        </style>
        <defs stroke="red">
          <g id="pair" class="mark">
            <line x2="1"/>
            <line x2="2" class="fixed"/>
          </g>
        </defs>
        <g class="outer">
          <use class="off" href="#pair"/>
          <use href="#pair" x="5"/>
        </g>
    """)
    assert actual == [((0, 10), (2, 10)), ((5, 10), (6, 10)), ((5, 10), (7, 10))]


def test_visible_child_resets_visibility_but_cannot_override_display_or_zero_size():
    actual = strokes("""
        <defs>
          <g id="pair"><line x2="1"/><line x2="2" visibility="visible"/></g>
        </defs>
        <use href="#pair" visibility="hidden"/>
        <use href="#pair" display="none"/>
        <use href="#pair" width="0"/>
    """)
    assert actual == [((0, 10), (2, 10))]


@pytest.mark.parametrize(
    "body, reason",
    [
        ("<use/>", "href"),
        ('<use href="#missing"/>', "#missing"),
        ('<g id="a"/><line id="a" x2="4"/>', "Duplicate"),
        ('<g id="a"><use href="#a"/></g>', "Circular"),
        ('<use id="a" href="#b"/><use id="b" href="#a"/>', "Circular"),
        ('<line id="a" x2="1"/><use href="#a" height="-1"/>', "Negative height"),
    ],
)
def test_invalid_references_are_diagnostic(body, reason):
    with pytest.raises(ConversionError, match=reason):
        strokes(body)


@pytest.mark.parametrize("href", ["external.svg#tick", "https://example.org/a.svg#b", "data:,x"])
def test_external_instances_are_rejected(href):
    with pytest.raises(UnsupportedFeatureError, match="local"):
        strokes(f'<use href="{href}"/>')


def test_symbol_viewports_are_reported_when_instantiated():
    with pytest.raises(UnsupportedFeatureError, match="symbol"):
        strokes('<symbol id="s"><line x2="2"/></symbol><use href="#s"/>')


def test_deep_nesting_fails_with_a_conversion_diagnostic():
    with pytest.raises(ConversionError, match="nesting"):
        strokes("<g>" * 200 + '<line x2="1"/>' + "</g>" * 200)


def test_expansion_is_bounded_even_for_acyclic_references(monkeypatch):
    monkeypatch.setattr("svg2hpgl.svg._MAX_INSTANCE_NODES", 20)
    definitions = '<line id="a0" x2="1"/>' + "".join(
        f'<g id="a{i}"><use href="#a{i - 1}"/><use href="#a{i - 1}"/></g>' for i in range(1, 6)
    )
    with pytest.raises(ConversionError, match="expansion"):
        strokes(f'<defs>{definitions}</defs><use href="#a5"/>')
