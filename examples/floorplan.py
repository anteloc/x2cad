"""Architectural floor plan of a duplex apartment, level 1, at 1:50 on an A3 sheet.

Run: uv run --extra preview svg2hpgl draw examples/floorplan.py
Plan geometry is in meters from the outer south-west corner of the building, Y north.
"""

import math

from svg2hpgl import Plot

plot = Plot(420, 297)  # A3 landscape, mm

S = 20  # Paper millimeters per meter at 1:50
OX, OY = 55, 75  # Sheet position of the outer south-west corner
W, D = 10.8, 7.6  # Outer width and depth, m
T, t = 0.25, 0.10  # Exterior and interior wall thickness, m

WALL, LINE, THIN, FINE = 1, 2, 3, 4


def P(x, y):
    return (OX + x * S, OY + y * S)


def pen(kind):
    plot.pen(kind)


def box(x0, y0, x1, y1, **style):
    plot.rect(P(x0, y0), ((x1 - x0) * S, (y1 - y0) * S), **style)


def seg(*points):
    plot.line(*(P(*p) for p in points))


def dashed(a, b, dash=1.2, gap=0.8):
    (x0, y0), (x1, y1) = P(*a), P(*b)
    length = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    s = 0.0
    while s < length:
        e = min(s + dash, length)
        plot.line((x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e))
        s = e + gap


