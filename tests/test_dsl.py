import math
from io import BytesIO
from pathlib import Path

import pytest
from conftest import run

from x2cad import ConversionError, Plot
from x2cad.geometry import Fill, Pen, Trace
from x2cad.hpgl import read_hpgl

DRAWINGS = Path(__file__).parent / "fixtures" / "drawings"
HEADER, FOOTER = "IN;SP1;PA;", "PU;SP0;\n"


def body(plot: Plot) -> str:
    program = plot.hpgl().decode("ascii")
    assert program.startswith(HEADER) and program.endswith(FOOTER)
    return program.removeprefix(HEADER).removesuffix(FOOTER)


def drawing(draw) -> Plot:
    plot = Plot(100, 60)
    draw(plot)
    return plot


@pytest.mark.parametrize(
    ("draw", "expected"),
    [
        (lambda p: p.line((1, 2), (3, 4.5)), "PU40,80;PD120,180;PU;"),
        (
            lambda p: p.polygon([(0, 0), (10, 0), (5, 5)], fill=True),
            "PU0,0;PM0;PD400,0,200,200;PM2;FP;EP;",
        ),
        (
            lambda p: p.polygon([(0, 0), (10, 0), (5, 5)], fill=True, outline=False),
            "PU0,0;PM0;PD400,0,200,200;PM2;FP;",
        ),
        (lambda p: p.rect((10, 10), (20, -5)), "PU400,400;ER800,-200;"),
        (lambda p: p.rect((10, 10), (20, 5), fill=True), "PU400,400;RR800,200;ER800,200;"),
        (lambda p: p.circle((50, 30), 10), "PU2000,1200;CI400;"),
        (lambda p: p.circle((50, 30), 10, fill=True), "PU2000,1200;PM0;CI400;PM2;FP;EP;"),
        (lambda p: p.arc((50, 30), 10, 90, -90), "PU2000,1600;PD;AA2000,1200,-90;PU;"),
        (
            lambda p: p.wedge((50, 30), 10, 0, 45, fill=True),
            "PU2000,1200;WG400,0,45;EW400,0,45;",
        ),
        (
            lambda p: p.bezier((0, 0), (1, 2), (3, 2), (4, 0)),
            "PU0,0;PD;BZ40,80,120,80,160,0;PU;",
        ),
        (
            lambda p: p.text((10, 20), "Hi!", size=5, anchor="center", angle=90),
            "SI0.35,0.5;LO5;DI0,1;PU400,800;LBHi!\x03;",
        ),
    ],
)
def test_each_shape_emits_native_commands_in_plotter_units(draw, expected):
    assert body(drawing(draw)) == expected


def test_comments_label_sections_on_their_own_lines():
    plot = Plot(100, 60)
    plot.comment("Ground")
    plot.line((1, 2), (3, 4.5))
    plot.comment("Sun with rays")
    plot.comment("Sun body")
    plot.circle((50, 30), 10)
    assert body(plot) == (
        '\nCO "Ground";\nPU40,80;PD120,180;PU;\nCO "Sun with rays";\nCO "Sun body";\n'
        "PU2000,1200;CI400;"
    )
    plain = Plot(100, 60)
    plain.line((1, 2), (3, 4.5))
    plain.circle((50, 30), 10)
    assert read_hpgl(plot.hpgl()).items == read_hpgl(plain.hpgl()).items


def test_fill_styles_apply_to_later_fills():
    plot = Plot(100, 60)
    plot.fill_style("hatch", spacing=1.5)
    plot.rect((10, 10), (20, 10), fill=True, outline=False)
    plot.fill_style("crosshatch", spacing=2, angle=45)
    plot.fill_style("solid")
    plot.circle((50, 30), 5, fill=True, outline=False)
    assert body(plot) == (
        "FT3,60,0;PU400,400;RR800,400;FT4,80,45;FT1;PU2000,1200;PM0;CI200;PM2;FP;"
    )
    *hatched, solid = read_hpgl(plot.hpgl()).items
    # Horizontal lines at 10.5, 12, ..., 19.5 mm cross the 10 mm tall rectangle.
    assert sorted(line.points[0][1] for line in hatched) == [10.5 + 1.5 * i for i in range(7)]
    assert all(isinstance(line, Trace) for line in hatched)
    assert isinstance(solid, Fill)


