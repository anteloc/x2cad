---
name: changes-from-svg11
description: 'Differences between SVG 2 and SVG 1.1: removed, deprecated, and new elements, attributes, properties and DOM; behavior changes such as xlink:href to href, auto-sized markers, paint-order, context paint, and the removal of SVG fonts. Use when porting SVG 1.1 content, supporting both versions, or deciding whether a legacy feature is still allowed.'
---

# Changes from SVG 1.1 to SVG 2

Informative summary (Appendix K) of what SVG 2 removed, deprecated, added or redefined compared with the SVG 1.1 Second Edition. Use it when porting SVG 1.1 content or code, supporting both versions, or deciding whether a legacy feature is still allowed. The verbatim appendix has the complete per-chapter list, including links to issue discussions.

## Structure of the spec

- Removed or moved to other specs: **Filters** (Filter Effects), **Clipping and Masking** (CSS Masking), **Animation** (separate SVG Animations module), **Fonts**, **Color** (CSS Color). Simple alpha compositing is mandatory; Compositing and Blending is referenced.
- Removed chapters: Concepts, Backwards Compatibility, DTD appendix (SVG 2 is not defined by a DTD), several appendices. Conformance became a chapter; Metadata merged into Document Structure; Extensibility merged into the new Embedded Content chapter; Scripting and Interactivity merged; `display`/`visibility` and clipping/masking/compositing text moved into the Rendering Model chapter; Geometry Properties is a new chapter.
- IDL is Web IDL; mixins replace `NoInterfaceObject`; HTML Living Standard is referenced; "local coordinate system" is now "user coordinate system".

## Removed

| Area | Removed |
|---|---|
| Attributes | `version`, `baseProfile` on ‘svg’; `requiredFeatures`; `externalResourcesRequired`; `contentStyleType`; `contentScriptType`; `xml:base`; `zoomAndPan` (and related text); `viewTarget` on ‘view’; `xlink:type`, `role`, `arcrole`, `show`, `actuate` |
| Elements | SVG Fonts (‘font’, ‘glyph’, ‘missing-glyph’, ‘hkern’, ‘vkern’, ‘font-face*’); ‘tref’; ‘altGlyph’, ‘altGlyphDef’, ‘altGlyphItem’, ‘glyphRef’; ‘cursor’ element (and the SVG-specific `cursor` definition); ‘discard’ (moved to Animations); `SVGUnknownElement` (tried, then removed); ‘hatch’/‘hatchpath’, mesh gradients and ‘solidcolor’ (added in drafts, then deferred or removed); HTML-style ‘video’, ‘audio’, ‘iframe’, ‘canvas’ copies (removed for lack of implementations; the HTML elements may be used in the HTML namespace inside SVG containers) |
| Properties | `kerning`, `color-rendering`, `buffered-rendering` (replaced by a note about `will-change`), `text-decoration-fill`/`-stroke`, `shape-inside`/`shape-subtract` (postponed to CSS Shapes), `miter-clip` and `arcs` values of `stroke-linejoin` (March 2026), `z-index` (deferred) |
| Interfaces | `SVGPathSeg*`, `SVGAnimatedPathData`, `SVGPaint`, `SVGColor`, `SVGICCColor`, `SVGViewSpec`, `SVGZoomEvent`, `SVGElementInstance`/`SVGElementInstanceList` (use `instanceRoot` was also dropped), `SVGStylable`, `SVGLangSpace`, `SVGLocatable`, `SVGTransformable`, `SVGExternalResourcesRequired`, `getStrokeBBox`, `getTransformToElement`, `getPresentationAttribute`, `currentView`/`useCurrentView`, `viewport` |
| Events | `SVGLoad`/`SVGAbort`/`SVGError`/`SVGUnload`/`SVGResize`/`SVGScroll` (now `load`, `abort`, `error`, `unload`, `resize`, `scroll`), `DOMActivate`, mutation events, `DOMFocusIn/Out` (now `focusin`/`focusout`, plus `blur`), `onfocusin`/`onfocusout` attributes |
| Behaviour | the SVG 1.1 rule that a missing paint-server reference without fallback is an error (now paints nothing); the "defer" keyword of ‘preserveAspectRatio’; the requirement to ignore `overflow`/`clip` on an SVG referenced by ‘image’; `xml:space` as the way to control white space (deprecated) |

## Deprecated

