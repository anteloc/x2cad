"""Bearing bracket: views, a section and an isometric view projected from a 3D model.

The model is built with build123d. The cad module projects it with the OpenCascade
kernel's hidden-line removal, and the drafting module adds dimensions and the sheet.
Run: uv run --extra preview --extra cad x2cad draw tests/fixtures/drawings/cad-bracket.py
"""

from build123d import Align, Box, Cylinder, Plane, Polygon, Pos, Rot, extrude

from x2cad import Plot, cad
from x2cad import drafting as d

# The model in millimeters: X to the right, Y to the back, Z up.
MIN = (Align.CENTER, Align.CENTER, Align.MIN)
BORE_AXIS = (0, 29, 60)  # Center of the boss and bore, which run along Y.
HOLES = [(x, y) for x in (-45, 45) for y in (-25, 15)]

bracket = Box(120, 80, 12, align=MIN)  # Base plate.
bracket += Pos(0, 34, 12) * Box(80, 12, 70, align=MIN)  # Upright.
bracket += Pos(*BORE_AXIS) * Rot(90, 0, 0) * Cylinder(25, 22)  # Boss.
gusset = Polygon((28, 12), (28, 62), (-20, 12), align=None)  # In the YZ plane.
for x in (-38, 30):
    bracket += extrude(Plane.YZ.offset(x) * gusset, amount=8)
bracket -= Pos(*BORE_AXIS) * Rot(90, 0, 0) * Cylinder(15, 40)  # Ø30 bore.
for x, y in HOLES:
    bracket -= Pos(x, y, 6) * Cylinder(5, 20)  # Ø10 holes.

plot = Plot(420, 297)
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame and zones", id="sheet")
sheet = d.sheet(plot)

# First-angle layout: the top view below the front view, the view from the left on its right.
front = d.View(plot, (95, 170), 1)
top = d.View(plot, (95, 92), 1)
side = d.View(plot, (240, 170), 1)
iso = d.View(plot, (350, 225), 0.5)
F, T, L = "front", "top", "left"


def at(point, look):
    return cad.project(point, look)


plot.comment("Front view: projected with hidden lines", id="front")
cad.view(front, bracket, F)

plot.comment("Front view: center lines, section plane A-A and dimensions", id="front-dims")
front.center_mark(at(BORE_AXIS, F), 25, extend=3)
front.cutting_plane((0, -5), (0, 93), "A", look="right")
front.linear(at((-60, -40, 0), F), at((60, -40, 0), F), -15, axis="x", at=0.3)
front.linear(at((-40, 40, 82), F), at((40, 40, 82), F), 10, axis="x", at=0.3)
front.linear(at((-60, -40, 0), F), at((0, 18, 85), F), -10, axis="y")
front.diameter(at(BORE_AXIS, F), 15, angle=40)
front.radius(at(BORE_AXIS, F), 25, angle=140, at=0.8)
front.title((35, 270), "FRONT VIEW")

plot.comment("Top view: projected with hidden lines", id="top")
cad.view(top, bracket, T)

plot.comment("Top view: hole centers and dimensions", id="top-dims")
for x, y in HOLES:
    top.center_mark((x, y), 5, extend=2.5)
top.center_line(at((0, 18, 60), T), at((0, 40, 60), T), extend=4)
top.linear(at((-45, -25, 12), T), at((45, -25, 12), T), -21, axis="x")
top.linear(at((45, -25, 12), T), at((45, 15, 12), T), 22, axis="y")
top.linear(at((60, -40, 12), T), at((60, 40, 12), T), 22, axis="y")
top.leader((-48.5, -28.5), (40, 46), "4 X Ø10")
top.title((35, 30), "TOP VIEW")

plot.comment("Section A-A: cut at X = 0, looking from the left", id="section")
cad.section(side, [bracket], L, 0)

plot.comment("Section A-A: center line and dimensions", id="section-dims")
side.center_line(at((0, 18, 60), L), at((0, 40, 60), L), extend=4)
side.linear(at((0, -40, 0), L), at((0, -40, 12), L), 8, axis="y")
side.linear(at((0, 40, 0), L), at((0, 40, 60), L), -10, axis="y")
side.linear(at((0, 40, 85), L), at((0, 18, 85), L), 6, axis="x")
side.linear(at((0, 29, 45), L), at((0, 29, 75), L), 0, axis="y", text="Ø{}", at=0.75)
side.linear(at((0, -40, 0), L), at((0, 40, 0), L), -12, axis="x")
side.title((200, 270), "SECTION A-A")

plot.comment("Isometric view, without hidden lines", id="isometric")
cad.view(iso, bracket, ((1, 1, -1), (0, 0, 1)), hidden=False)
iso.title((322, 185), "ISOMETRIC VIEW")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM.",
    "2. GENERAL TOLERANCES ISO 2768-M.",
    "3. VIEWS PROJECTED FROM THE 3D MODEL WITH HIDDEN-LINE REMOVAL.",
]
for i, line in enumerate(notes):
    plot.text((232, 78 - 5 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Title block", id="title-block")
d.title_block(
    plot,
    sheet.frame,
    "BEARING BRACKET",
    {
        "DRAWING NO.": "EX-CAD-001",
        "SCALE": "1:1, ISO 1:2",
        "MATERIAL": "EN-GJL-250",
        "SHEET": "1 OF 1",
        "DATE": "2026-12-15",
        "DRAWN": "X2CAD",
        "UNITS": "MM",
    },
    subtitle="3D MODEL: BUILD123D. VIEWS: OPENCASCADE HIDDEN-LINE REMOVAL",
)
