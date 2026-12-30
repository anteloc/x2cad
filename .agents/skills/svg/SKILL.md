---
name: svg
description: 'Documents the W3C SVG 2 specification (Candidate Recommendation Snapshot, 06 October 2026): the rendering model (rendering tree, painter''s model, groups, clipping), document structure (svg, g, defs, symbol, use, switch), CSS styling and presentation attributes, coordinate systems, transform, viewBox, preserveAspectRatio, units and bounding boxes, path data (M L H V C S Q T A Z) and elliptical arc conversion, basic shapes, painting (fill, stroke, dashes, markers, paint-order, vector-effect), gradients and patterns, text layout and textPath, image and foreignObject, linking, events and scripting, the SVG DOM and IDL, conformance, and the element, attribute and property indexes. Use when writing, parsing, validating, converting or rendering SVG, or when checking what the spec says about an element, attribute, property or DOM interface such as SVGGeometryElement or SVGPathElement.'
---

# SVG 2 Specification

This skill holds the W3C **SVG 2** specification: the Candidate Recommendation Snapshot of 06 October 2026, <https://www.w3.org/TR/SVG2/>. Check it before you parse, generate, convert or render SVG. This page covers the rendering model that every task shares. Open the topic for the chapter you need, then the exact section in `references/docs/`.

## Reading the spec

- SVG describes 2D graphics with **shapes** (paths, basic shapes), **text** and **raster images**. These can be grouped, styled with CSS, transformed and composited.
- It is XML when standalone, and uses the HTML syntax when inline in HTML.
- The spec quotes element and attribute names, as in ‘path’ and ‘viewBox’. MUST, SHOULD and MAY follow RFC 2119. See [the introduction](references/docs/intro.md).
- Some features are defined in **other specs**: animation elements (SVG Animations), ‘filter’ (Filter Effects), ‘clipPath’ and ‘mask’ (CSS Masking), blending (Compositing and Blending) and colors (CSS Color).
- Status and version are on [the front page](references/docs/index.md).

## The rendering tree

What gets drawn is the **rendering tree**: the document tree minus non-rendered elements, plus repeated fragments for re-used content.

- **Never rendered**, whatever `display` says: ‘clipPath’ ‘defs’ ‘desc’ ‘linearGradient’ ‘marker’ ‘mask’ ‘metadata’ ‘pattern’ ‘radialGradient’ ‘script’ ‘style’ ‘title’, and a ‘symbol’ that is not the root of a ‘use’ instance.
- An element is also not rendered when conditional processing excludes it, when `display: none` applies to it or an ancestor, or when it is detached.
- Non-rendered elements still inherit style. Referenced ones still work: a hidden ‘path’ can feed a ‘textPath’.
- `visibility: hidden` elements stay in the tree. They count for bounding boxes and layout, and their children can override the visibility.

Definitions and the five not-rendered cases are in §3.2 of [the rendering model](references/docs/render.md).

## Paint order

- Painter's model: later paint covers earlier paint, in **document order** within each **stacking context**.
- New stacking contexts come from the outermost ‘svg’, from ‘foreignObject’ ‘image’ ‘marker’ ‘mask’ ‘pattern’ ‘symbol’ ‘use’, from an inner ‘svg’ with overflow other than visible, and from any `opacity` < 1, `clip-path`, `mask` or `filter`. The table is in §3.4.1.
- Shapes and text paint **fill, then stroke, then markers** unless `paint-order` changes it. Markers apply to shapes, not text.

## Groups and opacity

- ‘g’ and ‘use’ form compositing groups. Any group effect (`opacity`, filter, mask) makes the group **isolated**. Its children are drawn onto a transparent buffer, the effects are applied, then the group transforms, then the result is blended onto the backdrop.
- `opacity` is a post-process on the rendered result, so nested values multiply. `fill-opacity`, `stroke-opacity` and `stop-opacity` act inside the painting.
- `overflow: hidden` clips to the viewport. The user agent style sheet (§6.8) sets it on inner ‘svg’, ‘image’, ‘marker’, ‘pattern’ and ‘symbol’, so content outside their viewBox is cut off (§3.11).

## Which topic

