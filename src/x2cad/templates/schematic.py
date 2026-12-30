"""A three-stage signal path."""

from x2cad import Plot
from x2cad.drafting import cells, label
from x2cad.geometry import Frame

plot = Plot(210, 90)
plot.pen(1, width=0.4)
for i, (name, box) in enumerate(
    zip(("INPUT", "FILTER", "OUTPUT"), cells(Frame(10, 30, 190, 30), 3, 1, gap=20))
):
    plot.comment(name, id=name.lower())
    plot.rect((box.x, box.y), (box.width, box.height))
    label(plot, box, name)
    if i:
        x = box.x
        plot.line((x - 20, 45), (x, 45))
        plot.polygon([(x, 45), (x - 4, 47), (x - 4, 43)], fill=True)
