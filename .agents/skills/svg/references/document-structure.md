# Document Structure: svg, g, defs, symbol, use, switch, image

This guide covers building, traversing or resolving an SVG tree. Chapter 5 is `references/docs/struct.md`, and chapter 12 (‘image’, ‘foreignObject’) is `references/docs/embedded.md`.

## Fragments and the ‘svg’ element (§5.1)

- The namespace is `http://www.w3.org/2000/svg`. XML needs it declared. The HTML parser puts inline `<svg>` there by itself.
- An **SVG document fragment** starts at an ‘svg’ that is the document root, or whose parent is not in the SVG namespace. An ‘svg’ inside SVG content is a nested viewport, not a new fragment.
- On the outermost ‘svg’, `width`/`height` give the intrinsic size, and `x`/`y` have no effect. On a nested ‘svg’, all four place it. `auto` counts as 100%.
- Add a ‘viewBox’ to files meant to be embedded, so they scale. SVG 2 also allows ‘transform’ on nested ‘svg’.

## Grouping and definitions (§5.2–5.4)

- ‘g’ groups content (and forms a compositing group). ‘defs’ holds referenced content that never renders directly, though it can always be referenced. Put definitions in ‘defs’ before their use.
- ‘symbol’ is a template that renders only through ‘use’. It behaves like a nested ‘svg’, with ‘viewBox’, ‘preserveAspectRatio’, default `x/y/width/height`, and the new **‘refX’/‘refY’** anchor point. See §5.4.1, where an absent refX/refY is **not** the same as 0.

## ‘use’ (§5.5)

- `href` (or the deprecated `xlink:href`) names the element to clone. A URL without a fragment means the other document's **root element**, which is new in SVG 2.
- Cross-origin and `data:` URLs are **not allowed** in ‘use’.
- The clone lives in a read-only **use-element shadow tree** (§5.5.1). The ‘use’ is the host, and the clone is the *instance root*. Instances mirror later changes to the source.
- A cycle (referencing an ancestor) puts the ‘use’ in error.
- **Layout pitfall (§5.5.2):** `x`/`y` append `translate(x,y)` to the right end of the ‘use’’s own transform. Clips, masks and filters on the ‘use’ in `userSpaceOnUse` therefore see the shifted space. Wrap the ‘use’ in a ‘g’ and put the effects there.
- `width`/`height` only matter when the target is an ‘svg’ or ‘symbol’. They override its values, and `auto` keeps them.
- **Styling pitfall (§5.5.3):** instances inherit from the ‘use’, not from the source's ancestors.
- The shadow tree has its own list of the source document's style sheets, matched against the cloned subtree only. A selector that depends on uncloned ancestors (`.special circle`) stops matching.
- `visibility: hidden` on the ‘use’ does not hide descendants set to `visible`.
- Events inside are retargeted to the ‘use’ (§5.5.5). Animations of the source also run in the instances (§5.5.4).

## Conditional processing and ‘switch’ (§5.6)

- ‘requiredExtensions’ (URLs, all must be supported) and ‘systemLanguage’ (comma-separated BCP 47 tags) evaluate to true or false. Absent means true.
- False acts like `display: none`, but the element can still be referenced.
- `requiredFeatures` from SVG 1.1 is gone.
- ‘switch’ renders the **first direct child** whose conditions are true, and skips the rest. `display` and `visibility` do not affect the test.
- End the ‘switch’ with a child that has no conditions, as the fallback. Put specific language tags before general ones.

## Metadata and common attributes (§5.7–5.12)

- ‘title’, ‘desc’ and ‘metadata’ never render. ‘title’ gives the accessible name and ‘desc’ the description, so don't emit empty ones.
- Every element takes `id`, `class`, `style`, `lang`, `tabindex`, `autofocus` and `data-*`. ‘xml:space’ is deprecated: use the CSS `white-space` property.
- Unknown foreign-namespace elements stay in the DOM unrendered (§5.10).

## ‘image’ and ‘foreignObject’ (chapter 12)

- `x/y/width/height` form the positioning rectangle. Sizing follows the CSS replaced-element rules, so `object-fit`/`object-position` apply.
- A resource with no intrinsic size counts as **300 × 150 px**.
- Viewers must support **PNG, JPEG and SVG**. An SVG image runs in secure (static or animated) mode, so its scripts and external references don't load. It is a separate document: nothing inherits into it, and unlike ‘use’ you cannot target an element inside it.
- ‘preserveAspectRatio’ on ‘image’ only matters when `object-fit` is `fill`. The referenced SVG's own ‘preserveAspectRatio’ is ignored.
- ‘foreignObject’ embeds HTML or MathML laid out in a CSS containing block. Pair it with ‘switch’ and ‘requiredExtensions’ for fallbacks (§12.4).

The DOM interfaces (SVGSVGElement, SVGUseElement, SVGImageElement…) are in §5.13 and §12.5.

## Source docs

- `references/docs/struct.md`
- `references/docs/embedded.md`
