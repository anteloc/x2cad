---
name: tables-and-blocks
description: 'DXF TABLES and BLOCKS sections: the nine symbol tables (APPID, BLOCK_RECORD, DIMSTYLE, LAYER, LTYPE, STYLE, UCS, VIEW, VPORT) with their header and entry codes, codes common to all table entries, and block definitions with the BLOCK and ENDBLK records, block type flags, base point, *Model_Space and *Paper_Space blocks. Use when reading or writing layers, linetypes, text styles, dimension styles, views, viewports or block definitions in a DXF file.'
---

# TABLES and BLOCKS Sections

How the nine symbol tables (APPID, BLOCK_RECORD, DIMSTYLE, LAYER, LTYPE, STYLE, UCS, VIEW, VPORT) and the BLOCKS section are structured: table headers, the codes shared by all table entries, and the BLOCK / ENDBLK records that wrap block definitions. Use it when reading or writing any table or block definition; the per-table codes are in the two subskills.

## Symbol tables

Each table is `0 TABLE`, `2 <name>`, `5 <handle>`, `100 AcDbSymbolTable`, `70 <max entries>`, then its entries, then `0 ENDTAB`. The table name is uppercase (APPID, BLOCK_RECORD, DIMSTYLE, LAYER, LTYPE, STYLE, UCS, VIEW, VPORT).

- The order of tables may change, but **LTYPE always precedes LAYER**.
- Deleted items are not written, so **fewer entries may follow than the `70` count says**; use it only to size an array, never as a loop count (read until `ENDTAB`).
- Each entry is `0 <table name>`, `2 <entry name>`, `70 <flags>` and further groups defined per table. Tables and entries are database objects, so a handle is present.
- **DIMSTYLE uses group code `105` for its handle**, not `5` (the only exception).
- VPORT is unique: it can hold several entries with the same name (a multiple-viewport configuration). The active configuration entries are all named `*ACTIVE`.

### Codes common to all tables (the TABLE record)

| Code | Meaning |
|---|---|
| -1 | APP: entity name (changes each time the drawing is opened) |
| 0 | `TABLE` |
| 2 | table name |
| 5 | handle |
| 102 `{ACAD_XDICTIONARY` ... 360 ... 102 `}` | optional: extension dictionary (hard owner handle in 360); only when persistent reactors are attached |
| 330 | soft-pointer handle of the owner object |
| 100 | `AcDbSymbolTable` |
| 70 | maximum number of entries |

### Codes common to all table entries

| Code | Meaning |
|---|---|
| -1 | APP: entity name (changes each time the drawing is opened) |
| 0 | entity type (= table name) |
| 5 | handle (all except DIMSTYLE) |
| 105 | handle (DIMSTYLE only) |
| 102 `{application_name` ... 102 `}` | optional application-defined group (codes inside are application defined) |
| 102 `{ACAD_REACTORS` / 330 owner dictionary handle / 102 `}` | optional persistent reactors |
| 102 `{ACAD_XDICTIONARY` / 360 / 102 `}` | optional extension dictionary |
| 330 | soft-pointer handle of the owner object |
| 100 | `AcDbSymbolTableRecord` (then the table-specific subclass marker) |

**Standard flag values (code 70) shared by all entries:** 16 = externally dependent on an xref; 32 = with bit 16, the xref has been resolved; 64 = referenced by at least one entity when last edited (a hint for AutoCAD commands; readers can ignore it and writers need not set it).

## Which table holds what

| Table | Entry holds | Subskill |
|---|---|---|
| APPID | names of applications registered for extended data (1001) | [layers-linetypes-and-text-styles](layers-linetypes-and-text-styles/SKILL.md) |
| BLOCK_RECORD | one record per block; links to the layout, insertion units, preview | [layers-linetypes-and-text-styles](layers-linetypes-and-text-styles/SKILL.md) |
| LAYER | name, color (negative = off), linetype, flags, lineweight | [layers-linetypes-and-text-styles](layers-linetypes-and-text-styles/SKILL.md) |
| LTYPE | dash/dot/space patterns, with embedded text or shapes | [layers-linetypes-and-text-styles](layers-linetypes-and-text-styles/SKILL.md) |
| STYLE | text style: font files, height, width factor, oblique angle | [layers-linetypes-and-text-styles](layers-linetypes-and-text-styles/SKILL.md) |
| DIMSTYLE | the `$DIM*` settings for a named dimension style | [dimstyles-views-and-ucs](dimstyles-views-and-ucs/SKILL.md) |
| UCS | named user coordinate system | [dimstyles-views-and-ucs](dimstyles-views-and-ucs/SKILL.md) |
| VIEW | named view | [dimstyles-views-and-ucs](dimstyles-views-and-ucs/SKILL.md) |
| VPORT | viewport configuration (the `*ACTIVE` entries override header view variables) | [dimstyles-views-and-ucs](dimstyles-views-and-ucs/SKILL.md) |

