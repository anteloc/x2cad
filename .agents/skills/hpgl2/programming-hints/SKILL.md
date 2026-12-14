---
name: programming-hints
description: 'Programming hints for PCL 5 and HP-GL/2 jobs: job structure with UEL and <Esc>E resets, page, cursor, font and raster behavior, efficient HP-GL/2 techniques (PE, polygon mode, Bezier, joins), performance limits, print overrun and page protection (ERROR 21), end-of-line wrap, display functions mode, and common printer errors 20, 21, 22, 40. Use to structure or debug a job stream and improve speed.'
---

# Programming Hints for HP-GL/2 Jobs

Practical advice for generating PCL 5 + HP-GL/2 jobs: job structure and resets, page and cursor behavior that affects the picture frame, efficient HP-GL/2 techniques, performance limits (print overrun, page protection), troubleshooting modes and the common printer errors. Use it to structure a job stream and to debug output that is missing, clipped or too slow. The HP-GL/2 commands themselves are in the group skills; mode switching is in [pcl-integration](../pcl-integration/SKILL.md).

## Job structure and resets

- Hewlett-Packard strongly recommends sending both `<Esc>E` and the UEL `<Esc>%-12345X` at the **start and end of every job**, **UEL first at the start, `<Esc>E` first at the end**, so each job begins from the default environment:

```text
<Esc>%-12345X          UEL (exit language)
<Esc>E                 printer reset
...job control (preamble), then per page: page control commands + data...
<Esc>E                 printer reset
<Esc>%-12345X          UEL
```

- UEL has the same effect as `<Esc>E` and also enters PJL mode on printers that support PJL; `<Esc>E` is kept for backward compatibility (a printer without PJL ignores UEL). Identical page-control commands for consecutive pages need only be sent once. **Do not send a printer reset within a job.**
- Device-specific commands the printer does not support are ignored (e.g. Duplex Print on a non-duplexing printer).
- Resetting also executes `IN`; see [pcl-integration](../pcl-integration/SKILL.md) for everything a PCL reset or page change resets in HP-GL/2.

## Page and cursor facts that matter for the picture frame

- Avoid setting the top margin or text length outside the printable area (data loss). Send **Top Margin before Text Length** (both use the current line spacing; text length sets the bottom margin). To address the whole logical page: top margin 0, perforation skip off, then position the cursor.
- Horizontal and vertical cursor positioning in decipoints, PCL units, or rows/columns **ignores margins** (do not rely on margins for it); vertical positioning can move into the perforation region. The top margin is the reference for absolute vertical positioning, the left edge of the logical page for absolute horizontal positioning, and the current active position (CAP) for relative moves.
- HMI is reset to the font pitch whenever a font is selected: re-specify non-standard HMI after each font selection. Line spacing is independent of font height and may need adjusting after a font change.
- Fonts: select by specifying **all** font characteristics (the shortcut method may fail); an ID not assigned to a font changes nothing; a non-existent character prints a Space; use the printer's Space control code rather than defining a space glyph. The transparent print data command is needed to print characters with codes 0, 7-15 and 27 in PC symbol sets (the HP-GL/2 equivalent is `TD`, see [labels-and-text-placement](../character-group/labels-and-text-placement/SKILL.md)).
- Raster: set resolution and presentation mode before Start Raster Graphics; do not send unnecessary white space; make sure drivers do not insert CR/LF into the data. **Horizontal and vertical lines are most efficient as graphics rules (black-filled rectangles); diagonal lines are most efficient as HP-GL/2 vectors.**
- Macros: HP-GL/2 is supported within a macro on some printers and behaves as in PCL; an auto-overlay macro runs on each page until disabled, deleted, a reset, or a page length/size/orientation change.

## Efficiency tips for HP-GL/2 images

