"""Two orthographic projections of a build123d assembly."""

from build123d import Box, Cylinder, Pos

from x2cad import cad
from x2cad import drafting as d

base = Box(120, 60, 10)
boss = Pos(0, 0, 15) * Cylinder(18, 20)
plot, area = d.SheetSet("BOSS AND BASE", ("Assembly",)).new(1)
for look, box in zip(("top", "front"), d.cells(area, 1, 2)):
    plot.comment(look.title(), id=look)
    view = d.fit(plot, box, (-60, -30, 60, 30), scale=1)
    cad.view(view, [base, boss], look)
