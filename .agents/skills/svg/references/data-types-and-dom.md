# Attribute Values and the SVG DOM

Use this when parsing attribute values, converting lengths to user units, or scripting the SVG DOM. Chapter 4 is `references/docs/types.md`. The complete Web IDL is `references/docs/idl.md` (Appendix A), and the alphabetical interface list is `references/docs/idlindex.md` (Appendix I).

## Parsing attributes (§4.2)

- Each attribute has a table of Name, Value, Initial value and Animatable. Most values use the CSS Value Definition Syntax. The rest use EBNF (path data), ABNF, URL, HTML types, or prose "(see below)".
- **Invalid or absent values count as the initial value.** For a presentation attribute that means the property's initial value. It still beats lower-priority rules: `overflow="bad"` on an ‘svg’ gives `visible` despite the user agent's `hidden`.
- **Presentation attributes accept unitless numbers** for `<length>`, `<length-percentage>` and `<angle>`, as in `stroke-width="2"` or `rotate(30)`. The CSS properties do not. Property values are case-insensitive.
- Other CSS-syntax attributes accept CSS comments and escapes: `10\px/**/` parses as `10px`.
- URL attributes resolve against the document URL.
- Numbers must cover at least single precision. Use more for transforms (§4.2.1).
- Range checks happen as late as possible, because intermediate values may be out of range (§4.2.2).

## Lengths and angles in script (§4.5)

- **`SVGLength.value` is in user units.** Percentages use the associated viewport: width, height, or the normalized diagonal for other directions. `em`/`ex` use the element's font size.
- `unitType` constants: NUMBER = 1, PERCENTAGE = 2, EMS, EXS, PX, CM, MM, IN, PT, PC (3–10). Other units and `calc()` report UNKNOWN (0).
- `valueAsString`, `newValueSpecifiedUnits()` and `convertToSpecifiedUnits()` are the conversions. They throw `SyntaxError` or `NotSupportedError` on bad input.
- `SVGAngle` has the same shape, with the types UNSPECIFIED (deg), DEG, RAD and GRAD.
- The list interfaces (`SVGNumberList`, `SVGLengthList`, `SVGStringList`, and the point and transform lists) share `getItem`, `appendItem`, `insertItemBefore`, `replaceItem`, `removeItem`, `clear`, `initialize`, plus `length` and indexing.
- Inserting an item that belongs elsewhere **copies** it. Lists are always tied to an element.

## Reflection (§4.3, §4.6)

- IDL attributes reflect content attributes live. `SVGAnimated*` objects expose `baseVal`, and **`animVal` is just an alias of `baseVal` in SVG 2**. In SVG 1.1 it was the animated value.
- An absent attribute still yields an object holding the initial value. Reading it writes no attribute.
- Invalid values set from script don't throw, except enumerations: setting 0 or an unknown number throws `TypeError`.
- Serialization rules for numbers, lengths, rects, points and lists are in §4.3.4.
- Interface names are `SVG<ElementName>Element`, with the exception `SVGSVGElement`. Unknown SVG-namespace elements are plain `SVGElement`.

## Core element interfaces (§4.4)

- `SVGElement` provides `ownerSVGElement`, `viewportElement` and the deprecated `className` (use `classList`).
- `SVGGraphicsElement` provides `transform`, `getBBox({fill, stroke, markers, clipped})`, `getCTM()` (to the nearest viewport) and `getScreenCTM()` (to the document viewport). The CTMs are null when the element is not in the document.
- `SVGGeometryElement` (paths and basic shapes) adds:
  - `isPointInFill`, which honors `fill-rule`, closes open subpaths, and counts points on the edge as inside;
  - `isPointInStroke`, which honors width, caps, joins, dashes and `vector-effect`;
  - `getTotalLength` and `getPointAtLength`, which **ignore `pathLength`** and may throw `InvalidStateError` for non-rendered elements.

## Mixins and helpers (§4.7)

- `SVGUnitTypes`: userSpaceOnUse = 1, objectBoundingBox = 2.
- `SVGTests`: `requiredExtensions` and `systemLanguage`.
- `SVGFitToViewBox`: `viewBox` and `preserveAspectRatio`.
- `SVGURIReference`: `href`, which falls back to `xlink:href` when `href` is absent.

## Finding a signature

Search `references/docs/idl.md` for `interface Name`. Then follow its parent (`: SVGGraphicsElement`) and its `includes` lines. The behavior of each member is in its chapter, for example `SVGPathElement` in chapter 9.

## Source docs

- `references/docs/types.md`
- `references/docs/idl.md`
- `references/docs/idlindex.md`
