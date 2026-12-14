---
name: linking-embedding-scripting
description: 'How SVG connects to the outside world: URL references and links, embedded content such as raster and SVG images and HTML foreignObject, and scripting and interaction. Use when a task involves href, a, view/fragment identifiers, image, foreignObject, script, event attributes or pointer-events; pick the matching subskill.'
---

# Linking, Embedding and Scripting

How an SVG document connects to other resources and to the user: URL references and links, content embedded from other files or vocabularies, and scripting and pointer interaction.

| Task | Open |
|---|---|
| `href`/`xlink:href`, the ‘a’ element, URL fragments, `svgView(...)`, ‘view’ element, URL reference processing | [linking](linking/SKILL.md) |
| ‘image’ (PNG/JPEG/SVG), ‘foreignObject’ (HTML/MathML), positioning rectangle, auto sizing | [embedded-content](embedded-content/SKILL.md) |
| ‘script’, event attributes, `pointer-events`, `cursor`, focus, hit testing | [scripting-and-events](scripting-and-events/SKILL.md) |

Shared rules:

- Referenced SVG documents (via ‘image’, ‘use’ to another file, templates, fragment references) are processed in **secure** modes and treated as immutable; see [conformance](../reference/conformance/SKILL.md).
- Structurally external elements are ‘foreignObject’, ‘image’, ‘script’ and ‘use’ when they have an ‘href’; unresolved references on them delay the `load` event ([document-structure](../document-structure/SKILL.md)).

## Subskills

Read the one that matches your task:

- [linking](linking/SKILL.md): SVG linking: URL references and the href attribute (and deprecated xlink:href), the a element, processing of URL references, fragment identifiers and SVG views (svgView(...)), the view element, and the SVGAElement and SVGViewElement interfaces. Use when resolving internal or external references, building links, or writing sprite/fragment URLs such as file.svg#id.
- [embedded-content](embedded-content/SKILL.md): SVG embedded content: the image element (raster and SVG sources, preserveAspectRatio, auto sizing, overflow, crossorigin), foreignObject for HTML and other namespaces, the positioning rectangle shared by both, and the SVGImageElement/SVGForeignObjectElement interfaces. Use when loading images into SVG, embedding HTML or other XML content, or deciding how referenced documents are processed.
- [scripting-and-events](scripting-and-events/SKILL.md): SVG scripting and interactivity: the script element, event attributes (onclick, onload, onfocus...), supported events (load, error, unload, beginEvent...), pointer-events and hit testing, event processing order, the focus model and tabindex. Use when making SVG interactive, determining which element receives pointer input, or reviewing script handling.
