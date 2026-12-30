"""A mounting plate with a drilled pattern."""

from x2cad import drafting as d

plot, area = d.SheetSet("MOUNTING PLATE", ("Front",), scale=2).new(1)
view = d.fit(plot, area, (0, 0, 120, 60), scale=2)
plot.comment("Plate", id="plate")
plot.rect(view(0, 0), (view.length(120), view.length(60)))
plot.comment("Drill pattern", id="holes")
for center in d.array((15, 15), 2, 2, (90, 30)):
    plot.circle(view(center), view.length(5))
plot.comment("Dimensions", id="dimensions")
view.linear((0, 0), (120, 0), -12)
view.linear((0, 0), (0, 60), 12)
