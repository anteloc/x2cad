---
name: dictionaries-and-data-objects
description: DXF group codes for DICTIONARY, DICTIONARYVAR, XRECORD (arbitrary application data), GROUP, DATATABLE, IDBUFFER, SORTENTSTABLE draw order, SPATIAL_FILTER xref clip boundaries, FIELD, DIMASSOC associative dimensions, GEODATA, VBA_PROJECT and proxy objects. Use when navigating the object graph, attaching custom data with XRECORD, or interpreting group, draw order or clip data.
---

# DICTIONARY, XRECORD and other data objects

Group codes of the object types that organise and carry data rather than describe drawing styles or layouts: dictionaries, variables, extended records, groups, tables of values, id lists, indexes, fields, dimension associativity, geographic data and proxies. Use it to read the object graph and to attach your own data safely (DICTIONARY with XRECORD). Ownership and common codes are in [objects](../SKILL.md).

All objects start with `0 <type>`, `5 handle` and usually the persistent reactors group `102 {ACAD_REACTORS` / `330 owner dictionary` / `102 }`, then `330 owner object`.

## DICTIONARY

`100 AcDbDictionary`.

| Code | Meaning |
|---|---|
| 280 | hard-owner flag: 1 means the entries are hard-owned |
| 281 | duplicate record cloning flag: 0 not applicable, 1 keep existing, 2 use clone, 3 `<xref>$0$<name>`, 4 `$0$<name>`, 5 unmangle name |
| 3 | entry name (one per entry, optional) |
| 350 | soft-owner handle of the entry object (one per entry, optional) |

AutoCAD keeps mline styles and group definitions as dictionary objects; other applications may create their own dictionaries.

## ACDBDICTIONARYWDFLT (dictionary with default)

A dictionary (`100 AcDbDictionary` with `281`, `3`, `350`) followed by `100 AcDbDictionaryWithDefault` and `340` hard pointer to the default object (currently used only by the plot style dictionary, for the entry named `Normal`).

## DICTIONARYVAR

Named values stored in the database instead of the HEADER (for `setvar`/`getvar`). `100 DictionaryVariables`; `280` object schema number (currently 0); `1` value of the variable. The owner is the `ACDBVARIABLEDICTIONARY`. System variables stored this way include DEFAULTVIEWCATEGORY, DIMADEC, DIMASSOC, DIMDSEP, DRAWORDERCTL, FIELDEVAL, HALOGAP, HIDETEXT, INDEXCTL, INTERSECTIONCOLOR, INTERSECTIONDISPLAY, MSOLESCALE, OBSCOLOR, OBSLTYPE, OLEFRAME, PROJECTNAME, SORTENTS, UPDATETHUMBNAIL and XCLIPFRAME.

## XRECORD: arbitrary application data

`100 AcDbXrecord`; `280` duplicate record cloning flag (same values as DICTIONARY 281); then **any groups with codes 1-369 except 5 and 105**, used by the application in any way. Xrecords are like xdata but not limited in size or order. They are the safe way to store your own data: put one in a dictionary entry under your registered prefix. (Pre-R13c4 AutoCAD drops them on read.)

## ACDBPLACEHOLDER

Only the common codes (handle, reactors, owner). A placeholder object with no data.

## GROUP

`100 AcDbGroup`; `300` group description; `70` unnamed flag (1 unnamed, 0 named); `71` selectability flag (1 selectable, 0 not); `340` hard-pointer handle of an entity in the group (one per member). The owner dictionary is the `ACAD_GROUP` entry of the named object dictionary.

## DATATABLE

`100 AcDbDataTable`; `70` version; `90` number of columns; `91` number of valid rows; `1` table name; then per column `92` column type and `2` column name; then one value per row in each column, written with a code that depends on the type: `71` boolean, `93` integer, `40` double, `3` string, `10,20,30` 2D point (the manual lists 10/20/30), `11,21,31` 3D point, `331` soft pointer to an object, `360` hard-owner ID, `350` soft-owner ID, `340` hard pointer, `330` soft pointer.

## IDBUFFER

