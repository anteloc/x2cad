"""Full throttle: a mid-engined supercar flat out on a highway at sunset, as a panning shot.

The car is sharp; the world behind it smears into horizontal streaks. Everything is drawn front
to back: each part hides the lines of whatever is drawn after it, cut with pyclipper, so the
plot has no overlapping ink. The car is modeled in meters (x forward, y up) and the road in
perspective, with the camera 0.6 m above the asphalt. Pens are colors: it needs 11 of them.
Run: uv run --extra preview svg2hpgl draw examples/highway.py
"""

import math
import random
from itertools import pairwise

import pyclipper as pc

from svg2hpgl import Plot

W, H = 297, 210  # A4 landscape
FRAME = 9  # Margin to the picture frame
YH = 70  # Horizon height
S = 40  # Sheet mm per meter on the car's plane
D_CAR = 6.5  # Distance from the camera to the car's lane center (m)
H_CAM = 0.6  # Camera height (m)
X0 = 66  # Sheet x of the car's tail

plot = Plot(W, H)
rng = random.Random(911)

BLACK, ORANGE, MAGENTA, BLUE, RED, CYAN, PURPLE, YELLOW, GRAY, NAVY, PINK = range(1, 12)
for pen, color, width in [
    (BLACK, "black", 0.35),
    (ORANGE, "#ff7a00", 0.25),
    (MAGENTA, "#d4167f", 0.2),
    (BLUE, "#2338c8", 0.2),
    (RED, "#e30613", 0.35),
    (CYAN, "#00a8d6", 0.3),
    (PURPLE, "#5b1f8f", 0.2),
    (YELLOW, "#f5b800", 0.25),
    (GRAY, "#707070", 0.2),
    (NAVY, "#14235e", 0.25),
    (PINK, "#ff3d77", 0.3),
]:
    plot.pen(pen, color=color, width=width)


# --- Geometry helpers ---------------------------------------------------------------------


def car(points):
    """Sheet points of car coordinates in meters: x forward from the tail, y up from the road."""
    return [(X0 + S * x, YH - S * H_CAM + S * y) for x, y in points]


def road_y(d, height=0):
    """Sheet height of a point `height` m above the road, d m from the camera."""
    return YH + S * D_CAR * (height - H_CAM) / d


def arc(center, r, start, end, n=24):
    """Points on a circle, counterclockwise from start to end degrees."""
    return [
        (center[0] + r * math.cos(math.radians(a)), center[1] + r * math.sin(math.radians(a)))
        for a in (start + (end - start) * i / n for i in range(n + 1))
    ]


def circle(center, r, n=32):
    return arc(center, r, 0, 360, n)[:-1]


def smooth(points, n=6):
    """Catmull-Rom curve through the points, as a polyline."""
    padded = [points[0], *points, points[-1]]
    curve = [points[0]]
    for p0, p1, p2, p3 in zip(padded, padded[1:], padded[2:], padded[3:]):
        for j in range(1, n + 1):
            t = j / n
            curve.append(
                tuple(
                    0.5
                    * (
                        2 * b
                        + (c - a) * t
                        + (2 * a - 5 * b + 4 * c - d) * t * t
                        + (3 * b - a - 3 * c + d) * t**3
                    )
                    for a, b, c, d in zip(p0, p1, p2, p3)
                )
            )
    return curve


# --- Hidden-line drawing: pyclipper works on integers, so 1 unit is 1 µm -----------------

UNIT = 1000


def _int(path):
    return [(round(x * UNIT), round(y * UNIT)) for x, y in path]


def _mm(path):
    return [(x / UNIT, y / UNIT) for x, y in path]


def _region(points):
    path = _int(points)
    return path if pc.Area(path) >= 0 else path[::-1]  # One winding, so regions add up


def clip(lines, regions, inside):
    """Open polylines cut by closed regions: the parts inside them or, if not, outside them."""
    if not lines:
        return []
    clipper = pc.Pyclipper()
    clipper.AddPaths([_int(line) for line in lines], pc.PT_SUBJECT, False)
    clipper.AddPaths(regions, pc.PT_CLIP, True)
    kind = pc.CT_INTERSECTION if inside else pc.CT_DIFFERENCE
    tree = clipper.Execute2(kind, pc.PFT_NONZERO, pc.PFT_NONZERO)
    return [_mm(path) for path in pc.OpenPathsFromPolyTree(tree)]


