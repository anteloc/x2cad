"""Porsche 911 2.4 coupe (1972-73) general arrangement: a mechanical schematic on an A3 sheet.

Run: uv run --extra preview --extra sculpt svg2hpgl draw examples/porsche911.py

Both DSLs draw on one Plot. The Plot DSL draws the exact parts: frame, dimensions, wheels,
suspension, engine internals, tables and text. The sculpt DSL draws the organic ones: body
shells, seats, tires, castings, ports, ducts and the wheel spokes. Car geometry is in real
millimeters from nominal published data; each View maps it to the sheet at its own scale.
An unofficial illustration, not a manufacturer drawing.
"""

import math
from itertools import pairwise

from svg2hpgl import Plot
from svg2hpgl import sculpt as s

plot = Plot(420, 297)  # A3 landscape, mm

BODY, PART, THIN, GREY, GLASS, AIR = 1, 2, 3, 4, 5, 6
for number, color, width in (
    (BODY, "black", 0.5),
    (PART, "black", 0.3),
    (THIN, "black", 0.18),
    (GREY, "#8c8c8c", 0.25),  # Phantom: parts hidden inside the body
    (GLASS, "#5b7c99", 0.13),
    (AIR, "#2b6cb0", 0.3),
):
    plot.pen(number, color=color, width=width)

# Nominal car data, mm
LENGTH, WIDTH, HEIGHT = 4163, 1610, 1320
WHEELBASE, TRACK_F, TRACK_R = 2271, 1360, 1342
FRONT_AXLE = 820  # From the front bumper
REAR_AXLE = FRONT_AXLE + WHEELBASE
HUB_Z = TIRE_R = 310


class View:
    """Maps real millimeters (x right, y up) onto the sheet at 1:scale."""

    def __init__(self, x0, y0, scale):
        self.x0, self.y0, self.k = x0, y0, 1 / scale

    def __call__(self, x, y):
        return (self.x0 + x * self.k, self.y0 + y * self.k)

    def len(self, value):
        return value * self.k

    def pts(self, points):
        return [self(x, y) for x, y in points]


SIDE = View(30, 205, 20)  # x from the front bumper, y up from the ground
PLAN = View(30, 140, 20)  # x as SIDE, y toward the car's right
FRONT = View(300, 205, 20)  # x toward the car's left, y up from the ground
ENGINE = View(331, 128, 5)  # Section B-B: x across the car, y up from the crank axis

# ---------------------------------------------------------------- drawing helpers


def spline(points, n=4, closed=True):
    """Catmull-Rom curve through the points; repeat a point to make a corner."""
    m = len(points)
    out = []
    for i in range(m if closed else m - 1):
        if closed:
            p0, p1, p2, p3 = (points[(i + j) % m] for j in (-1, 0, 1, 2))
        else:
            p0, p1, p2, p3 = (points[min(max(i + j, 0), m - 1)] for j in (-1, 0, 1, 2))
        if p1 == p2:  # A repeated point: a corner, no span to draw.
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
    pts = view.pts(points)
    if closed:
        plot.polygon(pts)
    else:
        plot.line(*pts)


def rect(view, center, size):
    (cx, cy), (w, h) = center, size
    plot.rect(view(cx - w / 2, cy - h / 2), (view.len(w), view.len(h)))


def circ(view, center, r):
    plot.circle(view(*center), view.len(r))


_fill = [None]


def fill_style(kind, **options):
    """Set the Plot fill style, emitting FT only when it changes."""
    key = (kind, tuple(sorted(options.items())))
    if _fill[0] != key:
        plot.fill_style(kind, **options)
        _fill[0] = key


def dashes(points, pattern=(1.5, 0.8)):
    """Open polyline (sheet mm) drawn with a dash pattern: drawn, blank, drawn, ... lengths."""
    k, left, run = 0, pattern[0], [points[0]]
    for a, b in pairwise(points):
        length, pos = math.dist(a, b), 0.0
        while length - pos > left:
            pos += left
            p = (a[0] + (b[0] - a[0]) * pos / length, a[1] + (b[1] - a[1]) * pos / length)
            if k % 2 == 0:
                plot.line(*run, p)
            run = [p]
            k += 1
            left = pattern[k % len(pattern)]
        left -= length - pos
        if k % 2 == 0:
            run.append(b)
    if k % 2 == 0 and len(run) > 1:
        plot.line(*run)


def center_line(a, b):
    plot.pen(THIN)
    dashes([a, b], (5, 0.8, 0.8, 0.8))


def arrowhead(tip, toward, length=2.0, half=0.5):
    """Filled arrowhead at tip, pointing away from `toward`."""
    d = math.dist(tip, toward)
    ux, uy = (tip[0] - toward[0]) / d, (tip[1] - toward[1]) / d
    bx, by = tip[0] - ux * length, tip[1] - uy * length
    fill_style("solid")
    plot.polygon(
        [tip, (bx - uy * half, by + ux * half), (bx + uy * half, by - ux * half)],
        fill=True,
        outline=False,
    )


def hdim(x0, x1, y, text, y0=None, y1=None, size=2.0):
    """Horizontal dimension at height y, extension lines down or up from heights y0 and y1."""
    plot.pen(THIN)
    for x, yf in ((x0, y0), (x1, y1)):
        if yf is not None:
            sign = 1 if y > yf else -1
            plot.line((x, yf + sign * 1.0), (x, y + sign * 1.5))
    plot.line((x0, y), (x1, y))
    arrowhead((x0, y), (x1, y))
    arrowhead((x1, y), (x0, y))
    plot.text(((x0 + x1) / 2, y + 0.8), text, size=size, anchor="bottom")


