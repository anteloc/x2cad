---
name: handles-subclasses-and-xdata
description: 'DXF mechanics for linking and extending objects: handles and the soft/hard pointer and owner reference codes 320-369, subclass markers (group 100), extension dictionaries and persistent reactors, and extended data (xdata, codes 1000-1071) with its types and transformation behavior. Use when writing files that must stay consistent, preserving unknown data, resolving handle references or attaching application data to entities.'
---

# Handles, Subclass Markers, Extension Dictionaries and Extended Data

How database objects refer to each other and carry application data in a DXF file: handles and the four pointer/owner reference kinds, subclass markers (group 100), the extension dictionary and persistent reactors, and extended data (xdata, group codes 1000-1071). Use it when writing files that must stay consistent, preserving unknown data, or attaching your own data to entities.

## Database objects

Every drawing object (entities, objects, symbol tables and records) is a database object with:

- a **handle**: unique in the drawing/DXF file and constant for the life of the drawing (handles are always enabled since R13);
- an optional **xdata** table;
- an optional **persistent reactor** table;
- an optional ownership pointer to an **extension dictionary**.

Handles are hexadecimal strings in group code 5 (105 for DIMSTYLE). `$HANDSEED` in the header must be higher than any handle in the file (see [header-and-classes](../header-and-classes/SKILL.md)).

## Reference handles (group codes 320-369)

| Range | Kind |
|---|---|
| 320-329 | arbitrary handles: not translated, stored as is; ignored in drawing merges; used to refer to objects in external files |
| 330-339 | **soft-pointer** handles |
| 340-349 | **hard-pointer** handles |
| 350-359 | **soft-owner** handles |
| 360-369 | **hard-owner** handles |

- A **pointer** records usage without possession (any number per object); an **owner** reference means the owner is responsible for the object (an object has only **one owner**). Ownership references let whole files be written generically starting from a few root objects.
- **Hard** references (pointer or owner) protect the object from PURGE; **soft** ones do not. Decide which a new reference should be by asking whether it should block purging.
- In AutoCAD, block definitions and complex entities are hard owners of their elements; symbol tables and dictionaries are soft owners; POLYLINE entities hard-own their VERTEX and SEQEND; INSERT entities hard-own their ATTRIB and SEQEND.
- References within a set copied by insert, xref or wblock are updated to the copies; references to other objects are unchanged. Arbitrary handles (320-329) are not.
- **1005 xdata** groups behave as soft pointers (translated on merge) but are stored as handles.

## Subclass markers (group 100)

Objects are filed in layers, one per inheritance level. Each layer starts with `100 <ClassName>` and holds that class's data, so the same code (e.g. 10/20/30) can mean different things at different levels. Parsers must route codes by the current subclass marker, not by code alone.

```text
  0
FOOGRANDCHILD
  5
C2
100
AcDbFoo
 10          (uses 10/20/30 for AcDbFoo's purpose)
1.1
 20
2.3
 30
7.3
100
AcDbSonOfFoo
 10          (the same codes, different meaning)
1.1
...
100
AcDbSonOfSonOfFoo
 10
13.2
...
1001         (then xdata)
APP_1
```

The base-class markers you will see: `AcDbEntity` for every graphical entity, `AcDbSymbolTable`/`AcDbSymbolTableRecord` for tables, and the entity-specific marker (`AcDbLine`, `AcDbCircle`, ...) per entity type, listed in the [entities](../entities/SKILL.md) and [objects](../objects/SKILL.md) skills.

## Extension dictionary and persistent reactors

Both are optional on any object or entity.

- **Extension dictionary** stores the handle of a dictionary owned by the object, in which an application can attach arbitrary database objects: `102 {ACAD_XDICTIONARY`, `360 <handle>`, `102 }`.
- **Persistent reactors** store handles of objects that registered themselves as reactors on this object: `102 {ACAD_REACTORS`, one or more `330 <handle>`, `102 }`.

Write them after the handle and before the subclass markers (see the section skeletons in [file-format](../file-format/SKILL.md)).

## Extended data (xdata)

Xdata is created by AutoLISP or ObjectARX applications and follows the object's normal data. Unlike normal data, **the same group code may repeat and the order matters**.

- `1001` begins a group: the **registered application name** (an APPID table entry). Applications may use as many APPID names as needed; each APPID can have **at most one data group per entity**. The meaning and order inside the group are up to the application. Do not add a 1001 inside your data: it starts a new application group.
- `1002 {` and `1002 }` delimit lists (nestable); AutoCAD checks that braces balance.

| Code | Type and meaning |
|---|---|
| 1000 | string (up to 255 bytes) |
| 1001 | application name string (up to 31 bytes) |
| 1002 | control string `{` or `}` |
| 1003 | layer name |
| 1004 | binary data chunk (max 127 bytes); in ASCII DXF, hexadecimal digits, two per byte |
| 1005 | database handle (translated on merge; AUDIT treats a non-matching handle as an error and, if fixing, sets it to 0) |
| 1010, 1020, 1030 | three reals (X, Y, Z): a point or vector record never altered by AutoCAD |
| 1011, 1021, 1031 | **world space position**: moved, scaled, rotated and mirrored with the parent entity (and stretched by STRETCH inside the window) |
| 1012, 1022, 1032 | **world space displacement**: scaled, rotated and mirrored with the parent, not moved or stretched |
| 1013, 1023, 1033 | **world direction**: rotated and mirrored with the parent only |
| 1040 | real |
| 1041 | distance: a real scaled with the parent |
| 1042 | scale factor: a real scaled with the parent (distance vs scale factor is application-defined) |
| 1070 | 16-bit integer (signed or unsigned) |
| 1071 | 32-bit signed integer |

Example: xdata after an INSERT (application `AME_SOL`):

```text
1001
AME_SOL
1002
{
1070
0
1071
1.95059E+06
1070
519
1010
2.54717
1020
2.122642
1030
2.049201
1005
ECD
1000
MILD_STEEL
1002
}
```

(The manual's own example shows the group without the closing `}`.) Dimension style overrides are stored as xdata of application `ACAD`; see [dimensions-and-leaders](../entities/dimensions-and-leaders/SKILL.md). The APPID table entry for every name is described in [layers-linetypes-and-text-styles](../tables-and-blocks/layers-linetypes-and-text-styles/SKILL.md). In binary DXF xdata codes use a 255 prefix byte (see [file-format](../file-format/SKILL.md)).

To preserve unknown data when rewriting a file, copy xdata groups verbatim; to store new data without constraints on size or order, prefer an XRECORD in a dictionary (see [dictionaries-and-data-objects](../objects/dictionaries-and-data-objects/SKILL.md)).

## Source docs

Verbatim copies, for details not covered above:

- [ch10-advanced-dxf-issues/01-database-objects.md](references/ch10-advanced-dxf-issues-01-database-objects.md)
- [ch10-advanced-dxf-issues/02-persistent-inter-object-reference-handles.md](references/ch10-advanced-dxf-issues-02-persistent-inter-object-reference-handles.md)
- [ch10-advanced-dxf-issues/03-subclass-markers.md](references/ch10-advanced-dxf-issues-03-subclass-markers.md)
- [ch10-advanced-dxf-issues/04-extension-dictionary-and-persistent-reactors.md](references/ch10-advanced-dxf-issues-04-extension-dictionary-and-persistent-reactors.md)
- [ch10-advanced-dxf-issues/05-extended-data.md](references/ch10-advanced-dxf-issues-05-extended-data.md)
