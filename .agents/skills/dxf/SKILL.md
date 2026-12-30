---
name: dxf
description: 'Documents the DXF (Drawing Exchange Format) CAD file format from the AutoCAD 2012 DXF Reference (Autodesk, February 2011): the group code and value pairs of ASCII and binary DXF files, the HEADER, CLASSES, TABLES, BLOCKS, ENTITIES, OBJECTS and THUMBNAILIMAGE sections, group code value types and the numerical group code table, header variables ($ACADVER, $INSUNITS, $EXTMIN), symbol tables (LAYER, LTYPE, STYLE, DIMSTYLE, VPORT, BLOCK_RECORD), entities (LINE, ARC, CIRCLE, ELLIPSE, LWPOLYLINE, POLYLINE, SPLINE, TEXT, MTEXT, HATCH, DIMENSION, INSERT, VIEWPORT and more), objects (DICTIONARY, LAYOUT, XRECORD), handles, subclass markers, extended data, the object coordinate system (OCS) and the arbitrary axis algorithm, and slide files. Use when writing, parsing, validating or converting DXF files, or when checking what a group code, entity or object field means.'
---

# DXF (Drawing Exchange Format)

DXF is a **tagged data** representation of an AutoCAD drawing. Each value is preceded by an integer **group code** that gives its type and its meaning in the current record. This skill holds the *AutoCAD 2012 DXF Reference* (Autodesk, February 2011, reference u19.1.01). Open the topic for the section or entity you need. Its guide names the exact source page.

## The format in brief

- A file is a sequence of **(group code, value)** pairs. The code is on one line and the value on the next.
- **Sections** run from `0 SECTION` / `2 <name>` to `0 ENDSEC`, in this order: HEADER, CLASSES, TABLES, BLOCKS, ENTITIES, OBJECTS, THUMBNAILIMAGE. The file ends with `0 EOF`.
- Every entity, object, class, table, table entry and separator **starts with a 0 group** naming it (`LINE`, `TABLE`, `LAYER`, `ENDTAB`). A record **ends at the next 0 group**.
- **Entities** are graphical. They appear in BLOCKS and ENTITIES with identical codes. **Objects** are not graphical (dictionaries, layouts…) and live in OBJECTS.
- Optional codes appear only when they differ from their defaults.
- **Never rely on code order inside a record.** Read in a table-driven way and ignore codes you don't know. Each release adds codes.

## Value types by code range

| Codes | Type |
|---|---|
| 0–9 | string (up to 2049 bytes since AutoCAD 2000) |
| 10–39 | double, point coordinates: X in 10–18, Y in 20–28, Z in 30–38 |
| 40–59, 110–149, 210–239, 460–469, 1010–1059 | double |
| 60–79, 170–179, 270–289, 370–389, 400–409, 1060–1070 | 16-bit integer |
| 90–99, 420–429, 440–449, 1071 | 32-bit integer |
| 160–169 | 64-bit integer |
| 290–299 | boolean |
| 100, 102, 300–309, 410–419, 430–439, 470–479, 1000–1009 | string |
| 105, 320–369, 390–399, 480–481 | hex handle or object ID |
| 310–319 | hex string of a binary chunk |
| 999 | comment |

The table is in [group code value types](references/docs/ch01-dxf-format-05-group-code-value-types.md). The meaning of every code is in the numerical group-code reference topic.

## Reading the tables

- **APP:** marks a description for AutoLISP/ObjectARX applications and **DXF:** one for the file. Unmarked descriptions apply to both. "DXF: X value; APP: 3D point" means the file splits the point into 10/20/30 (see [formatting conventions](references/docs/ch01-dxf-format-03-formatting-conventions-in-this-reference.md)).
- **Angles in codes 50–58 are degrees** in DXF files (radians in AutoLISP). Some fields are radians, and their descriptions say so: ELLIPSE parameters (0 to 2π), HATCH gradient angle, LTYPE embedded shape rotation, SURFACE angles.
- Each entity's table says whether its points are in **WCS** or **OCS**. 2D entities (arcs, circles, lightweight polylines, text) use their OCS, defined by the extrusion in code 210. See the OCS topic.

## Minimal writing rules

From the [ASCII file chapter](references/docs/ch09-drawing-interchange-file-formats-01-ascii-dxf-files.md):

- HEADER, any table, the whole TABLES section, and BLOCKS when there are no blocks can all be omitted. An ENTITIES section alone is a usable drawing.
- BLOCKS must come **before** ENTITIES. The LTYPE table must come **before** LAYER.
- Undefined layers used by entities are created with color 7 and CONTINUOUS. `0 EOF` is required.
- Strings are limited to **256 characters** (longer ones make OPEN fail).
- Control characters are written as `^` plus a letter (`^G`), and a literal caret as `^ ` (caret, space).

