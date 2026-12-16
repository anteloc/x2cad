"""Porsche 911 2.4 coupe (1972-73) general arrangement: an engineering drawing on an A3 sheet.

Run: uv run --extra preview --extra sculpt --extra cad svg2hpgl draw examples/porsche911.py

Each part of the toolset draws what it does best on one Plot:
- drafting: the ISO sheet, views at a scale, dimensions, balloons, tables and title block;
- sculpt: the organic shapes, such as the body shells, seats and the engine's ducts;
- cad: build123d solids projected with hidden-line removal, for the wheels with their
  brake discs, and section B-B through a cylinder pair of the flat-six;
- Plot: the remaining exact parts, with ISO hidden and center lines.

Car geometry is in millimeters from nominal published data, approximate.
An unofficial illustration, not a manufacturer drawing.
"""

import math
from contextlib import contextmanager

import build123d as bd

from svg2hpgl import Plot, cad
from svg2hpgl import drafting as d
from svg2hpgl import sculpt as s

plot = Plot(420, 297)  # A3 landscape
THICK, THIN, AIR, GRID = d.THICK, d.THIN, 3, 4
d.pens(plot, 0.5)  # 0.5 mm visible outlines; 0.25 mm thin lines, hidden lines and text
plot.pen(AIR, color="#2b6cb0", width=0.25)  # Cooling air flow
plot.pen(GRID, color="#a3adb8", width=0.13)  # Vehicle body grid

# Nominal car data, mm
LENGTH, WIDTH, HEIGHT = 4163, 1610, 1320
WHEELBASE, TRACK_F, TRACK_R = 2271, 1360, 1342
FRONT_AXLE = 820  # From the front bumper
REAR_AXLE = FRONT_AXLE + WHEELBASE
HUB_Z = TIRE_R = 310

# Views in first-angle projection: the plan below the left elevation, and the front
# elevation, seen from the front of the car, to the right of it.
SIDE = d.View(plot, (32, 205), 1 / 20, size=2.0)  # x from the front bumper, y up from ground
PLAN = d.View(plot, (32, 140), 1 / 20, size=2.0)  # x as SIDE, y toward the car's right
FRONT = d.View(plot, (295, 205), 1 / 20, size=2.0)  # x toward the car's left, y up
ENGINE = d.View(plot, (331, 128), 1 / 5, size=2.0)  # Section B-B: x across, y up from the crank
WHEELS = d.View(plot, SIDE.origin, SIDE.scale, size=2.0, thick=THIN)  # Fine detail at 1:20

# ---------------------------------------------------------------- helpers


