from xml.etree import ElementTree as ET

import pytest
from conftest import svg_document

from x2cad import ConversionError, UnsupportedFeatureError, hpgl_to_svg, svg_to_hpgl


def test_svg_line_has_independently_calculated_hpgl_coordinates(fixtures):
    assert svg_to_hpgl((fixtures / "line.svg").read_text()) == (
        b"IN;SP1;PA;PU80,280;PD720,120;PU;SP0;\n"
    )


def test_hpgl_line_preserves_coordinates_in_explicit_page(fixtures):
    root = ET.fromstring(hpgl_to_svg((fixtures / "line.hgl").read_bytes(), page_size_mm=(20, 10)))
    assert root.attrib["width"] == "20mm"
    assert root.attrib["height"] == "10mm"
    path = root.find("{http://www.w3.org/2000/svg}path")
    assert path is not None
    assert path.attrib["d"] == "M 2 3 L 18 7"
    assert path.attrib["fill"] == "none"


def test_hpgl_without_page_fits_ink_at_original_scale(fixtures):
    root = ET.fromstring(hpgl_to_svg((fixtures / "line.hgl").read_bytes()))
    assert float(root.attrib["width"].removesuffix("mm")) == pytest.approx(16.35)
    assert float(root.attrib["height"].removesuffix("mm")) == pytest.approx(4.35)


def test_baseline_round_trip_has_same_plot_coordinates(fixtures):
    original = (fixtures / "line.svg").read_text()
    hpgl = svg_to_hpgl(original)
    assert svg_to_hpgl(hpgl_to_svg(hpgl, page_size_mm=(20, 10))) == hpgl


@pytest.mark.parametrize(
    "body",
    [
        '<polyline points="1,1 3,1 3,4 1,1"/>',
        '<polygon points="1,1 3,1 3,4"/>',
        '<path d="M1 1 h2 v3 z"/>',
    ],
)
def test_equivalent_straight_line_shapes(body):
    assert b"PU40,360;PD120,360,120,240,40,360;PU;" in svg_to_hpgl(svg_document(body))


def test_rectangle_and_disconnected_subpaths():
    data = svg_to_hpgl(
        svg_document('<rect x="1" y="1" width="2" height="3"/><path d="M6 1 L7 2 M8 3 L9 4"/>')
    )
    assert data.count(b"PU;") == 3
    assert b"PU240,360;PD280,320;PU;PU320,280;PD360,240;" in data


def test_group_transform_and_nonzero_viewbox():
    data = svg_to_hpgl(
        svg_document(
            '<g transform="translate(10 20)"><line x1="1" y1="1" x2="2" y2="2"/></g>',
            viewbox="10 20 20 10",
        )
    )
    assert b"PU40,360;PD80,320;" in data


@pytest.mark.parametrize(
    "dimensions, expected",
    [
        ("", b"PU0,508;PD1016,0;"),
        ('width="40mm"', b"PU0,800;PD1600,0;"),
        ('height="2in" width="auto"', b"PU0,2032;PD4064,0;"),
    ],
)
def test_viewbox_supplies_missing_dimensions_and_preserves_origin(dimensions, expected):
    svg = (
        f'<svg {dimensions} viewBox="-12,8,96,48">'
        '<line x1="-12" y1="8" x2="84" y2="56" stroke="black"/></svg>'
    )
    assert expected in svg_to_hpgl(svg)


@pytest.mark.parametrize(
    "attributes",
    [
        "",
        'width="1in"',
        'viewBox="0 0 96"',
        'viewBox="0 0 0 48" height="1in"',
        'viewBox="0 0 96 -1"',
        'viewBox="0 0 96 48" width="0"',
        'viewBox="0 0 96 48" height="50%"',
    ],
)
def test_missing_or_invalid_viewport_fails(attributes):
    with pytest.raises(ConversionError):
        svg_to_hpgl(f'<svg {attributes}><line stroke="black" x2="1"/></svg>')


def test_rotated_rectangle_in_centered_square_viewbox():
    svg = svg_document(
        '<rect x="1" y="2" width="3" height="4" transform="rotate(90 5 5)"/>',
        viewbox="0 0 10 10",
    )
    # Rotation sends (1, 2) to (8, 1). The centered viewport adds 5 mm on the left.
    assert b"PU520,360;PD520,240,360,240,360,360,520,360;" in svg_to_hpgl(svg)


