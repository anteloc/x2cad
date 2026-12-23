# x2cad

Convert SVG and [DXF drawings](docs/dxf.md) to and from raw HP-GL/2 at their
original physical scale. Optional PNG previews let you inspect all three
formats and compare the drawing before and after conversion.

The converter supports curves, [repeated SVG elements styled with CSS](docs/svg-reuse.md),
[colored pens](#pens-and-color), [filled shapes and hatching](#solid-fills-and-hatching)
and [outlined text](docs/text.md).
You can also [draw HP-GL/2 with Python](#draw-with-python), a loop built for agents,
[design LEGO builds](#lego-schematics) as plans and sections,
and [sculpt organic shapes](#sculpt-organic-shapes) for artistic drawings.
See the [feature matrix and measured results](docs/feasibility.md) and
[tested exports from Cairo, Chiplotle3 and vpype](docs/interoperability.md).

![A 90 × 60 mm camera rendered from the original SVG and converted HPGL](artifacts/curves/forward.png)

Inspect the [native HPGL camera converted to SVG](artifacts/curves/reverse.png)
or the [scaled and clipped lake scene](artifacts/scaling/alpine-lake.png).
The [straight-line example](artifacts/forward/side-by-side.png) includes an
[overlay](artifacts/forward/overlay.png) and [pixel differences](artifacts/forward/difference.png).

## Install

You need Python 3.13 or later with [uv](https://docs.astral.sh/uv/), and Node.js 22.20 or
later for the skills. Run these in your project:

1. Add the Python package, with the extras you need from the table below:

   ```sh
   uv add "x2cad[preview] @ git+https://github.com/anteloc/x2cad"
   uv run x2cad --help
   ```

2. Add the [skills](skills), which teach your AI agents to draw with x2cad, and to inspect
   and fix what they draw:

   ```sh
   npx skills add anteloc/x2cad --skill 'x2cad-*'
   ```

| To | Extra | Skill |
| --- | --- | --- |
| [Draw with Python](#draw-with-python) | | [x2cad-dsl](skills/x2cad-dsl/SKILL.md) |
| Make [engineering drawings](#engineering-drawings) | `cad`, only for views of 3D models | [x2cad-drafting](skills/x2cad-drafting/SKILL.md) |
| Design [LEGO builds](#lego-schematics) | `bricks` | [x2cad-bricks](skills/x2cad-bricks/SKILL.md) |
| [Sculpt organic shapes](#sculpt-organic-shapes) | `sculpt` | [x2cad-sculpt](skills/x2cad-sculpt/SKILL.md) |
| Convert to [PNG images](#png-images) | `preview` | |
| [Preview and compare](#render-and-compare) as PNG | `preview` | |
| Convert [DXF files](#dxf-exchange) | `dxf`, which `preview` includes | |

Converting SVG needs no extras. Combine extras with commas, as in `x2cad[preview,bricks]`.
With the skills installed, ask your agent for a drawing as usual:

> Draw the floor plan of a small LEGO garage, with dimensions and a parts list.

To use the `x2cad` command outside a project, install it as a tool:

```sh
uv tool install "x2cad[preview] @ git+https://github.com/anteloc/x2cad"
```

The commands in the rest of this README use files from this repository, so run them from a
[checkout](#development-and-validation).

## Convert

```sh
uv run x2cad to-hpgl tests/fixtures/drawings/line-art.svg -o drawing.hgl
uv run x2cad to-svg drawing.hgl -o drawing.svg
uv run x2cad to-svg drawing.hgl -o page.svg --page-size-mm 60 40
uv run x2cad to-svg tests/fixtures/drawings/alpine-lake.hgl -o lake.svg --page-size-mm 100 60
```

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
paint and visibility. See the [compass example](tests/fixtures/drawings/compass.svg) and
[its plotted output](artifacts/reuse/compass.png). Dashed strokes,
symbol viewports, SVG clipping paths and external references remain unsupported.

HPGL input accepts `IN`, `DF`, `SP`, `PA`, `PR`, `PU`, `PD`, comments (`CO`), circles (`CI`),
center and three-point arcs (`AA`, `AR`, `AT`, `RT`), cubic Béziers (`BZ`, `BR`) and
dashed line types (`LT`, `UL`).
The [scaling and windowing guide](docs/scaling.md) covers scaling points
(`IP`, `IR`), user units (`SC`), clipping (`IW`) and page rotation (`RO`).
`DF` restores absolute plotting, turns off scaling and clears the window.
It preserves the scaling points, orientation, selected pen, position and
pen contact. Device-specific commands such as `PS` are unsupported.
Both writers approximate curves with connected straight segments. SVG curves
and HPGL Béziers use a 0.02 mm tolerance after transforms. HPGL output rounds
vertices to integer coordinates, adding at most 0.0125 mm per axis. Incoming
HPGL circles and arcs follow their specified chord angle (5° by default).
See [curve accuracy and examples](docs/curves.md) for the combined error bound.

Without a page size, HPGL-to-SVG fits visible ink at its original physical scale.
Bounds include the filled areas and half the width of each stroke on either
side of its centerline. Supply `--page-size-mm` to keep margins and clip
to the page. A nonzero rotation, percentage scaling points or a scale that relies
on the default page corners requires a page size. Use the same dimensions for
conversion and preview. Reconstructed SVG strokes default to 0.35 mm with a miter limit of 5.
HPGL joins the ends of a stroke that returns to its starting point. This can
change how an open SVG path looks at that point. Original caps and joins,
document structure and blank page dimensions are not round-tripped.

## DXF exchange

Install the `dxf` extra for 2D model-space conversion. The `preview` extra
also includes the DXF dependencies. These commands use the OpenSCAD plate
and HPGL bearing bracket included in the repository.

```sh
uv run --extra dxf x2cad to-hpgl tests/fixtures/drawings/plate.dxf --dxf-units mm -o plate.hgl
uv run --extra dxf x2cad to-dxf tests/fixtures/drawings/cad-bracket.hgl -o bracket.dxf
uv run --extra preview x2cad compare tests/fixtures/drawings/plate.dxf plate.hgl --dxf-units mm --output-dir plate-check
```

DXF input keeps its CAD origin, including negative coordinates. Supply
`--dxf-units` when the drawing has no units. DXF output uses millimeters,
editable lines and polylines, solid hatches and one layer per pen.
Curves become segments and labels become outlines.

See the [DXF guide](docs/dxf.md) for units, supported entities, Python usage
and verification. Inspect the [plate](artifacts/dxf/plate.png) and
[bearing bracket](artifacts/dxf/bracket.png) comparisons.

## PNG images

`to-img` converts SVG, DXF or HPGL to a PNG image. The longer side has 3000 pixels
unless you set a size or a scale, so a small icon and the plan of a building both
give a readable image. It needs the `preview` extra, and SVG input also needs
[Cairo](#render-and-compare).

```sh
uv run --extra preview x2cad to-img tests/fixtures/drawings/compass.svg -o compass.png
uv run --extra preview x2cad to-img tests/fixtures/drawings/plate.dxf -o plate.png --width-px 1200
uv run --extra preview x2cad to-img tests/fixtures/drawings/plate.dxf -o print.png --dxf-units mm --scale 1:2 --dpi 300
```

See the [image guide](docs/images.md) for exact sizes, page margins, line widths and
the Python functions.

## Pens and color

The [pen example](tests/fixtures/drawings/pens.svg) uses three opaque RGB colors and four
widths. [Compare the two renders](artifacts/pens.png). The writer reserves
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

The [record example](tests/fixtures/drawings/record.svg) combines compound fills, holes and
strokes. [Compare the result](artifacts/record.png). Closed and open subpaths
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

## Text and labels

The converter turns SVG `<text>` and simple `<tspan>` elements into plotted
outlines. In the other direction, it turns ASCII HPGL `LB` labels into filled
SVG paths. Both use the packaged Roboto fonts regardless of the requested
family or device font. Keep the original file to edit the wording.

Try the [ticket in SVG](tests/fixtures/drawings/ticket.svg) or [HPGL](tests/fixtures/drawings/labels.hgl).
The [text guide](docs/text.md) shows both comparisons and explains sizing,
anchoring, rotation and font substitution.

## Draw with Python

A drawing script builds a `Plot` in millimeters, with the origin at the bottom
left and Y up. Each call emits native HP-GL/2, so the output reads like assembly
for the script. For example, `plot.circle((50, 30), 10)` becomes `PU2000,1200;CI400;`.
`plot.comment("Red hatched roof")` writes `CO "Red hatched roof";` on its own line
to label the section that follows. `plot.line_type("center")` switches later lines
to ISO 128-2 dash patterns with native `LT`, and `plot.spline(points)` draws a smooth
curve through points as native Béziers.

```python
from x2cad import Plot

plot = Plot(120, 80)
plot.comment("Red hatched roof")
plot.pen(2, color="firebrick")
plot.fill_style("hatch", spacing=1.2, angle=30)
plot.polygon([(16, 45), (40, 62), (64, 45)], fill=True)
plot.comment("Centered caption")
plot.pen(1)
plot.text((60, 6), "HOME SWEET HOME", size=5, anchor="center")
```

`draw` runs the script and writes the HPGL, a PNG preview and a preview over
a labeled millimeter grid. It also prints the ink bounds and warns about ink
outside the page. It also checks the drawing as a reviewer would. Text crossed
by lines, overlapping text, crossing leaders or dimension lines, and text under
1.8 mm are each reported with the sections involved and a position. Script
errors print a normal traceback. Previews need the preview extra but not Cairo.

```sh
mkdir -p out/house
uv run --extra preview x2cad draw tests/fixtures/drawings/house.py -o out/house/house.hgl
```

![The house drawing over its millimeter grid](artifacts/house-grid.png)

An agent can view the images, correct the script and run it again. The
[x2cad-dsl skill](skills/x2cad-dsl/SKILL.md) documents the loop and every
method for agents. [The house test drawing](tests/fixtures/drawings/house.py) uses all of them.

### Work on sections

Each comment starts a section that runs to the next comment. A section's id is
`{#id}` at the end of the comment, set with `plot.comment("Front lamps", id="fe-lamps")`.
Without one, the id is a slug of the comment, `front-lamps`. Ids stay the same
when sections move or their commands change. The `sections` commands work on
one or more sections of any HPGL file. `-s` selects by id, by index or by part
of a title:

```sh
uv run x2cad sections list tests/fixtures/drawings/house.hgl              # ids, pens and ink bounds
uv run x2cad sections show tests/fixtures/drawings/house.hgl -s red-hatched-roof
uv run --extra preview x2cad sections render tests/fixtures/drawings/house.hgl -s roof -o roof.png
uv run x2cad sections extract tests/fixtures/drawings/house.hgl -s red-hatched-roof -o part.hgl
uv run x2cad sections replace tests/fixtures/drawings/house.hgl part.hgl -o fixed.hgl
uv run x2cad sections diff tests/fixtures/drawings/house.hgl fixed.hgl
```

`render` draws the selection over the faded page, or alone with `--isolate`.
`extract` keeps the pen and fill state the selection needs, and reduces every
other section to a stub that draws nothing. `replace` puts back only the
sections that were edited, matched by id. When `draw` overwrites a file, it
lists the sections that changed, were added, removed or moved, or now draw
differently because of state another section sets. `stamp` writes implicit
ids into a file's comments.

## Engineering drawings

The drafting module adds ISO drawing conventions to a `Plot`: sheet frames with
grid zones, title blocks, parts lists, views at a scale, dimensions in model
millimeters, center lines, section planes, details, balloons and simplified
springs, threads and bearings. Labels can use the Roman-8 symbols Ø ± °.

```python
from x2cad import Plot
from x2cad import drafting as d

plot = Plot(420, 297)
d.pens(plot, 0.5)
sheet = d.sheet(plot)
front = d.View(plot, (50, 215), scale=1)
front.chain([(0, -8), (28, -15), (70, -20)], -33)
front.linear((34, -15), (34, 15), 0, axis="y", text="Ø{} k6", at=0.72)
```

![A shaft assembly drawing with a section, a detail, a parts list and a title block](artifacts/drafting.png)

[The shaft assembly](tests/fixtures/drawings/drafting.py) uses most of the module. The
[x2cad-drafting skill](skills/x2cad-drafting/SKILL.md) documents the API
and drafting practice for agents.

### Views from 3D models

With the `cad` extra, `x2cad.cad` draws a [build123d](https://build123d.readthedocs.io)
solid model on a drafting view. The views are exact projections with hidden lines from the
OpenCascade kernel, and sections hatch each part's cut faces. Dimensions take
model points through `cad.project`, so every view and value agrees with the model.

```python
from build123d import Box, Cylinder
from x2cad import cad

part = Box(120, 80, 12) - Cylinder(5, 20)
cad.view(front, part, "front")  # Visible edges thick, hidden edges dashed
cad.section(side, [part], "left", 0)  # Cut at X = 0 and hatched
front.linear(cad.project((-60, 0, 0)), cad.project((60, 0, 0)), -12, axis="x")
```

```sh
mkdir -p out/cad-bracket
uv run --extra preview --extra cad x2cad draw tests/fixtures/drawings/cad-bracket.py -o out/cad-bracket/cad-bracket.hgl
```

![A bearing bracket in front, top, section and isometric views from one 3D model](artifacts/cad-bracket.png)

## LEGO schematics

With the `bricks` extra, `x2cad.bricks` draws LEGO builds as schematics, for people
who build them with physical bricks or for agents that need a 2D draft first. It
places real [LDraw](https://www.ldraw.org) parts and `.ldr` or `.mpd` models once, then
draws floor plans, facades, sections, layers and parts lists from that one design. The
build is in LDU, LDraw's unit (a stud is 20 wide and a brick 24 high), and views are
drawn to scale. Dimensions and grids can also count studs, bricks and plates.

```python
from x2cad import bricks as b

wall = [b.part("3001", (x, -24, 0), "red") for x in (40, 120, 200)]
wall += [b.part("3001", (x, -48, 0), "white") for x in (80, 160)]
front = b.View(plot, (30, 160), 1 / 2, look="front")
front.stud_grid(wall)
front.draw(wall, fill=True)
front.linear((0, -48), (240, -48), 8, axis="x")  # Writes 240
front.linear((0, -48), (240, -48), 14, axis="x", text="{studs} STUDS")  # Writes 12 STUDS
b.parts_list(plot, (250, 280), wall)
```

![A LEGO townhouse with facade, side, floor plan, courses, isometric view and parts list](examples/brick-townhouse/brick-townhouse.png)

```sh
uv run --extra preview --extra bricks x2cad draw examples/brick-townhouse/brick-townhouse.py -o out/brick-townhouse/brick-townhouse.hgl
uv run --extra bricks x2cad parts technic beam 5
```

It needs the LDraw parts library. If you have BrickLink Studio, it uses Studio's. If not,
download [complete.zip](https://library.ldraw.org/library/updates/complete.zip) and unzip
it in your home folder, or set `LDRAWDIR` to the folder that holds `parts/` and `p/`.

See the [townhouse](examples/brick-townhouse/brick-townhouse.py) and
[piston engine](examples/piston-engine/piston-engine.py) examples. The
[x2cad-bricks skill](skills/x2cad-bricks/SKILL.md) documents the API and LEGO
design practice for agents.

Parts are read with [ldraw2svg](https://github.com/anteloc/ldraw2svg), included under
its [MIT license](src/x2cad/_vendor/ldraw2svg.LICENSE). The example drawings show parts from
the LDraw Parts Library, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
LEGO® is a trademark of the LEGO Group, which does not sponsor, authorize or endorse
this project.

## Sculpt organic shapes

The sculpt DSL handles irregular, artistic forms. Shapes are signed distance
fields built from strokes through joint points and from blobs. Smooth unions
blend them like clay, and `pull` and `wobble` warp them. `outline`, `hatch` and
`contours` ink them on an ordinary `Plot`. Install it with the `sculpt` extra.

```python
from x2cad import Plot
from x2cad import sculpt as s

plot = Plot(120, 160)
finger = s.stroke([(45, 86), (42, 100), (40.5, 110), (39.5, 118)], [10, 9, 8.2, 7.6])
hand = s.smooth_union(s.box((60, 66), (46, 50), round=16), finger, k=3.5)
s.outline(plot, hand)
s.hatch(plot, hand, 1.2, 35)
```

The [x2cad-sculpt skill](skills/x2cad-sculpt/SKILL.md) documents the
method for agents.

## Render and compare

Install CairoSVG's native Cairo library with `brew install cairo` on macOS or
`sudo apt-get install libcairo2` on Debian or Ubuntu. For other platforms,
see the [CairoSVG instructions](https://cairosvg.org/documentation/).
The other preview dependencies come with the `preview` extra.

The renderer checks the default Homebrew library directory on Apple Silicon.
If macOS still cannot find Cairo, set the search path in your shell.

```sh
export DYLD_FALLBACK_LIBRARY_PATH="$(brew --prefix)/lib${DYLD_FALLBACK_LIBRARY_PATH:+:$DYLD_FALLBACK_LIBRARY_PATH}"
```

Use `render` for one PNG or `compare` to pair HPGL with SVG or DXF.
Put the original file first.

```sh
uv run --extra preview x2cad render tests/fixtures/drawings/line-art.svg -o before.png
uv run --extra preview x2cad render tests/fixtures/drawings/line-art.hgl -o after.png --page-size-mm 60 40
uv run --extra preview x2cad compare tests/fixtures/drawings/line-art.svg tests/fixtures/drawings/line-art.hgl --output-dir comparison
uv run --extra preview x2cad compare tests/fixtures/drawings/line-art.hgl tests/fixtures/drawings/roundtrip.svg --page-size-mm 60 40 --output-dir reverse-comparison
```

Previews default to 300 DPI. Use `--dpi` to change resolution and `--grid-mm 10`
to draw a labeled millimeter grid under the drawing. The HPGL and DXF previews
use separate ezdxf interpreters and draw with PyMuPDF. CairoSVG renders the SVG.
All three use a white background.

`compare` writes six files to the output directory.

| File | Purpose |
| --- | --- |
| `before.png`, `after.png` | Rendered input and output on the same physical frame |
| `side-by-side.png` | Labeled comparison |
| `overlay.png` | Before-only ink is magenta, after-only ink is cyan, overlap is blue |
| `difference.png` | Absolute pixel differences. Black means identical pixels. |
| `report.json` | Physical frame, source bounds, pixel size, versions, and difference fraction |

The source determines the comparison frame unless `--page-size-mm` is supplied.
For HPGL sources with a self-contained scale and no page size, the visible
drawing bounds define the expected fit-to-drawing translation. An explicit
page is anchored at the lower left. Its dimensions also determine the default
scaling points and rotation offsets for HPGL.

Use pixel differences to locate changes. Stroke appearance and antialiasing can
differ between renderers even when coordinates match. Tests check coordinates
separately. For pages above 64 million pixels, lower the DPI.

## Python API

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
The [DXF API](docs/dxf.md#python) loads its dependencies on demand.

Invalid inputs raise `ConversionError`. Unsupported features raise its subclass
`UnsupportedFeatureError`. Renderer/dependency failures raise `PreviewError`,
also a `ConversionError`. Filesystem failures raise `OSError`.
The CLI exits with 1 for conversion or I/O errors and 2 for argument errors.
Each file is replaced atomically. Failed conversions preserve an existing
destination. A write failure during comparison can leave a subset of the six files.

## Development and validation

```sh
git clone https://github.com/anteloc/x2cad.git
cd x2cad
uv sync --extra dxf --extra sculpt --extra cad --extra bricks
uv run --no-sync pytest -m 'not preview'
uv run ruff check src tests tools
uv run ruff format --check src tests tools
uv build

uv sync --extra preview
mkdir -p artifacts
uv run --extra preview pytest -m preview --basetemp=artifacts/pytest
```

The preview suite requires Cairo and generates diagnostic images. The
independent reference tests use GNU `hp2xx` and librsvg's `rsvg-convert`.
Place both on `PATH` or set `HP2XX` for a custom hp2xx location. On Debian
or Ubuntu, install them with the following command.

```sh
sudo apt-get install hp2xx librsvg2-bin
```

The bricks tests bring their own small parts library. Those that compare real parts with
ldraw2svg skip if the LDraw library is not installed, as in CI.

Each reference test skips locally if its executable is absent. CI installs
and requires both. The macOS verification used GNU hp2xx 3.4.4 and librsvg 2.62.0.

The preview CI job saves the images and reports as `drawing-comparisons`.
The separate core job checks installation without preview dependencies.
Tests use independently calculated coordinates, property-based cases, external
exports, direct renderer calibration, deliberate visual defects, CLI subprocesses
and a clean wheel installation.
