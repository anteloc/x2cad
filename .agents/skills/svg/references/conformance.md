# Conformance, Processing Modes, Accessibility and the Media Type

Use this to decide what a generator, converter or renderer must support, which features are on for embedded SVG, or how to treat invalid content. Chapter 2 is `references/docs/conform.md`, Appendix C (accessibility) is `references/docs/access.md`, and Appendix J (media type) is `references/docs/mimereg.md`.

## Processing modes (§2.2)

Four features turn on or off: script execution, external references, declarative animation and interaction.

| Mode | Scripts | External refs | Animation | Interaction |
|---|---|---|---|---|
| dynamic interactive | yes | yes | yes | yes |
| animated | no | yes | yes | no |
| secure animated | no | no | yes | no |
| static | no | yes | no | no |
| secure static | no | no | no | no |

- With external references off, a fetch acts as a **network error**. Same-document references and `data:` URLs always work.
- With animation off, animations don't apply at all. That is not the same as pausing at 0 s.

## Modes for embedded SVG (§2.3)

- SVG in ‘image’, HTML `img` or CSS `<image>` runs **secure animated** if the host supports animation, otherwise **secure static**.
- Documents loaded for ‘use’, for paint servers, or for style references to elements (such as a ‘mask’) run **secure static**.
- SVG glyphs in OpenType run secure animated or static.
- Inline SVG takes the host's mode. Content in ‘foreignObject’ takes the mode of the SVG around it.
- Sub-resource documents don't animate. Content cloned into the current document can animate on its timeline.
- Examples are in §2.3.1.

## Documents (§2.4)

- SVG is defined by its **DOM**. A conforming subtree is rooted at an SVG-namespace ‘svg’ and follows the content models, including those of Filter Effects, CSS Masking and SVG Animations.
- XML-compatible fragments add well-formedness, namespaces and valid XML IDs.
- A **stand-alone file** is well-formed XML with an ‘svg’ root.
- **Error processing (§2.4.6):** unless a rule says otherwise, rendering **continues**, and only the erroneous element, or the erroneous part of it, is skipped. Report errors with line and column if you can.

## Software (§2.5)

- **Generators** must emit conforming content and use Unicode encodings by default. For precise data they should follow the high-precision guidance in Appendix B.
- **Servers** use `image/svg+xml` and must flag gzip/deflate correctly: `Content-Encoding` for stored `.svgz`, `Transfer-Encoding` for on-the-fly compression. A mismatch puts the document in error.
- **Interpreters** (transcoders, optimizers, validators) parse all XML and namespace constructs and respect the DOM structure. A transcoder to another graphics format is also a **viewer**.
- **Viewers** must:
  - parse CSS 2.1 and apply presentation attributes;
  - do at least simple alpha compositing;
  - support `data:` URLs and **JPEG and PNG**, even in secure-only modes;
  - render **within one device pixel or point** of the exact result at 1:1;
  - support gzip and deflate;
  - use at least single precision for coordinates and **double precision for building CTMs** (formulas in §2.5.5).
- Printing (§2.5.5.1) should reflect the current zoom, animation and DOM state. High-quality viewers (§2.5.6) add anti-aliasing, ICC color and double-precision transforms throughout.

## Accessibility (Appendix C)

- Appendix C summarizes the accessibility features: ‘title’ and ‘desc’, ARIA attributes, `tabindex` focus, ‘a’ links, `lang`, and grouping with ‘g’.
- It points to the SVG Accessibility API Mappings and WAI guidance.

## Media type (Appendix J)

- `image/svg+xml`, with an optional `charset` parameter as for XML.
- Extension `.svg`, and `.svgz` for gzip. macOS UTI `org.w3c.svg`, Windows clipboard name "SVG Image".
- Fragment identifiers: bare names, `svgView(...)` and media fragments.
- **Security notes:**
  - XML entity expansion can exhaust memory.
  - Arbitrary URL references are possible.
  - Scripts are executable content.
  - Unknown-namespace content must be ignored.
  - `systemLanguage` can reveal user preferences.

## Source docs

- `references/docs/conform.md`
- `references/docs/access.md`
- `references/docs/mimereg.md`