def spline(points, n=4, closed=True):
    """Catmull-Rom points through the points, for sculpted shapes; repeat a point for a corner."""
    m = len(points)
    out = []
    for i in range(m if closed else m - 1):
        if closed:
            p0, p1, p2, p3 = (points[(i + j) % m] for j in (-1, 0, 1, 2))
        else:
            p0, p1, p2, p3 = (points[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2))
        if p1 == p2:
            continue
        for step in range(n):
            t = step / n
            out.append(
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
    if not closed:
        out.append(points[-1])
    return [p for i, p in enumerate(out) if i == 0 or math.dist(p, out[i - 1]) > 1e-6]


def mirror(half):
    """Closed outline symmetric about y = 0 from its y >= 0 half, which ends on the axis."""
    return half + [(x, -y) for x, y in reversed(half) if y]


def ellipse_pts(center, rx, ry, angle=0, n=40):
    cx, cy = center
    a = math.radians(angle)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
    return pts


def turned_rect(center, size, angle):
    cx, cy = center
    w, h = size
    a = math.radians(angle)
    corners = ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))
    return [
        (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
        for x, y in corners
    ]


def poly(view, points, closed=True):
    if closed:
        plot.polygon(view.points(points))
    else:
        plot.line(*view.points(points))


def rect(view, center, size):
    (cx, cy), (w, h) = center, size
    plot.rect(view(cx - w / 2, cy - h / 2), (view.length(w), view.length(h)))


def circ(view, center, r):
    plot.circle(view(*center), view.length(r))


@contextmanager
def hidden():
    """Thin hidden lines (ISO 128 type 02) for parts inside the body."""
    plot.pen(THIN)
    plot.line_type("hidden")
    yield
    plot.line_type()


def glass(view, points, smooth=False):
    """Glazing: its outline and two short glint lines. Glass is never hatched like a section."""
    plot.pen(THIN)
    if smooth:
        plot.spline(view.points(points), closed=True)
        ring = view.points(spline(points))
    else:
        ring = view.points(points)
        plot.polygon(ring)
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    half = 0.18 * min(max(xs) - min(xs), max(ys) - min(ys))
    c, s_ = math.cos(math.radians(60)), math.sin(math.radians(60))
    for shift in (-0.8, 0.8):
        x, y = cx + shift, cy - shift * 0.5
        plot.line((x - c * half, y - s_ * half), (x + c * half, y + s_ * half))


def approach(view, low, axle, sign):
    """The approach (sign -1) or departure (sign 1) angle: the ground line touching the tire
    and passing the overhang's lowest point `low`. Draw it, and dimension its angle."""
    (px, pz), (cx, cz) = low, (axle, HUB_Z)
    phi = math.atan2(cz - pz, cx - px)
    beta = math.asin(TIRE_R / math.dist(low, (cx, cz)))
    a = phi + sign * beta  # Direction from the low point along the tangent toward the ground.
    t = -pz / math.sin(a)
    ground = (px + t * math.cos(a), 0)
    plot.pen(THIN)
    plot.line(view(*ground), view(*low))
    slope = math.degrees(math.atan2(pz, px - ground[0]))  # Up from the ground toward low.
    start, end = sorted((slope % 360, 180.0 if sign < 0 else 0.0))
    view.angular(ground, start, end, 20)


# ---------------------------------------------------------------- 3D models (build123d)

ALONG_Y = bd.Rot(90, 0, 0)  # Turns a Z-axis cylinder to run along Y.


def ring(r_out, r_in, y0, y1):
    center = bd.Pos(0, (y0 + y1) / 2, 0) * ALONG_Y
    return center * bd.Cylinder(r_out, y1 - y0) - center * bd.Cylinder(r_in, y1 - y0)


def wheel(x, z):
    """Tire 185/70 R15 on a forged five-spoke wheel, with its brake disc and caliper.
    The axle runs along Y, and the wheel's face looks toward -Y, at the viewer."""
    # An elliptical section has no tangent edges, so only its outline and bead show.
    tire = bd.revolve(bd.Plane.XY * bd.Pos(250, 0) * bd.Ellipse(60, 92.5), bd.Axis.Y)
    face = bd.Pos(0, -60, 0) * ALONG_Y * bd.Cylinder(190, 20)
    for i in range(5):
        a = 90 + 72 * i  # Spokes; the windows lie between them.
        corners = [(172, a + 13), (172, a + 59), (95, a + 41), (95, a + 31)]
        pts = [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for r, t in corners]
        window = bd.offset(bd.offset(bd.Polygon(*pts), -11), 11, kind=bd.Kind.ARC)
        face -= bd.extrude(bd.Plane.XZ * window, amount=150, both=True)
    face += ring(205, 186, -95, -84)  # Rim flange
    face += bd.Pos(0, -72, 0) * ALONG_Y * bd.Cylinder(72, 8)  # Hub
    face += bd.Pos(0, -78, 0) * ALONG_Y * bd.Cylinder(38, 8)  # Hub cap
    for i in range(5):
        a = math.radians(126 + 72 * i)
        face += bd.Pos(55 * math.cos(a), -76, 55 * math.sin(a)) * ALONG_Y * bd.Cylinder(9, 6)
    disc = bd.Pos(0, 10, 0) * ALONG_Y * bd.Cylinder(142, 20)
    caliper = bd.Pos(118, 0, 92) * bd.Rot(0, -38, 0) * bd.Box(55, 70, 105)
    return [bd.Pos(x, 0, z) * part for part in (tire, face, disc, caliper)]


THROW, ROD, PIN = 35.2, 127.8, 34.0  # Crank radius, rod length, piston pin to crown
DEPTH = 110  # Depth of the castings along the crank axis (Y)
VALVES = ((32, 23), (-30, 20))  # Intake and exhaust: angle from the cylinder axis, disc radius


def block(cx, cz, w, h, depth=DEPTH):
    return bd.Pos(cx, 0, cz) * bd.Box(w, depth, h)


def along_x(r, x0, x1):
    return bd.Pos((x0 + x1) / 2, 0, 0) * bd.Rot(0, 90, 0) * bd.Cylinder(r, abs(x1 - x0))


def valve(index, t, sign=1):
    """A point t mm along a valve axis from its seat on the chamber, as (x, z)."""
    a = math.radians(VALVES[index][0])
    seat = (193 + 46 * math.cos(a), 46 * math.sin(a))
    return (sign * (seat[0] + t * math.cos(a)), seat[1] + t * math.sin(a))


def bore(p, q, r):
    """A cylinder of radius r from (x, z) point p to q."""
    (x0, z0), (x1, z1) = p, q
    tilt = math.degrees(math.atan2(x1 - x0, z1 - z0))  # From +Z toward +X
    return (
        bd.Pos((x0 + x1) / 2, 0, (z0 + z1) / 2)
        * bd.Rot(0, tilt, 0)
        * bd.Cylinder(r, math.dist(p, q))
    )


def engine():
    """One opposed cylinder pair of the flat-six, to cut at Y = 0 through both rods.
    X runs across the car and Z up from the crank axis. Returns (part, hatch angle) pairs."""
    case = block(0, -5, 200, 215) + block(0, -118, 140, 36)
    case -= ALONG_Y * bd.Cylinder(70, DEPTH + 2)
    case -= block(0, 0, 262, 98, DEPTH - 30)  # Cylinder openings
    halves = [case.split(bd.Plane.YZ, keep=keep) for keep in (bd.Keep.BOTTOM, bd.Keep.TOP)]
    web = bd.extrude(bd.Plane.XZ * bd.SlotCenterToCenter(2 * THROW, 84, rotation=90), amount=14)
    crank = bd.Pos(0, 22, 0) * web + bd.Pos(0, 30, 0) * ALONG_Y * bd.Cylinder(30, 30)
    for z in (-THROW, THROW):
        crank += bd.Pos(0, 0, z) * ALONG_Y * bd.Cylinder(26, 24)
    # The left bank, at negative X. The right bank is its mirror image.
    small = -math.sqrt(ROD**2 - THROW**2)
    crown = small - PIN
    big_end = bd.Pos(0, 0, -THROW) * ALONG_Y * (bd.Cylinder(34, 20) - bd.Cylinder(26, 20))
    small_end = bd.Pos(small, 0, 0) * ALONG_Y * (bd.Cylinder(15, 18) - bd.Cylinder(11, 18))
    shank = bd.Polygon((0, -THROW + 12), (small, 8), (small, -8), (0, -THROW - 12))
    rod = bd.extrude(bd.Plane.XZ * shank, amount=8, both=True)
    rod -= bd.Pos(0, 0, -THROW) * ALONG_Y * bd.Cylinder(30, 20)
    rod -= bd.Pos(small, 0, 0) * ALONG_Y * bd.Cylinder(13, 20)
    rod += big_end + small_end
    piston = along_x(41.5, crown, crown + 67) - along_x(35, crown + 14, crown + 67)
    for groove in (6, 11, 16):  # Ring grooves
        piston -= along_x(42, crown + groove - 1, crown + groove + 1) - along_x(
            38.5, crown + groove - 1, crown + groove + 1
        )
    piston += bd.Pos(small, 0, 0) * ALONG_Y * (bd.Cylinder(15, 70) - bd.Cylinder(11, 70))
    barrel = along_x(49, -82, -200) - along_x(42, -80, -202)
    for u in range(104, 200, 7):  # Cooling fins
        barrel += along_x(63, -u + 1.5, -u - 1.5) - along_x(48, -u + 1.5, -u - 1.5)
    head = block(-245, 0, 90, 160) + block(-320, 0, 64, 170)
    head -= bd.Pos(-193, 0, 0) * bd.Sphere(46)  # Hemispherical chamber
    head -= block(-320, 0, 48, 144, DEPTH + 2)  # Cam housing
    head -= bore((-236, 33), (-244, 95), 17)  # Intake port
    head -= bore((-236, -33), (-244, -95), 15)  # Exhaust port
    for index in (0, 1):  # Valve guides and spring pockets
        head -= bore(valve(index, 4, -1), valve(index, 50, -1), 6)
        head -= bore(valve(index, 46, -1), valve(index, 80, -1), 15)
    left = [rod, piston, barrel, head]
    right = [
        rod.mirror(bd.Plane.YZ).mirror(bd.Plane.XY),  # Its crank pin is on the other side.
        *(part.mirror(bd.Plane.YZ) for part in left[1:]),
    ]
    angles = (60, 30, -45, 45)  # Adjacent parts hatch in different directions.
    return [
        (halves[0], 45),
        (halves[1], -45),
        (crank, 15),
        *zip(left, (-a for a in angles)),
        *zip(right, angles),
    ]


# ---------------------------------------------------------------- sheet

plot.comment("Sheet: ISO 5457 frame, centring marks and grid zones", id="sheet")
sheet = d.sheet(plot)

# ---------------------------------------------------------------- left elevation

SIDE_PROFILE = [
    (60, 205), (15, 270), (0, 360), (2, 440), (25, 505), (95, 572), (235, 665), (420, 748),
    (700, 790), (1000, 815), (1330, 885), (1330, 885), (1600, 1095), (1860, 1288),
    (2150, 1320), (2500, 1300), (2900, 1205), (3300, 1050), (3700, 890), (3980, 790),
    (4110, 700), (4160, 600), (4163, 500), (4160, 385), (4120, 312), (4030, 272),
    (3800, 250), (3091, 240), (2500, 215), (1500, 215), (820, 228), (250, 225),
]  # fmt: skip
SIDE_DLO = [
    (1420, 935), (1420, 935), (1880, 1250), (2150, 1278), (2480, 1258), (2700, 1180),
    (2830, 1050), (2860, 935), (2860, 935),
]  # fmt: skip

side_body = s.polygon(SIDE.points(spline(SIDE_PROFILE, n=3))) - (
    s.circle(SIDE(FRONT_AXLE, HUB_Z), SIDE.length(375))
    | s.circle(SIDE(REAR_AXLE, HUB_Z), SIDE.length(390))
)
side_seats = s.smooth_union(
    s.box(SIDE(2160, 390), (SIDE.length(520), SIDE.length(130)), round=SIDE.length(55), angle=-4),
    s.box(SIDE(2470, 740), (SIDE.length(150), SIDE.length(660)), round=SIDE.length(60), angle=-14),
    k=SIDE.length(60),
) | s.smooth_union(
    s.box(SIDE(2740, 525), (SIDE.length(300), SIDE.length(110)), round=SIDE.length(45), angle=-4),
    s.box(SIDE(2890, 705), (SIDE.length(100), SIDE.length(360)), round=SIDE.length(45), angle=-32),
    k=SIDE.length(50),
)
side_engine = s.smooth_union(
    s.box(SIDE(3480, 420), (SIDE.length(620), SIDE.length(360)), round=SIDE.length(60)),
    s.box(SIDE(3690, 640), (SIDE.length(200), SIDE.length(300)), round=SIDE.length(80)),
    s.box(SIDE(3380, 680), (SIDE.length(420), SIDE.length(140)), round=SIDE.length(50)),
    k=SIDE.length(40),
)

plot.comment("Left elevation: vehicle body grid every 500 mm", id="le-grid")
SIDE.grid(500, (0, 4000), (0, 1000), pen=GRID)

plot.comment(
    "Left elevation: hidden front suspension, steering, tank, spare wheel, batteries",
    id="le-hidden-front",
)
with hidden():
    poly(SIDE, [(800, 380), (850, 700), (905, 695), (855, 375)])
    rect(SIDE, (880, 715), (110, 35))
    poly(SIDE, [(820, 265), (1000, 235), (1690, 235)], closed=False)
    rect(SIDE, (1710, 235), (50, 70))
    circ(SIDE, (930, 330), 35)
    poly(SIDE, [(930, 330), (1350, 560), (1880, 820)], closed=False)
    circ(SIDE, (1350, 560), 22)
    rim = math.radians(116)
    poly(
        SIDE,
        [
            (1900 + 200 * math.cos(rim), 830 + 200 * math.sin(rim)),
            (1900 - 200 * math.cos(rim), 830 - 200 * math.sin(rim)),
        ],
        closed=False,
    )
    poly(SIDE, [(880, 290), (1300, 290), (1300, 560), (1170, 650), (880, 610)])
    poly(SIDE, turned_rect((480, 470), (600, 160), 6))
    rect(SIDE, (245, 335), (190, 170))
    poly(SIDE, [(1960, 300), (1990, 620)], closed=False)
    circ(SIDE, (1993, 650), 30)

plot.comment("Left elevation: hidden seats, sculpted", id="le-seats")
with hidden():
    s.outline(plot, side_seats)

plot.comment(
    "Left elevation: hidden transaxle, rear suspension, engine and silencer", id="le-hidden-rear"
)
with hidden():
    poly(
        SIDE,
        [
            (2560, 300),
            (2560, 430),
            (2900, 470),
            (2960, 540),
            (3170, 540),
            (3170, 250),
            (2960, 250),
            (2900, 300),
        ],
    )
    circ(SIDE, (2700, 330), 50)
    circ(SIDE, (2700, 330), 16)
    poly(SIDE, [(2700, 375), (REAR_AXLE, 365), (REAR_AXLE, 255), (2700, 285)])
    poly(SIDE, [(3045, 330), (2990, 700)], closed=False)
    poly(SIDE, [(3020, 330), (2965, 700)], closed=False)
    s.outline(plot, side_engine)
    for x in (3300, 3420, 3540):
        circ(SIDE, (x, 420), 62)
        circ(SIDE, (x, 420), 42)
    poly(SIDE, [(3690, 500), (3690, 780)], closed=False)
    rect(SIDE, (3500, 215), (600, 50))
    s.outline(
        plot, s.box(SIDE(3990, 330), (SIDE.length(230), SIDE.length(170)), round=SIDE.length(40))
    )

plot.comment("Left elevation: body shell, sculpted with wheel arches cut out", id="le-body")
plot.pen(THICK)
s.outline(plot, side_body)

plot.comment("Left elevation: side glazing, doors, lamps, bumpers", id="le-details")
glass(SIDE, SIDE_DLO, smooth=True)
plot.pen(THIN)
poly(SIDE, [(2340, 935), (2330, 1272)], closed=False)
poly(
    SIDE,
    [(1365, 925), (1370, 600), (1375, 255), (2380, 255), (2372, 700), (2345, 935)],
    closed=False,
)
rect(SIDE, (2245, 852), (110, 26))
circ(SIDE, (1150, 740), 50)
plot.polygon(SIDE.points(ellipse_pts((310, 668), 28, 95, angle=-18)))
poly(SIDE, [(1470, 935), (1485, 955)], closed=False)
plot.polygon(SIDE.points(ellipse_pts((1500, 978), 55, 28)))
for z in (395, 418):
    poly(SIDE, [(4, z), (448, z)], closed=False)
    poly(SIDE, [(3470, z), (4160, z)], closed=False)
rect(SIDE, (4115, 585), (70, 80))
poly(SIDE, [(4080, 285), (4205, 280), (4205, 320), (4080, 320)], closed=False)

plot.comment(
    "Left elevation: wheels, brake discs and calipers, projected from 3D models", id="le-wheels"
)
for x in (FRONT_AXLE, REAR_AXLE):
    cad.view(WHEELS, wheel(x, HUB_Z), "front", hidden=False)

plot.comment(
    "Left elevation: ground, wheel centers, lengths, height, arch and angles", id="le-dims"
)
plot.pen(THIN)
plot.line(SIDE(-150, 0), SIDE(LENGTH + 250, 0))
for x in (FRONT_AXLE, REAR_AXLE):
    SIDE.center_mark((x, HUB_Z), TIRE_R, extend=2)
SIDE.chain([(0, 400), (FRONT_AXLE, HUB_Z), (REAR_AXLE, HUB_Z), (LENGTH, 500)], -27)
SIDE.linear((0, 400), (LENGTH, 500), -34, axis="x")
SIDE.linear((0, 0), (2150, HEIGHT), -8, axis="y")
SIDE.radius((REAR_AXLE, HUB_Z), 390, angle=90, outside=True)
approach(SIDE, (60, 205), FRONT_AXLE, -1)
approach(SIDE, (4030, 272), REAR_AXLE, 1)

plot.comment("Left elevation: item balloons and title", id="le-balloons")
SIDE.balloons(
    [
        (12, (245, 380)), (11, (480, 500)), (7, (870, 600)), (9, (1350, 560)), (10, (1100, 450)),
        (8, (1600, 235)), (3, (2800, 400)), (1, (3420, 480)), (2, (3690, 700)), (15, (4040, 380)),
    ],
    y=275,
)  # fmt: skip
SIDE.title((22, 281.5), "LEFT ELEVATION", "BODY OPAQUE: CHASSIS AND DRIVETRAIN IN HIDDEN LINES")

# ---------------------------------------------------------------- plan view

PLAN_HALF = [
    (0, 0), (10, 300), (50, 480), (140, 600), (300, 680), (600, 725), (1000, 745), (1500, 750),
    (2300, 750), (2800, 755), (3500, 760), (3900, 710), (4080, 600), (4150, 440), (4163, 240),
    (4163, 0),
]  # fmt: skip
plan_body = s.smooth_union(
    s.polygon(PLAN.points(spline(mirror(PLAN_HALF), n=3))),
    *(s.ellipse(PLAN(850, y), PLAN.length(650), PLAN.length(140)) for y in (650, -650)),
    *(s.ellipse(PLAN(3150, y), PLAN.length(850), PLAN.length(140)) for y in (665, -665)),
    k=PLAN.length(70),
) & s.box(PLAN(LENGTH / 2, 0), (PLAN.length(LENGTH), PLAN.length(WIDTH)))
plan_seats = s.union(
    *(
        s.smooth_union(
            s.box(PLAN(2150, y), (PLAN.length(480), PLAN.length(470)), round=PLAN.length(80)),
            s.box(PLAN(2440, y), (PLAN.length(150), PLAN.length(500)), round=PLAN.length(60)),
            k=PLAN.length(60),
        )
        for y in (330, -330)
    ),
    *(
        s.smooth_union(
            s.box(PLAN(2730, y), (PLAN.length(260), PLAN.length(400)), round=PLAN.length(70)),
            s.box(PLAN(2870, y), (PLAN.length(90), PLAN.length(400)), round=PLAN.length(40)),
            k=PLAN.length(50),
        )
        for y in (320, -320)
    ),
)

plot.comment("Plan: hidden wheels, brakes, front suspension and steering", id="pl-hidden-front")
with hidden():
    for side in (1, -1):
        rect(PLAN, (FRONT_AXLE, side * TRACK_F / 2), (2 * TIRE_R, 185))
        rect(PLAN, (REAR_AXLE, side * TRACK_R / 2), (2 * TIRE_R, 185))
        rect(PLAN, (FRONT_AXLE, side * 600), (282, 22))
        rect(PLAN, (REAR_AXLE, side * 585), (290, 20))
        poly(PLAN, [(820, side * 585), (640, side * 250), (1000, side * 250)])
        poly(PLAN, [(1000, side * 250), (1690, side * 250)], closed=False)
        rect(PLAN, (1710, side * 250), (50, 80))
        circ(PLAN, (860, side * 560), 70)
        poly(PLAN, [(940, side * 420), (905, side * 585)], closed=False)
    rect(PLAN, (940, 0), (50, 840))
    poly(PLAN, [(950, -40), (1350, -250), (1900, -360)], closed=False)
    circ(PLAN, (1350, -250), 22)
    rect(PLAN, (1905, -360), (40, 400))

plot.comment("Plan: hidden fuel tank, spare wheel, batteries, gear shift", id="pl-hidden-tank")
with hidden():
    poly(PLAN, mirror([(880, 0), (880, 470), (960, 560), (1280, 560), (1300, 0)]))
    circ(PLAN, (440, 0), 300)
    circ(PLAN, (440, 0), 190)
    for side in (1, -1):
        rect(PLAN, (250, side * 520), (180, 180))
    circ(PLAN, (1960, 0), 30)
    poly(PLAN, [(1990, 0), (2560, 0)], closed=False)

plot.comment("Plan: hidden seats, sculpted", id="pl-seats")
with hidden():
    s.outline(plot, plan_seats)

plot.comment("Plan: hidden transaxle, drive shafts, rear suspension, oil tank", id="pl-hidden-rear")
with hidden():
    poly(PLAN, mirror([(2560, 0), (2560, 110), (2900, 140), (2960, 230), (3170, 230), (3170, 0)]))
    rect(PLAN, (2710, 0), (60, 1400))
    for side in (1, -1):
        poly(PLAN, [(3065, side * 235), (REAR_AXLE, side * 575)], closed=False)
        circ(PLAN, (3065, side * 235), 55)
        circ(PLAN, (REAR_AXLE, side * 575), 55)
        poly(PLAN, [(2710, side * 200), (2710, side * 620), (REAR_AXLE, side * 575)])
    circ(PLAN, (2580, 600), 85)

plot.comment("Plan: hidden flat-six engine, fan housing and silencer", id="pl-engine")
with hidden():
    rect(PLAN, (3485, 0), (630, 190))
    for side, offset in ((1, 0), (-1, 40)):
        for x in (3300, 3418, 3536):
            rect(PLAN, (x + offset, side * 150), (124, 110))
        rect(PLAN, (3450, side * 248), (420, 85))
        rect(PLAN, (3450, side * 318), (460, 55))
    rect(PLAN, (3695, 0), (190, 260))
    s.outline(
        plot, s.box(PLAN(3990, 0), (PLAN.length(220), PLAN.length(860)), round=PLAN.length(50))
    )

plot.comment("Plan: body shell, sculpted from a core and four fender bulges", id="pl-body")
plot.pen(THICK)
s.outline(plot, plan_body)

plot.comment(
    "Plan: front lid, glazing, roof, engine lid with grille, lamps, mirror", id="pl-details"
)
plot.pen(THIN)
plot.spline(
    PLAN.points(
        mirror([(110, 0), (125, 250), (230, 420), (600, 520), (1150, 555), (1240, 540), (1260, 0)])
    ),
    closed=True,
)
for side in (1, -1):
    plot.polygon(PLAN.points(ellipse_pts((250, side * 610), 28, 85, angle=side * 12)))
glass(
    PLAN,
    mirror(
        [
            (1300, 0),
            (1310, 360),
            (1345, 640),
            (1345, 640),
            (1850, 565),
            (1850, 565),
            (1835, 300),
            (1828, 0),
        ]
    ),
    smooth=True,
)
plot.pen(THIN)
plot.spline(
    PLAN.points(
        mirror(
            [
                (1828, 0),
                (1835, 300),
                (1850, 565),
                (1850, 565),
                (2250, 585),
                (2660, 545),
                (2660, 545),
                (2680, 280),
                (2690, 0),
            ]
        )
    ),
    closed=True,
)
glass(
    PLAN,
    mirror(
        [
            (2690, 0),
            (2680, 280),
            (2660, 545),
            (2660, 545),
            (2980, 510),
            (3260, 455),
            (3260, 455),
            (3290, 220),
            (3300, 0),
        ]
    ),
    smooth=True,
)
plot.pen(THIN)
plot.spline(
    PLAN.points(
        mirror(
            [
                (3350, 0),
                (3345, 300),
                (3335, 440),
                (3335, 440),
                (3700, 435),
                (3990, 380),
                (3990, 380),
                (4010, 200),
                (4020, 0),
            ]
        )
    ),
    closed=True,
)
for y in range(-210, 211, 30):
    poly(PLAN, [(3700, y), (3940, y)], closed=False)
poly(PLAN, [(1480, -690), (1500, -800)], closed=False)
plot.polygon(PLAN.points(ellipse_pts((1510, -830), 70, 40)))
poly(PLAN, [(4080, -310), (4205, -310), (4205, -350), (4080, -350)], closed=False)

plot.comment("Plan: center lines, section plane B-B, rear track and overall width", id="pl-dims")
PLAN.center_line((0, 0), (LENGTH, 0))
for x in (FRONT_AXLE, REAR_AXLE):
    PLAN.center_line((x, -860), (x, 860))
PLAN.cutting_plane((3478, -880), (3478, 880), "B", look="left")
PLAN.linear((REAR_AXLE, -TRACK_R / 2), (REAR_AXLE, TRACK_R / 2), 59.5, axis="y")
PLAN.linear((REAR_AXLE, -WIDTH / 2), (REAR_AXLE, WIDTH / 2), 66.5, axis="y")

plot.comment("Plan: item balloons and title", id="pl-balloons")
PLAN.balloons(
    [
        (16, (FRONT_AXLE, -600)),
        (13, (2150, -330)),
        (6, (2710, -690)),
        (5, (2900, -560)),
        (4, (3080, -420)),
    ],
    y=93.5,
)
PLAN.balloons([(14, (2580, 600))], y=186)
PLAN.title((22, 184), "PLAN VIEW")

# ---------------------------------------------------------------- front elevation

front_body = s.smooth_union(
    s.box(FRONT(0, 560), (FRONT.length(WIDTH), FRONT.length(680)), round=FRONT.length(260)),
    s.polygon(
        FRONT.points([(-640, 840), (640, 840), (470, 1250), (-470, 1250)]), round=FRONT.length(70)
    ),
    k=FRONT.length(90),
)
front_tires = (
    s.union(
        *(
            s.box(
                FRONT(u, TIRE_R),
                (FRONT.length(185), FRONT.length(2 * TIRE_R)),
                round=FRONT.length(60),
            )
            for u in (TRACK_F / 2, -TRACK_F / 2)
        )
    )
    - front_body
)
front_face = s.smooth_union(
    *(s.ellipse(FRONT(u, 640), FRONT.length(225), FRONT.length(165)) for u in (560, -560)),
    s.box(FRONT(0, 545), (FRONT.length(1360), FRONT.length(190)), round=FRONT.length(60)),
    k=FRONT.length(70),
)

plot.comment("Front elevation: hidden struts, lower arms and steering rack", id="fe-hidden")
with hidden():
    for side in (1, -1):
        poly(FRONT, [(side * 680, 330), (side * 560, 760)], closed=False)
        poly(FRONT, [(side * 650, 270), (side * 250, 250)], closed=False)
    poly(FRONT, [(-420, 330), (420, 330)], closed=False)

plot.comment("Front elevation: body, fender faces and tires below the body", id="fe-body")
plot.pen(THICK)
s.outline(plot, front_body)
s.outline(plot, front_tires)
plot.pen(THIN)
s.outline(plot, front_face)

plot.comment("Front elevation: headlamps, indicators, bumper, windscreen, mirror", id="fe-details")
plot.pen(THIN)
for side in (1, -1):
    circ(FRONT, (side * 560, 640), 89)
    circ(FRONT, (side * 560, 640), 74)
    rect(FRONT, (side * 560, 490), (150, 40))
    rect(FRONT, (side * 350, 390), (70, 180))
s.outline(
    plot, s.box(FRONT(0, 390), (FRONT.length(1540), FRONT.length(120)), round=FRONT.length(45))
)
poly(FRONT, [(-750, 382), (750, 382)], closed=False)
poly(FRONT, [(-750, 400), (750, 400)], closed=False)
glass(FRONT, [(-640, 905), (640, 905), (490, 1265), (-490, 1265)])
plot.pen(THIN)
poly(FRONT, [(-330, 915), (-60, 1010)], closed=False)
poly(FRONT, [(80, 915), (350, 1010)], closed=False)
poly(FRONT, [(660, 960), (855, 990)], closed=False)
plot.polygon(FRONT.points(ellipse_pts((905, 1000), 55, 40)))

plot.comment("Front elevation: ground, center line, front track and overall width", id="fe-dims")
plot.pen(THIN)
plot.line(FRONT(-1000, 0), FRONT(1000, 0))
FRONT.center_line((0, -60), (0, HEIGHT + 100))
FRONT.linear((-TRACK_F / 2, 0), (TRACK_F / 2, 0), -8, axis="x")
FRONT.linear((-WIDTH / 2, 560), (WIDTH / 2, 560), -42, axis="x")
FRONT.title((255, 281.5), "FRONT ELEVATION")

# ---------------------------------------------------------------- section B-B

intakes = [
    (
        s.stroke(
            [ENGINE(sign * 244, 70), ENGINE(sign * 240, 125), ENGINE(sign * 228, 165)],
            [ENGINE.length(w) for w in (44, 44, 48)],
        )
        & s.box(ENGINE(sign * 240, 300), (ENGINE.length(200), ENGINE.length(440)))
    )
    | s.box(ENGINE(sign * 226, 182), (ENGINE.length(62), ENGINE.length(36)), round=ENGINE.length(6))
    | s.box(
        ENGINE(sign * 222, 212), (ENGINE.length(170), ENGINE.length(26)), round=ENGINE.length(10)
    )
    for sign in (1, -1)
]
exhausts = [
    s.smooth_union(
        s.stroke([ENGINE(sign * 242, -70), ENGINE(sign * 240, -110)], ENGINE.length(34))
        & s.box(ENGINE(sign * 240, -200), (ENGINE.length(200), ENGINE.length(240))),
        s.ellipse(ENGINE(sign * 232, -142), ENGINE.length(62), ENGINE.length(36)),
        k=ENGINE.length(8),
    )
    for sign in (1, -1)
]
shroud = (
    s.box(ENGINE(0, 132), (ENGINE.length(670), ENGINE.length(80)), round=ENGINE.length(30)).shell(
        ENGINE.length(2.5)
    )
    & s.box(ENGINE(0, 300), (ENGINE.length(900), ENGINE.length(406)))
) - (intakes[0] | intakes[1]).grow(0.4)

plot.comment(
    "Section B-B: crankcase, crank, rods, pistons, barrels and heads cut from a 3D model",
    id="bb-cut",
)
cad.section(ENGINE, engine(), "front", 0, spacing=1.0)

plot.comment("Section B-B: valves, springs, rocker arms and camshafts", id="bb-valves")
for sign in (1, -1):
    for index, (angle, radius) in enumerate(VALVES):
        a = math.radians(angle)
        ux, uy = math.cos(a), math.sin(a)

        def at(t, side=0.0, ux=ux, uy=uy, index=index, sign=sign):
            x, y = valve(index, t)
            return ENGINE(sign * (x - uy * side), y + ux * side)

        plot.pen(THICK)
        plot.polygon([at(0, radius), at(0, -radius), at(4, -5), at(4, 5)])
        plot.line(at(4, 4.5), at(78, 4.5))
        plot.line(at(4, -4.5), at(78, -4.5))
        plot.pen(THIN)
        plot.line(*(at(48 + 3.5 * i, 11 if i % 2 else -11) for i in range(9)))
        tip = valve(index, 80)
        side = 1 if index == 0 else -1
        plot.pen(THICK)
        plot.line(
            ENGINE(sign * tip[0], tip[1] + side),
            ENGINE(sign * 316, side * 43),
            ENGINE(sign * 324, side * 16),
        )
        plot.pen(THIN)
        circ(ENGINE, (sign * 316, side * 43), 6)
    plot.pen(THICK)
    s.outline(
        plot,
        s.smooth_union(
            s.circle(ENGINE(sign * 322, 0), ENGINE.length(13)),
            s.circle(ENGINE(sign * 322, 19), ENGINE.length(5)),
            k=ENGINE.length(6),
        ),
    )
    plot.pen(THIN)
    circ(ENGINE, (sign * 322, 0), 4)

plot.comment(
    "Section B-B: intake runners with throttle bodies and air boxes, exhaust ports to heat exchangers",
    id="bb-ports",
)
plot.pen(THICK)
for part in (*intakes, *exhausts):
    s.outline(plot, part)
plot.pen(THIN)
for sign in (1, -1):
    circ(ENGINE, (sign * 232, -142), 16)

plot.comment("Section B-B: cooling air shroud and the cooling air flow", id="bb-shroud")
plot.pen(THICK)
s.outline(plot, shroud)
plot.pen(AIR)
plot.fill_style("solid")
for path in (
    [(0, 208), (0, 176)],
    [(115, 128), (115, 68)],
    [(-115, 128), (-115, 68)],
    [(115, -68), (115, -104)],
    [(-115, -68), (-115, -104)],
    [(40, 150), (110, 150)],
    [(-40, 150), (-110, 150)],
):
    (x0, y0), (x1, y1) = ENGINE.points(path)
    length = math.dist((x0, y0), (x1, y1))
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    plot.line((x0, y0), (x1, y1))
    base = (x1 - ux * 1.8, y1 - uy * 1.8)
    plot.polygon(
        [
            (x1, y1),
            (base[0] - uy * 0.55, base[1] + ux * 0.55),
            (base[0] + uy * 0.55, base[1] - ux * 0.55),
        ],
        fill=True,
        outline=False,
    )
plot.pen(THIN)
plot.text(ENGINE(0, 214), "COOLING AIR FROM FAN", size=1.8, anchor="bottom")

plot.comment("Section B-B: center lines, bore and stroke", id="bb-dims")
ENGINE.center_line((-360, 0), (360, 0))
ENGINE.center_line((0, -145), (0, 195))
ENGINE.linear((-200, -42), (-200, 42), -2, axis="y", text="Ø{}", at=0.75)
tdc, bdc = THROW + ROD + PIN, ROD + PIN - THROW
with hidden():
    for u in (bdc, tdc):
        plot.line(ENGINE(u, -42), ENGINE(u, 42))
ENGINE.linear((bdc, -42), (tdc, -42), -8.8, axis="x", decimals=1)  # The stroke

plot.comment("Section B-B: item balloons and title", id="bb-balloons")
ENGINE.balloons(
    [
        (26, (307, 212)),
        (28, (335, 150)),
        (24, valve(0, 60)),
        (23, (322, 0)),
        (25, valve(1, 60)),
        (22, (275, -70)),
        (27, (290, -150)),
    ],
    x=407,
)
ENGINE.balloons([(20, (-100, 30)), (21, (-175, 58))], y=178)
ENGINE.balloons([(17, (-80, -90)), (18, (0, -30)), (19, (-70, -20))], y=93)
ENGINE.title(
    (331, 84),
    "SECTION B-B",
    "THROUGH AN OPPOSED CYLINDER PAIR, LOOKING FORWARD, CRANK AT 90°",
    anchor="bottom",
)

# ---------------------------------------------------------------- tables, notes and title block

PARTS = [
    "ENGINE, AIR-COOLED FLAT-SIX, 2341 CM3",
    "COOLING FAN WITH ALTERNATOR, BELT DRIVEN",
    "TRANSAXLE, 5-SPEED (TYPE 915)",
    "DRIVE SHAFT WITH CONSTANT-VELOCITY JOINTS",
    "SEMI-TRAILING ARM, REAR",
    "TRANSVERSE TORSION BARS IN CROSS TUBE",
    "MACPHERSON STRUT, FRONT",
    "LONGITUDINAL TORSION BAR, FRONT",
    "RACK-AND-PINION STEERING",
    "FUEL TANK",
    "SPARE WHEEL",
    "BATTERIES, 2 X 12 V",
    "SEATS, 2 + 2",
    "OIL TANK, DRY SUMP",
    "SILENCER",
    "DISC BRAKE",
    "CRANKCASE, VERTICALLY SPLIT",
    "CRANKSHAFT",
    "CONNECTING ROD",
    "PISTON",
    "CYLINDER, FINNED BARREL",
    "CYLINDER HEAD, HEMISPHERICAL CHAMBER",
    "CAMSHAFT AND ROCKER ARMS, ONE PER BANK",
    "INTAKE VALVE",
    "EXHAUST VALVE",
    "INTAKE RUNNER, THROTTLE BODY AND AIR BOX",
    "HEAT EXCHANGER",
    "COOLING AIR SHROUD",
]
DATA = [
    ("LAYOUT", "REAR ENGINE, RWD"),
    ("ENGINE", "FLAT-SIX, AIR-COOLED"),
    ("VALVETRAIN", "SOHC PER BANK, 2 V/CYL"),
    ("LUBRICATION", "DRY SUMP"),
    ("DISPLACEMENT", "2341 CM3"),
    ("BORE X STROKE", "84 X 70.4"),
    ("GEARBOX", "5-SPEED (915)"),
    ("FRONT SUSP.", "STRUTS, TORSION BARS"),
    ("REAR SUSP.", "SEMI-TRAILING ARMS"),
    ("REAR SPRINGS", "TORSION BARS"),
    ("BRAKES", "DISCS ALL ROUND"),
    ("TIRES", "185/70 VR 15"),
    ("WHEELBASE", "2271"),
    ("TRACK F / R", "1360 / 1342"),
]

plot.comment("Parts list", id="parts-list")
for first in (0, 14):
    d.table(
        plot,
        (22 + 103 * (first // 14), 87),
        [("ITEM", 10, "center"), ("DESCRIPTION (PARTS LIST)", 93)],
        [[str(i + 1), PARTS[i]] for i in range(first, first + 14)],
        size=2.0,
        row=5,
    )

plot.comment("Technical data table", id="data-table")
d.table(plot, (346, 277), [("TECHNICAL DATA", 24), ("NOMINAL VALUE", 39)], DATA, size=2.25, row=4.6)

plot.comment("General notes", id="notes")
plot.pen(THIN)
for i, text in enumerate(
    (
        "NOTES",
        "1. DIMENSIONS IN MM. NOMINAL VALUES FROM PUBLISHED DATA, APPROXIMATE.",
        "2. BODY SHOWN OPAQUE: CHASSIS AND DRIVETRAIN IN HIDDEN LINES.",
        "3. WHEELS AND SECTION B-B PROJECTED FROM 3D MODELS; B-B IS SCHEMATIC.",
        "4. UNOFFICIAL ILLUSTRATION, NOT A MANUFACTURER DRAWING. NOT FOR MANUFACTURE.",
    )
):
    plot.text((234, 76 - i * 3.6), text, size=2.5 if i == 0 else 2.0)

plot.comment("Title block with first-angle projection symbol", id="title-block")
d.title_block(
    plot,
    sheet.frame,
    "PORSCHE 911 2.4 COUPE (1972-73)",
    {
        "SCALE": "1:20, B-B 1:5",
        "UNITS": "MM",
        "SHEET": "A3, 1 OF 1",
        "DATE": "2026-12-15",
        "DRAWN": "SVG2HPGL",
        "DRAWING NO.": "EX-911-GA-02",
        "REVISION": "B",
        "STATUS": "ILLUSTRATION",
        "MADE WITH": "DRAFTING, CAD",
    },
    subtitle="GENERAL ARRANGEMENT: CHASSIS, DRIVETRAIN AND ENGINE",
    columns=5,
)
