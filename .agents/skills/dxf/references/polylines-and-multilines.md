# Polylines and Multilines

Use this to read or write polylines (with arc segments) and multilines. The common entity codes come first in every record.

## LWPOLYLINE: one record (`references/docs/ch06-entities-section-19-lwpolyline.md`)

`100 AcDbPolyline` takes these codes:

- 90 vertex count;
- 70 flags (1 closed, 128 plinegen);
- 43 constant width;
- 38 elevation and 39 thickness;
- 210 extrusion;
- then **per vertex, in order**: 10/20 position (**OCS**, 2D), and optionally 91 vertex id, 40/41 start/end width and **42 bulge**.

```text
  0        LWPOLYLINE      8 0      100 AcDbPolyline    90 3    70 1
 10 0.0   20 0.0          10 10.0  20 0.0   42 1.0      10 10.0  20 10.0
```

- The per-vertex codes repeat in vertex order. The usual reading, not spelled out in the manual: 40, 41, 42 and 91 belong to the vertex whose 10/20 came just before them.
- A bulge describes the segment from its vertex to the **next** one. By the same convention, with flag 1 set, the last vertex's bulge describes the closing segment.
- Constant width (43) is not used when per-vertex widths are set.

## Bulge (defined in `references/docs/ch06-entities-section-43-vertex.md`)

**bulge = tan(θ/4)**, where θ is the arc's included angle. It is **negative when the arc runs clockwise** from start to end. 0 means a straight segment and 1 a semicircle.

To draw a bulge segment from P1 to P2 (standard geometry, not in the manual):
- θ = 4·atan(bulge);
- radius = chord / (2·sin(θ/2));
- the center lies on the chord's perpendicular bisector, on the left of P1→P2 for a positive bulge.

## POLYLINE + VERTEX + SEQEND (`references/docs/ch06-entities-section-28-polyline.md`)

The heavyweight form is a POLYLINE header, one VERTEX entity per vertex, then SEQEND.

- **POLYLINE** (`100 AcDb2dPolyline` or `AcDb3dPolyline`):
  - 66 is obsolete, so ignore it.
  - **10/20/30 is a dummy point: X = Y = 0 and Z = elevation.**
  - 70 flags: 1 closed, 2 curve-fit, 4 spline-fit, 8 3D polyline, 16 3D mesh, 32 closed in N, 64 polyface mesh, 128 continuous linetype.
  - 40/41 default widths, 71/72 mesh M×N (or polyface vertex and face counts), 73/74 surface density, 75 smooth type (0 none, 5 quadratic, 6 cubic B-spline, 8 Bézier), 210.
- **VERTEX** (`references/docs/ch06-entities-section-43-vertex.md`, `100 AcDbVertex` then `AcDb2dVertex` or `AcDb3dPolylineVertex`):
  - 10/20/30 location (OCS for 2D, WCS for 3D), 40/41 widths, 42 bulge, 50 curve-fit tangent.
  - 70 flags: 1 curve-fit extra vertex, 8 spline-fit vertex, 16 spline frame control point, 32 3D, 64 mesh, 128 polyface.
  - 71–74 face indices.
- **Pitfall:** spline- and curve-fit polylines contain both frame control points (flag 16) and generated points (flags 8 and 1). The fitted curve is the generated points, and the frame is the control polygon.
- **Polyface mesh** (POLYLINE flag 64) lists the vertices (VERTEX flags 128 + 64) first, then the faces (flags 128 without 64), whose 71–74 index earlier vertices from 1. **A negative index hides the edge starting at that vertex.**
- **SEQEND** (`references/docs/ch06-entities-section-32-seqend.md`) ends the vertex list. It also ends an INSERT's ATTRIBs.

## MLINE (`references/docs/ch06-entities-section-21-mline.md`)

`100 AcDbMline` takes these codes:

- 2 style name (redundant: read it but don't modify it) and **340 MLINESTYLE handle** (the authoritative link);
- 40 scale;
- 70 justification (0 top, 1 zero, 2 bottom);
- 71 flags (1 has vertices, 2 closed, 4/8 suppress start/end caps);
- 72 vertex count and 73 element count;
- 10 start point (WCS) and 210 extrusion;
- then per vertex: 11 position, 12 segment direction and 13 miter direction;
- then per element: 74 with its 41 parameters, and 75 with its 42 fill parameters.

The 41 list gives distances along the miter and the element path to the start, and to each break of the element. The page explains how to read it. The element offsets come from the MLINESTYLE object.

## Source docs

- `references/docs/ch06-entities-section-19-lwpolyline.md`
- `references/docs/ch06-entities-section-28-polyline.md`
- `references/docs/ch06-entities-section-43-vertex.md`
- `references/docs/ch06-entities-section-32-seqend.md`
- `references/docs/ch06-entities-section-21-mline.md`
