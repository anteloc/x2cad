# Dimensions, Leaders, Tolerances and Multileaders

Use this to read, write or render dimensions. **To draw a dimension, render the block named in group 2**. The manual calls it "the block that contains the entities that make up the dimension picture": its lines, arrows and text. The definition points describe the dimension semantically. Everything is in `references/docs/ch06-entities-section-10-dimension.md`.

## Codes all dimensions share

`100 AcDbDimension` takes these codes:

| Code | Meaning |
|---|---|
| 280 | version |
| **2** | the anonymous block holding the picture |
| 10 | definition point (WCS) |
| 11 | text middle point (OCS) |
| **70** | type, 0–6: 0 rotated, horizontal or vertical; 1 aligned; 2 angular; 3 diameter; 4 radius; 5 angular 3-point; 6 ordinate. Bits are added: **32** block used by this dimension only (always set since R13), **64** ordinate X-type, **128** text placed by the user |
| 71 | text attachment point 1–9 |
| 72/41 | text line spacing |
| 42 | actual measurement (read-only) |
| 1 | override text: empty or `<>` shows the measurement, `" "` hides the text |
| 53 | text rotation |
| 51 | horizontal direction |
| 3 | DIMSTYLE name |
| 210 | extrusion |

- **Decode the type as `70 & 7`.** Don't compare 70 with 0–6, because bit 32 is nearly always set.
- Points **10, 13, 14 and 15 are WCS**, while 11, 12 and 16 are **OCS**.

## Per type

| Type | Subclass markers | Points |
|---|---|---|
| Aligned | AcDbAlignedDimension | 13 and 14 extension line origins, 10 dimension line location, 12 clone insertion point |
| Linear / rotated | AcDbAlignedDimension + AcDbRotatedDimension | as aligned, plus 50 angle and 52 oblique |
| Radius / diameter | AcDbRadialDimension / AcDbDiametricDimension | 15 point on the curve, 10 center (radius) or the opposite point (diameter), 40 leader length |
| Angular (2 lines, 3 points) | AcDb3PointAngularDimension (the only angular subclass this page shows) | 13, 14, 15 and 10 as lines or vertex, 16 arc location |
| Ordinate | AcDbOrdinateDimension | 13 feature, 14 leader end, 10 UCS origin |

The transcription table at the end of the dimension page lists, per type, what each point is, as drawn in the manual's figures.

## Style overrides

Overrides travel as xdata on the dimension, leader or tolerance:

```text
1001 ACAD / 1000 DSTYLE / 1002 { / 1070 <DIMSTYLE code> / 1070 <value> / … / 1002 }
```

For example, `1070 177 / 1070 3` sets DIMCLRE. The DIMSTYLE codes are listed in the tables topic. See "Dimension Style Overrides" in the dimension page.

## LEADER (`references/docs/ch06-entities-section-16-leader.md`)

`100 AcDbLeader` takes these codes:

- 3 style;
- 71 arrowhead (0 off, 1 on);
- 72 path (0 straight, 1 spline);
- 73 annotation kind (0 text, 1 tolerance, 2 block, 3 none);
- 74/75 hookline;
- 40/41 annotation size;
- 76 vertex count, then **10/20/30 per vertex**;
- 77 color when DIMCLRD is BYBLOCK;
- 340 annotation (MTEXT, TOLERANCE or INSERT);
- 210 normal, 211 horizontal direction, 212/213 offsets.

## TOLERANCE (`references/docs/ch06-entities-section-40-tolerance.md`)

`100 AcDbFcf` takes 3 style, 10 insertion (WCS), **1 the frame as a formatted string**, 210 and 11 X direction.

## MLEADER and MLEADERSTYLE

Pages: `references/docs/ch06-entities-section-23-mleader.md` and `references/docs/ch06-entities-section-22-mleaderstyle.md`.

- The manual lists the codes in groups: common, context data, leader node, leader line. It does not give the nesting markers or the order, and the enumerations are left undefined. Treat unknown values as opaque.
- For a simple rendering you need the leader-line **10/20/30 vertices**, the text location and contents (context data 12 and 304), and the arrowhead size.
- MLEADERSTYLE is also listed among the OBJECTS-section style objects.

## Source docs

- `references/docs/ch06-entities-section-10-dimension.md`
- `references/docs/ch06-entities-section-16-leader.md`
- `references/docs/ch06-entities-section-40-tolerance.md`
- `references/docs/ch06-entities-section-22-mleaderstyle.md`
- `references/docs/ch06-entities-section-23-mleader.md`