The reference itself documents what changed in this release ([revisions](references/docs/ch01-dxf-format-02-revisions-to-the-dxf-reference.md)) and how the chapters are organized ([organization](references/docs/ch01-dxf-format-01-organization-of-this-reference.md), [entities and objects](references/docs/ch01-dxf-format-04-object-and-entity-codes.md), [overview](references/docs/ch01-dxf-format-00-overview.md)). Conversion notes: [index](references/docs/index.md).

## Topics

- [file-format](references/file-format.md) — Read and write ASCII and binary DXF: section skeletons, a minimal file, group code lines, the binary sentinel, the thumbnail, and AutoCAD slide and slide library files. · [00-overview](references/docs/ch09-drawing-interchange-file-formats-00-overview.md), [01-ascii-dxf-files](references/docs/ch09-drawing-interchange-file-formats-01-ascii-dxf-files.md), [02-binary-dxf-files](references/docs/ch09-drawing-interchange-file-formats-02-binary-dxf-files.md), [03-slide-files](references/docs/ch09-drawing-interchange-file-formats-03-slide-files.md), [04-slide-library-files](references/docs/ch09-drawing-interchange-file-formats-04-slide-library-files.md), [01-thumbnailimage-section-group-codes](references/docs/ch08-thumbnailimage-section-01-thumbnailimage-section-group-codes.md)
- [header-and-classes](references/header-and-classes.md) — Set or read HEADER variables ($ACADVER, $INSUNITS, $EXTMIN, $HANDSEED, dimension and drawing settings) and the CLASSES section entries. · [01-header-section-group-codes](references/docs/ch02-header-section-01-header-section-group-codes.md), [01-classes-section-group-codes](references/docs/ch03-classes-section-01-classes-section-group-codes.md)
- [tables-and-blocks](references/tables-and-blocks.md) — Write the symbol tables (APPID, BLOCK_RECORD, DIMSTYLE, LAYER, LTYPE, STYLE, UCS, VIEW, VPORT) and BLOCK/ENDBLK definitions. · [01-symbol-table-group-codes](references/docs/ch04-tables-section-01-symbol-table-group-codes.md), [02-common-symbol-table-group-codes](references/docs/ch04-tables-section-02-common-symbol-table-group-codes.md), [03-appid](references/docs/ch04-tables-section-03-appid.md), [04-block-record](references/docs/ch04-tables-section-04-block-record.md), [05-dimstyle](references/docs/ch04-tables-section-05-dimstyle.md), [06-layer](references/docs/ch04-tables-section-06-layer.md), [07-ltype](references/docs/ch04-tables-section-07-ltype.md), [08-style](references/docs/ch04-tables-section-08-style.md), [09-ucs](references/docs/ch04-tables-section-09-ucs.md), [10-view](references/docs/ch04-tables-section-10-view.md), [11-vport](references/docs/ch04-tables-section-11-vport.md), [01-blocks-section-group-codes](references/docs/ch05-blocks-section-01-blocks-section-group-codes.md), [02-block](references/docs/ch05-blocks-section-02-block.md), [03-endblk](references/docs/ch05-blocks-section-03-endblk.md)
- [handles-subclasses-and-xdata](references/handles-subclasses-and-xdata.md) — Link objects with handles and pointer codes, order subclass markers, use extension dictionaries and reactors, and write extended data (1000-1071). · [01-database-objects](references/docs/ch10-advanced-dxf-issues-01-database-objects.md), [02-persistent-inter-object-reference-handles](references/docs/ch10-advanced-dxf-issues-02-persistent-inter-object-reference-handles.md), [03-subclass-markers](references/docs/ch10-advanced-dxf-issues-03-subclass-markers.md), [04-extension-dictionary-and-persistent-reactors](references/docs/ch10-advanced-dxf-issues-04-extension-dictionary-and-persistent-reactors.md), [05-extended-data](references/docs/ch10-advanced-dxf-issues-05-extended-data.md)
- [ocs-and-arbitrary-axis](references/ocs-and-arbitrary-axis.md) — Convert between OCS and WCS for 2D entities with extrusion (210) using the arbitrary axis algorithm. · [06-object-coordinate-systems-ocs](references/docs/ch10-advanced-dxf-issues-06-object-coordinate-systems-ocs.md), [07-arbitrary-axis-algorithm](references/docs/ch10-advanced-dxf-issues-07-arbitrary-axis-algorithm.md)

### entities