def vdim(y0, y1, x, text, x0=None, x1=None, size=2.0):
    """Vertical dimension at x, text reading upward on its left."""
    plot.pen(THIN)
    for y, xf in ((y0, x0), (y1, x1)):
        if xf is not None:
            sign = 1 if x > xf else -1
            plot.line((xf + sign * 1.0, y), (x + sign * 1.5, y))
    plot.line((x, y0), (x, y1))
    arrowhead((x, y0), (x, y1))
    arrowhead((x, y1), (x, y0))
    plot.text((x - 0.8, (y0 + y1) / 2), text, size=size, anchor="bottom", angle=90)


def balloon(number, at, target, r=2.3):
    """Item number in a circle with a leader ending in a dot on the part."""
    plot.pen(THIN)
    plot.circle(at, r)
    plot.text(at, str(number), size=1.9, anchor="center")
    d = math.dist(at, target)
    plot.line((at[0] + (target[0] - at[0]) * r / d, at[1] + (target[1] - at[1]) * r / d), target)
    fill_style("solid")
    plot.circle(target, 0.35, fill=True, outline=False)


def glass(points):
    """Glazing: light hatch in the glass pen, then the frame."""
    fill_style("hatch", spacing=0.9, angle=60)
    plot.pen(GLASS)
    plot.polygon(points, fill=True, outline=False)
    plot.pen(PART)
    plot.polygon(points)


def wheel(view, center):
    """Five-spoke forged wheel and tire seen from the side."""
    cx, cy = center
    c = view(cx, cy)
    plot.pen(PART)
    plot.circle(c, view.len(TIRE_R))
    plot.circle(c, view.len(205))
    plot.pen(THIN)
    plot.circle(c, view.len(TIRE_R - 25))
    plot.circle(c, view.len(192))
    spokes = [
        s.stroke(
            [c, view(cx + 180 * math.cos(a), cy + 180 * math.sin(a))],
            [view.len(100), view.len(72)],
        )
        for a in (math.radians(90 + 72 * i) for i in range(5))
    ]
    solid = s.smooth_union(
        s.circle(c, view.len(72)),
        *spokes,
        s.circle(c, view.len(185)).shell(view.len(20)),
        k=view.len(30),
    )
    plot.pen(PART)
    s.outline(plot, s.circle(c, view.len(190)) - solid)
    plot.pen(THIN)
    plot.circle(c, view.len(38))
    for i in range(5):
        a = math.radians(126 + 72 * i)
        plot.circle(view(cx + 55 * math.cos(a), cy + 55 * math.sin(a)), view.len(8))


# ---------------------------------------------------------------- sheet


plot.comment("Sheet frame", id="sheet-frame")
plot.pen(PART)
plot.rect((10, 10), (400, 277))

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

side_body = s.polygon(SIDE.pts(spline(SIDE_PROFILE, n=3))) - (
    s.circle(SIDE(FRONT_AXLE, HUB_Z), SIDE.len(375))
    | s.circle(SIDE(REAR_AXLE, HUB_Z), SIDE.len(390))
)
side_seats = s.smooth_union(
    s.box(SIDE(2160, 390), (SIDE.len(520), SIDE.len(130)), round=SIDE.len(55), angle=-4),
    s.box(SIDE(2470, 740), (SIDE.len(150), SIDE.len(660)), round=SIDE.len(60), angle=-14),
    k=SIDE.len(60),
) | s.smooth_union(
    s.box(SIDE(2740, 525), (SIDE.len(300), SIDE.len(110)), round=SIDE.len(45), angle=-4),
    s.box(SIDE(2890, 705), (SIDE.len(100), SIDE.len(360)), round=SIDE.len(45), angle=-32),
    k=SIDE.len(50),
)
side_engine = s.smooth_union(
    s.box(SIDE(3480, 420), (SIDE.len(620), SIDE.len(360)), round=SIDE.len(60)),
    s.box(SIDE(3690, 640), (SIDE.len(200), SIDE.len(300)), round=SIDE.len(80)),
    s.box(SIDE(3380, 680), (SIDE.len(420), SIDE.len(140)), round=SIDE.len(50)),
    k=SIDE.len(40),
)

plot.comment(
    "Left elevation: phantom front suspension, steering, fuel tank, spare wheel, batteries",
    id="le-phantom-front",
)
plot.pen(GREY)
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

plot.comment("Left elevation: phantom seats, sculpted", id="le-seats")
s.outline(plot, side_seats)

plot.comment(
    "Left elevation: phantom transaxle, rear suspension, engine and silencer", id="le-phantom-rear"
)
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
s.outline(plot, s.box(SIDE(3990, 330), (SIDE.len(230), SIDE.len(170)), round=SIDE.len(40)))

plot.comment("Left elevation: body shell, sculpted with wheel arches cut out", id="le-body")
plot.pen(BODY)
s.outline(plot, side_body)

