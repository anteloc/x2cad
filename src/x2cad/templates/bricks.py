"""A two-layer build with aligned views and a parts list."""

from x2cad import Plot
from x2cad import bricks as b
from x2cad import drafting as d
from x2cad.geometry import Frame

parts = [b.part("3003", (x, -24, 0), "red") for x in (-20, 20)]
parts.append(b.part("3001", (0, -48, 0), "blue"))
plot = Plot(420, 210)
d.pens(plot)
for name, view in zip(("Front", "Top"), b.layout(plot, Frame(20, 65, 380, 130), parts)):
    plot.comment(name)
    view.draw(parts, fill=True)
plot.comment("Parts")
b.parts_list(plot, (20, 45), parts)
b.check(plot, parts)
