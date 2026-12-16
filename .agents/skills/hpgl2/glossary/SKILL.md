---
name: glossary
description: 'Glossary of HP-GL/2 and PCL terms: CAP and cursor, logical page and printable area, positive and negative angles of rotation, decipoint, point, dot and resolution, escape character and sequences, reset and UEL, PJL, print environment, macros, fonts (spacing, pitch, height, stroke weight, symbol set, scalable, bitmap, primary/secondary), HMI and VMI. Use to look up the meaning of a term.'
---

# Glossary of Terms (HP-GL/2 and PCL)

Definitions from the manual's glossary, limited to the terms that matter when generating or reading HP-GL/2 in a PCL 5 job. The verbatim glossary (including interface, configuration, memory and font-format terms) is in `references/glossary.md`. HP-GL/2 specific meanings are expanded in the other skills.

## Terms used by HP-GL/2

| Term | Meaning |
|---|---|
| **HP-GL/2** | the graphics language PCL 5 printers use to print vector graphics, created inside applications or imported; faster I/O and smaller storage than raster for many technical drawings and business graphics ([root skill](../SKILL.md)) |
| **Vector graphics** | drawing lines, area fills and other objects, generally more efficient than raster graphics |
| **Raster graphics** | images composed of groups of dots; PCL has commands for them |
| **CAP (Current Active Position)** | the PCL cursor position: the current printing position where a command begins laying out page data. In HP-GL/2 the pen position plays this role ([coordinate-system](../coordinate-system/SKILL.md)) |
| **Cursor** | the CAP; it can move anywhere within the logical page but not outside it |
| **Logical page** | the PCL addressable area in which the cursor can be positioned |
| **Printable area** | the part of the physical page where the printer can place a dot; the physical page is the installed media |
| **Aspect ratio** | ratio of an image's width to height |
| **Positive angle of rotation** | HP-GL/2 rotation from the +X axis toward the +Y axis; the relation of +X to +Y can change with scaling points or factors, which flips what "positive" looks like on paper |
| **Negative angle of rotation** | rotation from +X toward -Y (same caveat); see [circles-arcs-and-curves](../vector-group/circles-arcs-and-curves/SKILL.md) |
| **Decipoint** | 1/720 inch; used for the picture frame size ([pcl-integration](../pcl-integration/SKILL.md)) |
| **Point** | a PCL point is 1/72 inch; font height is measured in points |
| **Dot** | the smallest printable unit; 1/300 or 1/600 inch on HP LaserJet printers; the number per inch is the resolution |
| **Resolution** | dots per inch (300 dpi on earlier LaserJets: 90,000 dots per square inch; the LaserJet 4 prints 300 or 600 dpi) |
| **PCL units** | user-definable units for PCL cursor moves, set by the Unit of Measure command (formerly "PCL dots"; not the physical dots) |
| **Escape character** | ASCII decimal 27, the control code that starts every PCL command (`<Esc>` in this skill) |
| **Escape sequence / PCL command** | two or more characters starting with the escape character; PCL commands persist until repeated with a new value or reset. Three kinds: control codes, two-character escape sequences, parameterized escape sequences |
| **Control code** | a PCL command type that starts a function (CR, LF, FF) |
| **Reset** | `<Esc>E` or the control panel: restores the user default environment and deletes temporary fonts, macros, user-defined symbol sets and patterns |
| **UEL (Universal Exit Language)** | `<Esc>%-12345X`: shuts PCL down and returns control to PJL; same effect as `<Esc>E`; recognized by both PCL 5 and HP-GL/2 ([programming-hints](../programming-hints/SKILL.md)) |
| **PJL (Printer Job Language)** | job-level control such as switching printer languages between jobs, two-way communication, control panel changes |
| **Print environment** | all current feature settings; four levels: factory default, user default, modified print environment, overlay environment |
| **Factory default / user default** | factory default is in ROM; user default is selectable from the control panel |
| **Macro** | escape sequences, control codes and data downloaded to the printer and run with one command |
| **Rule** | a solid-filled rectangular area |
| **User-defined pattern** | pattern designed by the user, downloaded and used for area fills, in addition to the eight shading patterns and six cross-hatch patterns |

## Fonts and text terms

| Term | Meaning |
|---|---|
| **Font** | set of characters with similar characteristics: name, typeface, spacing, height, pitch, style, stroke weight, symbol set, orientation |
| **Spacing** | fixed (constant inter-character spacing) or proportional (varies with character shape) |
| **Pitch** | characters per horizontal inch; applies only to fixed-spaced fonts |
| **Height** | body of the type in points (slightly more than descender bottom to capital top) |
| **Stroke weight** | thickness of the strokes (e.g. medium, bold) |
| **Style / treatment** | style: angularity of strokes (upright, italic, condensed); treatment: style and/or weight combination |
| **Typeface** | generic name for graphics symbols with common design features |
| **Symbol set** | unique ordering of the characters in a font (e.g. PC-8 for US IBM-PC applications) |
| **Symbol index (MSL, Unicode)** | grouping of symbols to which unbound fonts can be bound; MSL = Master Symbol List, Unicode used by TrueType |
| **Bound / unbound font** | bound: fixed symbol set (Roman-8, PC-8); unbound: can be bound to a set chosen from a symbol index |
| **Scalable / bitmap font** | scalable fonts have outlines and can be sized and transformed; a bitmap font exists in one defined size ([fonts](../character-group/fonts/SKILL.md)) |
| **Soft font / font cartridge / internal fonts** | fonts stored on disk and downloaded; on a removable cartridge; resident in the printer when shipped |
| **Primary / secondary font** | two fonts defined internally at once: primary accessed with control code SI (15), secondary with SO (14); default is primary |
| **HMI** | Horizontal Motion Index: column distance in 1/120 inch; affects all characters for fixed pitch fonts, only the space for proportional fonts; factory default 12 (10 characters per inch) |
| **VMI** | Vertical Motion Index: row distance in 1/48 inch; factory default 8 (six lines per inch) |
| **Orientation (portrait/landscape)** | portrait: print across the width of the page; landscape: across the length |

## Source docs

Verbatim copies, for details not covered above:

- [glossary/glossary.md](references/glossary-glossary.md)
