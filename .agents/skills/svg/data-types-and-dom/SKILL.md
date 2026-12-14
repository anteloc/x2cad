---
name: data-types-and-dom
description: 'SVG attribute syntax and DOM basics (spec chapter 4): how attribute values are parsed (CSS value syntax, initial values, invalid values, presentation-attribute unitless lengths), how the SVG DOM reflects attributes (baseVal/animVal, SVGAnimated* interfaces), and the core interfaces SVGElement, SVGGraphicsElement (getBBox, getCTM, getScreenCTM), SVGGeometryElement (getTotalLength, getPointAtLength, isPointInFill, isPointInStroke), SVGNumber, SVGLength, SVGAngle, the list interfaces (SVGNumberList, SVGLengthList, SVGStringList), SVGUnitTypes and the SVGTests, SVGFitToViewBox, SVGURIReference mixins. Use when parsing or serializing attribute values, resolving SVGLength to user units, or scripting against reflected attributes.'
---

# SVG Attribute Syntax and DOM Basics

How SVG attribute values are defined and parsed, how the SVG DOM reflects them, and the core interfaces every SVG element and value type uses: `SVGElement`, `SVGGraphicsElement`, `SVGGeometryElement`, `SVGNumber`, `SVGLength`, `SVGAngle`, the list interfaces, the `SVGAnimated*` wrappers and the mixins. Use it when parsing attribute values, converting lengths to user units, or scripting reflected attributes. The element-specific DOM interfaces live with each chapter's skill; the complete IDL is in [dom-idl](../reference/dom-idl/SKILL.md).

## Attribute definition tables

Every attribute is defined as `Name | Value | Initial value | Animatable`. The Value column uses one of six notations: CSS Value Definition Syntax (default), an EBNF symbol (`[EBNF]`), an ABNF symbol (`[ABNF]`), a URL (`[URL]`), an HTML type (`[HTML]`), or prose ("see below").

| Rule | Detail |
|---|---|
| Initial value | Used when the attribute is **absent or invalid**, for rendering, animation and DOM access. A failed parse (grammar, URL, or prose) means "specified as the initial value". |
| Invalid property value | A CSS declaration with an invalid value is ignored. An invalid **presentation attribute** counts as the initial value, so it can override lower-priority rules: `overflow="invalid"` on an ‘svg’ yields `visible`, beating the UA stylesheet's `hidden`. |
| Presentation-attribute parsing | Replace `<length>` with `[<length> \| <number>]`, `<length-percentage>` with `[<length-percentage> \| <number>]`, `<angle>` with `[<angle> \| <number>]`, then parse. So unitless lengths/angles are allowed in attributes but not in CSS properties. Property values are case-insensitive. |
| Other CSS-syntax attributes | Parsed with the grammar as given; CSS comments and escapes are accepted (`10\px/**/` parses as `10px` in `x` on ‘rect’). |
| URL attributes | Parsed with the URL parser, input = value, base = the document's URL. |
| Number precision | Support at least all finite single-precision values; use higher precision for transforms where possible. |
| Range clamping | Defer out-of-range checks as late as possible (intermediate values may be out of range while the final one is fine). |

## SVG DOM overview

- Defined with Web IDL. Requires the DOM living standard, UI Events and Clipboard events, DOM Level 2 Style (the parts kept in CSSOM), and **Geometry Interfaces Module Level 1** (`DOMMatrix`, `DOMPoint`, ...).
- Naming: `SVG<ElementName>Element` (tag name with first letter capitalised); the exception is `SVGSVGElement`. Members are camelCase.
- Every element in the SVG namespace implements the interface named in its definition; unknown SVG-namespace elements still implement `SVGElement`.

### Reflection

IDL attributes **reflect** content attributes; both stay in sync (live).

- Primitive and `DOMString` types follow HTML's reflection rules.
- `SVGAnimated*` types expose `baseVal` (modifiable, reflects the attribute; for CSS properties it reflects the presentation attribute) and `animVal`. **In SVG 2, `animVal` is an alias of `baseVal`** (not the current animated value as in SVG 1.1).
- If the attribute is absent, the reflecting object is still created on access with the initial value and writes no attribute until first modified (`lineElement.x1.baseVal` is 0 user units).
- When the initial value is "(none)", objects start as: `DOMString` `""`; numbers `0`; boolean `false`; `SVGLength` 0 user units (`SVG_LENGTHTYPE_NUMBER`); lists empty; `SVGAngle` 0 `SVG_ANGLETYPE_UNSPECIFIED`; `SVGPreserveAspectRatio` `xMidYMid meet`.
- Setting an invalid value raises no exception; the document becomes technically *in error*. Integer-constant enumerations are the exception: they throw `TypeError` for out-of-range values or the "unknown" constant `0`.
- Reserialisation: numbers become the closest CSS `<number>` string; `SVGLength`/`SVGAngle` use `valueAsString`; `SVGRect` becomes `"x y width height"`; lists are space-separated; `SVGPoint` is `"x,y"`; `SVGTransform` serialises its matrix; enumerations map back to the keyword (empty string for `0`).

