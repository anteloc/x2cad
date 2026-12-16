---
name: dom-idl
description: 'The SVG 2 DOM IDL: the complete IDL definitions for all SVG interfaces (SVGElement, SVGGraphicsElement, SVGGeometryElement, SVGSVGElement, SVGLength, SVGTransform, ...) and the IDL index linking each interface to its chapter. Use when writing or checking code against the SVG DOM API, or finding which chapter defines an interface.'
---

# SVG 2 DOM IDL

Appendix A (normative) holds the **complete Web IDL** for the SVG DOM; Appendix I lists every interface. Use this page to find which interface a type belongs to and which skill explains its behavior; open `references/idl.md` for the exact IDL text and `references/idlindex.md` for the alphabetic list.

All interfaces are `[Exposed=Window]`. Naming: `SVG<ElementName>Element`, except `SVGSVGElement`. `SVGMatrix`, `SVGPoint` and `SVGRect` are standalone interfaces (not aliases of `DOMMatrix`/`DOMPoint`/`DOMRect`) and are not part of this IDL appendix's list; transform and point arguments use `DOMMatrix2DInit` and `DOMPointInit`.

## Interface map

| Group | Interfaces | Explained in |
|---|---|---|
| Base | `SVGElement : Element`, `SVGGraphicsElement`, `SVGGeometryElement`, dictionary `SVGBoundingBoxOptions` | [data-types-and-dom](../../data-types-and-dom/SKILL.md) |
| Value types | `SVGNumber`, `SVGLength`, `SVGAngle`, `SVGNumberList`, `SVGLengthList`, `SVGStringList`, `SVGNameList` pattern, `SVGUnitTypes` | [data-types-and-dom](../../data-types-and-dom/SKILL.md) |
| Animated wrappers | `SVGAnimatedBoolean`, `SVGAnimatedEnumeration`, `SVGAnimatedInteger`, `SVGAnimatedNumber`, `SVGAnimatedLength`, `SVGAnimatedAngle`, `SVGAnimatedString`, `SVGAnimatedRect`, `SVGAnimatedNumberList`, `SVGAnimatedLengthList` | [data-types-and-dom](../../data-types-and-dom/SKILL.md) |
| Mixins | `SVGTests`, `SVGFitToViewBox`, `SVGURIReference`, `SVGAnimatedPoints`, `GetSVGDocument` (deprecated) | [data-types-and-dom](../../data-types-and-dom/SKILL.md), [basic-shapes](../../geometry/basic-shapes/SKILL.md) |
| Document structure | `SVGSVGElement`, `SVGGElement`, `SVGDefsElement`, `SVGDescElement`, `SVGMetadataElement`, `SVGTitleElement`, `SVGSymbolElement`, `SVGUseElement`, `SVGUseElementShadowRoot`, `ShadowAnimation`, `SVGSwitchElement`, partial `Document` (`rootElement`, `title`, `referrer`, `domain`, `activeElement`) | [document-structure](../../document-structure/SKILL.md) |
| Styling | `SVGStyleElement` | [styling](../../styling/SKILL.md) |
| Transforms | `SVGTransform`, `SVGTransformList`, `SVGAnimatedTransformList`, `SVGPreserveAspectRatio`, `SVGAnimatedPreserveAspectRatio` | [coordinate-systems](../../coordinate-systems/SKILL.md) |
| Paths and shapes | `SVGPathElement`, `SVGRectElement`, `SVGCircleElement`, `SVGEllipseElement`, `SVGLineElement`, `SVGPolylineElement`, `SVGPolygonElement`, `SVGPointList` | [paths](../../geometry/paths/SKILL.md), [basic-shapes](../../geometry/basic-shapes/SKILL.md) |
| Text | `SVGTextContentElement`, `SVGTextPositioningElement`, `SVGTextElement`, `SVGTSpanElement`, `SVGTextPathElement` | [text](../../text/SKILL.md) |
| Embedded content | `SVGImageElement`, `SVGForeignObjectElement` | [embedded-content](../../linking-embedding-scripting/embedded-content/SKILL.md) |
| Painting | `SVGMarkerElement` | [fill-and-stroke](../../painting/fill-and-stroke/SKILL.md) |
| Paint servers | `SVGGradientElement`, `SVGLinearGradientElement`, `SVGRadialGradientElement`, `SVGStopElement`, `SVGPatternElement` | [gradients-and-patterns](../../painting/gradients-and-patterns/SKILL.md) |
| Scripting | `SVGScriptElement` | [scripting-and-events](../../linking-embedding-scripting/scripting-and-events/SKILL.md) |
| Linking | `SVGAElement`, `SVGViewElement` | [linking](../../linking-embedding-scripting/linking/SKILL.md) |

## Conventions used throughout the IDL

- Reflected geometry attributes are `[SameObject] readonly attribute SVGAnimatedLength`; reading them returns the same live object. Reflection rules (baseVal/animVal, initial values, serialisation) are in [data-types-and-dom](../../data-types-and-dom/SKILL.md).
- Enumerations are exposed as `unsigned short` constants where `0` is the "unknown" value; setting `0` or an out-of-range value throws `TypeError`.
- List interfaces share one method set (`clear`, `initialize`, `getItem`, `insertItemBefore`, `replaceItem`, `removeItem`, `appendItem`, indexed getter/setter, `length`, `numberOfItems`).
- Mixin inclusion (from the IDL): `SVGFitToViewBox` in `SVGSVGElement`, `SVGSymbolElement`, `SVGMarkerElement`, `SVGPatternElement`, `SVGViewElement`; `SVGURIReference` in `SVGUseElement`, `SVGTextPathElement`, `SVGImageElement`, `SVGGradientElement`, `SVGPatternElement`, `SVGScriptElement`, `SVGAElement`; `SVGTests` in `SVGGraphicsElement`; `SVGAnimatedPoints` in `SVGPolylineElement` and `SVGPolygonElement`; `LinkStyle` in `SVGStyleElement`; `HyperlinkElementUtils` in `SVGAElement`. ‘foreignObject’ has no `SVGURIReference`.
- `SVGElement` includes `GlobalEventHandlers` and `HTMLOrSVGOrMathMLElement` (which provides `dataset`, `tabIndex`, `focus()`, `blur()`); `style` comes from CSSOM; `SVGSVGElement` also includes `WindowEventHandlers`.

## Finding an exact signature

1. Search `references/idl.md` for `interface <Name>`.
2. Read the inherited chain (`: SVGGeometryElement` and so on) and the `includes` lines after the block.
3. For the behavior behind each member, jump to the skill in the table.

## Source docs

Verbatim copies, for details not covered above:

- [idl.md](references/idl.md)
- [idlindex.md](references/idlindex.md)
