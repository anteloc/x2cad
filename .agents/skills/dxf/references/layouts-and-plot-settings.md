# Layouts, Plot Settings and Definition Objects

Use this to read page setups, paper size and plot scale, find an image's file, or interpret section settings. Each object has its own page, `references/docs/ch07-objects-section-NN-<name>.md`.

## PLOTSETTINGS (`references/docs/ch07-objects-section-23-plotsettings.md`)

`100 AcDbPlotSettings` takes these codes:

| Code | Meaning |
|---|---|
| 1 / 2 / 4 / 6 / 7 | page setup name / printer or configuration file / paper size / plot view name / style sheet |
| 40–43 | unprintable margins: left, bottom, right, top (mm) |
| 44 / 45 | **paper width and height (mm)** |
| 46 / 47 | plot origin offset (mm) |
| 48, 49, 140, 141 | plot window. The PDF repeats the labels "X lower-left", "Y upper-right" for both pairs, a copy error. Read them as lower-left X, Y and upper-right X, Y (an inference) |
| **142 / 143** | custom scale: paper units / drawing units |
| 70 | flags: 1 plot viewport borders, 2 show plot styles, 4 centered, 8 hidden, **16 use standard scale**, 32 plot styles, 64 scale lineweights, 128 print lineweights, 512 viewports first, 1024 model type… |
| 72 | paper units: 0 inches, 1 mm, 2 pixels |
| 73 | rotation: 0 none, 1 90° counterclockwise, 2 upside down, 3 90° clockwise |
| 74 | plot type: 0 last screen, 1 extents, 2 limits, 3 view (6), 4 window (48–141), 5 layout |
| 75 / 147 | standard scale code (0 fit, 16 = 1:1, …) and its factor |
| 148 / 149 | paper image origin |
| 76–78, 333 | shade plot mode, resolution, DPI, handle |

**Plot scale:** use 142/143 unless flag 16 is set, in which case 75 (factor 147) applies. That combination is inferred from the flag name.

## LAYOUT (`references/docs/ch07-objects-section-18-layout.md`)

A LAYOUT is the PLOTSETTINGS codes, then `100 AcDbLayout` with:

- 1 name, 70 flags (1 PSLTSCALE, 2 LIMCHECK), 71 tab order (Model is first);
- 10/11 limits, 12 insertion base, 14/15 extents, 146 elevation;
- 13/16/17 UCS origin and axes, 76 orthographic type;
- **330 its paper-space BLOCK_RECORD** and 331 the last active VIEWPORT;
- 345/346 UCS handles.

The BLOCK_RECORD's 340 points back at the layout. Entities in a layout's block are its paper-space content, and its VIEWPORT entities show model space.

## Images, wipeouts and underlays

- **IMAGEDEF** (`references/docs/ch07-objects-section-14-imagedef.md`), `AcDbRasterImageDef`:
  - **1 the image file name**;
  - 10 size in pixels, 11 default pixel size in drawing units;
  - 280 loaded flag;
  - 281 resolution units (0 none, 2 cm, 5 inch).
  - The IMAGE entity points here with 340. IMAGEDEF_REACTOR (`references/docs/ch07-objects-section-15-imagedef-reactor.md`) links each image back.
- **RASTERVARIABLES** (`references/docs/ch07-objects-section-24-rastervariables.md`): image frame display, display quality, and the unit for inserting images.
- **WIPEOUTVARIABLES** (`references/docs/ch07-objects-section-34-wipeoutvariables.md`): whether the wipeout frame shows.
- **UNDERLAYDEFINITION** (`references/docs/ch07-objects-section-31-underlaydefinition.md`): 1 the underlay path and file name, 2 the underlay name, for the DWF/DGN underlay entities.

## SECTION settings (`references/docs/ch07-objects-section-26-section.md`)

These are the `SECTIONMANAGER` and `SECTIONSETTINGS` objects, with their section-type and geometry-settings groups, behind SECTION entities (whose 360 points to the settings). You only need them to reproduce section views.

## Source docs

- `references/docs/ch07-objects-section-18-layout.md`
- `references/docs/ch07-objects-section-23-plotsettings.md`
- `references/docs/ch07-objects-section-14-imagedef.md`
- `references/docs/ch07-objects-section-15-imagedef-reactor.md`
- `references/docs/ch07-objects-section-24-rastervariables.md`
- `references/docs/ch07-objects-section-34-wipeoutvariables.md`
- `references/docs/ch07-objects-section-31-underlaydefinition.md`
- `references/docs/ch07-objects-section-26-section.md`
