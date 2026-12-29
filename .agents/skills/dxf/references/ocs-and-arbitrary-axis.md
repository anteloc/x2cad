# OCS and the Arbitrary Axis Algorithm

Use this to turn entity points into world coordinates when an entity's extrusion (210/220/230) isn't 0,0,1.

## Which points are OCS (`references/docs/ch10-advanced-dxf-issues-06-object-coordinate-systems-ocs.md`)

- **WCS:** 3D entities: LINE, POINT, 3DFACE, 3D polyline and vertex, 3D mesh, and VIEWPORT.
- **OCS:** planar entities: CIRCLE, ARC, SOLID, TRACE, TEXT, ATTRIB, ATTDEF, SHAPE, INSERT, 2D POLYLINE and VERTEX, LWPOLYLINE, HATCH, IMAGE.
- DIMENSION mixes both.
- The OCS origin is the **WCS origin**, and its Z axis is the extrusion. The elevation (LWPOLYLINE 38, the Z of a 2D POLYLINE's dummy point) offsets the plane along Z.

## The algorithm (`references/docs/ch10-advanced-dxf-issues-07-arbitrary-axis-algorithm.md`)

For a unit normal N:

1. If |Nx| < 1/64 **and** |Ny| < 1/64, take Ax = Wy × N, where Wy = (0,1,0).
2. Otherwise take Ax = Wz × N, where Wz = (0,0,1).
3. Normalize Ax, then Ay = N × Ax, also normalized.

The value 1/64 is exact in both decimal and binary, so every machine gets the same axes.

A point (x, y, z) in OCS is **x·Ax + y·Ay + z·N** in WCS. That is the usual composition, and the page gives only the axes.

## Pitfalls

- With N = (0,0,−1) (an entity seen from below), Ax = (−1,0,0) and Ay = (0,1,0), so **X is mirrored**.
- An arc that is counterclockwise in its OCS looks clockwise in a top view. Convert points (or sample the curve), not angles.
- In 2D files the extrusion is normally the default, and OCS equals WCS. Still check 210 on arcs, circles, polylines, text and inserts.

## Source docs

- `references/docs/ch10-advanced-dxf-issues-06-object-coordinate-systems-ocs.md`
- `references/docs/ch10-advanced-dxf-issues-07-arbitrary-axis-algorithm.md`
