"""SS Nomadic rigging plan and general layout, redrawn with the Plot DSL.

Redrawn after the drawing by Mervyn Pritchard. Geometry is modeled in the source image's
pixel coordinates (2048 x 1444, Y down) and mapped onto an A3 sheet.
Run: uv run --extra preview svg2hpgl draw examples/nomadic.py
"""

import math

from svg2hpgl import Plot

plot = Plot(420, 297)
K = 420 / 2048  # Sheet millimeters per source pixel

OUT, LINE, FINE, GRAY, BOLD = 1, 2, 3, 4, 5
plot.pen(LINE, color="black", width=0.25)
plot.pen(FINE, color="black", width=0.13)
plot.pen(GRAY, color="#707070", width=0.13)
plot.pen(BOLD, color="black", width=0.5)
plot.pen(OUT, color="black", width=0.35)


def I(x, y):
    return (x * K, 297 - y * K)


def L(*points):
    plot.line(*(I(*p) for p in points))


def R(x0, y0, x1, y1, **style):
    plot.rect(I(x0, y1), ((x1 - x0) * K, (y1 - y0) * K), **style)


def C(x, y, r, **style):
    plot.circle(I(x, y), r * K, **style)


def poly(points, **style):
    plot.polygon([I(*p) for p in points], **style)


def E(x, y, rx, ry, angle=0, **style):
    a = math.radians(angle)
    points = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        u, v = rx * math.cos(t), ry * math.sin(t)
        points.append((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)))
    poly(points, **style)


def T(x, y, text, size, anchor="bottom-left", angle=0):
    plot.text(I(x, y), text, size=size * K, anchor=anchor, angle=angle)


def pen(n):
    plot.pen(n)


def smooth(points, n=8):
    """Catmull-Rom spline through the points, as a polyline."""
    padded = [points[0], *points, points[-1]]
    result = [points[0]]
    for i in range(1, len(padded) - 2):
        p0, p1, p2, p3 = padded[i - 1 : i + 3]
        for j in range(1, n + 1):
            t = j / n
            result.append(
                tuple(
                    0.5
                    * (
                        2 * p1[k]
                        + (p2[k] - p0[k]) * t
                        + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                        + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t**3
                    )
                    for k in (0, 1)
                )
            )
    return result


def curve(points, n=8):
    L(*smooth(points, n))


def along(points, x):
    """Y of a polyline through ascending-X points at x."""
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[0][1] if x < points[0][0] else points[-1][1]


def dashed(a, b, dash=4, gap=3):
    length = math.dist(a, b)
    s = 0.0
    while s < length:
        e = min(s + dash, length)
        f, g = s / length, e / length
        L((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f),
          (a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g))
        s = e + gap


def dashed_path(points, dash=4, gap=3):
    for a, b in zip(points, points[1:]):
        dashed(a, b, dash, gap)


def mirror(points, cx):
    return [(2 * cx - x, y) for x, y in points]


def arrow(tail, tip, head=6):
    L(tail, tip)
    a = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
    left = (tip[0] - head * math.cos(a - 0.35), tip[1] - head * math.sin(a - 0.35))
    right = (tip[0] - head * math.cos(a + 0.35), tip[1] - head * math.sin(a + 0.35))
    poly([tip, left, right], fill=True)


def anchor_symbol(x, y, s=1.0):
    """Stockless anchor hanging from its ring at (x, y)."""
    C(x, y, 3 * s)
    L((x, y + 3 * s), (x, y + 26 * s))
    curve([(x - 11 * s, y + 16 * s), (x - 8 * s, y + 25 * s), (x, y + 28 * s),
           (x + 8 * s, y + 25 * s), (x + 11 * s, y + 16 * s)])
    poly([(x - 11 * s, y + 16 * s), (x - 15 * s, y + 12 * s), (x - 9 * s, y + 13 * s)], fill=True)
    poly([(x + 11 * s, y + 16 * s), (x + 15 * s, y + 12 * s), (x + 9 * s, y + 13 * s)], fill=True)