plot.comment("Left elevation: side glazing, doors, lamps, bumpers", id="le-details")
glass(SIDE.pts(spline(SIDE_DLO)))
plot.pen(PART)
poly(SIDE, [(2340, 935), (2330, 1272)], closed=False)
poly(
    SIDE,
    [(1365, 925), (1370, 600), (1375, 255), (2380, 255), (2372, 700), (2345, 935)],
    closed=False,
)
plot.pen(THIN)
rect(SIDE, (2245, 852), (110, 26))
circ(SIDE, (1150, 740), 50)
plot.polygon(SIDE.pts(ellipse_pts((310, 668), 28, 95, angle=-18)))
poly(SIDE, [(1470, 935), (1485, 955)], closed=False)
plot.polygon(SIDE.pts(ellipse_pts((1500, 978), 55, 28)))
for z in (395, 418):
    poly(SIDE, [(4, z), (448, z)], closed=False)
    poly(SIDE, [(3470, z), (4160, z)], closed=False)
rect(SIDE, (4115, 585), (70, 80))
plot.pen(PART)
poly(SIDE, [(4080, 285), (4205, 280), (4205, 320), (4080, 320)], closed=False)

plot.comment("Left elevation: five-spoke wheels, spoke windows sculpted", id="le-wheels")
for x in (FRONT_AXLE, REAR_AXLE):
    wheel(SIDE, (x, HUB_Z))

plot.comment("Left elevation: ground line, axle centerlines and main dimensions", id="le-dims")
plot.pen(THIN)
plot.line(SIDE(-250, 0), SIDE(LENGTH + 250, 0))
for x in (FRONT_AXLE, REAR_AXLE):
    center_line(SIDE(x - 400, HUB_Z), SIDE(x + 400, HUB_Z))
    center_line(SIDE(x, HUB_Z + 400), SIDE(x, HUB_Z - 120))
xs = [SIDE(x, 0)[0] for x in (0, FRONT_AXLE, REAR_AXLE, LENGTH)]
feet = [SIDE(0, 395)[1], SIDE(0, HUB_Z)[1], SIDE(0, HUB_Z)[1], SIDE(0, 500)[1]]
for (x0, x1), (f0, f1), text in zip(pairwise(xs), pairwise(feet), ("820", "2271", "1072")):
    hdim(x0, x1, 198, text, f0, f1)
hdim(xs[0], xs[-1], 191, "4163")
vdim(205, SIDE(0, HEIGHT)[1], 22, "1320", None, SIDE(2150, 0)[0])

plot.comment("Left elevation: item balloons and title", id="le-balloons")
for n, at, target in (
    (12, (36, 260), SIDE(245, 380)),
    (11, (45, 260), SIDE(480, 500)),
    (7, (55, 260), SIDE(870, 600)),
    (9, (64, 260), SIDE(1350, 560)),
    (10, (73, 260), SIDE(1100, 450)),
    (8, (88, 257), SIDE(1600, 235)),
    (3, (186, 268), SIDE(2800, 400)),
    (1, (200, 262), SIDE(3420, 480)),
    (2, (214, 256), SIDE(3690, 700)),
    (15, (234, 250), SIDE(4040, 380)),
):
    balloon(n, at, target)
plot.pen(PART)
plot.text((30, 278), "LEFT ELEVATION  1:20", size=3.2)
plot.pen(THIN)
plot.text((30, 274), "BODY SHELL OUTLINED, CHASSIS AND DRIVETRAIN IN PHANTOM", size=1.8)

# ---------------------------------------------------------------- plan view

PLAN_HALF = [
    (0, 0), (10, 300), (50, 480), (140, 600), (300, 680), (600, 725), (1000, 745), (1500, 750),
    (2300, 750), (2800, 755), (3500, 760), (3900, 710), (4080, 600), (4150, 440), (4163, 240),
    (4163, 0),
]  # fmt: skip
plan_body = s.smooth_union(
    s.polygon(PLAN.pts(spline(mirror(PLAN_HALF), n=3))),
    *(s.ellipse(PLAN(850, y), PLAN.len(650), PLAN.len(140)) for y in (650, -650)),
    *(s.ellipse(PLAN(3150, y), PLAN.len(850), PLAN.len(140)) for y in (665, -665)),
    k=PLAN.len(70),
) & s.box(PLAN(LENGTH / 2, 0), (PLAN.len(LENGTH), PLAN.len(WIDTH)))
plan_seats = s.union(
    *(
        s.smooth_union(
            s.box(PLAN(2150, y), (PLAN.len(480), PLAN.len(470)), round=PLAN.len(80)),
            s.box(PLAN(2440, y), (PLAN.len(150), PLAN.len(500)), round=PLAN.len(60)),
            k=PLAN.len(60),
        )
        for y in (330, -330)
    ),
    *(
        s.smooth_union(
            s.box(PLAN(2730, y), (PLAN.len(260), PLAN.len(400)), round=PLAN.len(70)),
            s.box(PLAN(2870, y), (PLAN.len(90), PLAN.len(400)), round=PLAN.len(40)),
            k=PLAN.len(50),
        )
        for y in (320, -320)
    ),
)

plot.comment("Plan: phantom wheels, brakes, front suspension and steering", id="pl-phantom-front")
plot.pen(GREY)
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

plot.comment("Plan: phantom fuel tank, spare wheel, batteries, gear shift", id="pl-phantom-tank")
poly(PLAN, mirror([(880, 0), (880, 470), (960, 560), (1280, 560), (1300, 0)]))
circ(PLAN, (440, 0), 300)
circ(PLAN, (440, 0), 190)
for side in (1, -1):
    rect(PLAN, (250, side * 520), (180, 180))
