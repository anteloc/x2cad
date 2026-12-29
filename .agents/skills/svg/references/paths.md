# Paths and Path Data

Use this to write, parse, flatten or convert path data, or to measure along a path. Chapter 9 is `references/docs/paths.md`. Appendix B (arc conversion, precision) is `references/docs/implnote.md`.

## Commands (§9.3)

Upper case is absolute and lower case is relative to the current point at the start of the command. Each command can repeat its parameter group.

| Cmd | Parameters | Notes |
|---|---|---|
| `M m` | x y | starts a subpath. Extra pairs are implicit `L`/`l` |
| `Z z` | — | line back to the subpath start (the two are identical) |
| `L l` / `H h` / `V v` | x y / x / y | lines |
| `C c` / `S s` | x1 y1 x2 y2 x y / x2 y2 x y | cubic Béziers. `S` reflects the previous control point |
| `Q q` / `T t` | x1 y1 x y / x y | quadratic Béziers. `T` reflects the previous control point |
| `A a` | rx ry x-axis-rotation large-arc-flag sweep-flag x y | elliptical arc |

- A relative `m` as the **first** command counts as absolute, but its extra pairs stay relative.
- Path data must start with a moveto. After `Z`, a drawing command starts its subpath at the closed subpath's start point.
- `S`/`T` reflect only after another `C/c/S/s` (resp. `Q/q/T/t`). Otherwise the control point equals the current point (§9.5.2).
- **`Z` joins** the last and first segments using `stroke-linejoin`. Closing with a line to the start leaves two capped ends instead.
- Arc flags: large-arc 1 picks the arc of more than 180°, and sweep 1 runs in the positive-angle direction.

## Parsing (§9.3.9)

- The EBNF grammar is in §9.3.9. Parsing is greedy: `M 100-200` is 100, −200, and `M 0.6.5` is 0.6, .5.
- Commas and whitespace are optional where the result is unambiguous. Flags are single `0`/`1` characters and need no separator: `a25 25 0 1150 50` is valid.
- `.` is the only decimal separator (`13,000.56` is invalid). Exponents are allowed.
- SVG 2 follows CSS in **disallowing `23.`**. Parsers may accept it, but writers must not emit it.
- **Errors (§9.5.4):** render up to, but not including, the command with the first error. A command with too few parameters renders its complete segments: `M 10,10 L 20,20,30` draws to (20,20).
- `d` is a property (§9.3.2). `none`, `""` or no valid commands means nothing is rendered.

## Arcs: what converters must do

- **Out-of-range parameters (§9.5.1, §B.2.5):**
  - An endpoint equal to the start point means no arc at all.
  - An `rx` or `ry` of 0 makes a straight line.
  - Negative radii use their absolute values.
  - Radii too small to reach the endpoint are scaled up uniformly by √Λ, where Λ = x1′²/rx² + y1′²/ry².
- **Endpoint to center (§B.2.4):** rotate the half-chord by −φ, solve the center (sign + when fA ≠ fS), rotate back, then take θ1 and Δθ from the vector angles.
- Adjust Δθ so that sweep 0 gives Δθ < 0 and sweep 1 gives Δθ > 0. The equations (eq. 5.1–5.6) are LaTeX blocks in Appendix B.
- **Center to endpoint (§B.2.3):** fA = 1 when |Δθ| > 180°, and fS = 1 when Δθ > 0.

## Geometry rules converters trip on

- **Zero-length segments are valid.** They get markers, and `round`/`square` caps must paint on zero-length subpaths (§9.5.3).
- **Direction (§9.4)** at a segment boundary is the start of the next non-zero segment. A fully zero-length path points along +x. These rules orient markers and caps.
- **Length (§9.6):** movetos have length 0. `pathLength` rescales every distance computation (dashes, textPath, motion) by pathLength / computed length. It doesn't affect percentages or `getTotalLength()`. The equivalent `path-length` property also applies to the basic shapes.
- **Precision (§B.3):** SVG numbers are single precision, but CTMs must be computed in at least double. For maps and technical drawings, split the content into tiles, each with its own local coordinates and an inverse `transform` on its ‘g’.

## DOM

`SVGPathElement` extends `SVGGeometryElement` (§9.7), whose `getTotalLength()`, `getPointAtLength()` and `isPointInFill()` are in chapter 4.

## Source docs

- `references/docs/paths.md`
- `references/docs/implnote.md`
