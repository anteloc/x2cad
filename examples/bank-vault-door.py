"""Bank vault door: bolts, boltwork, spindle, dial, handwheel and time lock, in their frame.

The door is a 3D model built with build123d, with its plates, infill and boltwork cavity. The cad
module projects and cuts it with hidden-line removal, and the drafting module adds the A1 sheet,
dimensions, balloons, parts list and title block.
Run: uv run --extra preview --extra cad svg2hpgl draw examples/bank-vault-door.py
"""

import math

from build123d import Box, Compound, Cylinder, Pos, Rot

from svg2hpgl import Plot, cad
from svg2hpgl import drafting as d

# The model in millimeters: X to the right, Y to the back (into the vault), Z up. The bank hall
# is at Y < 0, the wall's face at Y = 0, and the door's axis runs along Y through (X = 0, Z = CZ).
CZ = 1200
DOOR_R = 690  # Round door Ø1380.
FRAME_R, BORE_R = 850, 695  # Frame Ø1700 with a Ø1390 bore for the door.
BOLT_R, BOLT_Y = 30, 300  # Twelve locking bolts Ø60, on the boltwork's axis at Y = 300.
BOLT_ANGLES = range(0, 360, 30)
SPINDLE_R = 30
SPOKES = (45, 135, 225, 315)


def along_y(radius, y0, y1):
    """A cylinder on the door's axis, from Y = y0 to y1."""
    return Pos(0, (y0 + y1) / 2, CZ) * Rot(90, 0, 0) * Cylinder(radius, y1 - y0)


def radial(angle, r0, r1, radius, y=BOLT_Y):
    """A cylinder from r0 to r1 from the door's axis, pointing at `angle` degrees in XZ."""
    mid, a = (r0 + r1) / 2, math.radians(angle)
    centre = (mid * math.cos(a), y, CZ + mid * math.sin(a))
    return Pos(*centre) * Rot(0, 90 - angle, 0) * Cylinder(radius, r1 - r0)


def spoke(angle, r0, r1, width, thickness, y):
    """A flat arm from r0 to r1 from the door's axis, pointing at `angle` degrees in XZ."""
    mid, a = (r0 + r1) / 2, math.radians(angle)
    centre = (mid * math.cos(a), y, CZ + mid * math.sin(a))
    return Pos(*centre) * Rot(0, -angle, 0) * Box(r1 - r0, width, thickness)


# The door: a bank-side plate, an infill with a cavity for the boltwork, and a vault-side plate.
bank_plate = along_y(DOOR_R, 120, 150) - along_y(32, 119, 151)
infill = along_y(DOOR_R, 150, 450) - along_y(665, 255, 345) - along_y(32, 149, 451)
for angle in BOLT_ANGLES:
    infill -= radial(angle, 660, 694, BOLT_R + 1)
infill -= radial(15, 660, 700, 13)  # Hole for the relocker pin.
vault_plate = along_y(DOOR_R, 450, 480) - along_y(32, 449, 481)

# The spindle turns the boltwork: a drive hub on it, a ring, four arms and a link to each bolt.
spindle = along_y(SPINDLE_R, 95, 540)
boltwork = along_y(60, 265, 335) - along_y(SPINDLE_R, 264, 336)
boltwork += along_y(540, 285, 315) - along_y(470, 284, 316)
for angle in SPOKES:
    boltwork += spoke(angle, 60, 470, 24, 30, BOLT_Y)
for angle in BOLT_ANGLES:
    boltwork += radial(angle, 540, 620, 12)
bolts = Compound([radial(angle, 620, 840, BOLT_R) for angle in BOLT_ANGLES])
relocker = radial(15, 600, 720, 12)  # A sliding pin; its spring is not shown.
# The swing arm, closed: a lug on the vault-side face carries it to a vertical pivot pin.
hinge = Pos(-700, 500, CZ) * Box(200, 40, 80) + Pos(-780, 500, CZ) * Cylinder(20, 120)

dial = along_y(90, 95, 120) - along_y(SPINDLE_R, 94, 121)  # On the bank side.
time_lock = Pos(0, 105, CZ + 400) * Box(160, 30, 110)

