from collections import Counter
from pathlib import Path

import pytest
from conftest import run

from svg2hpgl import ConversionError, Plot
from svg2hpgl.cli import main
from svg2hpgl.hpgl import interpret, read_hpgl
from svg2hpgl.sections import Program, diff, implicit_id

EXAMPLES = Path(__file__).parents[1] / "examples"
COMMENTED = [p for p in sorted(EXAMPLES.glob("*.hgl")) if b'CO "' in p.read_bytes()]


def sketch(*, leak=False, frame_id=None) -> Plot:
    """Three sections. With `leak`, the last relies on the pen the second one leaves."""
    plot = Plot(100, 60)
    plot.pen(2, color="red")
    plot.comment("Frame", id=frame_id)
    plot.pen(1)
    plot.rect((5, 5), (90, 50))
    plot.comment("Sun", id="sun")
    plot.pen(2)
    plot.circle((70, 40), 8)
    plot.comment("Caption COOLING")  # A comment name inside the text must not split it.
    if not leak:
        plot.pen(1)
    plot.text((50, 10), "COOLING", anchor="bottom")
    return plot


def program(plot: Plot) -> Program:
    return Program.read(plot.hpgl())


def edit(section, old, new):
    assert old in section.text
    return section.text.replace(old, new)


def rebuilt(base: Program, texts) -> Program:
    return Program.read((base.preamble + "".join(texts)).encode("ascii"))


@pytest.mark.parametrize("path", COMMENTED, ids=lambda p: p.name)
def test_examples_read_back_byte_for_byte_and_sections_add_up_to_the_drawing(path):
    data = path.read_bytes()
    sections = Program.read(data)
    assert sections.hpgl() == data
    assert len({s.id for s in sections.sections}) == len(sections.sections) > 0
    whole = Counter(map(repr, read_hpgl(data).items))
    assert whole == Counter(repr(i) for s in sections.sections for i in sections.items(s))
    assert interpret(sections.isolate([]).hpgl()).items == []  # Stubs draw nothing.


def test_sections_carry_title_id_line_and_exact_text():
    sketch_program = program(sketch(frame_id="frame"))
    frame, sun, caption = sketch_program.sections
    assert sketch_program.preamble == "IN;NP4;SP1;PA;PC2,255,0,0;SP2;\n"
    assert (frame.id, frame.title, frame.explicit, frame.line) == ("frame", "Frame", True, 2)
    assert frame.text == 'CO "Frame {#frame}";\nSP1;PU200,200;ER3600,2000;\n'
    assert (sun.id, sun.explicit, sun.stub) == ("sun", True, 'CO "Sun {#sun}";\nSP2;\n')
    assert (caption.id, caption.title, caption.explicit) == (
        "caption-cooling",
        "Caption COOLING",
        False,
    )
    assert caption.draws and "LBCOOLING" in caption.text


def test_implicit_ids_slug_titles_and_stay_unique_in_raw_files():
    assert implicit_id("Section B-B: valves, springs") == "section-b-b-valves-springs"
    assert implicit_id("2026") == "section-2026"
    assert implicit_id("!!!") == "section"
    raw = Program.read(b'IN;SP1;CO "Tree";PU0,0;PD40,0;CO "Tree";PU0,40;PD40,40;CO "x {#tree-2}";')
    assert [s.id for s in raw.sections] == ["tree", "tree-3", "tree-2"]
    with pytest.raises(ConversionError, match="used more than once"):
        Program.read(b'CO "a {#same}";CO "b {#same}";')
    with pytest.raises(ConversionError, match="Invalid section id"):
        Program.read(b'CO "a {#Not_valid}";')


@pytest.mark.parametrize(
    "draw",
    [
        lambda p: p.comment("x", id="Upper"),
        lambda p: p.comment("x", id="12"),
        lambda p: p.comment("x", id=""),
        lambda p: p.comment("x {#manual}"),
        lambda p: (p.comment("Tree"), p.comment("tree!")),
        lambda p: (p.comment("a", id="sun"), p.comment("Sun")),
    ],
)
def test_section_ids_are_valid_and_unique_in_a_plot(draw):
    with pytest.raises(ConversionError):
        draw(Plot(100, 60))


