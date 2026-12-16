---
name: dimensions-and-leaders
description: DXF group codes for the DIMENSION entity (all seven types, type flags in group 70, definition points per type, the dimension picture block named in group 2, style override xdata), LEADER, TOLERANCE, MLEADER and MLEADERSTYLE. Use when reading, rendering or writing dimensions and leaders in a DXF file.
---

# DIMENSION, LEADER, TOLERANCE, MLEADER and MLEADERSTYLE

Group codes for dimension entities (all seven types), style overrides, leaders, feature-control frames and multileaders. Use it to read, write or render dimensions. **To draw a dimension you can render the anonymous block named in group 2**: it holds the lines, arrows and text that make up the dimension picture. The definition points describe it semantically (for recomputing or editing). Common entity codes are in [entities](../SKILL.md); the dimension style table (named style, `$DIM*`) is in [dimstyles-views-and-ucs](../../tables-and-blocks/dimstyles-views-and-ucs/SKILL.md).

## DIMENSION: codes common to all types

Subclass marker `100 AcDbDimension`, then a type-specific subclass marker.

| Code | Meaning |
|---|---|
| 280 | version number (0 = 2010) |
| 2 | **name of the block that contains the entities that make up the dimension picture** |
| 10, 20, 30 | definition point (WCS) |
| 11, 21, 31 | middle point of the dimension text (OCS) |
| 70 | dimension type: integer 0-6 plus bit flags (see below) |
| 71 | attachment point: 1 top left, 2 top center, 3 top right, 4 middle left, 5 middle center, 6 middle right, 7 bottom left, 8 bottom center, 9 bottom right |
| 72 | text line-spacing style (optional): 1 or missing = at least, 2 = exact |
| 41 | text line-spacing factor (optional): 0.25 to 4.00 (percentage of the default 3-on-5 spacing) |
| 42 | actual measurement (optional, read-only) |
| 1 | dimension text entered by the user (optional). Null or `<>` draws the measurement; a single blank space `" "` suppresses the text; anything else is drawn as the text |
| 53 | rotation angle of the text away from its default orientation, the direction of the dimension line (optional) |
| 51 | horizontal direction for the dimension entity (optional): the negative of the angle between the OCS X axis and the UCS X axis, always in the XY plane of the OCS. It determines the text and line orientation of horizontal, vertical and rotated linear dimensions |
| 210, 220, 230 | extrusion direction (optional) |
| 3 | dimension style name |

**Dimension type (code 70):** the low part is one of `0` rotated, horizontal or vertical; `1` aligned; `2` angular (two lines); `3` diameter; `4` radius; `5` angular 3-point; `6` ordinate. Bits added to it: `32` the block in group 2 is referenced by this dimension only (always set in R13 and later); `64` ordinate type is X-type (only with 6; unset = Y-type); `128` the text sits at a user-defined position rather than the default. So an aligned dimension is usually written as 33.

Which points are WCS and which OCS: groups `(10,20,30)`, `(13,23,33)`, `(14,24,34)`, `(15,25,35)` are 3D **WCS** points; `(11,21,31)`, `(12,22,32)`, `(16,26,36)` are 3D **OCS** points.

Overrides: xdata of application `ACAD` follows a dimension, leader or tolerance when dimension variables are overridden. It contains `1000 DSTYLE`, `1002 {`, then pairs of `1070 <DIMSTYLE group code>`, `1070 <value>` (e.g. `1070 177`, `1070 3` overrides DIMCLRE to 3; `1070 71`, `1070 1` overrides DIMTOL to 1), then `1002 }`. The DIMSTYLE group codes are listed in [dimstyles-views-and-ucs](../../tables-and-blocks/dimstyles-views-and-ucs/SKILL.md).

## Codes per type

| Type | Subclass markers | Additional codes |
|---|---|---|
| Aligned | `100 AcDbAlignedDimension` | `12,22,32` insertion point for clones (baseline and continue; OCS); `13,23,33` and `14,24,34` definition points (WCS) |
| Linear / rotated | `100 AcDbAlignedDimension`, then `100 AcDbRotatedDimension` | same as aligned plus `50` angle of the rotated, horizontal or vertical dimension; `52` oblique angle (optional): added to the rotation (50) it gives the angle of the extension lines |
| Radius / diameter | `100 AcDbRadialDimension` or `100 AcDbDiametricDimension` | `15,25,35` definition point (WCS); `40` leader length |
| Angular (two lines or three points) | `100 AcDb3PointAngularDimension` | `13,23,33`, `14,24,34`, `15,25,35` definition points (WCS); `16,26,36` point defining the dimension arc (OCS) |
| Ordinate | `100 AcDbOrdinateDimension` | `13,23,33` and `14,24,34` definition points (WCS) |

