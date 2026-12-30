# Convert SVG and HP-GL/2

Drawings keep their physical size in both directions. For DXF, see the [DXF guide](dxf.md).
Run these commands from a checkout.

```sh
uv run x2cad to-hpgl tests/fixtures/drawings/line-art.svg -o drawing.hgl
uv run x2cad to-svg drawing.hgl -o drawing.svg
uv run x2cad to-svg drawing.hgl -o page.svg --page-size-mm 60 40
uv run x2cad to-svg tests/fixtures/drawings/alpine-lake.hgl -o lake.svg --page-size-mm 100 60
```

## SVG input

Set the root SVG `width` and `height` to specify the physical plot size.
Supported units are `px`, `mm`, `cm`, `in`, `pt`, `pc` and `q`. CSS pixels are
1/96 inch. HPGL uses 40 plotter units/mm.

With only a `viewBox`, the converter treats its width and height as CSS pixels.
For example, `viewBox="0 0 900 900"` gives a 238.125 mm square page. Set just
`width="100mm"` on that SVG to get a 100 mm square. The converter and preview
use the `viewBox` aspect ratio to infer the missing or `auto` dimension.
Without a `viewBox`, both dimensions are required.

Use opaque colors and set `fill="none"` for outlines only. SVG supports lines, polylines,
polygons, rectangles with or without rounded corners, circles, ellipses and
paths including `A`, `C`, `S`, `Q`, `T` and their relative forms. Groups and
affine transforms are supported. A local `<use href="#id">` can repeat a shape,
group or another instance. Embedded stylesheets and inline styles control
paint and visibility. See the [compass example](../tests/fixtures/drawings/compass.svg) and
[its plotted output](../artifacts/reuse/compass.png). Dashed strokes accept absolute dash lengths and offsets. Patterns restart on each subpath and follow its transform. Percentage dash lengths, `pathLength`,
symbol viewports, SVG clipping paths and external references remain unsupported.

## HPGL input

HPGL input accepts `IN`, `DF`, `SP`, `PA`, `PR`, `PU`, `PD`, comments (`CO`), circles (`CI`),
center and three-point arcs (`AA`, `AR`, `AT`, `RT`), cubic Béziers (`BZ`, `BR`) and
dashed line types (`LT`, `UL`). A parameterless `LT` switches to solid.
`LT99` can resume the saved pattern at the same physical position if no
intervening command has reset it.
The [scaling and windowing guide](scaling.md) covers scaling points
(`IP`, `IR`), user units (`SC`), clipping (`IW`) and page rotation (`RO`).
`DF` restores absolute plotting, turns off scaling and clears the window.
It preserves the scaling points, orientation, selected pen, position and
pen contact. Device-specific commands such as `PS` are unsupported.

## Accuracy

Both writers approximate curves with connected straight segments. SVG curves
and HPGL Béziers use a 0.02 mm tolerance after transforms. HPGL output rounds
vertices to integer coordinates, adding at most 0.0125 mm per axis. Incoming
HPGL circles and arcs follow their specified chord angle (5° by default).
See [curve accuracy and examples](curves.md) for the combined error bound.

## Page size

Without a page size, HPGL-to-SVG fits visible ink at its original physical scale.
Bounds include the filled areas and half the width of each stroke on either
side of its centerline. Supply `--page-size-mm` to keep margins and clip
to the page. A nonzero rotation, percentage scaling points or a scale that relies
on the default page corners requires a page size. Use the same dimensions for
conversion and preview. Reconstructed SVG strokes default to 0.35 mm with a miter limit of 5.
HPGL joins the ends of a stroke that returns to its starting point. This can
change how an open SVG path looks at that point. Original caps and joins,
document structure and blank page dimensions are not round-tripped.

## Pens and color

The [pen example](../tests/fixtures/drawings/pens.svg) uses three opaque RGB colors and four
widths. [Compare the two renders](../artifacts/pens.png). The writer reserves
pen 1 for black and assigns other colors from 2 in first-use order. It sends
`NP` to size the palette, `PC` for RGB, `SP` to select and `PW` for widths in mm.
Color plots require a palette-capable interpreter. A physical plotter needs
matching pens installed. Black 0.35 mm artwork keeps the short single-pen stream.

On input, pen 0 stays transparent. Unspecified pens 1–7 default to black,
red, green, yellow, blue, magenta and cyan. Higher numbers through 255 default
to black. SVG paths retain nondefault pen IDs in `data-hpgl-pen`.
`WU1` makes widths percentages of the P1–P2 diagonal and requires both points
or a page size. `WU0` restores metric widths. We approximate a device hairline
(`PW0`) with one plotter unit. For nonuniform SVG transforms we use the
area-equivalent width, multiplying by the square root of the absolute determinant.

## Solid fills and hatching

The [record example](../tests/fixtures/drawings/record.svg) combines compound fills, holes and
strokes. [Compare the result](../artifacts/record.png). Closed and open subpaths
in a shape share its SVG `fill-rule`. The converter closes each boundary for
filling, then plots the original strokes separately in document order.

```sh
uv run x2cad to-hpgl tests/fixtures/drawings/record.svg -o solid.hgl
uv run x2cad to-hpgl tests/fixtures/drawings/record.svg -o hatched.hgl --hatch-spacing-mm 0.3
```

By default, filled shapes use native polygon mode (`PM0`, `PM1`, `PM2`) with
`FP0` for even-odd or `FP1` for nonzero winding. For a pen plotter, pass
`hatch_spacing_mm=0.3` in Python or the CLI flag above to replace solid fills
with parallel 0.35 mm pen strokes. Spacing must be at least one plotter unit
(0.025 mm). Gaps smaller than a pen width can close. Features narrower than
the spacing can fall between lines. Overlapping ink depends on the physical pens.

HPGL import supports polygon outlines (`EP`), rectangles (`EA`, `ER`, `RA`,
`RR`), wedges (`EW`, `WG`) and solid, hatched and cross-hatched fills
(`FT1`–`FT4`). Hatch spacing defaults to 1% of the scaling diagonal.
Both conversion and preview use Clipper for area intersections. The output
stores hatch marks as strokes. Gradients, transparency and raster patterns
remain outside the supported profile.

## Python

```python
from pathlib import Path
from x2cad import compare_files, hpgl_to_svg, render_hpgl, svg_to_hpgl

source = Path("tests/fixtures/drawings/line-art.svg")
hpgl = svg_to_hpgl(source.read_text(encoding="utf-8"))
Path("drawing.hgl").write_bytes(hpgl)
reconstructed = hpgl_to_svg(hpgl, page_size_mm=(60, 40))

# With the preview extra installed
png = render_hpgl(hpgl, dpi=300, page_size_mm=(60, 40))
report = compare_files(source, "drawing.hgl", output_dir="comparison")
```

`render_svg(svg_text, *, dpi=300, page_size_mm=None)` also returns PNG bytes.
Importing the package and converting between SVG and HPGL work without extras.
The [DXF API](dxf.md#python) loads its dependencies on demand.

Invalid inputs raise `ConversionError`. Unsupported features raise its subclass
`UnsupportedFeatureError`. Renderer/dependency failures raise `PreviewError`,
also a `ConversionError`. Filesystem failures raise `OSError`.
The CLI exits with 1 for conversion or I/O errors and 2 for argument errors.
Each file is replaced atomically. Failed conversions preserve an existing
destination. A write failure during comparison can leave a subset of the six files.
