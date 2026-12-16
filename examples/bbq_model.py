"""Flat-pack BBQ as a 3D model: end plates, trough panels, grids and side rails, in 3 mm steel.

Shared by bbq-double.py and bbq-double-parts.py. Axes in millimeters: X across the 400 mm width,
Y along the 700 mm length, Z up from the ground. `parts(levels=1)` is the single-grid original,
`parts(levels=2)` the double-grid version. Only 700 x 400 x 3 are known from the product photos:
every other dimension is nominal, scaled from the pictures.
"""

import math

from build123d import (
    Box,
    BuildSketch,
    Compound,
    Locations,
    Mode,
    Plane,
    Polygon,
    Pos,
    Rectangle,
    SlotOverall,
    extrude,
    mirror,
)

# Sheet and grid.
W, L, T = 400, 700, 3  # Grid width and length (tabs included), and sheet thickness.
CLEAR = 0.3  # Clearance of every slot around the sheet that passes through it.
Z_LOW = 300  # Top of the lower grid, which is the top of the original single-grid plate.
GAP = 120  # Clear gap between the grids in the double-grid version.
Z_UP = Z_LOW + GAP  # Top of the upper grid.
PLATE_TOP = {1: Z_LOW, 2: Z_UP + 30}  # Plate height, by number of grid levels.

# End plates stand at both ends, with their outer faces at Y = ±PLATE_Y.
PLATE_Y = 310
CHAMFER = 35  # Bottom corners.
BRIDGE = 30  # Plate material left between the V slots at the apex, and so the trough floor gap.
V_FLOOR = 135  # Height of the trough's top surface at the floor gap.
V_RIM = Z_LOW - T  # Height of the trough's top surface at the long edges, under the lower grid.
PANEL_Y = 320  # Panels run through the plates and stick out 10 mm.
TRIANGLE = {"inset": 15, "z0": 140, "below_v": 45}  # Windows beside the V, under its arms.
LOWER_SLOTS = [(90, 180), (62, 140), (34, 100)]  # (height, length) of the three air slots.
UPPER_SLOTS = [(265, 160), (240, 160)]  # (height, length) of the two slots inside the V.
SLOT_H = 14

# Grid.
GRID_Y = 306  # The slotted body reaches 306 mm from the middle, 1 mm short of the plates.
TAB_W = 160  # Width of the end tabs that pass through the plates.
TAB_Y = 350  # The tabs reach 350 mm from the middle, 40 mm outside the plates.
ROWS, PITCH = 27, 20  # Rows of slots along Y, and the distance between rows.
SLOT_LENGTH, SLOT_WIDTH, SLOT_X = 110, 10, 135  # Three slots per row, at X = -135, 0 and 135.
HANDLE = (80, 18, 330)  # Handle slot: length along X, width, and its Y from the middle.

# Side rails carry the upper grid's long edges.
RAIL_X, RAIL_H = 180, 40
RAIL_TAB = (20, 316)  # Tab height, and how far from the middle the tabs reach.

K = (V_RIM - V_FLOOR) / (W / 2 - BRIDGE / 2)  # Slope of the trough's top surface.
PANEL_W = math.hypot(W / 2 - BRIDGE / 2, V_RIM - V_FLOOR)  # Width of a panel along its slope.


def v_top(x):
    """Height of the trough's top surface at X = x, on the +X side."""
    return V_FLOOR + K * (x - BRIDGE / 2)


def _band(x0, x1, grow=0.0, side=1):
    """The cross-section of a trough panel between X = x0 and x1, mirrored with side = -1."""
    thickness = T * math.hypot(1, K)  # The vertical thickness of a sheet T thick on a slope.
    pts = [
        (x0 - grow, v_top(x0 - grow) + grow),
        (x1 + grow, v_top(x1 + grow) + grow),
        (x1 + grow, v_top(x1 + grow) - thickness - grow),
        (x0 - grow, v_top(x0 - grow) - thickness - grow),
    ]
    return [(side * x, z) for x, z in pts]


def _slot(x, z, length, height=SLOT_H):
    with Locations((x, z)):
        SlotOverall(length, height, mode=Mode.SUBTRACT)


def _hole(x, z, width, height):
    with Locations((x, z)):
        Rectangle(width, height, mode=Mode.SUBTRACT)


