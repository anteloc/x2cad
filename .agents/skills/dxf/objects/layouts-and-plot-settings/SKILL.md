---
name: layouts-and-plot-settings
description: DXF group codes for LAYOUT and PLOTSETTINGS (paper size, plot scale, rotation, window, plot type, standard scale list), IMAGEDEF, IMAGEDEF_REACTOR, RASTERVARIABLES, WIPEOUTVARIABLES, UNDERLAYDEFINITION and SECTION manager and settings objects. Use when reading page setup and plot scale, resolving image or underlay file names, or reading paper space layout data.
---

# LAYOUT, PLOTSETTINGS, image and wipeout definitions, underlay definition, SECTION objects

Group codes for the objects that describe paper space layouts and plotting, raster image and underlay definitions (the objects that IMAGE, WIPEOUT and UNDERLAY entities point to) and section settings. Use it when reading page setup, paper size and plot scale, or resolving an image's file name. Ownership and common codes are in [objects](../SKILL.md); the entities that reference these definitions are in [inserts-viewports-and-attachments](../../entities/inserts-viewports-and-attachments/SKILL.md).

## PLOTSETTINGS

`100 AcDbPlotSettings` (a LAYOUT contains the same codes after its own AcDbPlotSettings marker).

| Code | Meaning |
|---|---|
| 1 | page setup name |
| 2 | name of the system printer or plot configuration file |
| 4 | paper size |
| 6 | plot view name |
| 40, 41, 42, 43 | unprintable margins in millimeters: left, bottom, right, top |
| 44, 45 | physical paper width and height in millimeters |
| 46, 47 | plot origin offset X and Y in millimeters |
| 48, 49, 140, 141 | plot window area. The manual prints them as "X of lower-left", "Y of upper-right", "X of lower-left", "Y of upper-right"; read them as the window corners (lower-left X, Y; upper-right X, Y), the printed labels contain evident copy errors |
| 142, 143 | custom print scale: numerator (paper units) and denominator (drawing units) |
| 70 | plot layout flag (bits): 1 PlotViewportBorders, 2 ShowPlotStyles, 4 PlotCentered, 8 PlotHidden, 16 UseStandardScale, 32 PlotPlotStyles, 64 ScaleLineweights, 128 PrintLineweights, 512 DrawViewportsFirst, 1024 ModelType, 2048 UpdatePaper, 4096 ZoomToPaperOnUpdate, 8192 Initializing, 16384 PrevPlotInit |
| 72 | plot paper units: 0 inches, 1 millimeters, 2 pixels |
| 73 | plot rotation: 0 none, 1 90 degrees counterclockwise, 2 upside-down, 3 90 degrees clockwise |
| 74 | plot type (portion of paper space to output): 0 last screen display, 1 drawing extents, 2 drawing limits, 3 view specified by code 6, 4 window specified by 48/49/140/141, 5 layout information |
| 7 | current style sheet |
| 75 | standard scale type: 0 scaled to fit; 1 1/128"=1', 2 1/64"=1', 3 1/32"=1', 4 1/16"=1', 5 3/32"=1', 6 1/8"=1', 7 3/16"=1', 8 1/4"=1', 9 3/8"=1', 10 1/2"=1', 11 3/4"=1', 12 1"=1', 13 3"=1', 14 6"=1', 15 1'=1'; 16 1:1, 17 1:2, 18 1:4, 19 1:8, 20 1:10, 21 1:16, 22 1:20, 23 1:30, 24 1:40, 25 1:50, 26 1:100, 27 2:1, 28 4:1, 29 8:1, 30 10:1, 31 100:1, 32 1000:1 |
| 147 | floating point scale factor of the standard scale in code 75 |
| 148, 149 | paper image origin X and Y |
| 76 | ShadePlot mode: 0 as displayed, 1 wireframe, 2 hidden, 3 rendered |
| 77 | ShadePlot resolution level: 0 draft, 1 preview, 2 normal, 3 presentation, 4 maximum, 5 custom |
| 78 | ShadePlot custom DPI (100 to 32767), applied only when 77 is 5 |
| 333 | ShadePlot ID/handle (optional) |

A drawing scale for a plot is the ratio **142 / 143** when code 70 bit 16 (UseStandardScale) is clear, else the standard scale of code 75 (also given as the real factor 147).

## LAYOUT

After the common object codes, `100 AcDbPlotSettings` and the PLOTSETTINGS codes above, then `100 AcDbLayout`:

