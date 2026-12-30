# Common Entity Codes and Basic Geometry

Use this to read or write simple 2D/3D geometry. Every entity starts with the common codes, followed by its own subclass marker and codes. The common table, with the value used when a code is omitted, is `references/docs/ch06-entities-section-01-common-group-codes-for-entities.md`.

## Common codes (every entity)

| Code | Meaning | If omitted |
|---|---|---|
| 0 | entity type (`LINE`…) | required |
| 5 | handle | required |
| 102 groups | `{ACAD_REACTORS` (330s) / `{ACAD_XDICTIONARY` (360) / application groups | — |
| 330 | owner: the BLOCK_RECORD of model space, a layout, or a block | required |
| 100 | `AcDbEntity` | required |
| 67 | 1 = paper space | 0 (model) |
| 8 | layer | required |
| 6 | linetype | BYLAYER |
| 62 | color: 0 BYBLOCK, 256 BYLAYER, negative = layer off | BYLAYER |
| 370 | lineweight | — |
| 48 | linetype scale | 1.0 |
| 60 | 1 = invisible | 0 |
| 420 / 430 / 440 | true color 0x00RRGGBB, color name, transparency | — |
| 347, 390, 284 | material, plot style, shadow mode | — |

- **Drive the reader with a switch on the code**, because the manual warns that order can change.
- A value equal to its default is omitted on output, so apply the defaults on input.
- Proxy graphics come as 92 (byte count) plus 310 chunks.

## The entities

| Entity | Subclass | Codes |
|---|---|---|
| LINE | AcDbLine | 10/20/30 start, 11/21/31 end (**WCS**), 39 thickness, 210 extrusion |
| POINT | AcDbPoint | 10 location (WCS), 39, 210, 50 X-axis angle used for `$PDMODE` display |
| CIRCLE | AcDbCircle | 10 center (**OCS**), 40 radius, 39, 210 |
| ARC | AcDbCircle + AcDbArc | 10 center (**OCS**), 40 radius, **50 start / 51 end angle in degrees**, 39, 210 |
| ELLIPSE | AcDbEllipse | 10 center (**WCS**), 11 **major-axis endpoint relative to the center**, 40 minor/major ratio, **41/42 start/end parameter** (0 and 2π for a full ellipse), 210 |
| SPLINE | AcDbSpline | 70 flags (1 closed, 2 periodic, 4 rational, 8 planar, 16 linear), 71 degree, 72/73/74 knot/control/fit counts, 40 knots, 41 weights, 10 control points, 11 fit points, 12/13 tangents, 42–44 tolerances, 210 normal |
| RAY / XLINE | AcDbRay / AcDbXline | 10 start or base point, **11 unit direction vector** (WCS) |
| SOLID / TRACE | AcDbTrace | 10–13 four corners, 39, 210. **If three corners are given, the fourth equals the third.** TRACE states OCS, SOLID gives no system |
| SHAPE | AcDbShape | 10 insertion (WCS), 40 size, 2 shape name, 50 rotation, 41 X scale, 51 oblique, 39, 210 |
| HELIX | spline data + AcDbHelix | 10 axis base, 11 start, 12 axis vector, 40 radius, 41 turns, 42 turn height, 290 handedness (1 right), 280 constraint |

- **Pitfalls for converters:**
  - CIRCLE and ARC centers are in the **OCS** of their extrusion (210). With an extrusion other than 0,0,1, convert using the arbitrary axis algorithm (OCS topic). LINE, POINT and ELLIPSE are already in WCS.
  - The manual doesn't state the ARC direction. AutoCAD draws arcs **counterclockwise** from 50 to 51 around the extrusion axis. This convention isn't documented in this reference.
  - **SOLID corners zig-zag:** draw the outline 1-2-4-3, not 1-2-3-4. This is common knowledge about the SOLID entity, not stated in this manual.
  - ELLIPSE 41/42 are **parameters, not angles**. The usual reading, not spelled out in this manual: a point is center + cos(t)·major + sin(t)·minor, where minor = ratio × major turned 90° about the extrusion.
- Pages: `references/docs/ch06-entities-section-18-line.md`, `references/docs/ch06-entities-section-27-point.md`, `references/docs/ch06-entities-section-09-circle.md`, `references/docs/ch06-entities-section-05-arc.md`, `references/docs/ch06-entities-section-11-ellipse.md`, `references/docs/ch06-entities-section-35-spline.md`, `references/docs/ch06-entities-section-29-ray.md`, `references/docs/ch06-entities-section-46-xline.md`, `references/docs/ch06-entities-section-34-solid.md`, `references/docs/ch06-entities-section-41-trace.md`, `references/docs/ch06-entities-section-33-shape.md` and `references/docs/ch06-entities-section-13-helix.md`.

## Source docs

- `references/docs/ch06-entities-section-01-common-group-codes-for-entities.md`
- `references/docs/ch06-entities-section-18-line.md`
- `references/docs/ch06-entities-section-27-point.md`
- `references/docs/ch06-entities-section-09-circle.md`
- `references/docs/ch06-entities-section-05-arc.md`
- `references/docs/ch06-entities-section-11-ellipse.md`
- `references/docs/ch06-entities-section-35-spline.md`
- `references/docs/ch06-entities-section-29-ray.md`
- `references/docs/ch06-entities-section-46-xline.md`
- `references/docs/ch06-entities-section-34-solid.md`
- `references/docs/ch06-entities-section-41-trace.md`
- `references/docs/ch06-entities-section-33-shape.md`
- `references/docs/ch06-entities-section-13-helix.md`
