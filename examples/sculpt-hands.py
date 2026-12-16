"""Bake-off: the same hand built two ways with the sculpt DSL.

A: one ellipse shaped only by pulls (out) and pushes (in).
B: a palm, finger strokes through joint points and a forearm, blended with smooth unions.
Run: uv run --extra preview --extra sculpt svg2hpgl draw examples/sculpt-hands.py
"""

import math

from svg2hpgl import Plot
from svg2hpgl import sculpt as s

plot = Plot(240, 175)


def extend(shape, base, direction, length, radius):
    """Pull a protrusion out of the outline at `base` in short steps along `direction`."""
    ux, uy = direction
    norm = math.hypot(ux, uy)
    ux, uy = ux / norm, uy / norm
    step = radius * 0.7
    for i in range(math.ceil(length / step)):
        at = (base[0] + ux * step * i, base[1] + uy * step * i)
        shape = shape.pull(at, (ux * step, uy * step), radius)
    return shape


def hand_a():
    hand = s.ellipse((60, 62), 25, 30)
    for base, direction, length in (((44, 85), (-0.15, 1), 36), ((55, 91.4), (0, 1), 42),
                                    ((66, 91.1), (0.1, 1), 38), ((77, 84), (0.25, 1), 28)):
        hand = extend(hand, base, direction, length, 5.5)
    for x, y, depth in ((49.5, 94, 5), (60.5, 97, 5), (71.5, 94, 4.5)):
        hand = hand.pull((x, y), (0, -depth), 5.5)  # Push the gaps between fingers in
    hand = extend(hand, (36, 52), (-1, 0.25), 12, 7.5)  # Thumb out to the side...
    hand = extend(hand, (24, 55), (-0.35, 1), 20, 6.5)  # ...then up
    return extend(hand, (60, 32), (0, -1), 20, 17)  # Wrist


FINGERS = {  # Joint points from knuckle to tip, and diameters at each joint
    "index": ([(45, 86), (42, 100), (40.5, 110), (39.5, 118)], [10, 9, 8.2, 7.6]),
    "middle": ([(55, 89), (55, 105), (55, 116), (55, 126)], [10.4, 9.4, 8.6, 8]),
    "ring": ([(66, 88), (68, 103), (69, 113), (70, 121)], [10, 9, 8.4, 7.8]),
    "little": ([(76, 82), (79, 94), (81, 102), (82.5, 108)], [8.8, 8, 7.2, 6.8]),
    "thumb": ([(40, 52), (31, 60), (25, 68), (21, 75)], [14, 11, 9.6, 8.6]),
}


def hand_b():
    palm = s.box((60, 66), (46, 50), round=16)
    fingers = [s.stroke(points, widths) for points, widths in FINGERS.values()]
    forearm = s.stroke([(60, 42), (60, 0)], [34, 31])
    body = s.smooth_union(palm, forearm, k=10)
    return s.smooth_union(body, *fingers, k=3.5) & s.box((60, 84), (120, 152))


plot.pen(2, color="#555555", width=0.18)
for x, name, hand, caption in (
    (0, "A", hand_a(), "A: ELLIPSE + PULLS/PUSHES"),
    (120, "B", hand_b().move(120, 0), "B: STROKES + SMOOTH UNION"),
):
    plot.comment(f"Hand {name}: outline")
    plot.pen(1)
    s.outline(plot, hand)
    plot.comment(f"Hand {name}: hatching")
    plot.pen(2)
    s.hatch(plot, hand, 1.2, 35)
    plot.comment(f"Hand {name}: caption")
    plot.pen(1)
    plot.text((x + 60, 145), caption, size=3.5, anchor="center")
