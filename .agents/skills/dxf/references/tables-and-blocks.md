# TABLES and BLOCKS

Use this to write or read layers, linetypes, text styles, dimension styles, views and block definitions. Each table has its own page, `references/docs/ch04-tables-section-NN-<name>.md`, and the BLOCK pages are in chapter 5.

## Table structure (`references/docs/ch04-tables-section-01-symbol-table-group-codes.md`)

- A table is `0 TABLE` / `2 <NAME>` / `5 handle` / `100 AcDbSymbolTable` / `70 max entries`, then its entries, then `0 ENDTAB`.
- Each entry is `0 <NAME>` / `5 handle` / `330 owner` / `100 AcDbSymbolTableRecord` / `100 <subclass>` / `2 name` / `70 flags` / …
- Pitfalls:
  - **The LTYPE table always precedes LAYER**. Other tables may come in any order.
  - **Deleted entries are not written**, so the `70` count can be larger than the real number of entries. Read until `ENDTAB`.
  - **DIMSTYLE uses code 105 for its handle**, not 5.
- The codes common to tables and entries (reactors and extension dictionaries in 102 groups, flag bits 16/32/64 for xref dependence) are in `references/docs/ch04-tables-section-02-common-symbol-table-group-codes.md`. Bit 64 ("referenced") can be ignored by readers and need not be set by writers.

## The tables that most files need

| Table | Subclass | Key codes |
|---|---|---|
| LAYER | AcDbLayerTableRecord | 2 name, 70 flags (1 frozen, 2 frozen in new viewports, 4 locked), **62 color (negative = layer off)**, 6 linetype, 290 plot flag (0 = don't plot), 370 lineweight |
| LTYPE | AcDbLinetypeTableRecord | 2 name, 3 description, **72 always 65 ('A')**, 73 element count, 40 total length, then **one 49 per element**, with 74/75/340/46/50/44/45/9 for embedded shapes or text |
| STYLE | AcDbTextStyleTableRecord | 2 name, 70 (1 = shape file entry, 4 vertical), 40 fixed height (0 = not fixed), 41 width factor, 50 oblique angle, 71 (2 backward, 4 upside down), 3 font file, 4 bigfont |
| APPID | AcDbRegAppTableRecord | 2 the application name that xdata 1001 groups refer to |
| BLOCK_RECORD | AcDbBlockTableRecord | 2 block name, 340 its LAYOUT, 70 insertion units, 280/281 explodable/scalable. Its handle owns the block's entities (330) |

- LTYPE: the manual doesn't say how dashes, spaces and dots are told apart in code 49. Real files use positive dashes, negative spaces and 0 for dots, which this reference doesn't document. Rotation in code 50 is in **radians**.
- Pages: `references/docs/ch04-tables-section-06-layer.md`, `references/docs/ch04-tables-section-07-ltype.md`, `references/docs/ch04-tables-section-08-style.md`, `references/docs/ch04-tables-section-03-appid.md` and `references/docs/ch04-tables-section-04-block-record.md`.

## The other tables

- **DIMSTYLE** (`references/docs/ch04-tables-section-05-dimstyle.md`): every code is one `$DIM*` variable. 3–7 are strings, 40–48 and 140–148 reals, 71–79, 170–179 and 270–289 integers, 340–344 handles (text style, arrow blocks), 371/372 lineweights. Look up the meanings under the `$DIM…` header variables.
- **UCS** (`references/docs/ch04-tables-section-09-ucs.md`): origin 10, X axis 11 and Y axis 12, all in WCS, plus orthographic settings.
- **VIEW** (`references/docs/ch04-tables-section-10-view.md`): center and size in DCS, direction and target in WCS, lens and clipping, render mode, and an optional UCS (110–146) when 72 = 1.
- **VPORT** (`references/docs/ch04-tables-section-11-vport.md`): several entries can share a name. The active configuration is all entries named **`*ACTIVE`**, and the first of them is the current viewport. Snap and grid settings, view center and height, and frozen layers (331/441) live here.

## BLOCKS (`references/docs/ch05-blocks-section-01-blocks-section-group-codes.md`)

- `0 BLOCK` … the entities (same format as in ENTITIES) … `0 ENDBLK`. Definitions are **never nested**, though they can contain INSERTs. Xrefs are block definitions with a path in code 1.
- BLOCK (`references/docs/ch05-blocks-section-02-block.md`) has 5 handle, 330 owner, 100 AcDbEntity, 8 layer, 100 AcDbBlockBegin, 2 name, 70 flags, 10/20/30 base point, 3 name again, 1 xref path and 4 description.
  - Flags: 1 anonymous (hatches, associative dimensions), 2 non-constant attributes, 4 xref, 8 overlay, 16 externally dependent, 32/64 ignored on input.
- ENDBLK (`references/docs/ch05-blocks-section-03-endblk.md`) has 5, 330, 100 AcDbEntity, 8 and 100 AcDbBlockEnd.
- **Entity coordinates inside a block** are relative to the block's own frame: the UCS at definition time becomes the WCS, with its origin at the base point.
- `*Model_Space`, `*Paper_Space` and `*Paper_Space0` always exist, and further layouts are `*Paper_Space1`…
- In ENTITIES, all paper-space entities are written first, then the model-space ones. Group **67** tells them apart.

## Source docs

- `references/docs/ch04-tables-section-01-symbol-table-group-codes.md`
- `references/docs/ch04-tables-section-02-common-symbol-table-group-codes.md`
- `references/docs/ch04-tables-section-03-appid.md`
- `references/docs/ch04-tables-section-04-block-record.md`
- `references/docs/ch04-tables-section-05-dimstyle.md`
- `references/docs/ch04-tables-section-06-layer.md`
- `references/docs/ch04-tables-section-07-ltype.md`
- `references/docs/ch04-tables-section-08-style.md`
- `references/docs/ch04-tables-section-09-ucs.md`
- `references/docs/ch04-tables-section-10-view.md`
- `references/docs/ch04-tables-section-11-vport.md`
- `references/docs/ch05-blocks-section-01-blocks-section-group-codes.md`
- `references/docs/ch05-blocks-section-02-block.md`
- `references/docs/ch05-blocks-section-03-endblk.md`
