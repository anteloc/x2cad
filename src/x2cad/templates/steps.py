"""Progressive top views in LDraw units."""

from x2cad import Plot
from x2cad import bricks as b
from x2cad import drafting as d
from x2cad.geometry import Frame

layers = [
    [b.part("3003", (x, -24, 0), "red") for x in (-20, 20)],
    [b.part("3001", (0, -48, 0), "blue")],
]
plot = Plot(420, 180)
d.pens(plot)
build = []
for i, (layer, box) in enumerate(zip(layers, d.cells(Frame(20, 35, 380, 130), len(layers), 1)), 1):
    build.extend(layer)
    plot.comment(f"Step {i}")
    view = b.fit(plot, box, build, "top", scale=5)
    view.draw(build, fill=True)
    plot.pen(1)
    plot.text((box.x, 15), f"STEP {i}")
