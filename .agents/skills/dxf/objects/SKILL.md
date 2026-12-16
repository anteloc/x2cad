---
name: objects
description: 'DXF OBJECTS section: non-graphical objects, how ownership works from the named object dictionary, the common object group codes and a minimal OBJECTS section. Use when reading or writing dictionaries, layouts, plot settings, styles or custom data objects, or to decide which object subskill to open.'
---

# OBJECTS Section: ownership, common codes and object routing

The OBJECTS section holds the **non-graphical objects** of a drawing: everything that is not an entity, a symbol table record or a symbol table. Use this skill to understand how objects are owned and linked, then open the subskill for the object type you need.

## What the section is

- A homogeneous heap of objects, **topologically ordered by ownership: owners always appear before the objects they own.**
- The root owner of most objects is the **named object dictionary**, always the first object in the section. Objects not owned by it are owned by other entities, objects or symbol table entries.
- A dictionary record is just pairs of an entry name (`3`) and an ownership pointer to the entry object (`350`; `360` when the dictionary is hard-owned). Its entries point to further dictionaries or objects; for example, group definitions live under the `ACAD_GROUP` entry (the owner of every GROUP object).
- Objects can be defined by AutoCAD or by applications through ObjectARX. **Application-defined object types need a class name in the CLASSES section**, or the record cannot be bound to the application that interprets it (see [header-and-classes](../header-and-classes/SKILL.md)).
- To avoid name collisions in dictionaries, use your registered developer prefix for entries. The prefix `ACAD_` is reserved for AutoCAD.

A minimal OBJECTS section (a file with no layouts, groups, or custom data does not need one):

```text
  0
SECTION
  2
OBJECTS
  0
DICTIONARY
  5
C
100
AcDbDictionary
  3
ACAD_GROUP
350
D
  0
DICTIONARY
  5
D
330
C
100
AcDbDictionary
  0
ENDSEC
```

## Common group codes for objects

| Code | Meaning |
|---|---|
| 0 | object type |
| 5 | handle |
| 102 `{application_name` ... 102 `}` | optional application-defined group |
| 102 `{ACAD_REACTORS` / 330 owner dictionary handle / 102 `}` | persistent reactors, only if attached |
| 102 `{ACAD_XDICTIONARY` / 360 hard-owner handle / 102 `}` | extension dictionary |
| 330 | soft-pointer handle of the owner object |

Each object adds its own subclass marker and codes; some codes are written only when the value differs from the default. Handles and pointer codes (330-369) are explained in [handles-subclasses-and-xdata](../handles-subclasses-and-xdata/SKILL.md).

## Which subskill?

| Need | Subskill |
|---|---|
| DICTIONARY, DICTIONARYVAR, XRECORD, GROUP, DATATABLE, IDBUFFER, FIELD, DIMASSOC, indexes and filters, GEODATA, VBA_PROJECT, proxy objects | [dictionaries-and-data-objects](dictionaries-and-data-objects/SKILL.md) |
| LAYOUT, PLOTSETTINGS, raster image and wipeout definitions and variables, underlay definitions, SECTION | [layouts-and-plot-settings](layouts-and-plot-settings/SKILL.md) |
| MLINESTYLE, TABLESTYLE, VISUALSTYLE, MATERIAL, RENDER settings, LIGHTLIST | [styles-materials-and-rendering](styles-materials-and-rendering/SKILL.md) |

Graphical records are in [entities](../entities/SKILL.md).

## Subskills

Read the one that matches your task:

- [dictionaries-and-data-objects](dictionaries-and-data-objects/SKILL.md): DXF group codes for DICTIONARY, DICTIONARYVAR, XRECORD (arbitrary application data), GROUP, DATATABLE, IDBUFFER, SORTENTSTABLE draw order, SPATIAL_FILTER xref clip boundaries, FIELD, DIMASSOC associative dimensions, GEODATA, VBA_PROJECT and proxy objects. Use when navigating the object graph, attaching custom data with XRECORD, or interpreting group, draw order or clip data.
- [layouts-and-plot-settings](layouts-and-plot-settings/SKILL.md): DXF group codes for LAYOUT and PLOTSETTINGS (paper size, plot scale, rotation, window, plot type, standard scale list), IMAGEDEF, IMAGEDEF_REACTOR, RASTERVARIABLES, WIPEOUTVARIABLES, UNDERLAYDEFINITION and SECTION manager and settings objects. Use when reading page setup and plot scale, resolving image or underlay file names, or reading paper space layout data.
- [styles-materials-and-rendering](styles-materials-and-rendering/SKILL.md): DXF group codes for MLINESTYLE, TABLESTYLE, VISUALSTYLE, MATERIAL (colors and texture maps), RENDERENVIRONMENT, MENTALRAYRENDERSETTINGS, RENDERGLOBAL and LIGHTLIST objects. Use when reading multiline or table styles, or when preserving material, visual style and render data in a DXF file.

## Source docs

Verbatim copies, for details not covered above:

- [ch07-objects-section/01-object-section-group-codes.md](references/ch07-objects-section-01-object-section-group-codes.md)
- [ch07-objects-section/02-common-group-codes-for-objects.md](references/ch07-objects-section-02-common-group-codes-for-objects.md)
