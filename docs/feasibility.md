# SVG ↔ HP-GL/2 feasibility findings

## Verdict

**Feasible for the documented monochrome straight-line subset.** The prototype
converts in both directions through a Python API and CLI, preserves physical
coordinates within plotter quantization, and produces paired raster previews.

SVG painting and HPGL device state have different semantics. Raw HPGL may omit
the page size. Lossless conversion of arbitrary documents remains out of scope.

The implementation was developed through failing tests followed by the minimum
working conversion, rendering, state, validation, and CLI changes. The specification
references were the repository's [SVG skill](../.agents/skills/svg/SKILL.md) and
[HP-GL/2 skill](../.agents/skills/hpgl2/SKILL.md), including their coordinate,
path, basic-shape, initialization, and pen-movement references.

## Supported profile

| Area | Implemented | Explicitly deferred |
| --- | --- | --- |
| SVG geometry | `line`, `polyline`, `polygon`, non-rounded `rect`, `path` with `M/L/H/V/Z` and relative forms | Circles, ellipses, curved paths, rounded corners |
| Coordinates | Absolute lengths, physical dimensions, root `viewBox`, aspect-ratio meet/none, affine/group transforms | Percentage lengths, nested viewports, slice/clipping |
| Painting | Black solid strokes, unfilled geometry, presentation attributes and inline declarations, inherited paint/visibility | Other colors, fills, partial transparency, dashes, markers, masks, filters |
| Structure | Root SVG, groups, ignored descriptive metadata | `use`, `defs`, symbols, stylesheets, text, raster images, scripts |
| HPGL | `IN`, `SP0`/`SP1`, `PA`, `PR`, `PU`, `PD` with case-insensitive commands, optional semicolons, sign separators and real input coordinates | Scaling/windowing, curves, fills, labels, encoded polylines, other pens, PCL wrappers |
| Output | Deterministic absolute integer HPGL and SVG with 0.35 mm black strokes | Original XML hierarchy, command spelling, stroke appearance, unspecified margins |
| Previews | Independent geometry interpretation, PNG, shared physical frame, overlays and differences | Hardware-specific clipping, paper transport, actual pen mechanics |

Empty drawings and unpaired HPGL coordinates fail explicitly. Standalone input
begins with no selected pen. `IN` resets position, pen-up state and absolute mode
while preserving pen selection. Pen 0 is transparent in this profile.

## Measured results

On Apple Silicon macOS with CPython 3.13.9, all 62 core tests and 20 preview
tests passed, including an independent render with GNU hp2xx 3.4.4. The built
wheel also worked outside the checkout in two clean environments, one with
the preview extra and one with only the core dependencies.

The [1,000-point test](../tests/test_properties.py) sampled coordinates at
0.001 mm intervals. The largest observed error on either axis was **0.012 mm**.
Rounding to the nearest of 40 plotter units per millimeter gives a theoretical
limit of **0.0125 mm** per axis.

Both sample comparisons used a 60 × 40 mm page at 300 DPI (709 × 472 pixels).
The table counts pixels whose grayscale values differed by more than 16 on
a 0–255 scale.

| Before and after | Pixels above threshold | Share of page | Data |
| --- | ---: | ---: | --- |
| [SVG → HPGL](../artifacts/forward/side-by-side.png) | 524 | 0.157% | [Report](../artifacts/forward/report.json) |
| [HPGL → SVG](../artifacts/reverse/side-by-side.png) | 60 | 0.018% | [Report](../artifacts/reverse/report.json) |

Both comparisons show all five strokes and the gaps between them. The
[forward difference image](../artifacts/forward/difference.png) highlights
corners where the SVG closes a shape and the plotter returns to its starting
point. Antialiasing also affects edge pixels. These percentages describe one
drawing and renderer combination. No physical plotter was tested.

## Reuse decisions and observed limitations

