---
name: dxf
description: 'Reference for the DXF (Drawing Exchange Format) CAD file format, from the AutoCAD 2012 DXF Reference: how an ASCII or binary DXF file is organized as group code and value pairs in the HEADER, CLASSES, TABLES, BLOCKS, ENTITIES, OBJECTS and THUMBNAILIMAGE sections, the group-code value types, the minimal structure to read or write a valid file, and where each entity, table, header variable and object is documented. Use when reading, parsing, writing, validating or converting DXF files, or when a task mentions DXF, group codes, AutoCAD drawing interchange, entities such as LINE, ARC, CIRCLE, LWPOLYLINE, TEXT, HATCH, INSERT or DIMENSION, layers, blocks, or $ACADVER and $INSUNITS.'
---

# DXF (Drawing Exchange Format)

DXF is a **tagged data** representation of everything in an AutoCAD drawing: each data element in the file is preceded by an integer **group code** that says what type of data follows and what it means for the current object. This skill is built from the *AutoCAD 2012 DXF Reference* (Autodesk, February 2011). Use it to read, write, validate or convert DXF files (for example to and from SVG or HP-GL/2), and to look up exact group codes for entities, tables, objects and header variables. Open the subskill for the part you need; the verbatim reference pages are in each skill's `references/` folder.

## The format in one page

- A DXF file is a sequence of **(group code, value)** pairs. Each code and each value is on **its own line**: the code line, then the value line. Value types follow from the code range (table below).
- The file is organized into **sections**. A section starts with `0` / `SECTION`, then `2` / `<section name>`, and ends with `0` / `ENDSEC`. The file ends with `0` / `EOF`.
- Order of sections: `HEADER` (drawing variables), `CLASSES` (application-defined classes), `TABLES` (symbol tables), `BLOCKS` (block definitions), `ENTITIES` (graphical objects), `OBJECTS` (non-graphical objects), `THUMBNAILIMAGE` (optional preview).
- **Entities, objects, classes, tables, table entries and file separators** each start with a `0` group followed by a name (`LINE`, `TABLE`, `LAYER`, `ENDTAB`...). The **end of an entity is the next `0` group**. Do not rely on the order of the other group codes inside an entity.
- **Entities** have a graphical representation (appear in BLOCKS and ENTITIES with identical group codes); **objects** do not (dictionaries, groups, layouts; they live in OBJECTS).
- Some groups always appear; others (marked *optional* in the reference) appear only when their value differs from the default.

```text
  0
SECTION
  2
ENTITIES
  0
LINE
  8
Polygon
 10
0.0
 20
0.0
 11
10.0
 21
5.0
  0
ENDSEC
  0
EOF
```

The manual notes AutoCAD accepts this minimal form (a file with only an ENTITIES section): any properly formatted item on the line where data is expected is accepted. Leading spaces on code lines are trimmed by readers; string values must not have leading spaces unless meant.

## Group code value types

| Code range | Value type |
|---|---|
| 0-9 | string (up to 2049 single-byte characters, not counting the newline) |
| 10-39 | double-precision 3D point value (X in 10-18, Y in 20-28, Z in 30-38) |
| 40-59 | double-precision floating-point value |
| 60-79 | 16-bit integer |
| 90-99 | 32-bit integer |
| 100, 102 | string (255 characters max; fewer for Unicode) |
| 105 | string: hexadecimal handle |
| 110-149 | double-precision floating point (110-119, 120-129, 130-139 are point components; 140-149 scalars) |
| 160-169 | 64-bit integer |
| 170-179, 270-289 | 16-bit integer |
| 210-239 | double-precision floating point (extrusion direction and similar) |
| 290-299 | boolean flag |
| 300-309 | arbitrary text string |
| 310-319 | string of hex digits for a binary chunk |
| 320-329 | string: hex handle (taken as is) |
| 330-369 | string: hex object ID / handle (pointers and owners) |
| 370-389 | 16-bit integer (lineweight, plot style type) |
| 390-399 | string: hex handle (plot style object) |
| 400-409 | 16-bit integer |
| 410-419 | string |
| 420-429 | 32-bit integer (true color) |
| 430-439 | string |
| 440-449 | 32-bit integer |
| 450-459 | long |
| 460-469 | double-precision floating point |
| 470-479 | string |
| 480-481 | string: hex handle |
| 999 | comment string |
| 1000-1009 | string (extended data) |
| 1010-1059 | double-precision floating point (extended data) |
| 1060-1070 | 16-bit integer (extended data) |
| 1071 | 32-bit integer (extended data) |

