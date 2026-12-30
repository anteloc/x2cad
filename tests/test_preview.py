from io import BytesIO

import pytest
from conftest import svg_document
from hypothesis import given
from hypothesis import strategies as st

from x2cad import ConversionError, hpgl_to_svg, svg_to_hpgl
from x2cad.coordinates import clip_segment
from x2cad.preview import compare_files, render_hpgl, render_svg

pytestmark = pytest.mark.preview
Image = pytest.importorskip("PIL.Image")


def test_viewbox_only_preview_uses_css_pixels_at_source_resolution():
    svg = '<svg viewBox="10 20 96 48"><rect x="10" y="20" width="48" height="48"/></svg>'
    image = Image.open(BytesIO(render_svg(svg, dpi=192)))
    assert image.size == (192, 96)
    assert image.getpixel((48, 48)) == (0, 0, 0)
    assert image.getpixel((144, 48)) == (255, 255, 255)


def test_hpgl_label_preview_respects_window_and_matches_export():
    data = b"SP5;SI.5,.5;PU40,80;IW0,0,400,400;LBOOO\x03;"
    page = (20, 10)
    before = render_hpgl(data, page_size_mm=page, dpi=254)
    after = render_svg(hpgl_to_svg(data, page_size_mm=page), dpi=254)
    for png in (before, after):
        image = Image.open(BytesIO(png))
        assert image.getpixel((35, 55)) == (255, 255, 255)
        assert image.crop((100, 0, 200, 100)).getextrema()[0] == (255, 255)
        assert image.crop((10, 20, 60, 90)).getextrema()[0][0] == 0


@pytest.mark.parametrize("rule,hole", [("evenodd", True), ("nonzero", False)])
def test_compound_fill_holes_in_both_renderers(rule, hole):
    svg = svg_document(
        f'<path fill="#008080" stroke="none" fill-rule="{rule}" d="M1 1H9V9H1Z M3 3H7V7H3Z"/>'
    )
    plot = svg_to_hpgl(svg)
    for png in (render_svg(svg, dpi=254), render_hpgl(plot, dpi=254, page_size_mm=(20, 10))):
        image = Image.open(BytesIO(png))
        assert image.getpixel((20, 50)) == (0, 128, 128)
        assert image.getpixel((50, 50)) == ((255, 255, 255) if hole else (0, 128, 128))


def test_pen_colors_and_widths_have_physical_extent():
    data = b"SP2;PW2;PU40,40;PD80,40;PU;SP5;PW1;PU360,40;PD400,40;"
    for png in (render_hpgl(data, dpi=254), render_svg(hpgl_to_svg(data), dpi=254)):
        image = Image.open(BytesIO(png))
        assert image.size == (105, 20)
        assert image.getpixel((15, 2)) == (255, 0, 0)
        assert image.getpixel((95, 10)) == (0, 0, 255)
        assert image.getpixel((95, 2)) == (255, 255, 255)


@given(st.lists(st.integers(-2000, 2000), min_size=4, max_size=4))
def test_segment_clipping_agrees_with_independent_ezdxf_algorithm(values):
    from ezdxf.math import Vec2
    from ezdxf.math.clipping import CohenSutherlandLineClipping2d

    a, b = tuple(values[:2]), tuple(values[2:])
    actual = clip_segment(a, b, (-400, -200, 400, 200))
    clipper = CohenSutherlandLineClipping2d(Vec2(-400, -200), Vec2(400, 200))
    expected = clipper.clip_line(Vec2(a), Vec2(b))
    if not expected or (a != b and expected[0] == expected[1]):
        assert actual is None
    else:
        assert actual[0] == pytest.approx(tuple(expected[0]), abs=1e-8)
        assert actual[1] == pytest.approx(tuple(expected[1]), abs=1e-8)


def test_calibrated_renderers_share_page_and_show_independent_line(fixtures):
    images = [
        Image.open(BytesIO(render_svg((fixtures / "line.svg").read_text(), dpi=254))),
        Image.open(
            BytesIO(
                render_hpgl((fixtures / "line.hgl").read_bytes(), dpi=254, page_size_mm=(20, 10))
            )
        ),
    ]
    for image in images:
        assert image.size == (200, 100)
        assert image.mode == "RGB"
        # At 10 pixels/mm, the midpoint is (100, 50), not a fitted thumbnail.
        assert max(image.getpixel((100, 50))) < 128
        assert max(image.getpixel((60, 40))) < 128
        assert image.getpixel((60, 60)) == (255, 255, 255)
        assert image.getpixel((100, 10)) == (255, 255, 255)