A utility list of references: `100 AcDbIdBuffer`; `330` soft-pointer reference to an entity (multiple entries).

## OBJECT_PTR

`0 OBJECT_PTR`, handle, reactors group, and `1001` begin ASE xdata (`DC015`). The class is registered in CLASSES as `CAseDLPNTableRecord`.

## LAYER_INDEX, LAYER_FILTER, SPATIAL_INDEX

- **LAYER_INDEX:** `100 AcDbIndex`; `40` timestamp (Julian date); `100 AcDbLayerIndex`; `8` layer name, `360` hard-owner handle of an IDBUFFER, `90` number of entries in that IDBUFFER (each repeated per layer).
- **LAYER_FILTER:** `100 AcDbFilter`; `100 AcDbLayerFilter`; `8` layer name (repeated).
- **SPATIAL_INDEX:** `100 AcDbIndex`; `40` timestamp; `100 AcDbSpatialIndex`. **Always written empty; it can be ignored.**

## SPATIAL_FILTER (xref clip boundary)

`100 AcDbFilter`; `100 AcDbSpatialFilter`; owner is the `SPATIAL` dictionary.

| Code | Meaning |
|---|---|
| 70 | number of points on the clip boundary: 2 = rectangular (lower-left and upper-right), more than 2 = polyline boundary |
| 10, 20 | clip boundary definition point (OCS, based on an xref scale of 1), repeated |
| 210, 220, 230 | normal of the plane containing the boundary |
| 11, 21, 31 | origin of the clip boundary's local coordinate system |
| 71 | boundary display enabled: 0 disabled, 1 enabled |
| 72 | front clipping plane flag; `40` front distance if set |
| 73 | back clipping plane flag; `41` back distance if set |
| 40 (×12) | 4x3 transformation matrix in column-major order: the inverse of the original block reference (insert) transformation |
| 40 (×12) | 4x3 transformation matrix in column-major order: transforms points into the clip boundary's coordinate system |

## SORTENTSTABLE (draw order)

`100 AcDbSortentsTable`; `330` soft-pointer owner (currently only the `*MODEL_SPACE` or `*PAPER_SPACE` block); `331` soft pointer to an entity (zero or more) paired with `5` sort handle (zero or more). The owner dictionary is `ACAD_SORTENTS`. When the SORTENTS Regen bit (16) is set, entities regenerate in ascending **handle** order; DRAWORDER attaches a SORTENTSTABLE to the block's extension dictionary, giving each entity a different handle to change the order.

## FIELD (`ACAD_FIELD`)

Fields evaluate to text (e.g. in TABLE cells). `1` evaluator ID; `2` field code string; `3` overflow of the field code string; `90` number of child fields with `360` child field ID (hard owner, repeated); `97` number of object IDs used in the field code with `331` soft pointers (repeated); `93` number of data sets in the field; `6` key string for field data (a key-value pair repeats per data set); `7` key string for the evaluated cache (hard-coded `ACFD_FIELD_VALUE`); `90` data type of the field value; the value in `91` (long), `140` (double), `330` (ID), or `92` binary buffer size with `310` binary data; `301` format string; `9` overflow of the format string; `98` length of the format string.

## DIMASSOC (associative dimension)

Links a dimension to its geometry. `100 AcDbDimAssoc`; `330` ID of the dimension object; `90` associativity flag (1 first point, 2 second, 4 third, 8 fourth point reference); `70` trans-space flag; `71` rotated dimension type (parallel, perpendicular); `1` class name (`AcDbOsnapPointRef`); `72` object snap type (0 none, 1 endpoint, 2 midpoint, 3 center, 4 node, 5 quadrant, 6 intersection, 7 insertion, 8 perpendicular, 9 tangent, 10 nearest, 11 apparent intersection, 12 parallel, 13 start point); `331` ID of the main (geometry) object; `73` subentity type of the main object (edge, face); `91` GsMarker (index) of the main object; `301` handle string of an xref object; `40` geometry parameter for the Near osnap; `10,20,30` osnap point (WCS); `332` ID of the intersection object; `74` its subentity type; `92` its GsMarker; `302` handle string of the intersection xref object; `75` hasLastPointRef flag. The dimension updates automatically when the associated geometry is modified.