PAGE = [_region([(FRAME, FRAME), (W - FRAME, FRAME), (W - FRAME, H - FRAME), (FRAME, H - FRAME)])]
# Regions of everything drawn so far, which hide what is drawn from now on. The speck below the
# page is there because pyclipper drops open lines that lie wholly below every region.
SOLID = [_region([(-60, -60), (-59, -60), (-59, -59)])]


def ink(lines):
    """Plot polylines with the current pen, inside the frame and not behind a drawn part."""
    lines = clip(lines, PAGE, inside=True)
    lines = clip(lines, SOLID, inside=False)
    for line in lines:
        if len(line) > 2 or math.dist(line[0], line[-1]) > 0.05:
            plot.line(*line)


def stripes(points, offsets, angle=0):
    """Parallel lines at the given distances from the origin, cut to the polygon."""
    a = math.radians(angle)
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    lines = [
        [
            (o * n[0] - 400 * d[0], o * n[1] - 400 * d[1]),
            (o * n[0] + 400 * d[0], o * n[1] + 400 * d[1]),
        ]
        for o in offsets
    ]
    return clip(lines, [_region(points)], inside=True)


def ramp(start, stop, gap0, gap1=None):
    """Positions from start up to stop whose gap changes linearly from gap0 to gap1."""
    gap1 = gap0 if gap1 is None else gap1
    positions, t = [], start
    while t < stop:
        positions.append(t)
        t += gap0 + (gap1 - gap0) * (t - start) / (stop - start)
    return positions


def shape(points, pen=BLACK, fill=None, fill_pen=None, solid=True):
    """Outline a polygon, with optional (offsets, angle) hatching, and hide what comes after it."""
    if fill:
        plot.pen(fill_pen or pen)
        ink(stripes(points, *fill))
    plot.pen(pen)
    ink([[*points, points[0]]])
    if solid:
        SOLID.append(_region(points))


def band(points, pen, gap0, gap1=None, angle=0, outline=None, **style):
    """Hatch a polygon with lines `gap0` apart at the bottom and `gap1` at the top."""
    ys = [p[1] for p in points]
    shape(
        points,
        pen=outline or pen,
        fill=(ramp(min(ys), max(ys), gap0, gap1), angle),
        fill_pen=pen,
        **style,
    )


def smear(lines, hole, shortest=12, longest=90):
    """Break horizontal lines into random streaks; `hole` is the share of each line left empty."""
    streaks = []
    for line in lines:
        y = line[0][1]
        x0, x1 = min(p[0] for p in line), max(p[0] for p in line)
        x = x0 - rng.uniform(0, shortest)
        while x < x1:
            length = rng.uniform(shortest, longest)
            if max(x, x0) < min(x + length, x1):
                streaks.append([(max(x, x0), y), (min(x + length, x1), y)])
            x += length * (1 + hole / (1 - hole) * rng.uniform(0.3, 1.7))
    return streaks


STEP = 0.5


def dashes(path, dash, gap, grow=0):
    """Dashes along a polyline; each gap is `grow` times its distance from the start longer."""
    points = [path[0]]
    for a, b in pairwise(path):
        n = max(1, round(math.dist(a, b) / STEP))
        points += [
            (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)
        ]
    out, i = [], 0
    while i < len(points) - 1:
        j = min(i + max(1, round(dash / STEP)), len(points) - 1)
        out.append(points[i : j + 1])
        i = j + max(1, round((gap + grow * i * STEP) / STEP))
    return out


section = plot.comment

# --- 1. The car, nearest part first ------------------------------------------------------

# Upper line from the tail to the nose, then the outline around the wheel arches and back.
TOP = [
    *smooth([(0.04, 0.80), (0.55, 0.93), (1.2, 1.0), (1.8, 1.10), (2.25, 1.14), (2.65, 1.12)]),
    (3.30, 0.88),
    *smooth([(3.30, 0.88), (3.9, 0.78), (4.35, 0.64), (4.57, 0.46)])[1:],
]
ARCH = 0.43  # Wheel arch radius
WHEELS = [((0.90, 0.34), 0.35), ((3.60, 0.34), 0.34)]  # Rear and front: center, tire radius
ARCH_ANGLES = (-27.7, 207.7)  # The arch meets the 0.14 m sill line at these angles
BODY = [
    *TOP,
    *smooth([(4.57, 0.46), (4.64, 0.34), (4.57, 0.21), (4.38, 0.14)])[1:],
    *arc(WHEELS[1][0], ARCH, *ARCH_ANGLES),
    *arc(WHEELS[0][0], ARCH, *ARCH_ANGLES),
    *smooth([(0.12, 0.16), (0.10, 0.24), (0.04, 0.38), (0.0, 0.62), (0.04, 0.80)]),
]

