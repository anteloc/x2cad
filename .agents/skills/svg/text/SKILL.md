---
name: text
description: 'SVG text: the text, tspan and textPath elements, text content layout (x/y/dx/dy/rotate lists, text-anchor, dominant-baseline, alignment-baseline, baseline-shift), writing modes and bidi, white-space handling, inline-size wrapping, font properties, textLength and lengthAdjust, text on a path (startOffset, side, path), glyph and character addressing, and the SVGTextContentElement/SVGTextPositioningElement DOM. Use when laying out or converting text, resolving per-character positioning, or implementing getBBox or getSubStringLength for text.'
---

# SVG Text

How SVG lays out and renders text: the ‘text’, ‘tspan’ and ‘textPath’ elements, positioning attributes (`x`, `y`, `dx`, `dy`, `rotate`), the multi-stage layout algorithm built on CSS text layout, pre-formatted versus auto-wrapped (`inline-size`) text, text on a path, SVG-specific text properties, white-space handling, decoration, selection, and the text DOM interfaces. Use it to lay out or convert text, resolve per-character positions, or script text metrics. Painting properties (`fill`, `stroke`, `paint-order`) are in [fill-and-stroke](../painting/fill-and-stroke/SKILL.md); path semantics in [paths](../geometry/paths/SKILL.md).

## Basics

- **Text content elements:** ‘text’, ‘textPath’, ‘tspan’. **Text content child elements:** ‘textPath’, ‘tspan’ (allowed inside another text content element). **Text content block element:** only ‘text’.
- ‘text’ acts as a CSS **block**; ‘tspan’, ‘textPath’ and ‘a’ inside it act as **inline**. Text is a graphics element: transforms, painting (except **markers**), clipping, masking apply. Gradients/patterns/clips/masks/filters using `objectBoundingBox` compute the box from the **entire ‘text’ element**, even when applied to a ‘tspan’.
- ‘text’ content: ‘tspan’, ‘textPath’, ‘a’, ‘clipPath’, ‘marker’, ‘mask’, ‘script’, ‘style’, character data. ‘tspan’ content: ‘a’, ‘animate’, ‘script’, ‘set’, ‘style’, ‘tspan’. Transforms on ‘tspan’ were allowed then **reversed** (CSS does not transform inline elements).
- **Addressable character:** one addressable by positioning attributes and DOM text methods; excluded: collapsed white space, content of `display: none` elements, soft hyphens and bidi controls discarded in layout, trimmed line edges. Index units: **Unicode code points** for positioning attributes (`u` + combining diaeresis counts 2; precomposed `ü` counts 1); **UTF-16 code units** for DOM methods.
- **Text chunk:** an independent block in which all characters are positioned together; each new absolute positioning (`x`/`y` or forced line break) starts a new chunk; ligatures and bidi reordering occur only within a chunk (pre-formatted text).
- **Current text position:** where the alignment point of the next typographic character goes; initial position from `x`/`y` of the ‘text’ or first rendered ‘tspan’ (defaults to 0 in user space). After each glyph it advances by the glyph advance, adjusted for kerning/spacing/new lines. Fonts supply ascent, descent and baseline tables (alphabetic, hanging, ideographic); `dominant-baseline`, `alignment-baseline` and `baseline-shift` (or `vertical-align`) choose and shift baselines.
- Fonts: **WOFF support is required** (downloadable fonts per CSS Fonts). Ligatures: not across different DOM text nodes or text chunks; discretionary ligatures not when letter-spacing/justification change spacing; `dx`, `textLength`, `spacing` do not break discretionary ligatures (disable with `font-variant-ligatures`).

## Positioning attributes

On ‘text’ and ‘tspan’ (not presentation attributes; ignored for auto-wrapped text except the initial position):

