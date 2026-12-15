# Interoperability with external drawing tools

**Both drawings preserve their plotted coordinates across formats.** The
[six input files](../tests/fixtures/exports/) are unedited exports of original
drawings. Four use straight lines and one uses a cubic Bézier. One exercises
unsupported plotter setup. These results apply to the export settings
below. They do not establish device compatibility.

## What worked

| Input | Export features | Before and after |
| --- | --- | --- |
| [Cairo SVG](../tests/fixtures/exports/cairo-boat.svg) | 80 × 50 mm, translated path with nine subpaths and percentage RGB black | [SVG → HPGL](../artifacts/exports/cairo.png) |
| [Cairo curved path](../tests/fixtures/exports/cairo-curve.svg) | 80 × 50 mm, translated cubic Bézier with [measured approximation error](curves.md) | [SVG → HPGL](../artifacts/curves/cairo.png) |
| [Chiplotle3 HPGL](../tests/fixtures/exports/chiplotle-boat.hgl) | Same boat, separate pen-down and absolute move commands with repeated starting points | [HPGL → SVG](../artifacts/exports/chiplotle.png) |
| [vpype SVG](../tests/fixtures/exports/vpype-peaks.svg) | Landscape A4, dimensions in cm, pixel viewBox, layer metadata, empty definitions and ten strokes | [SVG → HPGL](../artifacts/exports/vpype-svg.png) |
| [vpype HPGL](../tests/fixtures/exports/vpype-peaks.hpgl) | Same peaks, DXY profile, `DF`, relative pen moves and a final absolute parking move | [HPGL → SVG](../artifacts/exports/vpype-hpgl.png) |

![Cairo boat and the plot generated from it](../artifacts/exports/cairo.png)

The [geometry tests](../tests/test_exports.py) check every plotted vertex in
order. They ignore consecutive repeated points when comparing different
writers. The reverse conversion retains those points and recovers the same
strokes when given the original page dimensions. The fitted view excludes
the plotter's parking move.

The [reference tests](../tests/test_reference.py) independently rendered each
external plot and its SVG-derived counterpart with GNU hp2xx 3.4.4. At 254 DPI
the monochrome rasters matched pixel for pixel in both pairs, and the ink
bounds matched the expected physical dimensions within pen padding.

## What changed

- The SVG reader accepts the legacy root `baseProfile` attribute and empty
  `defs`. It also handles [local references and embedded styles](svg-reuse.md).
  A regression test hides the six line elements in the vpype export with a
  stylesheet inside `defs` and verifies that the four other strokes remain.
- Both HPGL interpreters handle `DF`. It restores absolute coordinates while
  preserving pen selection, position and contact with the page.
- The preview joins consecutive drawing commands into one stroke. A pen-down
  command without coordinates produces a dot only if the pen stays in place.
- The reconstructed SVG and HPGL preview use the plotter's default miter limit
  of 5. When a stroke returns to its starting point, HPGL joins the ends and
  the reconstructed SVG uses `Z`.

The [visual tests](../tests/test_preview.py) compare dark pixels in both
directions with a one-pixel tolerance at 254 DPI for the boat and 127 DPI for
the peaks. No input ink fell outside that tolerance. Cairo's three open paths
around the hull and sails end where they start. HPGL joins those ends, adding
14 dark pixels beyond the tolerance at those three corners. The tests allow
extra ink only within the maximum miter reach at those locations.

## What remains unsupported

| Input | Reason |
| --- | --- |
| [vpype HP 7475A plot](../tests/fixtures/exports/vpype-hp7475a.hpgl) | The profile emits `PS4` and uses different offsets and unit spacing. Removing the command would lose the page assumptions. Use the tested DXY export for a generic 40-unit/mm coordinate grid. |

## Reproduce the checks

Run the following from the repository root after following the
[preview](../README.md#render-and-compare) and
[reference renderer](../README.md#development-and-validation) setup instructions.
Ordinary tests read the saved fixtures and need no exporter packages.

```sh
uv run --extra preview pytest tests/test_exports.py tests/test_curves.py tests/test_reference.py tests/test_preview.py --basetemp=artifacts/pytest
```

The preview cases write comparisons to the individual test directories under
`artifacts/pytest`. Each `report.json` identifies the input and page size.

To regenerate all six inputs, run the [generator](../tools/generate_exports.py)
in its isolated uv environment. It uses Cairo 1.18.4 via cairocffi 1.7.1,
Chiplotle3 0.4.5 and vpype 1.15.0. Install native Cairo separately. On macOS,
use the Homebrew library path described in the README if needed.

```sh
uv run --python 3.13 tools/generate_exports.py
git diff -- tests/fixtures/exports
```

Regeneration produced byte-identical files locally. Another native Cairo
version may serialize SVG differently.
