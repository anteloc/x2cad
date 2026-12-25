import pytest
from conftest import svg_document

from x2cad import ConversionError, UnsupportedFeatureError, svg_to_hpgl


def test_author_cascade_and_document_order():
    source = svg_document("""
        <style>
          line { stroke: none }
          #one, #seven { stroke: black }
          .draw { stroke: none }
          .erase, #three { stroke: none !important }
        </style>
        <g>
          <line id="one" class="draw" x2="1" stroke="red"/>
          <line class="draw" x2="2"/>
          <line id="three" x2="3" style="stroke: black"/>
          <line class="erase" x2="4" style="stroke: black !important; stroke: red"/>
          <line x2="5" style="stroke: none; stroke: black"/>
          <line x2="6" stroke="black"/>
          <line id="seven" class="erase-normal" x2="7"/>
        </g>
        <style type="text/css">
          .draw { stroke: black }
          .erase-normal, g > #one { stroke: none }
        </style>
    """)
    assert svg_to_hpgl(source) == svg_to_hpgl(
        svg_document('<line x2="2"/><line x2="4"/><line x2="5"/><line x2="7"/>')
    )


def test_paint_inheritance_and_current_color():
    source = svg_document("""
        <style>
          .pen { color: red; stroke: currentColor }
          .pen > line { color: initial }
        </style>
        <g class="pen">
          <line x2="1" stroke="inherit"/>
          <line x2="2" style="stroke: initial"/>
          <line x2="3" stroke="unset"/>
          <line x2="4" stroke-width="0"/>
        </g>
    """)
    assert svg_to_hpgl(source) == svg_to_hpgl(svg_document('<line x2="1"/><line x2="3"/>'))


def test_display_and_group_opacity_suppress_descendants_but_visibility_can_be_reset():
    source = svg_document("""
        <style>
          .layer { visibility: hidden }
          .layer [data-plot] { visibility: visible; display: inline; opacity: 1 }
        </style>
        <g class="layer">
          <line x2="1"/>
          <line x2="2" data-plot="yes"/>
          <g display="none"><line x2="3" data-plot="yes"/></g>
          <g opacity="0%"><line x2="4" data-plot="yes"/></g>
        </g>
    """)
    assert svg_to_hpgl(source) == svg_to_hpgl(svg_document('<line x2="2"/>'))


@pytest.mark.parametrize(
    "css, reason",
    [
        ("@media screen { line { stroke: red } }", "@media"),
        ("line { filter: url(#fade) }", "filter"),
        ("line { stroke: url(https://example.org/ink) }", "stroke"),
        ("line { display: var(--state) }", "display"),
        ("line { stroke-linecap: triangle }", "stroke-linecap"),
        ("line { stroke-linejoin: url(#join) }", "stroke-linejoin"),
        ("line { stroke-miterlimit: NaN }", "stroke-miterlimit"),
        ("line { stroke-miterlimit: 0.1 }", "stroke-miterlimit"),
        ("line::before { stroke: none }", "selector"),
    ],
)
def test_unsupported_css_is_reported(css, reason):
    with pytest.raises(UnsupportedFeatureError, match=reason):
        svg_to_hpgl(svg_document(f'<style>{css}</style><line x2="1"/>'))


def test_clip_rule_is_ignored_without_a_clip_path():
    square = '<path d="M1 1H9V9H1Z" {}/>'
    plain = svg_to_hpgl(svg_document(square.format("")))
    assert svg_to_hpgl(svg_document(square.format('clip-rule="evenodd"'))) == plain
    assert svg_to_hpgl(svg_document(square.format('style="clip-rule: evenodd"'))) == plain
    with pytest.raises(UnsupportedFeatureError, match="clip-path"):
        svg_to_hpgl(svg_document(square.format('clip-path="url(#a)"')))


@pytest.mark.parametrize("css", ["[ { stroke: black }", "line { stroke }", "g > { stroke: red }"])
def test_malformed_css_is_reported(css):
    with pytest.raises(ConversionError, match="CSS"):
        svg_to_hpgl(svg_document(f'<style>{css}</style><line x2="1"/>'))


def test_inherited_paint_is_validated_after_child_overrides():
    source = svg_document("""
        <g stroke-opacity="50%" stroke="red">
          <line x2="4" style="stroke-opacity: 100%; stroke: black"/>
        </g>
    """)
    assert svg_to_hpgl(source) == svg_to_hpgl(svg_document('<line x2="4"/>'))
