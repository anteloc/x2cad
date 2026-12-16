---
name: header-and-classes
description: 'DXF HEADER section variables and CLASSES section records: version codes ($ACADVER AC1006-AC1024), units ($INSUNITS, $MEASUREMENT, $LUNITS, $ANGDIR), drawing extents and limits, current layer, color and linetype, every $DIM* dimension variable, UCS and paper space variables, date and time variables, VPORT-related variables, CLASS proxy capability flags and the default class table. Use when reading or setting drawing-wide settings, choosing a DXF version or unit code, or interpreting a $-variable.'
---

# HEADER and CLASSES Sections

The variables of the DXF HEADER section (version, units, extents, current-object settings, dimension variables, UCS, plotting, date/time) and the records of the CLASSES section (proxy flags, default class table). Use it when reading drawing-wide settings, choosing `$ACADVER` and `$INSUNITS`, or interpreting a `$DIM*` value. Layout of the sections in the file is in [file-format](../file-format/SKILL.md); dimension style table records (the per-style form of `$DIM*`) in [tables-and-blocks](../tables-and-blocks/SKILL.md).

## How HEADER variables are written

Each variable is `9` / `$NAME`, then one or more `(group code, value)` pairs. A point variable has `10`/`20` (and `30`); the "Code" column below is the group code of the value:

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

`$` names are the same as AutoCAD system variables. Header variables the reader does not know can be skipped: read the next `9` or `0 ENDSEC`.

## Version, identity and housekeeping

| Variable | Code | Meaning |
|---|---|---|
| `$ACADVER` | 1 | database version: `AC1006` R10, `AC1009` R11 and R12, `AC1012` R13, `AC1014` R14, `AC1015` AutoCAD 2000, `AC1018` 2004, `AC1021` 2007, `AC1024` 2010 |
| `$ACADMAINTVER` | 70 | maintenance version (ignore) |
| `$DWGCODEPAGE` | 3 | drawing code page (set when a drawing is created, not maintained) |
| `$HANDSEED` | 5 | next available handle (must exceed every handle in the file) |
| `$FINGERPRINTGUID`, `$VERSIONGUID` | 2 | unique id at creation / of the current version |
| `$PROJECTNAME` | 1 | project name for locating xrefs and images |
| `$HYPERLINKBASE` | 1 | base path for relative hyperlinks |
| `$MENU` | 1 | menu file name |
| `$EXTNAMES` | 290 | 0 = R14 names (31 chars, A-Z 0-9 `$ _ -`); 1 = 2000 names (255 chars, spaces and most characters) |
| `$USERI1`-`5` / `$USERR1`-`5` | 70 / 40 | five integers / five reals for third-party applications |
| `$USRTIMER` | 70 | user timer on (1) or off (0) |

## Units and measurement

| Variable | Code | Meaning |
|---|---|---|
| `$INSUNITS` | 70 | default drawing units: 0 unitless, 1 inches, 2 feet, 3 miles, 4 **millimeters**, 5 centimeters, 6 **meters**, 7 kilometers, 8 microinches, 9 mils, 10 yards, 11 angstroms, 12 nanometers, 13 microns, 14 decimeters, 15 decameters, 16 hectometers, 17 gigameters, 18 astronomical units, 19 light years, 20 parsecs |
| `$MEASUREMENT` | 70 | 0 English, 1 metric |
| `$LUNITS`, `$LUPREC` | 70 | linear units format and precision for coordinates and distances |
| `$AUNITS`, `$AUPREC` | 70 | angular units format and precision |
| `$ANGBASE` | 50 | direction of angle 0 |
| `$ANGDIR` | 70 | 1 clockwise angles, 0 counterclockwise |
| `$UNITMODE` | 70 | low bit set: show fractions, feet-and-inches and surveyor's angles in input format |

(Angles in group codes are degrees; the file itself is in drawing units, interpreted through `$INSUNITS`.)

## Extents, limits, base points

