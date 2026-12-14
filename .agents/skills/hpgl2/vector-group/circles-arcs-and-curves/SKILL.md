---
name: circles-arcs-and-curves
description: 'HP-GL/2 curved shapes: CI circle, AA and AR arcs by center and sweep, AT and RT arcs through three points (degenerate cases), BZ and BR cubic Bezier curves, chord angle smoothness (default 5 degrees, 72 chords per circle), and isotropic scaling needs. Use to draw circles, arcs or Bezier curves, or to convert such curves to HP-GL/2.'
---

# Circles, Arcs and Bézier Curves: CI, AA, AR, AT, RT, BZ, BR

Draw curved shapes. Circles and arcs are approximated by **chords**; Béziers use four control points. Use `CI` for a circle around the pen, `AA`/`AR` when you know the arc center and sweep, `AT`/`RT` when you know three points, `BZ`/`BR` for cubic curves. Lines and pen movement are in [lines-and-pen-movement](../lines-and-pen-movement/SKILL.md); filled circles and wedges use `WG`/`EW` or polygon mode ([polygon-group](../../polygon-group/SKILL.md)).

## Summary

| Command | Syntax | Parameters |
|---|---|---|
| `CI` Circle | `CI radius[,chord angle][;]` | radius: current units, -2^30 to 2^30 - 1; chord angle 0.5° to 180°, default 5° |
| `AA` Arc Absolute | `AA Xcenter,Ycenter,sweep[,chord angle][;]` | center: current units, absolute; sweep: clamped real -32768 to 32767; chord 0.5° to 180°, default 5° |
| `AR` Arc Relative | `AR Xincrement,Yincrement,sweep[,chord angle][;]` | center relative to the pen; otherwise as `AA` |
| `AT` Absolute Arc Three Point | `AT Xinter,Yinter,Xend,Yend[,chord angle][;]` | current units, absolute; chord default 5° |
| `RT` Relative Arc Three Point | `RT Xincr inter,Yincr inter,Xincr end,Yincr end[,chord angle][;]` | relative to the current pen |
| `BZ` Bezier Absolute | `BZ X1,Y1,X2,Y2,X3,Y3,...[;]` | control points as absolute coordinates; range **-2^23 to 2^23 - 1**, current units |
| `BR` Bezier Relative | `BR X1,Y1,X2,Y2,X3,Y3,...[;]` | increments; same range |

## Chords and angles

- Arcs and circles are drawn as straight chords. The **chord angle** is the maximum angle, measured at the center, between the lines to the ends of one chord; smaller means smoother. The default is **5°**, so a full circle is always **72 chords** regardless of size; large circles therefore look less smooth than small ones with the same angle. Lower the chord angle to smooth them.
- Do **not** use an adaptive (negative) line type with arcs and circles: the printer draws the whole pattern in **every chord**.
- A **positive** angle of rotation goes from the +X axis toward the +Y axis, negative the opposite; scaling that flips axes flips the meaning of positive.
- Each chord uses the current line type, width and attributes ([pens-lines-and-symbols](../../line-and-fill-attributes/pens-lines-and-symbols/SKILL.md)).
- With non-isotropic scaling, circles and arcs become ellipses: **use isotropic scaling (`SC...,1`) for drawings that contain circles** unless you want them to stretch.

## `CI`

- **Includes an automatic pen down.** On receipt the pen lifts, moves from the center (current pen location) to the starting point on the circumference, lowers, draws the circle, and returns pen-up to the center; the previous up/down state is restored. To avoid a dot at the center, move to and from the center pen-up.
- The radius is measured from the current pen location in current units. A **negative radius** starts the circle at the 180° point (a positive radius starts at 0°): `CI-12`.
- Filled circle: `WG` or polygon mode (`PM`).

```text
IN;SP1;PA2400,2500;CI500;                            circle r=500 plu around (2400,2500)
IN;SP1;SC-75,75,-75,75,1;PA0,0;LT;CI5;LT0;CI-12;     circles with different line types
```

## `AA` / `AR`

