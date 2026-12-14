---
name: fill-and-stroke
description: 'SVG fill, stroke and marker painting: fill, fill-rule (nonzero, evenodd), fill-opacity, stroke, stroke-width, stroke-linecap, stroke-linejoin, stroke-miterlimit, stroke-dasharray, stroke-dashoffset, stroke-opacity, paint-order, context-fill/context-stroke, marker-start/mid/end and the marker element (markerWidth, refX, orient), color-interpolation, shape-rendering, plus how stroke geometry, line joins and caps, dashing and marker placement work. Use when rendering or converting fills and strokes, applying dash patterns, or placing markers at path vertices.'
---

# Fill, Stroke, Markers and Paint Order

Properties and algorithms that decide what gets painted for shapes and text: `fill`, `stroke` and their opacity/width/cap/join/dash properties, the stroke shape algorithm, the ‘marker’ element and vertex markers, `paint-order`, `color-interpolation` and rendering hints. Use it to render or convert fills and strokes, to apply dash patterns, or to place markers. Paint server elements (gradients, patterns) are in [gradients-and-patterns](../gradients-and-patterns/SKILL.md).

## Specifying paint (`<paint>`)

`<paint> = none | <color> | <url> [none | <color>]? | context-fill | context-stroke`

| Value | Meaning |
|---|---|
| `none` | no paint in this layer |
| `<color>` | solid color; all CSS Color 3 syntaxes must work (`rgb()`, `rgba()`, `hsl()`, `hsla()`, extended keywords, `currentColor`) |
| `<url> [fallback]?` | reference to a paint server (‘linearGradient’, ‘radialGradient’, ‘pattern’). The optional `none` or `<color>` fallback is used if the reference does not exist or is not a paint server. Without a fallback an invalid reference paints **nothing** (SVG 1.1 made it an error). |
| `context-fill`, `context-stroke` | the `fill` / `stroke` paint of the **context element**: the element referencing the ‘marker’ (for content rendered as a marker), or the ‘use’ element (for content instantiated by it); otherwise no context element and **no paint**. Paint servers referenced this way use the context element's coordinate space and bounding box, so gradients stay continuous from shape to markers. Context references are recursive. |

Multiple paint layers were deferred to CSS Fill and Stroke Level 3 (not in SVG 2).

The `color` property (CSS Color 3) only provides the `currentColor` value for `fill`, `stroke`, `stop-color`, `flood-color` and `lighting-color`.

## Fill properties

| Property | Values | Initial | Notes |
|---|---|---|---|
| `fill` | `<paint>` | `black` | inherited; applies to shapes and text content elements |
| `fill-rule` | `nonzero` \| `evenodd` | `nonzero` | inherited, discrete |
| `fill-opacity` | `<number>` \| `<percentage>` | `1` | inherited; clamped to [0,1] |

- Fill area = everything inside the outline per `fill-rule`, **including the zero-width outline**. Open subpaths are filled as if closed with an extra closepath (so ‘polyline’ and open ‘path’ subpaths fill).
- `nonzero`: cast a ray from the point; +1 per crossing left to right, −1 per crossing right to left; zero means outside. `evenodd`: odd crossing count means inside. If a segment is tangent to or coincides with the ray, choose another ray.

## Stroke properties

Stroking starts at the same point the element's geometry starts (for ‘path’: the first moveto point). Distance-dependent properties use the standard distance-along-path algorithm (see [paths](../../geometry/paths/SKILL.md)).

| Property | Values | Initial | Notes |
|---|---|---|---|
| `stroke` | `<paint>` | `none` | inherited |
| `stroke-opacity` | number/percentage | `1` | clamped to [0,1] |
| `stroke-width` | `<length-percentage>` \| `<number>` | `1px` | percentage of the normalized viewport diagonal; `0` paints no stroke; **negative is invalid**; a number is user units |
| `stroke-linecap` | `butt` \| `round` \| `square` | `butt` | |
| `stroke-linejoin` | `miter` \| `round` \| `bevel` | `miter` | |
| `stroke-miterlimit` | `<number>` | `4` | negative invalid and ignored; any miter exceeds a limit between 0 and 1 |
| `stroke-dasharray` | `none` \| `<dasharray>` | `none` | |
| `stroke-dashoffset` | `<length-percentage>` \| `<number>` | `0` | |

All are inherited and apply to shapes and text content elements.

