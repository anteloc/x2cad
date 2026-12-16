---
name: paths
description: 'The SVG path element and path data: the ''d'' property, the full command set (M m L l H h V v C c S s Q q T t A a Z z), the path data grammar and error handling, implicit commands, reflected control points, zero-length segments, path directionality, pathLength, SVGPathElement/SVGGeometryElement (getTotalLength, getPointAtLength), plus implementation notes on elliptical arc endpoint/center parameterization, out-of-range radii and numeric precision. Use when parsing path data, converting arcs to Beziers, flattening curves to polylines, or computing path length or bounding boxes.'
---

# SVG Paths and Path Data

A path is the outline of a shape that can be filled, stroked, used as a clip, animation motion path, or text path. It is written as path data in the `d` property of a ‘path’ element. This skill gives the command set, the exact grammar, error handling, direction and length rules, and the arc conversion algorithms needed to flatten or convert paths. Shape-to-path conversions are in [basic-shapes](../basic-shapes/SKILL.md).

## The ‘path’ element

Graphics, renderable, shape element. Content model: animation, descriptive and paint server elements plus ‘clipPath’, ‘marker’, ‘mask’, ‘script’, ‘style’. Attributes: presentation attributes, ‘pathLength’; geometry property `d`; DOM `SVGPathElement : SVGGeometryElement` (see [data-types-and-dom](../../data-types-and-dom/SKILL.md) for `getTotalLength()`, `getPointAtLength()`, `isPointInFill()`).

## The `d` property

| | |
|---|---|
| Value | `none` \| `<string>` (path data) |
| Initial | `none` |
| Applies to | ‘path’ |
| Inherited | no |
| Animation | interpolable only if both strings have the same command structure (same number, types and order of commands), each parameter as a real number; flags interpolate as 0..1 with non-zero meaning true. Otherwise discrete. Incompatible from/by animations produce no effect. |

`d` is a presentation attribute. `none`, an empty string, or a string with no valid commands means no path data: the element is not rendered and does not contribute to ancestor bounding boxes. All coordinates are in user units.

## Command reference

Uppercase = absolute, lowercase = relative to the current point `(cpx, cpy)` at the start of the command. `+` means one or more repetitions of the parameter group.

| Command | Name | Parameters | Notes |
|---|---|---|---|
| `M` / `m` | moveto | `(x y)+` | Starts a new subpath and sets the initial point. Extra pairs are **implicit lineto** (`L` after `M`, `l` after `m`). A relative `m` as the **first** command is treated as absolute; its following implicit pairs are still relative. A path must start with a moveto. |
| `Z` / `z` | closepath | none | Draws a (possibly zero-length) line to the subpath's initial point and sets the current point there. Identical for both cases. |
| `L` / `l` | lineto | `(x y)+` | Polyline. |
| `H` / `h` | horizontal lineto | `x+` | Same as `L`/`l` with y = 0 offset: endpoint `(x, cpy)` (relative: `(cpx + x, cpy)`). |
| `V` / `v` | vertical lineto | `y+` | Endpoint `(cpx, y)` (relative: `(cpx, cpy + y)`). |
| `C` / `c` | cubic Bézier | `(x1 y1 x2 y2 x y)+` | (x1,y1) start control, (x2,y2) end control, (x,y) end. Relative: every pair is offset by `(cpx, cpy)` of the command start. |
| `S` / `s` | smooth cubic | `(x2 y2 x y)+` | First control point = reflection of the previous segment's final control point about the current point, **if the previous command was C, c, S or s**; otherwise it coincides with the current point. |
| `Q` / `q` | quadratic Bézier | `(x1 y1 x y)+` | One control point. |
| `T` / `t` | smooth quadratic | `(x y)+` | Control point = reflection of the previous control point, **if the previous command was Q, q, T or t**; otherwise the current point. |
| `A` / `a` | elliptical arc | `(rx ry x-axis-rotation large-arc-flag sweep-flag x y)+` | Relative endpoint is `(cpx + x, cpy + y)`. |

Notes:

- Each command other than moveto and closepath defines one **path segment**. Multiple parameter sets after one letter create multiple segments.
- Reflection math: `(newx1, newy1) = (2*curx - oldx2, 2*cury - oldy2)`.
- After `Z`: a following `M`/`m` starts a new subpath; any other command starts its subpath at the **same initial point** as the closed one.
- **Arc flags:** `large-arc-flag` 1 picks one of the two arcs spanning more than 180° (0 picks the ≤180° ones). `sweep-flag` 1 draws in the positive-angle direction (θ increasing in `x = cx + rx·cos θ, y = cy + ry·sin θ`), 0 in the negative direction. `x-axis-rotation` is in degrees relative to the current x-axis.
- Closing with `Z` differs from "manually" closing with a lineto to the start: `Z` **joins** the last and first segments with `stroke-linejoin`; a manual close leaves two ends each capped with `stroke-linecap`. A closed subpath must end with closepath; every other path is an open subpath.

