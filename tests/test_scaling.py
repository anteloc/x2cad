"""Expected coordinates are in millimeters, measured from the lower left."""

from xml.etree import ElementTree as ET

import pytest

from svg2hpgl import ConversionError, hpgl_to_svg
from svg2hpgl.geometry import Frame
from svg2hpgl.hpgl import read_hpgl


def strokes(body, page=None):
    data = b"IN;SP1;" + body
    if page is None:
        return read_hpgl(data).strokes
    return read_hpgl(data, Frame.page(page)).strokes


def test_ip_sc_ranges_do_not_clip_and_one_point_ip_tracks_the_span():
    actual = strokes(b"IP80,40,480,240;SC-5,5,0,10;PU-6,0;PD6,10;PU;IP160,120;PU-5,0;PD5,10;")
    assert actual == [((1, 1), (13, 6)), ((4, 3), (14, 8))]


@pytest.mark.parametrize(
    "scale, expected",
    [
        (b"SC0,10,0,10;", ((0, 0), (20, 10))),
        (b"SC10,0,0,10,0;", ((20, 0), (0, 10))),
        (b"SC0,10,0,10,1;", ((5, 0), (15, 10))),
        (b"SC0,10,0,10,1,25,100;", ((2.5, 0), (12.5, 10))),
        (b"SC0,10,5,0,1,0,0;", ((0, 10), (20, -10))),
        (b"SC0,10,0,2,1,0,75;", ((0, 4.5), (20, 24.5))),
    ],
)
def test_anisotropic_and_isotropic_alignment(scale, expected):
    assert strokes(b"IP0,0,800,400;" + scale + b"PU0,0;PD10,10;") == [expected]


def test_point_factor_mirror_and_relative_motion_survive_scale_changes():
    assert strokes(b"IP80,240;SC10,40,20,-40,2;PU10,20;PR;PD2,3;SC;PD40,40;") == [
        ((2, 6), (4, 3), (5, 4))
    ]


def test_ip_and_sc_changes_keep_the_pen_in_place_even_while_down():
    assert strokes(b"PU40,40;PD80,40;IP80,40,480,240;SC0,5,0,5;PR1,1;IP0,0,200,200;PR1,1;") == [
        ((1, 1), (2, 1), (4, 2), (5, 3))
    ]


def test_equal_ip_coordinates_adjust_p2_by_one_plotter_unit():
    assert strokes(b"IP40,40,40,40;SC0,1,0,1;PU0,0;PD1,1;") == [((1, 1), (1.025, 1.025))]


def test_default_scaling_points_use_explicit_page_and_svg_inverts_y():
    source = b"IN;SP1;SC0,100,0,100;PU10,20;PD75,90;"
    svg = ET.fromstring(hpgl_to_svg(source, page_size_mm=(20, 10)))
    assert svg[0].get("d") == "M 2 8 L 15 1"
    assert strokes(b"IR25,25,75,75;SC0,1,0,1;PU0,0;PD1,1;", (20, 10)) == [((5, 2.5), (15, 7.5))]


@pytest.mark.parametrize("body", [b"SC0,10,0,10;", b"IP40,40;SC0,1,0,1;", b"IR25,10;", b"RO90;"])
def test_unknown_frame_is_diagnostic(body):
    with pytest.raises(ConversionError, match="page-size-mm"):
        hpgl_to_svg(b"IN;SP1;" + body + b"PU0,0;PD1,1;")


@pytest.mark.parametrize(
    "angle, expected",
    [
        (0, ((1, 2), (4, 3))),
        (90, ((18, 1), (17, 4))),
        (180, ((19, 8), (16, 7))),
        (270, ((2, 9), (3, 6))),
    ],
)
def test_rotations_are_absolute_about_page_corners(angle, expected):
    assert strokes(f"RO90;RO{angle};PU40,80;PD160,120;".encode(), (20, 10)) == [expected]


def test_rotation_keeps_pen_and_ip_resets_to_oriented_dimensions():
    assert strokes(b"PU40,40;PD80,40;RO90;PR40,0;RO;PR40,0;", (20, 10)) == [
        ((1, 1), (2, 1), (2, 2), (3, 2))
    ]
    assert strokes(b"RO90;IP;SC0,10,0,10;PU2,2;PD8,8;", (20, 10)) == [((16, 2), (4, 8))]


