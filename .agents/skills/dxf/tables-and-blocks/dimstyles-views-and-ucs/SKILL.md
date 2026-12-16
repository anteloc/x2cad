---
name: dimstyles-views-and-ucs
description: 'DXF DIMSTYLE, UCS, VIEW and VPORT symbol table entries: dimension style group codes for every dimension variable (DIMSCALE, DIMTXT, DIMASZ, ...), user coordinate systems with orthographic origins, named views with camera and render mode, and viewport configurations including the *ACTIVE entries. Use when reading or writing dimension styles, named UCS or views, or when you need the saved view of a DXF drawing.'
---

# DIMSTYLE, UCS, VIEW and VPORT Entries

The group codes of the dimension style, user coordinate system, named view and viewport tables. Use it when reading or writing dimension styles or when you need the view/UCS a drawing was saved with. Codes shared by all entries (handle, 330 owner, 100 `AcDbSymbolTableRecord`, 70 xref bits 16/32/64) are in [tables-and-blocks](../SKILL.md); the drawing-wide versions of the same settings are `$DIM*` and `$UCS*` header variables in [header-and-classes](../../header-and-classes/SKILL.md).

## DIMSTYLE

Subclass marker `100 AcDbDimStyleTableRecord`; **handle is code 105**. `2` style name; `70` xref bits. Every other code stands for one dimension variable (the same names as the `$DIM*` header variables):

| Codes | Variables |
|---|---|
| 3-4 | DIMPOST, DIMAPOST |
| 5, 6, 7 | DIMBLK, DIMBLK1, DIMBLK2 (obsolete: now handles, see 342-344) |
| 40-48 | DIMSCALE, DIMASZ, DIMEXO, DIMDLI, DIMEXE, DIMRND, DIMDLE, DIMTP, DIMTM |
| 140-148 | DIMTXT, DIMCEN, DIMTSZ, DIMALTF, DIMLFAC, DIMTVP, DIMTFAC, DIMGAP, DIMALTRND |
| 71-79 | DIMTOL, DIMLIM, DIMTIH, DIMTOH, DIMSE1, DIMSE2, DIMTAD, DIMZIN, DIMAZIN |
| 170-179 | DIMALT, DIMALTD, DIMTOFL, DIMSAH, DIMTIX, DIMSOXD, DIMCLRD, DIMCLRE, DIMCLRT, DIMADEC |
| 270-280 | DIMUNIT (obsolete: use DIMLUNIT and DIMFRAC), DIMDEC, DIMTDEC, DIMALTU, DIMALTTD, DIMAUNIT, DIMFRAC, DIMLUNIT, DIMDSEP, DIMTMOVE, DIMJUST |
| 281-289 | DIMSD1, DIMSD2, DIMTOLJ, DIMTZIN, DIMALTZ, DIMALTTZ, DIMFIT (obsolete: use DIMATFIT and DIMTMOVE), DIMUPT, DIMATFIT |
| 340-344 | handles: DIMTXSTY (STYLE), DIMLDRBLK (BLOCK), DIMBLK, DIMBLK1, DIMBLK2 (BLOCK) |
| 371, 372 | DIMLWD, DIMLWE (lineweight enum values) |

Value meanings for each variable are in the `$DIM*` table of [header-and-classes](../../header-and-classes/SKILL.md). The dimension entity names the style it uses with group code 3 (see [dimensions-and-leaders](../../entities/dimensions-and-leaders/SKILL.md)).

## UCS

Subclass marker `100 AcDbUCSTableRecord`.

| Code | Meaning |
|---|---|
| 2 | UCS name |
| 10, 20, 30 | origin (WCS) |
| 11, 21, 31 | X-axis direction (WCS) |
| 12, 22, 32 | Y-axis direction (WCS) |
| 79 | always 0 |
| 146 | elevation |
| 346 | handle of base UCS if this is orthographic; absent if 79 is 0; if absent and 79 non-zero, the base is WORLD |
| 71 | orthographic type: 1 top, 2 bottom, 3 front, 4 back, 5 left, 6 right (optional; always paired with 13, 23, 33) |
| 13, 23, 33 | origin for that orthographic type relative to this UCS |