| Candidate | Finding | Decision |
| --- | --- | --- |
| svgelements 1.9.6 | The default parser can ignore errors, approximate physical units and interpret unknown colors as black. Rotated rectangles can retain a pending transform. | Validate SVG features and normalize lengths first. Use the library's transformed segments for geometry and enable parsing errors. |
| vpype 1.15.0 | Reading the line fixture worked. Export with `device='generic'` required a configured plotter and paper combination. | Use a small deterministic writer for the six-command stream. |
| ezdxf 1.4.5 | Its interpreter ignores `IN`. Empty `SP`, isolated dots and sign separators need adaptation. The PDF layout rounds page dimensions to whole points. | Use a strict interpreter for conversion. Adapt ezdxf for previews and rasterize its recorded strokes directly with PyMuPDF. |
| PyMuPDF 1.28.2 | A page with either dimension below one point can reset both dimensions, affecting fitted horizontal and vertical lines. | Render on a page at least one point wide and high, then crop to the requested pixel grid without scaling. |
| CairoSVG 2.9.1 | This macOS installation needed help locating native Cairo. | Check Homebrew's default Apple Silicon library directory automatically. Keep CSS layout at 96 ppi and scale raster output separately. |
| GNU hp2xx 3.4.4 | The generated HPGL rendered at the expected physical scale. PBM includes pen padding and byte-aligned rows. Long filenames triggered a failure on macOS. | Run in true-size mode with short filenames in a temporary directory for the independent reference test. |

The HPGL converter and renderer share a tokenizer and interpret pen movement
separately. The SVG converter and renderer share feature validation, then
svgelements and CairoSVG interpret geometry separately. A shared validation
bug could affect both paths. Hand-derived geometry expectations and hp2xx
supply additional checks. The current test corpus is synthetic.

## Reproduce the evidence

Follow the [preview and hp2xx setup instructions](../README.md#development-and-validation)
before running the following commands from the repository root.

```sh
uv run --extra preview pytest
uv run svg2hpgl to-hpgl examples/line-art.svg -o examples/line-art.hgl
uv run svg2hpgl to-svg examples/line-art.hgl -o examples/roundtrip.svg --page-size-mm 60 40
uv run --extra preview svg2hpgl compare examples/line-art.svg examples/line-art.hgl --output-dir artifacts/forward
uv run --extra preview svg2hpgl compare examples/line-art.hgl examples/roundtrip.svg --page-size-mm 60 40 --output-dir artifacts/reverse
```

Tests verify geometry independently in each direction before testing round trips.
Hypothesis generates relative/absolute movement sequences, quantization cases,
and repeated round trips. The declared coordinate error bound is 0.0125 mm per
axis. Property tests allow for floating-point rounding.

The visual suite calibrates known physical lengths and orientation, checks DPI
and CSS pixels, and confirms that mirroring, translation, scale changes, omitted
segments, and stray connecting lines increase the difference signal. Raw pixel
equality is deliberately not an acceptance criterion. Changing renderer versions
may change antialiasing without changing geometric correctness.

## Effort and roadmap

The most time-consuming surprises were permissive library behavior and
physical framing. The estimates below rank the next increments by relative
effort. Testing real exports first should help prioritize further support.

| Next increment | Expected relative effort | Evidence needed before expansion |
| --- | --- | --- |
| Real exported-file corpus and interoperability | Small–medium | Files from at least two SVG/HPGL producers, supported-feature classification, reproducible regressions |
| Circles, arcs, and Béziers | Medium | Library flattening with a physical error bound, transformed extrema, curve direction, independent raster comparisons |
| SVG references and wider styling | Medium–large | Correct inheritance and cascade, local `use` instances, visibility and nested transforms |
| HPGL scaling and windowing | Medium–large | Stateful `IP/SC/IW/RO` fixtures, clipping boundaries and page semantics checked against another interpreter |
| Multiple pens and stroke widths | Medium | Explicit mapping and width units, separate geometry and appearance checks |
| Fills and text | Large, uncertain | Defined fill and hatching behavior, font policy and appearance criteria |

Continue red–green–refactor for each increment. Extend both the feature matrix and
independent validation corpus before advertising a new capability.
