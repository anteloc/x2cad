"""A house scene using every Plot method. Run: uv run --extra preview x2cad draw tests/fixtures/drawings/house.py"""

import math

from x2cad import Plot

plot = Plot(120, 80)  # mm, origin at the bottom left, Y up


def roof(x):
    return 62 - 17 * (x - 40) / 24  # Height of the slope from (40, 62) to (64, 45)


def bird(x, y, span=3):
    plot.arc((x - span / 2, y), span / 2, 0, 180)
    plot.arc((x + span / 2, y), span / 2, 0, 180)


plot.comment("Ground line")
plot.line((5, 15), (115, 15))  # Pen 1: black 0.35 mm

plot.comment("House walls, brown door and arched fanlight")
plot.rect((20, 15), (40, 30))
plot.pen(6, color="saddlebrown", width=0.5)
plot.rect((35, 15), (10, 18))
plot.wedge((40, 33), 5, 0, 180, fill=True)

plot.comment("Two crosshatched blue windows")
plot.pen(5, color="steelblue")
plot.fill_style("crosshatch", spacing=1.5, angle=45)
for x in (24, 48):
    plot.rect((x, 30), (8, 8), fill=True)

plot.comment("Chimney standing on the right roof slope, with gray smoke")
plot.pen(1)
plot.line((50, roof(50)), (50, 60), (55, 60), (55, roof(55)))
plot.pen(7, color="gray")
plot.bezier((52.5, 61), (48, 66), (58, 68), (53, 74))

plot.comment("Red hatched roof")
plot.pen(2, color="firebrick")
plot.fill_style("hatch", spacing=1.2, angle=30)
plot.polygon([(16, 45), (40, 62), (64, 45)], fill=True)

plot.comment("Tree with a brown trunk and a solid green crown")
plot.pen(6)
plot.line((88, 15), (88, 28))
plot.pen(3, color="forestgreen")
plot.fill_style("solid")
plot.circle((88, 34), 7, fill=True)

plot.comment("Orange sun with lines emulating sunrays")
plot.pen(4, color="orange", width=0.5)
plot.circle((105, 64), 6, fill=True)
for i in range(12):
    a = math.radians(i * 30)
    plot.line(
        (105 + 8 * math.cos(a), 64 + 8 * math.sin(a)),
        (105 + 11 * math.cos(a), 64 + 11 * math.sin(a)),
    )

plot.comment("Red kite on a dashed string, a spline through its points")
plot.pen(2)
plot.polygon([(74, 68), (78, 62), (74, 55), (70, 62)])
plot.pen(8, color="dimgray", width=0.25)
plot.line_type("hidden")
plot.spline([(74, 55), (71, 46), (74, 36), (69, 25), (67, 16)])
plot.line_type()

plot.comment("Two birds made of arcs")
plot.pen(1)
bird(20, 70)
bird(30, 74, span=2)

plot.comment("Centered caption")
plot.text((60, 6), "HOME SWEET HOME", size=5, anchor="center")