section("Car: rear wing", id="car-wing")
for x in (0.18, 0.40):
    shape(car([(x, 0.88), (x + 0.06, 0.88), (x + 0.05, 1.10), (x - 0.01, 1.10)]), pen=GRAY)
band(
    car([(-0.12, 1.10), (-0.13, 1.21), (0.10, 1.25), (0.52, 1.21), (0.54, 1.14), (0.30, 1.11)]),
    BLACK,
    0.4,
)


def polar(center, r, degrees):
    return (
        center[0] + r * math.cos(math.radians(degrees)),
        center[1] + r * math.sin(math.radians(degrees)),
    )


section("Car: wheels, rims and tires", id="car-wheels")
for (center, tire), turn in zip(WHEELS, (12, 40)):
    rim = tire - 0.105
    for k in range(5):
        a = turn + 72 * k
        shape(
            car(
                [
                    polar(center, 0.07, a - 10),
                    polar(center, rim * 0.92, a - 5),
                    polar(center, rim * 0.92, a + 5),
                    polar(center, 0.07, a + 10),
                ]
            )
        )
    shape(car(circle(center, 0.06, 16)), pen=GRAY)
    ys = [car([polar(center, rim, 90)])[0][1], car([polar(center, rim, 270)])[0][1]]
    shape(car(circle(center, rim)), pen=GRAY, fill=(ramp(min(ys), max(ys), 0.55), 0))
    band(car(circle(center, tire, 40)), BLACK, 0.4)

section("Car: wheel wells", id="car-wells")
for center, _ in WHEELS:
    well = car(arc(center, ARCH, *ARCH_ANGLES))
    ys = [p[1] for p in well]
    shape(well, pen=BLACK, fill=(ramp(min(ys), max(ys), 0.5), 0), solid=False)
    SOLID.append(_region(well))

section("Car: lights and mirror", id="car-lights")
band(car([(0.08, 0.63), (0.38, 0.80), (0.36, 0.85), (0.09, 0.74)]), RED, 0.4)
band(
    car([(3.95, 0.68), (4.36, 0.62), (4.49, 0.51), (4.38, 0.49), (3.95, 0.60)]),
    YELLOW,
    0.4,
    outline=BLACK,
)
shape(car([(3.02, 0.97), (3.12, 1.03), (3.20, 1.03), (3.14, 0.96)]))

section("Car: side glass", id="car-glass")
glass = [
    (1.80, 0.95),
    *smooth([(1.80, 0.95), (2.05, 1.085), (2.30, 1.115), (2.60, 1.09), (3.02, 0.93)])[1:],
]
shape(car(glass), pen=BLACK, fill=(ramp(-300, 300, 0.9), 35), fill_pen=CYAN)

section("Car: door, intake, decal and gloss", id="car-trim")
plot.pen(BLACK)
band(car([(1.30, 0.14), (3.22, 0.14), (3.22, 0.22), (1.30, 0.22)]), BLACK, 0.45)
band(car([(3.98, 0.14), (4.40, 0.14), (4.53, 0.21), (4.42, 0.26), (3.98, 0.23)]), BLACK, 0.45)
decal = car([(2.08, 0.46), (2.64, 0.46), (2.64, 0.61), (2.08, 0.61)])
shape(decal)
plot.text(car([(2.36, 0.535)])[0], "HP-GL/2", size=3.2, anchor="center")
shape(car([(1.30, 0.82), (1.72, 0.72), (1.72, 0.42), (1.38, 0.50)]), fill=(ramp(-300, 300, 0.5), 0))
ink(
    [
        car(smooth([(2.98, 0.93), (2.95, 0.60), (2.98, 0.26)])),
        car(smooth([(1.80, 0.94), (1.76, 0.62), (1.78, 0.26)])),
    ]
)
shape(
    car([(0.50, 0.90), (1.3, 0.965), (1.75, 1.04), (1.72, 1.015), (1.3, 0.94), (0.50, 0.875)]),
    pen=CYAN,
)
shape(
    car([(3.40, 0.855), (3.95, 0.765), (4.33, 0.625), (4.30, 0.60), (3.95, 0.735), (3.40, 0.825)]),
    pen=ORANGE,
)

section("Car: body", id="car-body")
band(car(BODY), NAVY, 0.55, 1.9, outline=BLACK)