def cowl(x, base, top, facing=-1):
    """Ventilator cowl: a pipe with its mouth turned toward `facing` (-1 aft, +1 forward)."""
    f = facing
    L((x - 3, base), (x - 3, top + 8))
    L((x + 3, base), (x + 3, top + 8))
    curve([(x - 3 * f, top + 8), (x - 2 * f, top + 1), (x + 4 * f, top - 1),
           (x + 10 * f, top + 4), (x + 11 * f, top + 13)], 6)
    curve([(x + 3 * f, top + 8), (x + 5 * f, top + 6), (x + 8 * f, top + 10),
           (x + 11 * f, top + 13)], 4)


# ======================================================================== sheet and titles

plot.comment("Sheet border: thin outer and heavy inner frame")
pen(FINE)
R(31, 31, 2018, 1416)
pen(BOLD)
R(46, 44, 2001, 1402)

plot.comment("Title, subtitle and credit")
pen(BOLD)
T(502, 133, "SS NOMADIC", 52)
pen(LINE)
T(905, 132, "(HARLAND & WOLFF VESSEL NO. 422)", 28)
pen(BOLD)
T(1034, 172, "RIGGING PLAN & GENERAL LAYOUT WITH ADDITIONAL DETAIL NOTATIONS", 21, "bottom")
pen(LINE)
T(1039, 199, "REDRAWN IN HP-GL/2 AFTER THE DRAWING BY MERVYN PRITCHARD", 17, "bottom")

plot.comment("General statistics block")
T(502, 250, "GENERAL STATISTICS:", 18)
STATS = [
    (276, "BUILDER: HARLAND & WOLFF, BELFAST."),
    (294, "YEAR OF MANUFACTURE: 1910/11."),
    (312, "CLASS: PASSENGER TENDER."),
    (340, "MAX HEIGHT (FROM KEEL): 81' (24.69m). MAX HEIGHT (FROM DRAUGHTLINE): 74' (22.55m)."),
    (358, 'BEAM (MOULDED): 37\' (11.28m). BEAM OVERALL: 39\'8" (12.09m).'),
    (376, "LENGTH (BP): 220' (67.06m). LENGTH OVERALL: 230' (70.10m)."),
    (394, "TONNAGE: 1273 (1293 METRIC TONS)."),
]
for y, line in STATS:
    T(502, y, line, 11.2)

plot.comment("View titles")
for x, y, words in ((228, 282, "Bow"), (228, 314, "Profile"), (1830, 258, "Stern"),
                    (1830, 290, "Profile"), (1342, 403, "Framing Plan"),
                    (728, 970, "Starboard"), (728, 1003, "Profile")):
    T(x, y, words, 22, "center")

# ======================================================================== bow profile

BX = 345  # Centerline of the bow view
BOW_HULL = [(345, 975), (440, 973), (490, 966), (512, 951), (522, 926), (526, 892),
            (529, 860), (538, 829), (531, 812), (524, 780), (515, 745), (506, 712), (501, 694)]


def bow_side(y):
    """Half-breadth X of the bow-view hull side at height y."""
    pts = sorted(((py, px) for px, py in BOW_HULL))
    return along(pts, y)


plot.comment("Bow profile: hull outline, stem and waterline")
pen(OUT)
hull = smooth(BOW_HULL, 6)
L(*hull)
L(*mirror(hull, BX))
L((501, 694), (420, 711), (BX, 728), *mirror([(420, 711), (501, 694)], BX))
L((BX, 728), (BX, 975))
pen(LINE)
L((120, 901), (168, 901))
L((522, 901), (568, 901))

plot.comment("Bow profile: shell plating converging at the stem, with butt seams")
pen(FINE)
LEVELS = [(745, 766), (782, 800), (848, 860), (877, 886), (906, 912), (936, 940)]
for ys, yc in LEVELS:
    xs = bow_side(ys)
    L((xs, ys), (BX, yc), (2 * BX - xs, ys))
for (ya, ca), (yb, cb) in zip(LEVELS, LEVELS[1:]):
    for f in (0.35, 0.7):
        for side in (1, -1):
            xa = BX + side * (bow_side(ya) - BX) * f
            ta = ya + (ca - ya) * (1 - f)
            tb = yb + (cb - yb) * (1 - f)
            L((xa + side * 4, ta), (xa - side * 2, tb))