handwheel = along_y(60, 480, 540) - along_y(SPINDLE_R, 479, 541)
handwheel += along_y(210, 540, 560) - along_y(190, 535, 565)
for angle in SPOKES:
    handwheel += spoke(angle, 60, 200, 24, 30, 540)

frame = along_y(FRAME_R, 0, 600) - along_y(BORE_R, -1, 601)
for angle in BOLT_ANGLES:
    frame -= radial(angle, DOOR_R, FRAME_R + 2, BOLT_R + 1)
frame -= radial(15, DOOR_R, FRAME_R + 2, 13)
frame -= Pos(-775, 515, CZ) * Box(170, 90, 120)  # Notch for the swing arm and its pin.
wall = Pos(0, 300, CZ) * Box(1800, 600, 1800) - along_y(FRAME_R, -10, 610)

# Each part keeps its hatching in every section. Pins and bolts are cut lengthwise: no hatching.
PARTS = [
    (wall, 45),
    (frame, -45),
    (bank_plate, 60),
    (infill, 30),
    (vault_plate, 60),
    (spindle, None),
    (dial, -30),
    (time_lock, -30),
    (handwheel, 45),
    (boltwork, -60),
    (bolts, None),
    (relocker, None),
    (hinge, -60),
]
MODEL = [part for part, _ in PARTS]

plot = Plot(841, 594)  # A1 landscape.
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame, centring marks and zones", id="sheet")
sheet = d.sheet(plot)
F, T, L = "front", "top", "left"


def at(point, look):
    return cad.project(point, look)


# First-angle layout: the plan below the front view, section B-B on its right. Section C-C
# looks along the door's axis, so it sits by the front view with the boltwork in its plane.
front = d.View(plot, (200, 240), 1 / 10)
plan = d.View(plot, (200, 150), 1 / 10)
side = d.View(plot, (380, 240), 1 / 10)
cc = d.View(plot, (520, 240), 1 / 10)

plot.comment("Front view: wall outline, then the door, frame and boltwork behind the plates", id="front")
cad.view(front, wall, F, hidden=False)
cad.view(front, [part for part in MODEL if part is not wall], F)

plot.comment("Front view: dimensions, center lines, cutting planes and title", id="front-dims")
front.linear(at((900, 0, 300), F), at((900, 0, 2100), F), 20, axis="y")
front.diameter(at((0, 0, CZ), F), FRAME_R, angle=45)
front.center_line(at((0, 0, CZ - 880), F), at((0, 0, CZ + 880), F), extend=4)
ex, ez = DOOR_R * math.cos(math.radians(135)), CZ + DOOR_R * math.sin(math.radians(135))
front.leader(at((ex, 0, ez), F), (150, 436), "Ø1380 DOOR")
front.cutting_plane(at((-940, 0, CZ), F), at((940, 0, CZ), F), "A", look="right")
front.cutting_plane(at((0, 0, 200), F), at((0, 0, 2200), F), "B", look="right")
front.title((110, 470), "FRONT VIEW")

# `at` counts along the view direction, which points down, so the cut at Z = CZ is at -CZ.
plot.comment("Section A-A: plan through the bolts, at the door's axis", id="plan")
cad.section(plan, PARTS, T, -CZ)

plot.comment("Section A-A: dimensions, cutting plane C and title", id="plan-dims")
plan.linear(at((-900, 0, 0), T), at((900, 0, 0), T), -12, axis="x")
plan.linear(at((900, 0, 0), T), at((900, 600, 0), T), 12, axis="y", at=0.25)
plan.cutting_plane(at((-900, 300, 0), T), at((900, 300, 0), T), "C", look="left")
plan.balloons([(13, at((-700, 500, CZ), T))], x=75)  # Swing arm, cut at the door's axis.
plan.title((330, 150), "SECTION A-A")

plot.comment("Section B-B: cut at the door's axis, looking from the left", id="side")
cad.section(side, PARTS, L, 0)

