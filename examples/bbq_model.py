"""Flat-pack BBQ as a 3D model: two grids on rails between two end plates, in 3 mm steel.

Shared by bbq-double.py, bbq-double-parts.py and bbq-double-use.py. Axes in millimeters: X across
the 400 mm width, Y along the length, Z up from the ground. Only 700 x 400 x 3 are known from the
product photos: every other dimension is nominal, scaled from the pictures.

The grids rest on rails that hang between the end plates, and nothing passes through the plates.
The long sides are open, so each grid slides out sideways like an oven rack, and the upper grid
also lifts straight off. Six identical rails, three per level, carry the grids.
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

# Sheet, levels and end plates.
W, T = 400, 3  # Width of the plates and grids, and sheet thickness.
CLEAR = 0.3  # Clearance of every slot around the sheet that passes through it.
Z_LOW = 300  # Top of the lower grid, which is the height of the original single grid.
GAP = 120  # Distance between the tops of the two grids.
Z_UP = Z_LOW + GAP  # Top of the upper grid.
PLATE_H = Z_UP + 30
PLATE_Y = 310  # The end plates stand with their outer faces at Y = ±PLATE_Y.
CHAMFER = 35  # Bottom corners.
CARRY = (430, 120, 18)  # Height, length and width of the slot that carries the BBQ.

# Trough: two flat panels leaning in a V and passing through V slots in the plates.
BRIDGE = 30  # Plate material left between the V slots at the middle, and so the floor gap.
V_FLOOR = 135  # Height of the trough's top surface at the floor gap.
V_RIM = Z_LOW - T - 7  # At the long edges: 7 mm under the lower grid, which slides over it.
PANEL_Y = 320  # Panels run through the plates and stick out 10 mm.
TRIANGLE = {"inset": 15, "z0": 140, "below_v": 45}  # Windows beside the V, under its arms.
LOWER_SLOTS = [(90, 180), (62, 140), (34, 100)]  # (height, length) of the three air slots.
UPPER_SLOTS = [(240, 160), (214, 140)]  # (height, length) of the two slots inside the V.
SLOT_H = 14

# Rails: flat bars on edge, with a tab at each end through a slot in the plates.
RAIL_XS = (-160, 0, 160)  # Three per level, so a grid is held while it is pulled out.
RAIL_H = 26
RAIL_BODY = PLATE_Y - T - 1  # The bars end 1 mm short of the plates' inner faces.
RAIL_TAB = (14, 316)  # Tab height, and how far from the middle the tabs reach.

# Grids: slotted plates with a handle tab on each long side.
GRID_Y = PLATE_Y - T - 2  # The body ends 2 mm short of the plates, so the grid slides freely.
TAB_W = 160  # Width of the handle tabs.
TAB_X = W / 2 + 40  # The tabs reach 40 mm past the long edges.
HANDLE = (80, 18, W / 2 + 20)  # Handle slot: length along Y, width, and its X from the middle.
ROWS, PITCH = 27, 20  # Rows of slots along Y, and the distance between rows.
SLOT_LENGTH, SLOT_WIDTH, SLOT_X = 110, 10, 135  # Three slots per row, at X = -135, 0 and 135.
PULL = 160  # How far a grid can be pulled out sideways before it tips.

K = (V_RIM - V_FLOOR) / (W / 2 - BRIDGE / 2)  # Slope of the trough's top surface.
PANEL_W = math.hypot(W / 2 - BRIDGE / 2, V_RIM - V_FLOOR)  # Width of a panel along its slope.


def v_top(x):
    """Height of the trough's top surface at X = x, on the +X side."""
    return V_FLOOR + K * (x - BRIDGE / 2)


def rail_z(top):
    """Height of the middle of a rail whose top is at `top`."""
    return top - RAIL_H / 2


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