plot.comment("Bow profile: name boards, hawse pipes, anchors, portholes and fenders")
pen(LINE)
T(222, 757, "NOMADIC", 8, "center", angle=-8)
T(468, 757, "NOMADIC", 8, "center", angle=8)
for x in (318, 371):
    C(x, 747, 7)
    C(x, 747, 4)
anchor_symbol(308, 806, 0.9)
anchor_symbol(383, 806, 0.9)
for x, y in ((200, 801), (214, 799), (231, 795), (262, 790), (192, 841)):
    E(x, y, 3, 5)
    E(2 * BX - x, y, 3, 5)
pen(OUT)
for side in (1, -1):
    curve([(BX - side * 168, 783), (BX - side * 190, 778), (BX - side * 215, 782)])
    curve([(BX - side * 192, 828), (BX - side * 200, 823), (BX - side * 165, 822)])
pen(GRAY)
T(140, 791, "Fender", 6.5, "right")
T(124, 840, "Fender", 6.5, "right")

plot.comment("Bow profile: bridge front, deckhouse, domes, stairs, funnel, davits")
pen(LINE)
R(219, 620, 470, 673)
for x in range(224, 468, 6):
    L((x, 623), (x, 670))
R(209, 625, 219, 635)
R(470, 625, 480, 635)
L((187, 693), (219, 673))
L((503, 693), (470, 673))
R(307, 597, 390, 630)
for x0, x1 in ((311, 332), (337, 357), (361, 383)):
    R(x0, 605, x1, 627)
for y in range(680, 704, 5):
    L((313, y), (380, y))
R(311, 439, 381, 597)
L((311, 444), (381, 444))
L((311, 491), (381, 491))
L((311, 495), (381, 495))
for x, y, r in ((249, 608, 12), (451, 608, 12), (231, 680, 12), (462, 680, 12),
                (287, 707, 12), (405, 707, 12), (305, 603, 7), (395, 603, 7)):
    C(x, y, r)
for x in (258, 432):
    L((x, 620), (x, 505))
    curve([(x, 505), (x + (3 if x > BX else -3), 498), (x + (8 if x > BX else -8), 502)])
for x in (265, 423):
    L((x, 735), (x, 722))
    C(x, 719, 3)

plot.comment("Bow profile: mast and rigging")
pen(LINE)
L((BX - 2, 728), (BX - 2, 172))
L((BX + 2, 728), (BX + 2, 172))
R(BX - 6, 353, BX + 6, 363)
R(BX - 5, 239, BX + 5, 246)
pen(FINE)
for x, y in ((220, 680), (473, 680), (183, 707), (507, 707)):
    L((BX, 243), (x, y))
pen(BOLD)
L((BX, 423), (210, 707))
L((BX, 423), (480, 707))

# ======================================================================== stern profile

SX = 1711
STERN_HULL = [(1711, 950), (1640, 948), (1565, 941), (1547, 930), (1532, 905), (1527, 870),
              (1527, 830), (1522, 806), (1518, 790), (1525, 770), (1531, 750)]

plot.comment("Stern profile: hull outline, counter curves and waterline")
pen(OUT)
hull = smooth(STERN_HULL, 6)
L(*hull)
L(*mirror(hull, SX))
L((1531, 750), (SX, 745), (1891, 750))
pen(LINE)
L((1490, 869), (1527, 869))
L((1895, 869), (1932, 869))
pen(FINE)
for side_y, mid_y in ((762, 770), (790, 806), (828, 846), (858, 872)):
    x = along(sorted((py, px) for px, py in STERN_HULL), side_y)
    curve([(x, side_y), (SX, mid_y), (2 * SX - x, side_y)])
dashed((1535, 758), (1887, 758))