def test_output_reads_back_as_the_drawn_geometry():
    plot = Plot(100, 60)
    plot.line((1, 2), (3, 4.5))
    assert read_hpgl(plot.hpgl()).items[0].points == ((1, 2), (3, 4.5))
    plot = Plot(100, 60)
    plot.circle((50, 30), 10, fill=True)
    drawn = read_hpgl(plot.hpgl())
    assert [type(item) for item in drawn.items] == [Fill, Trace]
    # The outline's ink extends half the 0.35 mm pen width beyond the radius.
    ink = drawn.ink_frame()
    assert [round(v, 6) for v in (ink.x, ink.y, ink.width, ink.height)] == [
        39.825,
        19.825,
        20.35,
        20.35,
    ]


def test_text_is_anchored_at_its_position():
    plot = Plot(100, 60)
    plot.text((50, 30), "Hello, plot!", size=5, anchor="center")
    ink = read_hpgl(plot.hpgl()).ink_frame()
    assert math.isclose(ink.x + ink.width / 2, 50, abs_tol=1)
    assert math.isclose(ink.y + ink.height / 2, 30, abs_tol=1)
    assert math.isclose(ink.width, 12 * 0.7 * 5, abs_tol=3)


def test_pens_set_color_and_width_and_size_the_palette():
    plot = Plot(100, 60)
    plot.pen(2, color="red", width=0.5)
    plot.line((0, 0), (10, 0))
    plot.pen(3, color=(255, 136, 0))
    plot.pen(3, color="#f80")
    program = plot.hpgl().decode()
    assert program.startswith("IN;NP4;SP1;PA;PC2,255,0,0;PW0.5,2;SP2;")
    assert program.count("PC3,255,136,0;") == 2
    assert read_hpgl(plot.hpgl()).items[0].pen == Pen((255, 0, 0), 0.5, 2)
    plot.pen(9)
    assert plot.hpgl().startswith(b"IN;NP16;")


@pytest.mark.parametrize(
    "draw",
    [
        lambda p: p.line((0, 0)),
        lambda p: p.line((0, 0), (1,)),
        lambda p: p.line((0, 0), ("a", 1)),
        lambda p: p.polygon([(0, 0), (1, 1)]),
        lambda p: p.circle((0, 0), 0),
        lambda p: p.circle((0, 0), math.nan),
        lambda p: p.circle((0, 0), 1, outline=False),
        lambda p: p.rect((0, 0), (0, 5)),
        lambda p: p.arc((0, 0), 1, 0, 0),
        lambda p: p.arc((0, 0), 1, 0, 400),
        lambda p: p.wedge((0, 0), 1, 0, -361),
        lambda p: p.bezier((0, 0), (1, 1), (2, 2)),
        lambda p: p.bezier((0, 0), (1, 1), (2, 2), (3, 3), (4, 4)),
        lambda p: p.text((0, 0), "x²"),
        lambda p: p.text((0, 0), "a\xa0b"),
        lambda p: p.text((0, 0), ""),
        lambda p: p.text((0, 0), "a\nb"),
        lambda p: p.text((0, 0), "a", anchor="middle"),
        lambda p: p.text((0, 0), "a", size=1e-6),
        lambda p: p.pen(0),
        lambda p: p.pen(256),
        lambda p: p.pen(True),
        lambda p: p.pen(2, color="transparent"),
        lambda p: p.pen(2, color="nope"),
        lambda p: p.pen(2, color=(300, 0, 0)),
        lambda p: p.pen(2, width=0),
        lambda p: p.fill_style("dots"),
        lambda p: p.fill_style("hatch", spacing=0),
        lambda p: p.line((0, 0), (1e9, 0)),
        lambda p: p.comment(""),
        lambda p: p.comment('say "hi"'),
        lambda p: p.comment("café"),
        lambda p: p.comment("two\nlines"),
    ],
)
def test_invalid_arguments_fail_at_the_call(draw):
    with pytest.raises(ConversionError):
        draw(Plot(100, 60))


def test_page_must_be_positive_and_plot_must_draw():
    with pytest.raises(ConversionError):
        Plot(0, 10)
    with pytest.raises(ConversionError, match="no drawable geometry"):
        Plot(10, 10).hpgl()