Full code-by-code meanings: [group-code-reference](group-code-reference/SKILL.md).

## Reference conventions

- In the reference, descriptions prefixed **APP:** apply to AutoLISP/ObjectARX applications, **DXF:** to the file; unprefixed ones apply to both. For points, "DXF: X value; APP: 3D point" means the file stores X in code 10 (and Y, Z in 20, 30 ...) while applications see a list of three reals.
- **Angles** are written in **degrees** in DXF files (radians in AutoLISP/ObjectARX).
- Points of an entity are generally in its **OCS** (object coordinate system), some in the WCS: see [ocs-and-arbitrary-axis](ocs-and-arbitrary-axis/SKILL.md).
- Write readers **table-driven**: ignore undefined group codes and assume nothing about their order. Each new AutoCAD release adds group codes to entities.
- Strings are limited to 256 characters in DXF files (longer ones are truncated on save and make OPEN/INSERT fail). Control characters in strings are written as `^G` style (caret + letter); a caret in text is written `^ `.

## Writing and reading

- **Reading** is easy: read two lines at a time (code, value), track the current section and the last `0` name, keep the codes you care about, skip everything else. Do not use the table's `70` count as an index (deleted entries are not written).
- **Writing** (what may be omitted): the whole HEADER; any table, or the whole TABLES section; BLOCKS if no block is used. If present, BLOCKS must come **before** ENTITIES; an LTYPE table must come **before** the LAYER table; layer names used by entities but not defined are created automatically with color 7 and the CONTINUOUS linetype; the final `EOF` is required.
- Details, samples and the binary format: [file-format](file-format/SKILL.md).

*(Not from the manual: for production Python code, an existing DXF library such as ezdxf is usually better than hand-writing the pairs.)*

## Which subskill for which task

| Task | Open |
|---|---|
| Meaning of a group code number | [group-code-reference](group-code-reference/SKILL.md) |
| File layout, ASCII and binary DXF, thumbnail, reader/writer examples | [file-format](file-format/SKILL.md) |
| Header variables (`$ACADVER`, `$INSUNITS`, `$EXTMIN`...), CLASSES | [header-and-classes](header-and-classes/SKILL.md) |
| Layers, linetypes, text styles, dimension styles, views, UCS, blocks | [tables-and-blocks](tables-and-blocks/SKILL.md) |
| Any entity (LINE, ARC, CIRCLE, LWPOLYLINE, TEXT, HATCH, INSERT, DIMENSION...) | [entities](entities/SKILL.md) |
| Non-graphical objects (DICTIONARY, LAYOUT, XRECORD, MATERIAL...) | [objects](objects/SKILL.md) |
| Handles, owners, subclass markers, XDATA, reactors | [handles-subclasses-and-xdata](handles-subclasses-and-xdata/SKILL.md) |
| OCS, extrusion direction, arbitrary axis algorithm | [ocs-and-arbitrary-axis](ocs-and-arbitrary-axis/SKILL.md) |
| Slide (SLD) and slide library (SLB) files | [slide-files](slide-files/SKILL.md) |

## Coding Golden Rules (MANDATORY)

Always honour these when writing code:

- **KISS:** do **NOT** write **overcomplicated** code!
- **Principle of Least Surprise:** do **NOT** surprise other code readers!
- Make code **intuitive:**
    - So **familiar** it's easy to **learn**.
    - So **simple** it's easy to **understand**.
    - So **idiomatic** it's easy to **read and write**.
    - So **self-explanatory** that **code documentation** is mostly **code itself**.
    - So **lean** there is **just what's needed**, no more no less.
- **Add code comments** for other agents to follow:
    - **ONLY** when strictly required, i.e. when code itself would't be enough.
    - **Helpful** for **understanding the codebase.**
    - **Useful** to resume work by other agents.
    - **Same intuitiveness principles** as for code.

## Subskills

Read the one that matches your task:

