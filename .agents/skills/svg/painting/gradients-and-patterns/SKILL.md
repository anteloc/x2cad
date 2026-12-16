---
name: gradients-and-patterns
description: 'SVG paint servers: linearGradient and radialGradient (x1, y1, x2, y2, cx, cy, r, fx, fy, fr, gradientUnits, gradientTransform, spreadMethod, href inheritance), stop (offset, stop-color, stop-opacity), the pattern element (patternUnits, patternContentUnits, patternTransform, viewBox), and SVGGradientElement and SVGPatternElement DOM. Use when resolving fill=url(#id) references, computing gradient vectors and color ramps, or tiling patterns.'
---

# Gradients and Patterns (Paint Servers)

Paint servers define a fill or stroke elsewhere in the document and are used by reference: `fill="url(#MyLightPurple)"`. SVG 2 has two kinds: **gradients** (‘linearGradient’, ‘radialGradient’ with ‘stop’ children) and **patterns** (‘pattern’). Use this skill to resolve such references, compute gradient vectors and color ramps, or tile patterns. The `<paint>` syntax, fallbacks and `context-*` values are in [fill-and-stroke](../fill-and-stroke/SKILL.md).

## Rules shared by all paint servers

- Never rendered directly (UA stylesheet `display: none`, important) but always referenceable, even when `display: none` is on them or an ancestor.
- Properties inherit into a paint-server element from **its own ancestors**, never from the element that references it.
- Elements that "arbitrarily" fill (images, video as fill source) were requested but are not defined here.
- When the geometry has no width or height and `objectBoundingBox` units are used, the effect is ignored ([coordinate-systems](../../coordinate-systems/SKILL.md)).

### Templating with `href`

Most paint servers accept ‘href’ (and deprecated ‘xlink:href’) to a compatible **template**:

- Any attribute from the template's list that is **not specified** on the current element is taken from the template, recursively through the template's own `href`; the initial value is used only after every valid reference is exhausted.
- If the current element has **no child elements other than descriptive ones**, its content is cloned from the template (via the template's children, or the sources of the template's own shadow tree) into a shadow tree behaving like a use-element shadow tree, with the paint-server element as host; the clones render as the element's own children and may inherit different styles than the originals.
- Templates may be in external files (subject to security limits that can invalidate the reference). Indirection can go to any depth.

| Element | Valid `href` target | Attributes copied from the template |
|---|---|---|
| ‘linearGradient’ | a different ‘linearGradient’ or a ‘radialGradient’ | `x1`, `y1`, `x2`, `y2`, `gradientTransform`, `gradientUnits`, `spreadMethod` |
| ‘radialGradient’ | a ‘linearGradient’ or a different ‘radialGradient’ | `cx`, `cy`, `r`, `fx`, `fy`, `fr`, `gradientTransform`, `gradientUnits`, `spreadMethod` |
| ‘pattern’ | a different ‘pattern’ | `x`, `y`, `width`, `height`, `viewBox`, `preserveAspectRatio`, `patternTransform`, `patternUnits`, `patternContentUnits` |

## Gradient basics

A gradient is a smooth transition between color stops along a **gradient vector**; each **gradient normal** (a perpendicular line for linear, a circle for radial) is painted one color. Between two stops the color is the per-channel linear interpolation:

`V = C0 + (C1 − C0) · (D − O0) / (O1 − O0)` (C0/O0 = lower stop color/offset, C1/O1 = the other, D = distance along the vector; computed on RGBA, in the `color-interpolation` space).

The referencing element conceptually takes a copy of the vector and normals as part of its geometry: element transforms apply to them, and `gradientTransform` is applied **before** the element's own transformations.

### Attributes on both gradient types