def test_df_keeps_orientation_and_scaling_points_while_in_resets_both():
    assert strokes(
        b"RO90;IP40,80,240,480;SC0,1,0,1;PU0,0;PD1,1;DF;PD80,120;"
        b"PU;SC0,1,0,1;PU0,0;PD1,1;IN;SC0,1,0,1;PU0,0;PD1,1;",
        (20, 10),
    ) == [((18, 1), (8, 6), (17, 2)), ((18, 1), (8, 6)), ((0, 0), (20, 10))]


def test_circle_arcs_and_beziers_are_scaled_in_their_own_units():
    prefix = b"IP40,40,840,440;SC0,10,0,10;PU5,5;"
    assert strokes(prefix + b"CI2,90;") == [((15, 6), (11, 8), (7, 6), (11, 4), (15, 6))]
    assert strokes(prefix + b"PD;AR-2,0,90,90;") == [((11, 6), (7, 8))]
    assert strokes(prefix + b"PD;AT3,7,1,5,90;") == [((11, 6), (7, 8), (3, 6))]
    curve = strokes(prefix + b"PD;BR0,4,4,4,4,0;")
    assert curve == strokes(b"PU440,240;PD;BZ440,400,760,400,760,240;")


@pytest.mark.parametrize(
    "command",
    [
        b"IP1",
        b"IP0,0,1.5,2",
        b"IR0,0,2",
        b"SC0,0,0,1",
        b"SC0,1,0,1,1,50",
        b"SC0,0,0,40,2",
        b"SC0,1,0,1,3",
        b"SC0,1,0,1,2,5,5",
        b"RO45",
        b"RO90,90",
        b"IW1,2",
    ],
)
def test_invalid_configuration_parameters_identify_the_command(command):
    with pytest.raises(ConversionError, match=command[:2].decode()):
        strokes(command + b";PD40,40;")


def test_window_splits_strokes_preserving_hidden_travel_and_relative_motion():
    actual = strokes(b"IW320,240,80,40;PU0,80;PD400,80,400,200;PR-400,0;IW;PR40,0;")
    assert actual == [((2, 2), (8, 2)), ((8, 5), (2, 5)), ((0, 5), (1, 5))]


def test_scaled_window_tracks_ip_until_a_new_scale_binds_it_to_plotter_units():
    assert strokes(
        b"IP0,0,400,400;SC0,10,0,10;IW2,1,6,9;IP80,0;PU0,5;PD10,5;"
        b"SC0,5,0,5;IP0,0;PU0,2;PD5,2;DF;PU0,40;PD400,40;"
    ) == [((4, 5), (8, 5)), ((4, 4), (8, 4)), ((0, 1), (10, 1))]


def test_window_rotates_and_intersects_page_while_iw_resets_to_page():
    assert strokes(b"IW80,40,480,160;RO90;PU0,80;PD600,80;IW;PU0,80;PD600,80;", (20, 10)) == [
        ((18, 2), (18, 10)),
        ((18, 0), (18, 10)),
    ]


def test_boundary_dots_and_diagonal_crossings_keep_only_visible_ink():
    assert strokes(b"IW40,40,200,200;PU40,40;PD;PU240,120;PD;PU0,0;PD240,240;PU0,40;PD240,40;") == [
        ((1, 1),),
        ((1, 1), (5, 5)),
        ((1, 1), (5, 1)),
    ]


def test_window_cuts_circle_chords_into_separate_paths_for_fitting():
    source = b"IN;SP1;IW120,0,200,320;PU160,160;CI120,90;"
    assert read_hpgl(source).strokes == [((5, 6), (4, 7), (3, 6)), ((3, 2), (4, 1), (5, 2))]
    root = ET.fromstring(hpgl_to_svg(source))
    assert root.get("width") == "2.35mm" and root.get("height") == "6.35mm"


def test_empty_intersection_does_not_create_spurious_ink():
    with pytest.raises(ConversionError, match="no drawable"):
        strokes(b"IW1200,0,1600,200;PU0,40;PD2000,40;", (20, 10))


def test_collinear_three_point_reversal_extends_outward_leaving_a_gap():
    assert strokes(b"PU80,80;PD;AT360,80,240,80;PR0,40;", (10, 5)) == [
        ((2, 2), (0, 2)),
        ((10, 2), (6, 2), (6, 3)),
    ]
    assert strokes(b"SC0,40,0,40,2;IW1,1,9,7;PU3,3;PD;RT-2,-2,2,2;") == [
        ((3, 3), (1, 1)),
        ((7, 7), (5, 5)),
    ]
