---
name: geometry
description: 'SVG geometry: the geometry properties (x, y, width, height, cx, cy, r, rx, ry) and the two ways SVG defines shape outlines, path data and basic shapes. Use when you need to turn any SVG graphics element into outline geometry; pick the paths or basic-shapes subskill for the details.'
---

# SVG Geometry

Every SVG graphic with an outline is described by an **equivalent path**: the path itself for ‘path’, or the path the spec defines for each basic shape. This skill covers the **geometry properties** that position and size elements (`x`, `y`, `width`, `height`, `cx`, `cy`, `r`, `rx`, `ry`); the outline vocabularies are in the subskills.

## Where to go

| Need | Open |
|---|---|
| Path data grammar, commands, arcs, path length | [paths](paths/SKILL.md) |
| ‘rect’, ‘circle’, ‘ellipse’, ‘line’, ‘polyline’, ‘polygon’ | [basic-shapes](basic-shapes/SKILL.md) |
| Units, percentages, viewBox | [coordinate-systems](../coordinate-systems/SKILL.md) |

## Geometry properties

They describe position and dimension of ‘circle’, ‘ellipse’, ‘rect’, ‘image’, ‘foreignObject’ and ‘svg’. All are non-inherited, visual, animated by computed value, with computed value an absolute length or percentage.

| Property | Value | Initial | Applies to | Percentage basis |
|---|---|---|---|---|
| `cx` | `<length-percentage>` | 0 | ‘circle’, ‘ellipse’ | viewport width |
| `cy` | `<length-percentage>` | 0 | ‘circle’, ‘ellipse’ | viewport height |
| `r` | `<length-percentage>` | 0 | ‘circle’ | normalized viewport diagonal |
| `rx` | `<length-percentage>` \| `auto` | `auto` | ‘ellipse’, ‘rect’ | viewport width |
| `ry` | `<length-percentage>` \| `auto` | `auto` | ‘ellipse’, ‘rect’ | viewport height |
| `x` | `<length-percentage>` | 0 | ‘svg’, ‘rect’, ‘image’, ‘foreignObject’ | viewport width |
| `y` | `<length-percentage>` | 0 | ‘svg’, ‘rect’, ‘image’, ‘foreignObject’ | viewport height |
| `width`, `height` | CSS sizing (`auto` or length-percentage) | `auto` | see below | viewport width / height |

(‘use’ and ‘symbol’ also take `x`, `y`, `width`, `height`; see [document-structure](../document-structure/SKILL.md).)

### Negative values

A negative value never makes the element erroneous; it is treated as the property's initial value, except for `cx`/`cy`/`x`/`y`, which accept negatives.

| Property | Negative allowed | Effect |
|---|---|---|
| `cx`, `cy` | yes | translates the shape; rendering continues |
| `r` | no | computes to 0; a ‘circle’ with `r` = 0 is **not rendered** |
| `rx`, `ry` | no | resolved as `auto`: the other radius's used value, or 0 if that is also `auto`/negative; an ‘ellipse’ with a resolved radius of 0 is not rendered |
| `width`, `height` | no | resolved as `auto` per the table below |

### `rx` / `ry` auto

When `rx` is `auto` its used value equals the used `ry` (a circular arc); if both are `auto` the used value is 0. For ‘rect’, the used `rx` is never more than 50% of the used `width`, and the used `ry` never more than 50% of the used `height`. `auto` for ‘ellipse’ radii is new in SVG 2 (matching ‘rect’).

### `width` and `height`

- CSS `width`/`height` size ‘rect’, ‘image’, ‘foreignObject’ and the **outermost** ‘svg’ (all also have presentation attributes), and lay out embedded HTML elements. `min-*`/`max-*` can constrain the used value.
- Nested ‘svg’, ‘use’ and ‘symbol’ have `width`/`height` as XML attributes only; same-named CSS properties are ignored on them.

| Element | `auto` is treated as |
|---|---|
| ‘svg’ | `100%` |
| ‘image’ | computed from the image's intrinsic dimensions and aspect ratio (CSS Default Sizing Algorithm); new in SVG 2 |
| all others | `0` (e.g. a ‘foreignObject’ does not shrink-wrap its content) |

## Subskills

Read the one that matches your task:

- [paths](paths/SKILL.md): The SVG path element and path data: the 'd' property, the full command set (M m L l H h V v C c S s Q q T t A a Z z), the path data grammar and error handling, implicit commands, reflected control points, zero-length segments, path directionality, pathLength, SVGPathElement/SVGGeometryElement (getTotalLength, getPointAtLength), plus implementation notes on elliptical arc endpoint/center parameterization, out-of-range radii and numeric precision. Use when parsing path data, converting arcs to Beziers, flattening curves to polylines, or computing path length or bounding boxes.
- [basic-shapes](basic-shapes/SKILL.md): SVG basic shapes: rect (x, y, width, height, rx, ry and corner rounding rules), circle, ellipse, line, polyline, polygon and their 'points' syntax, the equivalent-path definitions for each shape, and the SVGRectElement, SVGCircleElement, SVGEllipseElement, SVGLineElement, SVGPolylineElement, SVGPolygonElement interfaces. Use when converting shapes to path data or polylines, resolving rx/ry auto and percentage values, or determining each shape's geometry.

## Source docs

Verbatim copies, for details not covered above:

- [geometry.md](references/geometry.md)
