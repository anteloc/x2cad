"""Bank vault: a round vault door in its frame, as a front view, plan and section on an A2 sheet.

The walls, frame, door, bolts, handwheel and time lock are 3D models built with build123d.
The cad module projects and cuts them with hidden-line removal, and the drafting module adds
the sheet, dimensions, balloons, parts list and title block.
Run: uv run --extra preview --extra cad svg2hpgl draw examples/bank-vault.py
"""

import math

from build123d import Box, Compound, Cylinder, Pos, Rot

from svg2hpgl import Plot, cad
from svg2hpgl import drafting as d

# The model in millimeters: X to the right, Y to the back (into the vault), Z up. The bank hall
# is at Y < 0, the wall's face is at Y = 0, and the door's axis runs along Y.
CZ = 1200  # Height of the door's axis above the floor.
WALL = 600  # Wall thickness at the door.
DOOR_R, DOOR_Y = 690, (120, 480)  # Round door Ø1380 x 360, set 120 mm back from the wall face.
BORE_R, FRAME_R = 695, 850  # Steel frame Ø1700, with a Ø1390 bore for the door.
BOLT_R, BOLT_Y = 30, 300  # Twelve locking bolts Ø60, which reach 150 mm into the frame.
BOLT_ANGLES = range(0, 360, 30)


def along_y(radius, y0, y1):
    """A cylinder on the door's axis, from Y = y0 to y1."""
    return Pos(0, (y0 + y1) / 2, CZ) * Rot(90, 0, 0) * Cylinder(radius, y1 - y0)


def radial(angle, r0, r1, radius, y=BOLT_Y):
    """A cylinder from r0 to r1 from the door's axis, pointing at `angle` degrees in XZ."""
    mid, a = (r0 + r1) / 2, math.radians(angle)
    centre = (mid * math.cos(a), y, CZ + mid * math.sin(a))
    return Pos(*centre) * Rot(0, 90 - angle, 0) * Cylinder(radius, r1 - r0)


def spoke(angle):
    """A handwheel spoke from the hub to the rim, pointing at `angle` degrees in XZ."""
    mid, a = 130, math.radians(angle)
    centre = (mid * math.cos(a), 540, CZ + mid * math.sin(a))
    return Pos(*centre) * Rot(0, -angle, 0) * Box(140, 24, 30)


# The room is 3200 x 3600 inside. The front wall has the door's opening; the other walls close it.
walls = (
    Pos(0, WALL / 2, 1200) * Box(4400, WALL, 2400) - along_y(FRAME_R, -10, WALL + 10)
    + Pos(-1900, 2400, 1200) * Box(600, 3600, 2400)
    + Pos(1900, 2400, 1200) * Box(600, 3600, 2400)
    + Pos(0, 4500, 1200) * Box(4400, 600, 2400)
)
frame = along_y(FRAME_R, 0, WALL) - along_y(BORE_R, -1, WALL + 1)
for angle in BOLT_ANGLES:
    frame -= radial(angle, DOOR_R, FRAME_R + 2, BOLT_R + 1)  # Bolt pockets, 1 mm clearance.
door = along_y(DOOR_R, *DOOR_Y)
time_lock = Pos(0, 105, CZ + 400) * Box(160, 30, 110)  # On the bank side of the door.
rim = along_y(210, 540, 560) - along_y(190, 535, 565)
handwheel = along_y(60, 480, 540) + rim  # On the vault side, behind the door.
for angle in (45, 135, 225, 315):
    handwheel += spoke(angle)
bolts = Compound([radial(angle, DOOR_R, 840, BOLT_R) for angle in BOLT_ANGLES])

# Each part keeps its hatching in every section. Bolts are not hatched: they are cut lengthwise.
PARTS = [(walls, 45), (frame, -45), (door, 30), (time_lock, -30), (handwheel, 60), (bolts, None)]

plot = Plot(594, 420)  # A2 landscape.
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame, centring marks and zones", id="sheet")
sheet = d.sheet(plot)

# First-angle layout: the plan below the front view, and section B-B on the right of it.
front = d.View(plot, (150, 290), 1 / 25)
plan = d.View(plot, (150, 50), 1 / 25)
side = d.View(plot, (492, 290), 1 / 25)
F, T, L = "front", "top", "left"


def at(point, look):
    return cad.project(point, look)


plot.comment("Front view: wall outline, and the frame, door and bolts behind its opening", id="front")
cad.view(front, walls, F, hidden=False)
cad.view(front, [frame, door, handwheel, bolts, time_lock], F)

