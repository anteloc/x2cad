---
name: document-structure
description: 'SVG document structure: the svg element and nesting, g, defs, symbol, use (shadow tree, instances), switch and conditional processing, desc/title/metadata, the ''id''/''class''/''style''/''lang'' core attributes, and the SVGSVGElement, SVGGElement, SVGUseElement DOM interfaces, plus accessibility and animation pointers. Use when building or traversing an SVG tree, resolving use references, handling systemLanguage, or implementing SVGSVGElement methods.'
---

# SVG Document Structure

How SVG content is organised: document fragments, the ‘svg’ root, grouping, reusable definitions, ‘use’ shadow trees, conditional processing, descriptive elements and the attributes every element shares. Use it to build, traverse or resolve an SVG tree. The rendering tree and `display` rules are in the [root skill](../SKILL.md).

## Vocabulary

| Term | Meaning |
|---|---|
| SVG document fragment | A subtree starting at an ‘svg’ element that is the document root or whose parent is **not** in the SVG namespace. An ‘svg’ that is a direct child of another SVG element is not a fragment root. |
| outermost svg element | The furthest ‘svg’ ancestor still in the current fragment. |
| structural elements | ‘defs’, ‘g’, ‘svg’, ‘symbol’, ‘use’ |
| container elements | ‘a’, ‘clipPath’, ‘defs’, ‘g’, ‘marker’, ‘mask’, ‘pattern’, ‘svg’, ‘switch’, ‘symbol’ |
| graphics elements | ‘circle’, ‘ellipse’, ‘foreignObject’, ‘image’, ‘line’, ‘path’, ‘polygon’, ‘polyline’, ‘rect’, ‘text’, ‘textPath’, ‘tspan’ |
| graphics referencing elements | ‘image’, ‘use’ |
| structurally external elements | ‘foreignObject’, ‘image’, ‘script’, ‘use’ when they have an ‘href’ |
| descriptive elements | ‘desc’, ‘metadata’, ‘title’ |

## Namespace

The SVG namespace is `http://www.w3.org/2000/svg` (same as earlier versions).

- XML: declare it, either as default (`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">`) or with a prefix (`<svg:svg xmlns:svg="http://www.w3.org/2000/svg">`, then every element needs the prefix).
- HTML syntax: no ‘xmlns’ needed; the HTML parser creates SVG elements in the right namespace.
- Unknown foreign-namespace elements stay in the DOM but are not rendered; unknown foreign attributes stay in the DOM and are ignored. The HTML parser does not parse namespaced foreign names as such (the prefix becomes part of the name).

## The ‘svg’ element

Container, renderable, structural element. Content: animation, descriptive, paint-server, shape and structural elements, plus ‘a’, ‘clipPath’, ‘filter’, ‘foreignObject’, ‘image’, ‘marker’, ‘mask’, ‘script’, ‘style’, ‘switch’, ‘text’, ‘view’.

- Own attributes: ‘viewBox’, ‘preserveAspectRatio’, ‘transform’ (new in SVG 2: transforms on nested ‘svg’ are allowed), conditional processing, core, ARIA and event attributes. Geometry properties: `x`, `y`, `width`, `height`.
- Outermost ‘svg’: `width`/`height` give the intrinsic size of the fragment; `x`/`y` have **no effect**.
- Nested ‘svg’: `x`, `y`, `width`, `height` define the rectangle the content is placed in (also establishing a new viewport, see [coordinate-systems](../coordinate-systems/SKILL.md)).
- A computed `auto` for width/height is treated as `100%`.
- Put a ‘viewBox’ on the outermost ‘svg’ of documents meant to be embedded, so they scale to fit.

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="5cm" height="4cm">
  <desc>Four separate rectangles</desc>
  <rect x="0.5cm" y="0.5cm" width="2cm" height="1cm"/>
  <rect x=".01cm" y=".01cm" width="4.98cm" height="3.98cm"
        fill="none" stroke="blue" stroke-width=".02cm"/>
