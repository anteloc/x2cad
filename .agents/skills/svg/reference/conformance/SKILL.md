---
name: conformance
description: 'SVG conformance: processing modes (dynamic interactive, animated, secure animated, static, secure static) for documents and sub-resources, document conformance classes (stand-alone files, markup fragments, DOM subtrees), error processing, software conformance classes (generators, authoring tools, servers, interpreters, viewers) and the image/svg+xml media type registration. Use when deciding which features a renderer must support or how to treat an invalid SVG document.'
---

# SVG Conformance, Processing Modes and Media Type

What a document, a generator, or a renderer must do to conform: the five **processing modes** (which features are on), the mandatory modes for embedded and referenced SVG, document conformance classes, error processing, software classes (generators, servers, interpreters, viewers) and the `image/svg+xml` media type. Use it to decide which features a renderer or converter must support, or how to treat an invalid document.

## Processing modes

Conformance is not binary; software may conform within a restricted feature set. Four features are toggled:

| Feature | Disabled means |
|---|---|
| declarative animation | animation elements and CSS Transitions/Animations are **not applied at all** (not the same as pausing at 0s: an animation beginning at 0s still does not apply) |
| external references | any fetch through an external reference acts as a **network error** (no data). Same-document references and `data:` URLs are always allowed |
| script execution | no ‘script’, event-attribute or other platform script runs |
| interaction | user input events have no effect (no DOM events, selection, focus change, link traversal, interaction-triggered animation) |

| Mode | Scripts | External refs | Animation | Interaction | Typical use |
|---|---|---|---|---|---|
| dynamic interactive | yes | yes | yes | yes | no restrictions |
| animated | no | yes | yes | no | animated image that may fetch resources |
| secure animated | no | no | yes | no | animated image, like a raster `img` |
| static | no | yes | no | no | print or non-animated image that may fetch resources |
| secure static | no | no | no | no | strictest; raster-image-like |

An SVG viewed directly should use the most comprehensive mode the UA supports.

### Modes for sub-resources and embedding

| How the SVG is used | Required mode |
|---|---|
| SVG in ‘image’ (and the same for HTML `img`, CSS `<image>` values) | **secure animated** if the embedding document supports declarative animation, else **secure static** |
| Loaded through ‘use’ references or paint-server cross-references | **secure static** |
| Style-property references to specific elements (e.g. a ‘mask’ element) | **secure static**; a whole SVG file used as an image mask may animate |
| SVG in a font (OpenType "SVG" table) | **secure animated** if animated glyphs are supported, else secure static (plus the OpenType UA stylesheet, see [styling](../../styling/SKILL.md)) |
| Inline SVG in a host document | the host document's mode |
| Content inside ‘foreignObject’ | the surrounding SVG document's mode; non-SVG foreign content with equivalent restrictions |

Animations do not run inside sub-resource documents (performance, and no timeline context), but elements cloned into the current document by ‘use’ or paint-server references may animate on the current timeline and can trigger loading of more sub-resources. Example: an SVG in `img` (secure animated) allows time-based animation but disables interactive animation, link navigation and scripts; inside it, ‘foreignObject’ content has scripts, interaction and external references disabled.

## Document conformance classes

SVG is defined by its DOM, not by a file format.

| Class | Requirements |
|---|---|
| Conforming SVG DOM subtree | rooted at an ‘svg’ element in the SVG namespace; follows the content models and attribute rules of this spec and of other specs for SVG-namespace elements (Filter Effects, CSS Masking, SVG Animations). A lone non-‘svg’ SVG element embedded in another XML document is **not** conforming. No size limits on elements, character data or attribute values. |
| Conforming SVG markup fragment | parses without error (other than network errors) with the right parser to a conforming DOM subtree; CSS stylesheets conform to the CSS 2.1 core grammar |
| Conforming XML-compatible markup fragment | also well-formed XML, conforms to Namespaces in XML, all `id` values are valid XML IDs, any `<?xml-stylesheet?>` is valid |
| Conforming XML-compatible DOM subtree | serialises to a conforming XML-compatible fragment without alteration (an `id` that is not an XML name, or a comment containing `--`, disqualifies it) |
| Conforming stand-alone file | well-formed XML, root element ‘svg’, root fragment is a conforming XML-compatible markup fragment, and any other SVG fragments (e.g. in ‘foreignObject’) are too |

### Error processing

A document or fragment is **in error** when it is non-conforming for its type or when the spec says so (e.g. bad attribute values). Dynamic documents can go in and out of error (DOM changes, animation). Unless a specific rule exists:

- Rendering **continues**; the erroneous element, or the erroneous part of it, is not rendered.
- UAs should report errors with as much detail as possible (message, line, character), applying error processing only when presentation updates.

## Software conformance classes