The pen location is one end of the arc; you give the **center** (which sets the radius) and the **sweep angle**. After drawing, the pen stays at the **end of the arc**, with the previous pen state, line type and attributes.

```text
IN;SP1;PA2000,0;PD;AA0,0,45,25;     45° arc about (0,0), 25° chords
PU1050,1060;PD;AA0,0,-45,10;        negative sweep, 10° chords
PA1500,1500;PD;AR0,2000,80,25;AR2000,0,80;    AR: center is (0,+2000) from the pen, then (+2000,0)
```

`AA` center coordinates are absolute (a full circle would be centered there); `AR` centers are increments from the current pen.

## `AT` / `RT`

The current pen location, an **intermediate** point and an **end** point define a circle; the arc runs from the pen through the intermediate point to the end point, in the positive or negative direction as needed. After drawing, the pen is at the end point. Degenerate cases:

| Condition | Result |
|---|---|
| intermediate and end equal the current pen location | a dot |
| intermediate equals the pen location or the end point | a line from the pen to the end point |
| end point equals the pen location | a **circle** whose diameter is the line from the pen to the intermediate point |
| the three points are collinear | a straight line |
| collinear and the intermediate point is **not** between the pen and the end | **two lines**, one from the pen and one from the end point, leaving a gap; both extend to the picture frame limits or window |

`RT` uses increments relative to the pen for both points (`RT700,-750,0,-1500` ends 1500 plu below the start, passing 700 right and 750 down).

```text
PA2500,1500;PD;AT3200,800,2500,100;             arc from the pen through (3200,800) to (2500,100)
```

## `BZ` / `BR`

The **current pen position is the first control point**; each curve takes three more points (second, third, fourth). The fourth point of one curve becomes the first control point of the next, so a polyBézier is `BZ x1,y1,x2,y2,x3,y3,x1',y1',x2',y2',x3',y3'`. For `BR`, points 1-3 are relative to the starting point and points 4-6 relative to point 3 (the end of the first curve), and so on.

- Drawn with the current pen, line type, line attributes and pen state; the curve is **clipped to the hard-clip limits and soft-clip window**. After execution the pen is at the curve's end point.
- Allowed in **polygon mode**; the first chord after `PM1` is not treated as a pen-up move.

```text
IN;SP1;PA1000,5000;PD;BZ2000,8000,4000,2000,5000,5000;        sine-wave shape
IN;SP1;PA1016,5080;PR;PD;BR0,3048,4572,0,3556,2032,-508,1016,2540,508,2540,-5080;
```

In LOST mode `AA`, `AR`, `AT`, `CI` and `RT` are among the commands ignored (full list in the [root skill](../../SKILL.md)).

## Source docs

Verbatim copies, for details not covered above:

- [ch20-the-vector-group/02-drawing-circles.md](references/ch20-the-vector-group-02-drawing-circles.md)
- [ch20-the-vector-group/03-drawing-arcs.md](references/ch20-the-vector-group-03-drawing-arcs.md)
- [ch20-the-vector-group/04-drawing-bezier-curves.md](references/ch20-the-vector-group-04-drawing-bezier-curves.md)
- [ch20-the-vector-group/05-aa-arc-absolute.md](references/ch20-the-vector-group-05-aa-arc-absolute.md)
- [ch20-the-vector-group/06-ar-arc-relative.md](references/ch20-the-vector-group-06-ar-arc-relative.md)
- [ch20-the-vector-group/07-at-absolute-arc-three-point.md](references/ch20-the-vector-group-07-at-absolute-arc-three-point.md)
- [ch20-the-vector-group/08-br-bezier-relative.md](references/ch20-the-vector-group-08-br-bezier-relative.md)
- [ch20-the-vector-group/09-bz-bezier-absolute.md](references/ch20-the-vector-group-09-bz-bezier-absolute.md)
- [ch20-the-vector-group/10-ci-circle.md](references/ch20-the-vector-group-10-ci-circle.md)
- [ch20-the-vector-group/16-rt-relative-arc-three-point.md](references/ch20-the-vector-group-16-rt-relative-arc-three-point.md)