| Variable | Code | Meaning |
|---|---|---|
| `$EXTMIN`, `$EXTMAX` | 10, 20, 30 | drawing extents lower-left / upper-right (WCS) |
| `$LIMMIN`, `$LIMMAX` | 10, 20 | XY drawing limits (WCS) |
| `$LIMCHECK` | 70 | limits checking on |
| `$INSBASE` | 10, 20, 30 | insertion base point set by BASE (WCS) |
| `$PEXTMIN`, `$PEXTMAX`, `$PINSBASE` | 10, 20, 30 | the same, for paper space |
| `$PLIMMIN`, `$PLIMMAX`, `$PLIMCHECK` | 10, 20 / 70 | paper space limits |
| `$TILEMODE` | 70 | 1 for previous-release compatibility mode, 0 otherwise |
| `$MAXACTVP` | 70 | maximum number of viewports to regenerate |

## Current-object defaults

| Variable | Code | Meaning |
|---|---|---|
| `$CLAYER` | 8 | current layer |
| `$CELTYPE` | 6 | current linetype name, or BYBLOCK/BYLAYER |
| `$CECOLOR` | 62 | current color number: 0 BYBLOCK, 256 BYLAYER |
| `$CELTSCALE`, `$LTSCALE` | 40 | current entity / global linetype scale |
| `$CELWEIGHT` | 370 | lineweight of new objects |
| `$CEPSNTYPE`, `$CEPSNID` | 380, 390 | plot style type of new objects (0 by layer, 1 by block, 2 dictionary default, 3 by handle) and the handle for type 3 |
| `$PSLTSCALE` | 70 | paper space linetype scaling: 1 none, 0 viewport scaling governs |
| `$TEXTSTYLE`, `$TEXTSIZE` | 7, 40 | current text style name, default text height |
| `$CMLSTYLE`, `$CMLJUST`, `$CMLSCALE` | 2, 70, 40 | current multiline style, justification (0 top, 1 middle, 2 bottom), scale |
| `$CSHADOW` | 280 | shadow mode of a 3D object: 0 casts and receives, 1 casts, 2 receives, 3 ignores |
| `$ELEVATION`, `$PELEVATION` | 40 | current elevation (model / paper space) |
| `$THICKNESS` | 40 | current thickness |
| `$TRACEWID` | 40 | default trace width |
| `$PLINEWID`, `$PLINEGEN` | 40, 70 | default polyline width; `$PLINEGEN` 1 = linetype pattern continuous around vertices, 0 = each segment starts and ends with a dash |
| `$PDMODE`, `$PDSIZE` | 70, 40 | point display mode and size |
| `$FILLMODE`, `$QTEXTMODE`, `$MIRRTEXT`, `$ORTHOMODE`, `$REGENMODE` | 70 | fill, Quick Text, mirror text, ortho, REGENAUTO on if nonzero |
| `$ATTMODE` | 70 | attribute visibility: 0 none, 1 normal, 2 all |
| `$ENDCAPS`, `$JOINSTYLE` | 280 | lineweight end caps (0 none, 1 round, 2 angle, 3 square) and joints (0 none, 1 round, 2 angle, 3 flat) |
| `$LWDISPLAY` | 290 | lineweight display on the Model/Layout tab |
| `$CHAMFERA`/`B`/`C`/`D`, `$FILLETRAD` | 40 | chamfer distances / length / angle, fillet radius |
| `$SKETCHINC`, `$SKPOLY` | 40, 70 | sketch record increment; 0 lines, 1 polylines |
| `$SPLINETYPE`, `$SPLINESEGS` | 70 | PEDIT spline type; line segments per spline patch |
| `$SURFTYPE`, `$SURFU`, `$SURFV`, `$SURFTAB1`, `$SURFTAB2` | 70 | PEDIT smooth surface type and densities; mesh tabulations |
| `$PSTYLEMODE` | 290 | 1 color-dependent plot style tables, 0 named plot style tables |
| `$PSVPSCALE` | 40 | view scale factor for new viewports: 0 scaled to fit |
| `$PROXYGRAPHICS` | 70 | whether proxy object images are saved |
| `$SORTENTS` | 280 | object sort bits: 1 selection, 2 object snap, 4 redraws, 8 MSLIDE, 16 REGEN, 32 plotting, 64 PostScript; 0 disables |
| `$INDEXCTL` | 280 | 0 no indexes, 1 layer index, 2 spatial index, 3 both |
| `$TREEDEPTH` | 70 | maximum depth of the spatial index |
| `$VISRETAIN`, `$XEDIT`, `$XCLIPFRAME` | 70, 290 | xref visibility retention; in-place xref editing; xref clipping boundary visible |

## Display and rendering