- [basic-entities](references/basic-entities.md) — Use the codes common to all entities and the basic geometry: LINE, POINT, CIRCLE, ARC, ELLIPSE, SPLINE, RAY, XLINE, SOLID, TRACE, SHAPE and HELIX. · [01-common-group-codes-for-entities](references/docs/ch06-entities-section-01-common-group-codes-for-entities.md), [18-line](references/docs/ch06-entities-section-18-line.md), [27-point](references/docs/ch06-entities-section-27-point.md), [09-circle](references/docs/ch06-entities-section-09-circle.md), [05-arc](references/docs/ch06-entities-section-05-arc.md), [11-ellipse](references/docs/ch06-entities-section-11-ellipse.md), [35-spline](references/docs/ch06-entities-section-35-spline.md), [29-ray](references/docs/ch06-entities-section-29-ray.md), [46-xline](references/docs/ch06-entities-section-46-xline.md), [34-solid](references/docs/ch06-entities-section-34-solid.md), [41-trace](references/docs/ch06-entities-section-41-trace.md), [33-shape](references/docs/ch06-entities-section-33-shape.md), [13-helix](references/docs/ch06-entities-section-13-helix.md)
- [polylines-and-multilines](references/polylines-and-multilines.md) — Write LWPOLYLINE, the heavyweight POLYLINE with VERTEX and SEQEND, bulges and widths, and MLINE. · [19-lwpolyline](references/docs/ch06-entities-section-19-lwpolyline.md), [28-polyline](references/docs/ch06-entities-section-28-polyline.md), [43-vertex](references/docs/ch06-entities-section-43-vertex.md), [32-seqend](references/docs/ch06-entities-section-32-seqend.md), [21-mline](references/docs/ch06-entities-section-21-mline.md)
- [text-and-attributes](references/text-and-attributes.md) — Write TEXT and MTEXT, block attribute definitions and instances (ATTDEF, ATTRIB), and TABLE entities. · [39-text](references/docs/ch06-entities-section-39-text.md), [24-mtext](references/docs/ch06-entities-section-24-mtext.md), [06-attdef](references/docs/ch06-entities-section-06-attdef.md), [07-attrib](references/docs/ch06-entities-section-07-attrib.md), [38-table](references/docs/ch06-entities-section-38-table.md)
- [dimensions-and-leaders](references/dimensions-and-leaders.md) — Write DIMENSION entities of every type with their definition points and style overrides, LEADER, TOLERANCE, MLEADER and MLEADERSTYLE. · [10-dimension](references/docs/ch06-entities-section-10-dimension.md), [16-leader](references/docs/ch06-entities-section-16-leader.md), [40-tolerance](references/docs/ch06-entities-section-40-tolerance.md), [22-mleaderstyle](references/docs/ch06-entities-section-22-mleaderstyle.md), [23-mleader](references/docs/ch06-entities-section-23-mleader.md)
- [hatches](references/hatches.md) — Write HATCH entities: solid, pattern and gradient fills, polyline and edge boundary paths, pattern definition lines and seed points. · [12-hatch](references/docs/ch06-entities-section-12-hatch.md)
- [inserts-viewports-and-attachments](references/inserts-viewports-and-attachments.md) — Insert blocks with INSERT, place VIEWPORT entities, and attach IMAGE, UNDERLAY, WIPEOUT, OLEFRAME and OLE2FRAME content. · [15-insert](references/docs/ch06-entities-section-15-insert.md), [44-viewport](references/docs/ch06-entities-section-44-viewport.md), [14-image](references/docs/ch06-entities-section-14-image.md), [42-underlay](references/docs/ch06-entities-section-42-underlay.md), [45-wipeout](references/docs/ch06-entities-section-45-wipeout.md), [25-oleframe](references/docs/ch06-entities-section-25-oleframe.md), [26-ole2frame](references/docs/ch06-entities-section-26-ole2frame.md)
- [solids-surfaces-and-3d](references/solids-surfaces-and-3d.md) — Handle 3DFACE, 3DSOLID, BODY, REGION, SURFACE, MESH, LIGHT, SUN, SECTION and proxy entities. · [02-3dface](references/docs/ch06-entities-section-02-3dface.md), [03-3dsolid](references/docs/ch06-entities-section-03-3dsolid.md), [08-body](references/docs/ch06-entities-section-08-body.md), [30-region](references/docs/ch06-entities-section-30-region.md), [37-surface](references/docs/ch06-entities-section-37-surface.md), [20-mesh](references/docs/ch06-entities-section-20-mesh.md), [17-light](references/docs/ch06-entities-section-17-light.md), [36-sun](references/docs/ch06-entities-section-36-sun.md), [31-section](references/docs/ch06-entities-section-31-section.md), [04-acad-proxy-entity](references/docs/ch06-entities-section-04-acad-proxy-entity.md)