def end_plate(levels=2):
    """The end plate at Y = +PLATE_Y: V slots for the panels, windows, air slots and tab slots."""
    height = PLATE_TOP[levels]
    half = W / 2
    with BuildSketch(Plane.XZ) as sketch:  # Local x is X and local y is Z.
        Polygon(
            (-half + CHAMFER, 0),
            (half - CHAMFER, 0),
            (half, CHAMFER),
            (half, height),
            (-half, height),
            (-half, CHAMFER),
            align=None,
        )
        for side in (1, -1):
            Polygon(*_band(BRIDGE / 2, half, CLEAR, side), align=None, mode=Mode.SUBTRACT)
            x0 = half - TRIANGLE["inset"]
            z0, z1 = TRIANGLE["z0"], v_top(x0) - TRIANGLE["below_v"]
            Polygon(
                (side * x0, z0),
                (side * x0, z1),
                (side * (x0 - (z1 - z0) / K), z0),
                align=None,
                mode=Mode.SUBTRACT,
            )
        for z, length in LOWER_SLOTS + UPPER_SLOTS:
            _slot(0, z, length)
        for top in (Z_LOW, Z_UP)[:levels]:
            _hole(0, top - T / 2, TAB_W + 2 * CLEAR, T + 2 * CLEAR)
        if levels == 2:
            for x in (-RAIL_X, RAIL_X):
                _hole(x, Z_UP - T - RAIL_H / 2, T + 2 * CLEAR, RAIL_TAB[0] + 2 * CLEAR)
    return Pos(0, PLATE_Y, 0) * extrude(sketch.sketch, amount=T)  # Y from PLATE_Y - T to PLATE_Y.


def trough_panel():
    """The panel on the +X side: its top surface rises from the apex to the long edge."""
    with BuildSketch(Plane.XZ.offset(-PANEL_Y)) as sketch:  # The plane at Y = +PANEL_Y.
        Polygon(*_band(BRIDGE / 2, W / 2), align=None)
    return extrude(sketch.sketch, amount=2 * PANEL_Y)  # Towards -Y.


def trough_panel_flat():
    """The panel as cut from the sheet: a plain rectangle, before it leans in the trough."""
    return Box(2 * PANEL_Y, PANEL_W, T)


def grid():
    """The lower grid: a slotted plate with a tab and a handle slot at each end."""
    with BuildSketch() as sketch:
        Rectangle(W, 2 * GRID_Y)
        for side in (1, -1):
            with Locations((0, side * (GRID_Y - 2 + TAB_Y) / 2)):
                Rectangle(TAB_W, TAB_Y - GRID_Y + 2)  # Overlaps the body by 2 mm.
            with Locations((0, side * HANDLE[2])):
                SlotOverall(HANDLE[0], HANDLE[1], mode=Mode.SUBTRACT)
        rows = [(i - (ROWS - 1) / 2) * PITCH for i in range(ROWS)]
        with Locations(*[(x, y) for y in rows for x in (-SLOT_X, 0, SLOT_X)]):
            SlotOverall(SLOT_LENGTH, SLOT_WIDTH, mode=Mode.SUBTRACT)
    return Pos(0, 0, Z_LOW - T) * extrude(sketch.sketch, amount=T)


def side_rail():
    """The rail on the +X side, under the upper grid, with a tab at each end."""
    with BuildSketch(Plane.YZ) as sketch:  # Local x is Y and local y is Z.
        z = Z_UP - T - RAIL_H / 2
        with Locations((0, z)):
            Rectangle(2 * GRID_Y, RAIL_H)
        for side in (1, -1):
            with Locations((side * (GRID_Y + RAIL_TAB[1] - 6) / 2, z)):
                Rectangle(RAIL_TAB[1] - GRID_Y + 6, RAIL_TAB[0])
    return Pos(RAIL_X - T / 2, 0, 0) * extrude(sketch.sketch, amount=T)


def parts(levels=2) -> dict[str, list]:
    """Every part of the assembly, in parts list order, as a list of identical solids."""
    plate, panel, lower = end_plate(levels), trough_panel(), grid()
    result = {
        "end plate": [plate, mirror(plate, about=Plane.XZ)],
        "trough panel": [panel, mirror(panel, about=Plane.YZ)],
        "grid": [lower],
    }
    if levels == 2:
        result["grid"].append(Pos(0, 0, GAP) * lower)
        rail = side_rail()
        result["side rail"] = [rail, mirror(rail, about=Plane.YZ)]
    return result


def exploded() -> dict[str, list]:
    """The double-grid assembly pulled apart for an isometric view: plates out along Y,
    and the lower grid, rails and upper grid lifted in turn."""
    built = parts(2)
    lower, upper = built["grid"]
    return {
        "end plate": [Pos(0, 170 * side, 0) * p for side, p in zip((1, -1), built["end plate"])],
        "trough panel": built["trough panel"],
        "grid": [Pos(0, 0, 150) * lower, Pos(0, 0, 380) * upper],
        "side rail": [Pos(0, 0, 260) * rail for rail in built["side rail"]],
    }


def assembly(levels=2) -> Compound:
    return Compound([shape for group in parts(levels).values() for shape in group])
