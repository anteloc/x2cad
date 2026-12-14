---
name: painting
description: 'SVG painting overview: how fills, strokes, markers and paint servers (gradients, patterns) fit together. Use when a task involves how SVG content is colored or outlined; pick fill-and-stroke for fill/stroke/marker properties or gradients-and-patterns for paint server elements.'
---

# SVG Painting

Shapes and text are **filled** (interior) and **stroked** (outline); shapes can also carry **markers**. The *paint* used can be a solid color, a gradient, a pattern, or a context paint. This page is the map; open a subskill for the details.

| Need | Open |
|---|---|
| `fill`, `stroke`, `fill-rule`, opacity, caps, joins, dashes, stroke geometry, markers, `paint-order`, rendering hints | [fill-and-stroke](fill-and-stroke/SKILL.md) |
| ‘linearGradient’, ‘radialGradient’, ‘stop’, ‘pattern’ referenced from `fill`/`stroke` | [gradients-and-patterns](gradients-and-patterns/SKILL.md) |

Cross-cutting facts:

- Default paint order for one element: fill, then stroke, then markers (`paint-order` changes it). Fill and stroke are independent operations with their own opacity.
- Group opacity, isolation and compositing are in the [root skill](../SKILL.md).
- A gradient or pattern used as paint is resolved against the object bounding box or user space depending on its `*Units` attribute; see [coordinate-systems](../coordinate-systems/SKILL.md).
- Stroking with a gradient or pattern gives exactly the result of converting the element to an equivalent path (the stroke shape) and filling that with the paint server.

## Subskills

Read the one that matches your task:

- [fill-and-stroke](fill-and-stroke/SKILL.md): SVG fill, stroke and marker painting: fill, fill-rule (nonzero, evenodd), fill-opacity, stroke, stroke-width, stroke-linecap, stroke-linejoin, stroke-miterlimit, stroke-dasharray, stroke-dashoffset, stroke-opacity, paint-order, context-fill/context-stroke, marker-start/mid/end and the marker element (markerWidth, refX, orient), color-interpolation, shape-rendering, plus how stroke geometry, line joins and caps, dashing and marker placement work. Use when rendering or converting fills and strokes, applying dash patterns, or placing markers at path vertices.
- [gradients-and-patterns](gradients-and-patterns/SKILL.md): SVG paint servers: linearGradient and radialGradient (x1, y1, x2, y2, cx, cy, r, fx, fy, fr, gradientUnits, gradientTransform, spreadMethod, href inheritance), stop (offset, stop-color, stop-opacity), the pattern element (patternUnits, patternContentUnits, patternTransform, viewBox), and SVGGradientElement and SVGPatternElement DOM. Use when resolving fill=url(#id) references, computing gradient vectors and color ramps, or tiling patterns.
