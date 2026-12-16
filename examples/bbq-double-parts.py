"""Double-grid flat-pack BBQ: drawings of its four parts on an A2 sheet, from bbq_model.py.

Sheet 2 of 2 after bbq-double.py: the end plate, trough panel, grid and side rail, each with the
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
    CHAMFER,
    CLEAR,
    GRID_Y,
    HANDLE,
    LOWER_SLOTS,
    PANEL_W,
    PANEL_Y,
    PITCH,
    RAIL_H,
    RAIL_TAB,
    RAIL_X,
    ROWS,
    SLOT_H,
    SLOT_LENGTH,
    SLOT_WIDTH,
    SLOT_X,
    TAB_W,
    TAB_Y,
    TRIANGLE,
    UPPER_SLOTS,
    V_FLOOR,
    Z_LOW,
    Z_UP,
    K,
    T,
    W,
    end_plate,
    grid,
    side_rail,
    trough_panel_flat,
    v_top,
)
from build123d import Box, Pos

from svg2hpgl import Plot, cad
from svg2hpgl import drafting as d

F, TOP, L = "front", "top", "left"
HALF = W / 2
PLATE_TOP = Z_UP + 30
TAB_SLOTS = (Z_LOW - T / 2, Z_UP - T / 2)  # Centers of the grids' tab slots in the plates.
RAIL_SLOT_Z = Z_UP - T - RAIL_H / 2  # Center of the rails' tab slots.

plot = Plot(594, 420)  # A2 landscape.
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame, centring marks and zones", id="sheet")
sheet = d.sheet(plot)


def at(point, look):
    return cad.project(point, look)


# Item 1: the end plate, drawn at 1:2 from the model's plate at Y = +310, seen from the front.
plate = d.View(plot, (145, 115), 1 / 2)
plot.comment("Item 1 end plate: face view", id="plate")
cad.view(plate, end_plate(2), F, hidden=False)

plot.comment("Item 1 end plate: heights, chamfers and windows", id="plate-dims")
tri_x0 = HALF - TRIANGLE["inset"]  # The window beside the left V arm, mirrored on the right.
tri_z0, tri_z1 = TRIANGLE["z0"], v_top(tri_x0) - TRIANGLE["below_v"]
tri_x1 = tri_x0 - (tri_z1 - tri_z0) / K
plate.chain([(-HALF, z) for z in (0, CHAMFER, tri_z0, tri_z1)], -14, axis="y")
plate.chain(
    [(-HALF, CHAMFER), (-HALF + CHAMFER, 0), (HALF - CHAMFER, 0), (HALF, CHAMFER)], -27.5, axis="x"
)
plate.linear((-HALF, CHAMFER), (HALF, CHAMFER), -39.5, axis="x")
plate.chain([(-HALF, tri_z0), (-tri_x0, tri_z0), (-tri_x1, tri_z0)], -8, axis="x")
plate.linear((-BRIDGE / 2 + CLEAR, V_FLOOR), (BRIDGE / 2 - CLEAR, V_FLOOR), 8, axis="x", decimals=1)

plot.comment("Item 1 end plate: slot and level heights, overall size", id="plate-levels")
air = sorted(z for z, _ in LOWER_SLOTS)
plate.chain([(HALF, z) for z in (0, *air)], 16, axis="y")
levels = (
    0,
    V_FLOOR,
    *sorted(z for z, _ in UPPER_SLOTS),
    TAB_SLOTS[0],
    RAIL_SLOT_Z,
    TAB_SLOTS[1],
    PLATE_TOP,
)
plate.chain([(HALF, z) for z in levels], 36, axis="y", decimals=1)
plate.linear((HALF, 0), (HALF, PLATE_TOP), 56, axis="y")
plate.linear((-RAIL_X, PLATE_TOP), (RAIL_X, PLATE_TOP), 12, axis="x")
plate.title((50, 72), "ITEM 1  END PLATE", "QTY 2, STEEL SHEET 3 MM")

# Item 3: the grid, in plan at 1:5, and detail A of its slot pattern at 1:2.
grid_part = grid()
grid_view = d.View(plot, (365, 325), 1 / 5)
plot.comment("Item 3 grid: plan", id="grid")
cad.view(grid_view, grid_part, TOP, hidden=False)

plot.comment("Item 3 grid: detail circle, dimensions and title", id="grid-dims")
grid_view.detail((60, 290), 85, "A")
grid_view.linear((-HALF, -TAB_Y), (HALF, -TAB_Y), -14, axis="x")
grid_view.linear((HALF, -TAB_Y), (HALF, TAB_Y), 14, axis="y")
grid_view.title((325, 222), "ITEM 3  GRID", f"QTY 2, STEEL SHEET 3 MM, {3 * ROWS} SLOTS")

# Detail A is a piece of the grid cut out of the model: its tab, handle slot and last rows.
first_rows = [(ROWS - 1) / 2 * PITCH - PITCH, (ROWS - 1) / 2 * PITCH]
piece = grid_part & (Pos(0, 290, Z_LOW - T / 2) * Box(200, 120, 20))
detail = d.View(plot, (490, 215), 1 / 2)
plot.comment("Detail A: tab, handle slot and last rows of slots", id="detail")
cad.view(detail, piece, TOP, hidden=False)
for a, b in [((-100, 230), (-100, 350)), ((100, 230), (100, 350)), ((-100, 230), (100, 230))]:
    detail.break_line(a, b)

plot.comment("Detail A: dimensions and title", id="detail-dims")
rib_end, slot_end = SLOT_LENGTH / 2, SLOT_X - SLOT_LENGTH / 2
detail.chain([(x, first_rows[0]) for x in (-slot_end, -rib_end, rib_end, slot_end)], -14, axis="x")
detail.chain([(100, y) for y in (*first_rows, GRID_Y, HANDLE[2], TAB_Y)], 12, axis="y")
detail.linear((-TAB_W / 2, TAB_Y), (TAB_W / 2, TAB_Y), 8, axis="x")
detail.title((440, 300), "DETAIL A")

# Item 2: the trough panel as cut from the sheet, at 1:5.
panel = d.View(plot, (385, 175), 1 / 5)
plot.comment("Item 2 trough panel: flat blank", id="panel")
cad.view(panel, trough_panel_flat(), TOP, hidden=False)

plot.comment("Item 2 trough panel: dimensions and title", id="panel-dims")
panel.linear((-PANEL_Y, -PANEL_W / 2), (PANEL_Y, -PANEL_W / 2), -12, axis="x")
panel.linear((PANEL_Y, -PANEL_W / 2), (PANEL_Y, PANEL_W / 2), 12, axis="y")
panel.title((325, 120), "ITEM 2  TROUGH PANEL", "QTY 2, STEEL SHEET 3 MM")

# Item 4: the side rail, from the model's rail at X = +180 seen from the left, at 1:5.
rail = d.View(plot, (388, 88 - RAIL_SLOT_Z / 5), 1 / 5)
plot.comment("Item 4 side rail: side view", id="rail")
cad.view(rail, side_rail(), L, hidden=False)

plot.comment("Item 4 side rail: dimensions and title", id="rail-dims")
tab_y = RAIL_TAB[1]  # The tabs reach 10 mm past the plates' outer faces.
low, high = RAIL_SLOT_Z - RAIL_TAB[0] / 2, RAIL_SLOT_Z + RAIL_TAB[0] / 2
y_body = GRID_Y  # The rail's body ends at the grid's body end, 1 mm short of the plates.
rail.linear(at((RAIL_X, tab_y, high), L), at((RAIL_X, -tab_y, high), L), 8, axis="x")
rail.chain([at((RAIL_X, y, low), L) for y in (tab_y, y_body, -y_body, -tab_y)], -10, axis="x")
rail.linear(
    at((RAIL_X, y_body, RAIL_SLOT_Z - RAIL_H / 2), L),
    at((RAIL_X, y_body, RAIL_SLOT_Z + RAIL_H / 2), L),
    -10,
    axis="y",
)
rail.linear(at((RAIL_X, -tab_y, low), L), at((RAIL_X, -tab_y, high), L), 10, axis="y")
rail.title((325, 50), "ITEM 4  SIDE RAIL", "QTY 2, STEEL SHEET 3 MM")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
slot_lengths = "/".join(str(length) for _, length in LOWER_SLOTS)
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM. TOLERANCES ISO 2768-M.",
    "2. STEEL SHEET 3 MM, LASER CUT, DEBURRED.",
    "3. NOMINAL SIZES, SCALED FROM PHOTOS.",
    f"4. GRID SLOTS {SLOT_WIDTH} X {SLOT_LENGTH}, ROUNDED, PITCH {PITCH}.",
    f"5. HANDLE SLOT {HANDLE[0]} X {HANDLE[1]}, {TAB_Y - HANDLE[2]} FROM THE TAB END.",
    f"6. PLATE SLOTS {SLOT_H} WIDE: AIR {slot_lengths} LONG,",
    f"   UPPER 2 X {UPPER_SLOTS[0][1]} LONG.",
    f"7. V SLOTS {T + 2 * CLEAR:.1f} WIDE, TAB SLOTS {TAB_W + 2 * CLEAR:.1f} X {T + 2 * CLEAR:.1f},",
    f"   RAIL SLOTS {T + 2 * CLEAR:.1f} X {RAIL_TAB[0] + 2 * CLEAR:.1f} AT X = ±{RAIL_X}.",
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
        "SHEET": "2 OF 2",
        "REVISION": "A",
        "DATE": "2026-12-16",
        "DRAWN": "SVG2HPGL",
        "UNITS": "MM",
    },
    subtitle="PART DRAWINGS: END PLATE, TROUGH PANEL, GRID, SIDE RAIL",
)
