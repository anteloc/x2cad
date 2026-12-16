---
name: solids-surfaces-and-3d
description: 'DXF group codes for 3D and rendering entities: 3DFACE, 3DSOLID, BODY and REGION (proprietary modeler data), SURFACE types, MESH subdivision meshes, HELIX, LIGHT, SUN, SECTION and proxy entities. Use when reading 3D faces, or when you need to recognise, preserve or skip solids, surfaces and other 3D entities in a DXF file.'
---

# 3DFACE, 3D solids, surfaces, MESH, HELIX, LIGHT, SUN, SECTION and proxy entities

Group codes for 3D and rendering entities. For 2D drawing conversion almost all of these can be skipped, except **3DFACE**, which is plain geometry. Use this when you must recognise, preserve or skip them. Common entity codes are in [entities](../SKILL.md).

## 3DFACE

`100 AcDbFace`; `10,20,30`, `11,21,31`, `12,22,32`, `13,23,33` first to fourth corners (WCS); **if only three corners are entered the fourth equals the third**; `70` invisible edge flags (optional, default 0): 1 first edge, 2 second, 4 third, 8 fourth edge is invisible (add bits).

## Modeler geometry: 3DSOLID, BODY, REGION

These entities store **proprietary modeler data (ACIS)**, not readable geometry. Subclass `100 AcDbModelerGeometry`; `70` modeler format version number (currently 1); `1` proprietary data lines (each under 255 characters); `3` additional proprietary lines (if the previous group 1 string exceeds 255 characters, optional). 3DSOLID adds `100 AcDb3dSolid` and `350` soft-owner handle of the history object. To handle them in a converter, skip the entity (or keep the raw groups unchanged when round-tripping).

## SURFACE

Common codes: `100 AcDbModelerGeometry` with `70`, `1`, `3` as above, then `100 AcDbSurface`; `71` number of U isolines; `72` number of V isolines. Then one of four subtypes (matrices are 16 reals, row major, default identity):

| Subtype | Subclass marker and codes |
|---|---|
| Extruded | `AcDbExtrudedSurface`: `90` class ID; `90` size of binary data; `310` binary data; `10,20,30` sweep vector; `40` transform matrix of extruded entity; `42` draft angle (radians); `43` draft start distance; `44` draft end distance; `45` twist angle; `48` scale factor; `49` align angle (radians); `46` sweep entity transform; `47` path entity transform; `290` solid flag; `70` sweep alignment option (0 none, 1 align sweep entity to path, 2 translate sweep entity to path, 3 translate path to sweep entity); `292` align start; `293` bank; `294` base point set; `295` sweep entity transform computed; `296` path entity transform computed; `11,21,31` reference vector for controlling twist |
| Lofted | `AcDbLoftedSurface`: `40` transform matrix of loft entity; entity data for cross sections, guide curves and path curves follows; `70` plane normal lofting type; `41`, `42` start and end draft angle (radians); `43`, `44` start and end draft magnitude; flags `290` arc length parametrization, `291` no twist, `292` align direction, `293` create simple surfaces, `294` create closed surface, `295` solid, `296` create ruled surface, `297` virtual guide |
| Revolved | `AcDbRevolvedSurface`: `90` id of revolve entity; `90` size of binary data; `310` binary data; `10,20,30` axis point; `11,21,31` axis vector; `40` revolve angle (radians); `41` start angle (radians); `42` transform matrix of revolved entity; `43` draft angle (radians); `44`, `45` start and end draft distance; `46` twist angle (radians); `290` solid flag; `291` close to axis flag |
| Swept | `AcDbSweptSurface`: `90` id of sweep entity, `90` size, `310` binary data; `90` id of path entity, `90` size, `310` proprietary data; `40` transform of sweep entity; `41` transform of path entity; `42` draft angle (radians); `43`, `44` draft start / end distance; `45` twist angle; `48` scale factor; `49` align angle (radians); `46`, `47` sweep / path entity transforms; `290` solid flag; `70` sweep alignment option (as extruded); `292`-`296` flags (align start, bank, base point set, sweep / path transform computed); `11,21,31` reference vector for controlling twist |

## MESH (subdivision mesh)

