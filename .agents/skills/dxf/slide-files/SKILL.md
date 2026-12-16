---
name: slide-files
description: 'Binary AutoCAD slide (SLD) and slide library (SLB) file formats: the 31-byte slide header, the vector, offset vector, common-endpoint vector, solid fill and new-color record types, the older header layout and the slide library directory. Use when reading or writing .sld or .slb files, or extracting vectors from an AutoCAD slide.'
---

# Slide (SLD) and Slide Library (SLB) Files

Binary screen-image files: slides are written by the AutoCAD MSLIDE command and read by VSLIDE; slide libraries bundle slides. Use this only if you must read or write them. The manual marks the details as for experienced programmers and **subject to change without notice**. DXF itself is covered in [file-format](../file-format/SKILL.md).

## Slide file

A **31-byte header** followed by variable-length data records. Coordinates and sizes follow the drawing area of the creating display, with (0,0) at its lower-left corner.

| Header field (Release 9 and later) | Bytes | Description |
|---|---|---|
| ID string | 17 | `"AutoCAD Slide"` CR LF `^Z` NUL |
| Type indicator | 1 | 56 (decimal) |
| Level indicator | 1 | 2 |
| High X dot | 2 | width of the graphics area minus 1, in pixels |
| High Y dot | 2 | height of the graphics area minus 1, in pixels |
| Aspect ratio | 4 | horizontal/vertical size in inches, scaled by 10,000,000; always least significant byte first |
| Hardware fill | 2 | 0 or 2 (unimportant) |
| Test number | 2 | `1234` hex: tells whether 2-byte values were written high byte first (8086 family) or low byte first (68000 family) |

Each data record starts with a 2-byte field whose **high-order byte is the record type**:

| Type (hex) | Bytes | Meaning |
|---|---|---|
| 00-7F | 8 | vector: from-X in this field, then from-Y, to-X, to-Y as 2-byte values; the from point becomes the saved last point |
| 80-FA | | undefined, reserved |
| FB | 5 | offset vector: low byte and three following bytes give from-X, from-Y, to-X, to-Y as offsets (-128 to +127) from the saved last point; the adjusted from point becomes the last point |
| FC | 2 | end of file (low byte 00) |
| FD | 6 | solid fill: two 2-byte values give X and Y of one polygon vertex; 3 to 10 such records occur in sequence; a record with negative Y starts or ends the flood sequence (in the start record X is the number of vertex records to follow) |
| FE | 3 | common-endpoint vector: starts at the last point; low byte and next byte give to-X and to-Y offsets (-128 to +127); the adjusted to point becomes the last point |
| FF | 2 | new color: low byte is the color number for following vectors (the first record when vectors exist) |

Vector order and endpoint order may vary. The manual's example hex dump: a header, color 7 (white), a diagonal vector from (572,292) to (0,0), color 3 (green), a vertical vector, color 1 (red), offset and common-endpoint vectors forming a small rectangle, and `00 FC` end of file.

**Old slide header** (before Release 9, also AutoShade 1.0 and AutoSketch 1.02): level indicator 1; aspect ratio is an **8-byte** native floating-point number; a 1-byte filler instead of the test number; 2-byte integers and the double are written in the creating CPU's native format, so old slides are not portable across machine types.

## Slide library

`"AutoCAD Slide Library 1.0"` CR LF `^Z` NUL NUL NUL NUL (32-byte header); one or more **36-byte directory entries** (slide name, NUL terminated, 32 bytes; address of the slide in the file, 4 bytes, low byte first); then the slides, each a complete slide file. The directory ends with an entry whose name starts with NUL. A library can mix old-format and new-format slides.

## Source docs

Verbatim copies, for details not covered above:

- [ch09-drawing-interchange-file-formats/03-slide-files.md](references/ch09-drawing-interchange-file-formats-03-slide-files.md)
- [ch09-drawing-interchange-file-formats/04-slide-library-files.md](references/ch09-drawing-interchange-file-formats-04-slide-library-files.md)
