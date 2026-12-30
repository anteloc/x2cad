# DXF File Format: ASCII, Binary, Thumbnail and Slides

Use this to parse or generate whole files. The ASCII chapter, with the skeleton of every section, reader and writer advice and a symbol-table example, is `references/docs/ch09-drawing-interchange-file-formats-01-ascii-dxf-files.md`. The chapter overview is `references/docs/ch09-drawing-interchange-file-formats-00-overview.md`.

## Section skeletons (ASCII)

```text
0 SECTION / 2 HEADER / (9 $VAR / <code> / <value>)... / 0 ENDSEC
0 SECTION / 2 CLASSES / (0 CLASS / 1 record name / 2 C++ class / 3 app / 90 / 280 / 281)... / 0 ENDSEC
0 SECTION / 2 TABLES / (0 TABLE / 2 <type> / 5 handle / 100 AcDbSymbolTable / 70 max entries / (0 <type> … entries) / 0 ENDTAB)... / 0 ENDSEC
0 SECTION / 2 BLOCKS / (0 BLOCK … entities … 0 ENDBLK …)... / 0 ENDSEC
0 SECTION / 2 ENTITIES / (0 <type> / 5 handle / 330 owner / 100 AcDbEntity / 8 layer / 100 AcDb<class> / …)... / 0 ENDSEC
0 SECTION / 2 OBJECTS / 0 DICTIONARY (the root) … / 0 ENDSEC
0 EOF
```

Each slash is a line break: the code, then the value, each on its own line. The exact groups per section are under "General DXF File Structure" in the ASCII chapter.

## Reading

- Read two lines at a time, trim the code line, and parse the value by its code range (see the root).
- Track the current section from `0 SECTION` / `2 name`. Inside it, each `0` starts a record. Keep the codes you need and skip the rest.
- Pitfalls:
  - Table `70` is a "maximum entries" count from before R13. Don't trust it as the real number of entries.
  - DIMSTYLE entries use **105** for their handle instead of 5.
  - Persistent reactors (`102 {ACAD_REACTORS … 102 }`) and xdata (1001…) can follow a record's own codes. The symbol-table example shows both.
- On a DXFIN error, AutoCAD reports the last line it processed, which may be after the faulty line.

## Writing

The manual's Visual Basic example writes **only an ENTITIES section** of `LINE` records (8 layer, 10/20 start, 11/21 end) and AutoCAD accepts it. Any properly formatted value on the expected line is accepted.

The omission and order rules are in the root topic. Beyond a minimal file, keep the drawing consistent:

- define the layers, linetypes and blocks you reference;
- follow the skeletons, which carry handles (5) and owner pointers (330) (see the handles topic);
- keep strings to 256 characters, with control characters as `^`+letter.

## Binary DXF (`references/docs/ch09-drawing-interchange-file-formats-02-binary-dxf-files.md`)

- Binary files are about 25% smaller, about five times faster for AutoCAD, and keep full floating-point accuracy. They use the same `.dxf` extension, and readers detect them by the sentinel.
- The **22-byte sentinel** is `AutoCAD Binary DXF<CR><LF><SUB><NULL>`.
- Group codes are **2-byte** integers (1 byte before R14). Values are a 2-byte integer, an 8-byte IEEE double, or a NUL-terminated string, all **least significant byte first**. The type follows from the code, as in ASCII.
- **Extended data codes** are written as byte **255**, then a 2-byte real code, then the value. 1071 takes 4 bytes, and 1004 is a 1-byte length plus the bytes.
- There are no 999 comments. Errors are reported by byte address.

## THUMBNAILIMAGE (`references/docs/ch08-thumbnailimage-section-01-thumbnailimage-section-group-codes.md`)

The optional preview: `90` gives the byte count, then `310` lines of hex image data (at most 256 characters each).

## Slides (`references/docs/ch09-drawing-interchange-file-formats-03-slide-files.md`)

The manual marks this as subject to change and meant for experienced programmers.

- **SLD files** (MSLIDE/VSLIDE) have a 31-byte header:
  - `"AutoCAD Slide" CR LF ^Z NUL` (17 bytes), type 56, level 2;
  - high X and Y dots (2 bytes each);
  - aspect ratio × 10,000,000 (4 bytes, low byte first);
  - hardware fill;
  - test number `1234` hex, which reveals the byte order.
- The data records follow, with the type in the high byte of the first 2 bytes:

  | Type | Size | Record |
  |---|---|---|
  | 00–7F | 8 bytes | vector |
  | FB | 5 bytes | offset vector |
  | FC | 2 bytes | end of file |
  | FD | 6 bytes | solid fill vertex |
  | FE | 3 bytes | common-endpoint vector |
  | FF | 2 bytes | new color |

- The origin is the drawing area's lower-left corner.
- Old (pre-Release 9) headers use native byte order and an 8-byte aspect ratio ("Old Slide Header" in the same page). The hex-dump example has an erratum note under one line.
- **SLB libraries** (`references/docs/ch09-drawing-interchange-file-formats-04-slide-library-files.md`) have a 32-byte header `"AutoCAD Slide Library 1.0" CR LF ^Z NUL…`. Then come 36-byte directory entries (32-byte name, 4-byte offset, low byte first), ended by an entry whose name starts with NUL, and then the slides.

## Source docs

- `references/docs/ch09-drawing-interchange-file-formats-00-overview.md`
- `references/docs/ch09-drawing-interchange-file-formats-01-ascii-dxf-files.md`
- `references/docs/ch09-drawing-interchange-file-formats-02-binary-dxf-files.md`
- `references/docs/ch09-drawing-interchange-file-formats-03-slide-files.md`
- `references/docs/ch09-drawing-interchange-file-formats-04-slide-library-files.md`
- `references/docs/ch08-thumbnailimage-section-01-thumbnailimage-section-group-codes.md`
