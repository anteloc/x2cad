# Curve conversion and accuracy

The [SVG camera](../tests/fixtures/drawings/camera.svg) and [HPGL camera](../tests/fixtures/drawings/camera.hgl)
are two hand-authored versions of the same 90 × 60 mm drawing. The HPGL file
uses native curve commands. Both converters write connected line segments,
preserving stroke order and pen-up gaps. Editing the output as the original
circles or Bézier control points would require reconstructing those primitives.

![Camera rendered from SVG and the converted plot](../artifacts/curves/forward.png)

## Try both directions

Run these commands after [setting up previews](../README.md#render-and-compare).
Use the original page dimensions when importing the plot to retain margins.

```sh
uv run x2cad to-hpgl tests/fixtures/drawings/camera.svg -o plotted.hgl
uv run x2cad to-svg tests/fixtures/drawings/camera.hgl -o converted.svg --page-size-mm 90 60
uv run --extra preview x2cad compare tests/fixtures/drawings/camera.svg plotted.hgl --dpi 254 --output-dir forward
uv run --extra preview x2cad compare tests/fixtures/drawings/camera.hgl converted.svg --dpi 254 --page-size-mm 90 60 --output-dir reverse
```

The Python API uses the same settings. The tolerance is fixed for this stage.

## What controls the shape

| Input | How the converter handles it |
| --- | --- |
| SVG circles, ellipses, rounded rectangles and `A/a` | svgelements resolves the ellipse and sweep. Subdivision accounts for the complete transformation, including shear and reflection. A zero path radius produces a line. |
| SVG `Q/q`, `T/t`, `C/c` and `S/s` | Resolve controls including reflected handles, transform them into millimeters and subdivide at the requested precision. |
| HPGL `CI` | Draw a separate circle and return to the center with the previous pen state. A negative radius starts on the opposite side. |
| HPGL `AA` and `AR` | Use an absolute or relative center. Positive sweep turns from +X toward +Y. The pen stays at the endpoint. |
| HPGL `AT` and `RT` | Choose the arc through the intermediate point. Both relative offsets use the same starting point. Coincident and collinear points can produce a dot, line or circle. A collinear reversal draws two outward segments to the [page or window](scaling.md), leaving a gap. It requires finite bounds. |
| HPGL `BZ` and `BR` | Each set of three coordinate pairs describes a cubic. Relative controls use the start of that cubic. Its endpoint becomes the next start. |

HPGL circles and arcs are already specified as chords. A 5° default angle
produces 72 chords per circle. A 90° angle produces a diamond. The converter
uses equal angular steps no larger than the requested angle, which must be
between 0.5° and 180°. The physical error relative to an ideal circle of radius
`r` with step `α` is `r × (1 − cos(α / 2))`. It grows with radius.

## Error budget

For SVG curves and HPGL Béziers, the converter targets **0.02 mm** maximum
distance between the mathematical centerline and its line approximation.
The [sampler](../src/x2cad/curves.py) uses the linear interpolation error
bound `M × h² / 8`, where `h` is the parameter step and `M` bounds the
length of the second derivative in physical coordinates.

- For Béziers, FontTools supplies polynomial coefficients, roots and point
  evaluation. The second derivative is linear or constant, so its largest
  length is at an endpoint.
- For elliptical arcs, the transformed axis vectors bound the second
  derivative even when they are no longer perpendicular. The sampler
  includes horizontal and vertical extrema in addition to the endpoints.
- A segment requiring more than 100,000 uniform steps fails explicitly.
  The converter never increases the tolerance to fit that limit.

SVG-to-HPGL rounds each vertex to the nearest 0.025 mm grid point. This adds
at most `√2 × 0.0125 mm` of displacement, giving a combined bound below
**0.038 mm** in the plane, subject to floating-point precision. This is a
centerline estimate. Pen width, joins, rasterization and device mechanics
can all affect the visible result.

## Validation

The [Cairo cubic test](../tests/test_curves.py) evaluates 10,001 positions on
the original polynomial and measures the distance to the nearest output
segment. Its 51 chords had a maximum sampled error of **0.0142 mm** before
rounding and **0.0235 mm** after rounding. Inspect the
[Cairo comparison](../artifacts/curves/cairo.png).

Both camera conversions retain 19 strokes. At 254 DPI, every dark pixel in
either rendering had a counterpart within one pixel in the other rendering.
The [forward comparison](../artifacts/curves/forward.png) uses CairoSVG and
the plot preview. The [reverse comparison](../artifacts/curves/reverse.png)
uses ezdxf's independent Bézier subdivision for the source plot. The SVG
preview expresses rounded rectangles as four elliptical arcs to avoid
asymmetric corners observed with CairoSVG 2.9.1. GNU hp2xx independently
verified the size, lens rings and wave of the SVG-derived plot.
