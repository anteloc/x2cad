---
name: polylines-and-multilines
description: DXF group codes for LWPOLYLINE (per-vertex bulge and widths), the POLYLINE, VERTEX and SEQEND sequence including 3D polylines, polygon meshes and polyface meshes, the bulge arc formula, and MLINE multilines. Use when reading or writing polylines, converting bulged segments to arcs, or handling polyface meshes.
---

# LWPOLYLINE, POLYLINE, VERTEX, SEQEND and MLINE

Group codes of the polyline family: lightweight 2D polylines, the heavyweight POLYLINE/VERTEX/SEQEND sequence (2D, 3D, polygon and polyface meshes) and multilines. Use it to read or write polylines and their bulge arcs. Common codes (handle, layer, color, ...) are in [entities](../SKILL.md).

## LWPOLYLINE (one record, no VERTEX entities)

`100 AcDbPolyline`.

| Code | Meaning |
|---|---|
| 90 | number of vertices |
| 70 | flag (default 0): 1 closed, 128 plinegen (linetype pattern generated continuously around vertices) |
| 43 | constant width (optional, default 0); not used if variable widths (40/41) are set |
| 38 | elevation (optional, default 0) |
| 39 | thickness (optional, default 0) |
| 10, 20 | vertex coordinates (OCS), **repeated once per vertex** |
| 91 | vertex identifier |
| 40, 41 | starting / end width, one per vertex (optional, default 0); not used if constant width 43 is set |
| 42 | bulge, one per vertex (optional, default 0) |
| 210, 220, 230 | extrusion direction (optional, default 0,0,1) |

The per-vertex groups (10/20, 91, 40, 41, 42) repeat in vertex order; the bulge in a vertex's group describes the segment from that vertex to the next.

```text
  0
LWPOLYLINE
  8
0
100
AcDbPolyline
 90
3
 70
1
 10
0.0
 20
0.0
 10
10.0
 20
0.0
 42
1.0
 10
10.0
 20
10.0
```

## Bulge

An arc segment is described by its **bulge**: the tangent of one fourth of the included angle, negative if the arc goes clockwise from the start point to the endpoint. A bulge of 0 is a straight segment and a bulge of 1 is a semicircle. It sits on the vertex where the segment starts (code 42 in LWPOLYLINE and VERTEX).

## POLYLINE (heavyweight: header, VERTEX entities, SEQEND)

A POLYLINE record is followed by one `VERTEX` entity per vertex (or per mesh vertex/face), terminated by `SEQEND`. Subclass marker `100 AcDb2dPolyline` or `100 AcDb3dPolyline`.

| Code | Meaning |
|---|---|
| 66 | obsolete "entities follow" flag; ignore if present |
| 10, 20, 30 | a dummy point: X and Y always 0 and **Z is the polyline's elevation** (OCS when 2D, WCS when 3D) |
| 39 | thickness (optional, default 0) |
| 70 | flags (default 0): 1 closed polyline (or polygon mesh closed in M); 2 curve-fit vertices added; 4 spline-fit vertices added; 8 3D polyline; 16 3D polygon mesh; 32 polygon mesh closed in N; 64 polyface mesh; 128 linetype pattern generated continuously around the vertices |
| 40, 41 | default start / end width (optional, default 0) |
| 71, 72 | polygon mesh M and N vertex count (optional, default 0); for a polyface mesh, vertex count and face count |
| 73, 74 | smooth surface M and N density (optional) |
| 75 | curve / smooth surface type (integer, not bit coded): 0 none, 5 quadratic B-spline, 6 cubic B-spline, 8 Bezier |
| 210, 220, 230 | extrusion direction (optional) |

Xdata with application ID `AUTOCAD_POSTSCRIPT_FIGURE` may follow a polyline (PostScript images and fill information).

## VERTEX

Subclass markers `100 AcDbVertex`, then `100 AcDb2dVertex` or `100 AcDb3dPolylineVertex`.