- [group-code-reference](group-code-reference/SKILL.md): Complete numerical list of DXF group codes: which code ranges carry strings, integers, doubles, 3D points, handles and extended data, the meaning of each code from -5 to 1071 (entity type 0, name 2, layer 8, color 62, handles 5 and 320-369, subclass marker 100, extrusion 210-239), and which section documents it. Use when you meet an unfamiliar group code, need the value type of a code to parse it, or are looking up what a code means across entities.
- [file-format](file-format/SKILL.md): How DXF files are laid out and read or written: ASCII DXF section skeletons (HEADER, CLASSES, TABLES, BLOCKS, ENTITIES, OBJECTS), string length and control-character rules, the symbol table example, a Python reader, rules for writing minimal valid files (what may be omitted, LTYPE before LAYER, EOF), the binary DXF encoding with its 22-byte sentinel, and the THUMBNAILIMAGE section. Use when parsing or generating DXF text or binary files, deciding which sections a writer must emit, or debugging a file that AutoCAD rejects.
- [slide-files](slide-files/SKILL.md): Binary AutoCAD slide (SLD) and slide library (SLB) file formats: the 31-byte slide header, the vector, offset vector, common-endpoint vector, solid fill and new-color record types, the older header layout and the slide library directory. Use when reading or writing .sld or .slb files, or extracting vectors from an AutoCAD slide.
- [header-and-classes](header-and-classes/SKILL.md): DXF HEADER section variables and CLASSES section records: version codes ($ACADVER AC1006-AC1024), units ($INSUNITS, $MEASUREMENT, $LUNITS, $ANGDIR), drawing extents and limits, current layer, color and linetype, every $DIM* dimension variable, UCS and paper space variables, date and time variables, VPORT-related variables, CLASS proxy capability flags and the default class table. Use when reading or setting drawing-wide settings, choosing a DXF version or unit code, or interpreting a $-variable.
- [tables-and-blocks](tables-and-blocks/SKILL.md): DXF TABLES and BLOCKS sections: the nine symbol tables (APPID, BLOCK_RECORD, DIMSTYLE, LAYER, LTYPE, STYLE, UCS, VIEW, VPORT) with their header and entry codes, codes common to all table entries, and block definitions with the BLOCK and ENDBLK records, block type flags, base point, *Model_Space and *Paper_Space blocks. Use when reading or writing layers, linetypes, text styles, dimension styles, views, viewports or block definitions in a DXF file.
- [entities](entities/SKILL.md): DXF ENTITIES section: the group codes shared by all graphical entities (handle, owner, layer, color, linetype, lineweight, visibility, paper space flag 67, true color 420) and routing to each entity family. Use when reading or writing any entity record, or to decide which entity subskill (lines and curves, polylines, text, dimensions, hatches, inserts and viewports, 3D) to open.
- [objects](objects/SKILL.md): DXF OBJECTS section: non-graphical objects, how ownership works from the named object dictionary, the common object group codes and a minimal OBJECTS section. Use when reading or writing dictionaries, layouts, plot settings, styles or custom data objects, or to decide which object subskill to open.
- [handles-subclasses-and-xdata](handles-subclasses-and-xdata/SKILL.md): DXF mechanics for linking and extending objects: handles and the soft/hard pointer and owner reference codes 320-369, subclass markers (group 100), extension dictionaries and persistent reactors, and extended data (xdata, codes 1000-1071) with its types and transformation behavior. Use when writing files that must stay consistent, preserving unknown data, resolving handle references or attaching application data to entities.
- [ocs-and-arbitrary-axis](ocs-and-arbitrary-axis/SKILL.md): DXF object coordinate systems (OCS): which entities store points in OCS or WCS, the extrusion direction (210/220/230) and elevation, the arbitrary axis algorithm with a verified Python implementation, and OCS to WCS conversion. Use when converting arc, circle, text, polyline or hatch coordinates to world coordinates, or when an entity has a non-default extrusion direction.

## Source docs

Verbatim copies, for details not covered above:

- [index.md](references/index.md)
- [ch01-dxf-format/00-overview.md](references/ch01-dxf-format-00-overview.md)
- [ch01-dxf-format/01-organization-of-this-reference.md](references/ch01-dxf-format-01-organization-of-this-reference.md)
- [ch01-dxf-format/02-revisions-to-the-dxf-reference.md](references/ch01-dxf-format-02-revisions-to-the-dxf-reference.md)
- [ch01-dxf-format/03-formatting-conventions-in-this-reference.md](references/ch01-dxf-format-03-formatting-conventions-in-this-reference.md)
- [ch01-dxf-format/04-object-and-entity-codes.md](references/ch01-dxf-format-04-object-and-entity-codes.md)
- [ch01-dxf-format/05-group-code-value-types.md](references/ch01-dxf-format-05-group-code-value-types.md)
