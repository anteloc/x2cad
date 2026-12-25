from x2cad import Plot
from x2cad import drafting as d


def warnings(plot: Plot) -> list[str]:
    return [line for line in plot.summary().splitlines() if line.startswith("WARNING")]


def test_overlapping_text_names_both_sections():
    plot = Plot(100, 60)
    plot.comment("Labels", id="labels")
    plot.text((10, 10), "SHAFT", size=3)
    plot.comment("Notes", id="notes")
    plot.text((14, 11), "KEY", size=3)
    plot.text((40, 10), "CLEAR", size=3)
    assert warnings(plot) == [
        'WARNING: text "SHAFT" in labels overlaps "KEY" in notes at x 10.3, y 10.2 mm'
    ]


def test_text_crossed_by_lines_names_the_sections_that_draw_them():
    plot = Plot(100, 60)
    plot.comment("Axis", id="axis")
    plot.line_type("center")
    plot.line((5, 21), (95, 21))
    plot.comment("Dimensions", id="dims")
    plot.text((40, 20), "M20", size=2.5)  # The axis runs through it.
    plot.text((40, 23), "CLEAR", size=2.5)  # Above the axis.
    assert warnings(plot) == [
        'WARNING: text "M20" in dims is crossed by lines of axis at x 42.6, y 21.0 mm'
    ]


def test_rotated_text_is_checked_along_its_direction():
    plot = Plot(100, 60)
    plot.text((50, 10), "VERTICAL", size=2.5, angle=90)
    plot.line((40, 15), (60, 15))  # Through the text.
    plot.line((52.5, 5), (52.5, 40))  # Alongside it, clear on the right.
    found = warnings(plot)
    assert found == ['WARNING: text "VERTICAL" is crossed by lines at x 48.8, y 15.0 mm']


def test_drafting_annotations_do_not_flag_themselves():
    plot = Plot(200, 120)
    d.pens(plot)
    view = d.View(plot, (40, 60), 1)
    view.chain([(0, 0), (30, 0), (70, 0)], -10)
    view.linear((0, 0), (0, 30), -8, axis="y")
    view.radius((100, 20), 15, angle=135)
    view.diameter((100, 20), 10, angle=45)
    view.leader((10, 10), (20, 40), "4 X Ø10")
    view.balloons([(1, (5, 5)), (12, (30, 5)), (3, (60, 5))], y=110)
    assert warnings(plot) == []


def test_crossing_leaders_and_dimension_lines_are_reported():
    plot = Plot(200, 120)
    view = d.View(plot, (40, 40), 1)
    plot.comment("Notes", id="notes")
    view.leader((0, 0), (60, 50), "A")
    view.leader((40, 0), (20, 50), "B")
    plot.comment("Dimensions", id="dims")
    view.linear((0, 2), (60, 2), 0, axis="x")  # Across both leaders.
    found = warnings(plot)
    assert "WARNING: leaders cross in notes at x 50.0, y 45.0 mm" in found
    assert any(
        w.startswith("WARNING: a leader and a dimension cross in notes and dims") for w in found
    )


def test_text_too_close_in_tone_to_the_fill_under_it_is_reported():
    plot = Plot(100, 60)
    plot.pen(8, color="#1f2a33")
    plot.rect((10, 10), (40, 20), fill=True, outline=False)
    plot.pen(9, color="#f0c040")
    plot.rect((60, 10), (30, 20), fill=True, outline=False)
    plot.pen(1)
    plot.comment("Dimensions", id="dims")
    plot.text((30, 20), "744", size=2.5, anchor="center")  # Black on nearly black.
    plot.text((75, 20), "703", size=2.5, anchor="center")  # Black on yellow.
    plot.text((30, 45), "350", size=2.5, anchor="center")  # Black on white.
    plot.pen(2, color="white")
    plot.text((30, 14), "R", size=2.5, anchor="center")  # White on nearly black.
    assert warnings(plot) == [
        'WARNING: text "744" in dims is hard to read on the color under it at x 30.0, y 20.0 mm'
    ]


def test_small_text_is_counted_per_section():
    plot = Plot(100, 60)
    plot.comment("Table", id="table")
    plot.text((5, 50), "A", size=1.5)
    plot.text((5, 40), "B", size=1.6)
    plot.comment("Note", id="note")
    plot.text((5, 30), "C", size=1.7)
    plot.text((5, 20), "D", size=1.8)
    assert warnings(plot) == [
        "WARNING: 2 texts in table are below 1.8 mm high (smallest 1.5 mm)",
        "WARNING: 1 text in note is below 1.8 mm high (smallest 1.7 mm)",
    ]


def test_long_lists_of_warnings_are_cut_short():
    plot = Plot(200, 60)
    for i in range(25):
        plot.text((5 + i * 7, 10), "X", size=1)
        plot.comment(f"Part {i}")
    found = warnings(plot)
    assert len(found) == 21 and found[-1] == "WARNING: and 5 more drawing warnings"
