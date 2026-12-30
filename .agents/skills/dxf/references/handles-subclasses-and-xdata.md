# Handles, Pointers, Subclass Markers and Extended Data

Use this to write files that stay consistent, to preserve unknown data, or to attach your own data. Chapter 10 has the details. The database object model is in `references/docs/ch10-advanced-dxf-issues-01-database-objects.md`.

## Handles and references (`references/docs/ch10-advanced-dxf-issues-02-persistent-inter-object-reference-handles.md`)

- Every entity, object, table and table record has a **handle**: a hex string, unique in the file and constant for the life of the drawing.
- Handles are in code 5, or **105 for DIMSTYLE**. `$HANDSEED` must exceed every handle.
- References to other objects use code ranges:

  | Codes | Kind | Meaning |
  |---|---|---|
  | 320–329 | arbitrary handle | stored as is, not translated on merges |
  | 330–339 | **soft pointer** | uses the object |
  | 340–349 | **hard pointer** | uses it and protects it from PURGE |
  | 350–359 | **soft owner** | owns it |
  | 360–369 | **hard owner** | owns it and protects it |

- **An object has exactly one owner**, but any number of pointers can refer to it.
- Hard references block PURGE and soft ones do not. Choose by asking whether the reference should keep the target alive.
- Examples from the page: POLYLINE hard-owns its VERTEXes and SEQEND, and INSERT its ATTRIBs and SEQEND. Symbol tables and dictionaries are soft owners.
- When objects are copied (insert, xref, wblock), references inside the copied set are re-pointed. Codes 320–329 and xdata 1005 handles are treated as the page describes.

## Subclass markers (`references/docs/ch10-advanced-dxf-issues-03-subclass-markers.md`)

- Each class level of an object's data starts with `100 <ClassName>`, for example `AcDbEntity` then `AcDbCircle` then `AcDbArc`.
- **The same code can mean different things under different markers**, so route codes by the current marker, not by number alone.
- Write the markers in class order. The page's `FOOGRANDCHILD` example shows three levels reusing 10/20/30.

## Extension dictionaries and reactors (`references/docs/ch10-advanced-dxf-issues-04-extension-dictionary-and-persistent-reactors.md`)

- `102 {ACAD_XDICTIONARY` / 360 / `102 }` points to a dictionary the object owns, where applications attach objects.
- `102 {ACAD_REACTORS` / 330… / `102 }` lists objects reacting to this one, usually its owner dictionary.
- Both appear right after the handle, before the subclass markers.

## Extended data (`references/docs/ch10-advanced-dxf-issues-05-extended-data.md`)

Xdata follows an object's normal codes. **Order matters and codes may repeat.**

- `1001 <APPID>` starts an application's group. The name must be in the APPID table, and each APPID can have at most one group per object. A new 1001 starts a new group.
- `1002 {` and `1002 }` nest lists.

| Code | Value |
|---|---|
| 1000 | string, up to 255 bytes |
| 1001 | application name, up to 31 bytes |
| 1003 | layer name |
| 1004 | binary chunk, up to 127 bytes (hex in ASCII) |
| 1005 | database handle (translated on merges) |
| 1010/20/30 | point, never changed by AutoCAD |
| 1011/21/31 | world position: moves, scales, rotates and mirrors with the entity |
| 1012/22/32 | world displacement: scales, rotates and mirrors, but doesn't move |
| 1013/23/33 | world direction: rotates and mirrors |
| 1040 / 1041 / 1042 | real / distance (scaled) / scale factor (scaled) |
| 1070 / 1071 | 16-bit / 32-bit integer |

- To keep data you don't understand, copy the xdata groups verbatim.
- Dimension overrides are xdata of APPID `ACAD`, as described in the dimensions topic.
- In binary DXF, xdata codes are written as byte 255 plus the real code.

## Source docs

- `references/docs/ch10-advanced-dxf-issues-01-database-objects.md`
- `references/docs/ch10-advanced-dxf-issues-02-persistent-inter-object-reference-handles.md`
- `references/docs/ch10-advanced-dxf-issues-03-subclass-markers.md`
- `references/docs/ch10-advanced-dxf-issues-04-extension-dictionary-and-persistent-reactors.md`
- `references/docs/ch10-advanced-dxf-issues-05-extended-data.md`