plot.comment("Front view: dimensions, center line, cutting planes and title", id="front-dims")
front.linear(at((-2200, 0, 0), F), at((2200, 0, 0), F), -12, axis="x")
front.chain([at((2200, 0, z), F) for z in (0, CZ, 2400)], 12, axis="y")
front.diameter(at((0, 0, CZ), F), FRAME_R, angle=45)
front.center_line(at((0, 0, CZ - 880), F), at((0, 0, CZ + 880), F), extend=4)
front.cutting_plane(at((-2350, 0, CZ), F), at((2350, 0, CZ), F), "A", look="right")
front.cutting_plane(at((0, 0, -60), F), at((0, 0, 2460), F), "B", look="right")
front.title((62, 398), "FRONT VIEW")

# The cut at Z = CZ is at -CZ, because `at` counts along the view direction, which points down.
plot.comment("Section A-A: plan of the walls, frame, door and bolts at the door's axis", id="plan")
cad.section(plan, PARTS, T, -CZ)

plot.comment("Section A-A: dimensions and title", id="plan-dims")
plan.linear(at((-2200, 0, 0), T), at((2200, 0, 0), T), -12, axis="x")
plan.linear(at((2200, 0, 0), T), at((2200, 4800, 0), T), 12, axis="y")
plan.linear(at((-2200, 0, 0), T), at((-2200, WALL, 0), T), -12, axis="y")
plan.linear(at((-1600, 2400, 0), T), at((1600, 2400, 0), T), 12, axis="x")
plan.title((262, 60), "SECTION A-A")

plot.comment("Section B-B: cut at the door's axis, looking from the left", id="side")
cad.section(side, PARTS, L, 0)

plot.comment("Section B-B: dimensions, center line, balloons and title", id="side-dims")
side.chain([at((0, y, 0), L) for y in (0, WALL, 4200, 4800)], -12, axis="x")
side.chain([at((0, 4800, z), L) for z in (0, CZ, 2400)], -12, axis="y")
side.center_line(at((0, 60, CZ), L), at((0, 580, CZ), L), extend=4)
side.linear(at((0, 300, CZ - DOOR_R), L), at((0, 300, CZ + DOOR_R), L), -12, axis="y", text="Ø{}", at=0.25)
side.balloons(
    [
        (1, at((0, 400, 1000), L)),  # Door
        (2, at((0, 550, 1970), L)),  # Frame
        (3, at((0, 100, 100), L)),  # Walls
        (4, at((0, 300, 1965), L)),  # Locking bolt
        (5, at((0, 550, 1400), L)),  # Handwheel
        (6, at((0, 105, 1600), L)),  # Time lock
    ],
    x=520,
)
side.title((300, 262), "SECTION B-B")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM.",
    "2. GENERAL TOLERANCES ISO 2768-M.",
    "3. DOOR SHOWN LOCKED, WITH 12 BOLTS EXTENDED INTO THE FRAME.",
    "4. HANDWHEEL ON THE VAULT SIDE, HIDDEN IN THE FRONT VIEW.",
    "5. HINGE, LOCK MECHANISM AND DEPOSIT BOXES NOT SHOWN.",
]
for i, line in enumerate(notes):
    plot.text((300, 200 - 5 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Parts list", id="parts-list")
d.table(
    plot,
    (404, 150),
    [("ITEM", 14, "center"), ("QTY", 12, "center"), ("DESCRIPTION", 98), ("MATERIAL", 56)],
    [
        ["1", "1", "ROUND VAULT DOOR Ø1380 X 360", "S355 STEEL"],
        ["2", "1", "DOOR FRAME Ø1700 X 600", "S355 STEEL"],
        ["3", "1", "VAULT WALLS, 600 THICK", "REINFORCED CONCRETE C50/60"],
        ["4", "12", "LOCKING BOLT Ø60", "42CrMo4 ALLOY STEEL"],
        ["5", "1", "HANDWHEEL Ø420", "S235 STEEL"],
        ["6", "1", "TIME LOCK HOUSING 160 X 30 X 110", "PURCHASED"],
    ],
)

plot.comment("Title block", id="title-block")
d.title_block(
    plot,
    sheet.frame,
    "BANK VAULT",
    {
        "DRAWING NO.": "EX-VLT-001",
        "SCALE": "1:25",
        "SHEET": "1 OF 1",
        "REVISION": "A",
        "DATE": "2026-12-15",
        "DRAWN": "SVG2HPGL",
        "UNITS": "MM",
    },
    subtitle="SCHEMATIC: ROUND VAULT DOOR IN ITS FRAME, FRONT VIEW, PLAN AND SECTION",
)
