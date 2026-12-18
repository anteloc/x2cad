"""Shaft assembly: an ISO-style engineering drawing on an A3 sheet, with the drafting module.

Run: uv run --extra preview x2cad draw tests/fixtures/drawings/drafting.py
"""

import math

from x2cad import Plot
from x2cad import drafting as d

plot = Plot(420, 297)
d.pens(plot, 0.5)  # Pen 1: 0.5 mm outlines; pen 2: 0.25 mm dimensions, hatching and text.

plot.comment("Sheet: ISO 5457 frame, centring marks and grid zones", id="sheet")
sheet = d.sheet(plot)

# The shaft along the X axis: (start, end, radius) of each step, in model mm.
STEPS = [(0, 28, 10), (28, 70, 15), (70, 190, 20), (190, 240, 15)]
CHAMFER = 2
KEY = (90, 130)  # Keyway and parallel key 12 x 8 x 40.
BEARINGS = (48, 208)  # Centers of the two 6206 bearings: 30 x 62 x 16.
SPRING = (140, 188)


def profile():
    """The upper half of the shaft outline, left to right, with 2 mm chamfers at both ends."""
    top = [(0, 10 - CHAMFER), (CHAMFER, 10)]
    for start, end, r in STEPS:
        top += [(start, r), (end, r)]
    top[-1] = (240 - CHAMFER, 15)
    return [*top[1:], (240, 15 - CHAMFER)]


front = d.View(plot, (50, 215), 1)

plot.comment("Front view: shaft outline, steps and chamfers", id="front-shaft")
plot.pen(d.THICK)
upper = [(0, 10 - CHAMFER), *profile()]
plot.polygon(front.points(upper + [(x, -y) for x, y in reversed(upper)]))
for x, r in [(CHAMFER, 10), (28, 15), (70, 20), (190, 20), (240 - CHAMFER, 15)]:
    plot.line(front(x, -r), front(x, r))

plot.comment("Front view: M20 thread, keyway and key", id="front-key")
front.thread((CHAMFER, 0), (22, 0), 20, 17.3)
plot.pen(d.THICK)
plot.line(front(KEY[0], 20), front(KEY[0], 15), front(KEY[1], 15), front(KEY[1], 20))
plot.rect(front(KEY[0], 15), (front.length(40), front.length(8)))

plot.comment("Front view: bearings and spring, simplified", id="front-parts")
for x in BEARINGS:
    for side in (1, -1):
        front.bearing((x, side * 23), 16, 16)
front.spring((SPRING[0], 0), (SPRING[1], 0), 52, 6)

plot.comment("Front view: axis, section plane A-A and detail B", id="front-marks")
front.center_line((0, 0), (240, 0), extend=4)
front.cutting_plane((110, -34), (110, 34), "A", look="right")
front.detail((10, 0), 17, "B")

plot.comment("Front view: lengths and diameters", id="front-dims")
front.chain([(0, -10 + CHAMFER), (28, -15), (70, -20), (190, -20), (240, -15)], -33)
front.linear((0, -10 + CHAMFER), (240, -15 + CHAMFER), -41, axis="x")
front.linear((34, -15), (34, 15), 0, axis="y", text="Ø{} k6", at=0.72)
front.linear((80, -20), (80, 20), 0, axis="y", text="Ø{}", at=0.72)
front.linear((228, -15), (228, 15), 0, axis="y", text="Ø{} k6", at=0.72)

plot.comment("Front view: item balloons and title", id="front-balloons")
front.balloons(
    [(1, (63, -8)), (2, (48, 28)), (3, (164, 22)), (4, (124, 21)), (2, (208, 28))],
    y=266,
)
front.title((45, 152), "ASSEMBLY", "SHAFT IN TWO BEARINGS, SPRING LOADED")