def test_select_by_id_index_or_title_text_in_file_order():
    sections = program(sketch())
    assert [s.id for s in sections.select("sun")] == ["sun"]
    assert [s.id for s in sections.select(3, "FRAME")] == ["frame", "caption-cooling"]
    assert [s.id for s in sections.select("a")] == ["frame", "caption-cooling"]
    for missing in ("nothing", 0, 4, ""):
        with pytest.raises(ConversionError, match="The file has 3 sections"):
            sections.select(missing)


def test_isolated_sections_keep_the_state_they_rely_on():
    leaky = program(sketch(leak=True))
    caption = leaky.sections[2]
    (red,) = {item.pen.rgb for item in leaky.items(caption)}
    assert red == (255, 0, 0)  # The text keeps pen 2, which the sun selected.
    isolated = leaky.isolate([caption])
    assert [s.text == s.stub for s in isolated.sections] == [True, True, False]


def test_stubs_keep_label_terminators_for_later_sections():
    raw = Program.read(b'IN;SP1;CO "Setup";DT@;PU0,0;PD40,0;CO "Label";PU0,40;LBHI@;')
    label = raw.sections[1]
    assert raw.sections[0].stub == 'CO "Setup";\nDT@;\n'
    assert raw.items(label) == read_hpgl(b"IN;SP1;DT@;PU0,40;LBHI@;").items


def test_replace_applies_only_edited_sections_by_id():
    original = program(sketch(frame_id="frame"))
    part = original.isolate(original.select("sun"))
    assert original.replace(part).hpgl() == original.hpgl()
    sun = part.sections[1]
    nudged = rebuilt(part, [part.sections[0].text, edit(sun, "PU2800,1600", "PU2840,1600"), ""])
    result = original.replace(nudged)
    assert [s.text == o.text for s, o in zip(result.sections, original.sections)] == [
        True,
        False,
        True,
    ]
    retitled = Program.read(edit(original.sections[1], "Sun {#sun}", "Big sun {#sun}").encode())
    assert original.replace(retitled).sections[1].title == "Big sun"


@pytest.mark.parametrize(
    ("part", "message"),
    [
        (b'CO "Moon";PU0,0;CI40;', "'moon' is not in the file. If you changed its title"),
        (b'CO "Sun {#sun}";SP3;', "lost all its drawing commands"),
        (b'CO "x {#sun}";PU0,0;CI40;CO "y {#sun}";', "used more than once"),
    ],
)
def test_replace_refuses_unknown_ids_and_edited_stubs(part, message):
    with pytest.raises(ConversionError, match=message):
        program(sketch()).replace(Program.read(part))


def test_diff_reports_changed_added_removed_moved_and_affected_sections():
    base = program(sketch())
    frame, sun, caption = base.sections
    assert diff(base, base) == []
    statuses = {
        (status, s.id)
        for status, s in diff(base, rebuilt(base, [sun.text, frame.text, caption.text]))
    }
    assert statuses in ({("moved", "frame")}, {("moved", "sun")})
    extra = 'CO "Moon";PU0,0;CI40;\n'
    changed = rebuilt(base, [frame.text, edit(sun, "CI320", "CI360"), extra])
    assert [(status, s.id) for status, s in diff(base, changed)] == [
        ("changed", "sun"),
        ("added", "moon"),
        ("removed", "caption-cooling"),
    ]
    leaky = program(sketch(leak=True))
    recolored = rebuilt(
        leaky,
        [leaky.sections[0].text, edit(leaky.sections[1], "SP2", "SP1"), leaky.sections[2].text],
    )
    assert [(status, s.id) for status, s in diff(leaky, recolored)] == [
        ("changed", "sun"),
        ("affected", "caption-cooling"),
    ]


def test_stamp_writes_implicit_ids_into_comments():
    stamped = program(sketch()).stamp()
    assert [s.explicit for s in stamped.sections] == [True, True, True]
    assert stamped.sections[0].text.startswith('CO "Frame {#frame}";')
    assert stamped.stamp().hpgl() == stamped.hpgl()
    assert [s.id for s in stamped.sections] == [s.id for s in program(sketch()).sections]


def test_a_file_without_comments_has_no_sections(capsys, tmp_path):
    path = tmp_path / "plain.hgl"
    path.write_bytes(b"IN;SP1;PU0,0;PD40,40;")
    assert Program.read(path.read_bytes()).sections == ()
    main(["sections", "list", str(path)])
    assert capsys.readouterr().out == "no sections: the file has no CO comments\n"