</svg>
```

## Grouping and definitions

- **‘g’**: container for related graphics. Name groups with `id` for reuse or animation. Groups nest to any depth. Shares the ‘svg’ content model.
- **‘defs’**: container for referenced content that must not render directly. Same content model as ‘g’. The UA stylesheet forces `display: none` on it (with importance over author rules), but descendants stay in the source tree and can always be referenced. Define referenced elements before use, ideally in one ‘defs’.

## The ‘symbol’ element

A template for ‘use’; never rendered directly.

- Establishes a nested coordinate system; behaves like a nested ‘svg’ when instantiated.
- Attributes: ‘viewBox’, ‘preserveAspectRatio’, and (new in SVG 2) ‘refX’, ‘refY’; geometry properties `x`, `y`, `width`, `height` (default size, overridable on the ‘use’; `auto` is treated as `100%`).
- ‘refX’/‘refY’: `<length>` or `left | center | right` / `top | center | bottom` (0%, 50%, 100%). They are in the symbol content's coordinate system, after ‘viewBox’/‘preserveAspectRatio’. Unspecified is **not** the same as `0`: with none given, the top-left of the symbol's viewport sits at the x,y point.
- UA stylesheet: `overflow: hidden` (clips to the symbol viewport) and `display: none`. The instance that is the direct referenced element of a ‘use’ always computes `display: inline` (rendered whenever the ‘use’ is). Any other ‘symbol’ cloned into the shadow tree acts as a definition and is not rendered.
- Unlike ‘marker’/‘pattern’ (graphical effects), symbol content is fully interactive, inside a shadow tree.

## The ‘use’ element

Renders a copy of the referenced element (and its whole subtree) in place.

| Item | Rule |
|---|---|
| Attributes | ‘href’ (URL, animatable; deprecated ‘xlink:href’ fallback), core, conditional, presentation; geometry `x`, `y`, `width`, `height` |
| Content | animation and descriptive elements, ‘clipPath’, ‘mask’, ‘script’, ‘style’ |
| No fragment | `href` to a document without a fragment refers to that document's **root element** (new in SVG 2) |
| Invalid | Referenced element not an SVG element, or a (shadow-including) ancestor of the ‘use’ (circular): the ‘use’ is in error. Unresolved/invalid references are not rendered and count as an empty container for bounding boxes |
| Security | Cross-origin and data-URL resource requests are not allowed in ‘use’ |

### Layout

- `x`,`y` append `translate(x, y)` to the **right end** of the ‘use’ element's own transform list. This applies to the ‘use’ itself, so `userSpaceOnUse` masks, clips or filters on the ‘use’ are computed in the shifted space. To avoid that, wrap the ‘use’ in a ‘g’ and put the effects on the ‘g’.
- `width`/`height` on ‘use’ only matter if the referenced element establishes a viewport (‘svg’ or ‘symbol’); a value other than `auto` overrides the referenced element's. Negative is invalid and ignored; zero disables rendering of that element.
- ‘use’ does not itself establish a viewport, so percentages in reused content are unaffected.
- Shadow content draws in the coordinate system of the ‘use’ unless it establishes its own viewport.

### The use-element shadow tree

- Host = the ‘use’; shadow root's only child is the **instance root** (clone of the referenced element). The SVG DOM shows only the ‘use’, not instances.
- Created whenever the reference resolves, even if the ‘use’ is not rendered (inside ‘defs’, `display: none`, failed conditional).
- Open (inspectable) but read-only: modifications throw `NoModificationAllowedError`. ‘script’ elements inside are inert.
- Any valid SVG subtree can be cloned (not just graphics elements). Mutations of the source are mirrored; if the reference becomes unresolved, the tree is discarded. Recursive ‘use’ is fine unless it creates a cycle (then the offending ‘use’ or instance is in error and not rendered).
- External sources: URLs in attributes and styles are made absolute before cloning; the shadow tree uses the including document's base URL.
- `id` is cloned too; no uniqueness conflict because the trees are distinct.

### Styling in shadow trees

- Instances inherit from the host ‘use’, **not** from the original's ancestors. Presentation attributes and `style` are cloned.
- Outer-document rules do not match shadow elements; the tree has its own stylesheet list (same objects for same-document sources, read-only for external ones).
- A complex selector that depends on ancestors/siblings that were not cloned (e.g. `.special circle`) no longer matches, and `:nth-child`-style pseudo-classes may differ. This differs from SVG 1.1 style cloning.
- Dynamic pseudo-classes (`:hover`) match the instance or its source, whichever is interacted with.
- `visibility: hidden` on a ‘use’ does not guarantee hidden content: any instance descendant with `visibility: visible` still shows.

### Animation and events

- Animations on referenced content apply to instances (Web Animations via read-only `ShadowAnimation`; animation elements get equivalent instances). All run on the host's document timeline. Event-triggered animations tied to an `id` begin for any instance receiving the event; implicit-target ones only for the instance interacted with.
- Event listeners on the source also listen on each instance. Events inside the tree bubble shadow tree → shadow root → ‘use’ → ancestors, and are **retargeted** so outside listeners see the ‘use’ as target. If `target` and `relatedTarget` would both retarget to the same ‘use’, the event does not propagate outside. Listeners cannot be added directly to read-only instances.

## Conditional processing

‘requiredExtensions’ and ‘systemLanguage’ evaluate true/false (absent = true). A false result behaves like used `display: none`, but the element can still be referenced. It affects graphics elements, ‘a’, ‘foreignObject’, text content and animation (prevents playing); it never affects ‘style’/‘script’. In a never-rendered container (‘pattern’, ‘mask’) it changes whether the child contributes.

- ‘requiredExtensions’: space-separated URLs of language extensions; true only if all are supported. Empty string is false. `requiredFeatures` from SVG 1.1 was dropped as unreliable.
- ‘systemLanguage’: comma-separated BCP 47 tags. Evaluation: parse tokens, drop empty ones; none left means false; for each tag and each user language (in preference order), true if ASCII case-insensitive equal, or the user language is a prefix of the tag followed by `-`; otherwise false. Put more specific tags first inside a ‘switch’.
- **‘switch’**: renders the **first** direct child (‘a’, ‘foreignObject’, ‘g’, ‘image’, ‘svg’, ‘switch’, ‘text’, ‘use’) whose conditional attributes are all true; the rest are skipped. `display`/`visibility` do not affect the test. Always end with a child without ‘systemLanguage’ as a catch-all.

```xml
<switch>
  <text systemLanguage="fr" x="10" y="30">Bonjour</text>
  <text systemLanguage="ja" x="10" y="30">こんにちは</text>
  <text x="10" y="30">Hello</text>