| Code | Meaning |
|---|---|
| 1 | layout name |
| 70 | flag (bits): 1 the PSLTSCALE value for this layout when it is current; 2 the LIMCHECK value |
| 71 | tab order (ordinal in the tab control; the Model tab is always first) |
| 10, 20 | minimum limits (LIMMIN while this layout is current) |
| 11, 21 | maximum limits (LIMMAX) |
| 12, 22, 32 | insertion base point (INSBASE) |
| 14, 24, 34 | minimum extents (EXTMIN) |
| 15, 25, 35 | maximum extents (EXTMAX) |
| 146 | elevation |
| 13, 23, 33 | UCS origin |
| 16, 26, 36 | UCS X axis |
| 17, 27, 37 | UCS Y axis |
| 76 | orthographic UCS type: 0 none, 1 top, 2 bottom, 3 front, 4 back, 5 left, 6 right |
| 330 | handle of this layout's paper space block table record |
| 331 | handle of the viewport last active in this layout |
| 345, 346 | named UCS handle (absent = unnamed); base UCS handle if orthographic (absent with non-zero 76 = WORLD) |
| 333 | shade plot ID |

The BLOCK_RECORD's code 340 points back at its LAYOUT (see [layers-linetypes-and-text-styles](../../tables-and-blocks/layers-linetypes-and-text-styles/SKILL.md)).

## Raster images

- **IMAGEDEF** `100 AcDbRasterImageDef`: owner is the `ACAD_IMAGE_DICT` dictionary; the reactors group lists one `330` IMAGEDEF_REACTOR per instance. `90` class version 0; `1` **file name of the image**; `10, 20` image size in pixels (U, V); `11, 21` default size of one pixel in AutoCAD units; `280` image-is-loaded flag (0 unloaded, 1 loaded); `281` resolution units (0 none, 2 centimeters, 5 inch).
- **IMAGEDEF_REACTOR** `100 AcDbRasterImageDefReactor`: `90` class version 2; `330` object id of the associated image entity.
- **RASTERVARIABLES** `100 AcDbRasterVariables` (owner: the `ACAD_IMAGE_VARS` entry of the named object dictionary): `90` class version 0; `70` display-image-frame flag (0 no frame, 1 frame); `71` image display quality (screen only: 0 draft, 1 high); `72` AutoCAD units for inserting images, i.e. what one AutoCAD unit equals (0 none, 1 millimeter, 2 centimeter, 3 meter, 4 kilometer, 5 inch, 6 foot, 7 yard, 8 mile).
- **WIPEOUTVARIABLES** `100 AcDbRasterVariables` (owner: `ACAD_IMAGE_VARS`): `90` class version 0; `70` display-image-frame flag (0 no frame, 1 display frame).

## UNDERLAYDEFINITION

`100 AcDbUnderlayDefinition`; `1` underlay path and file name; `2` underlay name. Referenced by the underlay entity's code 340.

## SECTION objects (section manager and settings)

- **SECTIONMANAGER** `100 AcDbSectionManager`: `70` requires-full-update flag; `90` number of sections; `330` soft pointer to a section entity (repeated).
- **SECTIONSETTINGS** `100 AcDbSectionSettings`: `90` section type; `91` number of generation settings; then **Section Type Settings** data.
  - Section Type Settings: `1` marker `SectionTypeSettings`; `90` section type; `91` generation option flag; `92` number of source objects with `330` soft pointers (repeated); `331` destination block object; `1` destination file name; `93` number of generation settings; `2` marker `SectionGeometrySettings` followed by the geometry data; `3` marker `SectionTypeSettingsEnd`.
  - Section Geometry Settings: `90` section type; `91` geometry count; `92` bit flags; `63` color; `8` layer name; `6` linetype name; `40` linetype scale; `1` plot style name; `370` line weight; `70` face transparency; `71` edge transparency; `72` hatch pattern type; `2` hatch pattern name; `41` hatch angle; `42` hatch scale; `43` hatch spacing; `3` marker `SectionGeometrySettingsEnd`.

## Source docs

Verbatim copies, for details not covered above:

- [ch07-objects-section/18-layout.md](references/ch07-objects-section-18-layout.md)
- [ch07-objects-section/23-plotsettings.md](references/ch07-objects-section-23-plotsettings.md)
- [ch07-objects-section/24-rastervariables.md](references/ch07-objects-section-24-rastervariables.md)
- [ch07-objects-section/14-imagedef.md](references/ch07-objects-section-14-imagedef.md)
- [ch07-objects-section/15-imagedef-reactor.md](references/ch07-objects-section-15-imagedef-reactor.md)
- [ch07-objects-section/31-underlaydefinition.md](references/ch07-objects-section-31-underlaydefinition.md)
- [ch07-objects-section/34-wipeoutvariables.md](references/ch07-objects-section-34-wipeoutvariables.md)
- [ch07-objects-section/26-section.md](references/ch07-objects-section-26-section.md)