plot.comment("Stern profile: rudder post, twin propellers and their rotation arrows")
pen(LINE)
L((SX - 2, 803), (SX - 2, 948))
L((SX + 2, 803), (SX + 2, 948))
R(SX - 6, 827, SX + 6, 837)
for cx, turn in ((1655, 1), (1763, -1)):
    C(cx, 910, 6)
    for k in range(3):
        a = 90 + k * 120 + 25 * turn
        E(cx + 16 * math.cos(math.radians(a)), 910 - 16 * math.sin(math.radians(a)), 15, 7,
          -a)
    L((cx + 5 * turn, 905), (SX - 3 * turn, 862))
    center = (cx, 910)
    start, end = (150, 95) if turn > 0 else (30, 85)
    pts = [(cx + 40 * math.cos(math.radians(a)), 910 - 40 * math.sin(math.radians(a)))
           for a in [start + (end - start) * i / 10 for i in range(11)]]
    L(*pts[::-1])
    arrow(pts[1], pts[0], 7)

plot.comment("Stern profile: name, superstructure, boat deck, domes, funnel, davits, mast")
pen(BOLD)
T(SX, 723, "NOMADIC", 9, "center")
pen(LINE)
T(SX, 736, "CHERBOURG", 6.5, "center")
for x in (1591, 1831):
    C(x, 737, 6)
    C(x, 737, 3)
R(1553, 653, 1873, 720)
for x in (1590, 1630, 1680, 1742, 1792, 1836):
    L((x, 653), (x, 720))
L((1680, 690), (1742, 690))
pen(OUT)
L((1550, 649), (1880, 649))
pen(LINE)
R(1580, 600, 1853, 647)
for y in (610, 622, 634):
    L((1580, y), (1853, y))
for x in range(1586, 1850, 14):
    L((x, 600), (x, 647))
for x, y, r in ((SX, 550, 15), (SX, 572, 15), (SX, 690, 14), (1611, 577, 13),
                (1665, 583, 12), (1757, 583, 12), (1811, 577, 13)):
    C(x, y, r)
R(1675, 410, 1747, 590)
E(SX, 410, 36, 5)
L((1675, 468), (1747, 468))
L((1675, 472), (1747, 472))
for x in (1622, 1799):
    L((x, 597), (x, 470))
    curve([(x, 470), (x + (3 if x > SX else -3), 463), (x + (8 if x > SX else -8), 467)])
L((SX - 2, 410), (SX - 2, 140))
L((SX + 2, 410), (SX + 2, 140))
R(SX - 5, 209, SX + 5, 215)
R(SX - 5, 323, SX + 5, 333)
pen(FINE)
for x, y in ((1622, 470), (1799, 470), (1560, 600), (1862, 600)):
    L((SX, 213), (x, y))
pen(BOLD)
L((SX - 30, 470), (1600, 600))
L((SX + 30, 470), (1822, 600))
pen(OUT)
for side in (1, -1):
    curve([(SX - side * 190, 760), (SX - side * 200, 755), (SX - side * 175, 752)])
    curve([(SX - side * 194, 806), (SX - side * 200, 800), (SX - side * 180, 799)])
pen(GRAY)
T(1901, 766, "Fender", 6.5)
T(1913, 808, "Fender", 6.5)

# ======================================================================== framing plan

FX, FK = 1032, 874  # Centerline and keel of the body plan


def frame(points, side):
    """Draw a half section given as (half-breadth, height) Bezier controls."""
    pts = [I(FX + side * hb, FK - h) for hb, h in points]
    plot.bezier(*pts)


plot.comment("Framing plan: midship section, frames 1 to 13, both halves")
pen(OUT)
MIDSHIP = [(0, 0), (190, 0), (288, 4), (293, 60), (297, 190), (292, 330), (262, 418)]
frame(MIDSHIP, -1)
frame([(0, 0), (190, 0), (292, 4), (297, 60), (302, 190), (296, 330), (258, 418)], 1)

# Frame number positions measured on the source drawing; each frame passes beside its number.
AFT_LABELS = {55: (955, 649), 54: (941, 660), 53: (927, 672), 52: (916, 683), 51: (905, 693),
              50: (894, 702), 49: (884, 710), 48: (875, 718), 47: (867, 725), 46: (858, 732),
              45: (849, 739), 44: (841, 746), 43: (834, 752), 40: (813, 769), 37: (800, 784),
              34: (788, 795), 31: (777, 802), 28: (769, 810), 25: (761, 816), 22: (757, 824),
              19: (755, 832), 16: (754, 840)}