- A subpath that is only a moveto is never stroked. Other zero-length subpaths (`M 10,10 L 10,10`, `M 30,30 Z`) are not stroked with `butt` caps.
- **Caps** apply to the ends of open subpaths and to zero-length subpaths (open or closed). `butt`: no extension (zero-length subpath draws nothing). `round`: half-circle of diameter `stroke-width` at each end (zero-length: a full circle). `square`: rectangle of width `stroke-width` and length `stroke-width/2` at each end (zero-length: a square of side `stroke-width`, aligned to the tangent at that point).
- **Joins**: `miter` extends the outer edges to their intersection; `round` is a circular sector centered on the join point; `bevel` is the triangle between the two stroked segments. A closed subpath (with `Z`) is joined at its start/end; an open one that merely returns to its start gets caps instead.
- **Miter length** = `stroke-width / sin(θ/2)` where `θ` is the angle between segment tangents (independent of curvature). If `miterlength / stroke-width` (that is, `1/sin(θ/2)`) exceeds `stroke-miterlimit`, the join falls back to `bevel`.
- **Dash array**: comma/whitespace-separated `<number>`/`<length-percentage>`; alternating dash, gap, dash, gap … ; an **odd count is repeated** to make it even (`5,3,2` is `5,3,2,5,3,2`). The pattern repeats along each subpath and **restarts at every subpath**. Any negative value makes the property invalid; all-zero values give a solid line. Interpolation: if either side is `none`/invalid, discrete; otherwise repeat both lists to equal length and interpolate item by item.
- **Dash offset**: distance into the pattern at the path start. A negative offset `o` acts as `d = s − (|o| mod s)` where `s` is the sum of the dash array values.
- ‘pathLength’ (or `path-length`) scales dash and gap lengths and the dash offset: each length is interpreted relative to the author's length.

### Computing the stroke shape (ideal algorithm)

Text strokes are computed per text chunk. UAs may deviate for performance; very tight curves can differ across platforms.

1. If `stroke-width > 0`: `scale = authorlength / length` when ‘pathLength’ is present (and not text), else 1.
2. For each subpath of the equivalent path, get its **dash positions** (below); for each pair `<start, end>` (scaled by `scale`): the dash is the set of points within `stroke-width` (as the spec words it) of the path, measured along the perpendicular at each distance between `start` and `end`; add the starting cap at `start`, the ending cap at `end`, and the line join shape at each segment boundary strictly between them. The stroke shape is the union of all dashes.

**Dash positions** for a subpath of length `pathlength`:

1. `dashes` = dasharray in user units, repeated to even length; `none` gives the single value 0.
2. `sum` = total; if `sum = 0` return the single pair `<0, pathlength>`.
3. `offset`: if negative, `offset = sum − |offset|`; then `offset = offset mod sum`.
4. `index` = smallest integer with `sum(dashes[0..index]) ≥ offset`; `dashlength = min(sum(dashes[0..index]) − offset, pathlength)`; if `index` is even append `<0, dashlength>`; `position = dashlength`.
5. While `position < pathlength`: `index = (index + 1) mod count`; `dashlength = min(dashes[index], pathlength − position)`; if `index` is even append `<position, position + dashlength>`; `position += dashlength`.

**Line join shape** at the end of a segment (point `P`): empty if the unit tangents are equal. Otherwise offset the two tangent lines by `stroke-width/2` on the side opposite to the smaller angle; `P1`, `P2` are the nearest points to `P` on those offset lines and `P3` their intersection. `bevel` = triangle `P P1 P2`. `round` = bevel plus a circular sector of diameter `stroke-width` centered on `P` between `P1` and `P2`. `miter` = bevel plus triangle `P1 P2 P3`, but if `1/sin(θ/2) > stroke-miterlimit` return just the bevel.

**Cap shapes** at a dash start/end: `butt` empty; `round` semicircle of diameter `stroke-width` whose straight edge is perpendicular to the subpath at that position; `square` rectangle `stroke-width` by `stroke-width/2` extending outward from that position along the path direction.

## `vector-effect: non-scaling-stroke`

The stroke outline is computed in the "host" coordinate space (viewport coordinate system of the furthest ancestral SVG viewport) instead of user space: transform the path into host space, stroke there, transform the outline back, and fill it with the stroke paint in user space. Other `vector-effect` values: [coordinate-systems](../../coordinate-systems/SKILL.md).

## Markers

A marker is graphics painted at vertices of a shape. SVG 2 supports vertex markers only (new: on all shapes, not just ‘path’/‘line’/‘polyline’/‘polygon’). Markers on one element paint in order: `marker-start`, then `marker-mid` markers along the path, then `marker-end`.

### Properties

`marker-start`, `marker-mid`, `marker-end`: `none | <marker-ref>` (`<marker-ref> = <url>`), initial `none`, discrete, URLs made absolute. An invalid reference draws no marker. The `marker` shorthand sets all three to the same value.

- Positions use the shape's **equivalent path**. `marker-start` goes on the first vertex of the whole path data only; `marker-end` on the final vertex of the whole path data only; `marker-mid` on every other vertex (including closing vertices of subpaths).
- For shapes other than ‘polyline’ and ‘path’ the last vertex equals the first, so with both start and end set, **two markers** are painted on that vertex. For each closed subpath in ‘path’ data the first and last vertices coincide, so markers stack there (e.g. `marker-mid` over `marker-start`).

### The ‘marker’ element

Container, never-rendered element (UA stylesheet `display: none`, important; still referenceable even when `display: none` is on it or an ancestor). Same content model as ‘g’ (children inherit nothing from the referencing element).

