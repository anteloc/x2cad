# OBJECTS Section: Dictionaries, Ownership and Data Objects

Use this to read the object graph, attach your own data, or interpret bookkeeping objects. The section rules are in `references/docs/ch07-objects-section-01-object-section-group-codes.md`, and the common codes in `references/docs/ch07-objects-section-02-common-group-codes-for-objects.md`.

## The section

- OBJECTS holds everything that is not an entity, table or table record, ordered by **ownership: owners always come before what they own**.
- **The named object dictionary comes first** and is the root owner of most objects.
- Application-defined object types need a **CLASS** entry, or they can't be bound to their application.
- Use your registered developer prefix for entry names. **`ACAD_` is reserved for AutoCAD.**

**Common object codes:** 0 type, 5 handle, the optional `102 {ACAD_REACTORS` (330) and `102 {ACAD_XDICTIONARY` (360) groups, and **330 owner**. Some codes appear only with non-default values.

## Dictionaries (`references/docs/ch07-objects-section-07-dictionary.md`)

`100 AcDbDictionary` takes these codes:

- 280 hard-owner flag;
- 281 duplicate-record cloning (0 n/a, 1 keep existing, 2 use clone, 3 `<xref>$0$<name>`, 4 `$0$<name>`, 5 unmangle);
- then entry pairs: **3 name, 350 handle**.

The root dictionary's entries lead to the AutoCAD dictionaries, such as `ACAD_GROUP`, which owns every GROUP.

Related pages:

- ACDBDICTIONARYWDFLT adds 340, the default entry (`references/docs/ch07-objects-section-04-acdbdictionarywdflt.md`).
- DICTIONARYVAR (`100 DictionaryVariables`, 280 schema, 1 value) stores system variables outside HEADER (`references/docs/ch07-objects-section-08-dictionaryvar.md`).
- ACDBPLACEHOLDER is an empty stand-in (`references/docs/ch07-objects-section-05-acdbplaceholder.md`).

## Your own data: XRECORD (`references/docs/ch07-objects-section-35-xrecord.md`)

`100 AcDbXrecord` takes 280 cloning flag, then **any codes from 1 to 369 except 5 and 105**, in any order and amount.

The manual calls it "similar in concept to xdata but not limited by size or order". Like other objects it is owned through a dictionary entry, so use your developer prefix for its name. Xdata itself belongs to the handles topic.

## Other objects

| Object | Purpose | Key codes | Page |
|---|---|---|---|
| GROUP | named selection set | 300 description, 70 unnamed, 71 selectable, **340 per member entity**; owner is ACAD_GROUP | `references/docs/ch07-objects-section-12-group.md` |
| SORTENTSTABLE | draw order | 330 owner block, then pairs of **331 entity + 5 sort handle** | `references/docs/ch07-objects-section-29-sortentstable.md` |
| SPATIAL_FILTER | xref clip boundary | 70 point count (2 = rectangle), 10/20 points, 210, 11 origin, 71–73 flags, two 4×3 matrices in 40s | `references/docs/ch07-objects-section-28-spatial-filter.md` |
| SPATIAL_INDEX, LAYER_INDEX, LAYER_FILTER | indexes and filters | timestamp 40, layer names 8, IDBUFFER links | `references/docs/ch07-objects-section-27-spatial-index.md`, `references/docs/ch07-objects-section-16-layer-index.md`, `references/docs/ch07-objects-section-17-layer-filter.md` |
| IDBUFFER | list of entity references (330s) | | `references/docs/ch07-objects-section-13-idbuffer.md` |
| FIELD, DATATABLE | evaluated text fields, typed value tables | | `references/docs/ch07-objects-section-10-field.md`, `references/docs/ch07-objects-section-06-datatable.md` |
| DIMASSOC | binds a dimension to its geometry | 330 dimension, 90 associated points, object snap types | `references/docs/ch07-objects-section-09-dimassoc.md` |
| GEODATA | geographic location | 70 coordinate type, 10 design point (WCS), 11 reference point, 12 north direction, 40/41 unit scales to meters, 301 coordinate system definition | `references/docs/ch07-objects-section-11-geodata.md` |
| OBJECT_PTR, VBA_PROJECT | ASE link, embedded VBA (310 binary) | | `references/docs/ch07-objects-section-22-object-ptr.md`, `references/docs/ch07-objects-section-33-vba-project.md` |
| ACAD_PROXY_OBJECT | object of an unloaded application | **90 always 499**, 91 class id (500 + CLASSES position), 93 data bits, 310, ids ended by 94 = 0 | `references/docs/ch07-objects-section-03-acad-proxy-object.md` |

- **Pitfall:** SPATIAL_INDEX is always written empty, so it can be ignored. With the SORTENTS regen flag (bit 16) set, AutoCAD regenerates entities in ascending handle order. DRAWORDER attaches a SORTENTSTABLE (under ACAD_SORTENTS in the space block's extension dictionary) that gives each entity a different sort handle, which redefines that order.
- A reader that renders geometry can skip this whole section, except SORTENTSTABLE for draw order and the layout objects for paper space.

## Source docs

- `references/docs/ch07-objects-section-01-object-section-group-codes.md`
- `references/docs/ch07-objects-section-02-common-group-codes-for-objects.md`
- `references/docs/ch07-objects-section-07-dictionary.md`
- `references/docs/ch07-objects-section-04-acdbdictionarywdflt.md`
- `references/docs/ch07-objects-section-05-acdbplaceholder.md`
- `references/docs/ch07-objects-section-08-dictionaryvar.md`
- `references/docs/ch07-objects-section-35-xrecord.md`
- `references/docs/ch07-objects-section-12-group.md`
- `references/docs/ch07-objects-section-03-acad-proxy-object.md`
- `references/docs/ch07-objects-section-22-object-ptr.md`
- `references/docs/ch07-objects-section-13-idbuffer.md`
- `references/docs/ch07-objects-section-16-layer-index.md`
- `references/docs/ch07-objects-section-17-layer-filter.md`
- `references/docs/ch07-objects-section-27-spatial-index.md`
- `references/docs/ch07-objects-section-28-spatial-filter.md`
- `references/docs/ch07-objects-section-29-sortentstable.md`
- `references/docs/ch07-objects-section-33-vba-project.md`
- `references/docs/ch07-objects-section-06-datatable.md`
- `references/docs/ch07-objects-section-10-field.md`
- `references/docs/ch07-objects-section-09-dimassoc.md`
- `references/docs/ch07-objects-section-11-geodata.md`