FWD_LABELS = {55: (1051, 634), 54: (1071, 643), 53: (1091, 656), 52: (1109, 663),
              51: (1126, 674), 50: (1142, 684), 49: (1158, 690), 48: (1172, 706),
              47: (1188, 707), 46: (1196, 721), 45: (1210, 722), 44: (1218, 735),
              43: (1231, 735), 42: (1235, 746), 41: (1244, 751), 40: (1251, 759),
              39: (1259, 764), 38: (1267, 767), 36: (1280, 776), 34: (1290, 784),
              31: (1305, 792), 28: (1314, 799), 25: (1321, 809), 22: (1324, 818),
              19: (1325, 826), 16: (1325, 835)}
AFT_TOP = (781, 591)  # Aft frames meet at the aft deck level


def aft_frame(n, lx, ly):
    if n == 55:
        return [(FX, 660), (1000, 656), (lx, ly + 6), (900, 634), (840, 611), AFT_TOP]
    label = (lx + 6, ly + 5)
    if n >= 44:
        q = (n - 43) / 11
        first = (FX - 10 - 70 * (1 - q), FK - 40 - 120 * q)
        return [(FX, FK - 2), first, label, ((lx + AFT_TOP[0]) / 2 - 8, (ly + AFT_TOP[1]) / 2),
                AFT_TOP]
    bottom = (FX - 230 + (n - 16) * 4.5, FK - 3 - (n - 16) * 0.5)
    side = (749 + (n - 16) * 1.3, 700 - (n - 16) * 2)
    return [(FX, FK - 2), bottom, label, side, AFT_TOP]


def fwd_frame(n, lx, ly):
    if n >= 38:
        top = (1048 + (55 - n) * 12.5, 545 + (55 - n) * 1.6)
    else:
        top = (1260 + (38 - n) * 1.8, 572 + (38 - n))
    label = (lx - 6, ly + 5)
    if n >= 38:
        start = (FX + 1, FK - 2 - max(0, n - 51) * 45)
        bend = (start[0] + (label[0] - start[0]) * 0.4 - 3,
                start[1] + (label[1] - start[1]) * 0.4 + 8)
        return [start, bend, label, top]
    bottom = (FX + 150 + (36 - n) * 6, FK - 5)
    side = (1327 - (n - 16) * 0.8, 700 - (n - 16) * 1.5)
    return [(FX + 1, FK - 2), bottom, label, side, top]


plot.comment("Framing plan: aft frames 16 to 55 on the left, ending at the aft deck level")
pen(GRAY)
for n, (x, y) in AFT_LABELS.items():
    curve(aft_frame(n, x, y), 8)

plot.comment("Framing plan: forward frames 16 to 55 on the right, ending at the fore deck level")
for n, (x, y) in FWD_LABELS.items():
    curve(fwd_frame(n, x, y), 8)

plot.comment("Framing plan: frame numbers")
pen(LINE)
for labels in (AFT_LABELS, FWD_LABELS):
    for n, (x, y) in labels.items():
        T(x, y, str(n), 6.5, "center")
T(757, 856, "1-13", 6.5, "center")
T(1322, 852, "1-13", 6.5, "center")

plot.comment("Framing plan: deck levels and notable frames with leaders")
pen(FINE)
NOTES = [
    ((895, 477), "Bridge Deck Level", (850, 474), (782, 458)),
    ((1197, 482), "Bridge Deck Level", (1240, 474), (1287, 455)),
    ((857, 509), "Aft Deck Bulkhead", (824, 515), (775, 514)),
    ((1243, 534), "Fore Deck Bulkhead", (1282, 547), (1303, 553)),
    ((835, 548), "Aft Deck Level", (814, 556), (790, 583)),
    ((940, 606), "Stern Post Frame 55", (975, 614), (1004, 655)),
    ((945, 733), "Stern gland frame 47", (950, 740), (928, 770)),
    ((1145, 529), "Fore Deck Level", (1158, 535), (1177, 553)),
]
for (x, y), text, tail, tip in NOTES:
    T(x, y, text, 6.2, "center")
    arrow(tail, tip, 6)