## GEODATA

`90` object version (1 = 2009, 2 = 2010); `70` type of design coordinates (0 unknown, 1 local grid, 2 projected grid, 3 geographic latitude/longitude); `330` host block table record; `10,20,30` design point (reference point in WCS); `11,21,31` reference point in coordinate system coordinates (only for local grid); `12,22` north direction vector (2D); `40`, `41` horizontal and vertical unit scale (factor converting design coordinates to meters); `91`, `92` horizontal and vertical units per the UnitsValue enumeration (kUnitsUndefined if the scale is not supported); `210,220,230` up direction; `95` scale estimation method (1 none, 2 user specified, 3 grid scale at reference point, 4 prismoidal); `294` sea level correction flag; `141` user specified scale factor; `142` sea level elevation; `143` coordinate projection radius; `301` coordinate system definition string; `302` GeoRSS tag; `305`, `306`, `307` observation from / to / coverage tags; `93` number of geo-mesh points with `13,23` source and `14,24` destination coordinates (repeated); `96` number of faces with `97`, `98`, `99` point indices per face (repeated).

## VBA_PROJECT

`100 AcDbVbaProject`; `90` number of bytes of binary data; `310` binary chunks with the VBA project data.

## ACAD_PROXY_OBJECT

Stands in for an object whose application is not loaded. `100 AcDbProxyObject`; `90` proxy class ID (always 499); `91` the application's class ID (CLASSES order, first is 500); `93` size of the object data in bits; `310` binary data (optional); `330`/`340`/`350`/`360` object IDs ending with `94` = 0; `95` drawing format when it became a proxy (low word AcDbDwgVersion, high word MaintenanceReleaseVersion); `70` original custom object data format (0 DWG, 1 DXF). Group 92 is not used; proxy objects never have graphics.

## Source docs

Verbatim copies, for details not covered above:

- [ch07-objects-section/07-dictionary.md](references/ch07-objects-section-07-dictionary.md)
- [ch07-objects-section/04-acdbdictionarywdflt.md](references/ch07-objects-section-04-acdbdictionarywdflt.md)
- [ch07-objects-section/08-dictionaryvar.md](references/ch07-objects-section-08-dictionaryvar.md)
- [ch07-objects-section/35-xrecord.md](references/ch07-objects-section-35-xrecord.md)
- [ch07-objects-section/05-acdbplaceholder.md](references/ch07-objects-section-05-acdbplaceholder.md)
- [ch07-objects-section/06-datatable.md](references/ch07-objects-section-06-datatable.md)
- [ch07-objects-section/12-group.md](references/ch07-objects-section-12-group.md)
- [ch07-objects-section/13-idbuffer.md](references/ch07-objects-section-13-idbuffer.md)
- [ch07-objects-section/22-object-ptr.md](references/ch07-objects-section-22-object-ptr.md)
- [ch07-objects-section/16-layer-index.md](references/ch07-objects-section-16-layer-index.md)
- [ch07-objects-section/17-layer-filter.md](references/ch07-objects-section-17-layer-filter.md)
- [ch07-objects-section/29-sortentstable.md](references/ch07-objects-section-29-sortentstable.md)
- [ch07-objects-section/27-spatial-index.md](references/ch07-objects-section-27-spatial-index.md)
- [ch07-objects-section/28-spatial-filter.md](references/ch07-objects-section-28-spatial-filter.md)
- [ch07-objects-section/10-field.md](references/ch07-objects-section-10-field.md)
- [ch07-objects-section/09-dimassoc.md](references/ch07-objects-section-09-dimassoc.md)
- [ch07-objects-section/33-vba-project.md](references/ch07-objects-section-33-vba-project.md)
- [ch07-objects-section/03-acad-proxy-object.md](references/ch07-objects-section-03-acad-proxy-object.md)
- [ch07-objects-section/11-geodata.md](references/ch07-objects-section-11-geodata.md)