def ellipse(cx, cy, rx, ry, n=40):
    return [P(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def rounded(x0, y0, x1, y1, r, n=6):
    corners = [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]
    points = []
    for cx, cy, start in corners:
        for i in range(n + 1):
            a = math.radians(start + 90 * i / n)
            points.append(P(cx + r * math.cos(a), cy + r * math.sin(a)))
    return points


# ---------------------------------------------------------------- walls and openings


def wall_x(y0, y1, x0, x1, gaps=()):
    """Horizontal wall band y0..y1 from x0 to x1, leaving (a, b) openings."""
    edges = [x0, *[v for gap in sorted(gaps) for v in gap], x1]
    for a, b in zip(edges[::2], edges[1::2]):
        box(a, y0, b, y1, fill=True)


def wall_y(x0, x1, y0, y1, gaps=()):
    """Vertical wall band x0..x1 from y0 to y1, leaving (a, b) openings."""
    edges = [y0, *[v for gap in sorted(gaps) for v in gap], y1]
    for a, b in zip(edges[::2], edges[1::2]):
        box(x0, a, x1, b, fill=True)


def window(x0, y0, x1, y1):
    """Frame in the wall opening with a double glazing line and an outside sill."""
    box(x0, y0, x1, y1)
    if x1 - x0 > y1 - y0:
        for f in (0.42, 0.58):
            seg((x0, y0 + (y1 - y0) * f), (x1, y0 + (y1 - y0) * f))
    else:
        for f in (0.42, 0.58):
            seg((x0 + (x1 - x0) * f, y0), (x0 + (x1 - x0) * f, y1))


def door(hinge, width, closed, opened):
    """Leaf drawn open at 90 degrees and its swing arc back to the far jamb."""
    hx, hy = hinge
    pen(LINE)
    seg(hinge, (hx + opened[0] * width, hy + opened[1] * width))
    pen(FINE)
    start = math.degrees(math.atan2(opened[1], opened[0]))
    end = math.degrees(math.atan2(closed[1], closed[0]))
    plot.arc(P(*hinge), width * S, start, (end - start + 180) % 360 - 180)


SOUTH_WINDOWS = [(0.9, 2.4), (3.6, 5.6)]
ENTRANCE = (7.75, 8.75)
NORTH_WINDOWS = [(1.4, 3.2), (5.2, 7.0), (9.2, 10.0)]
EAST_WINDOWS = [(1.6, 2.6)]
B1_DOOR, B2_DOOR, BATH_DOOR = (0.55, 1.45), (7.5, 8.3), (8.6, 9.4)
LIVING_DOOR = (0.5, 1.4)  # In the hall wall, measured along Y
H0, H1 = 4.40, 4.50  # Partition between the day and night zones
V0, V1 = 7.35, 7.45  # Partition between living and hall
B12, B2B = (4.15, 4.25), (8.35, 8.45)  # Bedroom 1 | 2 and bedroom 2 | bath partitions

plot.comment("Sheet frame and drawing area divider")
plot.pen(LINE, color="black", width=0.25)
plot.pen(THIN, color="#4a4a4a", width=0.18)
plot.pen(FINE, color="black", width=0.13)
plot.pen(WALL, width=0.5)
plot.rect((20, 10), (390, 277))
plot.line((295, 10), (295, 287))

plot.comment("Exterior walls, 250 mm, solid poche with window and entrance openings")
wall_x(0, T, 0, W, SOUTH_WINDOWS + [ENTRANCE])
wall_x(D - T, D, 0, W, NORTH_WINDOWS)
wall_y(0, T, 0, D)
wall_y(W - T, W, 0, D, EAST_WINDOWS)

plot.comment("Interior partitions, 100 mm, with door openings")
wall_x(H0, H1, T, W - T, [B1_DOOR, B2_DOOR, BATH_DOOR])
wall_y(*B12, H1, D - T)
wall_y(*B2B, H1, D - T)
wall_y(V0, V1, T, H0, [LIVING_DOOR])

plot.comment("Windows: frames and double glazing in every opening")
pen(LINE)
for a, b in SOUTH_WINDOWS:
    window(a, 0, b, T)
for a, b in NORTH_WINDOWS:
    window(a, D - T, b, D)
for a, b in EAST_WINDOWS:
    window(W - T, a, W, b)

plot.comment("Doors: leaves open at 90 degrees with swing arcs")
door((ENTRANCE[0], T), ENTRANCE[1] - ENTRANCE[0], (1, 0), (0, 1))
door((V0, LIVING_DOOR[0]), LIVING_DOOR[1] - LIVING_DOOR[0], (0, 1), (-1, 0))
door((B1_DOOR[0], H1), B1_DOOR[1] - B1_DOOR[0], (1, 0), (0, 1))
door((B2_DOOR[1], H1), B2_DOOR[1] - B2_DOOR[0], (-1, 0), (0, 1))
door((BATH_DOOR[0], H1), BATH_DOOR[1] - BATH_DOOR[0], (1, 0), (0, 1))

plot.comment("Entrance marker outside the front door")
pen(LINE)
plot.polygon([P(8.25, -0.12), P(8.1, -0.4), P(8.4, -0.4)], fill=True)

# ---------------------------------------------------------------- stair

plot.comment("Straight stair up to level 2: 12 treads of 275 mm, cut line and walking line")
X0, X1, Y0, STEP, STEPS, CUT = 9.45, W - T, 0.55, 0.275, 12, 7
pen(LINE)
seg((X0, Y0), (X0, Y0 + (CUT - 0.5) * STEP))
for k in range(CUT):
    seg((X0, Y0 + k * STEP), (X1, Y0 + k * STEP))
pen(THIN)
for k in range(CUT, STEPS + 1):
    dashed((X0, Y0 + k * STEP), (X1, Y0 + k * STEP))
dashed((X0, Y0 + (CUT - 0.5) * STEP), (X0, Y0 + STEPS * STEP))
seg((X0 + 0.05, Y0), (X0 + 0.05, Y0 + (CUT - 0.5) * STEP))  # Handrail
pen(LINE)
cut = Y0 + (CUT - 0.5) * STEP
seg((X0 - 0.1, cut), (9.95, cut), (10.02, cut + 0.11), (10.1, cut - 0.11), (10.17, cut),
    (X1 + 0.02, cut))  # Break line between the 7th and 8th treads
plot.circle(P(10.0, Y0 + 0.15), 0.06 * S)
seg((10.0, Y0 + 0.21), (10.0, cut - 0.2))
pen(THIN)
dashed((10.0, cut + 0.15), (10.0, Y0 + STEPS * STEP - 0.25))
plot.polygon([P(10.0, Y0 + STEPS * STEP - 0.05), P(9.92, Y0 + STEPS * STEP - 0.3),
              P(10.08, Y0 + STEPS * STEP - 0.3)], fill=True)
pen(LINE)
plot.text(P(10.0, 0.4), "UP", size=2.2, anchor="center")

# ---------------------------------------------------------------- furniture


def wardrobe(x0, y0, x1, y1, vertical=True):
    """Closet outline with a hanging rod and hangers."""
    box(x0, y0, x1, y1)
    if vertical:
        mid = (x0 + x1) / 2
        seg((mid, y0 + 0.05), (mid, y1 - 0.05))
        y = y0 + 0.15
        while y < y1 - 0.1:
            seg((mid - 0.2, y), (mid + 0.2, y))
            y += 0.18


def chair(cx, cy, back):
    """Chair 0.42 m square; `back` is the side of the backrest: N, S, E or W."""
    h = 0.21
    box(cx - h, cy - h, cx + h, cy + h)
    x0, y0, x1, y1 = cx - h, cy - h, cx + h, cy + h
    band = {"N": ((x0, y1 - 0.07), (x1, y1 - 0.07)), "S": ((x0, y0 + 0.07), (x1, y0 + 0.07)),
            "E": ((x1 - 0.07, y0), (x1 - 0.07, y1)), "W": ((x0 + 0.07, y0), (x0 + 0.07, y1))}
    seg(*band[back])


def bed(x0, y0, x1, y1, head):
    """Bed with pillows at the head (E or W) and a turned-down duvet."""
    box(x0, y0, x1, y1)
    width = y1 - y0
    pillows = 2 if width > 1.2 else 1
    gap = 0.08
    size = (width - gap * (pillows + 1)) / pillows
    px0, px1 = (x1 - 0.45, x1 - 0.1) if head == "E" else (x0 + 0.1, x0 + 0.45)
    for i in range(pillows):
        y = y0 + gap + i * (size + gap)
        plot.polygon(rounded(px0, y, px1, y + size, 0.06))
    fold = x1 - 0.6 if head == "E" else x0 + 0.6
    seg((fold, y0), (fold, y1))
    foot = x0 if head == "E" else x1
    turn = 0.45 if head == "E" else -0.45
    seg((foot, y1 - 0.45), (foot + turn, y1))


def lamp(cx, cy, r=0.1):
    plot.circle(P(cx, cy), r * S)
    d = r * 0.7
    seg((cx - d, cy - d), (cx + d, cy + d))
    seg((cx - d, cy + d), (cx + d, cy - d))


def nightstand(x0, y0, size=0.45):
    box(x0, y0, x0 + size, y0 + size)
    lamp(x0 + size / 2, y0 + size / 2)


def plant(cx, cy, r=0.22):
    plot.circle(P(cx, cy), r * S)
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        seg((cx + 0.04 * math.cos(a), cy + 0.04 * math.sin(a)),
            (cx + r * 0.85 * math.cos(a), cy + r * 0.85 * math.sin(a)))


pen(THIN)
plot.comment("Living: TV unit, three-seat sofa, coffee table, rug and plant")
box(T, 1.3, 0.7, 2.9)
box(0.33, 1.55, 0.43, 2.65)
plot.polygon(rounded(2.2, 1.0, 3.1, 3.2, 0.08))
box(2.88, 1.0, 3.1, 3.2)  # Backrest
box(2.2, 1.0, 2.88, 1.2)  # Arms
box(2.2, 3.0, 2.88, 3.2)
seg((2.2, 1.8), (2.88, 1.8))
seg((2.2, 2.4), (2.88, 2.4))
box(1.25, 1.6, 1.85, 2.6)
for a, b in (((0.95, 0.75), (3.35, 0.75)), ((3.35, 0.75), (3.35, 3.45)),
             ((3.35, 3.45), (0.95, 3.45)), ((0.95, 3.45), (0.95, 0.75))):
    dashed(a, b)
plant(0.6, 3.95)

plot.comment("Dining: table for six")
box(3.9, 2.0, 5.3, 2.9)
for x in (4.25, 4.95):
    chair(x, 1.79, "S")
    chair(x, 3.11, "N")
chair(3.69, 2.45, "W")
chair(5.51, 2.45, "E")

plot.comment("Kitchen: L counter, double sink, four-burner hob, fridge, upper cabinets dashed")
box(5.0, 3.8, V0, H0)
box(6.75, 2.1, V0, 3.8)
box(6.7, 1.45, V0, 2.1)
plot.text(P(7.03, 1.78), "REF", size=1.8, anchor="center")
for y in (2.55, 2.95):
    plot.polygon(rounded(6.85, y, 7.25, y + 0.35, 0.05))
plot.circle(P(7.3, 2.92), 0.03 * S)
box(5.55, 3.85, 6.25, 4.35)
for cx, cy, r in ((5.73, 3.98, 0.08), (6.07, 3.98, 0.1), (5.73, 4.22, 0.1), (6.07, 4.22, 0.08)):
    plot.circle(P(cx, cy), r * S)
dashed((5.0, 4.05), (V0 - 0.35, 4.05))
dashed((V0 - 0.35, 4.05), (V0 - 0.35, 3.4))  # Wall cabinets stop before the sink
dashed((V0 - 0.35, 3.4), (V0, 3.4))

plot.comment("Hall: wardrobe")
wardrobe(V1, 1.6, V1 + 0.6, 3.6)

plot.comment("Bedroom 1: double bed, nightstands, wardrobe")
bed(2.15, 5.125, B12[0], 6.725, "E")
nightstand(B12[0] - 0.45, 4.6)
nightstand(B12[0] - 0.45, 6.8)
wardrobe(T, 5.6, 0.85, D - T)

plot.comment("Bedroom 2: double bed, nightstands, desk and chair")
bed(B12[1], 5.25, B12[1] + 2.0, 6.65, "W")
nightstand(B12[1], 4.72)
nightstand(B12[1], 6.72)
box(B2B[0] - 0.6, 6.1, B2B[0], 7.3)
chair(B2B[0] - 0.85, 6.7, "W")

plot.comment("Bathroom: bathtub, toilet, vanity with basin")
box(8.85, 6.6, W - T, D - T)
plot.polygon(rounded(8.93, 6.68, W - T - 0.08, D - T - 0.08, 0.15))
plot.circle(P(10.3, 6.97), 0.03 * S)
box(W - T - 0.22, 5.15, W - T, 5.65)
plot.polygon(ellipse(10.06, 5.4, 0.27, 0.19))
plot.polygon(ellipse(10.03, 5.4, 0.18, 0.12))
box(B2B[1], 5.6, B2B[1] + 0.5, 6.4)
plot.polygon(ellipse(B2B[1] + 0.25, 6.0, 0.16, 0.25))
plot.circle(P(B2B[1] + 0.06, 6.0), 0.03 * S)

# ---------------------------------------------------------------- room names and areas

ROOMS = [
    ("01", "LIVING / KITCHEN", (T, T, V0, H0), (4.6, 0.75)),
    ("02", "HALL", (V1, T, W - T, H0), (8.75, 2.6)),
    ("03", "BEDROOM 1", (T, H1, B12[0], D - T), (1.5, 6.5)),
    ("04", "BEDROOM 2", (B12[1], H1, B2B[0], D - T), (6.95, 5.65)),
    ("05", "BATH", (B2B[1], H1, W - T, D - T), (9.4, 6.15)),
]


def area(rect):
    x0, y0, x1, y1 = rect
    return (x1 - x0) * (y1 - y0)


plot.comment("Room names and floor areas")
pen(LINE)
for number, name, rect, (x, y) in ROOMS:
    plot.text(P(x, y + 0.05), name, size=2.8, anchor="bottom")
    pen(THIN)
    plot.text(P(x, y - 0.05), f"{area(rect):.2f} m2", size=2.0, anchor="top")
    pen(LINE)

# ---------------------------------------------------------------- dimensions


def dim_x(xs, y, wall_y):
    """Horizontal dimension chain at height y with 45-degree ticks; extension lines from wall_y."""
    pen(FINE)
    a, b = P(xs[0], y), P(xs[-1], y)
    plot.line((a[0] - 1.5, a[1]), (b[0] + 1.5, b[1]))
    sign = 1 if y > wall_y else -1
    for x in xs:
        px, py = P(x, y)
        plot.line((px, P(x, wall_y)[1] + sign * 1.0), (px, py + sign * 1.5))
        plot.line((px - 0.9, py - 0.9), (px + 0.9, py + 0.9))
    for x0, x1 in zip(xs, xs[1:]):
        plot.text((P((x0 + x1) / 2, y)[0], P(0, y)[1] + 0.8), f"{x1 - x0:.2f}", size=2.0,
                  anchor="bottom")


def dim_y(ys, x, wall_x):
    """Vertical dimension chain at x, text reading upward on its left."""
    pen(FINE)
    a, b = P(x, ys[0]), P(x, ys[-1])
    plot.line((a[0], a[1] - 1.5), (b[0], b[1] + 1.5))
    sign = 1 if x > wall_x else -1
    for y in ys:
        px, py = P(x, y)
        plot.line((P(wall_x, y)[0] + sign * 1.0, py), (px + sign * 1.5, py))
        plot.line((px - 0.9, py - 0.9), (px + 0.9, py + 0.9))
    for y0, y1 in zip(ys, ys[1:]):
        plot.text((P(x, 0)[0] - 0.8, P(x, (y0 + y1) / 2)[1]), f"{y1 - y0:.2f}", size=2.0,
                  anchor="bottom", angle=90)


plot.comment("Dimension chains in meters: openings, partitions and overall sizes")
openings = sorted({0, W, *[v for gap in SOUTH_WINDOWS + [ENTRANCE] for v in gap]})
dim_x(openings, -0.75, 0)
dim_x([0, W], -1.35, 0)
dim_x(sorted({0, W, B12[0] + t / 2, B2B[0] + t / 2,
              *[v for gap in NORTH_WINDOWS for v in gap]}), D + 0.75, D)
dim_y([0, H0 + t / 2, D], -0.75, 0)
dim_y([0, D], -1.35, 0)
dim_y([0, *EAST_WINDOWS[0], D], W + 0.75, W)

# ---------------------------------------------------------------- sheet annotations

plot.comment("Drawing title bubble under the plan")
pen(WALL)
plot.circle((62, 30), 6)
plot.line((68, 30), (190, 30))
pen(LINE)
plot.text((62, 30), "1", size=5, anchor="center")
plot.text((71, 31.5), "FLOOR PLAN - LEVEL 1", size=5)
plot.text((71, 28.5), "SCALE 1:50   DIMENSIONS IN METERS", size=2.5, anchor="top-left")

plot.comment("North arrow")
NX, NY = 352, 258
pen(LINE)
plot.circle((NX, NY), 11)
plot.polygon([(NX, NY + 9), (NX - 4.5, NY - 7), (NX, NY - 3.5)], fill=True)
plot.polygon([(NX, NY + 9), (NX + 4.5, NY - 7), (NX, NY - 3.5)])
plot.text((NX, NY + 13), "N", size=5, anchor="bottom")

plot.comment("Room schedule table")
TX, TY, ROW = 302, 225, 7
pen(LINE)
plot.text((TX, TY + 3), "ROOM SCHEDULE", size=3.5)
plot.rect((TX, TY - ROW * (len(ROOMS) + 2)), (100, ROW * (len(ROOMS) + 2)))
for i in range(1, len(ROOMS) + 2):
    pen(FINE if 1 < i < len(ROOMS) + 1 else LINE)
    plot.line((TX, TY - ROW * i), (TX + 100, TY - ROW * i))
pen(FINE)
for x in (TX + 12, TX + 72):
    plot.line((x, TY), (x, TY - ROW * (len(ROOMS) + 2)))
pen(LINE)
rows = [("NO.", "ROOM", "AREA m2")]
rows += [(number, name, f"{area(rect):.2f}") for number, name, rect, _ in ROOMS]
rows += [("", "TOTAL NET FLOOR AREA", f"{sum(area(r[2]) for r in ROOMS):.2f}")]
for i, (number, name, value) in enumerate(rows):
    y = TY - ROW * i - ROW / 2
    if number:
        plot.text((TX + 6, y), number, size=2.3, anchor="center")
    plot.text((TX + 14, y), name, size=2.3, anchor="left")
    plot.text((TX + 98, y), value, size=2.3, anchor="right")

plot.comment("Legend")
LX, LY = 302, 160
plot.text((LX, LY), "LEGEND", size=3.5)
pen(WALL)
plot.rect((LX, LY - 10), (12, 4), fill=True)
pen(LINE)
plot.text((LX + 16, LY - 8), "WALL IN SECTION", size=2.3, anchor="left")
plot.rect((LX, LY - 19), (12, 4))
plot.line((LX, LY - 17.4), (LX + 12, LY - 17.4))
plot.line((LX, LY - 16.6), (LX + 12, LY - 16.6))
plot.text((LX + 16, LY - 17), "WINDOW, DOUBLE GLAZED", size=2.3, anchor="left")
pen(THIN)
for x in range(4):
    plot.line((LX + 3 * x, LY - 26), (LX + 3 * x + 1.8, LY - 26))
plot.text((LX + 16, LY - 26), "OVERHEAD / BEYOND CUT", size=2.3, anchor="left")
pen(LINE)
plot.line((LX, LY - 35), (LX, LY - 31))
plot.arc((LX, LY - 35), 4, 90, -90)
plot.text((LX + 16, LY - 35), "DOOR SWING", size=2.3, anchor="left")

plot.comment("Scale bar 0 to 5 m")
BX, BY = 302, 95
for i in range(5):
    pen(WALL)
    plot.rect((BX + i * S, BY), (S, 2.5), fill=i % 2 == 0)
    pen(LINE)
    plot.text((BX + i * S, BY + 3.5), str(i), size=2.2, anchor="bottom")
plot.text((BX + 5 * S, BY + 3.5), "5 m", size=2.2, anchor="bottom")

plot.comment("Title block")
pen(WALL)
plot.rect((300, 15), (105, 65))
pen(LINE)
for y in (63, 48, 33):
    plot.line((300, y), (405, y))
plot.line((352.5, 15), (352.5, 48))
pen(THIN)
for x, y, label in ((303, 77, "PROJECT"), (303, 60, "DRAWING"), (303, 45, "SCALE"),
                    (303, 30, "DATE"), (355.5, 30, "DRAWN BY"), (355.5, 45, "SHEET")):
    plot.text((x, y), label, size=1.8, anchor="top-left")
pen(LINE)
plot.text((303, 66.5), "APARTMENT 4B - DUPLEX", size=4)
plot.text((303, 51.5), "FLOOR PLAN - LEVEL 1", size=3.5)
plot.text((303, 37), "1:50 (A3)", size=3.2)
plot.text((355.5, 37), "A-101", size=3.2)
plot.text((303, 19), "2026-12-15", size=3.2)
plot.text((355.5, 19), "CLAUDE", size=3.2)
