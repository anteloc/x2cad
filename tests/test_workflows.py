"""Public drawing entry points and the installed starter scripts."""

import json
from pathlib import Path

import pytest

from x2cad import ConversionError, Plot
from x2cad import drafting as d
from x2cad.architecture import Building, Opening, Plan
from x2cad.cli import TEMPLATES, main
from x2cad.geometry import Frame
from x2cad.sections import Program, diff


@pytest.mark.parametrize("name", sorted(p.stem for p in TEMPLATES.glob("*.py")))
def test_starter(name, tmp_path, monkeypatch, capsys):
    if name in {"photo", "measured", "survey"}:
        for module in ("scipy", "shapely", "PIL", "joblib"):
            pytest.importorskip(module)
        from x2cad import photo, survey

        for module in (survey, photo):
            monkeypatch.setattr(module, "CACHE", tmp_path / "cache")
    if name == "assembly":
        pytest.importorskip("build123d")
    if name in {"bricks", "steps", "mechanism"}:
        pytest.importorskip("shapely")
        from x2cad._vendor import ldraw2svg

        if not ldraw2svg.find_ldraw_dir(None):
            pytest.skip("Needs the LDraw library")
    monkeypatch.chdir(tmp_path)
    main(["init", name, "--template", name])
    folder = Path("out", name)
    scripts = sorted(map(str, folder.glob("*.py")))
    assert len(scripts) == (5 if name == "building" else 1)
    capsys.readouterr()
    main(["draw", "--check", "--json", *scripts])
    reports = json.loads(capsys.readouterr().out)
    for result in reports if isinstance(reports, list) else [reports]:
        assert result["warnings"] == []
        assert result["sections"] and result["commands"]
        assert result["outputs"] == []
        assert result["timings_ms"]["total"] > 0
    assert not list(folder.glob("*.png"))
    assert not list(folder.glob("*.hgl"))
    if name in {"measured", "survey"}:
        main(["draw", "--check", "--json", *scripts])
        cache = json.loads(capsys.readouterr().out)["cache"]
        assert cache["survey_hits" if name == "survey" else "calibration_hits"] == 1


