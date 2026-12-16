---
name: entities
description: 'DXF ENTITIES section: the group codes shared by all graphical entities (handle, owner, layer, color, linetype, lineweight, visibility, paper space flag 67, true color 420) and routing to each entity family. Use when reading or writing any entity record, or to decide which entity subskill (lines and curves, polylines, text, dimensions, hatches, inserts and viewports, 3D) to open.'
---

# ENTITIES Section: common codes and entity routing

Every graphical object in the ENTITIES section (and in block definitions) shares a set of common group codes, written before its own. Use this skill to read or write the part every entity has (handle, owner, layer, color, linetype, lineweight, visibility, space), then open the subskill for the entity type you need.

## Common group codes for all graphical entities

Do not depend on the order of codes; drive the reader with a switch or table. When a group is omitted its default on input is shown; a value equal to its default is omitted on output.

| Code | Meaning | If omitted |
|---|---|---|
| -1 | APP: entity name (changes each time the drawing is opened) | not omitted |
| 0 | entity type | not omitted |
| 5 | handle | not omitted |
| 102 `{application_name` ... 102 `}` | optional application-defined group (codes inside are application defined) | no default |
| 102 `{ACAD_REACTORS` / 330 owner dictionary handle / 102 `}` | persistent reactors group, only if reactors are attached | no default |
| 102 `{ACAD_XDICTIONARY` / 360 hard-owner handle / 102 `}` | extension dictionary group | no default |
| 330 | soft-pointer handle of the **owner BLOCK_RECORD** | not omitted |
| 100 | subclass marker `AcDbEntity` | not omitted |
| 67 | absent or 0: model space; **1: paper space** | 0 |
| 410 | APP: layout tab name | not omitted |
| 8 | layer name | not omitted |
| 6 | linetype name (only if not BYLAYER); `BYBLOCK` is a floating linetype | BYLAYER |
| 347 | hard-pointer handle of the material object (only if not BYLAYER) | BYLAYER |
| 62 | color number (only if not BYLAYER): 0 = BYBLOCK (floating), 256 = BYLAYER, **negative = the layer is off** | BYLAYER |
| 370 | lineweight enum value (stored as a 16-bit integer) | not omitted |
| 48 | linetype scale | 1.0 |
| 60 | visibility: 0 visible, 1 invisible | 0 |
| 92 | number of bytes in the proxy graphics in the following 310 groups | no default |
| 310 | proxy graphics data (multiple lines, 256 characters max per line) | no default |
| 420 | 24-bit color value: lowest byte blue, middle byte green, third byte red, top byte 0 | no default |
| 430 | color name | no default |
| 440 | transparency value | no default |
| 390 | hard-pointer handle of the plot style object | no default |
| 284 | shadow mode: 0 casts and receives, 1 casts, 2 receives, 3 ignores | no default |

Codes 420, 430 and 440 are reserved by AcDbEntity: custom entities cannot use them for their own data. The other codes of an entity follow the second `100 AcDb<Entity>` marker; the manual lists them per type in the subskills.

Facts every entity reader needs:

- **An entity ends where the next `0` group begins.** Unknown entity types can be skipped by reading to the next `0`.
- The color given in 62 is an AutoCAD Color Index (ACI) unless a true-color 420 value is present (see [group-code-reference](../group-code-reference/SKILL.md)).
- Entity coordinates are WCS unless marked OCS; OCS is derived from the extrusion direction (210/220/230); see [ocs-and-arbitrary-axis](../ocs-and-arbitrary-axis/SKILL.md).
- Paper space entities carry `67 1`; they are written before model space entities (see [tables-and-blocks](../tables-and-blocks/SKILL.md)).
- A minimal LINE (the ENTITIES section needs nothing else for 2D geometry):

```text
  0
LINE
  8
0
 10
0.0
 20
0.0
 11
100.0
 21
50.0
```

## Which subskill?

