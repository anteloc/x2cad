---
name: styling
description: 'How SVG is styled: presentation attributes versus CSS properties, the style element and style attribute, stylesheet languages, CSS selectors and cascade as applied to SVG, inheritance, the UA stylesheet, and the full property index (initial values, applicability, inheritance, percentages, animation type). Use when resolving computed styles, handling presentation attributes, parsing style blocks, or looking up the initial value or inheritance of an SVG property.'
---

# Styling SVG with CSS

How SVG content is styled: the ‘style’ element, external stylesheets, the `class` and `style` attributes, presentation attributes and their cascade position, the properties every SVG UA must support, the required UA stylesheet, and the index of SVG-defined properties. Use it to compute styles, parse stylesheets, or look up a property's initial value and inheritance. Value-parsing rules for attributes are in [data-types-and-dom](../data-types-and-dom/SKILL.md); use-element style scoping is in [document-structure](../document-structure/SKILL.md).

## Mechanisms (all must be supported)

SVG user agents must support every CSS styling mechanism below. Inline stylesheets (‘style’ element, `style` attribute) are **required** in SVG 2; SVG 1.1 did not require them.

| Mechanism | Rules |
|---|---|
| ‘style’ element | Never-rendered (UA stylesheet `display: none`, important); content is character data; attributes `type`, `media`, `title` plus core/event attributes; processing identical to the HTML ‘style’ element; DOM `SVGStyleElement`. `type` defaults to CSS and is **obsolete**. `media` is a media query list (absent: always applies). `title` supports alternate stylesheets. |
| External sheets | An element in the **HTML namespace** named `link` with `rel="stylesheet"` is processed as in HTML. It cannot be parsed into an inline SVG fragment in `text/html`, but XML syntax can place it in the HTML namespace. Alternatives: `@import` inside an inline sheet; in XML documents the `<?xml-stylesheet?>` processing instruction. |
| Sheets in HTML documents | An SVG or HTML ‘style’ in an HTML document applies to all HTML and inline SVG content; an HTML ‘style’ in an SVG document applies to the SVG document. |
| `class` attribute | Set of space-separated tokens, animatable, addressed by selectors; reflected as `className` (deprecated; use `classList`). |
| `style` attribute | Parsed as a declaration-list, not animatable. Same semantics as HTML. |

## Presentation attributes

Attributes whose name matches (or resembles) a CSS property and whose value is parsed as a value of that property.

- Cascade: they contribute to the **author level**, before all other author stylesheets, with **specificity 0**.
- Parsed as values, not declarations: `!important` inside makes the value **invalid**. Unitless lengths and angles are allowed in attributes (see [data-types-and-dom](../data-types-and-dom/SKILL.md)).
- Only SVG-namespace elements support them. Same-named attributes that are not presentation attributes (e.g. `x` on ‘text’/‘tspan’, `r` on ‘radialGradient’) must not take part in the cascade or inheritance.
- Name = property name in lower case, except the transform ones below. Animating one equals animating the property. **New properties will not gain presentation attributes**; prefer CSS properties.

