# SVG and DXF exchange with HP-GL/2

## Verdict

**Feasible for the documented drawing subset.** The prototype
converts in both directions through a Python API and CLI, preserves physical
scale, approximates [curves with bounded error](curves.md) and produces paired raster previews.

SVG painting and HPGL device state have different semantics. Raw HPGL may omit
the page size. Lossless conversion of arbitrary documents remains out of scope.

The implementation was developed through failing tests followed by the minimum
working conversion, rendering, state, validation, and CLI changes. The specification
references were the repository's [SVG skill](../.agents/skills/svg/SKILL.md) and
[HP-GL/2 skill](../.agents/skills/hpgl2/SKILL.md), including their coordinate,
path, basic-shape, document structure, styling, initialization, pen movement,
scaling, windowing, painting, polygon and text references.
The [DXF skill](../.agents/skills/dxf/SKILL.md) guided the additional
[model-space exchange](dxf.md), including units, object coordinates and layers.

## Supported profile

| Area | Implemented | Explicitly deferred |
| --- | --- | --- |
| DXF | ASCII model-space geometry, curves, simple blocks, simple linetypes, pen layers, solid fills and previews | Binary files, paper-space layouts, annotations, patterned hatches, 3D geometry and direct SVG exchange |
| SVG geometry | `line`, `polyline`, `polygon`, `rect`, rounded corners, `circle`, `ellipse`, `path` with `M/L/H/V/Z/A/C/S/Q/T` and relative forms | Exact curve primitives in the output |
| Coordinates | Absolute lengths, physical dimensions, [sizing from a root `viewBox`](converting.md#svg-input), aspect-ratio meet/none, affine/group transforms | Percentage lengths, nested viewports, slice/clipping |
| Painting | Opaque solid and dashed strokes, compound fills and holes, presentation attributes, embedded and inline CSS, inheritance, visibility and `currentColor` | Gradients, partial transparency, percentage dash lengths, markers, masks, filters, CSS at-rules |
| Structure | Root SVG, groups, `defs`, local `use` of shapes, groups and other instances, descriptive metadata, legacy `baseProfile` | Symbol viewports, external references, raster images, scripts |
| SVG text | Left-to-right `text` and simple `tspan` runs, anchors, sizes and styles outlined in Roboto | Original font families, editable text, complex layout, text on a path |
| HPGL | `IN`, `DF`, `CO`, `SP`, `PA`, `PR`, `PU`, `PD`, `CI`, `AA`, `AR`, `AT`, `RT`, `BZ`, `BR` with case-insensitive commands, optional semicolons, sign separators and real input coordinates | Device setup such as `PS`, encoded polylines, PCL wrappers |
| HPGL labels | `LB` in ASCII and HP Roman-8 (such as Ø ± °), `DT`, `SI`, `SR`, `DI`, `DR`, `LO`, `CP`, `ES` and `SL` with fixed-cell Roboto outlines | Device fonts, other symbol sets, vertical text paths |
| Areas | `PM`, `FP`, `EP`, `EA`, `ER`, `RA`, `RR`, `EW`, `WG`, `FT1`–`FT4`, solid SVG fills and optional hatch output | Raster patterns, shading and custom anchors |
| Pens | `SP`, `NP`, `PC`, `PW`, `WU`, RGB and metric or relative widths | Physical pen replacement and device-specific palettes |
| Line types | `LT` fixed types 1–8 with residue, adaptive types −1 to −8, dots (`LT0`), user patterns (`UL`), relative or metric pattern lengths, dashed outlines and hatch lines and `LT99` restore | Line ends and joins (`LA`) |
| HPGL coordinates | `IP`, `IR`, all three `SC` types, `IW` centerline clipping, `RO` quarter turns and explicit page bounds | Device hard margins, PCL picture-frame setup, clipping the full pen footprint |
| Output | Deterministic absolute integer HPGL and SVG with physical pen widths, a miter limit of 5 and closed loops | Original XML hierarchy, command spelling, stroke appearance, unspecified margins |
| Previews | Independent geometry interpretation, PNG, shared physical frame, overlays and differences | Hardware-specific clipping, paper transport, actual pen mechanics |

Empty drawings and unpaired HPGL coordinates fail explicitly. Standalone input
begins with no selected pen. `IN` resets position, pen-up state and absolute mode
while preserving pen selection. It also resets the coordinate system.
`DF` restores absolute plotting and clears scaling and the window while
keeping the scaling points, orientation and pen state. Pen 0 is transparent.

## Measured results

On Apple Silicon macOS with CPython 3.13.9, all 485 non-preview tests and 92 preview
tests passed, including independent renders with GNU hp2xx 3.4.4 and librsvg 2.62.0. The built
wheel also worked outside the checkout in three clean environments with core
dependencies, the DXF extra and the preview extra respectively.

All 19 HPGL drawings exported to DXF and reopened without audit errors or
repairs. The [OpenSCAD check](dxf.md#validation) verified contour count
and dimensions independently. At 203 DPI, 0.196% of pixels in the
[plate comparison](../artifacts/dxf/plate.png) differed by more than 16
grayscale levels. At 72 DPI, no pixels exceeded that threshold in the
[bracket comparison](../artifacts/dxf/bracket.png).

The [1,000-point test](../tests/test_properties.py) sampled coordinates at
0.001 mm intervals. The largest observed error on either axis was **0.012 mm**.
Rounding to the nearest of 40 plotter units per millimeter gives a theoretical
limit of **0.0125 mm** per axis.

Both sample comparisons used a 60 × 40 mm page at 300 DPI (709 × 472 pixels).
The table counts pixels whose grayscale values differed by more than 16 on
a 0–255 scale.

| Before and after | Pixels above threshold | Share of page | Data |
| --- | ---: | ---: | --- |
| [SVG → HPGL](../artifacts/forward/side-by-side.png) | 498 | 0.149% | [Report](../artifacts/forward/report.json) |
| [HPGL → SVG](../artifacts/reverse/side-by-side.png) | 62 | 0.019% | [Report](../artifacts/reverse/report.json) |

Both comparisons show all five strokes and the gaps between them. The maximum
grayscale difference was 22 out of 255 in both comparisons. Antialiasing
affects edge pixels. These percentages describe one drawing and renderer
combination. No physical plotter was tested.

## Reuse decisions and observed limitations

| Candidate | Finding | Decision |
| --- | --- | --- |
| svgelements 1.9.6 | The default parser can ignore errors, approximate physical units and interpret unknown colors as black. Rotated rectangles can retain a pending transform. | Validate SVG features and normalize lengths first. Use the library's transformed segments for geometry and enable parsing errors. |
| cssselect2 0.10.1 and tinycss2 | The selector matcher orders rules by specificity and source order. The CSS parser exposes declaration priority. | Resolve the cascade before rendering. Start a fresh selector scope for each local instance. |
| vpype 1.15.0 | Reading the line fixture worked. Export with `device='generic'` required a configured plotter and paper combination. | Use a small deterministic writer for the six-command stream. |
| ezdxf 1.4.5 | Its interpreter ignores `IN`, `DF`, `IW` and `RO`. Circles bypass the page transform. | Supply the page mapping, transform circle vertices and clip preview segments with ezdxf's Cohen–Sutherland implementation. Join continuous strokes and rasterize with PyMuPDF. |
| PyMuPDF 1.28.2 | A page with either dimension below one point can reset both dimensions, affecting fitted horizontal and vertical lines. | Render on a page at least one point wide and high, then crop to the requested pixel grid without scaling. |
| CairoSVG 2.9.1 | This macOS installation needed help locating native Cairo. | Check Homebrew's default Apple Silicon library directory automatically. Keep CSS layout at 96 ppi and scale raster output separately. |
| GNU hp2xx 3.4.4 | The generated HPGL rendered at the expected physical scale. PBM includes pen padding and byte-aligned rows. Long filenames triggered a failure on macOS. | Run in true-size mode with short filenames in a temporary directory for the independent reference test. |

The HPGL converter and renderer share tokenization, coordinate configuration,
chord counts, three-point degeneracy handling, pens, polygons and label placement.
They interpret pen movement,
evaluate curves and clip line segments separately. Eight [hp2xx comparisons](scaling.md)
check the shared configuration logic. The SVG converter and renderer share validation, style resolution
and reference expansion, including text outlines. Then svgelements and CairoSVG interpret geometry
separately. To catch errors in those shared steps, the [compass test](svg-reuse.md)
compares a librsvg render of the untouched SVG with the generated HPGL.
The [ticket test](text.md#verification) separately checks text placement against librsvg.
Hand-derived coordinates and hp2xx supply additional checks. The [interoperability study](interoperability.md)
adds six original files produced by Cairo, Chiplotle3 and vpype.

## Reproduce the evidence

Follow the [setup instructions](../CONTRIBUTING.md)
before running the following commands from the repository root.

```sh
uv run --extra preview pytest
uv run x2cad to-hpgl tests/fixtures/drawings/line-art.svg -o tests/fixtures/drawings/line-art.hgl
uv run x2cad to-svg tests/fixtures/drawings/line-art.hgl -o tests/fixtures/drawings/roundtrip.svg --page-size-mm 60 40
uv run --extra preview x2cad compare tests/fixtures/drawings/line-art.svg tests/fixtures/drawings/line-art.hgl --output-dir artifacts/forward
uv run --extra preview x2cad compare tests/fixtures/drawings/line-art.hgl tests/fixtures/drawings/roundtrip.svg --page-size-mm 60 40 --output-dir artifacts/reverse
```

Tests verify geometry independently in each direction before testing round trips.
Hypothesis generates relative/absolute movement sequences, quantization cases,
and repeated round trips. The coordinate rounding bound is 0.0125 mm per
axis. The [curve tests](curves.md) separately measure approximation error.

The visual suite calibrates known physical lengths and orientation, checks DPI
and CSS pixels, and confirms that mirroring, translation, scale changes, omitted
segments, and stray connecting lines increase the difference signal. Raw pixel
equality is deliberately not an acceptance criterion. Changing renderer versions
may change antialiasing without changing geometric correctness.

## Effort and roadmap

All eight stages of the generic raw HP-GL/2 feasibility plan are complete.
Physical framing, library defaults and font substitution needed the most
cross-checking. The deferred features above require separate validation.

| Stage | Delivered | Example or evidence |
| --- | --- | --- |
| 1 | Bidirectional line conversion and raster comparisons | [Before and after](../artifacts/forward/side-by-side.png) |
| 2 | External exporter fixtures | [Interoperability results](interoperability.md) |
| 3 | Curves, circles and rounded corners | [Error bounds](curves.md) |
| 4 | Local SVG references and CSS | [Compass](svg-reuse.md) |
| 5 | HPGL scaling, windowing and rotation | [Lake and reference checks](scaling.md) |
| 6 | Indexed color and pen widths | [Pen comparison](../artifacts/pens.png) |
| 7 | Polygon fills, holes and optional hatching | [Record comparison](../artifacts/record.png) |
| 8 | SVG text and ASCII HPGL labels | [Font policy and ticket comparisons](text.md) |
