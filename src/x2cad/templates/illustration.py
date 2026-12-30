"""A hill landscape. Positions and sizes are sheet millimeters."""

from x2cad import Plot

plot = Plot(180, 120)
plot.comment("Sun", id="sun")
plot.pen(1, color=(222, 135, 47), width=0.6)
plot.circle((117, 82), 17, fill=True)
plot.comment("Hills", id="hills")
plot.pen(2, color=(28, 87, 100), width=0.5)
for y in range(18, 59, 4):
    plot.spline([(12, y), (45, y + 12), (90, y - 4), (133, y + 2), (168, y - 3)])
