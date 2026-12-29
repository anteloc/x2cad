# Basic Shapes and Geometry Properties

Each basic shape is defined as an **equivalent path**. Converting a shape to path data or to a polyline means building exactly that path. Chapter 10 (shapes) is `references/docs/shapes.md`, and chapter 7 (geometry properties) is `references/docs/geometry.md`.

## Equivalent paths (§10.2–10.7)

All values are used values in user units. Arcs use `A rx ry 0 0 1`: rotation 0, large-arc 0, sweep 1.

| Element | Path | Not rendered when |
|---|---|---|
| ‘rect’ | `M x+rx,y H x+w−rx A… x+w,y+ry V y+h−ry A… x+w−rx,y+h H x+rx A… x,y+h−ry V y+ry A… x+rx,y Z`. The arcs appear only if **both** rx and ry are > 0 | width or height is 0 |
| ‘circle’ | `M cx+r,cy`, then four arcs through (cx,cy+r), (cx−r,cy), (cx,cy−r) and back, then `Z`. It starts at **3 o'clock** and runs clockwise | r is 0 |
| ‘ellipse’ | the same with rx and ry | a resolved radius is 0 |
| ‘line’ | `M x1,y1 L x2,y2` | never, but it is **never filled** |
| ‘polyline’ | `M` to the first point, `L` to each further point | `points` is none |
| ‘polygon’ | the polyline path plus `Z` | `points` is none |

- The final `Z` of rect, circle and ellipse draws a zero-length line, which changes neither fill nor stroke. Markers on these shapes follow the painting chapter's vertex rules.
- `points` is `[<number>+]#` in user units. It is an attribute only, not CSS, and so are `x1 y1 x2 y2`.
- An **odd number of coordinates** is an error handled like a bad path. For ‘polyline’ the spec says to drop the last odd coordinate and render the rest. The polygon section only says "error".

## rect corners (§10.2)

1. If both `rx` and `ry` are `auto`, or either is 0, there is no rounding.
2. An `auto` radius takes the other radius's absolute value. Percentages resolve against the **used** width (rx) or height (ry).
3. Clamp rx to width/2 and ry to height/2.

Corners are always symmetric, so use a ‘path’ for uneven ones.

## Geometry properties (chapter 7)

| Property | Applies to | Initial | % of |
|---|---|---|---|
| `cx`, `cy` | circle, ellipse | 0 | viewport width / height |
| `r` | circle | 0 | normalized diagonal |
| `rx`, `ry` | ellipse, rect | auto | viewport width / height |
| `x`, `y` | svg, rect, image, foreignObject | 0 | viewport width / height |
| `width`, `height` | CSS sizing: rect, image, foreignObject, outermost svg | auto | viewport width / height |

- **Negative values:** `cx cy x y` may be negative. A negative `r`, `rx`, `ry`, `width` or `height` is invalid and counts as the initial value: 0 for r, and auto for the others (§7 intro). It never puts the element in error.
- §10.2 words this as "invalid and must be ignored" for rect, which is the same outcome.
- `auto` for `width`/`height` is 100% on ‘svg’, intrinsic size on ‘image’, and **0 everywhere else**. A rect without a width does not render.
- `auto` ellipse radii are new in SVG 2. `rx="10%" ry="auto"` gives a circle sized by the viewport width.
- On nested ‘svg’, ‘use’ and ‘symbol’, `width`/`height` are attributes only. CSS properties with those names are ignored there (§7.8).

## DOM (§10.8)

`SVGRectElement`, `SVGCircleElement`, `SVGEllipseElement` and `SVGLineElement` extend `SVGGeometryElement` with `SVGAnimatedLength` members. Polyline and polygon expose `points` and `animatedPoints` as `SVGPointList`, through the `SVGAnimatedPoints` mixin.

## Source docs

- `references/docs/shapes.md`
- `references/docs/geometry.md`