circ(PLAN, (1960, 0), 30)
poly(PLAN, [(1990, 0), (2560, 0)], closed=False)

plot.comment("Plan: phantom seats, sculpted", id="pl-seats")
s.outline(plot, plan_seats)

plot.comment(
    "Plan: phantom transaxle, drive shafts, rear suspension, oil tank", id="pl-phantom-rear"
)
poly(PLAN, mirror([(2560, 0), (2560, 110), (2900, 140), (2960, 230), (3170, 230), (3170, 0)]))
rect(PLAN, (2710, 0), (60, 1400))
for side in (1, -1):
    poly(PLAN, [(3065, side * 235), (REAR_AXLE, side * 575)], closed=False)
    circ(PLAN, (3065, side * 235), 55)
    circ(PLAN, (REAR_AXLE, side * 575), 55)
    poly(PLAN, [(2710, side * 200), (2710, side * 620), (REAR_AXLE, side * 575)])
circ(PLAN, (2580, 600), 85)

plot.comment("Plan: phantom flat-six engine, fan housing and silencer", id="pl-engine")
rect(PLAN, (3485, 0), (630, 190))
for side, offset in ((1, 0), (-1, 40)):
    for x in (3300, 3418, 3536):
        rect(PLAN, (x + offset, side * 150), (124, 110))
        for y in (115, 135, 155, 175):
            poly(PLAN, [(x + offset - 62, side * y), (x + offset + 62, side * y)], closed=False)
    rect(PLAN, (3450, side * 248), (420, 85))
    rect(PLAN, (3450, side * 318), (460, 55))
rect(PLAN, (3695, 0), (190, 260))
rect(PLAN, (3815, 0), (30, 150))
s.outline(plot, s.box(PLAN(3990, 0), (PLAN.len(220), PLAN.len(860)), round=PLAN.len(50)))

plot.comment("Plan: body shell, sculpted from a core and four fender bulges", id="pl-body")
plot.pen(BODY)
s.outline(plot, plan_body)

plot.comment(
    "Plan: front lid, glazing, roof, engine lid with grille, lamps, mirror", id="pl-details"
)
plot.pen(THIN)
poly(
    PLAN,
    spline(
        mirror([(110, 0), (125, 250), (230, 420), (600, 520), (1150, 555), (1240, 540), (1260, 0)])
    ),
)
for side in (1, -1):
    plot.polygon(PLAN.pts(ellipse_pts((250, side * 610), 28, 85, angle=side * 12)))