`100 AcDbSubDMesh`; `71` version number; `72` blend crease property (0 off, 1 on); `91` number of subdivision levels; `92` vertex count of level 0, then `10,20,30` vertex positions (one per vertex); `93` size of the face list of level 0, then `90` face list items; `94` edge count of level 0, then `90` vertex index of each edge; `95` edge crease count of level 0, then `140` edge crease values; `90` count of sub-entities whose properties are overridden, each with `91` sub-entity marker, `92` count of overridden properties, `90` property type (0 color, 1 material, 2 transparency, 3 material mapper). The face list is the usual "count, then indices" sequence.

## HELIX

A spline entity with extra helix data: after the spline codes (see [lines-arcs-and-curves](../lines-arcs-and-curves/SKILL.md)), `100 AcDbHelix`; `90` major release number; `91` maintenance release number; `10,20,30` axis base point; `11,21,31` start point; `12,22,32` axis vector; `40` radius; `41` number of turns; `42` turn height; `290` handedness (0 left, 1 right); `280` constrain type (0 turn height, 1 turns, 2 height).

## LIGHT

`100 AcDbLight`; `90` version; `1` light name; `70` type (1 distant, 2 point, 3 spot); `290` status; `291` plot glyph; `40` intensity; `10,20,30` position; `11,21,31` target location; `72` attenuation type (0 none, 1 inverse linear, 2 inverse square); `292` use attenuation limits; `41`, `42` attenuation start / end limit; `50` hotspot angle; `51` falloff angle; `293` cast shadows; `73` shadow type (0 ray traced, 1 shadow maps); `91` shadow map size; `280` shadow map softness.

## SUN

`100 AcDbSun`; `90` version; `290` status; `63` color; `40` intensity; `291` shadows; `91` Julian day; `92` time in seconds past midnight; `292` daylight savings time; `70` shadow type (0 ray traced, 1 shadow maps); `71` shadow map size; `280` shadow softness.

## SECTION (entity)

`100 AcDbSection`; `90` section state; `91` section flags; `1` name; `10,20,30` vertical direction; `40` top height; `41` bottom height; `70` indicator transparency; `63`, `411` indicator color; `92` number of vertices followed by `11,21,31` vertices; `93` number of back line vertices followed by `12,22,32` back line vertices; `360` hard-pointer handle of the geometry settings object. (A SECTION *object* with the same name exists; see [layouts-and-plot-settings](../../objects/layouts-and-plot-settings/SKILL.md).)

## ACAD_PROXY_ENTITY

Stands in for an entity of an application that was not loaded. `100 AcDbProxyEntity`; `90` proxy entity class ID (always 498); `91` the application entity's class ID (numbered from 500 in CLASSES order: the first class is 500, the next 501); `92` size of graphics data in bytes with `310` binary graphics data; `93` size of entity data in bits with `310` binary entity data; `330`/`340`/`350`/`360` object IDs (repeatable) ending with `94` = 0; `95` object drawing format when it became a proxy (32-bit unsigned: low word `AcDbDwgVersion`, high word `MaintenanceReleaseVersion`); `70` original custom object data format (0 DWG, 1 DXF). The matching CLASS record carries the proxy capability flags (see [header-and-classes](../../header-and-classes/SKILL.md)).

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/02-3dface.md](references/ch06-entities-section-02-3dface.md)
- [ch06-entities-section/03-3dsolid.md](references/ch06-entities-section-03-3dsolid.md)
- [ch06-entities-section/08-body.md](references/ch06-entities-section-08-body.md)
- [ch06-entities-section/30-region.md](references/ch06-entities-section-30-region.md)
- [ch06-entities-section/37-surface.md](references/ch06-entities-section-37-surface.md)
- [ch06-entities-section/20-mesh.md](references/ch06-entities-section-20-mesh.md)
- [ch06-entities-section/13-helix.md](references/ch06-entities-section-13-helix.md)
- [ch06-entities-section/17-light.md](references/ch06-entities-section-17-light.md)
- [ch06-entities-section/36-sun.md](references/ch06-entities-section-36-sun.md)
- [ch06-entities-section/31-section.md](references/ch06-entities-section-31-section.md)
- [ch06-entities-section/04-acad-proxy-entity.md](references/ch06-entities-section-04-acad-proxy-entity.md)