def test_init_preserves_existing_work(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    main(["init", "demo"])
    source = Path("out/demo/demo.py")
    source.write_text("existing work")
    for name in ("demo", "../escape", "a/b"):
        with pytest.raises(SystemExit):
            main(["init", name])
    assert source.read_text() == "existing work"


@pytest.mark.preview
def test_modes_and_failed_batch(tmp_path, monkeypatch, capsys):
    from PIL import Image

    monkeypatch.chdir(tmp_path)
    main(["init", "floor", "--template", "plan"])
    path = Path("out/floor/floor.py")
    target = path.with_suffix(".png")
    capsys.readouterr()
    main(["draw", str(path), "--draft", "--json"])
    report = json.loads(capsys.readouterr().out)
    with Image.open(target) as image:
        assert max(image.size) <= 1501
    assert report["outputs"] == [str(path.with_suffix(".hgl")), str(target)]
    old = target.read_bytes()
    bad = tmp_path / "bad.py"
    bad.write_text('print("script output")')
    with pytest.raises(SystemExit):
        main(["draw", str(path), str(bad), "--json"])
    report = json.loads(capsys.readouterr().out)
    assert report["script"] == str(bad) and "plot" in report["error"]
    assert target.read_bytes() == old
    main(["draw", str(path), "--final"])
    with Image.open(target) as image:
        assert max(image.size) == 3000
    assert not path.with_name("floor-grid.png").exists()


def test_centred_views_and_dimensions():
    plot = Plot(200, 100)
    frames = d.cells(Frame(0, 0, 200, 100), 2, 2, gap=10)
    assert frames[0] == Frame(0, 55, 95, 45)
    view = d.fit(plot, frames[0], (0, 0, 900, 450))
    assert view.scale == 0.1
    assert view(450, 225) == pytest.approx((47.5, 77.5))
    with pytest.raises(ConversionError):
        d.fit(plot, frames[0], (0, 0, 900, 450), scale=1)
    model = Building(8000, 4000, (3400, 3200))
    assert model.levels == (0, 3400, 6600)
    plan = Plan(plot, (10, 10), 1 / 50)
    assert plan.room("ROOM", (0, 0), (4000, 3000)) == 12
    with pytest.raises(ConversionError, match="overlap"):
        plan.wall((0, 0), (4000, 0), openings=[Opening(800, 900), Opening(600, 800)])
    with pytest.raises(ConversionError, match="fit"):
        model.elevation(plan, windows=[(7900, 900)])


def test_relative_sections_and_dependent_extraction(tmp_path):
    raw = b'IN;SP1;PU40,40;CO "First";PD80,40;CO "Next";PR40,0;PU;'
    program = Program.read(raw)
    assert program.items(program.sections[1])[0].points == ((2, 1), (3, 1))
    changed = Program.read(raw.replace(b"PD80", b"PD120"))
    assert [s for s, _ in diff(program, changed)] == ["changed", "affected"]
    source = tmp_path / "in.hgl"
    source.write_bytes(raw)
    out = tmp_path / "part.hgl"
    with pytest.raises(SystemExit):
        main(["sections", "extract", str(source), "-s", "next", "-o", str(out)])
    assert not out.exists()


def test_polygon_paint_uses_geometry_from_earlier_sections():
    p = Program.read(b'IN;SP1;CO "Shape";PU0,0;PM0;PD400,0,400,400;PM2;CO "Paint";FP;')
    assert not p.items(p.sections[0])
    assert len(p.items(p.sections[1])) == 1


def test_compile_invalidates_after_edits():
    plot = Plot(30, 30)
    plot.line((2, 2), (4, 4))
    first = plot._compile()[1]
    plot.summary()
    assert plot._compile()[1] is first
    plot.line((3, 3), (50, 50))
    assert "past the right" in plot.summary()


def test_agent_evaluations_cover_starters_and_keep_failures():
    import runpy

    tools = Path(__file__).parents[1] / "tools"
    evaluation = runpy.run_path(str(tools / "agent_eval.py"))
    assert set(evaluation["CASES"]) == {p.stem for p in TEMPLATES.glob("*.py")}
    summary = evaluation["summarize"](
        [
            {"case": "survey", "completed": True, "accepted": True, "seconds": 40},
            {"case": "survey", "completed": False, "accepted": False, "seconds": 600},
            {"case": "survey", "completed": True, "accepted": False, "seconds": 1},
        ]
    )
    assert summary["survey"] == {
        "trials": 3,
        "completed": 2,
        "accepted": 1,
        "medians": {"seconds": 40},
    }


def test_bare_pen_down_owns_a_dot_but_only_the_next_move_owns_a_line():
    raw = b'IN;SP1;CO "Start";PU40,40;PD;CO "End";'
    dot = Program.read(raw + b"PU;")
    assert [key for key, item in dot.drawn()] == ["start"]
    line = Program.read(raw + b"PA120,40;PU;")
    assert [key for key, item in line.drawn()] == ["end"]


def test_batches_isolate_local_imports(tmp_path, capsys):
    scripts = []
    for width in (20, 40):
        folder = tmp_path / str(width)
        folder.mkdir()
        (folder / "geometry_helper.py").write_text(f"width={width}")
        script = folder / "draw.py"
        script.write_text(
            "from geometry_helper import width\nfrom x2cad import Plot\nplot=Plot(width,10)\nplot.line((1,1),(3,3))"
        )
        scripts.append(str(script))
    main(["draw", *scripts, "--check", "--json"])
    assert [row["page_mm"] for row in json.loads(capsys.readouterr().out)] == [[20, 10], [40, 10]]


@pytest.mark.preview
def test_draft_renderer_preserves_color_and_openings(tmp_path):
    from PIL import Image

    script = tmp_path / "shape.py"
    script.write_text("""from x2cad import Plot
plot=Plot(20,10)
plot.pen(1,color=(32,70,200))
plot.polygon([(1,1),(10,1),(10,9),(1,9)],holes=[[(3,3),(7,3),(7,6),(3,6)]],fill=True)
""")
    main(["draw", str(script), "--draft", "--dpi", "254"])
    with Image.open(script.with_suffix(".png")) as image:
        assert image.getpixel((20, 20)) == (32, 70, 200)
        assert image.getpixel((50, 50)) == (255, 255, 255)
        assert image.getpixel((150, 50)) == (255, 255, 255)
