---
name: embedded-content
description: 'SVG embedded content: the image element (raster and SVG sources, preserveAspectRatio, auto sizing, overflow, crossorigin), foreignObject for HTML and other namespaces, the positioning rectangle shared by both, and the SVGImageElement/SVGForeignObjectElement interfaces. Use when loading images into SVG, embedding HTML or other XML content, or deciding how referenced documents are processed.'
---

# Embedded Content: ‘image’ and ‘foreignObject’

Embedded content imports another resource (‘image’) or content from another vocabulary (‘foreignObject’). Use it to place raster or SVG images, size them automatically, control fit and clipping, or embed HTML/MathML in SVG. URL handling is in [linking](../linking/SKILL.md); viewBox/preserveAspectRatio math is in [coordinate-systems](../../coordinate-systems/SKILL.md).

## Placement

- The geometry properties `x`, `y`, `width`, `height` define the **positioning rectangle**, which is also the element's bounding box (graphics may overflow it, depending on `overflow`).
- Single referenced resource (‘image’): the positioning rectangle in current coordinates (after all transforms) gives the **specified size**; the concrete object size and position come from the CSS Default Sizing Algorithm for replaced elements. `object-fit` and `object-position` apply and may push the object outside the rectangle; `overflow` then decides clipping.
- Document fragment (‘foreignObject’): the rectangle is the bounds of a **containing block** for CSS layout of the children, scaled in the current coordinate system (including viewBox transforms). The element is implicitly absolutely positioned, so absolutely positioned children are placed relative to it.
- `width` or `height` of zero disables rendering of the element and its content. `auto` sizes from the resource's intrinsic dimensions/aspect ratio; with no intrinsic size the object is assumed **300px × 150px**.
- CSS `top`, `margin` etc. do **not** position the embedded element in SVG coordinates (they can position children of ‘foreignObject’ or HTML embedding elements).
- ‘image’ content is compatible with Resource Hints for prioritising downloads.

## ‘image’

Graphics, graphics-referencing, renderable, structurally external element. Content: ‘clipPath’, ‘mask’, ‘script’, ‘style’ (plus animation/descriptive). Attributes: ‘href’ (URL, animatable; deprecated `xlink:href`/`xlink:title`), ‘preserveAspectRatio’, ‘crossorigin’ (`anonymous` | `use-credentials`, a CORS settings attribute; animatable), presentation attributes. Geometry `x`, `y`, `width`, `height`. DOM `SVGImageElement`.

- Renders a **complete file** into the rectangle: raster files (PNG, JPEG) or `image/svg+xml`. Conforming viewers must support at least **PNG, JPEG and SVG**. An embedded SVG is processed in **secure animated mode** if the current document supports animation, otherwise **secure static mode**.
- The result is always RGBA: RGB images get alpha 1; grayscale images use their channel for R, G, B and alpha 1.
- ‘preserveAspectRatio’ fits the image into the concrete object size (after `object-fit`/`object-position`) giving the **image-rendering rectangle** (the SVG viewport for an SVG image). It only matters when the concrete size does not already match the intrinsic aspect ratio: any `object-fit` other than the default `fill` makes it a no-op; to turn aspect control off it must be set to `none`. The aspect ratio is the image's intrinsic one (for SVG see intrinsic sizing in [coordinate-systems](../../coordinate-systems/SKILL.md)); if there is none, the attribute is ignored and the image fills the positioning rectangle.
- The referenced SVG's own root ‘preserveAspectRatio’ is **ignored** (treated as `none`).
- UA stylesheet: `overflow: hidden` on ‘image’, clipping to the positioning rectangle. For an embedded SVG, **two** overflow values apply: the ‘image’'s decides whether the image-rendering rectangle is clipped to the positioning rectangle; the referenced SVG root's decides whether its graphics are clipped to the image-rendering rectangle (new in SVG 2; previously `overflow`/`clip` on the embedded SVG were ignored).
- Fragments: media fragments (`#xywh=...`) can crop a raster; SVG views work for SVG images; either may change intrinsic dimensions/aspect ratio.
- The image is a separate document with its own DOM: **no property inheritance** into it, and unlike ‘use’ it cannot reference elements inside an SVG file.
- A target-only URL (`#x`) refers to the same file, rendered again as an independent image; being secure mode, its own references are not processed, so no infinite recursion.
- ‘image’ always forms a stacking context ([root skill](../../SKILL.md)).

## ‘foreignObject’

Graphics, renderable, structurally external element. Content: any elements or character data. Presentation attributes; geometry `x`, `y`, `width`, `height`. DOM `SVGForeignObjectElement`.

- Embeds elements from a non-SVG namespace (HTML text, form inputs, MathML) rendered by another user-agent process, subject to SVG transformations, filters, clipping, masking and compositing.
- The HTML parser treats children as an HTML document fragment: `svg` and `math` (and descendants) go to the SVG/MathML namespaces, every other tag to HTML.
- SVG-namespaced children are **not rendered** unless inside a complete SVG fragment with its own root ‘svg’ descendant of the ‘foreignObject’.
- For fallbacks combine it with ‘switch’ and ‘requiredExtensions’ ([document-structure](../../document-structure/SKILL.md)). The spec does not define how ‘requiredExtensions’ values map to XML languages. UAs are not required to embed arbitrary foreign types, but must support ‘switch’ and render valid SVG alternatives within it.
- UA stylesheet: `overflow: hidden`; the element creates a new CSS containing block (not an SVG viewport) and stacking context following CSS 2.1 Appendix E rules.

## DOM interfaces

| Interface | Members |
|---|---|
| `SVGImageElement` | `x`, `y`, `width`, `height` (`SVGAnimatedLength`), `preserveAspectRatio` (`SVGAnimatedPreserveAspectRatio`), `crossOrigin` |
| `SVGForeignObjectElement` | `x`, `y`, `width`, `height` (`SVGAnimatedLength`) |

`SVGImageElement` takes `href` via the `SVGURIReference` mixin ([data-types-and-dom](../../data-types-and-dom/SKILL.md)); `SVGForeignObjectElement` does not (‘foreignObject’ has no ‘href’).

## Source docs

Verbatim copies, for details not covered above:

- [embedded.md](references/embedded.md)