@pytest.mark.parametrize("end, size", [(b"440,40", (104, 4)), (b"40,440", (4, 104))])
def test_fitted_axis_aligned_stroke_spans_preview(end, size):
    data = b"IN;SP1;PU40,40;PD" + end + b";PU;"
    for png in (render_hpgl(data, dpi=254), render_svg(hpgl_to_svg(data), dpi=254)):
        image = Image.open(BytesIO(png))
        assert image.size == size
        assert max(image.getpixel((size[0] // 2, size[1] // 2))) < 128
        assert max(image.getpixel((size[0] - 3, size[1] - 3))) < 128


def test_svg_preview_rejects_empty_and_malformed_drawings():
    for body in ('<line x2="5" stroke="none"/>', '<path d="M0 0 L1"/>', '<path d="M1 1L4 5L3"/>'):
        with pytest.raises(ConversionError):
            render_svg(svg_document(body))


@pytest.mark.parametrize("direction", ["forward", "reverse"])
def test_line_art_conversions_match_fixtures_and_renders(fixtures, tmp_path, direction):
    drawings = fixtures / "drawings"
    if direction == "forward":
        source = drawings / "line-art.svg"
        target = tmp_path / "plot.hgl"
        target.write_bytes(svg_to_hpgl(source.read_text()))
        assert target.read_bytes() == (drawings / "line-art.hgl").read_bytes()
    else:
        source = drawings / "line-art.hgl"
        target = tmp_path / "page.svg"
        target.write_text(hpgl_to_svg(source.read_bytes(), page_size_mm=(60, 40)))
        assert target.read_text() == (drawings / "roundtrip.svg").read_text()
    compare_files(source, target, output_dir=tmp_path, page_size_mm=(60, 40), dpi=254)
    for name in ("before.png", "after.png"):
        with Image.open(tmp_path / name) as image:
            assert image.size == (600, 400)
            for position in [(40, 100), (415, 65), (85, 275), (340, 310), (560, 300)]:
                assert max(image.getpixel(position)) < 128
            # A pen-up move separates the two subpaths.
            assert image.getpixel((225, 295)) == (255, 255, 255)


def test_css_pixels_do_not_change_physical_size_with_dpi():
    svg = svg_document('<line x1="1" y1="1" x2="19" y2="9"/>', width="96px", height="48px")
    for dpi in (96, 300):
        assert Image.open(BytesIO(render_svg(svg, dpi=dpi))).size == (dpi, dpi // 2)


def test_styled_instances_render_like_explicit_physical_lines():
    source = svg_document("""
        <defs><line id="tick" x2="6"/></defs>
        <style>
          use { stroke-width: 1; stroke: currentColor }
          .narrow { stroke-width: 0.5 }
          .skip { display: none }
        </style>
        <g transform="translate(2 2)">
          <use href="#tick" x="1"/>
          <use href="#tick" class="narrow" x="9" y="4"/>
          <use href="#tick" class="skip" y="6"/>
        </g>
    """)
    explicit = svg_document("""
        <line x1="3" x2="9" y1="2" y2="2" stroke-width="1"/>
        <line x1="11" x2="17" y1="6" y2="6" stroke-width="0.5"/>
    """)
    assert render_svg(source, dpi=254) == render_svg(explicit, dpi=254)


def test_hpgl_initialization_deselection_and_dots():
    data = b"IN;SP1;PU40,40;PD80,40;SP0;PA400,400;SP1;IN;PD40,40;PU200,200;PD;PU;"
    image = Image.open(BytesIO(render_hpgl(data, dpi=254, page_size_mm=(20, 20))))
    assert max(image.getpixel((5, 195))) < 128  # IN restored origin
    assert image.getpixel((60, 140)) == (255, 255, 255)  # SP0 didn't draw
    assert max(image.getpixel((50, 150))) < 128  # isolated dot


def test_default_values_keep_the_pen_down_and_restore_absolute_mode():
    data = b"IN;SP1;PR;PU40,40;PD80,0;DF;PD120,120;PU;"
    image = Image.open(BytesIO(render_hpgl(data, dpi=254, page_size_mm=(10, 10))))
    assert max(image.getpixel((30, 80))) < 128
    assert image.getpixel((40, 80)) == (255, 255, 255)


def test_chiplotle_pen_down_before_absolute_path_does_not_add_a_dot(fixtures):
    hpgl = (fixtures / "exports/chiplotle-boat.hgl").read_bytes()
    image = Image.open(BytesIO(render_hpgl(hpgl, page_size_mm=(80, 50), dpi=508)))
    # The leftmost wave starts at (6, 39) mm with a butt cap.
    assert image.getpixel((117, 780)) == (255, 255, 255)
    assert max(image.getpixel((125, 780))) < 128


def test_closed_stroke_joins_across_commands_and_at_the_start():
    hpgl = b"IN;SP1;PU80,320;PD320,320;PA320,80;PD80,80,80,320;PU;"
    svg = hpgl_to_svg(hpgl, page_size_mm=(10, 10))
    for png in (render_hpgl(hpgl, page_size_mm=(10, 10), dpi=508), render_svg(svg, dpi=508)):
        image = Image.open(BytesIO(png))
        for corner in [(38, 38), (161, 38), (161, 161), (38, 161)]:
            assert max(image.getpixel(corner)) < 128


def test_miters_longer_than_five_pen_widths_are_beveled():
    hpgl = b"IN;SP1;PU40,160;PD280,200,40,240;PU;"
    svg = hpgl_to_svg(hpgl, page_size_mm=(10, 10))
    for png in (render_hpgl(hpgl, page_size_mm=(10, 10), dpi=508), render_svg(svg, dpi=508)):
        image = Image.open(BytesIO(png))
        assert max(image.getpixel((139, 100))) < 128
        assert image.getpixel((148, 100)) == (255, 255, 255)


@pytest.mark.parametrize(
    "filename, page, dpi",
    [
        ("vpype-peaks.svg", (297, 210), 127),
        ("vpype-peaks.hpgl", (297, 210), 127),
        ("cairo-boat.svg", (80, 50), 254),
        ("chiplotle-boat.hgl", (80, 50), 254),
        ("cairo-curve.svg", (80, 50), 254),
        ("camera.svg", (90, 60), 254),
        ("camera.hgl", (90, 60), 254),
        ("compass.svg", (80, 80), 254),
        ("pens.svg", (70, 40), 254),
        ("ticket.svg", (90, 45), 254),
        ("labels.hgl", (90, 45), 254),
        ("alpine-lake.hgl", (100, 60), 254),
    ],
)
def test_export_comparisons_preserve_ink_in_both_directions(
    fixtures, tmp_path, filename, page, dpi
):
    from PIL import ImageChops, ImageFilter

    source = fixtures / "exports" / filename
    if not source.exists():
        source = fixtures / "drawings" / filename
    if source.suffix == ".svg":
        target = tmp_path / "plot.hgl"
        target.write_bytes(svg_to_hpgl(source.read_text()))
    else:
        target = tmp_path / "drawing.svg"
        target.write_text(hpgl_to_svg(source.read_bytes(), page_size_mm=page))

    compare_files(source, target, output_dir=tmp_path, page_size_mm=page, dpi=dpi)
    masks = []
    for name in ("before.png", "after.png"):
        with Image.open(tmp_path / name) as image:
            mask = image.convert("L").point(lambda value: 255 if value < 128 else 0)
            assert mask.getbbox()
            masks.append(mask)
    before, after = masks
    # Allow one pixel of antialiasing uncertainty. No stroke may disappear.
    assert ImageChops.subtract(before, after.filter(ImageFilter.MaxFilter(3))).getbbox() is None
    extra = ImageChops.subtract(after, before.filter(ImageFilter.MaxFilter(3)))
    if filename == "cairo-boat.svg":
        # Cairo returns to the start without Z on the hull and both sails.
        # HPGL joins these endpoints. At 10 px/mm a miter can extend 8.75 px.
        for x, y in [(180, 330), (390, 50), (420, 110)]:
            extra.paste(0, (x - 9, y - 9, x + 9, y + 9))
    assert extra.getbbox() is None


@pytest.mark.parametrize("before_suffix", ["svg", "hgl"])
def test_comparison_artifacts_both_directions(fixtures, tmp_path, before_suffix):
    source = tmp_path / f"before.{before_suffix}"
    target = tmp_path / ("after.hgl" if before_suffix == "svg" else "after.svg")
    if before_suffix == "svg":
        source.write_text((fixtures / "line.svg").read_text())
        target.write_bytes(svg_to_hpgl(source.read_text()))
    else:
        source.write_bytes((fixtures / "line.hgl").read_bytes())
        target.write_text(hpgl_to_svg(source.read_bytes()))
    report = compare_files(source, target, output_dir=tmp_path / "comparison", dpi=254)
    assert report["dpi"] == 254
    for filename in (
        "before.png",
        "after.png",
        "side-by-side.png",
        "overlay.png",
        "difference.png",
        "report.json",
    ):
        assert (tmp_path / "comparison" / filename).is_file()
    assert report["different_pixel_fraction"] < 0.1


@pytest.mark.parametrize(
    "wrong",
    [
        b"IN;SP1;PU80,120;PD720,280;PU;",  # mirror
        b"IN;SP1;PU80,280;PD360,120;PU;",  # scale / missing segment
        b"IN;SP1;PU120,280;PD760,120;PU;",  # translation
        b"IN;SP1;PD80,280,720,120;PU;",  # stray connection
    ],
)
def test_comparison_exposes_geometric_defects(fixtures, tmp_path, wrong):
    target = tmp_path / "wrong.hgl"
    target.write_bytes(wrong)
    good = compare_files(
        fixtures / "line.svg", fixtures / "line.hgl", output_dir=tmp_path / "good", dpi=254
    )
    bad = compare_files(fixtures / "line.svg", target, output_dir=tmp_path / "bad", dpi=254)
    assert bad["different_pixel_fraction"] > good["different_pixel_fraction"] + 0.01


def test_preview_does_not_use_converter_geometry(fixtures, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Renderer used converter geometry")

    monkeypatch.setattr("x2cad.hpgl.read_hpgl", forbidden)
    monkeypatch.setattr("x2cad.svg.read_svg", forbidden)
    render_hpgl((fixtures / "line.hgl").read_bytes())
    render_svg((fixtures / "line.svg").read_text())


def test_invalid_render_options(fixtures):
    with pytest.raises(ConversionError):
        render_svg((fixtures / "line.svg").read_text(), dpi=0)
    with pytest.raises(ConversionError):
        render_hpgl((fixtures / "line.hgl").read_bytes(), page_size_mm=(-1, 10))


def test_hpgl_preview_understands_sign_separators_and_empty_sp():
    data = b"INSP1PA40+40PD80+40SP;PA400+400SP1PD440+400;"
    image = Image.open(BytesIO(render_hpgl(data, dpi=254, page_size_mm=(20, 20))))
    assert max(image.getpixel((15, 190))) < 128
    assert max(image.getpixel((105, 100))) < 128
    assert image.getpixel((60, 140)) == (255, 255, 255)


def test_narrow_plot_has_room_for_both_labels(tmp_path):
    source = tmp_path / "vertical.hgl"
    target = tmp_path / "vertical.svg"
    source.write_bytes(b"IN;SP1;PU40,40;PD40,440;PU;")
    target.write_text(hpgl_to_svg(source.read_bytes()))
    report = compare_files(source, target, output_dir=tmp_path, dpi=254)
    assert report["fit_translation_mm"] == pytest.approx([-0.825, -0.825])
    assert report["pixel_size"] == [4, 104]
    with Image.open(tmp_path / "side-by-side.png") as image:
        assert image.width >= 240


def test_circle_preview_preserves_center_and_has_no_spokes():
    data = b"SP1;PU40,200;PD200,200;CI120,90;PR0,-40;PU;"
    image = Image.open(BytesIO(render_hpgl(data, page_size_mm=(10, 10), dpi=254)))
    for location in [(65, 35), (65, 65), (35, 35), (35, 65), (30, 50), (50, 55)]:
        assert max(image.getpixel(location)) < 128
    for location in [(65, 50), (50, 65), (50, 35)]:
        assert image.getpixel(location) == (255, 255, 255)


@pytest.mark.parametrize(
    "command",
    [
        b"AA200,200,180,80",
        b"AR-120,0,180,80",
        b"AT200,320,80,200,80",
        b"RT-120,120,-240,0,80",
    ],
)
def test_hpgl_arc_preview_uses_maximum_chord_angle(command):
    hpgl = b"SP1;PU320,200;PD;" + command + b";PU;"
    image = Image.open(BytesIO(render_hpgl(hpgl, page_size_mm=(10, 10), dpi=254)))
    # 180 degrees requires three chords if each may span at most 80 degrees.
    assert max(image.getpixel((50, 24))) < 128
    assert image.getpixel((50, 20)) == (255, 255, 255)


def test_preview_handles_tiny_arc_and_three_point_degeneracies():
    data = b"SP1;PU320,200;PD;AA200,200,1;PU40,40;PD;AT80,40,120,40;PU200,40;PD;RT80,0,0,0;"
    image = Image.open(BytesIO(render_hpgl(data, page_size_mm=(10, 10), dpi=254)))
    assert max(image.getpixel((20, 90))) < 128
    assert max(image.getpixel((60, 80))) < 128


@pytest.mark.parametrize(
    "setup, physical",
    [
        (b"SC0,100,0,100;PU10,20;PD75,90;", b"PU80,80;PD600,360;"),
        (
            b"IW40,40,400,200;PU80,80;PD;AT360,80,240,80;PR0,40;",
            b"PU80,80;PD40,80;PU400,80;PD240,80,240,120;",
        ),
        (b"RO90;IP;SC0,10,0,10;PU2,2;PD8,8;", b"PU640,80;PD160,320;"),
        (b"IR25,25,75,75;SC0,1,0,1;PU0,0;PD1,1;", b"PU200,100;PD600,300;"),
        (
            b"IP0,0,800,400;SC0,10,0,10;PU5,5;CI2,90;",
            b"PU560,200;PD400,280,240,200,400,120,560,200;",
        ),
        (b"PU40,40;PD80,40;RO90;PR40,0;RO;PR40,0;", b"PU40,40;PD80,40,80,80,120,80;"),
        (b"IP80,40,480,240;SC0,5,0,5;PU0,0;PD3,3;DF;PD400,200;", b"PU80,40;PD320,160,400,200;"),
        (
            b"IW80,40,320,240;PU0,80;PD400,80,400,200,0,200;",
            b"PU80,80;PD320,80;PU320,200;PD80,200;",
        ),
        (b"IP0,0,400,400;SC0,10,0,10;IW2,1,6,9;IP80,0;PU0,5;PD10,5;", b"PU160,200;PD320,200;"),
        (
            b"IW120,0,200,320;PU160,160;CI120,90;",
            b"PU200,240;PD160,280,120,240;PU120,80;PD160,40,200,80;",
        ),
    ],
)
def test_preview_configuration_matches_physical_plot(setup, physical, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Preview reused converter clipping")

    monkeypatch.setattr("x2cad.hpgl.clip_segment", forbidden)

    def render(commands):
        return render_hpgl(b"IN;SP1;" + commands, page_size_mm=(20, 10), dpi=254)

    assert render(setup) == render(physical)


def test_preview_fits_clipped_ink_and_rejects_missing_or_empty_frames():
    data = b"SP1;IW80,40,320,240;PU0,80;PD400,80;"
    assert Image.open(BytesIO(render_hpgl(data, dpi=254))).size == (64, 4)
    with pytest.raises(ConversionError, match="page-size-mm"):
        render_hpgl(b"SP1;RO90;PD40,40;")
    with pytest.raises(ConversionError, match="no drawable"):
        render_hpgl(b"SP1;IW1200,0,1600,200;PU0,40;PD2000,40;", page_size_mm=(20, 10))


@pytest.mark.parametrize(
    "command",
    [
        b"BZ40,240,200,240,200,80,200,-80,360,-80,360,80",
        b"BR0,160,160,160,160,0,0,-160,160,-160,160,0",
    ],
)
def test_hpgl_bezier_preview_independent_of_converter(command, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Preview reused conversion geometry")

    monkeypatch.setattr("x2cad.hpgl.bezier_points", forbidden)
    data = b"SP1;PU40,80;PD;" + command + b";PU;"
    image = Image.open(BytesIO(render_hpgl(data, dpi=254)))
    assert image.size == (84, 64)
    assert max(image.getpixel((22, 2))) < 128
    assert max(image.getpixel((62, 62))) < 128
    assert image.getpixel((22, 32)) == (255, 255, 255)


def test_rounded_rect_preview_four_corners_share_the_same_radius():
    source = svg_document('<rect x="2" y="1" width="16" height="8" rx="4"/>')
    image = Image.open(BytesIO(render_svg(source, dpi=1016)))
    # Each corner crosses the diagonal at 4 / sqrt(2) mm from its center.
    for cx, cy, dx, dy in [
        (240, 200, -1, -1),
        (560, 200, 1, -1),
        (240, 200, -1, 1),
        (560, 200, 1, 1),
    ]:
        ink = [i for i in range(90, 135) if image.getpixel((cx + dx * i, cy + dy * i))[0] < 128]
        assert (min(ink) + max(ink)) / 2 == pytest.approx(113.14, abs=1)


def test_outer_svg_transform_applies_after_viewbox():
    svg = svg_document(
        '<rect x="10" y="2" width="3" height="3" fill="black" stroke="none"/>'
    ).replace("<svg ", '<svg transform="translate(10 0)" ')
    for data in (
        render_svg(svg, dpi=254),
        render_hpgl(svg_to_hpgl(svg), dpi=254, page_size_mm=(20, 10)),
    ):
        with Image.open(BytesIO(data)) as image:
            assert image.getpixel((135, 35)) == (0, 0, 0)
            assert image.getpixel((115, 35)) == (255, 255, 255)
