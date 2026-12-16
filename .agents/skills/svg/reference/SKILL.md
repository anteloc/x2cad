---
name: reference
description: 'Lookup material for SVG 2: the element index, the attribute index (every attribute and the elements it applies to), the IDL definitions of the SVG DOM interfaces, the list of changes from SVG 1.1, and conformance rules. Use when you need to look up which elements accept an attribute, the exact IDL of an interface, what changed from SVG 1.1, or what a conforming processor must do.'
---

# SVG 2 Reference Material

Lookup-oriented pages of the spec: the element index (below), the attribute index, the DOM IDL, SVG 1.1 changes, and conformance rules. Use it when you need to know whether something exists, where it is defined, or what a conforming processor must do.

| Question | Open |
|---|---|
| Which attributes exist, and on which elements? | [attribute-index](attribute-index/SKILL.md) |
| What is the exact IDL or inheritance of an interface? | [dom-idl](dom-idl/SKILL.md) |
| What changed, was removed, or was deprecated since SVG 1.1? | [changes-from-svg11](changes-from-svg11/SKILL.md) |
| Which processing mode, error handling, or conformance class applies? | [conformance](conformance/SKILL.md) |
| Initial value, inheritance, or applicability of a property | [styling](../styling/SKILL.md) |

## Element index (Appendix F)

All elements in the SVG language, with the skill that defines them:

| Elements | Defined in |
|---|---|
| ‘svg’, ‘g’, ‘defs’, ‘symbol’, ‘use’, ‘switch’, ‘desc’, ‘title’, ‘metadata’ | [document-structure](../document-structure/SKILL.md) |
| ‘path’ | [paths](../geometry/paths/SKILL.md) |
| ‘rect’, ‘circle’, ‘ellipse’, ‘line’, ‘polyline’, ‘polygon’ | [basic-shapes](../geometry/basic-shapes/SKILL.md) |
| ‘marker’ | [fill-and-stroke](../painting/fill-and-stroke/SKILL.md) |
| ‘linearGradient’, ‘radialGradient’, ‘stop’, ‘pattern’ | [gradients-and-patterns](../painting/gradients-and-patterns/SKILL.md) |
| ‘text’, ‘tspan’, ‘textPath’ | [text](../text/SKILL.md) |
| ‘style’ | [styling](../styling/SKILL.md) |
| ‘a’, ‘view’ | [linking](../linking-embedding-scripting/linking/SKILL.md) |
| ‘image’, ‘foreignObject’ | [embedded-content](../linking-embedding-scripting/embedded-content/SKILL.md) |
| ‘script’ | [scripting-and-events](../linking-embedding-scripting/scripting-and-events/SKILL.md) |
| ‘clipPath’, ‘mask’ | CSS Masking (outside this spec) |
| ‘filter’, ‘feBlend’, ‘feColorMatrix’, ‘feComponentTransfer’, ‘feComposite’, ‘feConvolveMatrix’, ‘feDiffuseLighting’, ‘feDisplacementMap’, ‘feDistantLight’, ‘feDropShadow’, ‘feFlood’, ‘feFuncA’, ‘feFuncB’, ‘feFuncG’, ‘feFuncR’, ‘feGaussianBlur’, ‘feImage’, ‘feMerge’, ‘feMergeNode’, ‘feMorphology’, ‘feOffset’, ‘fePointLight’, ‘feSpecularLighting’, ‘feSpotLight’, ‘feTile’, ‘feTurbulence’ | Filter Effects (outside this spec) |
| ‘animate’, ‘animateMotion’, ‘animateTransform’, ‘mpath’, ‘set’ | SVG Animations (outside this spec) |

Not elements in SVG 2 any more: SVG fonts, ‘tref’, ‘altGlyph*’, ‘cursor’, ‘solidcolor’, ‘mesh*’, ‘hatch*’, ‘discard’ (see [changes-from-svg11](changes-from-svg11/SKILL.md)).

## Other appendices

- **Appendix B** (implementation notes: arc conversion, high precision) is in [paths](../geometry/paths/SKILL.md).
- **Appendix C** (accessibility) and **D** (animation overview) are summarised in [document-structure](../document-structure/SKILL.md).
- **Appendix H** (property index) is in [styling](../styling/SKILL.md); **Appendix J** (media type) is in [conformance](conformance/SKILL.md).
- **Appendix E** (references/bibliography) is not included in this skill tree.

## Subskills

Read the one that matches your task:

- [attribute-index](attribute-index/SKILL.md): The SVG 2 attribute index: a table of every attribute defined in the language, the elements each may be specified on, whether it is animatable, and the presentation attributes table. Use when checking whether an attribute is valid on an element, or locating the spec section that defines an attribute.
- [dom-idl](dom-idl/SKILL.md): The SVG 2 DOM IDL: the complete IDL definitions for all SVG interfaces (SVGElement, SVGGraphicsElement, SVGGeometryElement, SVGSVGElement, SVGLength, SVGTransform, ...) and the IDL index linking each interface to its chapter. Use when writing or checking code against the SVG DOM API, or finding which chapter defines an interface.
- [changes-from-svg11](changes-from-svg11/SKILL.md): Differences between SVG 2 and SVG 1.1: removed, deprecated, and new elements, attributes, properties and DOM; behavior changes such as xlink:href to href, auto-sized markers, paint-order, context paint, and the removal of SVG fonts. Use when porting SVG 1.1 content, supporting both versions, or deciding whether a legacy feature is still allowed.
- [conformance](conformance/SKILL.md): SVG conformance: processing modes (dynamic interactive, animated, secure animated, static, secure static) for documents and sub-resources, document conformance classes (stand-alone files, markup fragments, DOM subtrees), error processing, software conformance classes (generators, authoring tools, servers, interpreters, viewers) and the image/svg+xml media type registration. Use when deciding which features a renderer must support or how to treat an invalid SVG document.

## Source docs

Verbatim copies, for details not covered above:

- [eltindex.md](references/eltindex.md)