plot.comment("Section B-B: depth chain, center line, balloons and title", id="side-dims")
side.chain([at((0, y, 0), L) for y in (0, 150, 450, 600)], -12, axis="x")
side.center_line(at((0, 60, CZ), L), at((0, 580, CZ), L), extend=4)
side.balloons(
    [
        (1, at((0, 135, 1000), L)),  # Bank-side plate
        (2, at((0, 380, 1000), L)),  # Infill
        (3, at((0, 465, 1000), L)),  # Vault-side plate
        (4, at((0, 200, 1215), L)),  # Spindle
        (5, at((0, 107, 1260), L)),  # Combination dial
        (6, at((0, 105, 1600), L)),  # Time lock
        (7, at((0, 550, 1400), L)),  # Handwheel rim
        (8, at((0, 300, 1700), L)),  # Boltwork ring
        (9, at((0, 300, 1965), L)),  # Locking bolt
        (11, at((0, 550, 1970), L)),  # Frame
        (12, at((0, 500, 2075), L)),  # Wall
    ],
    x=415,
)
side.title((324, 462), "SECTION B-B")

plot.comment("Section C-C: boltwork cut in the plane of the bolts, looking from the bank side", id="cc")
cad.section(cc, PARTS, F, 300)

plot.comment("Section C-C: center lines, relocker balloon and title", id="cc-dims")
cc.center_line(at((0, 300, CZ - 880), F), at((0, 300, CZ + 880), F), extend=4)
cc.center_line(at((-880, 300, CZ), F), at((880, 300, CZ), F), extend=4)
cc.balloons([(10, at((637.5, 300, 1370.8), F))], x=640)  # Relocker pin, at 15°.
cc.title((435, 462), "SECTION C-C")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM.",
    "2. GENERAL TOLERANCES ISO 2768-M.",
    "3. DOOR SHOWN LOCKED: 12 BOLTS EXTENDED INTO THE FRAME, RELOCKER ENGAGED.",
    "4. BOLTWORK SHOWN IN SECTION C-C. RELOCKER SPRING AND TIME LOCK MOVEMENT NOT SHOWN.",
    "5. HANDWHEEL ON THE VAULT SIDE, HIDDEN IN THE FRONT VIEW.",
    "6. SWING ARM SHOWN CLOSED, PIVOTING ON A VERTICAL PIN IN THE FRAME.",
]
for i, line in enumerate(notes):
    plot.text((110, 120 - 5 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Parts list", id="parts-list")
d.table(
    plot,
    (651, 150),
    [("ITEM", 14, "center"), ("QTY", 12, "center"), ("DESCRIPTION", 98), ("MATERIAL", 56)],
    [
        ["1", "1", "BANK-SIDE DOOR PLATE Ø1380 X 30", "S355 STEEL"],
        ["2", "1", "DOOR INFILL Ø1380 X 300, WITH BOLTWORK CAVITY", "STEEL-CONCRETE COMPOSITE"],
        ["3", "1", "VAULT-SIDE DOOR PLATE Ø1380 X 30", "S355 STEEL"],
        ["4", "1", "SPINDLE Ø60 X 445", "42CrMo4 ALLOY STEEL"],
        ["5", "1", "COMBINATION DIAL Ø180 X 25", "BRASS"],
        ["6", "1", "TIME LOCK HOUSING 160 X 30 X 110", "PURCHASED"],
        ["7", "1", "HANDWHEEL Ø420", "S235 STEEL"],
        ["8", "1", "BOLTWORK: DRIVE HUB, RING, ARMS, LINKS", "S355 STEEL"],
        ["9", "12", "LOCKING BOLT Ø60", "42CrMo4 ALLOY STEEL"],
        ["10", "1", "RELOCKER PIN Ø24", "HARDENED STEEL"],
        ["11", "1", "DOOR FRAME Ø1700 X 600", "S355 STEEL"],
        ["12", "1", "WALL AROUND THE FRAME, 600 THICK", "REINFORCED CONCRETE C50/60"],
        ["13", "1", "SWING ARM AND HINGE PIN Ø40", "42CrMo4 ALLOY STEEL"],
    ],
)

plot.comment("Title block", id="title-block")
d.title_block(
    plot,
    sheet.frame,
    "BANK VAULT DOOR",
    {
        "DRAWING NO.": "EX-VLT-002",
        "SCALE": "1:10",
        "SHEET": "1 OF 1",
        "REVISION": "A",
        "DATE": "2026-12-15",
        "DRAWN": "SVG2HPGL",
        "UNITS": "MM",
    },
    subtitle="SCHEMATIC: BOLTS, BOLTWORK, SPINDLE, DIAL, HANDWHEEL AND TIME LOCK",
)