A minimal drawing needs only a LAYER table when layers other than `0` are used, an LTYPE table before it when linetypes other than CONTINUOUS are used, and STYLE when text styles are named; layers used by entities but missing from the table are created automatically (color 7, CONTINUOUS). See [file-format](../file-format/SKILL.md).

## BLOCKS section

Holds every block definition, including anonymous blocks made by HATCH and associative dimensioning. The entities inside use the same format as in ENTITIES (see [entities](../entities/SKILL.md)), placed between a `BLOCK` and an `ENDBLK` record.

- **Definitions are never nested** (no BLOCK inside another BLOCK-ENDBLK pair), but a definition may contain INSERT entities that reference other blocks.
- **External references** are written as block definitions that also carry a path and file name string (code 1).
- The block table handle, any xdata and persistent reactors follow the BLOCK record.
- The UCS in effect when a block was defined becomes the WCS for all its entities, with the origin shifted to the **base point** (code 10); entity data is already translated to this frame.
- **Three empty definitions always exist:** `*Model_Space`, `*Paper_Space` (first paper space layout), `*Paper_Space0` (second); further layouts are `*Paper_Space1` and so on.
- Model space and paper space entities are no longer interleaved: **all paper space entities are written first, then the model space entities**; the flag is group code **67** (see [entities](../entities/SKILL.md) common codes).

### BLOCK record

```text
  0  BLOCK
  5  <handle>
330  <owner handle>
100  AcDbEntity
  8  <layer>
100  AcDbBlockBegin
  2  <block name>
 70  <block-type flags>
 10  <base X>    20 <base Y>    30 <base Z>
  3  <block name>
  1  <xref path name>        (xrefs only)
  4  <description>           (optional)
```

Block-type flags (code 70, combine bits): 0 none; 1 anonymous block (hatching, associative dimensioning, other internal operations or an application); 2 has non-constant attribute definitions (not set if any attribute definition is constant or there are none); 4 external reference (xref); 8 xref overlay; 16 externally dependent; 32 resolved xref or dependent of an xref (ignored on input); 64 referenced external reference (ignored on input). Optional 102 groups (`{ACAD_REACTORS` etc.) may follow the handle.

### ENDBLK record

`0 ENDBLK`, `5` handle, optional 102 groups, `330` owner handle, `100 AcDbEntity`, `8` layer, `100 AcDbBlockEnd`.

## Subskills

Read the one that matches your task:

- [layers-linetypes-and-text-styles](layers-linetypes-and-text-styles/SKILL.md): DXF LAYER, LTYPE, STYLE, APPID and BLOCK_RECORD symbol table entries: layer flags, color (negative means off), linetype and lineweight, linetype dash/space pattern elements with embedded text or shapes, text style font files, width factor and oblique angle, registered application names for xdata, and block records with layout link and insertion units. Use when writing or reading layer, linetype or text style definitions in a DXF file.
- [dimstyles-views-and-ucs](dimstyles-views-and-ucs/SKILL.md): DXF DIMSTYLE, UCS, VIEW and VPORT symbol table entries: dimension style group codes for every dimension variable (DIMSCALE, DIMTXT, DIMASZ, ...), user coordinate systems with orthographic origins, named views with camera and render mode, and viewport configurations including the *ACTIVE entries. Use when reading or writing dimension styles, named UCS or views, or when you need the saved view of a DXF drawing.

## Source docs

Verbatim copies, for details not covered above:

- [ch04-tables-section/01-symbol-table-group-codes.md](references/ch04-tables-section-01-symbol-table-group-codes.md)
- [ch04-tables-section/02-common-symbol-table-group-codes.md](references/ch04-tables-section-02-common-symbol-table-group-codes.md)
- [ch05-blocks-section/01-blocks-section-group-codes.md](references/ch05-blocks-section-01-blocks-section-group-codes.md)
- [ch05-blocks-section/02-block.md](references/ch05-blocks-section-02-block.md)
- [ch05-blocks-section/03-endblk.md](references/ch05-blocks-section-03-endblk.md)