| Properties | Elements supporting the presentation attribute |
|---|---|
| `cx`, `cy` | ‘circle’, ‘ellipse’ |
| `r` | ‘circle’ |
| `rx`, `ry` | ‘ellipse’, ‘rect’ |
| `x`, `y`, `width`, `height` | ‘foreignObject’, ‘image’, ‘rect’, ‘svg’, ‘symbol’, ‘use’ |
| `d` | ‘path’ |
| `fill` | any SVG element except animation elements (their ‘fill’ attribute is different) |
| `transform` | any SVG element except ‘pattern’, ‘linearGradient’, ‘radialGradient’ |
| ‘patternTransform’ | ‘pattern’ (maps to `transform`) |
| ‘gradientTransform’ | ‘linearGradient’, ‘radialGradient’ (maps to `transform`) |
| `alignment-baseline`, `baseline-shift`, `clip-path`, `clip-rule`, `color`, `color-interpolation`, `color-interpolation-filters`, `cursor`, `direction`, `display`, `dominant-baseline`, `fill-opacity`, `fill-rule`, `filter`, `flood-color`, `flood-opacity`, `font-family`, `font-size`, `font-size-adjust`, `font-stretch`, `font-style`, `font-variant`, `font-weight`, `glyph-orientation-vertical`, `image-rendering`, `letter-spacing`, `lighting-color`, `marker-end`, `marker-mid`, `marker-start`, `mask`, `mask-type`, `opacity`, `overflow`, `paint-order`, `pointer-events`, `shape-rendering`, `stop-color`, `stop-opacity`, `stroke`, `stroke-dasharray`, `stroke-dashoffset`, `stroke-linecap`, `stroke-linejoin`, `stroke-miterlimit`, `stroke-opacity`, `stroke-width`, `text-anchor`, `text-decoration`, `text-overflow`, `text-rendering`, `transform-origin`, `unicode-bidi`, `vector-effect`, `visibility`, `white-space` | any SVG element |

## Properties every SVG UA must support

All properties defined in the spec, plus:

- `display`, `overflow`, `visibility` (CSS 2); `cursor`, `text-overflow` (CSS Overflow 3)
- `clip-path`, `clip-rule`, `mask` (CSS Masking 1); `color`, `opacity` (CSS Color 3)
- `color-interpolation-filters`, `filter`, `flood-color`, `flood-opacity`, `lighting-color` (Filter Effects 1); `isolation` (Compositing 1)
- `transform`, `transform-box`, `transform-origin` (CSS Transforms 1)
- `letter-spacing`, `text-align`, `text-align-last`, `text-indent`, `word-spacing` (CSS Text 3); `white-space` (CSS Text 4)
- `vertical-align`, `dominant-baseline`, `alignment-baseline`, `baseline-shift` (CSS Inline 3)
- `direction`, `text-orientation`, `writing-mode` (CSS Writing Modes 3)
- `font`, `font-family`, `font-feature-settings`, `font-kerning`, `font-size`, `font-size-adjust`, `font-stretch`, `font-style`, `font-variant` (and subproperties), `font-weight` (CSS Fonts 3)
- `text-decoration`, `text-decoration-line`, `text-decoration-style`, `text-decoration-color` (CSS Text Decoration 3)

Also required: `@media`, `@import`, `@charset`, `@font-face`; all CSS 2.1 pseudo-classes (`:hover`, `:link`, `:active`, `:visited`, `:focus`, `:first-child`, `:lang`); `::first-letter` and `::first-line` (on ‘text’).

## User agent stylesheet (required)

```css
@namespace url(http://www.w3.org/2000/svg);
@namespace xml url(http://www.w3.org/XML/1998/namespace);
svg:not(:root), image, marker, pattern, symbol { overflow: hidden; }
*:not(svg),
*:not(foreignObject) > svg {
  transform-origin: 0 0;
}
*[xml|space=preserve] {
  white-space-collapse: preserve-spaces;
}
:link, :visited {
  cursor: pointer;
}
```

- SVG overrides CSS Transforms' `transform-origin: 50% 50%` default to `0 0`; only the root ‘svg’ and ‘svg’ children of ‘foreignObject’ (or of non-SVG-namespace elements) transform around their center.
- Interactive UAs must give `:focus` a distinctive style (normally `outline`) and `::selection` an appropriate highlight.
- The element chapters also say the UA stylesheet must set `display: none` (with importance over author rules) on ‘defs’, ‘symbol’, ‘marker’, ‘title’, ‘desc’, ‘metadata’, ‘style’, ‘script’ and paint servers, but the listing above no longer includes `display` rules: the March 2026 change list records dropping `display: inline`/`display: none` from the UA stylesheet requirement (issue 828). Treat these as never-rendered elements either way (see the [root skill](../SKILL.md)).
- **OpenType (SVG-in-OpenType glyphs)** needs an extra sheet: `svg|text, svg|foreignObject { display: none !important; }` and
  `:root { fill: context-fill; fill-opacity: context-fill-opacity; stroke: context-stroke; stroke-opacity: context-stroke-opacity; stroke-width: context-value; stroke-dasharray: context-value; stroke-dashoffset: context-value; }`. The context element for a glyph is the corresponding text content element.

