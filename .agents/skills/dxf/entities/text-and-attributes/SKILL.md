---
name: text-and-attributes
description: DXF group codes for TEXT (height, rotation, style and the 72/73 justification matrix), MTEXT (attachment point, 250-character chunks, columns, background fill), ATTDEF and ATTRIB attributes and the TABLE entity. Use when reading or writing text, aligning or justifying it, or attaching attribute values to block inserts.
---

# TEXT, MTEXT, ATTDEF, ATTRIB and TABLE

Group codes for single-line text, multiline text, block attributes (definitions and instances) and the table entity. Use it to read or write text content and placement, to interpret the justification codes, and to attach attribute values to INSERT entities. Common codes (handle, layer, color, ...) are in [entities](../SKILL.md); inserts and the 66 flag that announces attributes are in [inserts-viewports-and-attachments](../inserts-viewports-and-attachments/SKILL.md).

## TEXT

Subclass marker `100 AcDbText` appears **twice**: before the first group and again before the vertical justification (73).

| Code | Meaning |
|---|---|
| 39 | thickness (optional, default 0) |
| 10, 20, 30 | first alignment point (OCS) |
| 40 | text height |
| 1 | the text string itself |
| 50 | text rotation (optional, default 0; degrees) |
| 41 | relative X scale factor, width (optional, default 1); also adjusted for fit-type text |
| 51 | oblique angle (optional, default 0) |
| 7 | text style name (optional, default STANDARD) |
| 71 | generation flags (optional, default 0): 2 backward (mirrored in X), 4 upside down (mirrored in Y) |
| 72 | horizontal justification (integer, optional, default 0): 0 left, 1 center, 2 right, 3 aligned, 4 middle, 5 fit (3-5 only if vertical alignment is 0) |
| 11, 21, 31 | second alignment point (OCS, optional): meaningful only if 72 or 73 is nonzero |
| 210, 220, 230 | extrusion direction (optional) |
| 73 | vertical justification (integer, optional, default 0): 0 baseline, 1 bottom, 2 middle, 3 top |

How 72 (columns) and 73 (rows) combine:

| 73 \ 72 | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 3 (top) | TLeft | TCenter | TRight | | | |
| 2 (middle) | MLeft | MCenter | MRight | | | |
| 1 (bottom) | BLeft | BCenter | BRight | | | |
| 0 (baseline) | Left | Center | Right | Aligned | Middle | Fit |

If 72 and/or 73 are nonzero, the **first alignment point is ignored** and AutoCAD recomputes it from the second alignment point and the size of the string (after applying the text style); if both are zero or missing the second alignment point is meaningless. So for justified text write the anchor in 11/21/31 and keep 10/20/30 as a placeholder.

```text
  0
TEXT
  8
0
 10
5.0
 20
5.0
 30
0.0
 40
2.5
  1
Hello
```

## MTEXT

`100 AcDbMText`.

| Code | Meaning |
|---|---|
| 10, 20, 30 | insertion point |
| 40 | nominal (initial) text height |
| 41 | reference rectangle width |
| 46 | defined annotation height (seen in the embedded form inside attributes) |
| 71 | attachment point: 1 top left, 2 top center, 3 top right, 4 middle left, 5 middle center, 6 middle right, 7 bottom left, 8 bottom center, 9 bottom right |
| 72 | drawing direction: 1 left to right, 3 top to bottom, 5 by style |
| 1 | text string. Up to 250 characters; longer strings are cut into **250-character chunks** written as one or more `3` groups, the **last chunk always in a `1` group** with fewer than 250 characters |
| 3 | additional text, always 250-character chunks (optional) |
| 7 | text style name (STANDARD if not provided) |
| 210, 220, 230 | extrusion direction (optional) |
| 11, 21, 31 | X-axis direction vector (WCS). A code 50 rotation (radians) supplied in DXF input is converted into this vector; if both are given the last one wins |
| 42 | horizontal width of the characters (read-only, always ≤ 41, ignored if supplied) |
| 43 | vertical height of the mtext (read-only, ignored if supplied) |
| 50 | rotation angle in **radians** |
| 73 | line spacing style: 1 at least, 2 exact |
| 44 | line spacing factor: percentage of default (3-on-5) spacing, 0.25 to 4.00 |
| 90 | background fill: 0 off, 1 use background fill color, 2 use drawing window color |
| 63 | background fill color (color index); used when 90 is 1 |
| 420-429 / 430-439 | background color as RGB / as color name |
| 45 | fill box scale (how much border surrounds the text) |
| 441 | background fill transparency (not implemented) |
| 75, 76, 78, 79, 48, 49, 50 | columns: column type, column count, column flow reversed, column autoheight, column width, column gutter, column heights (50 is followed by a count and then the heights) |

Xdata with application ID `DCO15` may follow (dbConnect). Inline formatting codes inside the string are not described in this reference.

## ATTDEF and ATTRIB