| Attribute | Value | Meaning |
|---|---|---|
| `x`, `y` | list of `<length-percentage> \| <number>` (initial none) | **absolute** new current-text-position coordinate for the first *n* addressable characters of the element and descendants. Extra values are ignored. Characters beyond the list use the nearest ancestor's absolute `x`/`y` for that character, else continue from the previous glyph's position. |
| `dx`, `dy` | same | **relative** shift applied before each of the first *n* characters (cumulative); characters beyond the list use the nearest ancestor's value, else no shift |
| `rotate` | list of numbers (degrees; animatable, non-additive) | supplemental rotation about the current text position per character; extra characters reuse the **last** value; propagates to descendants without their own list; does not change how the current text position advances |
| `textLength` | `<length-percentage> \| <number>` | the author's total advance for the element's text (including letter/word spacing and `dx`/`dy`); the UA adjusts to match start/end positions. Negative is an error. Not for shrinking/expanding effects. Ignored when `inline-size` defines the wrapping area and for elements with forced line breaks (`white-space: pre`/`pre-line`). When set on an element and an ancestor, the inner one controls the inner text. |
| `lengthAdjust` | `spacing` \| `spacingAndGlyphs` | how to adjust: advances only (default), or advances plus stretching/compressing glyphs along the inline axis |

Character-to-glyph mapping rules for the lists: one character, one glyph: the *n*th value applies to it. One character, several glyphs: `x`,`y`,`dx`,`dy` apply before the first glyph; `rotate` rotates the glyph group together. Several characters, one glyph (ligature): the *n*th values apply; the (n+1)th `x`, `y`, `rotate` are ignored (except a final `rotate` still applying onward) and `dx`/`dy` carry to the following character. Bidirectional text is **reordered first**, and the attribute lists are reordered along with the characters (`dx="11 12 13 14 15 0 21 22 23 0 31 …36"` on "Latin and Hebrew" becomes `…36 35 34 33 32 31` for the reversed Hebrew word).

## Layout overview

1. Lay out the ‘text’ subtree with **CSS** in a content area (infinite by default; or set by `inline-size`).
2. Apply `x`, `y`, `dx`, `dy` to the resulting glyph positions (rules differ for pre-formatted vs auto-wrapped text).
3. Apply `text-anchor`.
4. Perform ‘textPath’ layout.

CSS property constraints on SVG text: `border-style` longhands used as `none`, `float: none`, `position: static`, margins 0, `content: none`, no `::before`/`::after`; `text-align` is `start` for pre-formatted text; `display` on a block element resolves to `block`, on text content children and ‘a’ to `inline`, on any other descendant to `none` (graphics/metadata inside ‘text’ do not render).

### Pre-formatted text (default)

No automatic wrapping; one line in an infinitely large area, as in SVG 1.1. Multiple lines: use `white-space: pre`/`pre-line` (line spacing from `line-height`), or ‘tspan’ with new `x`/`y`/`dx`/`dy` at each line start, or several ‘text’ elements (not recommended: breaks selection). These properties do **not** apply: `text-align`, `text-align-last`, `line-break`, `word-break`, `hyphens`, `word-wrap`, `overflow-wrap`.

### Auto-wrapped text (`inline-size`)

`inline-size: auto | <length-percentage>`, initial `auto`, applies to ‘text’, not inherited; percentages refer to the viewport width (horizontal text) or height (vertical). It sets the box **width** for horizontal text and **height** for vertical text (other dimension infinite); `0` disables wrapping. The initial current text position comes from `x`/`y` of the ‘text’ (or first ‘tspan’): left of the rectangle for LTR, right for RTL, top for vertical. The wrapping rectangle is anchored with `text-anchor` (start/middle/end edges). In wrapped text all `x`/`y` (except the initial position), and `dx`, `dy`, `rotate` are ignored; each line box is shifted per `text-anchor`, with no further post-processing. `shape-inside`/`shape-subtract` were removed (postponed to CSS Shapes). Producers may pre-break lines into ‘tspan’s with `x`/`y` as a fallback for SVG 1.1 renderers. Non-rectangular first-line and broken-line behavior (line box moved to fit; one line broken into parts shares one height) is described for future shapes.

