"""Double-grid flat-pack BBQ: drawings of its four parts on an A2 sheet, from bbq_model.py.

Sheet 2 of 3 after bbq-double.py: the end plate, trough panel, grid and rail, each with the
dimensions a laser-cutting shop needs. Every number comes from the model's own constants.
Run: uv run --extra preview --extra cad svg2hpgl draw examples/bbq-double-parts.py
"""

import math
import sys
from pathlib import Path

# `draw` does not put the script's folder on the path, so the model is found explicitly.
sys.path.insert(0, str(Path(__file__).parent))

from bbq_model import (
    BRIDGE,
    CARRY,
    CHAMFER,
    CLEAR,
    GRID_Y,
    HANDLE,
    LOWER_SLOTS,
    PANEL_W,
    PANEL_Y,
    PITCH,
    PLATE_H,
    RAIL_BODY,
    RAIL_H,
    RAIL_TAB,
    RAIL_XS,
    ROWS,
    SLOT_H,
    SLOT_LENGTH,
    SLOT_WIDTH,
    SLOT_X,
    TAB_W,
    TAB_X,
    TRIANGLE,
    UPPER_SLOTS,
    V_FLOOR,
    Z_LOW,
    Z_UP,
    K,
    W,
    end_plate,
    grid,
    rail,
    rail_z,
    trough_panel_flat,
    v_top,
)
from bbq_model import T as SHEET  # `T` is the sheet thickness here, and the name of a view below.
from build123d import Box, Pos

from svg2hpgl import Plot, cad
from svg2hpgl import drafting as d

F, TOP, L = "front", "top", "left"
HALF = W / 2
LOW_RAIL, UP_RAIL = rail_z(Z_LOW - SHEET), rail_z(Z_UP - SHEET)  # Centers of the rail slots.

plot = Plot(594, 420)  # A2 landscape.
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame, centring marks and zones", id="sheet")
sheet = d.sheet(plot)


def at(point, look):
    return cad.project(point, look)


# Item 1: the end plate, drawn at 1:2 from the model's plate at Y = +310, seen from the front.
plate = d.View(plot, (145, 115), 1 / 2)
plot.comment("Item 1 end plate: face view", id="plate")
cad.view(plate, end_plate(), F, hidden=False)

plot.comment("Item 1 end plate: heights, chamfers and windows", id="plate-dims")
tri_x0 = HALF - TRIANGLE["inset"]  # The window beside the left V arm, mirrored on the right.
tri_z0, tri_z1 = TRIANGLE["z0"], v_top(tri_x0) - TRIANGLE["below_v"]
tri_x1 = tri_x0 - (tri_z1 - tri_z0) / K
plate.chain([(-HALF, z) for z in (0, CHAMFER, tri_z0, tri_z1)], -14, axis="y")
plate.chain(
    [(-HALF, CHAMFER), (-HALF + CHAMFER, 0), (HALF - CHAMFER, 0), (HALF, CHAMFER)],
    -27.5,
    axis="x",
)
plate.linear((-HALF, CHAMFER), (HALF, CHAMFER), -39.5, axis="x")
plate.chain([(-HALF, tri_z0), (-tri_x0, tri_z0), (-tri_x1, tri_z0)], -8, axis="x")
plate.linear((-BRIDGE / 2 + CLEAR, V_FLOOR), (BRIDGE / 2 - CLEAR, V_FLOOR), 8, axis="x", decimals=1)

plot.comment("Item 1 end plate: slot and level heights, overall size", id="plate-levels")
air = sorted(z for z, _ in LOWER_SLOTS)
plate.chain([(HALF, z) for z in (0, *air)], 16, axis="y")
levels = (0, V_FLOOR, *sorted(z for z, _ in UPPER_SLOTS), LOW_RAIL, UP_RAIL, CARRY[0], PLATE_H)
plate.chain([(HALF, z) for z in levels], 36, axis="y")
plate.linear((HALF, 0), (HALF, PLATE_H), 56, axis="y")
plate.chain([(x, PLATE_H) for x in RAIL_XS], 12, axis="x")
plate.title((50, 72), "ITEM 1  END PLATE", "QTY 2, STEEL SHEET 3 MM")

# Item 3: the grid, in plan at 1:5, and detail A of its handle tab and slot pattern at 1:2.
grid_part = grid()
grid_view = d.View(plot, (365, 325), 1 / 5)
plot.comment("Item 3 grid: plan", id="grid")
cad.view(grid_view, grid_part, TOP, hidden=False)

plot.comment("Item 3 grid: detail circle, dimensions and title", id="grid-dims")
grid_view.detail((HALF, 0), 90, "A")
grid_view.linear((-TAB_X, -GRID_Y), (TAB_X, -GRID_Y), -14, axis="x")
grid_view.linear((TAB_X, -GRID_Y), (TAB_X, GRID_Y), 14, axis="y")
grid_view.title((325, 222), "ITEM 3  GRID", f"QTY 2, STEEL SHEET 3 MM, {3 * ROWS} SLOTS")

# Detail A is a piece of the grid cut out of the model: a handle tab and the rows beside it.
rows = [(i - (ROWS - 1) / 2) * PITCH for i in range(ROWS)]
piece = grid_part & (Pos(160, 0, Z_LOW - SHEET / 2) * Box(180, 180, 20))
detail = d.View(plot, (420, 335), 1 / 2)
plot.comment("Detail A: handle tab, handle slot and the rows beside it", id="detail")
cad.view(detail, piece, TOP, hidden=False)
for a, b in [((70, -90), (70, 90)), ((70, 90), (250, 90)), ((70, -90), (250, -90))]:
    detail.break_line(a, b)