```text
M 100 200 L 200 100 L -100 -200   ==   M 100 200 L 200 100 -100 -200
M100 100L200 200                   (whitespace and commas optional where unambiguous)
```

## Grammar (EBNF)

```ebnf
svg_path::= wsp* (moveto (wsp* drawto_command)*)? wsp*
drawto_command::= moveto | closepath | lineto | horizontal_lineto | vertical_lineto
                | curveto | smooth_curveto | quadratic_bezier_curveto
                | smooth_quadratic_bezier_curveto | elliptical_arc
moveto::= ( "M" | "m" ) wsp* coordinate_pair_sequence
closepath::= ("Z" | "z")
lineto::= ("L"|"l") wsp* coordinate_pair_sequence
horizontal_lineto::= ("H"|"h") wsp* coordinate_sequence
vertical_lineto::= ("V"|"v") wsp* coordinate_sequence
curveto::= ("C"|"c") wsp* curveto_coordinate_sequence
curveto_coordinate_sequence::= coordinate_pair_triplet
    | (coordinate_pair_triplet comma_wsp? curveto_coordinate_sequence)
smooth_curveto::= ("S"|"s") wsp* smooth_curveto_coordinate_sequence
smooth_curveto_coordinate_sequence::= coordinate_pair_double
    | (coordinate_pair_double comma_wsp? smooth_curveto_coordinate_sequence)
quadratic_bezier_curveto::= ("Q"|"q") wsp* quadratic_bezier_curveto_coordinate_sequence
quadratic_bezier_curveto_coordinate_sequence::= coordinate_pair_double
    | (coordinate_pair_double comma_wsp? quadratic_bezier_curveto_coordinate_sequence)
smooth_quadratic_bezier_curveto::= ("T"|"t") wsp* coordinate_pair_sequence
elliptical_arc::= ( "A" | "a" ) wsp* elliptical_arc_argument_sequence
elliptical_arc_argument_sequence::= elliptical_arc_argument
    | (elliptical_arc_argument comma_wsp? elliptical_arc_argument_sequence)
elliptical_arc_argument::= number comma_wsp? number comma_wsp? number comma_wsp
    flag comma_wsp? flag comma_wsp? coordinate_pair
coordinate_pair_double::= coordinate_pair comma_wsp? coordinate_pair
coordinate_pair_triplet::= coordinate_pair comma_wsp? coordinate_pair comma_wsp? coordinate_pair
coordinate_pair_sequence::= coordinate_pair | (coordinate_pair comma_wsp? coordinate_pair_sequence)
coordinate_sequence::= coordinate | (coordinate comma_wsp? coordinate_sequence)
coordinate_pair::= coordinate comma_wsp? coordinate
coordinate::= sign? number
sign::= "+"|"-"
exponent::= ("e" | "E") sign? digit+
fractional-constant::= (digit* "." digit+) | digit+
number::= fractional-constant exponent?
flag::= ("0" | "1")
comma_wsp::= (wsp+ ","? wsp*) | ("," wsp*)
wsp::= (#x9 | #x20 | #xA | #xC | #xD)
digit::= "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
```

Parsing rules:

- **Greedy**: consume as much of a production as possible. `M 100-200` is `100` and `-200`; `M 0.6.5` is `0.6` and `.5`.
- The only decimal separator is `.`; `13,000.56` is invalid.
- A `flag` is a single `0` or `1`; the grammar needs no separator between the two flags or between the second flag and the endpoint coordinate.
- Trailing-decimal numbers (`23.`) are disallowed in SVG 2 (CSS-aligned); UAs **may** still accept them when unambiguous, authors and tools must not emit them.

## Error handling

- General rule: render the path **up to but not including** the command that contains the first error.
- A command with a wrong parameter count is rendered up to and including the last complete segment. Example: `M 10,10 L 20,20,30` draws (10,10) to (20,20), then reports the error.
- UAs should report all errors.

## Out-of-range arc parameters (rendering behavior)

For arbitrary numbers (flags aside), UAs must adjust before rendering or measuring:

1. Endpoint equals the current point: omit the arc entirely.
2. `rx` or `ry` is 0: treat as a straight line to the endpoint.
3. Negative `rx`/`ry`: use the absolute value.
4. Radii too small to reach the endpoint: scale both uniformly up until exactly one solution exists.

## Zero-length segments

Valid, and they matter when: markers are used (a marker is drawn at every applicable vertex, even zero-length segments and consecutive movetos), and for `stroke-linecap` `round`/`square`, which must be painted for zero-length subpaths.

