# DXF ↔ HP-GL/2

Use the `dxf` extra for 2D conversion and the `preview` extra for conversion
with PNG previews. From a checkout, use `uv run --extra dxf` as shown below
or install with `pip install '.[dxf]'`. The base package can still convert
SVG and HPGL without either extra. DXF exchanges go through HPGL.

## Plot a DXF drawing

The [mounting plate](../tests/fixtures/drawings/plate.dxf) is a 100 × 60 mm OpenSCAD export.
Its origin is the center of the large hole. The file omits the DXF header,
so specify its units.

```sh
uv run --extra dxf x2cad to-hpgl tests/fixtures/drawings/plate.dxf --dxf-units mm -o plate.hgl
uv run --extra preview x2cad render tests/fixtures/drawings/plate.dxf --dxf-units mm --grid-mm 10 -o grid.png
uv run --extra preview x2cad compare tests/fixtures/drawings/plate.dxf plate.hgl --dxf-units mm --dpi 203 --output-dir plate-check
```

![OpenSCAD plate compared with the HPGL plot](../artifacts/dxf/plate.png)

- The converter reads `$INSUNITS` from the original header. Supply
  `--dxf-units mm`, `cm`, `m`, `in` or `ft` to override it. Unknown or absent
  units require an explicit choice. This also applies to render and compare.
  [`to-img`](images.md) needs no units unless you set a page size, a scale or a DPI.
- Coordinates retain the CAD origin and signs. Without a page, previews fit
  visible ink. Both comparison images use the first drawing's frame, so
  moving a part shows up in the differences. The report records
  `dxf_mm_per_unit` alongside the frame and ink bounds.
- `--page-size-mm WIDTH HEIGHT` clips to a page starting at (0, 0). A page
  would cut away the negative coordinates of this example. For a plotter
  that needs positive coordinates, move the drawing in CAD before export.
- DXF curves use a 0.02 mm flattening target in physical space. HPGL uses
  40 integer units per mm, adding up to 0.0125 mm rounding per axis.
  Simple linetypes become individual strokes using the drawing and entity scales.
  For solid areas, `--hatch-spacing-mm 0.3` replaces fills with pen strokes.

### Input profile

Read ASCII DXF R12 through R2018. Only visible, plottable model-space entities
parallel to the XY plane participate. Freeze or hide unwanted layers in CAD.
Unsupported visible entities raise an error with the entity type and layer.

| Input | Treatment |
| --- | --- |
| `LINE`, `LWPOLYLINE`, 2D `POLYLINE` | Open and closed strokes, including clockwise and counterclockwise bulges |
| `CIRCLE`, `ARC`, `ELLIPSE`, `SPLINE` | Sampled after block placement with scale taken into account |
| `INSERT` | One local block level with translation, rotation and positive uniform XY scale |
| `HATCH`, `SOLID`, `TRACE` | Solid areas including holes, polygonal boundaries and circular arcs |
| Layer and object attributes | Inherited layer and block properties, indexed colors, true color and physical lineweights. ACI 7 prints black on white |

Excluded features include native DXF text and dimensions, geometric polyline
widths, complex linetypes with text or shapes, patterned hatches, gradients, transparency, nested
blocks, arrays, external references, 3D geometry, paper-space layouts, binary
DXF, DWG and AutoLISP. Flatten or explode unsupported content in CAD first.

## Annotate real-world drawings

