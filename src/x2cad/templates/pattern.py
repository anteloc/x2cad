"""Nested diamonds on a regular grid."""

from x2cad import Plot
from x2cad.drafting import array

plot = Plot(210, 150)
plot.pen(1, width=0.4)
for i, (x, y) in enumerate(array((30, 30), 6, 4, (30, 30))):
    plot.comment(f"Tile {i}", id=f"tile-{i}")
    for r in (4, 9, 14):
        plot.polygon([(x - r, y), (x, y + r), (x + r, y), (x, y - r)])
