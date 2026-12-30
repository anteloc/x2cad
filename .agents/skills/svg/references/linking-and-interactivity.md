# References, Links, Views, Events and Scripting

Use this to resolve or generate `href`/`url()` references, links and views, or to reason about events and hit-testing. Chapter 16 (linking) is `references/docs/linking.md`, chapter 15 (scripting) is `references/docs/interact.md`, and Appendix D (animation) is `references/docs/animate.md`.

## References (§16.1)

- **Two forms:**
  - A plain URL in `href` attributes. It is not valid in presentation attributes.
  - `url()` in CSS properties and presentation attributes such as `fill="url(#g)"`. No other attribute takes `url()`.
- **`xlink:href` is deprecated.** If both are present, the namespace-less `href` wins (§16.1.6).
  - Generators must write `href`, and may add `xlink:href` (with the XLink namespace declared) for old readers.
  - Readers must accept both. Use a ‘title’ child instead of `xlink:title`.
- **Processing (§16.1.7):**
  1. Make the URL absolute.
  2. Fetch the document if needed. In secure modes, and for animation elements, external files are refused.
  3. Parse a fetched document in secure static mode, as an immutable resource document.
  4. Find the target. **Without a fragment, the target is the root element.**
- **Validity:** a reference is invalid if it is circular, fails to load, can't be found, or points to the wrong element type. The valid targets per referencing element are in §16.1.7.5: gradients take gradients, ‘use’ any SVG element, ‘textPath’ any `SVGGeometryElement`, markers a ‘marker’.
- Whether an invalid reference is an *error* depends on the attribute. Paints with a fallback use the fallback, and `use` or `textPath` content isn't rendered.
- In dynamic documents, same-document references are re-resolved when the DOM changes.

## The ‘a’ element (§16.2)

- It is a link only with `href`. **Nested links are inactive**, and the inner ‘a’ renders as a plain group.
- The clickable area is the painted children, not the bounding box.
- `target` is `_self` by default, or `_parent`, `_top`, `_blank` or a name. `_new` and `_replace` are not valid.
- `download`, `rel`, `hreflang`, `type`, `ping` and `referrerpolicy` follow HTML.

## Linking into SVG (§16.3)

- `file.svg#id` targets an element. If it is a ‘view’, its `viewBox`/`preserveAspectRatio` override the root ones.
- `#svgView(viewBox(0,0,100,100);preserveAspectRatio(none);transform(scale(2)))` sets a view inline. Semicolons separate the parts, and each may appear at most once.
- Media fragments: `#xywh=…` (optionally `percent:`) replaces the viewBox, and `#t=10` sets the start time.
- The grammar and the initial-view rules are in §16.3.1–16.3.2.

## Events (§15.2–15.5, §15.8)

- SVG uses the UI Events and Clipboard events. `SVGLoad` and `SVGError` became `load` and `error`.
- `load` fires on structurally external elements and on the outermost ‘svg’ once everything has loaded.
- `on*` attributes are not animatable. They run as listeners in the bubbling and at-target phases, with the event available as `evt`.
- Animation events: `onbegin`, `onend` and `onrepeat` on animation elements.
- **Target:** the topmost **graphics** element under the pointer, as `pointer-events` qualifies it. The outermost ‘svg’ of a standalone file is never the target.
- **Hit-testing:** clipped-away areas are not hit. **Masked areas are hit even where the mask is fully transparent.** Filters and opacity values don't matter.
- The processing order after dispatch (tooltip, pseudo-classes, animation, link, selection, context menu) is in §15.5.2.

## `pointer-events` (§15.6)

- `auto` (the default) behaves as `visiblePainted`: the element is hit over a fill or stroke that isn't `none`, and only when visible.
- `visibleFill`, `visibleStroke` and `visible` ignore the paint values. `painted`, `fill`, `stroke` and `all` ignore visibility. `bounding-box` uses the bounding box, and `none` is never hit.
- Text is hit-tested per character cell, and images and ‘foreignObject’ by their rectangle.

## Focus and script (§15.7, §15.9)

- Focus follows HTML: valid `tabindex`, links and the root element are focusable. Non-rendered elements cannot take focus.
- ‘script’ behaves like HTML `script`: `href`, `type` (default ECMAScript, unknown types are not run) and `crossorigin`.
- Scripts in ‘use’ shadow trees are inert, and no script runs in secure modes.

## Animation (Appendix D)

The animation elements live in SVG Animations. CSS Animations and Transitions, the DOM and Web Animations can also animate SVG. None of them is mandatory, but any supported method must respect the processing modes in chapter 2.

## Source docs

- `references/docs/linking.md`
- `references/docs/interact.md`
- `references/docs/animate.md`