[annotate_dxf.py](../tools/annotate_dxf.py) converts DXF files that `to-hpgl` rejects into
HP-GL/2 with `CO` sections that name each part, so the
[sections commands](../skills/x2cad-dsl/SKILL.md#fix-one-part-at-a-time) can work on them.

```sh
uv run --extra preview python -I tools/annotate_dxf.py drawings/ --write-settings out/settings.toml
uv run --extra preview python -I tools/annotate_dxf.py drawings/ --settings out/settings.toml
```

- The tool first reduces each drawing to the input profile above. It explodes blocks and
  dimensions, leaves out text, points, leaders and pattern hatches, and flattens linetypes,
  widths and 3D data.
- Sections come from layers. A generic layer such as `0` splits off its center and hidden lines
  by linetype, and its symbol blocks by name. In a drawing of mechanical parts, generic layers
  split by shape into part outlines, round holes, cutouts and open lines.
- Descriptions come from the layer's own description, a glossary of layer names or the linetype.
  They quote block names and text labels, for example `Block CC_PUMP (layer 0)` or
  `Walls (layer Walls): 26 lwpolylines. Labels: KITCHEN`.
- Each drawing gets a folder of its own, `out/<stem>/`. It holds the plain and annotated
  HP-GL/2, both as SVG and PNG, a review sheet with each section in its own colour, and a hints
  file. The hints list layers, linetypes, blocks, labels, units and warnings.
  `out/summary.md` lists every drawing.
- Check every review sheet, then correct the settings file that `--write-settings` started and
  run again. It sets the units, the kind (`part` or `plan`), how a layer splits, and the
  description of any section by its id.
- Units come from the header, else millimeters. Warnings flag drawings without units, and
  drawings in meters whose size is a paper sheet in millimeters.

Use `-I` because DXF files are untrusted input.

## Export a plot to CAD

```sh
uv run --extra dxf x2cad to-dxf tests/fixtures/drawings/cad-bracket.hgl -o bracket.dxf
uv run --extra preview x2cad compare tests/fixtures/drawings/cad-bracket.hgl bracket.dxf --page-size-mm 420 297 --dpi 72 --output-dir bracket-check
```

![HPGL bearing bracket and corresponding DXF drawing](../artifacts/dxf/bracket.png)

By default, the DXF has the size of the sheet and a layer per pen. Two options suit CAD better:

```sh
uv run --extra dxf x2cad to-dxf tests/fixtures/drawings/house.hgl -o house.dxf --scale 1:50 --layers sections
```

- `--scale 1:50` divides the coordinates by the scale of the drawing, so that what it shows has
  its real size. Lineweights stay those of the sheet. If the sheet has views at several scales,
  only those at this one get their real size.
- `--layers sections` gives a layer to each section that a `CO` comment starts, named after its
  id. Reimporting such a file keeps the colors and widths, but not the pen numbers.

The writer creates ASCII DXF R2010 (`AC1024`) in millimeters. The initial
view frames the plot. A supplied page sets the view and provides the
physical bounds for HPGL clipping, scaling and rotation.

| Plotted feature | DXF output |
| --- | --- |
| Stroke | Editable `LINE` or `LWPOLYLINE` with closure preserved |
| Arc or Bézier | Connected segments following the HPGL chord angle or Bézier tolerance |
| Dashes | Individual drawn segments |
| Solid areas and dots | Solid `HATCH` regions with holes, or circular boundaries for dots |
| Labels and annotations | Outlined glyphs and plotted linework. Keep the source for editable wording or dimensions |
| Pen | Layer such as `PEN_005`, unless layers are by section, with true color stored per entity so pen changes survive |

DXF supports a fixed set of lineweights. The writer uses the nearest positive
standard value and reports approximations in a warning. A layer named
`PEN_001` through `PEN_255` reserves its pen number on reimport.

## Python

```python
from pathlib import Path
from x2cad import compare_files, dxf_to_hpgl, hpgl_to_dxf, render_dxf

source = Path("tests/fixtures/drawings/plate.dxf")
data = source.read_bytes()
plot = dxf_to_hpgl(data, dxf_units="mm")
Path("plate.hgl").write_bytes(plot)
Path("roundtrip.dxf").write_bytes(hpgl_to_dxf(plot))
Path("real-size.dxf").write_bytes(hpgl_to_dxf(plot, scale=1 / 50))

# Requires the preview extra
Path("plate.png").write_bytes(render_dxf(data, dxf_units="mm", dpi=203))
report = compare_files(source, "plate.hgl", output_dir="check", dxf_units="mm")
```

Both converters accept `page_size_mm=(width, height)`. The forward converter
also accepts `hatch_spacing_mm`. `render_dxf` supports `grid_mm` and
`page_size_mm`. File contents and PNG results are bytes.

## Validation

The [conversion tests](../tests/test_dxf.py) audit every bundled HPGL example
after DXF export, then reimport it. They also check coordinates, units, pen
mapping, transformations, filled regions and invalid inputs. The
[preview tests](../tests/test_dxf_preview.py) exercise a separate geometry
path through the ezdxf drawing frontend. Conversion and preview share DXF
loading, visibility, styling and block expansion. PyMuPDF draws both previews.

### Check every HPGL test drawing

The [round-trip tests](../tests/test_dxf_roundtrip.py) find `.hgl` files
recursively under [tests/fixtures/drawings](../tests/fixtures/drawings). To keep the images and converted files from a
run, give pytest a fresh output directory. Pytest clears its base directory
at startup.

```sh
results=$(mktemp -d)
uv run --extra preview pytest -q tests/test_dxf_roundtrip.py --basetemp="$results"
echo "$results"
```

Each case saves the DXF, the returned HPGL, three 254 DPI renders, two
difference images and a JSON report. Both comparisons use the original
plot's origin and scale. The lake scene needs a 100 × 60 mm page for rotation.
The other cases use the original ink bounds with a 2 mm margin.

- Line strokes must keep their order, vertex counts, pen numbers and RGB
  colors. Each coordinate can move by half a plotter unit (0.0125 mm).
  The arrow in `labels.hgl` uses a 0.85 mm pen, which rounds to 0.80 mm in DXF.
- Ink bounds must agree within 0.02 mm on each edge. The raster checks
  include dots, fills and lettering. At each pixel the test takes the
  largest absolute RGB channel change. It must stay below 128 out of 255.
  The sum of those changes must stay below 2% of the original ink, measured
  by the same method against white.
- `fraction_over_16` reports the fraction of all pixels with a channel
  change above 16. This helps locate cases worth inspecting. These limits
  apply to the software previews. Physical plotter accuracy needs separate
  testing.

### Reopen an external CAD drawing

OpenSCAD 2021.01 produced the [plate fixture](../tests/fixtures/drawings/plate.dxf) from
[its source](../tests/fixtures/drawings/plate.scad). Reopening the round trip in OpenSCAD
preserved all 14 contours and the original bounds from (−50, −30) to (50, 30)
mm. OpenSCAD also reopened a separate three-polyline export with all three
contours intact. These checks cover closed outlines. They do not measure
how other CAD tools display colors, lineweights or hatches.

With `openscad` on the path, reproduce the plate check from the checkout.

```sh
openscad -o source.dxf tests/fixtures/drawings/plate.scad
uv run --extra dxf x2cad to-hpgl source.dxf --dxf-units mm -o plate.hgl
uv run --extra dxf x2cad to-dxf plate.hgl -o roundtrip.dxf
echo 'import("roundtrip.dxf");' > reopen.scad
openscad -o reopened.dxf reopen.scad
```