- Line ends and joins: most efficient is a round join with butt ends; least efficient round join with triangular ends ([pens-lines-and-symbols](../line-and-fill-attributes/pens-lines-and-symbols/SKILL.md)).
- Default pen widths (5 dots wide or less) give the highest speed.
- Use **polygon mode** for polygons of 1000 points or fewer ([polygon-mode](../polygon-group/polygon-mode/SKILL.md)).
- **`PE` can reduce data by 60% to 70%** ([lines-and-pen-movement](../vector-group/lines-and-pen-movement/SKILL.md)).
- Use the command made for the shape (`ER`/`EA` for a rectangle rather than stroking four lines).
- Draw arcs and circles with **Bézier commands** to avoid computing the chord angle: better quality and efficiency ([circles-arcs-and-curves](../vector-group/circles-arcs-and-curves/SKILL.md)).
- To scale text, use the HP-GL/2 font selection commands (`SD`, `AD`) with scalable fonts (Intellifont/TrueType); scaling text with `SR`/`SI` is much less efficient. Font transformations (mirroring, scaling, slanting, rotating, outlining) are very processing intensive and can cause ERROR 21.
- To print text at the same place as PCL would, use label origin 21 (`LO21`).

## Performance, print overrun and page protection

- Each command takes time; pages with very many commands or an excessive number of font selections may not print at full speed, and there is a limit on data and commands per page at maximum speed.
- **Print overrun**: data is stored in an intermediate format and processed while the paper moves at constant speed; if processing cannot keep up, the page cannot print and **ERROR 21** appears. Turn **Page Protection** on (reserves memory so the full page image is built before the paper moves; available on many printers only with extra memory; set it for the most-used paper size: letter, A4 or legal) to print such pages. A frequent cause with graphics is a program that sends commands to print a single point many times.
- Parallel (Centronics) I/O has higher throughput than RS-232C serial; text benefits little, raster graphics and soft font downloads usually benefit.

## Troubleshooting commands

| Command | Effect |
|---|---|
| `<Esc>&s#C` End-of-Line Wrap | `0` enable, `1` disable (factory default disabled). When enabled a character that would go past the right margin first executes CR-LF; when disabled it may be clipped and the cursor set to the right margin |
| `<Esc>Y` / `<Esc>Z` Display Functions Mode | `Y` prints all control codes and escape sequences instead of executing them (CR is printed and executed as CR-LF; `<Esc>Z` is printed and executed); `Z` disables it. Send `<Esc>&s0C` first to avoid truncation. Undefined printable characters print as Space (PC symbol sets define printable characters in 0-31 and 128-159) |
| Auto-Continue (control panel) | when ON the printer shows an error message for 10 seconds then continues; when OFF every error stops printing |

## Common errors

| Error | Cause and fix |
|---|---|
| 20 ERROR | out of memory (font download, macro creation, raster download or page composition): reduce data (fonts, macros, raster white space, lower raster resolution) or add memory |
| 21 ERROR | page too complex to print (print overrun): simplify the page or enable Page Protection |
| 22 ERROR | I/O protocol problem: match hardware or Xon/Xoff handshake and check the cable |
| 40 ERROR | data transfer error (computer toggled while printer online, or baud rate/parity/data size mismatch): press CONTINUE/RESET and match the settings |

## Source docs

Verbatim copies, for details not covered above:

- [ch24-programming-hints/01-pcl-command-parsing.md](references/ch24-programming-hints-01-pcl-command-parsing.md)
- [ch24-programming-hints/02-job-control.md](references/ch24-programming-hints-02-job-control.md)
- [ch24-programming-hints/03-pcl-page-control-1.md](references/ch24-programming-hints-03-pcl-page-control-1.md)
- [ch24-programming-hints/04-pcl-cursor-positioning.md](references/ch24-programming-hints-04-pcl-cursor-positioning.md)
- [ch24-programming-hints/05-fonts.md](references/ch24-programming-hints-05-fonts.md)
- [ch24-programming-hints/06-pcl-raster-graphics.md](references/ch24-programming-hints-06-pcl-raster-graphics.md)
- [ch24-programming-hints/07-macros.md](references/ch24-programming-hints-07-macros.md)
- [ch24-programming-hints/08-hp-gl-2-vector-graphics.md](references/ch24-programming-hints-08-hp-gl-2-vector-graphics.md)
- [ch24-programming-hints/09-performance.md](references/ch24-programming-hints-09-performance.md)
- [ch24-programming-hints/10-troubleshooting-commands.md](references/ch24-programming-hints-10-troubleshooting-commands.md)
- [ch24-programming-hints/11-common-errors.md](references/ch24-programming-hints-11-common-errors.md)