## Property index (SVG-defined properties)

All visual media. "Shapes" = path and basic shapes; "S+T" = shapes and text content elements. Percentages: "vw/vh" = viewport width/height, "diag" = normalized viewport diagonal.

| Property | Values | Initial | Applies to | Inh. | Percentages |
|---|---|---|---|---|---|
| `color-interpolation` | `auto \| sRGB \| linearRGB` | `sRGB` | container, graphics, gradient elements, ‘use’, ‘animate’ | yes | n/a |
| `cx`, `cy` | `<length-percentage>` | `0` | ‘circle’, ‘ellipse’ | no | vw / vh |
| `r` | `<length-percentage>` | `0` | ‘circle’ | no | diag |
| `rx`, `ry` | `<length-percentage> \| auto` | `auto` | ‘ellipse’, ‘rect’ | no | vw / vh |
| `x`, `y` | `<length-percentage>` | `0` | ‘svg’, ‘rect’, ‘image’, ‘foreignObject’ | no | vw / vh |
| `fill` | `<paint>` | `black` | S+T | yes | n/a |
| `fill-opacity`, `stroke-opacity` | `<'opacity'>` | `1` | S+T | yes | n/a |
| `fill-rule` | `nonzero \| evenodd` | `nonzero` | S+T | yes | n/a |
| `stroke` | `<paint>` | `none` | S+T | yes | n/a |
| `stroke-width` | `<length-percentage> \| <number>` | `1px` | S+T | yes | diag |
| `stroke-dasharray` | `none \| <dasharray>` | `none` | S+T | yes | diag |
| `stroke-dashoffset` | `<length-percentage> \| <number>` | `0` | S+T | yes | diag |
| `stroke-linecap` | `butt \| round \| square` | `butt` | S+T | yes | n/a |
| `stroke-linejoin` | `miter \| round \| bevel` | `miter` | S+T | yes | n/a |
| `stroke-miterlimit` | `<number>` (non-negative) | `4` | S+T | yes | n/a |
| `paint-order` | `normal \| [ fill \|\| stroke \|\| markers ]` | `normal` | S+T | yes | n/a |
| `marker-start`, `marker-mid`, `marker-end` (and `marker`) | `none \| <url>` | `none` | shapes | yes | n/a |
| `shape-rendering` | `auto \| optimizeSpeed \| crispEdges \| geometricPrecision` | `auto` | shapes | yes | n/a |
| `text-rendering` | `auto \| optimizeSpeed \| optimizeLegibility \| geometricPrecision` | `auto` | ‘text’ | yes | n/a |
| `image-rendering` | `auto \| optimizeSpeed \| optimizeQuality` | `auto` | images | yes | n/a |
| `pointer-events` | `auto \| bounding-box \| visiblePainted \| visibleFill \| visible \| …` | `auto` | container, graphics elements, ‘use’ | yes | n/a |
| `stop-color` | `<'color'>` | `black` | ‘stop’ | no | n/a |
| `stop-opacity` | `<'opacity'>` | `1` | ‘stop’ | no | n/a |
| `text-anchor` | `start \| middle \| end` | `start` | text content elements | yes | n/a |
| `vector-effect` | `non-scaling-stroke \| none` (full list in [coordinate-systems](../coordinate-systems/SKILL.md)) | `none` | graphics elements, ‘use’ | no | n/a |

The index does not list `d`, `path-length`, `width` or `height` (defined in their chapters: [paths](../geometry/paths/SKILL.md), [geometry](../geometry/SKILL.md)). For the animation type and computed value columns, read the verbatim copy `references/propidx.md`.

## Source docs

Verbatim copies, for details not covered above:

- [styling.md](references/styling.md)
- [propidx.md](references/propidx.md)
