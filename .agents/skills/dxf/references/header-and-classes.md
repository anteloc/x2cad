# HEADER Variables and CLASSES

Use this to read drawing-wide settings, choose `$ACADVER` and units, interpret a `$DIM*` value, or write CLASS records. The full alphabetical variable table (about 840 lines) is `references/docs/ch02-header-section-01-header-section-group-codes.md`. Search it for `$NAME`.

## How variables are stored

Each variable is `9` / `$NAME`, then one or more value pairs whose code gives the type: points use 10/20(/30), strings 1–8, integers 70, doubles 40.

```text
  9
$ACADVER
  1
AC1024
  9
$INSBASE
 10
0.0
 20
0.0
 30
0.0
```

The names match the AutoCAD system variables. Readers can skip unknown variables by reading on to the next `9` or `0 ENDSEC`. Writers may omit HEADER entirely.

## The ones converters need

| Variable | Code | Notes |
|---|---|---|
| `$ACADVER` | 1 | AC1006 R10, AC1009 R11/R12, AC1012 R13, AC1014 R14, AC1015 2000, AC1018 2004, AC1021 2007, **AC1024 2010** (the newest in this list) |
| `$INSUNITS` | 70 | "default drawing units for AutoCAD DesignCenter blocks": 0 unitless, 1 in, 2 ft, 4 **mm**, 5 cm, 6 m… up to 20 parsecs |
| `$MEASUREMENT` | 70 | 0 English, 1 metric |
| `$EXTMIN` / `$EXTMAX` | 10,20,30 | drawing extents in WCS. Useful for fitting a plot to a page |
| `$LIMMIN` / `$LIMMAX` | 10,20 | drawing limits |
| `$INSBASE` | 10,20,30 | insertion base point (BASE command) |
| `$HANDSEED` | 5 | the next available handle. It must exceed every handle you write |
| `$ANGBASE` / `$ANGDIR` | 50 / 70 | angle-zero direction, and 1 = clockwise, 0 = counterclockwise |
| `$LUNITS`, `$LUPREC`, `$AUNITS`, `$AUPREC` | 70 | display formats and precision |
| `$CLAYER`, `$CELTYPE`, `$CECOLOR`, `$CELWEIGHT` | 8, 6, 62, 370 | current layer, linetype, color (0 BYBLOCK, 256 BYLAYER) and lineweight |
| `$LTSCALE`, `$CELTSCALE`, `$PSLTSCALE` | 40, 40, 70 | linetype scales |
| `$TEXTSTYLE`, `$TEXTSIZE` | 7, 40 | current text style and height |
| `$PDMODE`, `$PDSIZE` | 70, 40 | how POINT entities display |
| `$DWGCODEPAGE` | 3 | code page, set when the drawing is created |
| `$EXTNAMES` | 290 | 1 allows the long, 255-character symbol names of AutoCAD 2000 |

- `$P…` twins (`$PEXTMIN`, `$PINSBASE`, `$PLIMMIN`…) are the paper-space versions.
- The `$DIM…` variables mirror the DIMSTYLE fields, which are covered in the tables topic.
- **Pitfall:** the table is alphabetical, not grouped. Some descriptions wrap over several lines, with hyphenation left in ("Mi- croinches"). Read the codes and values, not the line breaks.

## CLASSES (`references/docs/ch03-classes-section-01-classes-section-group-codes.md`)

Each entry is `0 CLASS` with these codes:

| Code | Meaning |
|---|---|
| 1 | DXF record name (unique), the name used after `0` in the other sections |
| 2 | C++ class name |
| 3 | application name, shown when the class is not loaded |
| 90 | proxy capability flags (bit-coded: 1 erase, 2 transform, 4 color… 1023 all, 32768 R13 proxy) |
| 91 | instance count |
| 280 | was-a-proxy flag |
| 281 | is-an-entity flag. 1 means instances can appear in BLOCKS/ENTITIES, 0 means OBJECTS only |

- The "Default Class Values" table in the same page lists the classes AutoCAD registers, such as HATCH, IMAGE, LAYOUT, LWPOLYLINE, WIPEOUT and ACDBDICTIONARYWDFLT, with their 90/280/281 values.
- The list may be incomplete, because it depends on the applications loaded in AutoCAD.
- The manual's minimal writer example has no CLASSES section at all.

## Source docs

- `references/docs/ch02-header-section-01-header-section-group-codes.md`
- `references/docs/ch03-classes-section-01-classes-section-group-codes.md`
