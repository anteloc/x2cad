---
name: styles-materials-and-rendering
description: DXF group codes for MLINESTYLE, TABLESTYLE, VISUALSTYLE, MATERIAL (colors and texture maps), RENDERENVIRONMENT, MENTALRAYRENDERSETTINGS, RENDERGLOBAL and LIGHTLIST objects. Use when reading multiline or table styles, or when preserving material, visual style and render data in a DXF file.
---

# MLINESTYLE, TABLESTYLE, VISUALSTYLE, MATERIAL, RENDER objects and LIGHTLIST

Group codes of the style and appearance objects: multiline and table styles, visual styles, materials with their texture maps, render environment and settings, and the light list. Use it when reading styles referenced by MLINE and TABLE entities or when preserving material and render data. Ownership and common codes are in [objects](../SKILL.md); the entities that use these are in [polylines-and-multilines](../../entities/polylines-and-multilines/SKILL.md) and [text-and-attributes](../../entities/text-and-attributes/SKILL.md).

## MLINESTYLE

`100 AcDbMlineStyle`; the owner dictionary is always the `ACAD_MLINESTYLE` entry of the named object dictionary.

| Code | Meaning |
|---|---|
| 2 | style name (redundant with the dictionary; read, do not modify) |
| 70 | flags: 1 fill on, 2 display miters, 16 start square (line) cap, 32 start inner arcs cap, 64 start round (outer arcs) cap, 256 end square cap, 512 end inner arcs cap, 1024 end round cap |
| 3 | style description (255 characters maximum) |
| 62 | fill color (default 256) |
| 51, 52 | start and end angle (default 90 degrees) |
| 71 | number of elements |
| 49 | element offset (one per element) |
| 62 | element color (default 0), one per element |
| 6 | element linetype (default BYLAYER), one per element |

The `2` name in the MLINE entity and in MLINESTYLE is redundant: the correct fields to modify are the entity's `340` handle and the `3` entry name in the MLINESTYLE dictionary (the group before the `350` handle).

## TABLESTYLE

`100 AcDbTableStyle`; owner is the `ACAD_TABLESTYLE` entry of the named object dictionary.

`280` version (0 = 2010); `3` description (255 characters max); `70` flow direction (0 down, 1 up); `71` flags (bit coded); `40`, `41` horizontal and vertical cell margin (default 0.06); `280` title suppressed (0/1); `281` column heading suppressed (0/1). The following groups repeat for every cell type: `7` text style name (default STANDARD); `140` text height; `170` cell alignment; `62` text color (default BYBLOCK); `63` cell fill color (default 7); `283` background color enabled (default 0); `90` cell data type; `91` cell unit type; `274`-`279` lineweight for each border type (default kLnWtByBlock); `284`-`289` visibility of each border type (default 1: visible; 0 invisible); `64`-`69` color of each border type (default BYBLOCK).

## VISUALSTYLE

`100 AcDbVisualStyle`: `2` description; `70` type; `71` face lighting model (0 invisible, 1 visible, 2 Phong, 3 Gooch); `72` face lighting quality (0 none, 1 per face, 2 per vertex); `73` face color mode (0 none, 1 object color, 2 background color, 3 custom, 4 mono, 5 tinted, 6 desaturated); `90` face modifiers (0 none, 1 opacity, 2 specular); `40` face opacity level; `41` face specular level; `62`, `63` color; `421` face style mono color; `74` edge style model (0 none, 1 isolines, 2 facet edges); `91` edge style; `64` edge intersection color; `65` edge obscured color; `75` edge obscured linetype; `175` edge intersection linetype; `42` edge crease angle; `92` edge modifiers; `66` edge color; `43` edge opacity level; `76` edge width; `77` edge overhang; `78` edge jitter; `67` edge silhouette color; `79` edge silhouette width; `170` edge halo gap; `171` number of edge isolines; `290` edge hide precision flag; `174` edge style apply flag; `93` display style display settings; `44` brightness; `173` shadow type; `291` internal use flag.

## MATERIAL

`100 AcDbMaterial`; owner is the `ACAD_MATERIAL` entry of the named object dictionary. `1` material name; `2` description.

**Colors** (method: 0 use current color, 1 override current color; factor 0.0 to 1.0, default 1.0; value is an unsigned 32-bit `AcCmEntityColor`):

| Channel | Method | Factor | Value | Other |
|---|---|---|---|---|
| Ambient | 70 | 40 | 90 | |
| Diffuse | 71 | 41 | 91 | |
| Specular | 76 | 45 | 92 | `44` gloss factor (default 0.5) |