| Class | Definition | Conformance requirements |
|---|---|---|
| SVG generator | creates or exposes SVG as markup or DOM | always produce conforming DOM subtrees, markup fragments or stand-alone files; meet all author requirements; default to Unicode encodings; follow the high-precision guidelines for precise data ([paths](../../geometry/paths/SKILL.md)) |
| authoring tool | UI for humans to produce SVG (also a generator) | conforming generator plus all relevant **ATAG 2.0 Level A** requirements (AA and AAA encouraged) |
| SVG server | serves SVG (also a generator) | serve stand-alone files as **`image/svg+xml`**; indicate gzip/deflate correctly: `Transfer-Encoding` for compression applied at transfer time, `Content-Encoding` for stored compressed content (`.svgz`). A mismatch with the real compression makes the document in error for UAs. Prefer uploading plain `.svg` and letting the server compress; or serve pre-compressed `.svg.gz` with static gzip support |
| SVG interpreter | parses/processes SVG (transcoders, optimizers, analysis tools, validators) | parse all XML 1.0 and Namespaces constructs; correctly respect the DOM structure of any conforming XML-compatible fragment (semantics need not be fully interpreted); parse supported non-XML syntaxes (HTML) correctly; if it runs scripts or fetches resources, follow the sub-resource modes and Linking rules. A transcoder to another graphics representation (e.g. raster) is also a **viewer** |
| SVG viewer | renders to display, printer, engraver (also an interpreter) | see below |

### Conforming SVG viewer

Must be a conforming interpreter and render in at least one of the five processing modes, meeting all user-agent requirements for the features of its modes, plus:

- Parse all CSS 2.1 syntax; support CSS styling including all required properties/features ([styling](../../styling/SKILL.md)); apply styling through presentation attributes.
- Support at least **Simple Alpha Compositing** of the image onto the canvas.
- Support `data:` URLs (base64 or URL-encoded) wherever a document reference is allowed (an `image/svg+xml` data URL must be a well-formed complete SVG document). Support **JPEG and PNG** even if only secure modes are supported.
- Resample images per `image-rendering` ([fill-and-stroke](../../painting/fill-and-stroke/SKILL.md)).
- Derive the initial scale from physical device resolution where possible (CSS 2.1 section 4.3.2), else a reasonable approximation.
- Visual accuracy within **one device pixel or point** of the mathematically correct result at 1:1 zoom; sRGB color computations within one component value (0..255) where accurate sRGB is supported; printed output at printer resolution with the same features.
- Support gzip and deflate for any content type (send `Accept-Encoding` with at least both over HTTP).
- **Numeric precision:** at least single-precision floats for coordinate conversions, but **at least double precision for CTM generation** (multiplying 3x3 matrices in double, then rounding to single), and double precision for nested ScreenCTM.
- With interaction: zoom and pan, link activation, text search and selection, copy to clipboard, UAAG 2.0 Level A.
- With scripting: be a conforming ECMAScript implementation of the spec's IDL.
- If it has HTML/XHTML capability or styles XML with CSS: support `image/svg+xml` wherever raster images are allowed (`img`, `background-image`).
- Printing (implementation note): printed output should reflect the current zoom/pan, animation state and DOM changes; on static-only devices ignore animation and scripting elements and render the rest.

### Conforming high-quality SVG viewer

All of the above plus: professional-quality results and smooth, flicker-free animation; smooth edges on lines/curves/text at ≤150 dpi (anti-aliasing); ICC color management; high-quality image resampling; at least **double-precision** coordinate-transform arithmetic. With scripts, animation or interaction: progressive rendering and restricted screen updates. With interaction: background downloading of images and fonts. (The older "performance class" requirements were removed in SVG 2.)

## Media type `image/svg+xml` (Appendix J, normative)

| Item | Value |
|---|---|
| Type / subtype | `image` / `svg+xml`; optional parameter `charset` (as for `application/xml`, RFC 7303) |
| File extension | `svg`; `svgz` is an alias for gzip-compressed `svg.gz` |
| macOS | file type code `"svg "`; UTI `org.w3c.svg` (conforms to `public.image`, `public.xml`) |
| Windows clipboard | `"SVG Image"` |
| Fragment identifiers | bare names (shorthand pointers), SVG views, or media fragments ([linking](../../linking-embedding-scripting/linking/SKILL.md)) |
| Usage | common; no restrictions |
| Security | XML entity expansion can exhaust memory; elements can reference arbitrary URIs (RFC 3986 section 7); referenced scripts are executable content; extension content outside the SVG namespace must be ignored by processors following the normative semantics |
| Privacy | `requiredExtensions` and `systemLanguage` can reveal UA configuration and language preference |
| Interoperability | processors must expect well-formed XML but cannot assume validity to a DTD/schema or recognition of all elements and attributes; unknown elements/attributes follow the spec's processing rules |

## Source docs

Verbatim copies, for details not covered above:

- [conform.md](references/conform.md)
- [mimereg.md](references/mimereg.md)