Applicable properties: `text-anchor` for pre-formatted and `inline-size` text; `text-align`, `text-align-last`, `text-justify` for auto-wrapped text **not** using `inline-size`; `text-indent`, `line-break`, `word-break`, `hyphens`, `word-wrap`, `overflow-wrap` for auto-wrapped text.

## The layout algorithm (summary of the normative steps)

Input: ‘text’ subtree. Per DOM character the result tracks: index, `(x, y)`, rotation, `hidden`, `addressable`, `middle` (second or later character of one typographic character) and `anchored chunk` flags.

1. **Setup:** CSS-layout the subtree as if absolutely positioned (CSS box unconstrained, or `inline-size` wide); `count` = DOM characters; initialise results.
2. **Flags and initial positions:** mark non-addressable characters; set `middle`; mark the first character of each line as an anchored chunk; copy CSS positions (non-addressable and `middle` characters copy the previous character's position).
3. **Resolve character positioning:** walk the tree (‘text’/‘tspan’): per addressable character take `x`, `y`, `dx`, `dy`, `rotate` values; new anchored chunks start where an `x`/`y` value is given (`x` for horizontal text, `y` for vertical); a ‘textPath’ starts a chunk and, inside it, the cross-axis coordinate (`y` for horizontal) is ignored.
4. **Apply `dx`/`dy`:** accumulate shifts and add them to the CSS positions.
5. **Apply `textLength`:** per element (outermost-first resolution), compute extent `[a,b]`, `delta = textLength − (b − a)`, spread `δ = delta / n` over typographic characters (a forced line break cancels it).
6. **Apply `x`/`y`:** shift = resolved absolute value − current position, applied cumulatively; characters in the middle of a typographic character re-anchor onto the next character.
7. **Apply anchoring:** per anchored chunk compute its extent and shift according to `text-anchor` and `direction` (start/end swap under RTL; middle centers).
8. **Position on path:** for characters inside ‘textPath’ (details below). Characters after a ‘textPath’ are shifted by the path's end point until the next anchored chunk.
9. Return the per-character results.

## Text on a path

### ‘textPath’ element

Graphics, renderable, text content element and text content child element. Content: ‘a’, ‘animate’, ‘clipPath’, ‘marker’, ‘mask’, ‘script’, ‘set’, ‘style’, ‘tspan’, character data. DOM `SVGTextPathElement`. Text on a path is conceptually one line of pre-formatted text transformed to follow the path; all pre-formatted properties apply unless noted.

| Attribute | Values | Initial | Meaning |
|---|---|---|---|
| ‘href’ | URL to a ‘path’ or basic shape | none | path source. An invalid reference (no such element, or not a path/basic shape) puts the ‘textPath’ **in error: its whole content is not rendered** |
| ‘path’ | path data | none | inline path data. Precedence: **`path`, then `href`, then `xlink:href`**. If `path` yields no valid segments, `href` is used; if it has valid segments before an error, the valid part is used and `href` is **not** a fallback |
| ‘startOffset’ | `<length-percentage> \| <number>` | `0` | start offset along the path, in the ‘textPath’'s user space (percent of the whole path length). Negative and above-100% values are allowed |
| ‘method’ | `align` \| `stretch` | `align` | `align`: rigid per-glyph transforms; `stretch`: glyph outlines warped along perpendiculars so connected scripts keep their joins |
| ‘spacing’ | `auto` \| `exact` | `exact` | `exact` follows the layout rules below; `auto` lets the UA adjust spacing |
| ‘side’ | `left` \| `right` | `left` | `right` reverses the path (text inside a closed shape instead of outside); new in SVG 2 |
| ‘lengthAdjust’, ‘textLength’ | as for ‘text’ | | |

- Path coordinates are interpreted in the **current ‘text’ element's coordinate system**, not where the path is defined. A `transform` on the referenced path is a supplemental transform relative to the text's system (scales the path, not the text; the ‘textPath’'s own `transform` has no effect).
- `x`, `y`, `dx`, `dy`, `rotate` exist only on ‘text’/‘tspan’ but affect text on a path: with horizontal inline direction `x` gives new absolute **offsets along the path** and `y` is ignored; with vertical it is the reverse.
- A **single closed subpath** (including basic shapes): one full loop of glyphs, aligned by `text-anchor` to the `startOffset` position (start: forward from there, end: backward, middle: both ways); all glyphs render.
- Glyphs whose **midpoint is off an open path** are not rendered (hidden). If the start or end point is off the path, extend the path with a straight line parallel to the end tangent so the midpoint can be computed.
- After a ‘textPath’, the current text position is the **path end point** (after `startOffset` adjustment for single closed loops); following text without explicit `x`/`y` continues from there.

### Layout rules (horizontal text)

For each glyph: (1) start point on path = previous end point (the first from `startOffset` and `text-anchor`: start at the offset, middle at offset minus half the text length, end at offset minus the text length); (2) charwidth = advance; (3) end point = charwidth further along the path; (4) midpoint = halfway between start and end (distance or parametric, UA's choice); (5) place the glyph so its vertical **midline** passes through the midpoint and is perpendicular to the start-end chord (glyph "up" is 90° counter-clockwise from the curve direction); (6) align vertically per `alignment-baseline` and `dy`; (7) adjust following start points for kerning, `letter-spacing`, `word-spacing`, `dx`/`dy`. Vertical text uses the same rules with charheight, the horizontal midline and `dx`. Distances use the UA's distance-along-path algorithm (and `pathLength`, see [paths](../geometry/paths/SKILL.md)).

## Rendering order

A ‘text’ renders as one or more **chunks** in document order. Each chunk is filled and stroked **as one path** (all glyph fills then all strokes, or reversed per `paint-order`). Each chunk's equivalent path has one subpath per glyph. `fill-rule` does not apply to text, so subpath order is immaterial; subpath start points and direction are undefined (dash patterns may differ across UAs; be consistent per font/glyph).

## Text properties

Most come from CSS; the SVG-specific parts:

| Property | SVG-specific behavior |
|---|---|
| `text-anchor` | `start` \| `middle` \| `end` (initial `start`, inherited, discrete). Applies to pre-formatted text and to `inline-size` text, **per text chunk** (and per line). `start` places the start (left for LTR, right for RTL) at the initial position; `middle` centers on it; `end` puts the end there. Not for other wrapped text (use `text-align`). |
| `glyph-orientation-horizontal` | removed |
| `glyph-orientation-vertical` | obsolete; still supported as an alias: `auto` becomes `text-orientation: mixed`; `0deg`/`0` become `upright`; `90deg`/`90` become `sideways`; other values invalid |
| `kerning` | removed (use `font-kerning`) |
| `font-variant` | CSS Fonts 3 shorthand; all longhands (e.g. `font-variant-ligatures`) supported |
| `line-height` | leading between lines of multi-line text (not for text on a path) |
| `writing-mode` | block-flow direction (CSS Writing Modes 3); SVG 1.1 values obsolete but must be converted |
| `direction` | inline-base direction; defines start/end for `text-anchor` and `inline-size`; effect on glyph order needs `unicode-bidi: embed \| bidi-override`. Setting it on the outermost ‘svg’ is enough for RTL content. |
| `dominant-baseline` | per CSS Inline 3; `reset-size`, `use-script`, `no-change` removed; now inherited; for `text-orientation: sideways`, `auto` is alphabetic but glyphs align to `x`/`y` using `central` |
| `alignment-baseline`, `baseline-shift` | per CSS Inline 3; prefer `vertical-align`; `auto`, `before-edge`, `after-edge` removed; `text-before-edge` maps to `text-top`, `text-after-edge` to `text-bottom` |
| `letter-spacing` | percentages removed |
| `word-spacing` | percentages are of the affected character's width (not the viewport) |
| `text-overflow` | `ellipsis` or `clip` when a wrapping area exists (regardless of `overflow`); not for pre-formatted or on-path text; purely visual (DOM unaffected); other values ignored |
| `white-space` | preferred white-space control (values per CSS Text) |

Also required: `@font-face`, `::first-line`, `::first-letter` on ‘text’, and `::selection` in interactive modes.

### White space

- **`white-space`** (preferred): controls collapsing and wrapping; if set on any element, **`xml:space` is ignored**.
- **`xml:space`** (legacy, inherited, `default` or `preserve`): `default` removes newlines, converts tabs to spaces, strips leading/trailing spaces and collapses runs; `preserve` converts newlines and tabs to spaces and keeps all spaces. Character positions for `x`, `y`, `dx`, `dy`, `rotate` count characters **after** this processing. A white-space glyph is shown as blank space even if the glyph is not blank. The UA stylesheet maps `xml:space=preserve` to `white-space-collapse: preserve-spaces`.

## Text decoration

`text-decoration` (shorthand for `text-decoration-line`, `-style`, `-color`; CSS Text Decoration 3) draws underline, overline, line-through. Fill and stroke of the decoration come from the text at the element **where the decoration is declared**; drawing order follows CSS Text Decoration, and `paint-order` at that element orders decoration fill/stroke. `text-decoration-fill`/`-stroke` were removed.

## Selection and clipboard

Viewers with pointing devices and a clipboard must support selecting SVG text and copying it as plain text (rich text preferred). A selection starts on a glyph of a ‘text’ when no other painted graphics lies above it and no links/events are assigned to the text or ancestors; it is modal, highlighted via `::selection`. Bidirectional text selects in **logical order** (so highlighting may be discontinuous). UAs must offer a way to select text even when handlers or links would block it. Authors should keep DOM order equal to reading order.

## DOM interfaces

- **`SVGTextContentElement : SVGGraphicsElement`**: constants `LENGTHADJUST_UNKNOWN`, `LENGTHADJUST_SPACING`, `LENGTHADJUST_SPACINGANDGLYPHS`; attributes `textLength`, `lengthAdjust`; methods below. Indexes are UTF-16 code units.
- **`SVGTextPositioningElement : SVGTextContentElement`**: `x`, `y`, `dx`, `dy` (`SVGAnimatedLengthList`), `rotate` (`SVGAnimatedNumberList`). Inherited by **`SVGTextElement`** and **`SVGTSpanElement`**.
- **`SVGTextPathElement : SVGTextContentElement`** (includes `SVGURIReference`): `startOffset` (`SVGAnimatedLength`), `method`, `spacing` (`SVGAnimatedEnumeration`; constants `TEXTPATH_METHODTYPE_UNKNOWN/ALIGN/STRETCH`, `TEXTPATH_SPACINGTYPE_UNKNOWN/AUTO/EXACT`).

| Method | Behavior |
|---|---|
| `getNumberOfChars()` | count of addressable characters in the element (0 if not rendered) |
| `getComputedTextLength()` | `getSubStringLength(0, getNumberOfChars())`; **does not include `dx`/`dy`** |
| `getSubStringLength(charnum, nchars)` | sum of typographic-character advances (with kerning and letter/word spacing); `IndexSizeError` if `charnum` exceeds the last index or `nchars` is negative |
| `getStartPositionOfChar(i)` | alignment point of the character's typographic character, in the element's coordinate system, as a detached `SVGPoint`; `IndexSizeError` if none |
| `getEndPositionOfChar(i)` | start position plus advance along the advance direction (includes rotate and textPath rotation) |
| `getExtentOfChar(i)` | tight bounding `SVGRect` of the (possibly rotated) glyph cell |
| `getRotationOfChar(i)` | rotation in degrees of the advance direction |
| `getCharNumAtPosition(point)` | index of the first character of the typographic character whose glyph cell contains `point` (`DOMPointInit`), else -1 |
| `selectSubString(charnum, nchars)` | selects text; **deprecated** (use the Selection API); `IndexSizeError` if out of range |

Interface text and the whole IDL: [dom-idl](../reference/dom-idl/SKILL.md). A DOM method to convert text to outline path data is only on the "future wish list".

## Source docs

Verbatim copies, for details not covered above:

- [text.md](references/text.md)
