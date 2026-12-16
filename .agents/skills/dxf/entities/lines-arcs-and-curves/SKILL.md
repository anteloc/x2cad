---
name: lines-arcs-and-curves
description: DXF group codes for LINE, ARC, CIRCLE, ELLIPSE, POINT, SPLINE (knots, control and fit points), RAY, XLINE, SOLID, TRACE and SHAPE entities. Use when reading or writing basic 2D or 3D geometry in a DXF file, converting lines, arcs, circles and splines, or interpreting start and end angles and ellipse parameters.
---

# LINE, ARC, CIRCLE, ELLIPSE, POINT, SPLINE, RAY, XLINE, SOLID, TRACE and SHAPE

Group codes of the basic 2D/3D geometry entities: straight lines, circular and elliptical curves, points, splines, infinite lines, filled quadrilaterals and shape references. Use it to read or write these entities. Every entity also carries the common codes (handle 5, owner 330, `100 AcDbEntity`, layer 8, color 62, ...) listed in [entities](../SKILL.md). Coordinates marked WCS are world coordinates; those marked OCS are in the entity's object coordinate system (see [ocs-and-arbitrary-axis](../../ocs-and-arbitrary-axis/SKILL.md)).

**Pattern for all entries below:** the type is the `0` group (`LINE`, `ARC`, ...), then the common codes, then the subclass markers and codes in the order shown (do not rely on order when reading). Optional groups left at their defaults (thickness 0, extrusion `0,0,1`) may be omitted. Angles are in **degrees** (only the ELLIPSE parameters are radians); groups `210/220/230` are the extrusion direction (the OCS normal).

## LINE

`100 AcDbLine`; `39` thickness (optional, default 0); `10, 20, 30` start point (WCS); `11, 21, 31` end point (WCS); `210, 220, 230` extrusion direction (optional, default 0,0,1).

```text
  0
LINE
  8
0
 10
0.0
 20
0.0
 30
0.0
 11
100.0
 21
50.0
 31
0.0
```

## CIRCLE

`100 AcDbCircle`; `39` thickness; `10, 20, 30` center (OCS); `40` radius; `210, 220, 230` extrusion direction.

## ARC

`100 AcDbCircle`; `39` thickness; `10, 20, 30` center (OCS); `40` radius; then `100 AcDbArc`; `50` start angle; `51` end angle; `210, 220, 230` extrusion direction. Start and end angles are in degrees. (General CAD convention, not stated in the manual: the arc is drawn counterclockwise in the OCS from the start angle to the end angle.)

## ELLIPSE

`100 AcDbEllipse`; `10, 20, 30` center (WCS); `11, 21, 31` endpoint of the **major axis relative to the center** (WCS); `210, 220, 230` extrusion direction; `40` ratio of minor axis to major axis; `41` start parameter (0.0 for a full ellipse); `42` end parameter (2π for a full ellipse). The parameters are in radians.

## POINT

`100 AcDbPoint`; `10, 20, 30` location (WCS); `39` thickness; `210, 220, 230` extrusion direction; `50` angle of the X axis of the UCS in effect when the point was drawn (optional, default 0), used when `$PDMODE` is nonzero.

## SPLINE

`100 AcDbSpline`. Number-of-items groups tell how many repeated groups follow.

| Code | Meaning |
|---|---|
| 210, 220, 230 | normal vector (omitted if the spline is nonplanar) |
| 70 | flags: 1 closed, 2 periodic, 4 rational, 8 planar, 16 linear (planar bit is also set) |
| 71 | degree of the curve |
| 72 | number of knots |
| 73 | number of control points |
| 74 | number of fit points (if any) |
| 42, 43, 44 | knot tolerance (default 0.0000001), control-point tolerance (default 0.0000001), fit tolerance (default 0.0000000001) |
| 12, 22, 32 | start tangent (WCS, may be omitted) |
| 13, 23, 33 | end tangent (WCS, may be omitted) |
| 40 | knot value, one per knot |
| 41 | weight (if not 1); with multiple pairs, present if all are not 1 |
| 10, 20, 30 | control point (WCS), one per control point |
| 11, 21, 31 | fit point (WCS), one per fit point |

Knots, weights and control points describe the NURBS curve; fit points, when present, are the points the curve was fitted through.

## RAY and XLINE

Semi-infinite and infinite construction lines. RAY `100 AcDbRay`, XLINE `100 AcDbXline`; both: `10, 20, 30` start (RAY) or first (XLINE) point (WCS); `11, 21, 31` **unit direction vector** (WCS).

## SOLID and TRACE

Filled quadrilaterals (2D solids); both use `100 AcDbTrace` as subclass marker. `10, 20, 30` first corner; `11, 21, 31` second; `12, 22, 32` third; `13, 23, 33` fourth (**if only three corners are entered the fourth equals the third**); `39` thickness; `210, 220, 230` extrusion direction. TRACE says its corners are in OCS; the manual does not state a coordinate system for SOLID corners (AutoCAD stores them in OCS as well).

## SHAPE

Reference to a shape defined in a loaded shape (.shx) file. `100 AcDbShape`; `39` thickness; `10, 20, 30` insertion point (WCS); `40` size; `2` shape name; `50` rotation angle (optional, default 0); `41` relative X scale factor (optional, default 1); `51` oblique angle (optional, default 0); `210, 220, 230` extrusion direction. Related table: STYLE with flag 1 ([layers-linetypes-and-text-styles](../../tables-and-blocks/layers-linetypes-and-text-styles/SKILL.md)).

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/18-line.md](references/ch06-entities-section-18-line.md)
- [ch06-entities-section/05-arc.md](references/ch06-entities-section-05-arc.md)
- [ch06-entities-section/09-circle.md](references/ch06-entities-section-09-circle.md)
- [ch06-entities-section/11-ellipse.md](references/ch06-entities-section-11-ellipse.md)
- [ch06-entities-section/27-point.md](references/ch06-entities-section-27-point.md)
- [ch06-entities-section/35-spline.md](references/ch06-entities-section-35-spline.md)
- [ch06-entities-section/29-ray.md](references/ch06-entities-section-29-ray.md)
- [ch06-entities-section/46-xline.md](references/ch06-entities-section-46-xline.md)
- [ch06-entities-section/34-solid.md](references/ch06-entities-section-34-solid.md)
- [ch06-entities-section/41-trace.md](references/ch06-entities-section-41-trace.md)
- [ch06-entities-section/33-shape.md](references/ch06-entities-section-33-shape.md)