section("Car: shadow on the asphalt", id="car-shadow")
ground = car([(0, 0)])[0][1]
shadow = [
    (X0 + S * 2.3 + S * 2.55 * math.cos(a), ground - 0.8 + 1.8 * math.sin(a))
    for a in (2 * math.pi * i / 48 for i in range(48))
]
band(shadow, BLACK, 0.45)

# --- 2. Motion: exhaust flame, tail streaks and airflow over the roof --------------------

section("Exhaust flame", id="flame")
for length, half, pen in [(0.5, 0.05, YELLOW), (0.85, 0.08, ORANGE), (1.3, 0.11, RED)]:
    tongue = [
        (0.08, 0.30 + half),
        (-length * 0.5, 0.30 + half * 0.8),
        (-length, 0.30 + rng.uniform(-0.01, 0.01)),
        (-length * 0.5, 0.30 - half * 0.8),
        (0.08, 0.30 - half),
    ]
    band(car(tongue), pen, 0.4)

section("Tail streaks", id="tail-streaks")
for y in ramp(0.14, 0.80, 0.07):
    plot.pen(rng.choice([MAGENTA, CYAN, ORANGE, PINK, YELLOW]))
    ink(dashes(car([(-0.02, y), (-0.02 - rng.uniform(0.6, 3.2), y)]), rng.uniform(8, 22), 2, 0.12))


def airflow(offset, pen, dash, gap, grow, tail):
    """A streamline following the car's upper line `offset` mm above it, then trailing behind."""
    path = car(TOP)[::-1]
    path = [
        (path[0][0] + 30, path[0][1] + offset),
        *((x, y + offset) for x, y in path),
        (path[-1][0] - tail, path[-1][1] + offset),
    ]
    plot.pen(pen)
    ink(dashes(path, dash, gap, grow))


section("Airflow over the roof", id="airflow")
for offset, pen, dash, gap, grow, tail in [
    (2.5, CYAN, 30, 4, 0.04, 100),
    (5, MAGENTA, 24, 4, 0.06, 80),
    (8, CYAN, 18, 5, 0.08, 70),
    (11.5, PINK, 14, 6, 0.1, 55),
    (15.5, YELLOW, 10, 7, 0.12, 45),
    (20, ORANGE, 8, 9, 0.15, 30),
]:
    airflow(offset, pen, dash, gap, grow, tail)

# --- 3. Light poles, smeared by the speed ------------------------------------------------

section("Light poles", id="poles")
for x in (30, 100, 262):
    foot, top = road_y(24), road_y(24, 10)
    shape(
        [(x - 1.6, foot), (x + 1.6, foot), (x + 1.6, top), (x - 1.6, top)],
        pen=GRAY,
        fill=(ramp(x - 1.6, x + 1.6, 1.1), -90),
    )
    shape(
        [(x - 12, top - 2), (x + 1.6, top - 2), (x + 1.6, top), (x - 12, top)],
        pen=GRAY,
        fill=(ramp(top - 2, top, 0.7), 0),
    )
    plot.pen(YELLOW)
    ink([[(x - 11 + dx, top - 3), (x - 11 + dx * 2.4, top - 22)] for dx in (-2, 0, 2)])

# --- 4. Guardrail, lane lines and asphalt ------------------------------------------------

section("Guardrail", id="rail")
plot.pen(GRAY)
for height in (0.5, 0.8):
    ink(smear([[(0, road_y(18, height)), (W, road_y(18, height))]], 0.08, 40, 160))
for x in ramp(FRAME, W, 9, 16):
    ink([[(x, road_y(18)), (x, road_y(18, 0.85))]])

section("Lane lines", id="lane-lines")
K = S * D_CAR * H_CAM
for d, dashed in [(3.0, False), (4.65, True), (8.35, True), (12.05, True), (15.75, False)]:
    thick = 0.15 * K / d**2
    plot.pen(BLUE)
    y = road_y(d)
    if dashed:
        x, row = FRAME - rng.uniform(0, 60), []
        while x < W:
            length = rng.uniform(40, 80)
            row.append((x, x + length))
            x += length + rng.uniform(35, 70)
    else:
        row = [(a[0][0], a[-1][0]) for a in smear([[(0, 0), (W, 0)]], 0.06, 60, 200)]
    for x0, x1 in row:
        if thick < 0.6:
            ink([[(x0, y), (x1, y)]])
        else:
            band(
                [
                    (x0, y - thick / 2),
                    (x1, y - thick / 2),
                    (x1, y + thick / 2),
                    (x0, y + thick / 2),
                ],
                BLUE,
                0.4,
                solid=False,
            )