def end_plate():
    """The end plate at Y = +PLATE_Y: V slots, windows, air slots, rail slots and a carry slot."""
    half = W / 2
    with BuildSketch(Plane.XZ) as sketch:  # Local x is X and local y is Z.
        Polygon(
            (-half + CHAMFER, 0),
            (half - CHAMFER, 0),
            (half, CHAMFER),
            (half, PLATE_H),
            (-half, PLATE_H),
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
        _slot(0, CARRY[0], CARRY[1], CARRY[2])
        for top in (Z_LOW - T, Z_UP - T):
            for x in RAIL_XS:
                _hole(x, rail_z(top), T + 2 * CLEAR, RAIL_TAB[0] + 2 * CLEAR)
    return Pos(0, PLATE_Y, 0) * extrude(sketch.sketch, amount=T)  # Y from PLATE_Y - T to PLATE_Y.


def trough_panel():
    """The panel on the +X side: its top surface rises from the floor gap to the long edge."""
    with BuildSketch(Plane.XZ.offset(-PANEL_Y)) as sketch:  # The plane at Y = +PANEL_Y.
        Polygon(*_band(BRIDGE / 2, W / 2), align=None)
    return extrude(sketch.sketch, amount=2 * PANEL_Y)  # Towards -Y.


def trough_panel_flat():
    """The panel as cut from the sheet: a plain rectangle, before it leans in the trough."""
    return Box(2 * PANEL_Y, PANEL_W, T)


def grid(top=Z_LOW):
    """A grid with its top at `top`: a slotted plate with a handle tab on each long side."""
    with BuildSketch() as sketch:
        Rectangle(W, 2 * GRID_Y)
        for side in (1, -1):
            with Locations((side * (W / 2 - 2 + TAB_X) / 2, 0)):
                Rectangle(TAB_X - W / 2 + 2, TAB_W)  # Overlaps the body by 2 mm.
            with Locations((side * HANDLE[2], 0)):
                SlotOverall(HANDLE[0], HANDLE[1], rotation=90, mode=Mode.SUBTRACT)
        rows = [(i - (ROWS - 1) / 2) * PITCH for i in range(ROWS)]
        with Locations(*[(x, y) for y in rows for x in (-SLOT_X, 0, SLOT_X)]):
            SlotOverall(SLOT_LENGTH, SLOT_WIDTH, mode=Mode.SUBTRACT)
    return Pos(0, 0, top - T) * extrude(sketch.sketch, amount=T)


def rail(x=0, top=Z_UP - T):
    """A rail at X = x whose top is at `top`, with a tab at each end."""
    with BuildSketch(Plane.YZ) as sketch:  # Local x is Y and local y is Z.
        with Locations((0, rail_z(top))):
            Rectangle(2 * RAIL_BODY, RAIL_H)
        for side in (1, -1):
            with Locations((side * (RAIL_BODY + RAIL_TAB[1] - 6) / 2, rail_z(top))):
                Rectangle(RAIL_TAB[1] - RAIL_BODY + 6, RAIL_TAB[0])
    return Pos(x - T / 2, 0, 0) * extrude(sketch.sketch, amount=T)


def parts() -> dict[str, list]:
    """Every part of the assembly, in parts list order, as a list of identical solids."""
    plate, panel = end_plate(), trough_panel()
    return {
        "end plate": [plate, mirror(plate, about=Plane.XZ)],
        "trough panel": [panel, mirror(panel, about=Plane.YZ)],
        "grid": [grid(Z_LOW), grid(Z_UP)],
        "rail": [rail(x, top) for top in (Z_LOW - T, Z_UP - T) for x in RAIL_XS],
    }


def assembly(lower_out=0.0, upper_lift=0.0) -> Compound:
    """The assembly, with the lower grid pulled out `lower_out` mm to +X and the upper grid
    lifted `upper_lift` mm."""
    built = parts()
    lower, upper = built["grid"]
    built["grid"] = [Pos(lower_out, 0, 0) * lower, Pos(0, 0, upper_lift) * upper]
    return Compound([shape for group in built.values() for shape in group])


def exploded() -> dict[str, list]:
    """The assembly pulled apart for an isometric view: plates out along Y, the lower grid
    slid out to +X and the upper grid lifted off."""
    built = parts()
    lower, upper = built["grid"]
    return {
        "end plate": [Pos(0, 170 * side, 0) * p for side, p in zip((1, -1), built["end plate"])],
        "trough panel": built["trough panel"],
        "grid": [Pos(450, 0, 0) * lower, Pos(0, 0, 260) * upper],
        "rail": built["rail"],
    }