## Path directionality

Used for marker orientation and cap shapes. Direction at distance `d` along a path:

- `d = 0`: direction at the start of the first segment. `d = length`: direction at the end of the last segment.
- At a segment boundary: direction at the start of the later segment (segments are end-exclusive; this skips zero-length segments). This default is overridden for cap shapes and markers.
- Mid-segment: the curve's direction there. At a cusp, use a direction between the incoming and outgoing directions.

Segment start/end directions: if the whole path has zero length, they point along the **positive x-axis**. A zero-length segment takes the direction at the end of the closest preceding non-zero segment (start) or at the start of the closest following non-zero segment (end); with none available it takes its own opposite end's direction. Otherwise it is the direction leaving the start / entering the end point.

## Distance along a path and `pathLength`

- A moveto has zero length; only lineto, curveto and arc segments contribute.
- `pathLength` (attribute, number, no initial value, animatable) is the author's total length in user units; the UA scales all distance-along-path computations by `pathLength / UA-computed-length`. Zero is valid and means an infinite scale factor (zero stays zero, positive becomes +Infinity). Negative is an error. It never affects percentage distances. It potentially affects text on a path, motion animation and stroke dashing.
- Property form: `path-length: none | <number> [0,∞]`, initial `none`, applies to ‘path’, ‘circle’, ‘ellipse’, ‘line’, ‘polygon’, ‘polyline’, ‘rect’; ‘pathLength’ maps onto it (the number as `px`). It affects `textPath`, motion animation, `stroke-dasharray` and `stroke-dashoffset`.
- `getTotalLength()` and `getPointAtLength()` ignore ‘pathLength’.

## Arc parameter conversion (Appendix B)

SVG arcs use **endpoint parameterization**: start `(x1,y1)`, radii `rx, ry`, rotation `φ`, flags `fA` (large-arc), `fS` (sweep), end `(x2,y2)`. Many graphics APIs use **center parameterization**: center `(cx,cy)`, `rx, ry`, `φ`, start angle `θ1`, sweep `Δθ`. A point is
`x = rx·cosθ·cosφ − ry·sinθ·sinφ + cx`, `y = rx·cosθ·sinφ + ry·sinθ·cosφ + cy`.

**Center to endpoint**: `(x1,y1)` is that point at `θ = θ1`; `(x2,y2)` at `θ1 + Δθ`; `fA = 1` if `|Δθ| > 180°` else `0`; `fS = 1` if `Δθ > 0` else `0`.

**Endpoint to center** (after correcting radii, below):

1. `(x1′, y1′) = Rot(−φ) · ((x1 − x2)/2, (y1 − y2)/2)`
2. `(cx′, cy′) = ± sqrt((rx²ry² − rx²y1′² − ry²x1′²) / (rx²y1′² + ry²x1′²)) · (rx·y1′/ry, −ry·x1′/rx)`, sign `+` if `fA ≠ fS`, `−` if `fA = fS`.
3. `(cx, cy) = Rot(φ) · (cx′, cy′) + ((x1 + x2)/2, (y1 + y2)/2)`
4. `θ1 = angle((1,0), ((x1′ − cx′)/rx, (y1′ − cy′)/ry))` and `Δθ = angle(((x1′ − cx′)/rx, (y1′ − cy′)/ry), ((−x1′ − cx′)/rx, (−y1′ − cy′)/ry))`, where `angle(u,v) = ± arccos(u·v / (|u||v|))` with the sign of `ux·vy − uy·vx`. Reduce Δθ to the range (−360°, 360°) so that `fS = 0` gives `Δθ < 0` and `fS = 1` gives `Δθ > 0` (subtract 360° if `fS = 0` and Δθ > 0; add 360° if `fS = 1` and Δθ < 0).

**Out-of-range radii:** (1) if `rx = 0` or `ry = 0`, it is a straight line, stop. (2) `rx = |rx|`, `ry = |ry|`. (3) With `Λ = x1′²/rx² + y1′²/ry²`: if `Λ > 1`, replace `rx` by `√Λ·rx` and `ry` by `√Λ·ry` (then the center radicand is exactly 0: one solution). (4) Continue with the conversion.

## High-precision geometry (informative)

SVG numbers are single precision, but a CTM must be computed in at least double precision. To present data needing more digits (maps, technical drawings): split content into tiles whose coordinates fit single precision, give each tile a source-to-tile matrix, transform its content, and place each tile in a ‘g’ whose `transform` is the inverse matrix (tile space back to source space). The spec's example reaches eight significant digits with seven-digit tile coordinate systems.

## Source docs

Verbatim copies, for details not covered above:

- [paths.md](references/paths.md)
- [implnote.md](references/implnote.md)