def test_cli_lists_shows_extracts_replaces_diffs_and_stamps(capsys, tmp_path):
    path, part = tmp_path / "sketch.hgl", tmp_path / "part.hgl"
    path.write_bytes(sketch().hpgl())
    main(["sections", "list", str(path)])
    out = capsys.readouterr().out.splitlines()
    assert out[0].split() == ["#", "id", "line", "bytes", "pens", "ink", "mm", "title"]
    assert out[2].split()[:2] == ["2", "sun"] and out[2].endswith("Sun")
    assert out[3].split()[:2] == ["3", "caption-cooling*"]
    assert out[-1].startswith("* implicit id")
    main(["sections", "show", str(path), "-s", "sun"])
    assert capsys.readouterr().out == program(sketch()).sections[1].text
    main(["sections", "extract", str(path), "-s", "sun", "-o", str(part)])
    assert capsys.readouterr().out == f"wrote {part}\n  sun  Sun\n"
    part.write_text(part.read_text().replace("CI320", "CI360"))
    main(["sections", "replace", str(path), str(part)])
    assert capsys.readouterr().out.splitlines()[1:] == [
        "sections: 1 changed, 2 unchanged",
        "  changed  sun  Sun",
    ]
    assert b"CI360" in path.read_bytes()
    stamped = tmp_path / "stamped.hgl"
    main(["sections", "stamp", str(path), "-o", str(stamped)])
    assert capsys.readouterr().out.splitlines()[1] == "sections: 2 changed, 1 unchanged"
    main(["sections", "diff", str(path), str(stamped)])
    assert capsys.readouterr().out.splitlines()[0] == "sections: 2 changed, 1 unchanged"


def test_cli_section_errors_leave_files_unchanged(tmp_path):
    path, part = tmp_path / "sketch.hgl", tmp_path / "part.hgl"
    path.write_bytes(sketch().hpgl())
    part.write_bytes(b'CO "Sun {#sun}";SP3;')
    result = run("sections", "replace", path, part)
    assert result.returncode == 1 and "lost all its drawing commands" in result.stderr
    assert path.read_bytes() == sketch().hpgl()
    result = run("sections", "show", path, "-s", "moon")
    assert result.returncode == 1 and "No section matches 'moon'" in result.stderr


@pytest.mark.preview
def test_render_highlights_the_selection_over_the_faded_drawing(capsys, tmp_path):
    Image = pytest.importorskip("PIL.Image")
    path = tmp_path / "sketch.hgl"
    path.write_bytes(sketch().hpgl())
    for name, flag in (("highlight", []), ("isolated", ["--isolate"])):
        output = str(tmp_path / f"{name}.png")
        main(["sections", "render", str(path), "-s", "sun", "-o", output, *flag])
    highlight = Image.open(tmp_path / "highlight.png").convert("RGB")
    isolated = Image.open(tmp_path / "isolated.png").convert("RGB")
    assert all(a > b for a, b in zip(highlight.size, isolated.size))  # The sheet's frame.
    colors = {color for _, color in highlight.getcolors(1 << 24)}
    assert any(r > 200 and g < 60 and b < 60 for r, g, b in colors)  # The red sun.
    assert not any(max(c) < 50 for c in colors)  # The black frame is faded.
    empty = tmp_path / "empty.hgl"
    empty.write_bytes(b'IN;SP1;CO "Heading";CO "Line";PU0,0;PD40,0;')
    with pytest.raises(SystemExit):
        main(["sections", "render", str(empty), "-s", "heading", "-o", str(tmp_path / "x.png")])
    assert "draw nothing" in capsys.readouterr().err


@pytest.mark.preview
def test_draw_reports_which_sections_a_redraw_changed(tmp_path):
    script = tmp_path / "sketch.py"

    def draw(right):
        script.write_text(
            "from svg2hpgl import Plot\nplot = Plot(40, 20)\n"
            f"plot.comment('Line', id='line')\nplot.line((5, 5), ({right}, 5))\n"
            "plot.comment('Dot')\nplot.circle((20, 15), 2)\n"
        )
        result = run("draw", script, "--dpi", 50)
        assert result.returncode == 0, result.stderr
        return result.stdout.splitlines()

    assert not any(line.startswith("sections:") for line in draw(30))
    assert draw(30)[3] == "sections: 2 unchanged"
    assert draw(35)[3:5] == ["sections: 1 changed, 1 unchanged", "  changed  line  Line"]
