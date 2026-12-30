"""Two rooms, with opening offsets measured from each wall's start."""

from x2cad import drafting as d
from x2cad.architecture import Building, Opening, Plan

model = Building(12000, 7500, (3600,))
plot, area = d.SheetSet("STUDIO", ("Ground floor",), scale=1 / 50).new(1)
layout = d.fit(plot, area, (0, 0, model.width, model.depth), scale=1 / 50)
view = Plan(plot, layout.origin, layout.scale)
plot.comment("Envelope", id="envelope")
model.perimeter(view, south=[Opening(1500, 1000)], north=[Opening(3000, 3500, "window")])
plot.comment("Partition", id="partition")
view.wall((8000, 0), (8000, 7500), openings=[Opening(1500, 900, swing=-1)])
view.room("STUDIO", (100, 100), (7800, 7300))
view.room("STORE", (8100, 100), (3800, 7300))
view.linear((0, 0), (model.width, 0), -12)