</switch>
```

## Descriptive elements

‘title’, ‘desc’, ‘metadata’ are never rendered (UA stylesheet `display: none`, important). ‘title’ and ‘desc’ hold text (or foreign markup, of which only plain text is exposed).

- Any container or graphics element may have ‘title’/‘desc’ children. Sibling copies must have different languages (`lang`); the UA picks the best match for the user, an empty `lang=""` ranks lowest, else the first. Multiple localised copies are **at risk** (no known implementations).
- Text feeds the platform accessibility name (title) and description (desc). Do not emit empty or whitespace-only ones. Give the root ‘svg’ of a stand-alone file a context-rich ‘title’. Prefer `aria-labelledby`/`aria-describedby` for visible labels; `aria-describedby` wins over ‘desc’.
- ‘metadata’ content should be elements from other XML namespaces (e.g. RDF/Dublin Core); SVG 2 dropped any required structure.
- HTML elements supported in SVG documents: `base`, `link`, `meta`, `style`, `script`. A `base` affects all URL values, but fragment-only references to the same document stay valid.

## Common attributes

Core attributes on every SVG element: ‘id’, ‘tabindex’, ‘autofocus’, ‘lang’, ‘xml:space’, ‘class’, ‘style’, plus all `data-*` attributes.

| Attribute | Rules |
|---|---|
| ‘id’ | Unique in the tree, non-empty, no whitespace. In XML it should be an XML name (no leading digit, `.` or `-`), but UAs should process any value. Avoid ids that parse as SVG view specs or media fragments. |
| ‘lang’ | BCP 47 tag or empty string (unknown). Inherited from the parent when omitted. If both `lang` and `xml:lang` are set they must match (ASCII case-insensitive) and `xml:lang` wins. |
| ‘xml:space’ | `default` or `preserve`; **deprecated**, use the `white-space` property. |
| ‘tabindex’ | Valid integer; controls focusability and sequential focus order. |
| ‘autofocus’ | Boolean; no effect if the element is not focusable. |

WAI-ARIA: the `role` attribute and all `aria-*` states and properties are allowed on the elements that list them. See Appendix C in the source docs for the accessibility feature summary (aria-labelledby/describedby/owns/controls, ‘g’ grouping, keyboard focus via ‘tabindex’, ‘title’, ‘a’, ‘lang’).

## Animation

SVG does not mandate any animation method. Supported ways: SVG animation elements (‘animate’, ‘animateMotion’, ‘animateTransform’, ‘set’, defined in a separate spec), CSS Animations, CSS Transitions, the SVG DOM, and the Web Animations API. A UA that supports animation must follow the processing-mode restrictions in [conformance](../reference/conformance/SKILL.md) and the shadow-tree rules above.

## DOM interfaces

Full IDL: [dom-idl](../reference/dom-idl/SKILL.md).

| Interface | Notes |
|---|---|
| `SVGSVGElement : SVGGraphicsElement` | `x`, `y`, `width`, `height` (SVGAnimatedLength), `currentScale`, `currentTranslate`, hit-testing methods, factories, `getElementById` |
| `SVGGElement`, `SVGDefsElement`, `SVGSwitchElement`, `SVGSymbolElement` | all extend `SVGGraphicsElement` (symbol is new in SVG 2 so the instance can be queried as graphics); symbol includes `SVGFitToViewBox` |
| `SVGDescElement`, `SVGTitleElement`, `SVGMetadataElement` | extend `SVGElement` |
| `SVGUseElement : SVGGraphicsElement` | `x`, `y`, `width`, `height`; includes `SVGURIReference` |
| `SVGUseElementShadowRoot : ShadowRoot` | root of each use shadow tree |
| `ShadowAnimation : Animation` | read-only mirror of `sourceAnimation` for shadow instances |
| `Document.rootElement` | **deprecated**; use `documentElement` |
| `GetSVGDocument.getSVGDocument()` | **deprecated**; use `contentDocument` on iframe/object |

`SVGSVGElement` details:

- `currentScale`/`currentTranslate` express a document pan/zoom matrix `[currentScale 0 0 currentScale tx ty]`, only effective on the **outermost** ‘svg’ (non-outermost: getter returns `1`, setter does nothing, translate point is read-only and `0,0`). The ‘transform’ property does not affect them; interaction with SVG views is poorly defined.
- `getIntersectionList(rect, ref)` / `getEnclosureList(rect, ref)` return a static NodeList of graphics elements (in document order) whose hit-sensitive region (honouring `pointer-events`) partially or fully lies within `rect` (given in the ‘svg’ element's coordinate system). Non-displayed subtrees are skipped; for a ‘use’ only the ‘use’ is returned. If `ref` is non-null, results not descending from it are removed. `checkIntersection(el, rect)` / `checkEnclosure(el, rect)` return true only if **all** non-container graphics elements within `el` qualify (false if there are none).
- Factories: `createSVGNumber()` (0), `createSVGLength()` (0), `createSVGAngle()` (0), `createSVGPoint()`, `createSVGMatrix()` (identity), `createSVGRect()`, `createSVGTransform()` (`matrix(1,0,0,1,0,0)`), `createSVGTransformFromMatrix(matrix)`. The Point/Matrix/Rect factories are deprecated in favour of constructors.
- `getElementById(id)`: first match in tree order among the ‘svg’ descendants, else null.
- `suspendRedraw`, `unsuspendRedraw`, `unsuspendRedrawAll`, `forceRedraw` are deprecated no-ops (`suspendRedraw` returns 1). `deselectAll()` is deprecated (same as `document.getSelection().removeAllRanges()`).

## Source docs

Verbatim copies, for details not covered above:

- [struct.md](references/struct.md)
- [access.md](references/access.md)
- [animate.md](references/animate.md)
