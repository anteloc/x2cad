---
name: ocs-and-arbitrary-axis
description: 'DXF object coordinate systems (OCS): which entities store points in OCS or WCS, the extrusion direction (210/220/230) and elevation, the arbitrary axis algorithm with a verified Python implementation, and OCS to WCS conversion. Use when converting arc, circle, text, polyline or hatch coordinates to world coordinates, or when an entity has a non-default extrusion direction.'
---

# Object Coordinate Systems (OCS) and the Arbitrary Axis Algorithm

How entity coordinates relate to world coordinates when an entity has a non-default extrusion direction (210/220/230), and how to compute the OCS axes. Use it when converting entity points to world coordinates (arcs, circles, text, polylines and hatches in 3D). Which codes are WCS or OCS per entity is stated in the [entities](../entities/SKILL.md) subskills.

## Why OCS

To save space, the points of an entity are stored in the entity's **object coordinate system**. All that is needed to place it in 3D is the **extrusion direction** (a unit normal, the OCS Z axis; default `0,0,1`) and the **elevation** (how far the XY plane is shifted along Z from the WCS origin). For a given Z direction there is exactly one OCS:

- its origin coincides with the **WCS origin**;
- the orientation of its X and Y axes in the XY plane comes from the **arbitrary axis algorithm** below.

| Entities | Coordinate system |
|---|---|
| 3D entities: line, point, 3dface, 3D polyline, 3D vertex, 3D mesh, 3D mesh vertex | not planar; all points are in **WCS** (only lines and points can be extruded; their extrusion direction can differ from the world Z axis) |
| 2D planar entities: circle, arc, solid, trace, text, attrib, attdef, shape, insert, 2D polyline, 2D vertex, lwpolyline, hatch, image | points are in **OCS**; they can be extruded in a direction other than the world Z axis |
| Dimension | some points are in WCS and some in OCS (see [dimensions-and-leaders](../entities/dimensions-and-leaders/SKILL.md)) |
| Viewport | WCS |

Consequences: you cannot reliably tell which UCS was in effect when an entity was created, and X/Y values saved from a UCS are generally not recognizable in the DXF file; the elevation written is the sum of the Z difference between the UCS XY plane and the OCS XY plane and the user's elevation. In a LWPOLYLINE the elevation is code 38; in a 2D POLYLINE it is the Z of the dummy point.

## Arbitrary axis algorithm

Given a unit normal vector **N** (the OCS Z axis), generate the X axis **Ax** and Y axis **Ay** in world coordinates. Let `Wy = (0,1,0)` and `Wz = (0,0,1)`, with `×` the cross product:

- If `abs(Nx) < 1/64` and `abs(Ny) < 1/64` (N is close to the world Z axis, within a square polar cap), then `Ax = Wy × N`.
- Otherwise `Ax = Wz × N`.
- Scale `Ax` to unit length.
- `Ay = N × Ax`, scaled to unit length.

The 1/64 boundary was chosen because it is cheap to calculate and exactly representable in six decimal digits and six binary digits, so the result is the same on every machine.

## Converting an OCS point to WCS

A point `(x, y, z)` in the OCS (z is the elevation for planar entities) is `x·Ax + y·Ay + z·N` in WCS. Verified implementation (no packages needed):

```python
import math

def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])

def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)

def arbitrary_axes(normal):
    """Return (Ax, Ay, N) for an extrusion direction, per the DXF arbitrary axis algorithm."""
    n = unit(normal)
    wy, wz = (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
    ax = unit(cross(wy, n) if abs(n[0]) < 1/64 and abs(n[1]) < 1/64 else cross(wz, n))
    return ax, unit(cross(n, ax)), n

def ocs_to_wcs(point, normal=(0.0, 0.0, 1.0)):
    ax, ay, az = arbitrary_axes(normal)
    return tuple(ax[i]*point[0] + ay[i]*point[1] + az[i]*point[2] for i in range(3))
```

Checks: `ocs_to_wcs((1,2,3))` with the default normal returns `(1,2,3)`; with `normal=(0,0,-1)` the axes are `Ax=(-1,0,0)`, `Ay=(0,1,0)`, so `(1,0,0)` maps to `(-1,0,0)` (X is mirrored when an entity faces down). Angles (arc start and end, text rotation, polyline bulges) are measured in the OCS XY plane, so convert the points of a curve, not its angles, to WCS. In 2D work the extrusion is almost always `0,0,1` and the OCS equals the WCS.

## Source docs

Verbatim copies, for details not covered above:

- [ch10-advanced-dxf-issues/06-object-coordinate-systems-ocs.md](references/ch10-advanced-dxf-issues-06-object-coordinate-systems-ocs.md)
- [ch10-advanced-dxf-issues/07-arbitrary-axis-algorithm.md](references/ch10-advanced-dxf-issues-07-arbitrary-axis-algorithm.md)