| Variable | Code | Meaning |
|---|---|---|
| `$DISPSILH` | 70 | silhouette curves of bodies in wireframe |
| `$DRAGVS` | 349 | hard pointer to the visual style used while creating 3D solid primitives |
| `$HALOGAP` | 280 | gap (percent of a unit) where an object is hidden by another |
| `$HIDETEXT` | 290 | 0 HIDE ignores text, 1 HIDE does not |
| `$INTERFERECOLOR`, `$INTERFEREOBJVS`, `$INTERFEREVPVS` | 62, 345, 346 | interference object color (default 1) and visual styles |
| `$INTERSECTIONCOLOR`, `$INTERSECTIONDISPLAY` | 70, 290 | color (1-255 ACI, 0 BYBLOCK, 256 BYLAYER, 257 BYENTITY) and display of intersection polylines |
| `$OBSCOLOR`, `$OBSLTYPE` | 70, 280 | obscured-line color (0 and 256 entity color) and linetype: 0 off, 1 solid, 2 dashed, 3 dotted, 4 short dash, 5 medium dash, 6 long dash, 7 double short dash, 8 double medium dash, 9 double long dash, 10 medium long dash, 11 sparse dot |
| `$SHADEDGE` | 70 | 0 faces shaded, 1 edges black, 2 faces unfilled with entity-color edges, 3 faces in entity color with black edges |
| `$SHADEDIF` | 70 | percent ambient/diffuse light, 1-100, default 70 |
| `$SHADOWPLANELOCATION` | 40 | Z ordinate of the ground shadow plane |
| `$WORLDVIEW` | 70 | 1 set UCS to WCS during DVIEW/VPOINT |

## Dimension variables (`$DIM*`)

These are the drawing-wide current values of the dimension style variables; the same settings per named style live in the DIMSTYLE table (see [tables-and-blocks](../tables-and-blocks/SKILL.md)). `$DIMSTYLE` (2) is the current style name. Group code is 40 for lengths and scales, 70 for integer and switch values, 1 for strings, 7 for the text style name.

| Area | Variables |
|---|---|
| Scale and measurement | `$DIMSCALE` (40) overall scale; `$DIMLFAC` (40) linear measurement scale; `$DIMRND` (40) rounding; `$DIMLUNIT` (70) units of all but angular: 1 scientific, 2 decimal, 3 engineering, 4 architectural, 5 fractional, 6 Windows desktop; `$DIMDEC` (70) decimal places of primary units; `$DIMDSEP` (70) decimal separator character; `$DIMZIN` (70) zero suppression of primary values (0 suppresses zero feet and zero inches, 1 includes both, 2 includes feet and suppresses inches, 3 includes inches and suppresses feet) |
| Text content | `$DIMPOST` (1) suffix; `$DIMAPOST` (1) alternate suffix; `$DIMTXT` (40) text height; `$DIMTXSTY` (7) text style; `$DIMCLRT` (70) text color (0 BYBLOCK, 256 BYLAYER); `$DIMGAP` (40) dimension line gap; `$DIMFAC` (40) tolerance/fraction text height factor (times `$DIMTXT`) |
| Text placement | `$DIMJUST` (70) horizontal: 0 above and centered between extension lines, 1 next to first extension line, 2 next to second, 3 above and centered on first, 4 above and centered on second; `$DIMTAD` (70) text above line; `$DIMTVP` (40) vertical position; `$DIMTIH` / `$DIMTOH` (70) inside / outside text horizontal; `$DIMTIX` (70) force text inside extensions; `$DIMTOFL` (70) force line between extensions when text is outside; `$DIMTMOVE` (70) 0 moves line with text, 1 adds leader, 2 free; `$DIMUPT` (70) cursor controls text too; `$DIMATFIT` (70) when space is insufficient: 0 text and arrows outside, 1 arrows first, 2 text first, 3 whichever fits best; `$DIMSOXD` (70) suppress outside-extensions dimension lines |
| Lines | `$DIMCLRD`, `$DIMCLRE` (70) dimension / extension line color; `$DIMLWD`, `$DIMLWE` (70) lineweights (-3 standard, -2 ByLayer, -1 ByBlock, 0-211 hundredths of mm); `$DIMDLE` (40) dimension line extension; `$DIMDLI` (40) baseline increment; `$DIMEXE` (40) extension line extension; `$DIMEXO` (40) extension line offset; `$DIMSD1`, `$DIMSD2` (70) suppress first / second dimension line; `$DIMSE1`, `$DIMSE2` (70) suppress first / second extension line |
| Arrows | `$DIMASZ` (40) arrow size; `$DIMTSZ` (40) tick size (0 = no ticks); `$DIMBLK`, `$DIMBLK1`, `$DIMBLK2` (1) arrow block names; `$DIMSAH` (70) separate arrow blocks; `$DIMLDRBLK` (1) leader arrow block; `$DIMCEN` (40) center mark size |
| Tolerances and limits | `$DIMTOL` (70) generate tolerances; `$DIMLIM` (70) generate limits; `$DIMTP`, `$DIMTM` (40) plus / minus; `$DIMTOLJ` (70) vertical justification (0 top, 1 middle, 2 bottom); `$DIMTFAC` (40) tolerance text scale; `$DIMTDEC` (70) tolerance decimals; `$DIMTZIN` (70) tolerance zero suppression |
| Alternate units | `$DIMALT` (70) on; `$DIMALTF` (40) scale; `$DIMALTD` (70) decimals; `$DIMALTU` (70) format: 1 scientific, 2 decimal, 3 engineering, 4 architectural (stacked), 5 fractional (stacked), 6 architectural, 7 fractional; `$DIMALTRND` (40) rounding; `$DIMALTTD` (70) tolerance decimals; `$DIMALTTZ`, `$DIMALTZ` (70) zero suppression |
| Angular | `$DIMAUNIT` (70) 0 decimal degrees, 1 deg/min/sec, 2 gradians, 3 radians, 4 surveyor's; `$DIMADEC` (70) precision places; `$DIMAZIN` (70) 0 all zeros, 1 suppress leading, 2 trailing, 3 both |
| Association | `$DIMASSOC` (280) 0 exploded, 1 non-associative single object, 2 associative; `$DIMASO` (70) associative dimensioning; `$DIMSHO` (70) recompute while dragging |