**Texture maps.** Each map has a blend factor, a source (0 use current scene, 1 use image file; a null file name means no map; default 1), a file name, a mapper projection method (1 planar, 2 box, 3 cylinder, 4 sphere), a tiling method (1 tile, 2 crop, 3 clamp), an auto-transform bit set (1 none, 2 scale the mapper to the entity extents and translate to the entity origin, 4 include the block transform; default 1) and a 16-real row-major transform matrix (default identity):

| Map | Blend | Source | File | Projection | Tiling | Auto transform | Matrix |
|---|---|---|---|---|---|---|---|
| Diffuse | 42 | 72 | 3 | 73 | 74 | 75 | 43 |
| Specular | 46 | 77 | 4 | 78 | 79 | 170 | 47 |
| Reflection | 48 | 171 | 6 | 172 | 173 | 174 | 49 |
| Opacity | 141 | 175 | 7 | 176 | 177 | 178 | 142 |
| Bump | 143 | 179 | 8 | 270 | 271 | 272 | 144 |
| Refraction | 146 | 273 | 9 | 274 | 275 | 276 | 147 |

Other codes: `140` opacity percent (default 1.0); `145` refraction index (default 1.0). Later codes (the manual lists them only by name; the normal map reuses the code numbers of the diffuse map in a later block): `460` color bleed scale; `461` indirect dump scale; `462` reflectance scale; `463` transmittance scale; `290` two-sided material; `464` luminance; `270` luminance mode (also used for map UTile); `271` normal map method; `465` normal map strength; normal map blend factor `42`, source `72`, file name `3`, projection `73`, tiling `74`, auto transform `75`, transform `43`; `293` materials anonymous; `272` global illumination mode; `273` final gather mode; `300` GenProcName; `291` GenProcValBool; `271` GenProcValInt; `469` GenProcValReal; `301` GenProcValText; `292` GenProcTableEnd; `62` GenProcValColorIndex; `420` GenProcValColorRGB; `430` GenProcValColorName; `148` translucence; `90` self-illumination; `468` reflectivity; `93` illumination model; `94` channel flags.

## LIGHTLIST

`100 AcDbLightList`; owner is the `ACAD_LIGHT` entry of the named object dictionary. `90` version number; `90` number of lights; `5` light handle and `1` light name, one pair per light.

## Render objects

- **RENDERENVIRONMENT** (`ACAD_RENDER_ENVIRONMENT` entry), `100 AcDbRenderEnvironment`: `90` class version 1; `290` fog enabled; `290` fog in background; `280` ×3 fog color red, green, blue; `40` ×2 fog density near and far (percent); `40` ×2 near and far distance as a percentage of the camera to far clipping plane distance; `290` environment image flag; `1` environment image file name (may be blank if the flag is 0).
- **MENTALRAYRENDERSETTINGS** `100 AcDbRenderSettings` then `100 AcDbMentalRayRenderSettings`: render preset name (`1`), render materials flag, texture sampling quality, back-faces and shadows flags, preview image name; sampling rates (min, max), sampling filter type (0 box, 1 triangle, 2 Gauss, 3 Mitchell, 4 Lanczos), filter width and height, sampling contrast color RGBA; shadow mode (0 simple, 1 sort, 2 segment), shadow map flag, ray tracing flag and depths (reflections, refractions, maximum); global illumination flag, photons per sample, radius flag and sample radius, photons per light, photon trace depths; final gather flag, ray count, radius flags, pixels flag, min/max sample radius; luminance scale; diagnostic mode (0 off, 1 grid, 2 photon, 4 BSP) with its grid mode (0 object, 1 world, 2 camera), grid size, photon mode (0 density, 1 irradiance), BSP mode (0 depth, 1 size); export MI statistics flag and file name; tile size; tile order (0 Hilbert, 1 spiral, 2 left to right, 3 right to left, 4 top to bottom, 5 bottom to top); memory limit.
- **RENDERGLOBAL** (`ACAD_RENDER_GLOBAL` entry), `100 AcDbRenderGlobal`: `90` class version 2; `90` render procedure (0 view, 1 crop, 2 selection); `90` render destination (0 render window, 1 viewport); `290` save to file flag; `1` rendered image file name; `90` image width; `90` image height; `290` predefined presets first flag; `290` high info level flag.

## Source docs

Verbatim copies, for details not covered above:

- [ch07-objects-section/21-mlinestyle.md](references/ch07-objects-section-21-mlinestyle.md)
- [ch07-objects-section/30-tablestyle.md](references/ch07-objects-section-30-tablestyle.md)
- [ch07-objects-section/32-visualstyle.md](references/ch07-objects-section-32-visualstyle.md)
- [ch07-objects-section/20-material.md](references/ch07-objects-section-20-material.md)
- [ch07-objects-section/25-render.md](references/ch07-objects-section-25-render.md)
- [ch07-objects-section/19-lightlist.md](references/ch07-objects-section-19-lightlist.md)
