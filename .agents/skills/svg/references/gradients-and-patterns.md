# Gradients and Patterns (Paint Servers)

Paint servers are used by reference: `fill="url(#g)"`. Use this guide to resolve them, compute gradient ramps or tile patterns. Chapter 14 is `references/docs/pservers.md`. The `<paint>` syntax and fallbacks are in the painting topic.

## Shared rules

- Paint servers never render directly but can always be referenced. They inherit properties from **their own ancestors**, not from the referencing element.
- **`href` templates (§14.1.1):** unspecified attributes come from the referenced server, recursively. A server with no children of its own (descriptive ones aside) also takes its template's children.
- Linear and radial gradients can template each other. A pattern templates only another pattern.
- With `objectBoundingBox` units on zero-width or zero-height geometry (a horizontal line), the paint server is **ignored**, as defined in the coordinates chapter.

## Gradients (§14.2)

| Attribute | Initial | Notes |
|---|---|---|
| `gradientUnits` | **objectBoundingBox** | otherwise `userSpaceOnUse`: the referencing element's user space, with % of the viewport |
| `gradientTransform` | identity | maps to `transform`. Applied after the bounding-box mapping, so it can skew |
| `spreadMethod` | pad | `reflect`, `repeat` |
| linear `x1 y1 x2 y2` | 0% 0% 100% 0% | geometry attributes, not CSS |
| radial `cx cy r` | 50% 50% 50% | the end circle, where the 100% stop lies |
| radial `fx fy fr` | 50% 50% 0% | the start (focal) circle. `fr` is new in SVG 2 |

- **Pitfall:** the default `objectBoundingBox` plus a non-square shape makes linear normals skewed and radial rings **elliptical** in user space.
- `x1=x2` and `y1=y2` paint the **last** stop's color.
- SVG 2 allows the **focal circle outside** the end circle, as Canvas does. That gives a cone, transparent outside. SVG 1.1 moved the focal point onto the circle instead. A start circle that fully covers the end circle draws nothing (§14.2.3.2).
- Outside the circles, pad uses the end colors. With `repeat` and the focal point on the edge, the average of the stops is used.
- Interpolation runs per channel on RGBA, in the `color-interpolation` space (sRGB by default).

## Stops (§14.2.4)

- `offset` is a number or percentage, clamped to 0..1. **An offset below an earlier one is raised to the largest earlier offset.** When two stops share an offset, the later one wins, which gives a hard edge.
- `stop-color` (default black) and `stop-opacity` (default 1) are properties. The effective opacity is stop-opacity × the color's alpha. `transparent` means transparent *black* (same as black with stop-opacity 0), because interpolation is not premultiplied.
- No stops paints like `none`. One stop paints a solid color.

## Patterns (§14.3)

| Attribute | Initial | Notes |
|---|---|---|
| `patternUnits` | objectBoundingBox | for `x y width height` |
| `patternContentUnits` | userSpaceOnUse | **no effect when there is a viewBox** |
| `patternTransform` | identity | maps to `transform` |
| `x y width height` | 0 | the tile. A width or height of **0 paints nothing**, and negative is an error |
| `viewBox`, `preserveAspectRatio` | — | fit the content into the tile |

- Tiles repeat at (x + m·width, y + n·height). Without a viewBox, content coordinates start at the tile's top-left corner.
- The user agent's `overflow: hidden` **clips content to the tile**, so strokes on the edge are halved. Behavior with `overflow: visible` is undefined.
- A ‘pattern’ does not create a viewport for percentages. Events on pattern content are ignored.
- A pattern is a stacking context and an isolated group.

## DOM (§14.4)

`SVGGradientElement` (units, transform, spreadMethod), `SVGLinearGradientElement`, `SVGRadialGradientElement`, `SVGStopElement.offset` and `SVGPatternElement`.

## Source docs

- `references/docs/pservers.md`
