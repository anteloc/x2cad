"""Double-grid flat-pack BBQ: the assembly on an A2 sheet, from the 3D model in bbq_model.py.

A compact BBQ of 3 mm steel with two grids, one above the other. Each grid rests on rails and
slides out sideways like an oven rack, so the lower one is reachable without taking anything
apart. Views are projected with hidden-line removal, and the dimensions come from the model's own
points, so they agree with every view.
Run: uv run --extra preview --extra cad svg2hpgl draw examples/bbq-double.py
"""

import sys
from pathlib import Path

# `draw` does not put the script's folder on the path, so the model is found explicitly.
sys.path.insert(0, str(Path(__file__).parent))

from bbq_model import (
    GRID_Y,
    PANEL_W,
    PLATE_H,
    PULL,
    RAIL_H,
    RAIL_TAB,
    RAIL_XS,
    ROWS,
    TAB_X,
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

built = parts()
PARTS = [(Compound(shapes), None) for shapes in built.values()]  # 3 mm cuts are not hatched.
CUT_Z = 400  # The plan cut passes through the upper rails, under the upper grid.
CUT_Y = 70  # The cross cut passes through a rib between two rows of slots, and the handle tabs.
FREE = Z_UP - 3 - RAIL_H - Z_LOW  # Free height above the lower grid, under the upper rails.
HALF_Y = 320  # The panels reach 320 mm from the middle, the furthest of any part.

plot = Plot(594, 420)  # A2 landscape.
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame, centring marks and zones", id="sheet")
sheet = d.sheet(plot)

# First-angle layout: the top view below the front view, the view from the left on its right.
front = d.View(plot, (110, 290), 1 / 5)
top = d.View(plot, (110, 182), 1 / 5)
side = d.View(plot, (290, 290), 1 / 5)  # Section A-A, seen from the left.
plan = d.View(plot, (290, 182), 1 / 5)  # Section B-B.
cross = d.View(plot, (490, 105), 1 / 5)  # Section C-C, across the width.
iso = d.View(plot, (470, 310), 1 / 10)
F, T, L = "front", "top", "left"
ISO = ((1, 1, -1), (0, 0, 1))  # From the front, left and above.


def at(point, look):
    return cad.project(point, look)


plot.comment("Front view: end plate face with hidden lines", id="front")
cad.view(front, assembly(), F)

plot.comment("Front view: cutting planes A-A and B-B, dimensions and title", id="front-dims")
front.cutting_plane(at((0, 0, -30), F), at((0, 0, 495), F), "A", look="right")
front.cutting_plane(at((-270, 0, CUT_Z), F), at((270, 0, CUT_Z), F), "B", look="right")
front.linear(at((-200, 0, 0), F), at((200, 0, 0), F), -20, axis="x", at=0.25)
front.chain([at((200, 0, z), F) for z in (0, Z_LOW, Z_UP, PLATE_H)], 34, axis="y")
front.linear(at((200, 0, 0), F), at((200, 0, PLATE_H), F), 50, axis="y")
front.title((70, 258), "FRONT VIEW")

plot.comment("Top view: both grids, without hidden lines", id="top")
cad.view(top, assembly(), T, hidden=False)

plot.comment("Top view: dimensions and title", id="top-dims")
top.cutting_plane(at((-260, CUT_Y, 0), T), at((260, CUT_Y, 0), T), "C", look="left")
top.chain([at((x, -HALF_Y, 0), T) for x in (-TAB_X, -200, 200, TAB_X)], -14, axis="x")
top.linear(at((-TAB_X, -HALF_Y, 0), T), at((TAB_X, -HALF_Y, 0), T), -26, axis="x")
top.chain([at((-TAB_X, y, 0), T) for y in (-HALF_Y, -310, 310, HALF_Y)], -20, axis="y")
top.linear(at((TAB_X, -HALF_Y, 0), T), at((TAB_X, HALF_Y, 0), T), 22, axis="y")
top.title((70, 72), "TOP VIEW")

plot.comment(
    "Section A-A: cut at X = 0 through the middle rails, looking from the left", id="section-a"
)
cad.section(side, PARTS, L, 0)

plot.comment("Section A-A: dimensions and title", id="section-a-dims")
side.linear(at((0, HALF_Y, 0), L), at((0, -HALF_Y, 0), L), -14, axis="x")
side.chain([at((0, y, PLATE_H), L) for y in (HALF_Y, 310, -310, -HALF_Y)], 12, axis="x")
side.chain([at((0, -HALF_Y, z), L) for z in (0, V_FLOOR, V_RIM)], 14, axis="y")
side.title((230, 258), "SECTION A-A")

plot.comment("Section B-B: plan cut through the upper rails, under the upper grid", id="section-b")
cad.section(plan, PARTS, T, -CUT_Z)  # `at` counts along the view direction, which points down.

plot.comment("Section B-B: dimensions and title", id="section-b-dims")
plan.linear(at((-TAB_X, -HALF_Y, 0), T), at((TAB_X, -HALF_Y, 0), T), -28, axis="x")
plan.chain([at((x, -HALF_Y, CUT_Z), T) for x in RAIL_XS], -14, axis="x")
plan.title((250, 72), "SECTION B-B")

plot.comment(
    "Section C-C: cut at Y = 70 through a rib and the handle tabs, from the front", id="section-c"
)
cad.section(cross, PARTS, F, CUT_Y)

plot.comment("Section C-C: dimensions and title", id="section-c-dims")
cross.chain([at((x, CUT_Y, Z_UP), F) for x in RAIL_XS], 14, axis="x")
cross.chain([at((TAB_X, CUT_Y, z), F) for z in (Z_LOW, Z_UP - 3 - RAIL_H, Z_UP)], 14, axis="y")
cross.title((450, 86), "SECTION C-C")

plot.comment("Exploded isometric view, without hidden lines", id="iso")
EXPLODED = exploded()
cad.view(iso, [shape for group in EXPLODED.values() for shape in group], ISO, hidden=False)

plot.comment("Exploded isometric view: item balloons and title", id="iso-balloons")
iso.balloons(
    [
        (3, at((67, 0, Z_UP + 260), ISO)),
        (4, at((-RAIL_XS[2] - 1.5, 0, Z_UP - 3 - RAIL_H / 2), ISO)),
    ],
    x=575,
)
iso.balloons([(1, at((120, -480, 40), ISO)), (2, at((60, -200, 173), ISO))], y=262)
iso.title((410, 245), "EXPLODED VIEW", "LOWER GRID SLIDES OUT, UPPER GRID LIFTS OFF")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM. GENERAL TOLERANCES ISO 2768-M.",
    "2. STEEL SHEET 3 MM, LASER CUT. DEBURR AND BREAK SHARP EDGES.",
    "3. ONLY 700 X 400 X 3 ARE KNOWN: ALL OTHER SIZES ARE NOMINAL.",
    "4. RAILS AND PANELS HANG IN SLOTS OF THE PLATES, SNUG FIT.",
    f"5. EACH GRID SLIDES OUT SIDEWAYS ON 3 RAILS, UP TO {PULL} MM.",
    "6. THE UPPER GRID ALSO LIFTS OFF. NOTHING PASSES THROUGH A PLATE.",
    f"7. {FREE} MM FREE ABOVE THE LOWER GRID. UPPER LEVEL COOKS SLOWER.",
    "8. COOKING AREA 2 X 0.24 = 0.49 M2 (ORIGINAL 0.24 M2).",
    "9. STAG LOGO ENGRAVING NOT SHOWN. SEE SHEET 3 FOR USE.",
]
for i, line in enumerate(notes):
    plot.text((215, 62 - 4.6 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Title block", id="title-block")
block = d.title_block(
    plot,
    sheet.frame,
    "DOUBLE-GRID FLAT-PACK BBQ",
    {
        "DRAWING NO.": "EX-BBQ-001",
        "SCALE": "1:5, ISO 1:10",
        "SHEET": "1 OF 3",
        "REVISION": "B",
        "DATE": "2026-12-16",
        "DRAWN": "SVG2HPGL",
        "UNITS": "MM",
    },
    subtitle="ASSEMBLY: 480 X 640 X 450 MM, TWO SLIDING GRIDS, 3 MM STEEL",
)

plot.comment("Parts list", id="parts-list")
d.table(
    plot,
    (block.x, block.y + block.height + 30),
    [("ITEM", 14, "center"), ("QTY", 12, "center"), ("DESCRIPTION", 98), ("MATERIAL", 56)],
    [
        ["1", "2", f"END PLATE 400 X {PLATE_H} X 3", "STEEL SHEET 3 MM"],
        ["2", "2", f"TROUGH PANEL 640 X {PANEL_W:.0f} X 3", "STEEL SHEET 3 MM"],
        [
            "3",
            "2",
            f"GRID {2 * TAB_X:.0f} X {2 * GRID_Y} X 3, {3 * ROWS} SLOTS",
            "STEEL SHEET 3 MM",
        ],
        ["4", "6", f"RAIL {2 * RAIL_TAB[1]} X {RAIL_H} X 3", "STEEL SHEET 3 MM"],
    ],
)
