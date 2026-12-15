"""A tree on a hill, sculpted from strokes and blobs, shaded like an engraving.

Run: uv run --extra preview --extra sculpt svg2hpgl draw examples/sculpt-tree.py
A plotter cannot hide lines, so shapes in front are subtracted from the shapes behind them.
"""

from svg2hpgl import Plot
from svg2hpgl import sculpt as s

plot = Plot(180, 200)
plot.pen(2, color="#2f5d3a", width=0.18)  # Leaves
plot.pen(3, color="#6b4a2b", width=0.18)  # Bark
plot.pen(4, color="#777777", width=0.18)  # Ground and sky

canopy = s.smooth_union(
    *(s.circle(c, r) for c, r in (((60, 120), 20), ((85, 132), 26), ((116, 126), 22),
                                  ((101, 152), 22), ((70, 147), 20), ((131, 146), 16),
                                  ((88, 164), 16))),
    k=8,
).wobble(1.6, 9, seed=3)
trunk = s.stroke([(90, 18), (91, 50), (88, 80), (90, 104)], [17, 12.5, 10, 8])
roots = s.stroke([(88, 24), (72, 17), (62, 15)], [9, 4, 2]) | s.stroke(
    [(92, 23), (108, 16), (119, 14)], [9, 4, 2]
)
branches = (
    s.stroke([(89, 78), (68, 103), (54, 117)], [7, 4, 2.5])
    | s.stroke([(90, 92), (114, 114), (128, 131)], [6, 3.5, 2])
    | s.stroke([(90, 100), (93, 132)], [6, 3])
)
wood = s.smooth_union(trunk, roots, branches, k=3)
ground = s.ellipse((90, -45), 150, 66).wobble(1.2, 14, seed=8)
sun = s.circle((150, 182), 8)

plot.comment("Canopy: wobbly blob outline with engraved contour lines inside")
plot.pen(1)
s.outline(plot, canopy)
plot.pen(2)
s.contours(plot, canopy, 1.8, 9)

plot.comment("Trunk, roots and branches below the canopy, hatched like bark")
visible_wood = wood - canopy.grow(0.8)
plot.pen(1)
s.outline(plot, visible_wood)
plot.pen(3)
s.hatch(plot, visible_wood, 0.9, 82)

plot.comment("Hill behind the trunk, lightly hatched")
visible_ground = ground - wood.grow(0.8)
plot.pen(1)
s.outline(plot, visible_ground)
plot.pen(4)
s.hatch(plot, visible_ground, 2.2, 4)

plot.comment("Sun with a ring of halo")
plot.pen(1)
s.outline(plot, sun)
plot.pen(4)
s.contours(plot, sun, 1.6, 4)
s.outline(plot, sun.grow(4).shell(0.5))

plot.comment("Caption")
plot.pen(1)
plot.text((10, 192), "TREE ON A HILL - SCULPTED, COMPILED TO HP-GL/2", size=2.6)
