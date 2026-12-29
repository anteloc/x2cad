# Styling SVG with CSS

Use this to compute styles, parse style sheets, or decide between attributes and CSS. Chapter 6 is `references/docs/styling.md`. Per-property values, initial values and inheritance are in the property index.

## Mechanisms (§6.1–6.5)

All of these must be supported, and inline style sheets are **required** in SVG 2:

- the ‘style’ element (processed like HTML's; `type` is obsolete, `media` takes a media query list);
- external sheets through an HTML-namespace `link rel="stylesheet"`, `@import`, or `<?xml-stylesheet?>` in XML;
- the `class` attribute, which is animatable;
- the `style` attribute (a declaration list, not animatable).

In an HTML page, ‘style’ elements apply to the page and to inline SVG alike.

## Presentation attributes (§6.6)

- Attributes like `fill="red"` or `stroke-width="2"` are **presentation attributes**. They sit at the author level, **before** every author style sheet, with **specificity 0**. Any CSS rule therefore beats them, and `style=""` beats everything at author level.
- They are parsed as CSS *values*, so `!important` inside one makes it **invalid**.
- Unitless numbers are allowed, as `stroke-width="2"` (see the attribute syntax in chapter 4).
- The name is the property name in lower case, with these exceptions:
  - `transform` is the presentation attribute for `transform` on most elements.
  - ‘gradientTransform’ maps to `transform` on gradients, and ‘patternTransform’ on ‘pattern’.
- The **geometry properties** have presentation attributes only on designated elements: `cx`/`cy` on circle and ellipse, `x/y/width/height` on rect, image, svg, symbol, use and foreignObject, `r`, `rx`/`ry` and `d` likewise. The same names elsewhere, such as `x` on ‘text’ or `r` on ‘radialGradient’, are ordinary attributes that take no part in the cascade.
- Only SVG-namespace elements accept presentation attributes. New CSS properties will not get any, so prefer CSS for new features.
- The table of properties and their elements is in §6.6.

## What converters and renderers must handle

- **Required properties (§6.7):** the spec's own properties, plus a list from other CSS modules. It includes `display`, `visibility`, `overflow`, `opacity`, `clip-path`, `mask`, `filter`, `transform`, `transform-origin`, `transform-box`, the font and text properties, `writing-mode` and `white-space`.
- **Required CSS features (§6.9):** `@media`, `@import`, `@charset`, `@font-face`, the CSS 2.1 pseudo-classes, and `::first-letter`/`::first-line` on text.
- **User agent style sheet (§6.8):**
  - `overflow: hidden` on inner ‘svg’, ‘image’, ‘marker’, ‘pattern’ and ‘symbol’.
  - `transform-origin: 0 0` on SVG elements, so they rotate and scale about the origin rather than the CSS default 50% 50%. Root ‘svg’ elements, and ‘svg’ inside ‘foreignObject’ or non-SVG parents, still use their center.
  - `xml:space="preserve"` maps to `white-space-collapse: preserve-spaces`.
  - `:link`/`:visited` get `cursor: pointer`.
- **Spec inconsistency:** the element sections still say the user agent style sheet must set `display: none` on ‘defs’, ‘title’, ‘desc’, ‘metadata’ and ‘symbol’, but the §6.8 listing has no `display` rules. Treat those elements as never rendered either way, as the rendering model defines them.
- The §3.11 overflow table also disagrees with §6.8 for ‘text’ and ‘foreignObject’. Appendix K records that inner ‘svg’ and ‘foreignObject’ lost `overflow: hidden` at one point.

## Pitfalls

- To override a presentation attribute from CSS you need nothing special, because any rule wins. To beat a `style` attribute, a sheet needs `!important`.
- Inside ‘use’ shadow trees, selectors match the cloned subtree only. The document-structure topic covers this.
- `fill` on animation elements is a different attribute, not the paint property.
- SVG-in-OpenType glyphs need an extra user agent sheet with `context-fill`/`context-stroke` (end of §6.8).
- DOM: `SVGStyleElement` (§6.10). `className` is deprecated in favour of `classList`.

## Source docs

- `references/docs/styling.md`