| Need | Subskill |
|---|---|
| LINE, ARC, CIRCLE, ELLIPSE, POINT, SPLINE, RAY, XLINE, SOLID, TRACE, SHAPE | [lines-arcs-and-curves](lines-arcs-and-curves/SKILL.md) |
| LWPOLYLINE, POLYLINE, VERTEX, SEQEND, MLINE; bulge arcs; polyface meshes | [polylines-and-multilines](polylines-and-multilines/SKILL.md) |
| TEXT, MTEXT, ATTDEF, ATTRIB, TABLE; justification codes | [text-and-attributes](text-and-attributes/SKILL.md) |
| DIMENSION (all types), LEADER, TOLERANCE, MLEADER, MLEADERSTYLE; definition points | [dimensions-and-leaders](dimensions-and-leaders/SKILL.md) |
| HATCH: boundary paths, patterns, gradients | [hatches](hatches/SKILL.md) |
| INSERT (block references, arrays), VIEWPORT, IMAGE, UNDERLAY, WIPEOUT, OLE frames | [inserts-viewports-and-attachments](inserts-viewports-and-attachments/SKILL.md) |
| 3DFACE, 3DSOLID, BODY, REGION, SURFACE, MESH, HELIX, LIGHT, SUN, SECTION, proxy entities | [solids-surfaces-and-3d](solids-surfaces-and-3d/SKILL.md) |

Entity records here are *graphical* objects; non-graphical ones (dictionaries, layouts, styles) are in [objects](../objects/SKILL.md).

## Subskills

Read the one that matches your task:

- [lines-arcs-and-curves](lines-arcs-and-curves/SKILL.md): DXF group codes for LINE, ARC, CIRCLE, ELLIPSE, POINT, SPLINE (knots, control and fit points), RAY, XLINE, SOLID, TRACE and SHAPE entities. Use when reading or writing basic 2D or 3D geometry in a DXF file, converting lines, arcs, circles and splines, or interpreting start and end angles and ellipse parameters.
- [polylines-and-multilines](polylines-and-multilines/SKILL.md): DXF group codes for LWPOLYLINE (per-vertex bulge and widths), the POLYLINE, VERTEX and SEQEND sequence including 3D polylines, polygon meshes and polyface meshes, the bulge arc formula, and MLINE multilines. Use when reading or writing polylines, converting bulged segments to arcs, or handling polyface meshes.
- [text-and-attributes](text-and-attributes/SKILL.md): DXF group codes for TEXT (height, rotation, style and the 72/73 justification matrix), MTEXT (attachment point, 250-character chunks, columns, background fill), ATTDEF and ATTRIB attributes and the TABLE entity. Use when reading or writing text, aligning or justifying it, or attaching attribute values to block inserts.
- [dimensions-and-leaders](dimensions-and-leaders/SKILL.md): DXF group codes for the DIMENSION entity (all seven types, type flags in group 70, definition points per type, the dimension picture block named in group 2, style override xdata), LEADER, TOLERANCE, MLEADER and MLEADERSTYLE. Use when reading, rendering or writing dimensions and leaders in a DXF file.
- [hatches](hatches/SKILL.md): DXF group codes for the HATCH entity: solid, pattern and gradient fills, boundary paths made of polylines or line, arc, ellipse and spline edges, pattern definition lines, seed points and styles. Use when reading or writing hatched or filled regions in a DXF file, or extracting hatch outlines.
- [inserts-viewports-and-attachments](inserts-viewports-and-attachments/SKILL.md): DXF group codes for INSERT block references (scale, rotation, rectangular arrays, attributes-follow flag 66), VIEWPORT paper space windows with status flags, IMAGE and WIPEOUT raster entities with clip boundaries, DWF and DGN UNDERLAY references and OLEFRAME and OLE2FRAME objects. Use when placing blocks, building paper space layouts, or reading image and underlay attachments in a DXF file.
- [solids-surfaces-and-3d](solids-surfaces-and-3d/SKILL.md): DXF group codes for 3D and rendering entities: 3DFACE, 3DSOLID, BODY and REGION (proprietary modeler data), SURFACE types, MESH subdivision meshes, HELIX, LIGHT, SUN, SECTION and proxy entities. Use when reading 3D faces, or when you need to recognise, preserve or skip solids, surfaces and other 3D entities in a DXF file.

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/01-common-group-codes-for-entities.md](references/ch06-entities-section-01-common-group-codes-for-entities.md)