section("Asphalt and verge streaks", id="asphalt")
plot.pen(GRAY)
verge_top = road_y(3.0)
for y in (verge_top - t for t in ramp(1.5, verge_top - FRAME, 1.0, 4.5)):
    ink(smear([[(0, y), (W, y)]], 0.55, 15, 110))
for d in (3.4 + 0.35 * i for i in range(41)):
    ink(smear([[(0, road_y(d)), (W, road_y(d))]], 0.6, 15, 110))
for pen in (CYAN, MAGENTA, PINK, BLUE):  # Reflections of the lights streaking over the asphalt
    plot.pen(pen)
    for _ in range(9):
        y, x = rng.uniform(FRAME + 3, road_y(4.0)), rng.uniform(FRAME, W - FRAME)
        ink(dashes([(x, y), (x - rng.uniform(25, 90), y)], 14, 3, 0.1))
plot.pen(PURPLE)
for y in ramp(road_y(18) + 0.5, YH, 0.7):
    ink(smear([[(0, y), (W, y)]], 0.45, 15, 90))

# --- 5. Mountains ------------------------------------------------------------------------


def ridge(amp, parts):
    """Mountain polygon standing on the horizon."""
    points = [
        (x, YH + amp * sum(a * (1 - abs(math.sin(f * x + p))) for a, f, p in parts))
        for x in range(FRAME, W - FRAME + 1, 2)
    ]
    return [(FRAME, YH), *points, (W - FRAME, YH)]


def mountains(amp, parts, pen, gap):
    region = ridge(amp, parts)
    plot.pen(pen)
    ink(smear(stripes(region, ramp(YH, YH + amp, gap), 0), 0.3, 15, 80))
    ink([region[1:-1]])
    SOLID.append(_region(region))


section("Mountains: near range", id="mountains-near")
mountains(20, [(0.5, 0.031, 1.0), (0.3, 0.083, 2.0), (0.2, 0.21, 0.5)], PURPLE, 0.9)

section("Mountains: far range", id="mountains-far")
mountains(36, [(0.5, 0.022, 4.0), (0.3, 0.061, 1.0), (0.2, 0.17, 3.0)], BLUE, 1.8)

# --- 6. Retro sun, smeared to the left ---------------------------------------------------

section("Sun with horizontal slits", id="sun")
SX, R_SUN = 175, 58
disc = [
    (SX + R_SUN * math.cos(math.radians(a)), YH + R_SUN * math.sin(math.radians(a)))
    for a in range(0, 181, 4)
]
rows = [t for t in ramp(0.3, R_SUN, 0.7) if t % 5 >= 3.6 * max(0, 1 - t / 42)]
for pen, lo, hi in [(PINK, 0, 20), (ORANGE, 20, 42), (YELLOW, 42, R_SUN)]:
    plot.pen(pen)
    for t in (t for t in rows if lo <= t < hi):
        left = SX - math.sqrt(R_SUN**2 - t**2)
        ink(stripes(disc, [YH + t], 0))
        ink(dashes([(left, YH + t), (left - rng.uniform(0, 70), YH + t)], 12, 2, 0.15))
shape(disc, pen=ORANGE, solid=True)

# --- 7. Sky: horizontal streaks that cool from the horizon glow upward -------------------

section("Sky gradient", id="sky")
for y in ramp(YH, H - FRAME, 0.8, 9):
    dy = y - YH
    plot.pen(
        YELLOW
        if dy < 8
        else ORANGE
        if dy < 24
        else MAGENTA
        if dy < 60
        else PURPLE
        if dy < 95
        else BLUE
    )
    ink(smear([[(0, y), (W, y)]], min(0.9, 0.03 + dy / 170), 10, max(30, 130 - dy)))
for pen in (CYAN, MAGENTA, YELLOW, PINK, ORANGE):  # Specks of light rushing by
    plot.pen(pen)
    for _ in range(14):
        y, x = rng.uniform(YH + 25, H - FRAME - 4), rng.uniform(FRAME, W - FRAME)
        ink(dashes([(x, y), (x - rng.uniform(8, 40), y)], 6, 2, 0.2))

# --- 8. Frame and caption ----------------------------------------------------------------

section("Frame and caption", id="frame")
plot.pen(BLACK)
plot.rect((FRAME, FRAME), (W - 2 * FRAME, H - 2 * FRAME))
plot.text((FRAME, 3.2), "NO LIMIT", size=3, anchor="bottom-left")
plot.text((W - FRAME, 3.2), "312 KM/H", size=3, anchor="bottom-right")