| Task | Topic |
|---|---|
| svg, g, defs, use, symbol, switch, image | [document-structure](references/document-structure.md) |
| CSS and presentation attributes | [styling](references/styling.md) |
| viewBox, transform, units, bounding boxes | [coordinates-and-transforms](references/coordinates-and-transforms.md) |
| path data, arcs | [paths](references/paths.md) |
| rect, circle, ellipse, line, polyline, polygon | [basic-shapes](references/basic-shapes.md) |
| fill, stroke, dashes, markers | [painting](references/painting.md) |
| gradients, patterns | [gradients-and-patterns](references/gradients-and-patterns.md) |
| text, tspan, textPath | [text](references/text.md) |
| value syntax, DOM, IDL | [data-types-and-dom](references/data-types-and-dom.md) |
| href, a, views, events, script | [linking-and-interactivity](references/linking-and-interactivity.md) |
| conformance, media type | [conformance](references/conformance.md) |

## Topics

- [document-structure](references/document-structure.md) — Build and read document trees: svg, g, defs, symbol, use (shadow trees), switch and conditional processing, title and desc, metadata, image and foreignObject. · [struct](references/docs/struct.md), [embedded](references/docs/embedded.md)
- [styling](references/styling.md) — Style SVG with CSS: style element and attribute, presentation attributes and their specificity, the user agent style sheet and required CSS features. · [styling](references/docs/styling.md)
- [coordinates-and-transforms](references/coordinates-and-transforms.md) — Map user space to viewports: transform, viewBox, preserveAspectRatio, nested viewports, units and percentages, bounding boxes and objectBoundingBox units. · [coords](references/docs/coords.md)
- [paths](references/paths.md) — Write and parse path data (M L H V C S Q T A Z), handle errors and directionality, convert elliptical arcs and compute distance along a path. · [paths](references/docs/paths.md), [implnote](references/docs/implnote.md)
- [basic-shapes](references/basic-shapes.md) — Draw rect, circle, ellipse, line, polyline and polygon, with the geometry properties cx, cy, r, rx, ry, x, y, width and height and their equivalent paths. · [shapes](references/docs/shapes.md), [geometry](references/docs/geometry.md)
- [painting](references/painting.md) — Fill and stroke: paint values, fill-rule, stroke width, joins, caps, dashes, markers, paint-order, vector-effect, color-interpolation and rendering hints. · [painting](references/docs/painting.md)
- [gradients-and-patterns](references/gradients-and-patterns.md) — Use paint servers: linearGradient, radialGradient, stops, spreadMethod, gradientUnits and gradientTransform, pattern tiles and href inheritance. · [pservers](references/docs/pservers.md)
- [text](references/text.md) — Lay out and render text: text and tspan, positioning attributes, the layout algorithm, white space, auto-wrapped text, textPath, decoration and text DOM. · [text](references/docs/text.md)
- [data-types-and-dom](references/data-types-and-dom.md) — Parse attribute values (lengths, numbers, angles, lists) and use the SVG DOM: SVGElement, animated value interfaces, lists, and the IDL definitions. · [types](references/docs/types.md), [idl](references/docs/idl.md), [idlindex](references/docs/idlindex.md)
- [linking-and-interactivity](references/linking-and-interactivity.md) — Handle references and href, the a element, URL fragments and views, events, pointer-events and hit-testing, focus, the script element, and animation. · [linking](references/docs/linking.md), [interact](references/docs/interact.md), [animate](references/docs/animate.md)
- [conformance](references/conformance.md) — Know what conforming documents and software must do: processing modes, conformance classes, accessibility support and the image/svg+xml media type. · [conform](references/docs/conform.md), [access](references/docs/access.md), [mimereg](references/docs/mimereg.md)

### reference

- [element-index](references/docs/eltindex.md) — Look up which chapter defines each SVG element.
- [attribute-index](references/docs/attindex.md) — Look up which elements accept each attribute and which attributes are presentation attributes.
- [property-index](references/docs/propidx.md) — Look up each property's values, initial value, inheritance and the elements it applies to.
- [changes-from-svg11](references/docs/changes.md) — Check what changed from SVG 1.1 to SVG 2, editorial and substantial, when reading or writing older files.
- [bibliography](references/docs/refs.md) — Find the normative and informative specifications that SVG 2 cites.

## Source docs

- [index](references/docs/index.md)
- [intro](references/docs/intro.md)
- [render](references/docs/render.md)

Use the numbered contents in long documents to read one section.
