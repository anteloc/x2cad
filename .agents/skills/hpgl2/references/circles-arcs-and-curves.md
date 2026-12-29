# Circles, Arcs and Bézier Curves: CI, AA, AR, AT, RT, BZ, BR

## Which command

| You know | Use | Syntax |
|---|---|---|
| center = pen, radius | `CI` | `CI radius[,chord angle]` |
| center and sweep angle; the pen is one end | `AA` (absolute center), `AR` (center relative to the pen) | `AA Xc,Yc,sweep[,chord]` |
| the pen, a point on the arc and the end point | `AT` (absolute), `RT` (relative to the pen) | `AT Xi,Yi,Xe,Ye[,chord]` |
| cubic control points | `BZ` (absolute), `BR` (relative) | `BZ x1,y1,x2,y2,x3,y3[,...]` |

- Coordinates and radius are in current units, from −2^30 to 2^30 − 1. Bézier control points have a **smaller range: −2^23 to 2^23 − 1**.
- Sweep is a clamped real (−32768 to 32767°). Its sign gives the direction: positive goes from +X toward +Y. Scaling that flips an axis flips that meaning.
- Chord angle is 0.5° to 180°, default **5°**.
- Filled circles and pie slices need `WG` or polygon mode, not `CI`.

## Chords: the main pitfalls

- Circles and arcs are drawn as straight **chords**. The default 5° gives 72 chords in any full circle, so **large circles look coarser**. Pass a smaller chord angle, such as `CI3000,2`.
- **Never use an adaptive (negative) line type** with arcs or circles. The printer fits the whole pattern into every chord.
- With non-isotropic scaling, circles and arcs print as **ellipses**. Use `SC ...,1` (isotropic) in drawings with circles.

## Pen behavior

- `CI` lowers the pen **automatically**. It lifts, moves from the center to the circumference, draws, returns to the center and restores the pen state. Approach and leave the center pen-up, or a dot appears there.
- A **negative radius** starts the circle at its 180° point instead of 0°.
- `CI` does not move the pen. Arcs and Béziers leave the pen at their **end point**.
- Arcs and Béziers draw with the current pen state. Send `PD` first, or they only move.
- All curves use the current line type, width and attributes.

## Three-point arcs: special cases

`AT`/`RT` run from the pen through the intermediate point to the end point. Edge cases (in `references/docs/ch20-the-vector-group-07-at-absolute-arc-three-point.md`):

- Intermediate and end equal the pen: a dot.
- Intermediate equals the pen or the end: a straight line from the pen to the end.
- End equals the pen: a **full circle** whose diameter runs from the pen to the intermediate point.
- Three collinear points: a line. If the intermediate point is not between the others, **two lines** leaving a gap, each running to the frame or window limits.

## Béziers

- The pen is the first control point. Each curve adds three points, and the last point starts the next curve.
- In `BR`, each curve's points are relative to **that curve's first point**: points 1–3 to the start, and points 4–6 to point 3.
- Curves are clipped to the hard-clip limits and the soft-clip window.
- `BZ`/`BR` work inside polygon mode. The first chord after `PM1` is not treated as a pen-up move.

## Where to look

- Worked examples: `references/docs/ch20-the-vector-group-02-drawing-circles.md`, `references/docs/ch20-the-vector-group-03-drawing-arcs.md` (with the angle-of-rotation note) and `references/docs/ch20-the-vector-group-04-drawing-bezier-curves.md`.
- Syntax tables and examples: `references/docs/ch20-the-vector-group-10-ci-circle.md`, `references/docs/ch20-the-vector-group-05-aa-arc-absolute.md`, `references/docs/ch20-the-vector-group-06-ar-arc-relative.md`, `references/docs/ch20-the-vector-group-16-rt-relative-arc-three-point.md`, `references/docs/ch20-the-vector-group-09-bz-bezier-absolute.md` and `references/docs/ch20-the-vector-group-08-br-bezier-relative.md`.
- In LOST mode, `AA AR AT CI RT` are ignored.

## Source docs

- `references/docs/ch20-the-vector-group-02-drawing-circles.md`
- `references/docs/ch20-the-vector-group-03-drawing-arcs.md`
- `references/docs/ch20-the-vector-group-04-drawing-bezier-curves.md`
- `references/docs/ch20-the-vector-group-05-aa-arc-absolute.md`
- `references/docs/ch20-the-vector-group-06-ar-arc-relative.md`
- `references/docs/ch20-the-vector-group-07-at-absolute-arc-three-point.md`
- `references/docs/ch20-the-vector-group-16-rt-relative-arc-three-point.md`
- `references/docs/ch20-the-vector-group-10-ci-circle.md`
- `references/docs/ch20-the-vector-group-08-br-bezier-relative.md`
- `references/docs/ch20-the-vector-group-09-bz-bezier-absolute.md`
