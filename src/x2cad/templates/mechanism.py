"""A 3:1 Technic gear pair, with pitch circles."""

from x2cad import Plot
from x2cad import bricks as b
from x2cad import drafting as d
from x2cad.geometry import Frame

gears = [b.part("3647", (0, 0, 0), "red"), b.part("3648b", (40, 0, 0), "blue")]
plot = Plot(240, 170)
d.pens(plot)
view = b.fit(plot, Frame(15, 15, 210, 140), gears)
plot.comment("Gear pair")
view.draw(gears)
plot.comment("Pitch circles")
for gear, teeth in zip(gears, (8, 24)):
    view.pitch_circle(gear.at, teeth)
