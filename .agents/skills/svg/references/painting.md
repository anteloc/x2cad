# Fill, Stroke, Markers and Paint Order

Use this to render or convert fills and strokes, to apply dashes, or to place markers. Chapter 13 is `references/docs/painting.md`. Gradients and patterns are a separate topic.

## Paint values (§13.2–13.3)

- `<paint>` is one of `none`, a `<color>`, `url(#server) [none|<color>]`, `context-fill` or `context-stroke`.
- An **invalid server reference without a fallback paints nothing**. SVG 1.1 treated it as an error.
- Colors use the CSS Color 3 syntaxes, including `currentColor`, which takes its value from the `color` property.
- `context-fill`/`context-stroke` take the paint of the **context element**: the shape referencing a marker, or the ‘use’ instancing content. Without a context element they paint nothing.

## Fill (§13.4)

| Property | Initial | Notes |
|---|---|---|
| `fill` | black | applies to shapes and text, inherited |
| `fill-rule` | nonzero | `evenodd` counts crossings. The ray rules are in §13.4.2 |
| `fill-opacity` | 1 | clamped to 0..1 |

**Open subpaths are filled as if closed**, so a ‘polyline’ with a fill paints its interior. Converters that drop fill on open paths get this wrong.

## Stroke (§13.5)

| Property | Initial | Notes |
|---|---|---|
| `stroke` | none | |
| `stroke-width` | 1px | % of the normalized diagonal. 0 means no stroke, and negative is invalid |
| `stroke-linecap` | butt | `round`, `square` |
| `stroke-linejoin` | miter | `round`, `bevel` (this snapshot has no `miter-clip` or `arcs`) |
| `stroke-miterlimit` | 4 | a join falls back to bevel when 1/sin(θ/2) exceeds it |
| `stroke-dasharray` | none | dash, gap… An **odd list is repeated** (`5,3,2` → `5,3,2,5,3,2`) |
| `stroke-dashoffset` | 0 | the start position in the pattern. Negative offsets wrap |

- The stroke is **centered** on the path, with half its width on each side.
- Dashes **restart at every subpath**. Any negative dash value invalidates the property, and all zeros mean solid.
- `pathLength` scales the dash lengths and the offset.
- Caps apply at the ends of open subpaths and to **zero-length subpaths**: `round` paints a dot and `square` a square, while `butt` paints nothing. A subpath that is only a moveto is never stroked.
- A subpath closed with `Z` gets a **join** at its start. One that merely returns to its start gets two **caps**.
- The exact stroke-outline, dash-position, join and cap algorithms are in §13.5.7. Use them to turn strokes into fill outlines, for example for plotters with fixed pen widths.
- `vector-effect: non-scaling-stroke` (§13.6) strokes in the host viewport space, so the width ignores transforms.

## Markers (§13.7)

- **Vertex markers only**, and in SVG 2 they work on **all shapes**, using the equivalent path.
- `marker-start` goes on the first vertex of the whole path data, `marker-end` on the last, and `marker-mid` on every other vertex. `marker` sets all three.
- On rect, circle, ellipse and polygon the last vertex is the first, so start and end markers **both** draw there. Closed subpaths in a ‘path’ also stack markers.
- ‘marker’ attributes:
  - `markerUnits` is `strokeWidth` (default, scales with the stroke) or `userSpaceOnUse`.
  - `markerWidth`/`markerHeight` default to 3. Zero renders nothing.
  - `refX`/`refY` set the anchor, in content coordinates after the viewBox.
  - `orient` is `auto`, `auto-start-reverse` (one arrowhead that works at both ends) or an angle (default 0).
- At interior vertices, `auto` uses the bisector of the incoming and outgoing directions. Direction rules are in the paths chapter (§9.4).
- Marker content **does not inherit** from the referencing shape. Use `context-stroke` to make an arrowhead match its line.
- Content is clipped to the marker viewport by the user agent's `overflow: hidden`. Markers get no events.
- Render steps: §13.7.4. DOM: `SVGMarkerElement` (§13.12).

## Order and other properties

- `paint-order` (§13.8) is `normal` (fill, stroke, markers) or a list. Missing items follow in default order, so `paint-order: stroke` paints the stroke under the fill.
- `color-interpolation` (§13.9) is `sRGB` by default, or `linearRGB`. It sets the color space for gradients, animation and compositing, and the formula is given there.
- The hints `shape-rendering`, `text-rendering` and `image-rendering` (§13.10) trade speed, crispness and precision. `crispEdges` may turn off anti-aliasing and nudge line positions and widths.

## Source docs

- `references/docs/painting.md`