| Attribute | Values | Initial | Notes |
|---|---|---|---|
| ‘gradientUnits’ | `userSpaceOnUse` \| `objectBoundingBox` | `objectBoundingBox` | `userSpaceOnUse`: the user space of the **referencing element** (then `gradientTransform` applied), percentages relative to the viewport. `objectBoundingBox`: the element's bbox space (then `gradientTransform`), percentages relative to the bbox. |
| ‘gradientTransform’ | transform list | identity | presentation attribute for `transform`; **post-multiplied** after the implicit bbox-to-user transform, so it can skew the gradient |
| ‘spreadMethod’ | `pad` \| `reflect` \| `repeat` | `pad` | what happens outside the vector: pad with end colors / mirror / repeat |
| ‘href’ | URL | empty | template (above) |

Geometry attributes (`x1`, `cx`, ...) are **not** presentation attributes (CSS does not affect them); `gradientTransform` is.

With `objectBoundingBox` and a non-square bbox, a "perpendicular" normal or circular ring in bbox space renders skewed or elliptical in user space (unless the vector is parallel to a bbox axis).

### ‘linearGradient’

Content: ‘animate’, ‘animateTransform’, ‘script’, ‘set’, ‘stop’, ‘style’. Gradient element, never-rendered, paint server element. DOM `SVGLinearGradientElement`.

| Attribute | Initial |
|---|---|
| ‘x1’, ‘y1’ | `0%` |
| ‘x2’ | `100%` |
| ‘y2’ | `0%` |

They take `<length>` (numbers or percentages) and define the vector start and end. If `x1 = x2` and `y1 = y2`, the area is a single color: the **last** stop's color and opacity.

### ‘radialGradient’

Same content model. DOM `SVGRadialGradientElement`.

| Attribute | Initial | Meaning |
|---|---|---|
| ‘cx’, ‘cy’, ‘r’ | `50%` | **end circle**; the 100% stop maps to its perimeter. Negative `r` is an error. |
| ‘fx’, ‘fy’ | `50%` (inherited from a template if it specifies them) | **start (focal) circle** center; the 0% stop maps to its perimeter |
| ‘fr’ | `0%` (new in SVG 2, aligned with Canvas); inherited from a template | start circle radius. Negative is an error. |

Notes (changed in SVG 2):