| Code | Meaning |
|---|---|
| 10, 20, 30 | location (OCS when 2D, WCS when 3D) |
| 40, 41 | starting / ending width (optional, default 0) |
| 42 | bulge (optional, default 0) |
| 70 | vertex flags: 1 extra vertex created by curve-fitting; 2 curve-fit tangent defined (a tangent of 0 may be omitted, but is significant if this bit is set); 4 not used; 8 spline vertex created by spline-fitting; 16 spline frame control point; 32 3D polyline vertex; 64 3D polygon mesh; 128 polyface mesh vertex |
| 50 | curve fit tangent direction |
| 71, 72, 73, 74 | polyface mesh vertex indices (optional, present only if nonzero) |
| 91 | vertex identifier |

### Polyface meshes

A polyface mesh is a POLYLINE with flag **64**, followed by VERTEX entities and then face entities. Group 71 is the number of vertices and 72 the number of faces (applications need not put correct values there). Vertex indices are determined by the **order of VERTEX entities within the polyline, the first being 1**.

- A VERTEX that supplies a mesh vertex has flag bits **128 and 64**, and its 10/20/30 give the coordinate.
- A VERTEX that defines a **face** has flag **128 but not 64**; its 10/20/30 are irrelevant and always written as 0. Its groups **71, 72, 73, 74** hold the indices of the previously defined vertices; a **negative index makes the edge that begins with that vertex invisible**; the first 0 index ends the vertices of the face.
- A face entity is limited in vertex count (`PFACEVMAX` is read-only and 4); decompose larger polygons into triangular wedges with invisible edges.
- Writers should output **all vertices first, then all faces**; readers should tolerate odd ordering.

## SEQEND

Marks the end of the VERTEX entities of a polyline, or the end of the ATTRIB entities of an INSERT that has attributes (insert group 66 present and nonzero). It carries only the common codes (`-2`, the name of the entity that began the sequence, is APP-only and is not saved in a DXF file).

## MLINE

Multiple parallel lines drawn with a multiline style. `100 AcDbMline`.

| Code | Meaning |
|---|---|
| 2 | name of the style (up to 32 characters); an entry must exist in the MLINESTYLE dictionary |
| 340 | handle of the MLINESTYLE object |
| 40 | scale factor |
| 70 | justification: 0 top, 1 zero, 2 bottom |
| 71 | flags: 1 has at least one vertex, 2 closed, 4 suppress start caps, 8 suppress end caps |
| 72 | number of vertices |
| 73 | number of elements in the MLINESTYLE definition |
| 10, 20, 30 | start point (WCS) |
| 210, 220, 230 | extrusion direction (optional) |
| 11, 21, 31 | vertex coordinates, one per vertex |
| 12, 22, 32 | direction vector of the segment starting at this vertex, one per vertex |
| 13, 23, 33 | direction vector of the miter at this vertex, one per vertex |
| 74 | number of parameters for this element (repeats for each element in a segment) |
| 41 | element parameters (repeats per 74) |
| 75 | number of area fill parameters for this element (repeats per element) |
| 42 | area fill parameters (repeats per 75) |

The group **41** list for an element: the first value is the distance from the segment vertex along the miter vector to where the line element's path meets it; the next is the distance along the element's path to the actual start of the element; the next the distance from the start to the first break (cut); the rest give the start and stop of the element's pieces in this segment. Linetypes do not affect group 41 lists. Group 42 is parameterized and interpreted the same way for the fill area; an unfilled mline crossing a filled one edited with MLEDIT gives two 42 values (fill stop and start) per affected line element.

**The `2` style name in MLINE and MLINESTYLE is redundant: read it, never modify it.** The correct fields are the `340` handle in the MLINE and the `3` name in the MLINESTYLE dictionary entry. Styles: [styles-materials-and-rendering](../../objects/styles-materials-and-rendering/SKILL.md).

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/19-lwpolyline.md](references/ch06-entities-section-19-lwpolyline.md)
- [ch06-entities-section/28-polyline.md](references/ch06-entities-section-28-polyline.md)
- [ch06-entities-section/43-vertex.md](references/ch06-entities-section-43-vertex.md)
- [ch06-entities-section/32-seqend.md](references/ch06-entities-section-32-seqend.md)
- [ch06-entities-section/21-mline.md](references/ch06-entities-section-21-mline.md)
