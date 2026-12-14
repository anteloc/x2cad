---
name: basic-shapes
description: 'SVG basic shapes: rect (x, y, width, height, rx, ry and corner rounding rules), circle, ellipse, line, polyline, polygon and their ''points'' syntax, the equivalent-path definitions for each shape, and the SVGRectElement, SVGCircleElement, SVGEllipseElement, SVGLineElement, SVGPolylineElement, SVGPolygonElement interfaces. Use when converting shapes to path data or polylines, resolving rx/ry auto and percentage values, or determining each shape''s geometry.'
---

# SVG Basic Shapes

The six basic shapes ‘rect’, ‘circle’, ‘ellipse’, ‘line’, ‘polyline’, ‘polygon’ are shorthand for paths. Each is **mathematically equivalent to a ‘path’** built from the commands below, which is what you use to convert a shape to path data or to a polyline. All path properties (fill, stroke, markers, clipping) apply to them. The geometry properties `x`, `y`, `cx`, `cy`, `r`, `rx`, `ry`, `width`, `height` and their negative-value rules are in [geometry](../SKILL.md); path commands are in [paths](../paths/SKILL.md).

Shape elements = ‘circle’, ‘ellipse’, ‘line’, ‘path’, ‘polygon’, ‘polyline’, ‘rect’. All are graphics, renderable and shape elements, accept ‘pathLength’ and presentation attributes, and have a content model of animation, descriptive and paint-server elements plus ‘clipPath’, ‘marker’, ‘mask’, ‘script’, ‘style’.

The equivalent paths of ‘rect’, ‘circle’ and ‘ellipse’ end with a closepath that draws a zero-length line (the previous command already ends at the start). This changes neither fill nor stroke. Marker placement on these elements follows the "Vertex markers" rules in the painting chapter ([fill-and-stroke](../../painting/fill-and-stroke/SKILL.md)), not a count of the commands listed here.

| Element | Geometry | Disabled (not rendered) when |
|---|---|---|
| ‘rect’ | `x`, `y`, `width`, `height`, `rx`, `ry` | `width` or `height` computes to 0 |
| ‘circle’ | `cx`, `cy`, `r` | `r` computes to 0 |
| ‘ellipse’ | `cx`, `cy`, `rx`, `ry` | a resolved radius is 0, or both are `auto` |
| ‘line’ | attributes `x1`, `y1`, `x2`, `y2` (default 0; `<length-percentage> \| <number>`, animatable) | never; but it has no interior, so it is **never filled** |
| ‘polyline’ | attribute `points` | `points` is the initial `(none)` (valid, renders nothing) |
| ‘polygon’ | attribute `points` | same |

`x1`…`y2` and `points` are attributes only (not CSS); a future spec may make them properties.

## ‘rect’

`x`,`y` are the left and top edges in the current user coordinate system. A negative `width`/`height` is invalid and ignored; zero disables rendering. Corner radii are symmetric on both axes; for uneven corners use a ‘path’.

### Resolving `rx` and `ry` (used values)

1. Both `auto` (also when unspecified or all invalid): `rx = ry = 0` (square corners). A computed 0 in either dimension also gives no rounding.
2. Otherwise make absolute values:
   - `rx` set (length/percentage), `ry` auto: resolve `rx` (percent of the **used width**); `ry` takes the same absolute value.
   - `ry` set, `rx` auto: resolve `ry` (percent of the **used height**); `rx` takes the same value.
   - both set: `rx` percentages resolve against width, `ry` against height, individually.
3. Clamp: `rx = min(rx, width / 2)`, `ry = min(ry, height / 2)`.

### Equivalent path

With absolute used values `x, y, width, height, rx, ry` in user units (arc = `A rx ry 0 0 1 …`: x-axis-rotation 0, large-arc 0, sweep 1; arcs only when **both** `rx > 0` and `ry > 0`):

```text
M x+rx,y
H x+width-rx
A rx ry 0 0 1 x+width,y+ry
V y+height-ry
A rx ry 0 0 1 x+width-rx,y+height
H x+rx
A rx ry 0 0 1 x,y+height-ry
V y+ry
A rx ry 0 0 1 x+rx,y
Z
```

## ‘circle’

Four quarter-circle arcs, starting at the 3 o'clock point and proceeding clockwise (before transforms). `rx = ry = r`, rotation 0, large-arc 0, sweep 1.

```text
M cx+r,cy   A r r 0 0 1 cx,cy+r   A r r 0 0 1 cx-r,cy   A r r 0 0 1 cx,cy-r   A r r 0 0 1 cx+r,cy   Z
```

## ‘ellipse’

Same construction with `rx` and `ry`:

```text
M cx+rx,cy   A rx ry 0 0 1 cx,cy+ry   A rx ry 0 0 1 cx-rx,cy   A rx ry 0 0 1 cx,cy-ry   A rx ry 0 0 1 cx+rx,cy   Z
```

An `auto` radius takes the **rect rules** (the other radius's used value) without width/height clamping. This allows a circle sized by a percentage of the viewport **width** (`rx="10%" ry="auto"`) or **height** (`rx="auto" ry="10%"`). `auto` on ellipse radii is new in SVG 2; previously an ellipse missing a radius did not render.

## ‘line’

```text
M x1,y1  L x2,y2
```

(After converting the coordinates to user units.)

## ‘polyline’ and ‘polygon’

`points` syntax: `<points> = [<number>+]#` (a comma-separated list of number groups; coordinates are in user units), initial `(none)`.

| Element | Equivalent path |
|---|---|
| ‘polyline’ | `M` first pair, then `L` for each further pair (open) |
| ‘polygon’ | same, then `Z` (closed) |

An **odd number of coordinates** is an error handled like an erroneous ‘path’. For ‘polyline’ the spec says the UA drops the last unpaired coordinate and renders the rest.

```xml
<polygon fill="lime" stroke="blue" stroke-width="10"
         points="850,75  958,137.5 958,262.5 850,325 742,262.6 742,137.5"/>
```

## DOM interfaces

| Interface | Reflected attributes (all `SVGAnimatedLength`) |
|---|---|
| `SVGRectElement : SVGGeometryElement` | `x`, `y`, `width`, `height`, `rx`, `ry` (computed values of the properties/presentation attributes) |
| `SVGCircleElement` | `cx`, `cy`, `r` |
| `SVGEllipseElement` | `cx`, `cy`, `rx`, `ry` |
| `SVGLineElement` | `x1`, `y1`, `x2`, `y2` |
| `SVGPolylineElement`, `SVGPolygonElement` | include mixin `SVGAnimatedPoints` |

`SVGAnimatedPoints`: `points` (`SVGPointList` of the base value) and `animatedPoints` (`SVGPointList` of the animated value); the two objects are always distinct even without animation.

`SVGPointList` is a standard list interface (`length`, `numberOfItems`, `clear`, `initialize`, `getItem`, `insertItemBefore`, `replaceItem`, `removeItem`, `appendItem`, indexed setter; see [data-types-and-dom](../../data-types-and-dom/SKILL.md)). Its `SVGPoint` items follow Geometry Interfaces plus reflection rules: an item can reflect the base list, the animated list, or the `currentTranslate` of an ‘svg’, or be detached. Writes to read-only points throw `NoModificationAllowedError` (there is no separate read-only interface), and writes to a reflecting point reserialise the `points` attribute.

## Source docs

Verbatim copies, for details not covered above:

- [shapes.md](references/shapes.md)