## Coordinate system variables

| Variable | Code | Meaning |
|---|---|---|
| `$UCSNAME` | 2 | name of the current UCS |
| `$UCSORG` | 10, 20, 30 | origin of the UCS (WCS) |
| `$UCSXDIR`, `$UCSYDIR` | 10, 20, 30 | directions of the UCS X and Y axes (WCS) |
| `$UCSBASE` | 2 | UCS that defines orthographic UCS settings |
| `$UCSORTHOVIEW` | 70 | 0 not orthographic; 1 top, 2 bottom, 3 front, 4 back, 5 left, 6 right |
| `$UCSORTHOREF` | 2 | UCS an orthographic UCS is relative to (blank = world) |
| `$UCSORGTOP`, `$UCSORGBOTTOM`, `$UCSORGFRONT`, `$UCSORGBACK`, `$UCSORGLEFT`, `$UCSORGRIGHT` | 10, 20, 30 | new UCS origin after switching to that orthographic UCS when `$UCSBASE` is WORLD |

`$PUCS*` are the same variables for the paper space UCS (`$PUCSNAME`, `$PUCSORG`, `$PUCSXDIR`, `$PUCSYDIR`, `$PUCSBASE`, `$PUCSORTHOVIEW`, `$PUCSORTHOREF`, `$PUCSORGTOP` ... `$PUCSORGRIGHT`).

## Date and time variables

`$TDCREATE`, `$TDUCREATE` (creation, local / universal), `$TDUPDATE`, `$TDUUPDATE` (last update, local / universal) are **Julian date plus fraction of day**, `<Julian date>.<fraction of day>`, e.g. 31 Dec 1999 21:58:35 GMT is `2451544.91568287`; times can be subtracted. `$TDINDWG` (cumulative editing time) and `$TDUSRTIMER` (user timer) are elapsed times written `<number of days>.<fraction of day>`. All code 40. Seconds since midnight from a date `s`: `86400.0 * (s - floor(s))`. (The AutoCAD system variable `CDATE`, `YYYYMMDD.HHMMSShsec`, is not stored in the file; its values compare but do not subtract meaningfully.)

## VPORT-related variables

Before Release 11 these were drawing-wide; now each active viewport has its own setting, and **VPORT `*ACTIVE` table entries override these header variables** when present (always in files from R11 or later):

