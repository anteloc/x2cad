---
name: layers-linetypes-and-text-styles
description: 'DXF LAYER, LTYPE, STYLE, APPID and BLOCK_RECORD symbol table entries: layer flags, color (negative means off), linetype and lineweight, linetype dash/space pattern elements with embedded text or shapes, text style font files, width factor and oblique angle, registered application names for xdata, and block records with layout link and insertion units. Use when writing or reading layer, linetype or text style definitions in a DXF file.'
---

# LAYER, LTYPE, STYLE, APPID and BLOCK_RECORD Entries

The group codes of the five tables that most files need: layers, linetype patterns, text styles, registered application names and block records. Use it when writing or reading these table entries; codes shared by all entries (handle, 330 owner, 100 `AcDbSymbolTableRecord`, 70 xref bits 16/32/64) are in [tables-and-blocks](../SKILL.md).

## LAYER

Subclass marker `100 AcDbLayerTableRecord`.

| Code | Meaning |
|---|---|
| 2 | layer name |
| 70 | flags: 1 frozen; 2 frozen by default in new viewports; 4 locked; 16, 32, 64 xref bits |
| 62 | color number; **negative means the layer is off** |
| 6 | linetype name |
| 290 | plotting flag; 0 = do not plot this layer |
| 370 | lineweight enum value |
| 390 | hard-pointer handle of the PlotStyleName object |
| 347 | hard-pointer handle of the Material object |

Xref-dependent layers are output by SAVEAS with the linetype name always `CONTINUOUS`. Example (red, continuous layer `WALLS`):

```text
  0
LAYER
  5
10
100
AcDbSymbolTableRecord
100
AcDbLayerTableRecord
  2
WALLS
 70
0
 62
1
  6
CONTINUOUS
```

## LTYPE

Subclass marker `100 AcDbLinetypeTableRecord`.

| Code | Meaning |
|---|---|
| 2 | linetype name |
| 70 | flags (xref bits 16/32/64) |
| 3 | descriptive text |
| 72 | alignment code; **always 65** (ASCII `A`) |
| 73 | number of linetype elements |
| 40 | total pattern length |
| 49 | dash, dot or space length, **one per element** (by AutoCAD convention, not spelled out in the manual: positive = dash, negative = space, 0 = dot) |
| 74 | complex element type, one per element: default 0 (no embedded shape/text). Bits: 1 = code 50 is an absolute rotation (otherwise relative); 2 = embedded text string; 4 = embedded shape |
| 75 | shape number if 74 says shape; 0 for text; omitted if 74 is 0 |
| 340 | pointer to the STYLE object, one per element if 74 > 0 |
| 46 | scale value (optional, may repeat) |
| 50 | rotation in radians (relative or absolute per bit 1), one per shape/text element |
| 44, 45 | X and Y offset (optional, may repeat) |
| 9 | text string, one per element if 74 = 2 |

(Group codes 74, 75, 340, 46, 50, 44, 45 and 9 are not returned by AutoLISP `tblsearch`/`tblnext`; use `tblobjname`.)

## STYLE

Subclass marker `100 AcDbTextStyleTableRecord`.

| Code | Meaning |
|---|---|
| 2 | style name |
| 70 | flags: 1 this entry describes a shape; 4 vertical text; 16, 32, 64 xref bits |
| 40 | fixed text height; 0 if not fixed |
| 41 | width factor |
| 50 | oblique angle |
| 71 | text generation flags: 2 backward (mirrored in X); 4 upside down (mirrored in Y) |
| 42 | last height used |
| 3 | primary font file name |
| 4 | bigfont file name; blank if none |
| 1071 | a long that holds a TrueType font's pitch and family, charset, and italic and bold flags |

A STYLE entry is also used to record shape file LOAD requests: bit 1 of code 70 is set and only code 3 (the shape file name) is meaningful, though all the other groups are written.

## APPID

Subclass marker `100 AcDbRegAppTableRecord`. Code 2 is the application name used in extended data (1001); the table keeps the names of all registered applications. Code 70: xref bits 16, 32, 64 only. Extended data names are registered here (see [handles-subclasses-and-xdata](../../handles-subclasses-and-xdata/SKILL.md)).

## BLOCK_RECORD

Subclass marker `100 AcDbBlockTableRecord`.

| Code | Meaning |
|---|---|
| 2 | block name |
| 340 | hard-pointer handle of the associated LAYOUT object |
| 70 | block insertion units (same list as `$INSUNITS`; see [header-and-classes](../../header-and-classes/SKILL.md)) |
| 280 | block explodability |
| 281 | block scalability |
| 310 | optional binary data for a bitmap preview |
| 1001 `ACAD` | optional xdata application name |
| 1000 `DesignCenter Data` | optional xdata string |
| 1002 `{` ... 1002 `}` | xdata group enclosing: 1070 Design Center version number and 1070 insert units (0 unitless, 1 inches, 2 feet, 3 miles, 4 millimeters, 5 centimeters, 6 meters, 7 kilometers, 8 microinches, 9 mils, 10 yards, 11 angstroms, 12 nanometers, 13 microns, 14 decimeters, 15 decameters, 16 hectometers, 17 gigameters, 18 astronomical units, 19 light years, 20 parsecs) |

The block record gives each block (including `*Model_Space` and `*Paper_Space`) a handle that entities point to with group code 330, tying them to their owner.

## Source docs

Verbatim copies, for details not covered above:

- [ch04-tables-section/03-appid.md](references/ch04-tables-section-03-appid.md)
- [ch04-tables-section/04-block-record.md](references/ch04-tables-section-04-block-record.md)
- [ch04-tables-section/06-layer.md](references/ch04-tables-section-06-layer.md)
- [ch04-tables-section/07-ltype.md](references/ch04-tables-section-07-ltype.md)
- [ch04-tables-section/08-style.md](references/ch04-tables-section-08-style.md)