T(857, 521, "Frame 44", 6.2, "center")
T(1243, 543, "Frame 38", 6.2, "center")
T(803, 876, "Frame Numbers aft", 6.2, "center")
T(1275, 876, "Frame Numbers forward", 6.2, "center")

# ======================================================================== starboard profile

SHEER_TOP = [(156, 1157), (300, 1160), (450, 1162), (548, 1163)]
BULWARK = [(568, 1136), (800, 1138), (1000, 1139), (1200, 1134), (1400, 1127), (1605, 1123)]
FORECASTLE = [(1625, 1156), (1750, 1152), (1850, 1145), (1878, 1138)]
STRIPE = [(160, 1183), (300, 1187), (700, 1192), (1000, 1195), (1400, 1185), (1700, 1175),
          (1862, 1165)]
STRAKE_TOP = [(200, 1208), (300, 1212), (700, 1223), (1000, 1224), (1400, 1219),
              (1700, 1207), (1800, 1200), (1866, 1195)]
STRAKE_BOTTOM = [(232, 1222), (300, 1231), (700, 1232), (1000, 1233), (1400, 1234),
                 (1700, 1232), (1800, 1226), (1862, 1221)]
PLATE_A = [(252, 1242), (300, 1248), (700, 1249), (1000, 1252), (1400, 1246), (1700, 1253),
           (1800, 1248), (1858, 1246)]
PLATE_B = [(300, 1266), (700, 1266), (1000, 1268), (1400, 1264), (1700, 1272), (1800, 1269),
           (1854, 1268)]
PLATE_C = [(420, 1280), (700, 1279), (1000, 1281), (1400, 1277), (1700, 1286), (1820, 1290)]

plot.comment("Starboard profile: hull outline with stern counter, keel, forefoot and stem")
pen(OUT)
curve([(156, 1157), (146, 1170), (150, 1180), (175, 1196), (205, 1209), (232, 1220),
       (247, 1224)], 6)
L((247, 1224), (247, 1330), (1790, 1327))
curve([(1790, 1327), (1828, 1320), (1848, 1300), (1856, 1270), (1862, 1230), (1868, 1190),
       (1874, 1155), (1878, 1138)], 6)
curve(SHEER_TOP, 6)
curve([(548, 1163), (553, 1150), (562, 1140), (568, 1136)], 4)
curve(BULWARK, 6)
L((1605, 1123), (1612, 1140), (1625, 1156))
curve(FORECASTLE, 6)
L((240, 1224), (240, 1330))

plot.comment("Starboard profile: sheer strake, plating seams, sheerline stripe, rubbing bars")
pen(LINE)
for line in (STRAKE_TOP, STRAKE_BOTTOM):
    curve(line, 6)
curve([(600, 1160), (1000, 1163), (1400, 1157), (1612, 1153)], 6)
pen(FINE)
for line in (PLATE_A, PLATE_B, PLATE_C):
    curve(line, 6)
for upper, lower, xs in (
    (STRAKE_BOTTOM, PLATE_A, (380, 520, 655, 870, 1100, 1330, 1560, 1770)),
    (PLATE_A, PLATE_B, (450, 600, 760, 990, 1220, 1450, 1650, 1830)),
    (PLATE_B, PLATE_C, (520, 700, 900, 1120, 1350, 1560, 1760)),
):
    for x in xs:
        L((x, along(upper, x)), (x, along(lower, x)))
for x in (205, 265, 420, 600, 760, 940, 1100, 1250, 1430, 1600, 1720, 1810):
    L((x, along(STRIPE, x) + 3), (x, along(STRAKE_TOP, x)))
pen(LINE)
dashed_path(smooth(STRIPE, 6), 5, 3)
for x0, x1, dy in ((300, 675, 6), (615, 1555, 32), (1495, 1800, 12)):
    top = [(x, along(STRIPE, x) + dy) for x in range(x0, x1 + 1, 25)]
    poly(top + [(x, y + 5) for x, y in reversed(top)])

plot.comment("Starboard profile: sidelights, entrances, portlights and bow fittings")
pen(LINE)
SIDELIGHTS = [451, 481, 511, 546, 576, 606, 636, 666, 842, 872, 902, 932, 990, 1046, 1076,
              1106, 1136, 1166, 1196, 1226, 1256, 1400, 1430, 1460, 1490, 1523, 1553]
