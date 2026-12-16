---
name: file-format
description: 'How DXF files are laid out and read or written: ASCII DXF section skeletons (HEADER, CLASSES, TABLES, BLOCKS, ENTITIES, OBJECTS), string length and control-character rules, the symbol table example, a Python reader, rules for writing minimal valid files (what may be omitted, LTYPE before LAYER, EOF), the binary DXF encoding with its 22-byte sentinel, and the THUMBNAILIMAGE section. Use when parsing or generating DXF text or binary files, deciding which sections a writer must emit, or debugging a file that AutoCAD rejects.'
---

# DXF File Format (ASCII and Binary)

How a DXF file is laid out and how to read and write it: the overall organization and section skeletons, group codes in files, string rules, the symbol-table example, a reader and a writer, the binary DXF encoding and the optional THUMBNAILIMAGE section. Use it when parsing or generating DXF files. The meaning of individual group codes is in [group-code-reference](../group-code-reference/SKILL.md); values by section in [header-and-classes](../header-and-classes/SKILL.md), [tables-and-blocks](../tables-and-blocks/SKILL.md), [entities](../entities/SKILL.md) and [objects](../objects/SKILL.md).

*DXF file* means ASCII DXF; the other format is *binary DXF*. Both can be written with SAVE/SAVEAS.

## General structure

A DXF file is pairs of a **group code** and a **value**, each on its own line. Records form **sections**: `0 SECTION`, `2 <name>`, the records, `0 ENDSEC`. The overall organization:

| Section | Content |
|---|---|
| `HEADER` | general drawing information: the database version number and a number of system variables (variable name `9`, then its group code and value) |
| `CLASSES` | information for application-defined classes whose instances appear in BLOCKS, ENTITIES and OBJECTS; a class definition is fixed in the class hierarchy |
| `TABLES` | the symbol tables: APPID, BLOCK_RECORD, DIMSTYLE, LAYER, LTYPE, STYLE, UCS, VIEW, VPORT |
| `BLOCKS` | block definitions and the entities that make up each block |
| `ENTITIES` | the graphical objects, including block references (INSERT) |
| `OBJECTS` | all non-graphical objects (not entities, symbol table records or tables), e.g. dictionaries with mline styles and groups |
| `THUMBNAILIMAGE` | the optional preview image |

If you SAVE with the *Select Objects* option, ENTITIES holds only the selected entities. Producing a DXF from a small drawing and reading it next to this reference is recommended.

### Strings and control characters

- Maximum string length is **256 characters**: longer strings are truncated on SAVE, SAVEAS and WBLOCK, and OPEN and INSERT fail on them.
- Control characters in text are written as a caret and a letter (Control-G, BEL, decimal 7, is `^G`); a caret itself is written as caret plus space. OPEN and INSERT reverse this.

### Section skeletons

```text
HEADER:    0 SECTION / 2 HEADER / (9 $<variable> / <group code> / <value>)... / 0 ENDSEC
CLASSES:   0 SECTION / 2 CLASSES / (0 CLASS / 1 <dxf record> / 2 <class name> / 3 <app name> / 90 <flag> / 280 <flag> / 281 <flag>)... / 0 ENDSEC
TABLES:    0 SECTION / 2 TABLES /
             0 TABLE / 2 <table type> / 5 <handle> / 100 AcDbSymbolTable / 70 <max entries>
               0 <table type> / 5 <handle> / 100 AcDbSymbolTableRecord / ...data...      (one per entry)
             0 ENDTAB
           0 ENDSEC
BLOCKS:    0 SECTION / 2 BLOCKS /
             0 BLOCK / 5 <handle> / 100 AcDbEntity / 8 <layer> / 100 AcDbBlockBegin / 2 <block name> / 70 <flag> / 10,20,30 <base point> / 3 <block name> / 1 <xref path>
               0 <entity type> ...data...                                                (one per entity in the block)
             0 ENDBLK / 5 <handle> / 100 AcDbBlockEnd
           0 ENDSEC
ENTITIES:  0 SECTION / 2 ENTITIES /
             0 <entity type> / 5 <handle> / 330 <owner pointer> / 100 AcDbEntity / 8 <layer> / 100 AcDb<classname> / ...data...
           0 ENDSEC
OBJECTS:   0 SECTION / 2 OBJECTS /
             0 DICTIONARY / 5 <handle> / 100 AcDbDictionary / (3 <name> / 350 <child handle>)...   (root named object dictionary)
             0 <object type> ...data...
           0 ENDSEC
```

The file ends with `0` / `EOF`.

### Symbol table example (the STYLE table: table plus two entries)