## Element interfaces

```webidl
[Exposed=Window]
interface SVGElement : Element {
  [SameObject] readonly attribute SVGAnimatedString className; // deprecated: use classList
  readonly attribute SVGSVGElement? ownerSVGElement;
  readonly attribute SVGElement? viewportElement;
};

dictionary SVGBoundingBoxOptions {
  boolean fill = true; boolean stroke = false;
  boolean markers = false; boolean clipped = false;
};

[Exposed=Window]
interface SVGGraphicsElement : SVGElement {
  [SameObject] readonly attribute SVGAnimatedTransformList transform;
  SVGRect getBBox(optional SVGBoundingBoxOptions options = {});
  SVGMatrix? getCTM();
  SVGMatrix? getScreenCTM();
};

[Exposed=Window]
interface SVGGeometryElement : SVGGraphicsElement {
  [SameObject] readonly attribute SVGAnimatedNumber pathLength;
  boolean isPointInFill(optional DOMPointInit point = {});
  boolean isPointInStroke(optional DOMPointInit point = {});
  float getTotalLength();
  SVGPoint getPointAtLength(float distance);
};
```

- `ownerSVGElement` / `viewportElement`: nearest ancestor ‘svg’ / nearest viewport-establishing element; both `null` for the outermost ‘svg’.
- `SVGGraphicsElement` (includes `SVGTests`): `transform` reflects the computed `transform` property and attribute. `getBBox` runs the bounding-box algorithm in the element's user space (see [coordinate-systems](../coordinate-systems/SKILL.md)). `getCTM()` / `getScreenCTM()` return a new detached `SVGMatrix`, or `null` if the element is not in the document or is non-rendered with unresolvable style.
- `SVGGeometryElement` represents elements with an equivalent path that can be filled and stroked (paths and basic shapes).
  - `isPointInFill(point)`: true if inside the path under the element's `fill-rule` (even inside a ‘clipPath’); open subpaths are implicitly closed for the test; points on the path count as inside.
  - `isPointInStroke(point)`: true if in or on the stroke outline, honouring `stroke-width`, `stroke-linecap`, `stroke-linejoin`, `stroke-miterlimit`, `stroke-dasharray`, `stroke-dashoffset` and `vector-effect`.
  - `getTotalLength()`: length in user units; **ignores** ‘pathLength’. Throws `InvalidStateError` if the element is non-rendered and the UA cannot compute it.
  - `getPointAtLength(distance)`: clamps `distance` to [0, length] (also ignoring ‘pathLength’), returns a detached `SVGPoint`; same `InvalidStateError` rule.

## Basic data-type interfaces

All of these may be **read only** (writes throw `NoModificationAllowedError`); `animVal` objects always are. They are either **reflecting** an attribute or **detached** (created with `createSVGNumber()`, `createSVGLength()`, `createSVGAngle()` on `SVGSVGElement`, see [document-structure](../document-structure/SKILL.md)).

**`SVGNumber`**: one attribute, `float value`.

**`SVGLength`** (a `<length>`, `<percentage>` or `<number>`):

| Member | Behaviour |
|---|---|
| `unitType` | `SVG_LENGTHTYPE_UNKNOWN`=0, `NUMBER`=1 (unitless, px), `PERCENTAGE`=2, `EMS`=3, `EXS`=4, `PX`=5, `CM`=6, `MM`=7, `IN`=8, `PT`=9, `PC`=10. Other units (`ch`) or `calc()` report UNKNOWN. The constants are called an anti-pattern; no new ones will be added. |
| `value` | Value in **user units**. Percentages resolve against the associated element's viewport: width for horizontal lengths, height for vertical, diagonal if direction unspecified; with no associated element the basis is 100. Font-relative units use the element's computed `font-size` (initial `font-size` if detached). Returns 0 when conversion is impossible. Setting stores a unitless number. |
| `valueInSpecifiedUnits` | The numeric factor before the unit (12 for `12%` and `12em`; 0 for `calc()`). |
| `valueAsString` | Serialised length; setting parses `<number> \| <length> \| <percentage>`, throws `SyntaxError` on failure. |
| `newValueSpecifiedUnits(unitType, value)` | Sets a typed value; throws `NotSupportedError` for UNKNOWN or an unlisted type. |
| `convertToSpecifiedUnits(unitType)` | Converts via `value`; same `NotSupportedError` rule. |