def test_absolute_lengths_without_viewbox_and_numeric_opacity():
    svg = """<svg width="2in" height="96px" stroke="black">
        <line x2="1in" y2="12.7mm" stroke-opacity="1.0"/>
        <line x2="1cm" stroke-opacity="0.0"/>
    </svg>"""
    # Default SVG stroke width is one CSS pixel (25.4 / 96 mm).
    assert svg_to_hpgl(svg) == b"IN;SP1;PA;PW0.26458333,1;PU0,1016;PD1016,508;PU;SP0;\n"


def test_missing_geometry_does_not_inherit_the_viewport():
    svg = svg_document('<rect height="2"/><rect width="1"/><path/><line x2="1"/>')
    assert svg_to_hpgl(svg) == b"IN;SP1;PA;PU0,400;PD40,400;PU;SP0;\n"


def test_hidden_ancestors_and_percentage_opacity():
    svg = svg_document(
        '<g opacity="0%"><rect width="5" height="4"/></g><line x2="1" stroke-opacity="100%"/>'
    )
    assert svg_to_hpgl(svg) == b"IN;SP1;PA;PU0,400;PD40,400;PU;SP0;\n"


@pytest.mark.parametrize(
    "width,height",
    [
        ("20mm", "10mm"),
        ("2cm", "1cm"),
        ("0.7874015748031496in", "0.3937007874015748in"),
        ("75.59055118110236px", "37.79527559055118px"),
    ],
)
def test_equivalent_physical_units(width, height):
    assert b"PU40,360;PD80,320;" in svg_to_hpgl(
        svg_document('<line x1="1" y1="1" x2="2" y2="2"/>', width=width, height=height)
    )


def test_inline_style_and_inherited_visibility():
    data = svg_to_hpgl(
        svg_document(
            '<g visibility="hidden"><line x2="10"/><line visibility="visible" style="stroke:black;fill:none" x1="1" y1="1" x2="2" y2="2"/></g><g display="none"><text>invisible</text></g>'
        )
    )
    assert data.count(b"PD") == 1
    assert b"PU40,360;PD80,320;" in data


def test_relative_coordinates_and_mode_changes():
    absolute = b"IN;SP1;PA40,40;PD80,40,80,80;PU;"
    relative = b"in sp1 pr40,40 pd40,0,0,40 pu;"
    assert hpgl_to_svg(absolute) == hpgl_to_svg(relative)


def test_default_values_restore_absolute_mode_without_lifting_or_moving_the_pen():
    data = b"IN;SP1;PU40,40;PR;PD80,0;DF;PD120,120;PU;DF;PA200,40;PD240,40;"
    root = ET.fromstring(hpgl_to_svg(data, page_size_mm=(10, 10)))
    assert [path.get("d") for path in root] == ["M 1 9 L 3 9 L 3 7", "M 5 9 L 6 9"]
    with pytest.raises(ConversionError, match="DF takes no parameters"):
        hpgl_to_svg(b"IN;DF1;SP1;PD40,40;")


def test_comments_are_ignored_anywhere_including_polygon_mode():
    plain = b"IN;SP1;PU40,40;PM0;PD80,40,80,80;PM2;FP;PU;"
    commented = (
        b'CO "Start";IN;SP1;CO"pen 1"PU40,40;PM0;CO "edge; PD99,99";'
        b'PD80,40,80,80;PM2;FP;PU;co\n"done"'
    )
    assert hpgl_to_svg(commented) == hpgl_to_svg(plain)


def test_deselection_pen_gaps_and_initialization():
    data = b"IN;SP1;PU40,40;PD80,40;SP0;PA400,400;SP1;PD440,400;IN;SP1;PU40,80;PD80,80;"
    root = ET.fromstring(hpgl_to_svg(data, page_size_mm=(20, 20)))
    paths = root.findall("{http://www.w3.org/2000/svg}path")
    assert [p.attrib["d"] for p in paths] == ["M 1 19 L 2 19", "M 10 10 L 11 10", "M 1 18 L 2 18"]


@pytest.mark.parametrize(
    "body",
    [
        '<circle r="2" fill="url(#gradient)"/>',
        '<text><textPath href="#curve">hello</textPath></text>',
        '<image href="x.png"/>',
        '<rect width="2" height="2" fill="black" fill-opacity=".5"/>',
        '<line x2="5" stroke="rgba(255,0,0,.4)"/>',
        '<line x2="5" pathLength="10" stroke-dasharray="1 2"/>',
        '<line x2="5" filter="url(#f)"/>',
        '<path d="M0 0 C1 1 2 2 3 3" stroke="url(#ink)"/>',
        '<rect width="3" height="3" rx="1" fill="black" fill-rule="invalid"/>',
        '<style>@import "external.css";</style><line x2="5"/>',
    ],
)
def test_unsupported_svg_is_not_silently_discarded(body):
    with pytest.raises(UnsupportedFeatureError):
        svg_to_hpgl(svg_document(body))


