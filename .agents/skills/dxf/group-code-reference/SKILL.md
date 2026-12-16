---
name: group-code-reference
description: 'Complete numerical list of DXF group codes: which code ranges carry strings, integers, doubles, 3D points, handles and extended data, the meaning of each code from -5 to 1071 (entity type 0, name 2, layer 8, color 62, handles 5 and 320-369, subclass marker 100, extrusion 210-239), and which section documents it. Use when you meet an unfamiliar group code, need the value type of a code to parse it, or are looking up what a code means across entities.'
---

# Group Codes in Numerical Order

The meaning of every group code number, from the manual's master table. A code is either **fixed** (always the same purpose) or context dependent (its purpose depends on the object). Use it to decode an unfamiliar code or to choose the right code for a new value; entity-specific tables are in [entities](../entities/SKILL.md), [objects](../objects/SKILL.md) and [tables-and-blocks](../tables-and-blocks/SKILL.md). Value types by range are in the [root skill](../SKILL.md).

## Application-only negative codes (AutoLISP / ObjectARX, never in files)

| Code | Meaning |
|---|---|
| -5 | persistent reactor chain |
| -4 | conditional operator (only with `ssget`) |
| -3 | extended data (XDATA) sentinel (fixed) |
| -2 | entity name reference (fixed) |
| -1 | entity name; changes every time the drawing is opened; never saved (fixed) |

## 0-99: names, points, numbers, flags

| Code | Meaning |
|---|---|
| 0 | text string giving the entity/object type (fixed) |
| 1 | primary text value of an entity |
| 2 | name (attribute tag, block name, table entry name...) |
| 3-4 | other text or name values |
| 5 | entity **handle**: up to 16 hex digits (fixed) |
| 6 | linetype name (fixed) |
| 7 | text style name (fixed) |
| 8 | layer name (fixed) |
| 9 | DXF: variable name identifier (HEADER section only) |
| 10 | primary point (start of a line or text, center of a circle...). DXF: X value, followed by Y (20) and Z (30). APP: 3D point |
| 11-18 | other points. X in 11-18, Y in 21-28, Z in 31-38 |
| 20, 30 | Y and Z of the primary point |
| 21-28, 31-37 | Y and Z of the other points |
| 38 | entity's elevation, if non-zero |
| 39 | entity's thickness, if non-zero (fixed) |
| 40-48 | double-precision values (text height, scale factors...) |
| 48 | linetype scale (default defined for all entity types) |
| 49 | repeated double value: several 49 groups may appear for variable-length tables (e.g. LTYPE dash lengths); a 7x group always precedes the first 49 and gives the table length |
| 50-58 | angles, **degrees in DXF files** (radians in AutoLISP/ObjectARX) |
| 60 | entity visibility: absent or 0 = visible, 1 = invisible |
| 62 | color number (fixed) |
| 66 | "entities follow" flag (fixed) |
| 67 | space: model or paper space (fixed) |
| 68 | APP: viewport on but fully off screen / not active / off |
| 69 | APP: viewport identification number |
| 70-78 | integers: repeat counts, flag bits, modes |
| 90-99 | 32-bit integers |

## 100-199: markers, UCS, scalars

| Code | Meaning |
|---|---|
| 100 | **subclass data marker** with the (derived) class name; required for all objects and entity classes derived from another concrete class; separates the data of each class in the inheritance chain ([handles-subclasses-and-xdata](../handles-subclasses-and-xdata/SKILL.md)) |
| 102 | control string followed by `{<arbitrary name>` or `}`; like xdata 1002; only `{name` and the terminating `}` are allowed; interpreted only by applications (and drawing audit) |
| 105 | object handle for the DIMVAR symbol table entry |
| 110 | UCS origin (only if code 72 is 1) |
| 111, 112 | UCS X axis, UCS Y axis (only if 72 is 1) |
| 120-122, 130-132 | Y and Z values of UCS origin, X axis, Y axis |
| 140-149 | double values (points, elevation, DIMSTYLE settings...) |
| 170-179 | 16-bit integers, e.g. DIMSTYLE flag settings |

## 210-299

| Code | Meaning |
|---|---|
| 210 | **extrusion direction** (fixed): X value; Y and Z in 220, 230 |
| 270-289 | 16-bit integers |
| 290-299 | boolean flags |

## 300-499: text, handles and typed integers

| Code | Meaning |
|---|---|
| 300-309 | arbitrary text strings |
| 310-319 | arbitrary binary chunks: hex strings up to 254 characters = chunks up to 127 bytes (same as xdata 1004) |
| 320-329 | arbitrary handles, taken **as is** (not translated by INSERT and XREF) |
| 330-339 | **soft-pointer** handle (translated by INSERT and XREF) |
| 340-349 | **hard-pointer** handle (translated) |
| 350-359 | **soft-owner** handle (translated) |
| 360-369 | **hard-owner** handle (translated) |
| 370-379 | lineweight enum value (`AcDb::LineWeight`, 16-bit). Entities use only 371-379, since 370 is always the entity's lineweight |
| 380-389 | PlotStyleName type enum (16-bit); entities use 381-389 |
| 390-399 | handle of the PlotStyleName object (like a hard pointer); entities use 391-399 |
| 400-409 | 16-bit integers |
| 410-419 | strings |
| 420-427 | 32-bit integer; with true color: `0x00RRGGBB` (blue in the low byte, then green, then red; high byte 0). Red 200, green 100, blue 50 is `0x00C86432`, decimal 13132850 in DXF |
| 430-437 | strings; with true color: the color name |
| 440-447 | 32-bit integer; with true color: the transparency value |
| 450-459 | long |
| 460-469 | double-precision values |
| 470-479 | strings |
| 480-481 | hard-pointer handles |

## 999 and extended data

| Code | Meaning |
|---|---|
| 999 | DXF: the next line is a **comment**. SAVEAS drops such groups; OPEN honors and ignores them, so you can comment hand-edited files |
| 1000 | extended data ASCII string (up to 255 bytes) |
| 1001 | registered application name for extended data (ASCII, up to 31 bytes) |
| 1002 | extended data control string `{` or `}` |
| 1003 | extended data layer name |
| 1004 | chunk of bytes (up to 127 bytes) |
| 1005 | entity handle in extended data (up to 16 hex digits) |
| 1010, 1020, 1030 | a point (X; then Y, Z) |
| 1011, 1021, 1031 | 3D world space position |
| 1012, 1022, 1032 | 3D world space displacement |
| 1013, 1023, 1033 | 3D world space direction |
| 1040 | real value |
| 1041 | distance value |
| 1042 | scale factor |
| 1070 | 16-bit signed integer |
| 1071 | 32-bit signed long |

How extended data transforms with its parent entity is in [handles-subclasses-and-xdata](../handles-subclasses-and-xdata/SKILL.md).

## Source docs

Verbatim copies, for details not covered above:

- [ch01-dxf-format/06-group-codes-in-numerical-order.md](references/ch01-dxf-format-06-group-codes-in-numerical-order.md)
