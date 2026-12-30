# 3D, Modeler, Lighting and Proxy Entities

Use this to recognize, preserve or skip 3D and rendering entities. For 2D conversion, most of them can be skipped, except **3DFACE**, which is plain geometry. The common entity codes come first in every record.

## 3DFACE (`references/docs/ch06-entities-section-02-3dface.md`)

`100 AcDbFace` takes these codes:

- 10, 11, 12 and 13: four corners in **WCS**. If only three are given, the fourth equals the third.
- 70: invisible edges, as bits 1, 2, 4 and 8 for the first to fourth edge.

Draw the edges whose bit is clear.

## Modeler geometry: 3DSOLID, BODY, REGION, SURFACE

- `100 AcDbModelerGeometry` holds 70 (format version, currently 1), then **proprietary modeler data** in 1 lines (each under 255 characters) and 3 continuation lines.
- This data is not documented here. You cannot get the geometry from the DXF codes alone, so preserve it verbatim or skip it.
- 3DSOLID adds `100 AcDb3dSolid` with 350 for its history object.
- SURFACE adds `100 AcDbSurface` (71/72 isoline counts) and one subtype:
  - `AcDbExtrudedSurface`, `AcDbLoftedSurface`, `AcDbRevolvedSurface` or `AcDbSweptSurface`;
  - each with 4×4 transform matrices (16 reals) and binary data in 310;
  - its **angles are in radians**.
- Pages: `references/docs/ch06-entities-section-03-3dsolid.md`, `references/docs/ch06-entities-section-08-body.md`, `references/docs/ch06-entities-section-30-region.md` and `references/docs/ch06-entities-section-37-surface.md`.

## MESH (`references/docs/ch06-entities-section-20-mesh.md`)

`100 AcDbSubDMesh` takes these codes:

- 71 version, 72 blend crease, 91 subdivision level;
- 92 vertex count, then **10/20/30 per vertex**;
- 93 face-list size, then **90 items** (usually read as, per face, a vertex count followed by its indices, which this page doesn't spell out);
- 94 edges and 95 creases with 140 values;
- 90 count of sub-entities with overridden properties (color, material, transparency, mapper).

A wireframe export can draw the faces from the level-0 vertices.

## Lights and sun

- **LIGHT** (`references/docs/ch06-entities-section-17-light.md`), `AcDbLight`:
  - 1 name, 70 type (1 distant, 2 point, 3 spot);
  - 40 intensity, 10 position, 11 target;
  - 72 attenuation and its limits, 50/51 hotspot and falloff;
  - shadow settings.
- **SUN** (`references/docs/ch06-entities-section-36-sun.md`), `AcDbSun`: status, 63 color, intensity, 91 Julian day, 92 seconds past midnight, daylight saving, shadow type and size.

## SECTION (`references/docs/ch06-entities-section-31-section.md`)

`AcDbSection` defines a section plane:

- state and flags, 1 name;
- 10 vertical direction, 40/41 top and bottom height;
- 92 vertex count with 11 vertices, and 93 with 12 back-line vertices;
- 360 the SECTION settings object.

## ACAD_PROXY_ENTITY (`references/docs/ch06-entities-section-04-acad-proxy-entity.md`)

A stand-in for an entity of an application that isn't loaded. `100 AcDbProxyEntity` takes these codes:

- **90 always 498**;
- 91 the application's class ID, numbered **500 + the class's position in CLASSES**;
- 92 graphics byte count with 310 graphics data, and 93 entity bit count with 310 entity data;
- 330/340 object IDs, ended by 94 = 0;
- 95 drawing format and 70 original data format (0 DWG, 1 DXF).

Its proxy graphics are binary, so a converter usually skips it.

## Source docs

- `references/docs/ch06-entities-section-02-3dface.md`
- `references/docs/ch06-entities-section-03-3dsolid.md`
- `references/docs/ch06-entities-section-08-body.md`
- `references/docs/ch06-entities-section-30-region.md`
- `references/docs/ch06-entities-section-37-surface.md`
- `references/docs/ch06-entities-section-20-mesh.md`
- `references/docs/ch06-entities-section-17-light.md`
- `references/docs/ch06-entities-section-36-sun.md`
- `references/docs/ch06-entities-section-31-section.md`
- `references/docs/ch06-entities-section-04-acad-proxy-entity.md`
