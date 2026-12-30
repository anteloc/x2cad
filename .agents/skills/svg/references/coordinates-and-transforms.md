# Coordinates, Transforms, Units and Bounding Boxes

Use this to compute the matrix from user units to the page, to resolve lengths and percentages, or to fit a viewBox. Chapter 8 is `references/docs/coords.md`.

## The initial system (§8.3–8.4)

- The initial viewport size is the outermost ‘svg’ `width`/`height`, unless CSS positioning on the embedding element or that ‘svg’ fixes the size. Unitless values mean `px`.
- The origin is **top-left, x to the right, y down**. **1 user unit = 1 CSS px = 1/96 in.** A converter to y-up devices such as plotters must flip y and scale px to device units.

## viewBox and preserveAspectRatio (§8.2, §8.6, §8.7)

- `viewBox="min-x min-y width height"` maps that rectangle onto the element's viewport. A **negative** width or height makes it invalid (ignored). **Zero** disables rendering of the element.
- The viewBox transform does **not** apply to the element's own `x/y/width/height` (or `markerWidth`/`markerHeight`), only to its other attributes and its descendants.
- `preserveAspectRatio="<align> [meet|slice]"` defaults to `xMidYMid meet`. `none` stretches non-uniformly. Except on ‘image’, it is **ignored without a viewBox** on the same element.
- The algorithm (§8.2):
  1. sx = e-width / vb-width and sy = e-height / vb-height.
  2. Unless align is none, set both to the smaller (`meet`) or the larger (`slice`).
  3. tx = e-x − vb-x·sx and ty = e-y − vb-y·sy.
  4. Add half (Mid) or all (Max) of the slack, e-size − vb-size·scale, on each axis.
  5. The content transform is `translate(tx,ty) scale(sx,sy)`.
- On the same element, `transform` applies **outside** and the viewBox transform **inside**. The `transform` on an ‘svg’ acts as if a parent group carried it.

## Viewports (§8.8)

- New viewports come from ‘svg’ and from a ‘symbol’ instanced by ‘use’. ‘image’ creates one for the referenced document.
- ‘marker’ and ‘pattern’ accept viewBox **without** creating a viewport, and ‘foreignObject’ creates a CSS box, not an SVG viewport.
- Clipping to the viewport depends on `overflow`, as described in the rendering model.

## transform (§8.5)

The `transform` property, its syntax and its matrices come from **CSS Transforms 1**, not from this chapter. The attributes `transform`, `gradientTransform` and `patternTransform` feed it.

SVG elements default to `transform-origin: 0 0` (user agent style sheet), so rotations and scales turn about the user-space origin. Set `transform-origin` for another center.

## Units and percentages (§8.9)

- Lengths use CSS units. Unitless means user units, and `em` uses the element's `font-size`.
- Percentages resolve against the nearest viewport's **viewBox** (or the viewport if there is no viewBox): x and width against its width, y and height against its height.
- Any other length (`r`, `stroke-width`…) resolves against the **normalized diagonal** √(w² + h²) / √2.
- The worked example in §8.9 shows the cases side by side.

## Bounding boxes (§8.10)

- There are three kinds. The **object** box holds the geometry only (the default). The **stroke** box adds the stroke, computed as if undashed. The **decorated** box adds markers.
- Curves count by their actual extent, so Bézier control points don't count. Fill, opacity, visibility and dashes never change a box.
- Zero-width shapes still have a box. Non-rendered elements report their own box through `getBBox` but don't add to their ancestors' boxes. Text uses the full glyph cells.
- The algorithm and `getBBox({fill, stroke, markers, clipped})` options are in §8.10.

## objectBoundingBox units (§8.11)

- `gradientUnits`, `patternUnits`/`patternContentUnits`, `clipPathUnits`, `maskUnits` and `filterUnits` can be fractions of the element's object bounding box. 50% equals 0.5, and values outside 0..1 are allowed.
- **Pitfall:** on an element whose geometry has zero width or height, such as a horizontal line (stroke width doesn't count), the effect is **ignored**.

## Also here

- Intrinsic sizing for CSS hosts: aspect ratio from absolute width and height, else from the viewBox (§8.12).
- `vector-effect` (§8.13): `non-scaling-stroke` keeps stroke width constant under zoom. Its other values are at risk.
- DOM (§8.14): `SVGTransform` and its type constants, `SVGTransformList.consolidate()`, `SVGPreserveAspectRatio`.
- `getCTM`/`getScreenCTM` are on `SVGGraphicsElement`, in chapter 4.

## Source docs

- `references/docs/coords.md`
