---
name: svg
description: 'Reference for the W3C SVG 2 specification (Scalable Vector Graphics 2): the rendering model (painter''s model, rendering tree, stacking), the element and property vocabulary, and where each topic lives in the spec. Use when writing, parsing, validating, converting, or rendering SVG; when a task mentions svg, viewBox, path data, transform, use/symbol, fill/stroke, gradients, markers, text, or SVG DOM interfaces (SVGElement, SVGGeometryElement, SVGPathElement); or when you need to check what the spec says before implementing SVG behavior. Start here, then open the subskill for the chapter you need.'
---

# SVG 2 Specification

This skill is a navigable copy of the W3C **Scalable Vector Graphics (SVG) 2** specification (Candidate Recommendation Snapshot, 06 October 2026, <https://www.w3.org/TR/SVG2/>). Use it to check what the spec requires before you parse, generate, convert or render SVG. This page holds the rendering model and the vocabulary every task shares; the subskills hold the chapters.

## What SVG is

- SVG is a language for two-dimensional graphics, as a standalone XML format or inline in HTML (HTML syntax applies there).
- Three kinds of graphic object: **shapes** (paths of straight lines and curves), **images** and **text**. Objects can be grouped, styled, transformed and composited.
- It is styled with CSS, scriptable through the SVG DOM (an extension of DOM4), and animatable (SVG animation elements, CSS animations/transitions, DOM scripting, Web Animations).
- SVG 2 builds on SVG 1.1 (2003). SVG Tiny 1.2 is a deprecated branch; only widely implemented 1.2 features were kept. See [changes-from-svg11](reference/changes-from-svg11/SKILL.md).
- The spec writes element and attribute names in quotes, e.g. ‘path’, ‘viewBox’. Requirement words (MUST, SHOULD, MAY) follow RFC 2119 even when not capitalised.

## What lives outside this spec

SVG 2 delegates several features to other specifications. They appear in the element and attribute indexes but are **not** specified in these chapters:

| Feature | Defined in |
|---|---|
| Animation elements (‘animate’, ‘set’, ‘animateMotion’, ‘animateTransform’, ‘mpath’) | SVG Animations (<https://w3c.github.io/svgwg/specs/animations/>) |
| ‘filter’ and the ‘fe*’ primitives | Filter Effects |
| Clipping and masking (‘clipPath’, ‘mask’, `clip-path`, `mask`) | CSS Masking |
| Blending, compositing groups | Compositing and Blending |
| `opacity`, color syntax | CSS Color |

See [document-structure](document-structure/SKILL.md) for the animation overview.

## Elements in the language

‘a’, ‘animate’, ‘animateMotion’, ‘animateTransform’, ‘circle’, ‘clipPath’, ‘defs’, ‘desc’, ‘ellipse’, ‘feBlend’ … ‘feTurbulence’ (all `fe*` filter primitives), ‘filter’, ‘foreignObject’, ‘g’, ‘image’, ‘line’, ‘linearGradient’, ‘marker’, ‘mask’, ‘metadata’, ‘mpath’, ‘path’, ‘pattern’, ‘polygon’, ‘polyline’, ‘radialGradient’, ‘rect’, ‘script’, ‘set’, ‘stop’, ‘style’, ‘svg’, ‘switch’, ‘symbol’, ‘text’, ‘textPath’, ‘title’, ‘tspan’, ‘use’, ‘view’.

## The rendering tree

The picture is drawn from the **rendering tree**, not the document tree. It is the document tree minus non-rendered elements, plus extra fragments for re-used graphics. Content is painted and composited in rendering-tree order, subject to `paint-order`. Elements with no visual paint can still be in the tree.

**Never-rendered elements** (regardless of `display`): ‘clipPath’, ‘defs’, ‘desc’, ‘linearGradient’, ‘marker’, ‘mask’, ‘metadata’, ‘pattern’, ‘radialGradient’, ‘script’, ‘style’, ‘title’, and a ‘symbol’ that is not the instance root of a ‘use’ shadow tree.

**Renderable elements**: ‘a’, ‘circle’, ‘ellipse’, ‘foreignObject’, ‘g’, ‘image’, ‘line’, ‘path’, ‘polygon’, ‘polyline’, ‘rect’, ‘svg’, ‘switch’, ‘text’, ‘textPath’, ‘tspan’, ‘use’, and a ‘symbol’ that *is* the instance root of a ‘use’ shadow tree.

An element is **not rendered** when any of these holds:

1. It is a never-rendered element type.
2. Conditional processing or a ‘switch’ excluded it.
3. Its computed `display` is `none`.
4. It is detached from the DOM tree.
5. It is a descendant of a non-rendered element.

A non-rendered element has no visual effect (unless another element references it), adds nothing to clip/mask geometry, ignores pointer events, cannot take focus, is left out of bounding-box calculations and text layout, and is absent from the accessibility tree. It still takes part in style inheritance and the cascade.

### `display` versus `visibility`

| | `display: none` | `visibility: hidden` / `collapse` |
|---|---|---|
| In rendering tree | No (element and descendants) | Yes |
| Painted | No | No |
| Pointer events, focus | No | Possible (per `pointer-events`, `tabindex`) |
| Bounding box, clipping, text layout | Excluded | Included |
| Inherited | No | Yes (a descendant can override it) |

`display` applies only to renderable elements. A `display: none` element can still be referenced: a hidden ‘path’ still supplies geometry to a ‘textPath’.

### Re-used graphics

- **Shadow-tree content** (from ‘use’, and cross-referenced paint servers) renders as if the host were a container and the shadow nodes its children. Style and geometry on shadow nodes resolve independently from the source element. A ‘use’ forms a non-isolated group.
- **Graphical-effect content** (children of ‘marker’, ‘pattern’, ‘clipPath’, ‘mask’, paint servers) renders as a self-contained fragment: its own stacking context and an isolated group, flattened and treated as a vector image. `display: none` on the effect element or its ancestors does not disable the effect; `display: none` on its child content does exclude that child.

## Painter's model and stacking

Paint is applied in successive operations; each result becomes the background of the next, so later paint may cover earlier paint. By default elements paint in document order. Each element belongs to one **stacking context**; contexts nest and are atomic (nothing outside can paint between elements inside one). The back-to-front order within a context is: the context element's own background/borders, then descendants in tree order.

A new stacking context is established by:

| Element or property | Condition |
|---|---|
| Document-element ‘svg’; outermost ‘svg’ | always |
| ‘foreignObject’, ‘image’, ‘marker’, ‘mask’, ‘pattern’, ‘symbol’, ‘use’ | always |
| Inner ‘svg’ | `overflow` other than `visible` (the UA stylesheet sets `hidden`) |
| `clip` | other than `auto` (only on viewport-establishing elements, ‘pattern’, ‘mask’) |
| `clip-path`, `mask`, `filter` | other than `none` |
| `opacity` | other than `1` |

‘foreignObject’ follows CSS 2.1 Appendix E stacking rules.

## Painting a graphics element

Graphics elements are shapes, text and raster images. Each is treated as a non-isolated group of its components. Shapes and text can be filled and stroked; shapes (not text) can carry markers. Default order is **fill, then stroke, then markers**, changed by `paint-order`. Fill and stroke are independent, each with its own opacity. Details: [fill-and-stroke](painting/fill-and-stroke/SKILL.md), [gradients-and-patterns](painting/gradients-and-patterns/SKILL.md).

Raster images are resampled to the output device; animated images with the same URL and data are synchronised.

## Groups, opacity and compositing

‘g’ and ‘use’ create compositing groups. Group effects (`opacity`, filters, masking) apply to the group's rendered result, then group transforms, then the blend with the backdrop. Applying any effect makes the group **isolated**.

- Isolated group: start from a transparent (`rgba(0,0,0,0)`) buffer, render children in order, apply filters/effects (in the operating coordinate space), apply group transforms, then blend and composite onto the backdrop.
- Non-isolated group: render children straight onto the group backdrop, applying transforms per element.
- `opacity` is a post-process: the object or group is rendered offscreen as RGBA, then blended with one uniform opacity. `fill-opacity`, `stroke-opacity` and `stop-opacity` act in intermediate operations. Nested opacities multiply (0.5 on a group and 0.5 on a child gives 0.25), and opacity is not commutative across overlapping items.
- `opacity` applies to ‘svg’, ‘g’, ‘symbol’, ‘marker’, ‘a’, ‘switch’, ‘use’ and graphics elements.
- The ‘svg’ element always creates an isolated group. A top-level SVG document is composited on an opaque white backdrop; an embedded one is composited into its parent with opacity preserved.

## `overflow` on viewport-like elements

`overflow: hidden` or `scroll` clips to exactly the SVG viewport; `visible` creates no clip; `auto` means all child content must stay visible (scroll or no clip).

| Element | Initial | UA stylesheet |
|---|---|---|
| root ‘svg’ | visible | n/a |
| other ‘svg’, ‘text’, ‘pattern’, ‘marker’, ‘symbol’, ‘image’, ‘foreignObject’ | visible | hidden |

## Which subskill for which task

| Task | Open |
|---|---|
| Structure, ‘use’/‘symbol’, ‘switch’, ‘defs’, ‘svg’ element | [document-structure](document-structure/SKILL.md) |
| viewBox, transforms, units, bounding boxes, CTM | [coordinate-systems](coordinate-systems/SKILL.md) |
| Attribute value parsing, reflected attributes, SVGLength/SVGAngle/list DOM, SVGGraphicsElement (getBBox, getCTM) | [data-types-and-dom](data-types-and-dom/SKILL.md) |
| Path data, arcs, shapes, outline geometry | [geometry](geometry/SKILL.md) → [paths](geometry/paths/SKILL.md), [basic-shapes](geometry/basic-shapes/SKILL.md) |
| Fill, stroke, dashes, markers, gradients, patterns | [painting](painting/SKILL.md) |
| ‘text’, ‘tspan’, ‘textPath’ | [text](text/SKILL.md) |
| CSS, presentation attributes, property tables | [styling](styling/SKILL.md) |
| href, images, foreignObject, scripts, pointer events | [linking-embedding-scripting](linking-embedding-scripting/SKILL.md) |
| Attribute/element lookup, IDL, SVG 1.1 changes, conformance | [reference](reference/SKILL.md) |

Spec chapter map: 1 Introduction (this page) · 2 Conformance · 3 Rendering model (this page) · 4 Data types and DOM basics · 5 Structure · 6 Styling · 7 Geometry properties · 8 Coordinates · 9 Paths · 10 Shapes · 11 Text · 12 Embedded content · 13 Painting · 14 Paint servers · 15 Scripting/interactivity · 16 Linking · Appendices: A IDL, B Implementation notes, C Accessibility, D Animation, E References, F Elements, G Attributes, H Properties, I IDL index, J Media type, K Changes.

## Coding Golden Rules (MANDATORY)

Always honour these when writing code:

- **KISS:** do **NOT** write **overcomplicated** code!
- **Principle of Least Surprise:** do **NOT** surprise other code readers!
- Make code **intuitive:**
    - So **familiar** it's easy to **learn**.
    - So **simple** it's easy to **understand**.
    - So **idiomatic** it's easy to **read and write**.
    - So **self-explanatory** that **code documentation** is mostly **code itself**.
    - So **lean** there is **just what's needed**, no more no less.
- **Add code comments** for other agents to follow:
    - **ONLY** when strictly required, i.e. when code itself would't be enough.
    - **Helpful** for **understanding the codebase.**
    - **Useful** to resume work by other agents.
    - **Same intuitiveness principles** as for code.

## Subskills

Read the one that matches your task:

- [document-structure](document-structure/SKILL.md): SVG document structure: the svg element and nesting, g, defs, symbol, use (shadow tree, instances), switch and conditional processing, desc/title/metadata, the 'id'/'class'/'style'/'lang' core attributes, and the SVGSVGElement, SVGGElement, SVGUseElement DOM interfaces, plus accessibility and animation pointers. Use when building or traversing an SVG tree, resolving use references, handling systemLanguage, or implementing SVGSVGElement methods.
- [coordinate-systems](coordinate-systems/SKILL.md): SVG coordinate systems, units, and transformations: the initial viewport and user space, viewBox, the transform property (defined by CSS Transforms) with the SVGTransform and SVGTransformList DOM, preserveAspectRatio, viewport-establishing elements, CSS length units (px, mm, in, pt, em, %), objectBoundingBox vs userSpaceOnUse units, bounding boxes (getBBox), and vector-effect. Use when computing the CTM, converting units, fitting a viewBox into a viewport, flattening nested transforms, or mapping SVG user units to physical dimensions.
- [data-types-and-dom](data-types-and-dom/SKILL.md): SVG attribute syntax and DOM basics (spec chapter 4): how attribute values are parsed (CSS value syntax, initial values, invalid values, presentation-attribute unitless lengths), how the SVG DOM reflects attributes (baseVal/animVal, SVGAnimated* interfaces), and the core interfaces SVGElement, SVGGraphicsElement (getBBox, getCTM, getScreenCTM), SVGGeometryElement (getTotalLength, getPointAtLength, isPointInFill, isPointInStroke), SVGNumber, SVGLength, SVGAngle, the list interfaces (SVGNumberList, SVGLengthList, SVGStringList), SVGUnitTypes and the SVGTests, SVGFitToViewBox, SVGURIReference mixins. Use when parsing or serializing attribute values, resolving SVGLength to user units, or scripting against reflected attributes.
- [geometry](geometry/SKILL.md): SVG geometry: the geometry properties (x, y, width, height, cx, cy, r, rx, ry) and the two ways SVG defines shape outlines, path data and basic shapes. Use when you need to turn any SVG graphics element into outline geometry; pick the paths or basic-shapes subskill for the details.
- [painting](painting/SKILL.md): SVG painting overview: how fills, strokes, markers and paint servers (gradients, patterns) fit together. Use when a task involves how SVG content is colored or outlined; pick fill-and-stroke for fill/stroke/marker properties or gradients-and-patterns for paint server elements.
- [text](text/SKILL.md): SVG text: the text, tspan and textPath elements, text content layout (x/y/dx/dy/rotate lists, text-anchor, dominant-baseline, alignment-baseline, baseline-shift), writing modes and bidi, white-space handling, inline-size wrapping, font properties, textLength and lengthAdjust, text on a path (startOffset, side, path), glyph and character addressing, and the SVGTextContentElement/SVGTextPositioningElement DOM. Use when laying out or converting text, resolving per-character positioning, or implementing getBBox or getSubStringLength for text.
- [styling](styling/SKILL.md): How SVG is styled: presentation attributes versus CSS properties, the style element and style attribute, stylesheet languages, CSS selectors and cascade as applied to SVG, inheritance, the UA stylesheet, and the full property index (initial values, applicability, inheritance, percentages, animation type). Use when resolving computed styles, handling presentation attributes, parsing style blocks, or looking up the initial value or inheritance of an SVG property.
- [linking-embedding-scripting](linking-embedding-scripting/SKILL.md): How SVG connects to the outside world: URL references and links, embedded content such as raster and SVG images and HTML foreignObject, and scripting and interaction. Use when a task involves href, a, view/fragment identifiers, image, foreignObject, script, event attributes or pointer-events; pick the matching subskill.
- [reference](reference/SKILL.md): Lookup material for SVG 2: the element index, the attribute index (every attribute and the elements it applies to), the IDL definitions of the SVG DOM interfaces, the list of changes from SVG 1.1, and conformance rules. Use when you need to look up which elements accept an attribute, the exact IDL of an interface, what changed from SVG 1.1, or what a conforming processor must do.

## Source docs

Verbatim copies, for details not covered above:

- [intro.md](references/intro.md)
- [render.md](references/render.md)