def test_summary_reports_bounds_and_ink_outside_the_page():
    plot = Plot(20, 10)
    plot.line((5, 5), (15, 5))
    assert plot.summary() == ("8 commands, 41 bytes\npage 20 × 10 mm; ink x 4.8–15.2, y 4.8–5.2 mm")
    plot.line((-1, 5), (25, 12))
    assert plot.summary().splitlines()[2:] == [
        "WARNING: ink extends 1.2 mm past the left edge",
        "WARNING: ink extends 5.2 mm past the right edge",
        "WARNING: ink extends 2.2 mm past the top edge",
    ]


def test_draw_reports_script_errors_with_a_traceback(tmp_path):
    script = tmp_path / "broken.py"
    script.write_text("from x2cad import Plot\nplot = Plot(20, 10)\nplot.circle((5, 5), -1)\n")
    result = run("draw", script)
    assert result.returncode == 1
    assert "Traceback" in result.stderr
    assert f'File "{script}", line 3' in result.stderr
    assert "radius must be a positive number" in result.stderr
    assert not (tmp_path / "broken.hgl").exists()


@pytest.mark.preview
def test_draw_lets_a_script_import_a_module_next_to_it(tmp_path):
    (tmp_path / "shared_size.py").write_text("SIZE = (30, 20)\n")
    script = tmp_path / "part.py"
    script.write_text(
        "from shared_size import SIZE\nfrom x2cad import Plot\n"
        "plot = Plot(*SIZE)\nplot.line((5, 5), (25, 15))\n"
    )
    result = run("draw", script)
    assert result.returncode == 0, result.stderr
    assert "page 30 × 20 mm" in result.stdout


def test_draw_requires_a_plot_variable(tmp_path):
    script = tmp_path / "empty.py"
    script.write_text("drawing = 1\n")
    result = run("draw", script)
    assert result.returncode == 1
    assert "must assign a Plot to a variable named plot" in result.stderr
    assert run("draw", script, "-o", script).returncode == 1


@pytest.mark.preview
def test_draw_writes_hpgl_previews_and_summary(tmp_path):
    Image = pytest.importorskip("PIL.Image")
    output = tmp_path / "house.hgl"
    result = run("draw", DRAWINGS / "house.py", "-o", output, "--dpi", 100)
    assert result.returncode == 0, result.stderr
    assert output.read_bytes() == (DRAWINGS / "house.hgl").read_bytes()
    assert "page 120 × 80 mm" in result.stdout
    assert "WARNING" not in result.stdout
    # 120 × 80 mm at 100 DPI, and the grid adds 64 × 40 pixels of axis margins.
    assert Image.open(tmp_path / "house.png").size == (472, 315)
    assert Image.open(tmp_path / "house-grid.png").size == (536, 355)


@pytest.mark.preview
def test_comments_do_not_change_the_preview():
    from x2cad import render_hpgl

    plain, commented = Plot(20, 10), Plot(20, 10)
    commented.comment("Line across the page")
    for plot in (plain, commented):
        plot.line((2, 5), (18, 5))
    assert render_hpgl(commented.hpgl(), dpi=100) == render_hpgl(plain.hpgl(), dpi=100)


@pytest.mark.preview
def test_grid_lines_lie_under_the_ink_at_their_millimeter_positions():
    Image = pytest.importorskip("PIL.Image")
    from x2cad import render_hpgl

    plot = Plot(20, 10)
    plot.line((2, 5), (18, 5))
    image = Image.open(
        BytesIO(render_hpgl(plot.hpgl(), dpi=254, page_size_mm=plot.page, grid_mm=5))
    )
    left, top = 48, 12  # Axis margins; 254 DPI is 10 pixels per millimeter.
    assert image.size == (48 + 200 + 16, 12 + 100 + 28)
    assert image.getpixel((left, top + 20)) == (143, 166, 200)  # Every fifth line is darker.
    assert image.getpixel((left + 50, top + 20)) == (211, 220, 234)  # x = 5 mm
    assert image.getpixel((left + 100, top + 20)) == (211, 220, 234)  # x = 10 mm
    assert image.getpixel((left + 120, top)) == (211, 220, 234)  # y = 10 mm
    assert image.getpixel((left + 75, top + 20)) == (255, 255, 255)
    assert image.getpixel((left + 50, top + 50)) == (0, 0, 0)  # Ink covers the grid.
    with pytest.raises(ConversionError):
        render_hpgl(plot.hpgl(), page_size_mm=plot.page, grid_mm=0)