plot.comment("Section A-A: shaft and key, hatched as separate parts", id="section")
section = d.View(plot, (345, 210), 1)
edge = math.degrees(math.atan2(math.sqrt(20**2 - 6**2), 6))
arc = [
    (20 * math.cos(math.radians(a)), 20 * math.sin(math.radians(a)))
    for a in [edge - k * (180 + 2 * edge) / 72 for k in range(73)]
]
shaft = arc + [(-6, 15), (6, 15)]
plot.pen(d.THIN)
plot.fill_style("hatch", spacing=1.5, angle=45)
plot.polygon(section.points(shaft), fill=True, outline=False)
plot.fill_style("hatch", spacing=1.5, angle=-45)
plot.rect(section(-6, 15), (12, 8), fill=True, outline=False)
plot.pen(d.THICK)
plot.polygon(section.points(shaft))
plot.rect(section(-6, 15), (12, 8))

plot.comment("Section A-A: center lines, dimensions and title", id="section-dims")
section.center_mark((0, 0), 20, extend=3)
section.diameter((0, 0), 20, angle=225)
section.linear((-6, 23), (6, 23), 6, axis="x")
section.linear((0, -20), (6, 15), 30, axis="y")
section.title((318, 172), "SECTION A-A")

plot.comment("Detail B: thread end at 2:1", id="detail")
detail = d.View(plot, (90, 95), 2)
end = [(0, 10 - CHAMFER), (CHAMFER, 10), (28, 10), (28, 15), (34, 15)]
plot.pen(d.THICK)
plot.line(*detail.points(end))
plot.line(*detail.points([(x, -y) for x, y in end]))
plot.line(detail(0, -10 + CHAMFER), detail(0, 10 - CHAMFER))
plot.line(detail(CHAMFER, -10), detail(CHAMFER, 10))
plot.line(detail(28, -15), detail(28, 15))
detail.thread((CHAMFER, 0), (22, 0), 20, 17.3)
detail.break_line((34, -19), (34, 19))
detail.center_line((0, 0), (34, 0), extend=4)

plot.comment("Detail B: chamfer, thread and length dimensions", id="detail-dims")
detail.angular((CHAMFER, 10), 180, 225, 14)
detail.linear((0, 10 - CHAMFER), (CHAMFER, 10), 10, axis="x")
detail.linear((12, -10), (12, 10), 0, axis="y", text="M{}", at=0.72)
detail.linear((CHAMFER, -10), (22, -10), -14, axis="x")
detail.title((62, 52), "DETAIL B")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
notes = [
    "NOTES",
    "1. DIMENSIONS IN MM.",
    "2. GENERAL TOLERANCES ISO 2768-M.",
    "3. CHAMFERS 2 X 45°, BREAK SHARP EDGES 0.5.",
    "4. BEARING SEATS Ø30 k6, SURFACE Ra 0.8.",
]
for i, line in enumerate(notes):
    plot.text((180, 132 - 5 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Parts list", id="parts-list")
d.table(
    plot,
    (230, 81.5),
    [("ITEM", 14, "center"), ("QTY", 12, "center"), ("DESCRIPTION", 98), ("MATERIAL", 56)],
    [
        ["1", "1", "SHAFT", "C45 STEEL"],
        ["2", "2", "DEEP GROOVE BALL BEARING 6206", "BEARING STEEL"],
        ["3", "1", "COMPRESSION SPRING Ø52 X 48", "SPRING STEEL"],
        ["4", "1", "PARALLEL KEY 12 X 8 X 40", "C45 STEEL"],
    ],
)

plot.comment("Title block", id="title-block")
d.title_block(
    plot,
    sheet.frame,
    "SHAFT ASSEMBLY",
    {
        "DRAWING NO.": "EX-DR-001",
        "SCALE": "1:1, B 2:1",
        "SHEET": "1 OF 1",
        "REVISION": "A",
        "DATE": "2026-12-15",
        "DRAWN": "X2CAD",
        "UNITS": "MM",
    },
    subtitle="DRAFTING EXAMPLE: VIEWS, SECTION, DETAIL, DIMENSIONS, PARTS LIST",
)