### objects

- [dictionaries-and-ownership](references/dictionaries-and-ownership.md) — Build the named object dictionary tree: DICTIONARY, XRECORD, GROUP, placeholders, indexes, filters, sort tables, fields and other bookkeeping objects. · [01-object-section-group-codes](references/docs/ch07-objects-section-01-object-section-group-codes.md), [02-common-group-codes-for-objects](references/docs/ch07-objects-section-02-common-group-codes-for-objects.md), [07-dictionary](references/docs/ch07-objects-section-07-dictionary.md), [04-acdbdictionarywdflt](references/docs/ch07-objects-section-04-acdbdictionarywdflt.md), [05-acdbplaceholder](references/docs/ch07-objects-section-05-acdbplaceholder.md), [08-dictionaryvar](references/docs/ch07-objects-section-08-dictionaryvar.md), [35-xrecord](references/docs/ch07-objects-section-35-xrecord.md), [12-group](references/docs/ch07-objects-section-12-group.md), [03-acad-proxy-object](references/docs/ch07-objects-section-03-acad-proxy-object.md), [22-object-ptr](references/docs/ch07-objects-section-22-object-ptr.md), [13-idbuffer](references/docs/ch07-objects-section-13-idbuffer.md), [16-layer-index](references/docs/ch07-objects-section-16-layer-index.md), [17-layer-filter](references/docs/ch07-objects-section-17-layer-filter.md), [27-spatial-index](references/docs/ch07-objects-section-27-spatial-index.md), [28-spatial-filter](references/docs/ch07-objects-section-28-spatial-filter.md), [29-sortentstable](references/docs/ch07-objects-section-29-sortentstable.md), [33-vba-project](references/docs/ch07-objects-section-33-vba-project.md), [06-datatable](references/docs/ch07-objects-section-06-datatable.md), [10-field](references/docs/ch07-objects-section-10-field.md), [09-dimassoc](references/docs/ch07-objects-section-09-dimassoc.md), [11-geodata](references/docs/ch07-objects-section-11-geodata.md)
- [layouts-and-plot-settings](references/layouts-and-plot-settings.md) — Define LAYOUT and PLOTSETTINGS, image, wipeout and underlay definitions, raster variables and SECTION settings objects. · [18-layout](references/docs/ch07-objects-section-18-layout.md), [23-plotsettings](references/docs/ch07-objects-section-23-plotsettings.md), [14-imagedef](references/docs/ch07-objects-section-14-imagedef.md), [15-imagedef-reactor](references/docs/ch07-objects-section-15-imagedef-reactor.md), [24-rastervariables](references/docs/ch07-objects-section-24-rastervariables.md), [34-wipeoutvariables](references/docs/ch07-objects-section-34-wipeoutvariables.md), [31-underlaydefinition](references/docs/ch07-objects-section-31-underlaydefinition.md), [26-section](references/docs/ch07-objects-section-26-section.md)
- [styles-materials-and-rendering](references/styles-materials-and-rendering.md) — Define MLINESTYLE, TABLESTYLE and VISUALSTYLE objects, MATERIAL, RENDER settings and LIGHTLIST. · [21-mlinestyle](references/docs/ch07-objects-section-21-mlinestyle.md), [30-tablestyle](references/docs/ch07-objects-section-30-tablestyle.md), [32-visualstyle](references/docs/ch07-objects-section-32-visualstyle.md), [20-material](references/docs/ch07-objects-section-20-material.md), [25-render](references/docs/ch07-objects-section-25-render.md), [19-lightlist](references/docs/ch07-objects-section-19-lightlist.md)

### reference

- [group-codes-in-numerical-order](references/docs/ch01-dxf-format-06-group-codes-in-numerical-order.md) — Look up what each group code number means and its value type.

## Source docs

- [index](references/docs/index.md)
- [00-overview](references/docs/ch01-dxf-format-00-overview.md)
- [01-organization-of-this-reference](references/docs/ch01-dxf-format-01-organization-of-this-reference.md)
- [02-revisions-to-the-dxf-reference](references/docs/ch01-dxf-format-02-revisions-to-the-dxf-reference.md)
- [03-formatting-conventions-in-this-reference](references/docs/ch01-dxf-format-03-formatting-conventions-in-this-reference.md)
- [04-object-and-entity-codes](references/docs/ch01-dxf-format-04-object-and-entity-codes.md)
- [05-group-code-value-types](references/docs/ch01-dxf-format-05-group-code-value-types.md)

Use the numbered contents in long documents to read one section.