Attribute definitions live in a block definition; an ATTRIB carries the value on an INSERT. Both start with `100 AcDbText` and the TEXT fields (`39`, `10`, `40`, `1`, `50`, `41`, `51`, `7`, `71`, `72`, `11`, `210`; 73 becomes **74** for vertical justification), then `100 AcDbAttributeDefinition` / `100 AcDbAttribute`:

| Code | Meaning |
|---|---|
| 280 | version number (0 = 2010) |
| 3 | prompt string (ATTDEF only) |
| 2 | tag string (cannot contain spaces) |
| 70 | flags: 1 invisible, 2 constant, 4 verification required on input, 8 preset (no prompt during insertion) |
| 73 | field length (optional, not currently used) |
| 74 | vertical text justification (optional, default 0; same codes as TEXT 73) |
| 280 | lock position flag (locks the position within the block reference) |
| 1 | the value: default value in ATTDEF; **current value in ATTRIB** |

If 72 and/or 74 are nonzero the first alignment point (10) is ignored and recomputed from the second (11); if they are zero or missing the second is meaningless. In ATTRIB, 11/21/31 is present only if 72 or 74 is present and nonzero, and 210 only if the extrusion is not parallel to the WCS Z axis.

Multiline attributes (2010 and later) append `100 AcDbXrecord` groups: `280` duplicate record cloning flag (1 keep existing), `70` MText flag (2 multiline attribute, 4 constant multiline attribute definition), `70` isReallyLocked (0/1), `70` number of secondary attributes or attribute definitions with `340` hard-pointer handles for each, then the alignment point (`10`), current annotation scale (`40`), tag (`2`), and an **embedded MTEXT description** (entity name MTEXT, with its own `100 AcDbEntity`, layer, and the MTEXT codes above). Simple one-line attributes do not use any of this.

To place attributes on an INSERT: the INSERT carries `66 1`, is followed by its ATTRIB entities and then a `SEQEND` (see [polylines-and-multilines](../polylines-and-multilines/SKILL.md)).

## TABLE (entity `ACAD_TABLE`)

A table is a block reference with extra data: it has `100 AcDbBlockReference` (`2` block name; an anonymous block name begins with `*T`; `10, 20, 30` insertion point) and then `100 AcDbTable`. Proxy graphics: `92` byte count and `310` data on the entity part. This entity is an advanced annotation object; most writers either draw tables from lines and text or use its block. Codes in `AcDbTable`:

| Group | Codes |
|---|---|
| Header | `280` data version (0 = 2010); `342` handle of the TABLESTYLE object; `343` handle of the owning BLOCK record; `11, 21, 31` horizontal direction vector; `90` table value flag; `91` number of rows; `92` number of columns; `93`, `94`, `95`, `96` override flags (general, border color, border lineweight, border visibility) |
| Sizes | `141` row height (one per row); `142` column height (one per column; the manual says "height" for columns) |
| Per cell (repeated, one value per cell) | `171` cell type (1 text, 2 block); `172` cell flag; `173` merged value; `174` autofit flag; `175` border width and `176` border height (merged cells only); `91` override flag; `178` virtual edge flag; `145` rotation; `344` handle of a FIELD object (text cells; when set, the text strings are ignored); `1` text string, up to 250 characters per `1`/`2` chunk (text cells; the **last chunk is the `1`**); `340` handle of the block table record, `144` block scale, `179` number of attribute definitions with `331` soft-pointer and `300` text value per definition (block cells); `301`...`302`/`303` cell value block for the 2007+ form |
| Cell-level overrides | `7` text style; `140` text height; `170` alignment; `64` content color; `63` fill color; `69`, `65`, `66`, `68` true color of top, right, bottom, left border; `279`, `275`, `276`, `278` lineweight of top, right, bottom, left border; `283` fill color on; `289`, `285`, `286`, `288` visibility of top, right, bottom, left border |
| Table-level overrides | `70` flow direction; `40`, `41` horizontal and vertical cell margin; `280` title suppressed; `281` header row suppressed; `7`, `140`, `170`, `63`, `64`, `65`, `66`, `68`, `69` as above (one entry per cell type); `283` background color enabled (0/1); `274`-`279` lineweight and `284`-`289` visibility per border type; `97`, `98`, `4` row data type, unit type and format string for the standard/title/header row; `177` cell override flag (before 2007); `92` extended cell flags (2007+) |

A **virtual edge** (flag 178) exists when two cells share a grid line: one edge is real and the other points to it, and both have the same color, lineweight and visibility.

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/39-text.md](references/ch06-entities-section-39-text.md)
- [ch06-entities-section/24-mtext.md](references/ch06-entities-section-24-mtext.md)
- [ch06-entities-section/06-attdef.md](references/ch06-entities-section-06-attdef.md)
- [ch06-entities-section/07-attrib.md](references/ch06-entities-section-07-attrib.md)
- [ch06-entities-section/38-table.md](references/ch06-entities-section-38-table.md)
