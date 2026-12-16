---
name: linking
description: 'SVG linking: URL references and the href attribute (and deprecated xlink:href), the a element, processing of URL references, fragment identifiers and SVG views (svgView(...)), the view element, and the SVGAElement and SVGViewElement interfaces. Use when resolving internal or external references, building links, or writing sprite/fragment URLs such as file.svg#id.'
---

# SVG Linking and URL References

How SVG references other things: the `href` attribute and `url()` values, how references are processed (absolute URL, fetch, target lookup), which targets are valid, the ‘a’ element for hyperlinks, fragment identifiers for linking **into** SVG (bare names, `svgView(...)`, media fragments), and the ‘view’ element. Use it to resolve or generate references and links.

## Definitions

| Term | Meaning |
|---|---|
| URL reference | an IRI (RFC 3987); references with a fragment identifier are commonly used for paint servers |
| external file reference | refers to a resource not in the current document |
| same-document URL reference | everything except the fragment equals the document base URL |
| data URL | an embedded `data:` document; neither external nor same-document |
| circular reference | a reference that directly or indirectly references itself (may involve an ancestor) |
| invalid reference | circular; error in processing; unresolvable; or pointing to an inappropriate element (e.g. `clip-path: url(#x)` where #x is not a ‘clipPath’). Whether it is an *error* depends on whether the referencing attribute/property defines a fallback. |
| unresolved reference | still being processed |

Two syntactic forms: **URL** (a plain string, used in ‘href’; **not** valid in presentation attributes) and **`<url>`** (the CSS `url()` function; used in presentation attributes and CSS properties; no non-presentation attribute allows `<url>`). Both follow the rules below.

## `href` and XLink

- Structural relationships use the `href` attribute (no namespace) with a URL value. An invalid URL string does not make a document non-conforming; UAs only process URLs when needed.
- `xlink:href` and `xlink:title` are **deprecated**. Elements with `href` also recognize `xlink:href`. If both exist, the no-namespace `href` wins and the XLink one is ignored. `xlink:href` is animatable only if `href` is. A conforming generator must write `href` without a namespace and may **also** write `xlink:href` for old consumers (an explicit XLink namespace declaration is then required). Use a ‘title’ child instead of `xlink:title`.

## Processing a URL reference

**When:** ‘a’ `href`: when the user activates the link. Other `href`: when the element is connected to a document or the attribute is set (whichever is later). Media sources: per HTML source selection. Presentation attributes/properties: when needed for rendering. `xlink:href`: when `href` would be processed, only if no `href` exists. In dynamic documents, same-document references return to unresolved if attributes/properties change or elements are removed, and are re-attempted.

**Steps:** (1) generate the absolute URL, (2) fetch the document if needed, (3) identify the target element if needed.

1. **Absolute URL:** per CSS Values and Units for CSS files and presentation attributes; per XML Base for other attributes in XML documents (`xml:base` only works in XML); per HTML for non-presentation attributes in non-XML HTML documents. A `base` element changes the document base URL in any SVG or HTML document. Then: link activation navigates (HTML "navigate to a URL"; for an SVG target see below); URLs valid only as whole documents (‘image’, ‘script’ `href`) go to fetching; otherwise compare to the document base URL: equal except fragment means same-document (go to target identification), else fetch. A fragment-only URL in a style property is always same-document, regardless of the file declaring it.
2. **Fetching:** skip fetching if the reference comes from the `href` of an animation element and is not same-document (invalid, never fetched); if the referencing document is in **secure static or secure animated mode**, external file references are disallowed (treated as a network error unless a data URL); likewise if security restrictions block access. Requests use potentially-CORS-enabled fetch: for ‘image’ and ‘script’ `href` the state from their `crossorigin` attribute; for style properties and presentation attributes "anonymous"; otherwise "no-cors". Origin rules follow HTML, with ‘script’ like `script` and ‘image’ like `img`; default origin behaviour is *taint*. A fetch error or empty body is an invalid reference. UAs may time-limit non-same-document references (then a network error).
3. **Subresource document:** if the target must be an element, parse the fetched document in **secure static mode** (no further external fetches, no scripts, no animation); the resulting DOM is **immutable**. UAs may cache parsed documents if processing mode, caching and CORS rules permit.
4. **Target element:** no fragment means the **root element** of the referenced document. Otherwise the element with that ID, if present. If absent and the document is immutable (any external subresource, or the current document in any mode other than dynamic interactive after parsing) the reference is invalid; otherwise mutations are observed until it resolves or the document becomes immutable. The target must be a valid target for the reference:

| Reference | Valid target |
|---|---|
| ‘a’ `href` | any local or non-local resource |
| ‘image’ | a document processable as an image |
| ‘linearGradient’ | a different ‘linearGradient’ or a ‘radialGradient’ |
| ‘radialGradient’ | a ‘linearGradient’ or a different ‘radialGradient’ |
| ‘pattern’ | another ‘pattern’ |
| ‘script’ | an external document providing the script |
| ‘textPath’ | an element implementing `SVGGeometryElement` |
| ‘use’ | an SVG-namespaced element |
| `marker`, `marker-start`, `marker-mid`, `marker-end` | a ‘marker’ |
| `fill`, `stroke` | see [fill-and-stroke](../../painting/fill-and-stroke/SKILL.md) |

For references that accept either an element or an image (e.g. `mask`): if the target element is not an allowed type, the referenced resource is the **whole file**, with the fragment used as for any image. In all other cases an unallowed element or document type is an invalid reference.

## The ‘a’ element

Container, renderable element. Content: descriptive content plus anything its parent allows, **except another ‘a’** (if the parent is a ‘switch’, use the nearest non-switch ancestor's model). Attributes: ‘href’ (URL, animatable), ‘target’, ‘download’, ‘ping’, ‘rel’, ‘hreflang’, ‘type’, ‘referrerpolicy’ (the last six as for HTML `a`), deprecated `xlink:href`/`xlink:title`, presentation attributes. DOM `SVGAElement`.

- It is a link only if it has `href` (or `xlink:href`); otherwise an inactive placeholder.
- **No nested links.** An ‘a’ inside any other hyperlink element (SVG or other namespace) ignores `href`, is inactive, and renders as a generic container (rendering of invalid nested links is **at risk**).
- Hit regions are per rendered child element (per its `pointer-events`), not the ‘a’ bounding box. All links must be keyboard-focusable and activatable.

`target` (animatable, initial `_self`): `_self` replaces the current SVG image's browsing context; `_parent` the immediate parent context; `_top` the whole window/tab; `_blank` a new unnamed context (same as `_top` if multiple windows are unsupported); `<XML-Name>` a named context (reused if it exists and is accessible, else created; should not start with `_`). Navigation security is defined by HTML. `_replace` is gone (use `_self`); `_new` is **not** legal (use `_blank`).

`download` (non-empty value is a suggested filename), `ping`, `rel`, `hreflang`, `type`, `referrerpolicy` have HTML meaning; the WG is awaiting HTML's clarification of their processing model.

`SVGAElement` IDL: `target` (`SVGAnimatedString`), `download`, `ping`, `rel`, `relList`, `hreflang`, `type`, `referrerPolicy` (reflects `referrerpolicy`, limited to known values); `href` through the URL-reference mixin. Its URL is set from `href`, else from `xlink:href`; updating re-serialises whichever attribute exists (preferring `xlink:href` if present).

## Linking into SVG content

Fragment forms for `image/svg+xml` resources:

| Form | Example | Effect |
|---|---|---|
| Bare name | `MyDrawing.svg#MyView` | element by ID; if it is a ‘view’, that view applies (see below) |
| SVG view spec | `MyDrawing.svg#svgView(viewBox(0,200,1000,1000))` | defines the view in the fragment |
| Spatial media fragment | `MyDrawing.svg#xywh=0,200,1000,1000` (`pixel:` default, or `percent:`) | overrides the viewBox |
| Temporal media fragment | `MyAnimation.svg#t=10` | start time (and optional end time) |
| Combined | `...#xywh=0,200,1000,1000&t=10` | both |

Grammar:

```text
SVGFragmentIdentifier ::= BareName *( "&" timesegment ) | SVGViewSpec *( "&" timesegment )
                        | spacesegment *( "&" timesegment ) | timesegment *( "&" spacesegment )
SVGViewSpec           ::= 'svgView(' SVGViewAttributes ')'
SVGViewAttributes     ::= SVGViewAttribute | SVGViewAttribute ';' SVGViewAttributes
SVGViewAttribute      ::= viewBoxSpec | preserveAspectRatioSpec | transformSpec
viewBoxSpec           ::= 'viewBox(' ViewBoxParams ')'
preserveAspectRatioSpec = 'preserveAspectRatio(' AspectParams ')'
transformSpec         ::= 'transform(' TransformParams ')'
```

(The prose says there are four attribute types, but the grammar lists three; follow the grammar.) Params mirror the ‘viewBox’, ‘preserveAspectRatio’ attributes and the `transform` property (`transform(scale(5))`; other transform properties like `transform-origin` are not supported). Commas separate numbers, **semicolons** separate attributes, spaces are allowed, each attribute type at most once, any order. ViewBox then Transform are applied in order. Fragments may be URL-escaped (e.g. `%3B` for `;` so lists of URLs can be animated).

Initial view when linking into an SVG:

- No fragment: use the view attributes of the outermost ‘svg’.
- Spatial fragment: outermost ‘svg’ attributes, with ‘viewBox’ replaced by x, y, width, height (percent form is computed against the resolved SVG size; if unresolvable, use the CSS rules for inline replaced elements).
- Temporal fragment: as if no fragment, but rendered as if `setCurrentTime` was called with the begin time; an end time acts like `pauseAnimations` at that time.
- ‘view’ element ID: the root ‘svg’ is displayed, and the ‘view’'s attributes override the root's.
- `svgView(...)`: the root ‘svg’ is displayed using the given parameters, which override the root's; unspecified ones do **not** reset the root's values.
- Combinations apply each part.

### The ‘view’ element

Category none; content: ‘script’, ‘style’; attributes: ‘viewBox’, ‘preserveAspectRatio’. DOM `SVGViewElement : SVGElement` includes `SVGFitToViewBox`. The `viewTarget` attribute was removed.

## Source docs

Verbatim copies, for details not covered above:

- [linking.md](references/linking.md)