**`SVGAngle`** (an `<angle>` or `<number>`): `unitType` constants `SVG_ANGLETYPE_UNKNOWN`=0, `UNSPECIFIED`=1 (degrees), `DEG`=2, `RAD`=3, `GRAD`=4; plus `value`, `valueInSpecifiedUnits`, `valueAsString`, `newValueSpecifiedUnits()`, `convertToSpecifiedUnits()`.

**List interfaces** `SVGNumberList`, `SVGLengthList`, `SVGPointList`, `SVGTransformList`, `SVGStringList` (the last reflects a few unanimated attributes such as `requiredExtensions`/`systemLanguage`):

```webidl
interface SVGNameList {
  readonly attribute unsigned long length;
  readonly attribute unsigned long numberOfItems;
  undefined clear();
  Type initialize(Type newItem);
  getter Type getItem(unsigned long index);
  Type insertItemBefore(Type newItem, unsigned long index);
  Type replaceItem(Type newItem, unsigned long index);
  Type removeItem(unsigned long index);
  Type appendItem(Type newItem);
  setter undefined (unsigned long index, Type newItem); // same as replaceItem
};
```

- Array-style indexing and `.length` were added in SVG 2.
- Lists are always bound to an element (no detached lists). Items inserted that are not detached are **copied** (a fresh object with the same value is stored).
- Errors: read-only list throws `NoModificationAllowedError`; out-of-range `getItem`/`replaceItem`/`removeItem` throws `IndexSizeError`.
- `SVGTransformList` adds `createSVGTransformFromMatrix()` and `consolidate()` (see [coordinate-systems](../coordinate-systems/SKILL.md)).

## `SVGAnimated*` wrappers

All hold `baseVal` and `animVal` and reflect an attribute.

| Interface | `baseVal` type | Notes |
|---|---|---|
| `SVGAnimatedBoolean` | boolean | Anything other than `"true"`/`"false"` falls back to the initial value. |
| `SVGAnimatedEnumeration` | `unsigned short` | Numeric type value of the keyword; setting `0` or an unknown number throws `TypeError`. Also used for `orientType` on ‘marker’. |
| `SVGAnimatedInteger`, `SVGAnimatedNumber` | integer / float | |
| `SVGAnimatedLength`, `SVGAnimatedAngle` | `SVGLength` / `SVGAngle` | Associated with the owning element; directionality fixed by the attribute. |
| `SVGAnimatedString` | `DOMString` (setter also accepts `TrustedScriptURL`) | Absent attribute: falls back to a present deprecated companion attribute (`xlink:href`), else the initial value, else `""`. |
| `SVGAnimatedRect` | `SVGRect` | Only used for ‘viewBox’. |
| `SVGAnimatedNumberList`, `SVGAnimatedLengthList` | lists | |
| `SVGAnimatedTransformList`, `SVGAnimatedPreserveAspectRatio` | see [coordinate-systems](../coordinate-systems/SKILL.md) | |

## Other interfaces and mixins

- **`SVGUnitTypes`**: constants `SVG_UNIT_TYPE_UNKNOWN`=0, `SVG_UNIT_TYPE_USERSPACEONUSE`=1, `SVG_UNIT_TYPE_OBJECTBOUNDINGBOX`=2, used for reflecting ‘gradientUnits’, ‘patternContentUnits’ and similar.
- **`SVGTests`**: `requiredExtensions` and `systemLanguage` as `SVGStringList`.
- **`SVGFitToViewBox`**: `viewBox` (`SVGAnimatedRect`) and `preserveAspectRatio` (`SVGAnimatedPreserveAspectRatio`).
- **`SVGURIReference`**: `href` as `SVGAnimatedString`; it also reflects the deprecated `xlink:href` where supported, which is returned only when `href` is absent. Animation elements treat `attributeName="xlink:href"` as an alias of `href`.

## Source docs

Verbatim copies, for details not covered above:

- [types.md](references/types.md)