`xlink:href` and `xlink:title` (use `href` and a ‘title’ child); `xml:space` (use `white-space`); `Document.rootElement`; `SVGSVGElement` methods `suspendRedraw`, `unsuspendRedraw`, `unsuspendRedrawAll`, `forceRedraw` (no-ops) and `deselectAll`; `SVGElement.className`; `createSVGPoint`/`createSVGMatrix`/`createSVGRect` (use constructors); `selectSubString` (deprecated in favour of the Selection API); `GetSVGDocument` mixin; numeric type constants on `SVGLength`, `SVGTransform` etc. are called an anti-pattern.

## Added or newly defined

| Area | Additions |
|---|---|
| Document structure | `href` without namespace; `lang` (no namespace) and multilingual ‘title’/‘desc’; `autofocus`; `data-*` on all elements; WAI-ARIA attributes; `transform` on ‘svg’; `x`, `y`, `width`, `height`, `refX`, `refY` on ‘symbol’; ‘use’ may reference any valid SVG child element and **entire documents** (no fragment); ‘script’ allowed in every content model; `crossorigin` on ‘image’ and ‘script’; ‘tspan’/‘textPath’ are graphics elements (filters/masks apply) |
| Rendering and style | formal rendering tree, rendered/renderable element definitions, stacking contexts; `paint-order`; `context-fill`/`context-stroke`; markers on **all shapes**; `auto-start-reverse` on `orient`; `refX`/`refY` keywords; `vector-effect` values `non-scaling-size`, `non-rotation`, `fixed-position` (at risk); `path-length` property and `d` as a property; `pointer-events: auto | bounding-box`; `fr` on ‘radialGradient’ (and focal point may lie outside the circle); `auto` for `rx`/`ry` on ‘ellipse’; `auto` `width`/`height` on ‘image’ and ‘svg’; `inline-size`; `white-space`; `side` and `path` on ‘textPath’; `tabindex`; `ping`, `referrerpolicy`, `download` on ‘a’ |
| Styling | inline stylesheets required; HTML ‘link’ stylesheets; precise list of presentation attributes; list of required properties from other specs; `transform-origin` default `0 0`; required `:focus` and `::selection` styles; UA rules for `overflow` |
| Linking | media fragment identifiers (spatial `xywh`, temporal `t`); spaces in `svgView(...)`; unspecified view parameters no longer reset to initial; linking to a ‘view’ no longer causes an implicit viewBox transform; fragment-only URLs always same-document; detailed URL/resource processing |
| Conformance | processing modes integrated (dynamic interactive, animated, secure animated, static, secure static) with required modes per reference type; animations do not run in resource documents; performance-class requirements removed |
| DOM | `SVGGraphicsElement` and `SVGGeometryElement` (`isPointInFill`, `isPointInStroke`; `pathLength`, `getTotalLength`, `getPointAtLength` moved here from `SVGPathElement`); `getBBox` takes `SVGBoundingBoxOptions`; `getCTM` works on the outermost ‘svg’; list interfaces get `length` and indexed access, and copy inserted items that already belong to another list; `animVal` aliases `baseVal`; `SVGSymbolElement` extends `SVGGraphicsElement`; `SVGUseElementShadowRoot` and `ShadowAnimation`; reflection rules defined in depth; `SVGMatrix.skewX/Y` throw on bad values; setting an enumerated reflected attribute to 0 or out-of-range throws `TypeError` |
| Shadow DOM | ‘use’ shadow trees follow Shadow DOM: style scoping (selector-dependent styles can differ from SVG 1.1 cloning), event retargeting, read-only instances, one timeline |

## Notable later edits (2025-2026 snapshot)

- `SVGMatrix`, `SVGRect`, `SVGPoint` are **standalone** interfaces again (the aliasing to `DOMMatrix`/`DOMRect`/`DOMPoint` was reverted, svgwg#706); read-only state is an internal flag, not a separate interface.
- The equivalent path of ‘rect’, ‘circle’ and ‘ellipse’ ends with an ordinary `Z`; the "segment-completing close path" operation was dropped (svgwg-drafts#893, June 2026).
- `path-length` takes a `<length>` (csswg-drafts#13901, May 2026). `getBBox()` returns zeros when values are invalid (issue 1018). `stroke-miterlimit` accepts any non-negative number. `x`/`y` on ‘text’ now have initial value (none).
- The Styling changes list records (March 2026, issue 828) a decision to drop `display: inline` and `display: none` from the required UA stylesheet, yet the element sections (‘defs’, ‘symbol’, ‘title’, ‘desc’, ‘metadata’, ‘style’, ‘script’, ‘marker’, paint servers) still say the UA stylesheet must set `display: none` with importance. The spec text is inconsistent here; both are never-rendered elements regardless.

## Source docs

Verbatim copies, for details not covered above:

- [changes.md](references/changes.md)