BLANKED = {481, 511, 1490}
for x in SIDELIGHTS:
    y = along(STRIPE, x)
    if x in BLANKED:
        for a, b in (((x - 8, y - 22), (x + 8, y - 22)), ((x + 8, y - 22), (x + 8, y - 4)),
                     ((x + 8, y - 4), (x - 8, y - 4)), ((x - 8, y - 4), (x - 8, y - 22))):
            dashed(a, b, 2.5, 2)
    else:
        poly([(x - 8, y - 22), (x + 8, y - 22), (x + 8, y - 4), (x - 8, y - 4)])
        R(x - 6, y - 20, x + 6, y - 6)
for x0, x1 in ((725, 762), (790, 822), (1288, 1325), (1357, 1385)):
    R(x0, 1168, x1, 1223)
    C((x0 + x1) / 2, 1182, 5)
R(720, 1164, 827, 1225)
R(1283, 1164, 1390, 1225)
PORTLIGHTS = [*range(341, 830, 45), *range(1085, 1400, 45)]
for x in PORTLIGHTS:
    C(x, along(PLATE_A, x) - 9 if x > 700 else 1240 - (700 - x) * 0.04, 5)
for x, y in ((1650, 1227), (1693, 1197), (1724, 1196), (1754, 1194), (1799, 1190)):
    C(x, y, 5)
for x, y, r in ((232, 1172, 7), (296, 1180, 6), (1840, 1160, 6)):
    C(x, y, r)
    C(x, y, r - 3)
E(1650, 1172, 11, 7)
E(1650, 1172, 6, 3.5)
anchor_symbol(1822, 1203, 0.8)
pen(BOLD)
T(1752, 1167, "NOMADIC", 11, "center", angle=-2)

plot.comment("Starboard profile: rudder, propeller, shaft and bracket, draught marks")
pen(OUT)
curve([(240, 1228), (215, 1238), (200, 1258), (195, 1283), (199, 1306), (212, 1322),
       (240, 1330)], 6)
pen(FINE)
for y in (1250, 1272, 1295, 1314):
    dashed((205, y), (238, y), 3, 2)
pen(LINE)
R(236, 1222, 250, 1232)
E(257, 1305, 6, 22)
C(257, 1305, 4)
L((262, 1302), (520, 1302))
L((262, 1308), (520, 1308))
L((338, 1272), (338, 1318))
L((345, 1272), (345, 1318))
L((330, 1272), (353, 1272))
L((175, 1277), (200, 1277))
L((1870, 1277), (1905, 1277))

plot.comment("Starboard profile: poop deckhouse, main deck houses and boat deck with railings")
pen(LINE)
R(405, 1140, 550, 1163)
L((455, 1140), (455, 1163))
R(615, 1104, 1400, 1137)
pen(FINE)
for x in range(643, 1400, 28):
    L((x, 1104), (x, 1137))
pen(LINE)
for x0, x1 in ((815, 835), (1037, 1055), (1125, 1150), (705, 722), (1210, 1228)):
    R(x0, 1110, x1, 1135)
pen(OUT)
L((612, 1100), (1402, 1100))
L((612, 1104), (1402, 1104))
pen(FINE)
for y in (1073, 1081, 1088):
    L((615, y), (1395, y))
for x in range(615, 1396, 27):
    L((x, 1073), (x, 1097))

plot.comment("Starboard profile: lifeboat in its davits under the raked funnel")
pen(OUT)
poly(smooth([(880, 1068), (1040, 1068), (1036, 1080), (1020, 1090), (960, 1094), (900, 1090),
             (884, 1080), (880, 1068)], 4))
pen(FINE)
curve([(884, 1075), (960, 1077), (1036, 1075)])
curve([(890, 1084), (960, 1087), (1030, 1084)])
pen(LINE)
for x, top, hook in ((882, 1000, 1), (1032, 975, -1)):
    L((x, 1097), (x, top))
    curve([(x, top), (x + 4 * hook, top - 8), (x + 12 * hook, top - 6), (x + 15 * hook, top + 3)])
    L((x + 15 * hook, top + 3), (x + 12 * hook, 1068))
