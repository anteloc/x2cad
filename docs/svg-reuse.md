# Repeated SVG geometry and embedded styles

The [compass](../tests/fixtures/drawings/compass.svg) draws a scale from one tick, a 15°
sector and rotated copies of a quadrant. The stylesheet sets the pen color
and width on the dial and hides the construction lines. The plot contains
105 strokes on an 80 × 80 mm page. Converting that plot back to SVG with
`--page-size-mm 80 80` and plotting it again reproduces the same HPGL bytes.

![Compass rose rendered from SVG and the converted HPGL](../artifacts/reuse/compass.png)

After [installing previews](previews.md), run these commands
from the checkout.

```sh
uv run x2cad to-hpgl tests/fixtures/drawings/compass.svg -o compass.hgl
uv run --extra preview x2cad compare tests/fixtures/drawings/compass.svg compass.hgl --dpi 254 --output-dir compass
```

## Reuse a shape

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="20mm" height="10mm" viewBox="0 0 20 10">
  <style>.ticks { stroke: black; stroke-width: 0.35; fill: none }</style>
  <defs><path id="tick" d="M0 0 V4"/></defs>
  <g class="ticks" transform="translate(2 3)">
    <use href="#tick"/>
    <use href="#tick" x="6"/>
  </g>
</svg>
```

This plots two 4 mm lines at x = 2 and 8 mm. Definitions never draw directly.
Each `use` draws a copy at its position in document order. It may refer to a
supported shape, a group or another `use` anywhere in the same file. The
`href` attribute takes precedence over the older `xlink:href`.

The instance's `x` and `y` offsets apply before its own transform and the
transforms of its parents. Positive `width` and `height` do not scale these
targets. Use `transform="scale(...)"` for sizing. Zero dimensions suppress
an instance. Symbol and nested SVG viewports require separate clipping support.

## Dashed strokes

Use `stroke-dasharray="4 2"` for four local units of ink and two of space.
Set `stroke-dashoffset="1"` to begin one unit into that pattern. Both properties
inherit through groups. Odd lists repeat twice and all-zero lists give a solid
stroke. Conversion measures the pattern before transforming each subpath.
The root transform acts outside the viewBox mapping.

## How styles apply

- Presentation attributes provide the starting declarations. Embedded
  `style` rules use selector specificity and source order. Inline declarations
  win at the same importance level. An `!important` declaration takes priority
  over normal declarations.
- Instances inherit from the `use` element. Styles on the referenced elements
  still apply. A selector such as `.ticks > path` only matches inside a copy
  when the parent with class `ticks` is part of that copy.
- Paint accepts `inherit`, `initial` and `unset`. A `currentColor` stroke
  must resolve to an opaque color. The SVG preview uses the effective stroke
  width, caps and joins. HPGL uses [indexed pens](converting.md#pens-and-color).
- A child may reset `visibility: hidden` with `visibility: visible`.
  An ancestor with `display: none` or zero opacity suppresses the entire group.

Use static CSS for paint and visibility. Keep geometry and transforms in SVG
attributes. External references, CSS at-rules, custom properties, paint servers,
partial opacity and clipping are outside the profile. Missing targets, duplicate
IDs and cycles produce conversion errors. Traversal is limited to 128 levels
and 100,000 nodes visited through references per drawing.

## Independent check

The [reference test](../tests/test_reference.py) sends the original SVG straight
to librsvg and the converted plot to the HPGL rasterizer. At 254 DPI, both
images measured 800 × 800 pixels. Thresholding grayscale below 128 produced
the same ink bounds. Every ink pixel in either image was within one pixel
on each axis of ink in the other image. This allows for antialiasing and
plotter rounding. The [instance tests](../tests/test_use.py) also check
physical coordinates and pen lifts directly.