- The focal point may lie **outside** the end circle (SVG 1.1 moved it onto the circle). If the start circle lies outside the end circle the result is a cone touching both circles; areas outside the cone stay untouched (transparent black). If the start circle fully overlaps the end circle, nothing is drawn.
- Region outside the outer circle gets the last stop color; inside the inner circle, the first.
- With `spreadMethod="repeat"` and the focal point **on** the circle edge, the first-to-last stop distance is 0 and the area beyond the edge is painted with the **offset-weighted average** of all stops (interpolated in the gradient's color space), unlike Canvas which paints transparent black.
- With `objectBoundingBox` units and identity `gradientTransform`, rings are circles in bbox space and elliptical in user space for a non-square bbox.

### ‘stop’

No category; content: ‘animate’, ‘script’, ‘set’, ‘style’; DOM `SVGStopElement` (`offset` as `SVGAnimatedNumber`).

| Item | Value | Initial |
|---|---|---|
| ‘offset’ | `<number>` \| `<percentage>` (usually 0..1 / 0%..100%) | `0` |
| `stop-color` (property, on ‘stop’) | `<color>` incl. `currentColor` | `black` |
| `stop-opacity` (property, on ‘stop’) | `<number>` \| `<percentage>`, clamped to [0,1] | `1` |

- `stop-color: transparent` means transparent **black** (SVG does not interpolate in premultiplied space): same as `stop-color: black; stop-opacity: 0`.
- The opacity used is `stop-opacity × (opacity of the stop-color)`; a color without alpha counts as 1.
- For linear gradients ‘offset’ is a position along the vector; for radial gradients it is the fractional distance from the edge of the innermost circle to the edge of the outermost.
- Offsets below 0 round up to 0; above 1 round down to 1. An offset smaller than any earlier stop's is raised to the **largest previous offset**. Two stops with the same offset: the **later** one controls the color at that point (hard edge).
- Stop count: none means paint as `none`; one means a solid fill with that stop's color (and opacity).

```xml
<linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="0%">
  <stop offset="0" stop-color="white"/>
  <stop offset="0.5" stop-color="red"/>
  <stop offset="0.5" stop-color="blue"/>   <!-- hard edge at 0.5 -->
  <stop offset="1" stop-color="black"/>
</linearGradient>
<rect width="200" height="50" fill="url(#g)"/>
```

## ‘pattern’

Container element, never-rendered, paint server element. Content: the container content set (shapes, ‘g’, ‘use’, ‘text’, ‘image’, ‘switch’, ‘a’, ‘foreignObject’, ... and animation/descriptive/paint-server elements). DOM `SVGPatternElement`.

A pattern tiles a rectangle (the *reference rectangle*: top-left `(x, y)`, size `width` × `height`) across the infinite canvas; tiles start at `(x + m·width, y + n·height)` for all integers m, n.

| Attribute | Values | Initial | Notes |
|---|---|---|---|
| ‘patternUnits’ | `userSpaceOnUse` \| `objectBoundingBox` | `objectBoundingBox` | coordinate system for `x`, `y`, `width`, `height` (then `patternTransform`) |
| ‘patternContentUnits’ | same | `userSpaceOnUse` | coordinate system for the contents; **no effect if ‘viewBox’ is specified** |
| ‘patternTransform’ | transform list | identity | presentation attribute; post-multiplied; allows skewing tiles |
| ‘x’, ‘y’ | `<length>` | `0` | not presentation attributes |
| ‘width’, ‘height’ | `<length>` | `0` | negative is an error; **zero disables rendering** (no paint applied) |
| ‘viewBox’, ‘preserveAspectRatio’ | standard | | fit the content coordinate system into the tile |
| ‘href’ | URL to a different ‘pattern’ | empty | template |

Behavior:

- UA stylesheet sets `overflow: hidden` on ‘pattern’: content is clipped to the tile (so strokes at the tile edge are clipped). With `overflow: visible` the behavior outside the tile is currently undefined (implementers are encouraged to render it, tiles left to right in rows, rows top to bottom).
- Content coordinate system: with ‘viewBox’, the viewBox is fitted to the tile via the standard viewBox/preserveAspectRatio rules (a pattern does **not** establish a viewport for percentage purposes); without it, the origin is at the tile's `(x, y)`, so content at (5,5) sits 5 units right and down from the tile's top-left.
- Event attributes and listeners on pattern content are **not** processed; only rendering is.
- A pattern always forms a stacking context and an isolated group (see the [root skill](../../SKILL.md)).

## DOM interfaces

| Interface | Members |
|---|---|
| `SVGGradientElement` (base) | `gradientUnits` (`SVGAnimatedEnumeration`, values `SVG_UNIT_TYPE_USERSPACEONUSE` / `SVG_UNIT_TYPE_OBJECTBOUNDINGBOX`), `gradientTransform` (`SVGAnimatedTransformList`), `spreadMethod` (`SVGAnimatedEnumeration`); constants `SVG_SPREADMETHOD_UNKNOWN`, `PAD`, `REFLECT`, `REPEAT` |
| `SVGLinearGradientElement` | `x1`, `y1`, `x2`, `y2` (`SVGAnimatedLength`) |
| `SVGRadialGradientElement` | `cx`, `cy`, `r`, `fx`, `fy`, `fr` (`SVGAnimatedLength`) |
| `SVGStopElement` | `offset` (`SVGAnimatedNumber`); no reflection of a ‘path’ attribute |
| `SVGPatternElement` | `patternUnits`, `patternContentUnits` (enumerations as above), `patternTransform`, `x`, `y`, `width`, `height` |

Interface reference: [dom-idl](../../reference/dom-idl/SKILL.md).

## Source docs

Verbatim copies, for details not covered above:

- [pservers.md](references/pservers.md)