Each `71` / `13,23,33` pair sets the origin of the orthographic UCS the UCS command gives when UCSBASE is this UCS (e.g. `71 5`, `13 1.0`, `23 2.0`, `33 3.0`: LEFT puts the origin at (1,2,3)); without the pair the origin is this UCS's origin.

## VIEW

Subclass marker `100 AcDbViewTableRecord`.

| Code | Meaning |
|---|---|
| 2 | view name |
| 70 | flags: 1 paper space view; 16, 32, 64 xref bits |
| 40 | view height (DCS) |
| 10, 20 | view center (DCS) |
| 41 | view width (DCS) |
| 11, 21, 31 | view direction from target (WCS) |
| 12, 22, 32 | target point (WCS) |
| 42 | lens length |
| 43, 44 | front and back clipping plane offsets from the target |
| 50 | twist angle |
| 71 | view mode (see VIEWMODE) |
| 281 | render mode: 0 2D optimized, 1 wireframe, 2 hidden line, 3 flat shaded, 4 Gouraud shaded, 5 flat shaded with wireframe, 6 Gouraud shaded with wireframe |
| 72 | 1 if a UCS is associated with the view |
| 73 | 1 if the camera is plottable |
| 332, 334, 348, 361 | optional handles: background object, live section object, visual style, sun (hard owner) |

Only when **72 = 1** (this UCS becomes current when the view is restored): `110,120,130` UCS origin; `111,121,131` UCS X axis; `112,122,132` UCS Y axis; `79` orthographic type (0 none, 1 top, 2 bottom, 3 front, 4 back, 5 left, 6 right); `146` elevation; `345` handle of the named UCS (absent = unnamed); `346` handle of the base UCS if orthographic (absent with non-zero 79 = WORLD).

## VPORT

Subclass marker `100 AcDbViewportTableRecord`. Several entries can share a name; the active configuration is named `*ACTIVE` (the first such entry is the viewport that is current), and these entries override the revised VPORT header variables.

| Code | Meaning |
|---|---|
| 2 | viewport name |
| 70 | flags: 16, 32, 64 xref bits (code 70 also appears for bit flags and perspective mode) |
| 10, 20 | lower-left corner of the viewport |
| 11, 21 | upper-right corner |
| 12, 22 | view center (DCS) |
| 13, 23 | snap base point (DCS) |
| 14, 24 | snap spacing X and Y |
| 15, 25 | grid spacing X and Y |
| 16, 26, 36 | view direction from target (WCS) |
| 17, 27, 37 | view target point (WCS) |
| 42, 43, 44 | lens length, front and back clipping plane offsets |
| 45 | view height |
| 50, 51 | snap rotation angle, view twist angle |
| 72 | circle sides |
| 331 / 441 | soft or hard-pointer handle of a frozen layer (repeats per layer) |
| 1 | plot style sheet |
| 281 | render mode (as in VIEW) |
| 71 | view mode (see VIEWMODE) |
| 74 | UCSICON setting |
| 110, 120, 130 / 111, 121, 131 / 112, 122, 132 | UCS origin, X axis, Y axis |
| 345, 346 | handle of the named UCS; handle of the base UCS if orthographic |
| 79 | orthographic type of the UCS (0 none, 1 top, 2 bottom, 3 front, 4 back, 5 left, 6 right) |
| 146 | elevation |
| 170 | shade plot setting |
| 61 | major grid lines |
| 332, 333, 348 | optional handles: background, shade plot, visual style |
| 292 | default lighting on |
| 282 | default lighting type: 0 one distant light, 1 two distant lights |
| 141, 142 | brightness, contrast |
| 63, 421, 431 | ambient color (written only when non-black) |

## Source docs

Verbatim copies, for details not covered above:

- [ch04-tables-section/05-dimstyle.md](references/ch04-tables-section-05-dimstyle.md)
- [ch04-tables-section/09-ucs.md](references/ch04-tables-section-09-ucs.md)
- [ch04-tables-section/10-view.md](references/ch04-tables-section-10-view.md)
- [ch04-tables-section/11-vport.md](references/ch04-tables-section-11-vport.md)
