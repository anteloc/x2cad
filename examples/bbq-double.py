"""Double-grid flat-pack BBQ: the assembly on an A2 sheet, from the 3D model in bbq_model.py.

A 700 x 400 mm BBQ of 3 mm steel with two grids, one above the other, in the footprint of the
single-grid original. Views are projected with hidden-line removal, and the dimensions come from
the model's own points, so they agree with every view.
Run: uv run --extra preview --extra cad svg2hpgl draw examples/bbq-double.py
"""

import sys
from pathlib import Path

# `draw` does not put the script's folder on the path, so the model is found explicitly.
sys.path.insert(0, str(Path(__file__).parent))

from bbq_model import (
    GAP,
    PANEL_W,
    RAIL_TAB,
    ROWS,
    V_FLOOR,
    V_RIM,
    Z_LOW,
    Z_UP,
    assembly,
    exploded,
    parts,
)
from build123d import Compound

from svg2hpgl import Plot, cad
from svg2hpgl import drafting as d

built = parts(2)
PARTS = [(Compound(shapes), None) for shapes in built.values()]  # 3 mm cuts are not hatched.
CUT_Z = 400  # The plan cut passes through the side rails, under the upper grid.
CUT_Y = 110  # The cross cut passes through a rib between two rows of slots.

plot = Plot(594, 420)  # A2 landscape.
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame, centring marks and zones", id="sheet")
sheet = d.sheet(plot)

# First-angle layout: the top view below the front view, the view from the left on its right.
front = d.View(plot, (110, 290), 1 / 5)
top = d.View(plot, (110, 170), 1 / 5)
side = d.View(plot, (290, 290), 1 / 5)  # Section A-A, seen from the left.
plan = d.View(plot, (290, 170), 1 / 5)  # Section B-B.
cross = d.View(plot, (490, 105), 1 / 5)  # Section C-C, across the width.
iso = d.View(plot, (490, 285), 1 / 8)
F, T, L = "front", "top", "left"
ISO = ((1, 1, -1), (0, 0, 1))  # From the front, left and above.


def at(point, look):
    return cad.project(point, look)


plot.comment("Front view: end plate face with hidden lines", id="front")
cad.view(front, assembly(2), F)

plot.comment("Front view: cutting planes A-A and B-B, dimensions and title", id="front-dims")
front.cutting_plane(at((0, 0, -30), F), at((0, 0, 495), F), "A", look="right")
front.cutting_plane(at((-230, 0, CUT_Z), F), at((230, 0, CUT_Z), F), "B", look="right")
front.linear(at((-200, 0, 0), F), at((200, 0, 0), F), -20, axis="x", at=0.25)
front.chain([at((200, 0, z), F) for z in (0, Z_LOW, Z_UP, 450)], 24, axis="y")
front.linear(at((200, 0, 0), F), at((200, 0, 450), F), 40, axis="y")
front.title((70, 258), "FRONT VIEW")

plot.comment("Top view: both grids, without hidden lines", id="top")
cad.view(top, assembly(2), T, hidden=False)

plot.comment("Top view: dimensions and title", id="top-dims")
top.cutting_plane(at((-225, CUT_Y, 0), T), at((225, CUT_Y, 0), T), "C", look="left")
top.linear(at((-200, -350, 0), T), at((200, -350, 0), T), -14, axis="x")
top.chain([at((-200, y, 0), T) for y in (-350, -310, 310, 350)], -20, axis="y")
top.linear(at((200, -350, 0), T), at((200, 350, 0), T), 22, axis="y")
top.title((70, 72), "TOP VIEW")


plot.comment("Section A-A: cut at X = 0, looking from the left", id="section-a")
cad.section(side, PARTS, L, 0)

plot.comment("Section A-A: dimensions and title", id="section-a-dims")
side.linear(at((0, 350, 0), L), at((0, -350, 0), L), -14, axis="x")
side.chain([at((0, y, 450), L) for y in (350, 310, -310, -350)], 12, axis="x")
side.chain([at((0, -350, z), L) for z in (0, V_FLOOR, V_RIM)], 14, axis="y")
side.title((230, 258), "SECTION A-A")