`$FASTZOOM` (70), `$GRIDMODE` (70), `$GRIDUNIT` (10, 20), `$SNAPANG` (50), `$SNAPBASE` (10, 20), `$SNAPISOPAIR` (70: 0 left, 1 top, 2 right), `$SNAPMODE` (70), `$SNAPSTYLE` (70: 0 standard, 1 isometric), `$SNAPUNIT` (10, 20), `$VIEWCTR` (10, 20), `$VIEWDIR` (10, 20, 30; direction from target, WCS), `$VIEWSIZE` (40, height of view).

## CLASSES section

Each application-defined class used by BLOCKS, ENTITIES or OBJECTS has a record starting with `0 CLASS`:

| Code | Meaning |
|---|---|
| 1 | class DXF record name (unique): the value that appears after `0` in the data |
| 2 | C++ class name (unique); binds the record to the code defining behavior |
| 3 | application name, shown in an alert when the class is not loaded |
| 90 | **proxy capabilities flag**, bit coded: 1 erase, 2 transform, 4 color change, 8 layer change, 16 linetype change, 32 linetype scale change, 64 visibility change, 128 cloning, 256 lineweight change, 512 plot style name change; 0 none, 895 (0x37F) all except cloning, 1023 (0x3FF) all, 1024 disables the proxy warning dialog, 32768 (0x8000) R13 format proxy |
| 91 | instance count of a custom class |
| 280 | was-a-proxy flag: 1 if the class was not loaded when the file was created |
| 281 | is-an-entity flag: 1 if derived from AcDbEntity (may be in BLOCKS or ENTITIES), 0 if instances only appear in OBJECTS |

Default classes AutoCAD registers (the file's list depends on the applications in use). Format: DXF record name (code 1), C++ class (code 2), then codes 90, 280, 281:

| Record | C++ class | 90 | 280 | 281 |
|---|---|---|---|---|
| ACDBDICTIONARYWDFLT | AcDbDictionaryWithDefault | 0 | 0 | 0 |
| ACDBPLACEHOLDER | AcDbPlaceHolder | 0 | 0 | 0 |
| ARCALIGNEDTEXT | AcDbArcAlignedText | 0 | 0 | 1 |
| DICTIONARYVAR | AcDbDictionaryVar | 0 | 0 | 0 |
| HATCH | AcDbHatch | 0 | 0 | 1 |
| IDBUFFER | AcDbIdBuffer | 0 | 0 | 0 |
| IMAGE | AcDbRasterImage | 127 | 0 | 1 |
| IMAGEDEF | AcDbRasterImageDef | 0 | 0 | 0 |
| IMAGEDEF_REACTOR | AcDbRasterImageDefReactor | 1 | 0 | 0 |
| LAYER_INDEX | AcDbLayerIndex | 0 | 0 | 0 |
| LAYOUT | AcDbLayout | 0 | 0 | 0 |
| LWPOLYLINE | AcDbPolyline | 0 | 0 | 1 |
| OBJECT_PTR | CAseDLPNTableRecord | 1 | 0 | 0 |
| OLE2FRAME | AcDbOle2Frame | 0 | 0 | 1 |
| PLOTSETTINGS | AcDbPlotSettings | 0 | 0 | 0 |
| RASTERVARIABLES | AcDbRasterVariables | 0 | 0 | 0 |
| RTEXT | RText | 0 | 0 | 1 |
| SORTENTSTABLE | AcDbSortentsTable | 0 | 0 | 0 |
| SPATIAL_INDEX | AcDbSpatialIndex | 0 | 0 | 0 |
| SPATIAL_FILTER | AcDbSpatialFilter | 0 | 0 | 0 |
| WIPEOUT | AcDbWipeout | 127 | 0 | 1 |
| WIPEOUTVARIABLES | AcDbWipeoutVariables | 0 | 0 | 0 |

A writer that emits only the core entities (LINE, CIRCLE, ARC, TEXT, ...) needs no CLASSES section.

## Source docs

Verbatim copies, for details not covered above:

- [ch02-header-section/01-header-section-group-codes.md](references/ch02-header-section-01-header-section-group-codes.md)
- [ch03-classes-section/01-classes-section-group-codes.md](references/ch03-classes-section-01-classes-section-group-codes.md)