glass(
    PLAN.pts(
        spline(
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
            )
        )
    )
)
plot.pen(PART)
poly(
    PLAN,
    spline(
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
)
glass(
    PLAN.pts(
        spline(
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
            )
        )
    )
)
plot.pen(THIN)
poly(
    PLAN,
    spline(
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
)
for y in range(-210, 211, 30):
    poly(PLAN, [(3700, y), (3940, y)], closed=False)
poly(PLAN, [(1480, -690), (1500, -800)], closed=False)
plot.polygon(PLAN.pts(ellipse_pts((1510, -830), 70, 40)))
plot.pen(PART)
poly(PLAN, [(4080, -310), (4205, -310), (4205, -350), (4080, -350)], closed=False)

plot.comment("Plan: centerlines, section line B-B, rear track and overall width", id="pl-dims")
center_line(PLAN(-250, 0), PLAN(LENGTH + 250, 0))
for x in (FRONT_AXLE, REAR_AXLE):
    center_line(PLAN(x, -880), PLAN(x, 880))
bx = PLAN(3478, 0)[0]
center_line((bx, PLAN(0, -870)[1]), (bx, PLAN(0, 870)[1]))
plot.pen(PART)
for y_end, y_in in (
    (PLAN(0, -870)[1], PLAN(0, -870)[1] + 3),
    (PLAN(0, 870)[1], PLAN(0, 870)[1] - 3),
):
    plot.line((bx, y_end), (bx, y_in))
    plot.line((bx, y_end), (bx - 4, y_end))
    arrowhead((bx - 5, y_end), (bx, y_end))
    plot.text((bx - 6.5, y_end), "B", size=2.6, anchor="right")
right = PLAN(LENGTH, 0)[0]
wheel_x = PLAN(REAR_AXLE, 0)[0]
vdim(PLAN(0, -TRACK_R / 2)[1], PLAN(0, TRACK_R / 2)[1], right + 6, "1342", wheel_x, wheel_x)
vdim(PLAN(0, -WIDTH / 2)[1], PLAN(0, WIDTH / 2)[1], right + 13, "1610", wheel_x, wheel_x)

plot.comment("Plan: item balloons and title", id="pl-balloons")
for n, at, target in (
    (16, (71, 95.5), PLAN(FRONT_AXLE, -600)),
    (13, (137, 95.5), PLAN(2150, -330)),
    (6, (160, 95.5), PLAN(2710, -690)),
    (5, (172, 95.5), PLAN(2900, -560)),
    (4, (184, 95.5), PLAN(3080, -420)),
    (14, (159, 184.5), PLAN(2580, 600)),
):
    balloon(n, at, target)
plot.pen(PART)
plot.text((30, 93), "PLAN VIEW  1:20", size=3.2)

# ---------------------------------------------------------------- front elevation

front_body = s.smooth_union(
    s.box(FRONT(0, 560), (FRONT.len(WIDTH), FRONT.len(680)), round=FRONT.len(260)),
    s.polygon(FRONT.pts([(-640, 840), (640, 840), (470, 1250), (-470, 1250)]), round=FRONT.len(70)),
    k=FRONT.len(90),
)
front_tires = (
    s.union(
        *(
            s.box(FRONT(u, TIRE_R), (FRONT.len(185), FRONT.len(2 * TIRE_R)), round=FRONT.len(60))
            for u in (TRACK_F / 2, -TRACK_F / 2)
        )
    )
    - front_body
)
front_face = s.smooth_union(
    *(s.ellipse(FRONT(u, 640), FRONT.len(225), FRONT.len(165)) for u in (560, -560)),
    s.box(FRONT(0, 545), (FRONT.len(1360), FRONT.len(190)), round=FRONT.len(60)),
    k=FRONT.len(70),
)

plot.comment("Front elevation: phantom struts, lower arms and steering rack", id="fe-phantom")
plot.pen(GREY)
for side in (1, -1):
    poly(FRONT, [(side * 680, 330), (side * 560, 760)], closed=False)
    poly(FRONT, [(side * 650, 270), (side * 250, 250)], closed=False)
poly(FRONT, [(-420, 330), (420, 330)], closed=False)

plot.comment(
    "Front elevation: body, sculpted from body, cabin and fender faces; tires occluded by the body",
    id="fe-body",
)
plot.pen(BODY)
s.outline(plot, front_body)
plot.pen(PART)
s.outline(plot, front_face)
s.outline(plot, front_tires)
plot.pen(THIN)
s.hatch(plot, front_tires, 0.6, angle=45)

plot.comment("Front elevation: headlamps, indicators, bumper, windscreen, mirror", id="fe-details")
for side in (1, -1):
    plot.pen(PART)
    circ(FRONT, (side * 560, 640), 89)
    plot.pen(THIN)
    circ(FRONT, (side * 560, 640), 74)
    rect(FRONT, (side * 560, 490), (150, 40))
    rect(FRONT, (side * 350, 390), (70, 180))
plot.pen(THIN)
s.outline(plot, s.box(FRONT(0, 390), (FRONT.len(1540), FRONT.len(120)), round=FRONT.len(45)))
poly(FRONT, [(-750, 382), (750, 382)], closed=False)
poly(FRONT, [(-750, 400), (750, 400)], closed=False)
glass(FRONT.pts([(-640, 905), (640, 905), (490, 1265), (-490, 1265)]))
plot.pen(THIN)
poly(FRONT, [(-330, 915), (-60, 1010)], closed=False)
poly(FRONT, [(80, 915), (350, 1010)], closed=False)
poly(FRONT, [(660, 960), (855, 990)], closed=False)
plot.polygon(FRONT.pts(ellipse_pts((905, 1000), 55, 40)))

plot.comment("Front elevation: ground, centerline, overall width and front track", id="fe-dims")
plot.line(FRONT(-1100, 0), FRONT(1100, 0))
center_line(FRONT(0, -60), FRONT(0, HEIGHT + 150))
fx = [FRONT(u, 0)[0] for u in (-WIDTH / 2, -TRACK_F / 2, TRACK_F / 2, WIDTH / 2)]
hdim(fx[1], fx[2], 197, "1360", 205, 205)
hdim(fx[0], fx[3], 191, "1610", FRONT(0, 600)[1], FRONT(0, 600)[1])
plot.pen(PART)
plot.text((259.75, 278), "FRONT ELEVATION  1:20", size=3.2)

# ---------------------------------------------------------------- section B-B


def head(sign):
    """Cylinder head and cam housing of one bank, ports and valve bores cut out, sculpted."""

    def at(u, v):
        return ENGINE(sign * u, v)

    body = s.smooth_union(
        s.box(at(245, 0), (ENGINE.len(90), ENGINE.len(160)), round=ENGINE.len(12)),
        s.box(at(320, 0), (ENGINE.len(64), ENGINE.len(170)), round=ENGINE.len(16)),
        k=ENGINE.len(10),
    )
    ports = s.union(
        s.circle(at(193, 0), ENGINE.len(46)),
        s.stroke([at(236, 33), at(246, 58), at(242, 92)], [ENGINE.len(w) for w in (34, 36, 38)]),
        s.stroke([at(236, -33), at(246, -58), at(242, -92)], [ENGINE.len(w) for w in (30, 32, 32)]),
        s.box(at(320, 0), (ENGINE.len(48), ENGINE.len(144)), round=ENGINE.len(8)),
        *(s.capsule(at(*valve(i, 4)), at(*valve(i, 50)), ENGINE.len(6)) for i in (0, 1)),
        *(s.capsule(at(*valve(i, 46)), at(*valve(i, 80)), ENGINE.len(15)) for i in (0, 1)),
    )
    return body - ports


VALVES = ((32, 23), (-30, 20))  # Intake, exhaust: angle from the cylinder axis, disc radius


def valve(index, t):
    """Point t mm along a valve axis from its seat on the hemispherical chamber (right bank)."""
    angle = math.radians(VALVES[index][0])
    seat = (193 + 46 * math.cos(angle), 46 * math.sin(angle))
    return (seat[0] + t * math.cos(angle), seat[1] + t * math.sin(angle))


crankcase = s.smooth_union(
    s.box(ENGINE(0, -5), (ENGINE.len(200), ENGINE.len(215)), round=ENGINE.len(35)),
    s.box(ENGINE(0, -118), (ENGINE.len(140), ENGINE.len(36)), round=ENGINE.len(12)),
    k=ENGINE.len(15),
) - s.smooth_union(
    s.circle(ENGINE(0, 0), ENGINE.len(70)),
    s.box(ENGINE(0, 0), (ENGINE.len(260), ENGINE.len(98))),
    k=ENGINE.len(12),
)
intakes = [
    (
        s.stroke(
            [ENGINE(sign * 244, 70), ENGINE(sign * 240, 125), ENGINE(sign * 228, 165)],
            [ENGINE.len(w) for w in (44, 44, 48)],
        )
        & s.box(ENGINE(sign * 240, 300), (ENGINE.len(200), ENGINE.len(440)))
    )
    | s.box(ENGINE(sign * 226, 182), (ENGINE.len(62), ENGINE.len(36)), round=ENGINE.len(6))
    | s.box(ENGINE(sign * 222, 212), (ENGINE.len(170), ENGINE.len(26)), round=ENGINE.len(10))
    for sign in (1, -1)
]
exhausts = [
    s.smooth_union(
        s.stroke([ENGINE(sign * 242, -70), ENGINE(sign * 240, -110)], ENGINE.len(34))
        & s.box(ENGINE(sign * 240, -200), (ENGINE.len(200), ENGINE.len(240))),
        s.ellipse(ENGINE(sign * 232, -142), ENGINE.len(62), ENGINE.len(36)),
        k=ENGINE.len(8),
    )
    for sign in (1, -1)
]
shroud = (
    s.box(ENGINE(0, 132), (ENGINE.len(670), ENGINE.len(80)), round=ENGINE.len(30)).shell(
        ENGINE.len(2.5)
    )
    & s.box(ENGINE(0, 300), (ENGINE.len(900), ENGINE.len(406)))
) - (intakes[0] | intakes[1]).grow(0.4)

plot.comment(
    "Section B-B: crankcase, sculpted and hatched, crank cavity and cylinder openings cut",
    id="bb-crankcase",
)
plot.pen(PART)
s.outline(plot, crankcase)
plot.pen(THIN)
s.hatch(plot, crankcase, 1.0, angle=45)

plot.comment("Section B-B: cylinder heads and cam housings, sculpted and hatched", id="bb-heads")
for sign in (1, -1):
    casting = head(sign)
    plot.pen(PART)
    s.outline(plot, casting)
    plot.pen(THIN)
    s.hatch(plot, casting, 1.0, angle=-45)

plot.comment("Section B-B: finned cylinders, walls hatched", id="bb-cylinders")
for sign in (1, -1):
    for v0 in (42, -49):
        x0, x1 = sorted((ENGINE(sign * 82, 0)[0], ENGINE(sign * 200, 0)[0]))
        fill_style("hatch", spacing=0.5, angle=45)
        plot.pen(THIN)
        plot.rect((x0, ENGINE(0, v0)[1]), (x1 - x0, ENGINE.len(7)), fill=True, outline=False)
        plot.pen(PART)
        plot.rect((x0, ENGINE(0, v0)[1]), (x1 - x0, ENGINE.len(7)))
    plot.pen(THIN)
    for u in range(104, 200, 7):
        for v_in, v_out in ((49, 63), (-49, -63)):
            plot.line(ENGINE(sign * u, v_in), ENGINE(sign * u, v_out))

plot.comment("Section B-B: crankshaft at 90 degrees, connecting rods and pistons", id="bb-crank")
THROW, ROD, PIN = 35.2, 127.8, 34.0  # Crank radius, rod length, piston pin to crown
plot.pen(PART)
s.outline(plot, s.capsule(ENGINE(0, -THROW), ENGINE(0, THROW), ENGINE.len(42)))
plot.pen(THIN)
dashes(ENGINE.pts(ellipse_pts((0, 0), THROW, THROW, n=48)) + [ENGINE(THROW, 0)], (1.2, 0.8))
for sign in (1, -1):
    pin = (0, sign * THROW)
    small = (sign * math.sqrt(ROD**2 - THROW**2), 0)
    crown = small[0] + sign * PIN
    d = math.dist(pin, small)
    ux, uy = (small[0] - pin[0]) / d, (small[1] - pin[1]) / d
    plot.pen(PART)
    circ(ENGINE, pin, 34)
    circ(ENGINE, small, 15)
    for w0, w1 in ((12, 8), (-12, -8)):
        plot.line(
            ENGINE(pin[0] + ux * 32 - uy * w0, pin[1] + uy * 32 + ux * w0),
            ENGINE(small[0] - ux * 14 - uy * w1, small[1] - uy * 14 + ux * w1),
        )
    plot.pen(THIN)
    circ(ENGINE, pin, 26)
    circ(ENGINE, small, 11)
    x0, x1 = sorted((ENGINE(crown, 0)[0], ENGINE(crown - sign * 67, 0)[0]))
    plot.pen(PART)
    plot.rect((x0, ENGINE(0, -41.5)[1]), (x1 - x0, ENGINE.len(83)))
    plot.pen(THIN)
    for ring in (6, 11, 16):
        plot.line(ENGINE(crown - sign * ring, -41.5), ENGINE(crown - sign * ring, 41.5))

plot.comment("Section B-B: valves, springs, rocker arms and camshafts", id="bb-valves")
for sign in (1, -1):
    for index, (angle, radius) in enumerate(VALVES):
        a = math.radians(angle)
        ux, uy = math.cos(a), math.sin(a)

        def at(t, side=0.0, ux=ux, uy=uy, index=index, sign=sign):
            x, y = valve(index, t)
            return ENGINE(sign * (x - uy * side), y + ux * side)

        plot.pen(PART)
        plot.polygon([at(0, radius), at(0, -radius), at(4, -5), at(4, 5)])
        plot.line(at(4, 4.5), at(78, 4.5))
        plot.line(at(4, -4.5), at(78, -4.5))
        plot.pen(THIN)
        plot.line(*(at(48 + 3.5 * i, 11 if i % 2 else -11) for i in range(9)))
        tip = valve(index, 80)
        side = 1 if index == 0 else -1
        plot.pen(PART)
        plot.line(
            ENGINE(sign * tip[0], tip[1] + side),
            ENGINE(sign * 316, side * 43),
            ENGINE(sign * 324, side * 16),
        )
        plot.pen(THIN)
        circ(ENGINE, (sign * 316, side * 43), 6)
    plot.pen(PART)
    s.outline(
        plot,
        s.smooth_union(
            s.circle(ENGINE(sign * 322, 0), ENGINE.len(13)),
            s.circle(ENGINE(sign * 322, 19), ENGINE.len(5)),
            k=ENGINE.len(6),
        ),
    )
    plot.pen(THIN)
    circ(ENGINE, (sign * 322, 0), 4)

plot.comment(
    "Section B-B: intake runners with throttle bodies and air boxes, exhaust ports to heat exchangers",
    id="bb-ports",
)
plot.pen(PART)
for part in (*intakes, *exhausts):
    s.outline(plot, part)
plot.pen(THIN)
for sign in (1, -1):
    circ(ENGINE, (sign * 232, -142), 16)

plot.comment(
    "Section B-B: cooling air shroud, sculpted shell, and cooling air flow", id="bb-shroud"
)
plot.pen(PART)
s.outline(plot, shroud)
plot.pen(AIR)
for path in (
    [(0, 208), (0, 176)],
    [(115, 128), (115, 68)],
    [(-115, 128), (-115, 68)],
    [(115, -68), (115, -104)],
    [(-115, -68), (-115, -104)],
    [(40, 150), (110, 150)],
    [(-40, 150), (-110, 150)],
):
    pts = ENGINE.pts(path)
    plot.line(*pts)
    arrowhead(pts[-1], pts[-2], length=1.8, half=0.55)
plot.pen(THIN)
plot.text(ENGINE(0, 214), "COOLING AIR FROM FAN", size=1.5, anchor="bottom")

plot.comment("Section B-B: centerlines, bore and stroke", id="bb-dims")
center_line(ENGINE(-370, 0), ENGINE(370, 0))
center_line(ENGINE(0, -150), ENGINE(0, 200))
vdim(ENGINE(0, -42)[1], ENGINE(0, 42)[1], ENGINE(-145, 0)[0], "BORE 84", size=1.6)
tdc, bdc = THROW + ROD + PIN, ROD + PIN - THROW
plot.pen(GREY)
for u in (bdc, tdc):
    dashes([ENGINE(u, -42), ENGINE(u, 42)], (1.0, 0.6))
hdim(
    ENGINE(bdc, 0)[0],
    ENGINE(tdc, 0)[0],
    ENGINE(0, -86)[1],
    "STROKE 70.4",
    ENGINE(0, -42)[1],
    ENGINE(0, -42)[1],
    size=1.6,
)

plot.comment("Section B-B: item balloons and title", id="bb-balloons")
for n, at, target in (
    (26, (405.5, 170), ENGINE(307, 212)),
    (28, (405.5, 162), ENGINE(335, 150)),
    (24, (405.5, 147), ENGINE(*valve(0, 60))),
    (23, (405.5, 136), ENGINE(322, 0)),
    (25, (405.5, 121), ENGINE(*valve(1, 60))),
    (22, (405.5, 113), ENGINE(275, -70)),
    (27, (405.5, 98), ENGINE(290, -150)),
    (20, (307, 168), ENGINE(-100, 30)),
    (21, (316, 168), ENGINE(-175, 58)),
    (17, (320, 95), ENGINE(-80, -90)),
    (18, (331, 95), ENGINE(0, -30)),
    (19, (342, 95), ENGINE(-70, -20)),
):
    balloon(n, at, target)
plot.pen(PART)
plot.text((331, 85), "SECTION B-B  1:5 (SCHEMATIC)", size=3.0, anchor="bottom")
plot.pen(THIN)
plot.text(
    (331, 81.5),
    "THROUGH AN OPPOSED CYLINDER PAIR, LOOKING FORWARD, CRANK AT 90 DEG",
    size=1.6,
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

plot.comment("Parts list", id="parts-list")
TOP, ROW = 90, 4.6
rows = (len(PARTS) + 1) // 2
bottom = TOP - 5 - rows * ROW
plot.pen(PART)
plot.rect((15, bottom), (226, TOP - bottom))
plot.line((15, TOP - 5), (241, TOP - 5))
plot.line((128, bottom), (128, TOP))
plot.pen(THIN)
for x in (25, 138):
    plot.line((x, bottom), (x, TOP))
for i in range(1, rows):
    plot.line((15, TOP - 5 - i * ROW), (241, TOP - 5 - i * ROW))
for x in (15, 128):
    plot.text((x + 5, TOP - 2.5), "ITEM", size=1.6, anchor="center")
    plot.text((x + 12, TOP - 2.5), "DESCRIPTION  (PARTS LIST)", size=1.8, anchor="left")
for i, text in enumerate(PARTS):
    x = 15 if i < rows else 128
    y = TOP - 5 - (i % rows + 0.5) * ROW
    plot.text((x + 5, y), str(i + 1), size=1.9, anchor="center")
    plot.text((x + 12, y), text, size=1.9, anchor="left")

DATA = [
    ("LAYOUT", "REAR ENGINE, RWD"),
    ("ENGINE", "FLAT-SIX, AIR-COOLED"),
    ("VALVETRAIN", "SOHC PER BANK, 2 V/CYL"),
    ("LUBRICATION", "DRY SUMP"),
    ("DISPLACEMENT", "2341 CM3"),
    ("BORE X STROKE", "84 X 70.4"),
    ("GEARBOX", "5-SPEED TRANSAXLE (915)"),
    ("FRONT SUSP.", "STRUTS, LONG. TORSION BARS"),
    ("REAR SUSP.", "SEMI-TRAILING ARMS"),
    ("REAR SPRINGS", "TRANSV. TORSION BARS"),
    ("BRAKES", "DISCS, FRONT AND REAR"),
    ("TIRES", "185/70 VR 15"),
    ("WHEELBASE", "2271"),
    ("TRACK F / R", "1360 / 1342"),
]

plot.comment("Technical data table", id="data-table")
X0, X1, XM, TOP, ROW = 352, 408, 374, 276, 5.0
bottom = TOP - 6 - len(DATA) * ROW
plot.pen(PART)
plot.rect((X0, bottom), (X1 - X0, TOP - bottom))
plot.line((X0, TOP - 6), (X1, TOP - 6))
plot.pen(THIN)
plot.line((XM, bottom), (XM, TOP - 6))
for i in range(1, len(DATA)):
    plot.line((X0, TOP - 6 - i * ROW), (X1, TOP - 6 - i * ROW))
plot.text(((X0 + X1) / 2, TOP - 3), "TECHNICAL DATA (NOMINAL)", size=2.0, anchor="center")
for i, (label, value) in enumerate(DATA):
    y = TOP - 6 - (i + 0.5) * ROW
    plot.text((X0 + 1.2, y), label, size=1.5, anchor="left")
    plot.text((XM + 1.2, y), value, size=1.5, anchor="left")

plot.comment("General notes", id="notes")
plot.pen(THIN)
for i, text in enumerate(
    (
        "NOTES",
        "1. DIMENSIONS IN MM. NOMINAL VALUES FROM PUBLISHED DATA, APPROXIMATE.",
        "2. INTERNAL COMPONENTS IN GREY PHANTOM. BODY DRAWN TRANSPARENT IN ELEVATION AND PLAN.",
        "3. SECTION B-B IS SCHEMATIC: OPPOSED PISTONS AT MID-STROKE, VALVES CLOSED.",
        "4. UNOFFICIAL ILLUSTRATION, NOT A MANUFACTURER DRAWING. NOT FOR MANUFACTURE.",
    )
):
    plot.text((252, 73 - i * 4.2), text, size=2.0 if i == 0 else 1.6)

plot.comment("Title block with first-angle projection symbol", id="title-block")
plot.pen(PART)
plot.rect((250, 10), (160, 36))
plot.line((250, 28), (410, 28))
plot.line((250, 19), (410, 19))
plot.pen(THIN)
for x in (282, 314, 346, 378):
    plot.line((x, 10), (x, 28))
plot.pen(PART)
plot.text((254, 37.5), "PORSCHE 911 2.4 COUPE (1972-73)", size=4.2)
plot.pen(THIN)
plot.text((254, 31), "GENERAL ARRANGEMENT: CHASSIS, DRIVETRAIN AND ENGINE (SCHEMATIC)", size=1.9)
for i, (label, value) in enumerate(
    (
        ("SCALE", "1:20, B-B 1:5"),
        ("UNITS", "MM"),
        ("SHEET", "A3, 1 OF 1"),
        ("PROJECTION", ""),
        ("DATE", "2026-12-15"),
        ("DRAWN", "SVG2HPGL DSL"),
        ("DRAWING NO.", "EX-911-GA-01"),
        ("REVISION", "A"),
        ("STATUS", "ILLUSTRATION"),
        ("DSLS", "PLOT + SCULPT"),
    )
):
    x, y = 250 + 32 * (i % 5), 28 - 9 * (i // 5)
    plot.text((x + 1.2, y - 1.2), label, size=1.3, anchor="top-left")
    if value:
        plot.text((x + 1.2, y - 6.8), value, size=2.0)
cx, cy = 362, 21.8
plot.polygon([(cx - 9, cy - 1.4), (cx - 2, cy - 2.8), (cx - 2, cy + 2.8), (cx - 9, cy + 1.4)])
plot.circle((cx + 4.5, cy), 2.8)
plot.circle((cx + 4.5, cy), 1.4)
center_line((cx - 10.5, cy), (cx + 8.5, cy))
