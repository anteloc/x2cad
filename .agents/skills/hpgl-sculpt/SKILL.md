---
name: hpgl-sculpt
description: 'Draw organic, irregular or artistic shapes (hands, figures, animals, trees, leaves, clouds, landscapes) as HP-GL/2 by writing Python with the svg2hpgl sculpt DSL: signed distance field shapes built from strokes and blobs, blended with smooth unions, warped with pull and wobble, and rendered as outlines, hatching or engraved contour lines on a Plot. Use when asked to draw, sketch or illustrate something that is not geometric or technical as HPGL or for a pen plotter. For exact geometry (plans, technical drawings, diagrams) use the hpgl-dsl skill instead.'
---

# Sculpt organic shapes into HP-GL/2

The sculpt DSL describes each shape as a field over the page: negative inside, zero on the outline, positive outside. You build forms the way an artist does, starting from a skeleton and adding volumes. You blend the parts like clay, warp them for character, and then choose how the plotter inks them. The result is drawn on an ordinary `Plot` from the [hpgl-dsl skill](../hpgl-dsl/SKILL.md). Pens, `plot.comment`, text, the `draw` loop and the summary warnings work exactly as described there.

Use **hpgl-dsl** for anything exact, such as dimensions, straight walls or labels. Use **sculpt** for anything organic. Both can go in one drawing, on the same `plot`.

## The loop

```sh
uv run --extra preview --extra sculpt svg2hpgl draw name.py
```
View `name.png` and `name-grid.png`, fix the script and run it again. The grid labels page millimeters with Y up, which is the same coordinate system as the shapes.

For engineering drawings, combine sculpted outlines with the [hpgl-drafting skill](../hpgl-drafting/SKILL.md), as the Porsche 911 example does for its body shells.

Give each part its own `plot.comment(..., id="part")`. You can then render one part over the faded page, or alone, and `draw` lists the parts each fix changed. See [Fix one part at a time](../hpgl-dsl/SKILL.md#fix-one-part-at-a-time).

## Building a form

1. **Skeleton.** Run `stroke` through joint points for every limb, finger, branch or neck, with one diameter per joint, tapering toward the tips. Read the joint positions off the grid preview.
2. **Volumes.** Use `ellipse`, `circle`, `box(round=...)` or `polygon` for the masses: palm, torso, head, canopy blobs.
3. **Blend.** `smooth_union(*parts, k=...)` joins the parts with fillets. Use a large `k` (8–12) for soft joins such as a wrist into a forearm, or a canopy, and a small `k` (2–4) where gaps must stay open, such as between fingers. Nest unions to give each join its own `k`.
4. **Cut.** `a - b` removes, `a & b` keeps the overlap. For example, `& box(...)` cuts a forearm off straight.
5. **Character.** `.pull(at, by, radius)` drags the material at `at` by the vector `by`, fading out over `radius`: point it outward for a bulge, inward for a dent. Keep `|by|` well under `radius`, or the field folds into stray islands. `.wobble(amount, size, seed)` makes edges hand-made; 1–2 mm over a size of 8–15 works for foliage and terrain.
6. **Occlusion.** A plotter draws every line. To show one shape in front of another, draw the back shape minus the front one: `back - front.grow(0.8)` leaves a small ink gap.

## API (`from svg2hpgl import sculpt as s`)

| Call | Makes |
| --- | --- |
| `s.circle(c, r)`, `s.ellipse(c, rx, ry, angle=0)` | Round masses |
| `s.box(c, (w, h), round=0, angle=0)` | Rectangle with rounded corners |
| `s.polygon(points, round=0)` | Any closed polygon |
| `s.capsule(a, b, ra, rb)` | Tapered, rounded stick |
| `s.stroke(points, widths)` | Brush stroke through joints; `widths` is one diameter or one per point |
| `s.union(*shapes)`, `a \| b`, `a & b`, `a - b` | Union, intersection, difference |
| `s.smooth_union(*shapes, k=4)` | Union blended over about `k` mm |
| `.move(dx, dy)`, `.rotate(deg, about)`, `.scale(f, about)` | Transforms |
| `.grow(r)`, `.shell(t)` | Offset outward (inward if negative), or a band `t` wide on the outline |
| `.pull(at, by, radius)`, `.wobble(amount, size, seed)` | Local drag, smooth noise warp |
| `s.outline(plot, shape)` | Ink the outlines with the current pen |
| `s.hatch(plot, shape, spacing, angle=0, cross=False)` | Parallel lines inside, holes excluded |
| `s.contours(plot, shape, spacing, count)` | Engraved lines inside, `spacing` mm apart |

Outlines are traced from a 0.25 mm grid, so curves become dense polylines. Shapes may extend past the page edge, and the page border is never inked. Half a pen width still shows up as a small `WARNING` in the summary.

## Example

```python
from svg2hpgl import Plot
from svg2hpgl import sculpt as s

plot = Plot(120, 160)
palm = s.box((60, 66), (46, 50), round=16)
index = s.stroke([(45, 86), (42, 100), (40.5, 110), (39.5, 118)], [10, 9, 8.2, 7.6])
forearm = s.stroke([(60, 42), (60, 0)], [34, 31])
hand = s.smooth_union(s.smooth_union(palm, forearm, k=10), index, k=3.5) & s.box((60, 84), (120, 152))
plot.comment("Hand outline and hatching")
s.outline(plot, hand)
plot.pen(2, color="#555555", width=0.18)
s.hatch(plot, hand, 1.2, 35)
```

See [examples/sculpt-hands.py](../../../examples/sculpt-hands.py). It compares this method with deforming an ellipse by pulls alone, which gives cone-shaped fingers and needs many coupled fixes. Also see [examples/sculpt-tree.py](../../../examples/sculpt-tree.py) for strokes, wobbly blobs, contour shading and occlusion.