plot.comment("Detail A: dimensions and title", id="detail-dims")
tab_y = TAB_W / 2
slot_end = SLOT_X + SLOT_LENGTH / 2  # The outer slot's end, and its start 110 mm closer.
detail.chain([(x, tab_y) for x in (HALF, HANDLE[2], TAB_X)], 14, axis="x")
detail.linear((TAB_X, -tab_y), (TAB_X, tab_y), 10, axis="y")
detail.linear(
    (HANDLE[2] - HANDLE[1] / 2, -HANDLE[0] / 2),
    (HANDLE[2] - HANDLE[1] / 2, HANDLE[0] / 2),
    -5,
    axis="y",
)
detail.chain([(70, y) for y in (0, *rows[ROWS // 2 + 1 : ROWS // 2 + 3])], -10, axis="y")
slot_start = SLOT_X - SLOT_LENGTH / 2
detail.linear((slot_start, -tab_y), (slot_end, -tab_y), -14, axis="x")  # The slot's length.
detail.linear((HALF, -tab_y), (TAB_X, -tab_y), -14, axis="x")  # The tab's reach.
detail.title((440, 262), "DETAIL A")

# Item 2: the trough panel as cut from the sheet, at 1:5.
panel = d.View(plot, (385, 175), 1 / 5)
plot.comment("Item 2 trough panel: flat blank", id="panel")
cad.view(panel, trough_panel_flat(), TOP, hidden=False)

plot.comment("Item 2 trough panel: dimensions and title", id="panel-dims")
panel.linear((-PANEL_Y, -PANEL_W / 2), (PANEL_Y, -PANEL_W / 2), -12, axis="x")
panel.linear((PANEL_Y, -PANEL_W / 2), (PANEL_Y, PANEL_W / 2), 12, axis="y")
panel.title((325, 120), "ITEM 2  TROUGH PANEL", "QTY 2, STEEL SHEET 3 MM")

# Item 4: the rail, from the model's rail at X = 0 seen from the left, at 1:5.
rail_view = d.View(plot, (388, 88 - UP_RAIL / 5), 1 / 5)
plot.comment("Item 4 rail: side view", id="rail")
cad.view(rail_view, rail(), L, hidden=False)

plot.comment("Item 4 rail: dimensions and title", id="rail-dims")
tab_reach = RAIL_TAB[1]  # The tabs reach 10 mm past the plates' outer faces.
low, high = UP_RAIL - RAIL_TAB[0] / 2, UP_RAIL + RAIL_TAB[0] / 2
rail_view.linear(at((0, tab_reach, high), L), at((0, -tab_reach, high), L), 8, axis="x")
rail_view.chain(
    [at((0, y, low), L) for y in (tab_reach, RAIL_BODY, -RAIL_BODY, -tab_reach)], -10, axis="x"
)
rail_view.linear(
    at((0, RAIL_BODY, UP_RAIL - RAIL_H / 2), L),
    at((0, RAIL_BODY, UP_RAIL + RAIL_H / 2), L),
    -10,
    axis="y",
)
rail_view.linear(at((0, -tab_reach, low), L), at((0, -tab_reach, high), L), 10, axis="y")
rail_view.title((325, 50), "ITEM 4  RAIL", "QTY 6, STEEL SHEET 3 MM")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
slot_lengths = "/".join(str(length) for _, length in LOWER_SLOTS)
fit = SHEET + 2 * CLEAR  # The width of every slot that a sheet passes through.
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM. TOLERANCES ISO 2768-M.",
    "2. STEEL SHEET 3 MM, LASER CUT, DEBURRED.",
    "3. NOMINAL SIZES, SCALED FROM PHOTOS.",
    f"4. GRID SLOTS {SLOT_WIDTH} X {SLOT_LENGTH}, ROUNDED, PITCH {PITCH}.",
    f"5. HANDLE SLOT {HANDLE[0]} X {HANDLE[1]} IN EACH GRID TAB.",
    f"6. PLATE SLOTS {SLOT_H} WIDE: AIR {slot_lengths} LONG,",
    f"   UPPER 2 X {UPPER_SLOTS[0][1]} LONG.",
    f"7. V SLOTS {fit:.1f} WIDE, RAIL SLOTS {fit:.1f} X {RAIL_TAB[0] + 2 * CLEAR:.1f},",
    f"   CARRY SLOT {CARRY[1]} X {CARRY[2]}.",
    f"8. PANELS LEAN AT {math.degrees(math.atan(K)):.0f}°, {BRIDGE} MM FLOOR GAP.",
    "9. STAG LOGO ENGRAVING NOT SHOWN.",
]
for i, line in enumerate(notes):
    plot.text((480, 190 - 5 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Title block", id="title-block")
d.title_block(
    plot,
    sheet.frame,
    "DOUBLE-GRID FLAT-PACK BBQ",
    {
        "DRAWING NO.": "EX-BBQ-002",
        "SCALE": "1:2, 1:5",
        "SHEET": "2 OF 3",
        "REVISION": "B",
        "DATE": "2026-12-16",
        "DRAWN": "SVG2HPGL",
        "UNITS": "MM",
    },
    subtitle="PART DRAWINGS: END PLATE, TROUGH PANEL, GRID, RAIL",
)