**Meaning of the definition points per type** (from the manual's figures):

| Type | Points |
|---|---|
| Linear, rotated, aligned | `13` first extension line origin; `14` second extension line origin; `10` dimension line location; `11` text midpoint |
| Diameter | `15` first point on the circle or arc, `10` the point opposite it, `11` text midpoint |
| Radius | `15` point on the circle or arc, `10` its center, `11` text midpoint |
| Angular, two lines | `13`-`14` endpoints of the first line, `10`-`15` endpoints of the second; `16` dimension arc location; `11` text midpoint |
| Angular, three points | `15` vertex; `13` and `14` endpoints of the extension lines; `10` dimension arc location; `11` text midpoint |
| Ordinate | `13` feature location; `14` leader endpoint; `10` origin of the UCS current when the dimension was created; `11` text midpoint |

## LEADER

`100 AcDbLeader`.

| Code | Meaning |
|---|---|
| 3 | dimension style name |
| 71 | arrowhead flag: 0 disabled, 1 enabled |
| 72 | path type: 0 straight line segments, 1 spline |
| 73 | creation flag (default 3): 0 with text annotation, 1 with tolerance annotation, 2 with block reference annotation, 3 without annotation |
| 74 | hookline direction: 0 opposite the horizontal vector, 1 same direction as the horizontal vector (see 75 and 211) |
| 75 | hookline flag: 0 none, 1 has a hookline |
| 40, 41 | text annotation height and width |
| 76 | number of vertices (ignored for OPEN) |
| 10, 20, 30 | vertex coordinates, one entry per vertex |
| 77 | color to use if the leader's DIMCLRD is BYBLOCK |
| 340 | hard reference to the annotation (mtext, tolerance or insert entity) |
| 210, 220, 230 | normal vector |
| 211, 221, 231 | the "horizontal" direction for the leader |
| 212, 222, 232 | offset of the last leader vertex from the block reference insertion point |
| 213, 223, 233 | offset of the last leader vertex from the annotation placement point |

## TOLERANCE (feature control frame)

`100 AcDbFcf`; `3` dimension style name; `10,20,30` insertion point (WCS); `1` string with the visual representation of the tolerance; `210,220,230` extrusion direction (optional); `11,21,31` X-axis direction vector (WCS).

## MLEADER and MLEADERSTYLE

Multileaders are described as flat lists of (code, name) pairs, grouped here as the manual groups them. Values for the enumerated settings are not given in this reference, so read them as opaque unless you know AutoCAD's own enums.

- **Common MLEADER codes:** `340` leader style id; `90` property override flag; `170` leader line type; `91` leader line color; `341` leader line type id; `171` leader line weight; `290` enable landing; `291` enable dogleg; `41` dogleg length; `342` arrowhead id; `42` arrowhead size; `172` content type; `343` text style id; `173` text left attachment type; `95` text right attachment type; `174` text angle type; `175` text alignment type; `92` text color; `292` enable frame text; `344` block content id; `93` block content color; `10` block content scale; `43` block content rotation; `176` block content connection type; `293` enable annotation scale; `94` arrowhead index; `345` arrowhead id; `330` block attribute id; `177` block attribute index; `44` block attribute width; `302` block attribute text string; `294` text direction negative; `178` text align in IPE; `179` text attachment point; `271` text attachment direction for MText (0 horizontal, 1 vertical); `272` bottom text attachment direction (9 center, 10 underline and center); `273` top text attachment direction (9 center, 10 overline and center).
- **Context data:** `40` content scale; `10,20,30` content base position; `41` text height; `140` arrowhead size; `145` landing gap; `290` has MText; `304` default text contents; `11,21,31` text normal direction; `340` text style id; `12,22,32` text location; `13,23,33` text direction; `42` text rotation; `43` text width; `44` text height; `45` text line spacing factor; `170` line spacing style; `90` text color; `171` text attachment; `172` flow direction; `91` background color; `141` background scale factor; `92` background transparency; `291`, `292` background color / fill on; `173` column type; `293` use text auto height; `142` column width; `143` gutter width; `294` column flow reversed; `144` column height; `295` use word break; `296` has block; `341` block content id; `14,24,34` block normal direction; `15,25,35` block position; `16` block scale; `46` block rotation; `93` block color; `47` block transformation matrix; `110`, `111`, `112` leader plane origin and X and Y axes; `297` plane normal reversed.
- **Leader node:** `290` has set last leader line point; `291` has set dogleg vector; `10,20,30` last leader line point; `11,21,31` dogleg vector; `12,22,32` break start point; `13,23,33` break end point; `90` leader branch index; `40` dogleg length.
- **Leader line:** `10,20,30` vertex; `90` break point index; `11,21,31` break start point; `12,22,32` break end point; `91` leader line index.
- **MLEADERSTYLE** (also an object type; see [styles-materials-and-rendering](../../objects/styles-materials-and-rendering/SKILL.md)): `170` content type; `171` and `172` draw order types; `90` max leader segment points; `40` and `41` first and second segment angle constraints; `173` leader line type; `91` line color; `340` line type id; `92` line weight; `290` enable landing; `42` landing gap; `291` enable dogleg; `43` dogleg length; `3` style description; `341` arrowhead id; `44` arrowhead size; `300` default MText contents; `342` text style id; `174` and `178` text left and right attachment type; `175` text angle type; `176` text alignment type; `93` text color; `45` text height; `292` enable frame text; `297` text align always left; `46` align space; `343` block content id; `94` block content color; `47`, `49`, `140` block scale X, Y, Z; `293` enable block scale; `141` block rotation; `294` enable block rotation; `177` block connection type; `142` scale; `295` overwrite property value; `296` is annotative; `143` break gap size; `271`, `272`, `273` text attachment directions as in MLEADER.

The manual lists MLEADER codes without their nesting or order, so a reader cannot rely on this reference alone to rebuild the leader geometry; the leader line vertices (`10,20,30` in the leader line group) and the text location are the parts a simple renderer needs.

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/10-dimension.md](references/ch06-entities-section-10-dimension.md)
- [ch06-entities-section/16-leader.md](references/ch06-entities-section-16-leader.md)
- [ch06-entities-section/40-tolerance.md](references/ch06-entities-section-40-tolerance.md)
- [ch06-entities-section/23-mleader.md](references/ch06-entities-section-23-mleader.md)
- [ch06-entities-section/22-mleaderstyle.md](references/ch06-entities-section-22-mleaderstyle.md)