| Attribute | Value | Initial | Meaning |
|---|---|---|---|
| ‘markerUnits’ | `strokeWidth` \| `userSpaceOnUse` | `strokeWidth` | coordinate system for markerWidth/Height and contents: `strokeWidth` scales by the painted stroke width (after transforms that affect it, so `non-scaling-stroke` makes markers non-scaling too) |
| ‘markerWidth’, ‘markerHeight’ | `<length-percentage>` \| `<number>` | `3` | size of the marker viewport; 0 renders nothing; negative is an error |
| ‘viewBox’, ‘preserveAspectRatio’ | as usual | | fitting of contents into the viewport |
| ‘refX’, ‘refY’ | `<length-percentage>` \| `<number>` \| `left\|center\|right` / `top\|center\|bottom` | `0` | the reference point placed at the marker position, in marker-content coordinates after viewBox/preserveAspectRatio; percentages are of the viewBox width/height; keywords = 0%, 50%, 100% |
| ‘orient’ | `auto` \| `auto-start-reverse` \| `<angle>` \| `<number>` | `0` | `<number>` is degrees; animatable (non-additive) |

`orient`: `auto` points the marker's +x along the path direction (see [paths](../../geometry/paths/SKILL.md) for directionality); `auto-start-reverse` is `auto` rotated 180° when placed by `marker-start` (one arrowhead works at both ends); an angle is measured between the shape's +x axis and the marker's +x axis.

### Rendering a marker

- Auto orientation: at the start or end of an **open** subpath use the path direction; elsewhere use the direction halfway between the end direction of the preceding segment and the start direction of the following segment.
- For each marker instance build a temporary coordinate system: rotate per `orient`; scale by `stroke-width` if `markerUnits=strokeWidth`; apply `viewBox`/`preserveAspectRatio`; if `overflow` clips (UA default `hidden`) clip at the marker viewport bounds.
- Conceptually the marker contents are deep-cloned into a non-exposed tree per instance; selectors cannot match the clones. Properties do **not** inherit from the referencing element; use `context-fill`/`context-stroke` on marker content to match it (e.g. an arrowhead that takes each path's stroke color).
- Markers are not interactive (no events dispatched to them).
- Markers on zero-length segments: see [paths](../../geometry/paths/SKILL.md).

```xml
<marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5"
        markerWidth="6" markerHeight="6" orient="auto-start-reverse">
  <path d="M 0 0 L 10 5 L 0 10 z" fill="context-stroke"/>
</marker>
<path d="M 20 20 L 180 80" stroke="blue" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
```

### `SVGMarkerElement` DOM

Extends `SVGElement`, includes `SVGFitToViewBox`. Constants: `SVG_MARKERUNITS_UNKNOWN`=0, `USERSPACEONUSE`=1, `STROKEWIDTH`=2; `SVG_MARKER_ORIENT_UNKNOWN`=0, `AUTO`=1, `ANGLE`=2, `AUTO_START_REVERSE`=3. Members: `refX`, `refY`, `markerWidth`, `markerHeight` (`SVGAnimatedLength`), `markerUnits` and `orientType` (`SVGAnimatedEnumeration`), `orientAngle` (`SVGAnimatedAngle`), `orient` (`DOMString`), `setOrientToAuto()`, `setOrientToAngle(SVGAngle)`.

## `paint-order`

`paint-order: normal | [ fill || stroke || markers ]`, initial `normal` (= fill, stroke, markers), discrete. Listed keywords paint first in the given order; omitted ones follow in default order, so `paint-order: stroke` equals `stroke fill markers`. New in SVG 2, mainly to paint text strokes below the fill.

## `color-interpolation`

`auto | sRGB | linearRGB`, initial `sRGB`, discrete. Chooses the color space for gradient stop interpolation, color animation, and compositing/blending of graphics. `auto` lets the UA pick. Conversion sRGB to linear: `C/12.92` if `C ≤ 0.04045`, else `((C + 0.055)/1.055)^2.4`. When a child blends into a background the **child's** value decides. For gradients using `href`, the value of the gradient directly referenced by `fill`/`stroke` is used. Filters use `color-interpolation-filters` instead.

## Rendering hints

| Property | Values (initial `auto`) | Meaning |
|---|---|---|
| `shape-rendering` | `auto` \| `optimizeSpeed` \| `crispEdges` \| `geometricPrecision` | speed vs crisp edges vs precision for paths and basic shapes (`auto` favours geometric precision) |
| `text-rendering` | `auto` \| `optimizeSpeed` \| `optimizeLegibility` \| `geometricPrecision` | tradeoffs for text |
| `image-rendering` | `auto` \| `optimizeQuality` \| `optimizeSpeed` | resampling: at least nearest neighbor; `auto` and `optimizeQuality` at least bilinear (high-quality viewers must use at least bilinear for `auto`); resample in truecolor |

`will-change` (CSS Will Change) applies to all graphics elements as a hint; `scroll-position` has no effect. It replaces SVG Tiny 1.2 `buffered-rendering`.

## Source docs

Verbatim copies, for details not covered above:

- [painting.md](references/painting.md)
