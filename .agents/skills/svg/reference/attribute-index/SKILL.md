---
name: attribute-index
description: 'The SVG 2 attribute index: a table of every attribute defined in the language, the elements each may be specified on, whether it is animatable, and the presentation attributes table. Use when checking whether an attribute is valid on an element, or locating the spec section that defines an attribute.'
---

# SVG 2 Attribute Index

Appendix G (informative): every attribute defined in the language, the elements it may be specified on, and whether it is animatable. Use it to check that an attribute is valid on an element, or to find which chapter defines it. The full table is in the verbatim copy `references/attindex.md`, where each row links to the defining section; this page summarizes its layout and the non-obvious entries.

## How the table is organised

Two sections:

1. **G.1 Regular attributes**: columns *Attribute*, *Elements on which the attribute may be specified*, *Anim.* (✓ if animatable). The same attribute name can appear in several rows when its definition differs per element (e.g. `href` on ‘a’ is animatable, on ‘script’ is not; `dx` on ‘text’ and on ‘feOffset’ are separate rows).
2. **G.2 Presentation attributes** (handled separately, see [styling](../../styling/SKILL.md) for which elements accept each).

Presentation attributes in G.2: `alignment-baseline`, `baseline-shift`, `clip`, `clip-path`, `clip-rule`, `color`, `color-interpolation`, `color-interpolation-filters`, `cursor`, `direction`, `display`, `dominant-baseline`, `fill`, `fill-opacity`, `fill-rule`, `filter`, `flood-color`, `flood-opacity`, `font-family`, `font-size`, `font-size-adjust`, `font-stretch`, `font-style`, `font-variant`, `font-weight`, `glyph-orientation-horizontal`, `glyph-orientation-vertical`, `image-rendering`, `letter-spacing`, `lighting-color`, `marker-end`, `marker-mid`, `marker-start`, `mask`, `mask-type`, `opacity`, `overflow`, `paint-order`, `path-length`, `pointer-events`, `shape-rendering`, `stop-color`, `stop-opacity`, `stroke`, `stroke-dasharray`, `stroke-dashoffset`, `stroke-linecap`, `stroke-linejoin`, `stroke-miterlimit`, `stroke-opacity`, `stroke-width`, `text-anchor`, `text-decoration`, `text-rendering`, `transform`, `transform-origin`, `unicode-bidi`, `vector-effect`, `visibility`, `word-spacing`, `writing-mode`. (Note: this list differs slightly from the Styling chapter's table, which also names `text-overflow` and `white-space`, and not `clip`, `path-length` or the horizontal glyph orientation; the chapter-5/6 text defines the rules.)

## Attributes by family (where they apply)

| Family | Attributes → elements |
|---|---|
| Core, on (almost) every element | `id`, `class`, `style`, `lang`, `xml:space`, `tabindex`, `autofocus`; `class` is the only core attribute marked animatable |
| Conditional processing | `requiredExtensions`, `systemLanguage` on ‘a’, animation elements, shapes, ‘foreignObject’, ‘g’, ‘image’, ‘switch’, ‘svg’, ‘symbol’, ‘text’, ‘textPath’, ‘tspan’, ‘use’ … (not animatable) |
| ARIA | `role` and all `aria-*` on ‘a’, shapes, ‘foreignObject’, ‘g’, ‘image’, ‘svg’, ‘switch’, ‘symbol’, ‘text’, ‘textPath’, ‘tspan’, ‘use’, ‘view’ |
| Event attributes | `on*` for all supported events on most elements; `onabort`, `onerror`, `onresize`, `onscroll`, `onunload` also on ‘svg’ specifically (Window events); `onbegin`, `onend`, `onrepeat` on animation elements |
| Viewport/fit | `viewBox` on ‘marker’, ‘pattern’, ‘svg’, ‘symbol’, ‘view’; `preserveAspectRatio` also on ‘feImage’, ‘image’; `refX`/`refY` on ‘marker’ and ‘symbol’; `transform` on ‘svg’ (animatable) |
| Shapes | `pathLength` on ‘circle’, ‘ellipse’, ‘line’, ‘path’, ‘polygon’, ‘polyline’, ‘rect’; `points` on ‘polygon’, ‘polyline’; `x1`, `y1`, `x2`, `y2` on ‘line’ and ‘linearGradient’ |
| Gradients | `gradientUnits`, `gradientTransform`, `spreadMethod`, `href` on both gradient types; `cx`, `cy`, `r`, `fx`, `fy`, `fr` on ‘radialGradient’; `offset` on ‘stop’ (and `feFunc*`) |
| Patterns | `patternUnits`, `patternContentUnits`, `patternTransform`, `x`, `y`, `width`, `height`, `viewBox`, `preserveAspectRatio`, `href` on ‘pattern’ |
| Markers | `markerUnits`, `markerWidth`, `markerHeight`, `orient`, `refX`, `refY`, `viewBox`, `preserveAspectRatio` on ‘marker’ |
| Masks and clips | `maskUnits`, `maskContentUnits`, `x`, `y`, `width`, `height` on ‘mask’; `clipPathUnits` on ‘clipPath’ |
| Text | `x`, `y`, `dx`, `dy`, `rotate`, `textLength`, `lengthAdjust` on ‘text’/‘tspan’ (`textLength`/`lengthAdjust` also on ‘textPath’); `href`, `startOffset`, `method`, `spacing`, `side`, `path` on ‘textPath’ |
| Linking | `href` on ‘a’, ‘image’, ‘use’, ‘script’ (non-animatable), ‘mpath’, ‘textPath’, gradients, ‘pattern’, ‘feImage’; deprecated `xlink:href` and `xlink:title` on the same elements; ‘a’ also: `target`, `download`, `ping`, `rel`, `hreflang`, `type`, `referrerpolicy` |
| Scripts/styles | `type`, `crossorigin` on ‘script’; `type`, `media`, `title` on ‘style’; `crossorigin` on ‘image’, ‘feImage’ |
| Animation (separate spec) | `attributeName`, `begin`, `end`, `dur`, `min`, `max`, `restart`, `repeatCount`, `repeatDur`, `fill` (animation `fill`, not the property), `from`, `to`, `by`, `values`, `keyTimes`, `keySplines`, `calcMode`, `additive`, `accumulate`, `keyPoints`, `path`, `rotate`, `origin` (animateMotion), `type` (animateTransform), `href` (animation target) |
| Filter primitives (Filter Effects) | `in`, `in2`, `result`, `x`, `y`, `width`, `height`, `filterUnits`, `primitiveUnits`, and per-primitive attributes such as `stdDeviation`, `dx`, `dy`, `mode`, `operator`, `k1`..`k4`, `values`, `type`, `kernelMatrix`, `order`, `divisor`, `bias`, `edgeMode`, `baseFrequency`, `numOctaves`, `seed`, `stitchTiles`, `scale`, `xChannelSelector`, `yChannelSelector`, `radius`, `surfaceScale`, `specularConstant`, `specularExponent`, `diffuseConstant`, `azimuth`, `elevation`, `x`/`y`/`z`, `pointsAtX/Y/Z`, `limitingConeAngle`, `tableValues`, `slope`, `intercept`, `amplitude`, `exponent`, `offset` |
| Document timeline (‘svg’ only) | `playbackorder`, `timelinebegin` |

Window-level event attributes with **no element** listed in the table (HTML window events): `onafterprint`, `onbeforeprint`, `onhashchange`, `onmessage`, `onoffline`, `ononline`, `onpagehide`, `onpageshow`, `onpopstate`, `onstorage`, `onunload`.

## Lookup procedure

1. Grep `references/attindex.md` for `| [name](` to list every row for that attribute (watch for several rows).
2. Read the *Elements* cell for valid placement and the last column for animatability.
3. Follow the link in the first column to the defining section. Anything linking to `w3c.github.io/svgwg/specs/animations/` (SVG Animations) or `drafts.csswg.org/filter-effects-1/` is defined outside this spec.
4. For the property side of presentation attributes (initial value, inheritance), use [styling](../../styling/SKILL.md).

## Source docs

Verbatim copies, for details not covered above:

- [attindex.md](references/attindex.md)