pen(OUT)
L((935, 1068), (912, 935))
L((1016, 1068), (997, 940))
L((912, 935), (997, 940))
L((910, 931), (999, 936))
pen(LINE)
L((917, 970), (1002, 975))
L((918, 976), (1003, 981))
pen(FINE)
L((925, 985), (860, 1097))
L((1008, 983), (1160, 1090))

plot.comment("Starboard profile: ventilator cowls")
pen(LINE)
for x, base, top, facing in ((462, 1140, 1124, -1), (602, 1140, 1116, -1), (655, 1100, 1040, -1),
                             (850, 1100, 1027, -1), (1180, 1100, 1045, 1),
                             (1243, 1100, 1043, 1), (1540, 1128, 1118, 1)):
    cowl(x, base, top, facing)
C(1072, 1050, 8)
C(1072, 1050, 5)

plot.comment("Starboard profile: bridge, bridge wing, raked mast with ratlines and stays")
pen(LINE)
R(1330, 1042, 1395, 1100)
L((1325, 1040), (1400, 1040))
for x0 in (1338, 1355, 1372):
    R(x0, 1048, x0 + 12, 1062)
R(1350, 1070, 1390, 1100)
pen(OUT)
L((1401, 725), (1438, 1128))
L((1405, 725), (1442, 1128))
pen(FINE)
L((1432, 912), (1413, 1128))
L((1432, 912), (1462, 1128))
for y in range(922, 1128, 9):
    f = (y - 912) / 216
    L((1432 - 19 * f, y), (1432 + 30 * f, y))
R(1426, 838, 1436, 850)
L((1405, 728), (1878, 1137))
L((1433, 912), (1878, 1137))
L((1403, 740), (1335, 1040))
L((118, 1050), (156, 1155))
L((122, 1050), (160, 1154))
C(119, 1048, 2.5)

plot.comment("Starboard profile: notation labels")
pen(LINE)
LABELS = [
    (140, 1063, "Flagstaff"), (205, 1248, "Rudder"), (222, 1325, "Propellor"),
    (606, 1240, "Portlights"), (535, 1129, "Bulwarks"), (805, 1071, "Handrails"),
    (755, 1058, "2nd Class"), (755, 1065, "Stairwell"), (870, 984, "Davits"),
    (958, 954, "Funnel"), (962, 1078, "Lifeboats"), (962, 1117, "Deck"), (962, 1125, "houses"),
    (773, 1207, "2nd Class"), (773, 1214, "Entrance"), (1012, 1186, "Sidelights"),
    (1157, 1212, "Sheer strake"), (1217, 1149, "Superstructure"), (1217, 1202, "Sheerline Stripe"),
    (1215, 1058, "1st Class"), (1215, 1065, "Stairwell"), (1340, 1207, "1st Class"),
    (1340, 1214, "Entrance"), (1357, 1034, "Bridge"), (1371, 1083, "Bridge"),
    (1371, 1091, "Wing"), (1462, 1027, "Mast"), (1620, 1174, "Fairlead"), (1222, 1275, "Hull"),
]
for x, y, text in LABELS:
    T(x, y, text, 6.2, "center")
T(1884, 1159, "Stem", 6.2)
T(1906, 1272, "Draught", 6.2)
T(1906, 1281, "7' (2133mm)", 6.2)

# ======================================================================== frame station scale

plot.comment("Frame station scale: 54 stations aft and 54 forward, 2 ft spacing")
pen(LINE)
L((246, 1358), (1866, 1358))
STEP = (1866 - 246) / 109
for i in range(110):
    x = 246 + i * STEP
    L((x, 1358), (x, 1345 if i in (0, 109) else 1349))
    if 0 < i < 109:
        T(x, 1340, str(55 - i if i <= 54 else i - 54), 6, "center")
pen(FINE)
arrow((826, 1367), (796, 1367), 5)
T(832, 1367, "Frames aft", 6, "left")
T(1050, 1367, "Frame Stations, 2' (600mm) spacing throughout.", 6, "center")
T(1270, 1367, "Frames Forward", 6, "right")
arrow((1276, 1367), (1306, 1367), 5)