@pytest.mark.parametrize(
    "body",
    [
        '<path d="M0 0 L1"/>',
        '<path d="M0 0 L1 2 garbage"/>',
        '<path d="M0 0 L1 2,,3 4"/>',
        '<path d="L1 2"/>',
        '<polyline points="0 0 1"/>',
        '<line x2="NaN"/>',
        '<line x2="2" transform="bogus(2)"/>',
    ],
)
def test_malformed_svg_fails(body):
    with pytest.raises(ConversionError):
        svg_to_hpgl(svg_document(body))


@pytest.mark.parametrize("data", [b"IN;PS4;", b"SD1,21;", b"\x1b%0BPA0,0;"])
def test_unsupported_hpgl_fails(data):
    with pytest.raises(UnsupportedFeatureError):
        hpgl_to_svg(data)


@pytest.mark.parametrize(
    "data",
    [
        b"IN;SP1;PD1;",
        b"IN;SP1;PDNaN,0;",
        b"IN42;",
        b"IN;SP1;CO;PD40,40;",
        b'IN;SP1;CO "unterminated;PD40,40;',
        b"IN;SP1;PD1e3,0;",
        b"IN;SP1;PD1,,2;",
        b"IN;SP1;PD1073741824,0;",
    ],
)
def test_malformed_hpgl_fails(data):
    with pytest.raises(ConversionError):
        hpgl_to_svg(data)


def test_missing_size_empty_and_nonfinite_page():
    with pytest.raises(ConversionError):
        svg_to_hpgl('<svg xmlns="http://www.w3.org/2000/svg"/>')
    with pytest.raises(ConversionError, match="drawable"):
        svg_to_hpgl(svg_document('<line x2="2" stroke="none"/>'))
    with pytest.raises(ConversionError, match="drawable"):
        hpgl_to_svg(b"IN;PU20,20;")
    with pytest.raises(ConversionError):
        hpgl_to_svg(b"IN;SP1;PD40,40;", page_size_mm=(float("nan"), 10))


def test_invisible_zero_length_stroke_and_visible_dot():
    with pytest.raises(ConversionError, match="drawable"):
        svg_to_hpgl(svg_document('<line x1="2" y1="2" x2="2" y2="2"/>'))
    assert b"PU80,320;PD80,320;" in svg_to_hpgl(
        svg_document('<line x1="2" y1="2" x2="2" y2="2" stroke-linecap="round"/>')
    )
    assert svg_to_hpgl(hpgl_to_svg(b"IN;SP1;PU80,320;PD;PU;", page_size_mm=(20, 10)))


def test_external_stylesheet_is_not_silently_ignored():
    with pytest.raises(UnsupportedFeatureError):
        svg_to_hpgl('<?xml-stylesheet href="style.css"?>' + svg_document('<line x2="2"/>'))


def test_hpgl_requires_numeric_separators():
    with pytest.raises(ConversionError):
        hpgl_to_svg(b"IN;SP1;PD1.2.3;")


@pytest.mark.parametrize("paint", ["url(#gradient)", "var(--ink)", "banana"])
def test_unknown_paints_do_not_fall_back_to_black(paint):
    with pytest.raises(UnsupportedFeatureError):
        svg_to_hpgl(svg_document(f'<line x2="5" stroke="{paint}"/>'))


def test_dashes_follow_local_transforms_and_restart_on_subpaths():
    from x2cad.hpgl import read_hpgl

    body = '<g stroke-dasharray="2" stroke-dashoffset="1" transform="scale(2)"><path d="M0 1h9 M0 3h4"/></g>'
    ink = read_hpgl(svg_to_hpgl(svg_document(body)))
    assert [item.points for item in ink.items] == [
        ((0, 8), (2, 8)),
        ((6, 8), (10, 8)),
        ((14, 8), (18, 8)),
        ((0, 4), (2, 4)),
        ((6, 4), (8, 4)),
    ]
    assert svg_to_hpgl(svg_document('<line x2="10" stroke-dasharray="0,0"/>')) == svg_to_hpgl(
        svg_document('<line x2="10"/>')
    )
    with pytest.raises(ConversionError, match="dasharray"):
        svg_to_hpgl(svg_document('<line x2="10" stroke-dasharray="2 -1"/>'))