```text
0 TABLE / 2 STYLE / 5 1C / 70 3 / 1001 APP_X / 1040 42.0      table header: handle 1C, up to 3 records, xdata on the table
0 STYLE / 5 3A / 2 ENTRY_1 / 70 64 / 40 .4 / 41 1.0 / 50 0.0 / 71 0 / 42 0.4 / 3 BUFONTS.TXT        first entry
0 STYLE / 5 C2 / 2 ENTRY_2 / ... / 3 BUFONTS.TXT / 102 {ACAD_REACTORS / 330 3C2 / 330 41B / 102 } / 1001 APP_1 / 1070 45 / 1001 APP_2 / 1004 18A5B3EF2C199A
0 UCS ...                                                                                         the next table starts
```

The `70` count is a pre-Release 13 field ("maximum number of records to follow"); persistent reactors (`102 {ACAD_REACTORS`) and xdata follow the object's regular groups. DIMSTYLE entries use **105** for the handle instead of 5.

## Writing a DXF interface program

- **Reading:** open the file, read two lines at a time, trim the code line, loop until the `EOF` value. On `0`/`SECTION` read the next pair for the section name; inside a wanted section, every `0` code starts an object, remember its name, and collect the codes you need until `ENDSEC`. This ignores everything you do not need. For robustness add error and format checks (the manual's Visual Basic sample does not).

```python
def pairs(path):
    """Yield (group_code, value) for every pair of lines in a DXF file."""
    with open(path, encoding="utf-8", errors="replace") as f:
        while (code := f.readline()) and (value := f.readline()):
            yield int(code), value.rstrip("\r\n")

def entities(path):
    """Yield (type, [(code, value), ...]) for each record of the ENTITIES section."""
    section = current = None
    for code, value in pairs(path):
        if code == 0 and value == "SECTION":
            section = "?"                      # name follows in the next pair (code 2)
        elif code == 2 and section == "?":
            section = value
        elif code == 0 and value == "ENDSEC":
            if current: yield current
            section = current = None
        elif section == "ENTITIES":
            if code == 0:
                if current: yield current
                current = (value, [])
            elif current:
                current[1].append((code, value))
```

- **Writing:** it is harder to write a file AutoCAD accepts because the drawing must stay consistent, but much can be omitted:
  - the entire HEADER if you set no header variables;
  - any table, or the whole TABLES section, if nothing is needed in it;
  - the BLOCKS section if no block definitions are used;
  - Ordering rules: a defined LTYPE table must appear **before** the LAYER table; BLOCKS (if present) before ENTITIES; `EOF` must be present;
  - Layer names used in ENTITIES but not in the LAYER table are created automatically with color 7 and the CONTINUOUS linetype.
- The manual's writer emits only an ENTITIES section with `LINE` records (layer `8`, start `10`/`20`, end `11`/`21`), then `0 ENDSEC`, `0 EOF`. It omits Z codes (30, 31) for 2D points. As long as a properly formatted item is on the line where data is expected, DXFIN accepts it, so such files need not match what AutoCAD generates.
- On a DXFIN error AutoCAD reports the nature of the error and the last line processed, which may be after the line with the error (e.g. when a required group was omitted).

## Binary DXF

A binary DXF holds everything an ASCII DXF does in about **25% less space**, and AutoCAD reads and writes it about five times faster; it also preserves the accuracy of the drawing database (ASCII trades size against floating-point accuracy). First supported by Release 10. SAVE/SAVEAS use the `.dxf` extension for both; OPEN and INSERT detect binary by the sentinel.

- **Sentinel (22 bytes):** `AutoCAD Binary DXF<CR><LF><SUB><NULL>`.
- Then (group, value) pairs. The **group code** is a **2-byte binary integer** (1 byte before Release 14). The **value** is one of: a **2-byte integer**, least significant byte first; an **8-byte IEEE double**, least significant byte first; an **ASCII string terminated by a 0 byte**. The type follows from the group code exactly as in ASCII DXF.
- Angles are in degrees and dates in fractional Julian format, as in ASCII. The comment code 999 is **not used** in binary files.
- **Extended data** group codes are written as a single byte **255**, then a 2-byte integer with the real group code, then the value. A long (1071) takes 4 bytes; a binary chunk (1004) is a 1-byte unsigned length followed by that many bytes. Example: bytes for 255, 1071, 999999 occupy 1, 2 and 4 bytes.
- Errors are reported with the byte address.

## THUMBNAILIMAGE section

Optional preview. Group codes: `90` number of bytes in the image (and the subsequent binary chunk records); `310` preview image data (multiple lines, 256 characters maximum per line).

## Source docs

Verbatim copies, for details not covered above:

- [ch09-drawing-interchange-file-formats/00-overview.md](references/ch09-drawing-interchange-file-formats-00-overview.md)
- [ch09-drawing-interchange-file-formats/01-ascii-dxf-files.md](references/ch09-drawing-interchange-file-formats-01-ascii-dxf-files.md)
- [ch09-drawing-interchange-file-formats/02-binary-dxf-files.md](references/ch09-drawing-interchange-file-formats-02-binary-dxf-files.md)
- [ch08-thumbnailimage-section/01-thumbnailimage-section-group-codes.md](references/ch08-thumbnailimage-section-01-thumbnailimage-section-group-codes.md)
