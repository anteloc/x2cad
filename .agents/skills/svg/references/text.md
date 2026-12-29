# Text: text, tspan, textPath

Use this to lay out, convert or measure SVG text, or to resolve per-character positions. Chapter 11 is `references/docs/text.md`. It is the longest chapter, so jump by section number.

## Model (§11.1–11.3)

- ‘text’ is a CSS block. ‘tspan’, ‘textPath’ and ‘a’ inside it are inline.
- Text takes transforms, fill, stroke, clipping and masking, but **no markers**. `objectBoundingBox` effects on a ‘tspan’ use the bounding box of the whole ‘text’.
- **Addressable characters** are what the position lists count. Collapsed white space and `display:none` content don't count. Lists index by **Unicode code point**, while DOM methods index by **UTF-16 code unit**.
- A **text chunk** starts at each absolute position (an `x`/`y` value or a forced line break). Anchoring, ligatures and bidi reordering work within a chunk.
- The text starts at `x`/`y` on the ‘text’ (default 0,0), on the **baseline**. The baseline comes from `dominant-baseline`, and SVG 2 removed some of its values (§11.10.2.5).
- Viewers must support **WOFF** fonts (§11.1.2).

## Positioning attributes (§11.2)

- `x`, `y`, `dx`, `dy` and `rotate` are lists, one value per addressable character of the element and its descendants.
  - `x`/`y` set absolute positions. `dx`/`dy` add cumulative shifts.
  - Characters past the end of a list take the nearest ancestor's value, or else continue.
  - **`rotate` reuses its last value** for the remaining characters.
- Bidi text is reordered first, and the lists move with the characters (§11.2.2).
- `textLength` + `lengthAdjust` (`spacing` | `spacingAndGlyphs`) force a total advance. They are ignored with `inline-size` or forced line breaks.

## Layout (§11.3–11.7)

- The algorithm (§11.5): CSS layout, then `dx`/`dy`, then `textLength`, then `x`/`y`, then **`text-anchor` per chunk**, then the path.
- `text-anchor` is `start`, `middle` or `end`. Start and end swap under right-to-left `direction`.
- **Pre-formatted** text is the default: a single line with no wrapping, as in SVG 1.1. Make more lines with `tspan x=… dy=…`, or with `white-space: pre`/`pre-line`, which uses `line-height` (§11.6).
- **Auto-wrapped** text needs `inline-size` on ‘text’ (§11.4.1, §11.7). Then `text-align`, hyphenation and `text-overflow` apply, and position lists other than the first are ignored.
- **White space (§11.10.3):** `white-space` is preferred, and when set it overrides `xml:space`.
  - Legacy `xml:space="default"` removes newlines, turns tabs into spaces, trims the ends and collapses runs.
  - `preserve` turns newlines and tabs into spaces and keeps every space.
  - Positions count characters *after* this processing.

## Text on a path (§11.8)

- The path comes from `path` (inline data) if it yields valid segments. Otherwise it comes from `href` to a ‘path’ **or a basic shape**. An invalid `href` puts the ‘textPath’ in error, and **none of its content renders**.
- The path is read in the ‘text’ element's coordinate system. The referenced element's `transform` applies on top of that.
- `startOffset` (length or % of the path length) and `text-anchor` place the text.
  - `side="right"` reverses the path. `method` is `align` or `stretch`, and `spacing` is `exact` or `auto`.
  - Along a horizontal path, `x` gives absolute **distances along the path**, and `y` is ignored.
- Each glyph's midline is placed at its advance midpoint on the path, perpendicular to the chord (§11.8.3). **Glyphs whose midpoint falls off an open path are not drawn.** A closed path places all glyphs in one loop.
- Text after the ‘textPath’ continues from the path's end point.

## Painting (§11.9, §11.11)

- Each chunk is one equivalent path with **one subpath per glyph**, filled and stroked under `paint-order`. `fill-rule` does not apply to text.
- Subpath starts and directions are undefined, so dashed text strokes may differ between renderers.
- `text-decoration` takes its fill and stroke from the element that declares it.

## Properties (§11.10)

Most text properties come from CSS: fonts, `letter-spacing`, `word-spacing`, `writing-mode`, `direction`, baselines. The SVG notes:

- `glyph-orientation-horizontal` and `kerning` are removed. Use `font-kerning`.
- `glyph-orientation-vertical` maps onto `text-orientation`.
- SVG 1.1 `writing-mode` values must be converted. `letter-spacing` lost its percentages.

## DOM (§11.13)

- `SVGTextContentElement` offers `getNumberOfChars`, `getComputedTextLength` (which excludes dx/dy), `getSubStringLength`, `get{Start,End}PositionOfChar`, `getExtentOfChar`, `getRotationOfChar` and `getCharNumAtPosition`.
- `SVGTextPositioningElement` holds the x/y/dx/dy/rotate lists. `SVGTextPathElement` holds startOffset, method and spacing.
- The spec has no DOM method for turning text into outlines.

## Source docs

- `references/docs/text.md`