plot.comment("Section B-B: plan cut through the side rails, under the upper grid", id="section-b")
cad.section(plan, PARTS, T, -CUT_Z)  # `at` counts along the view direction, which points down.

plot.comment("Section B-B: dimensions and title", id="section-b-dims")
plan.linear(at((-200, -350, 0), T), at((200, -350, 0), T), -14, axis="x")
plan.title((250, 72), "SECTION B-B")

plot.comment("Section C-C: cut at Y = 110 through a rib, looking from the front", id="section-c")
cad.section(cross, PARTS, F, CUT_Y)

plot.comment("Section C-C: dimensions and title", id="section-c-dims")
cross.linear(at((-180, CUT_Y, Z_UP), F), at((180, CUT_Y, Z_UP), F), 14, axis="x")
cross.title((450, 86), "SECTION C-C")

plot.comment("Exploded isometric view, without hidden lines", id="iso")
EXPLODED = exploded()
cad.view(iso, [shape for group in EXPLODED.values() for shape in group], ISO, hidden=False)

plot.comment("Exploded isometric view: item balloons and title", id="iso-balloons")
iso.balloons([(3, at((67, 0, 800), ISO)), (4, at((-181.5, 0, 657), ISO))], x=570)
iso.balloons([(1, at((120, -480, 40), ISO)), (2, at((-120, -300, 227), ISO))], y=243)
iso.title((430, 230), "EXPLODED VIEW", "NOT TO SCALE ALONG THE EXPLOSION AXES")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM. GENERAL TOLERANCES ISO 2768-M.",
    "2. STEEL SHEET 3 MM, LASER CUT. DEBURR AND BREAK SHARP EDGES.",
    "3. ONLY 700 X 400 X 3 ARE KNOWN: ALL OTHER SIZES ARE NOMINAL.",
    "4. GRID TABS PASS THROUGH 3.6 MM SLOTS IN THE END PLATES.",
    "5. SIDE RAILS CARRY THE LONG EDGES OF THE UPPER GRID.",
    f"6. UPPER LEVEL {GAP} MM ABOVE THE LOWER ONE: IT COOKS SLOWER.",
    "7. COOKING AREA 2 X 0.28 = 0.56 M2 (ORIGINAL 0.28 M2).",
    "8. STAG LOGO ENGRAVING NOT SHOWN.",
]
for i, line in enumerate(notes):
    plot.text((215, 62 - 5 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Title block", id="title-block")
block = d.title_block(
    plot,
    sheet.frame,
    "DOUBLE-GRID FLAT-PACK BBQ",
    {
        "DRAWING NO.": "EX-BBQ-001",
        "SCALE": "1:5, ISO 1:8",
        "SHEET": "1 OF 2",
        "REVISION": "A",
        "DATE": "2026-12-16",
        "DRAWN": "SVG2HPGL",
        "UNITS": "MM",
    },
    subtitle="ASSEMBLY: 700 X 400 MM, TWO GRIDS, 3 MM STEEL",
)

plot.comment("Parts list", id="parts-list")
d.table(
    plot,
    (block.x, block.y + block.height + 30),
    [("ITEM", 14, "center"), ("QTY", 12, "center"), ("DESCRIPTION", 98), ("MATERIAL", 56)],
    [
        ["1", "2", "END PLATE 400 X 450 X 3", "STEEL SHEET 3 MM"],
        ["2", "2", f"TROUGH PANEL 640 X {PANEL_W:.0f} X 3", "STEEL SHEET 3 MM"],
        ["3", "2", f"GRID 700 X 400 X 3, {3 * ROWS} SLOTS", "STEEL SHEET 3 MM"],
        ["4", "2", f"SIDE RAIL {2 * RAIL_TAB[1]} X 40 X 3", "STEEL SHEET 3 MM"],
    ],
)
