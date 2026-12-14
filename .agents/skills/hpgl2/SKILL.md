---
name: hpgl2
description: 'Reference for HP-GL/2, the vector graphics language of HP PCL 5 printers (it emulates a pen plotter: pen selection, pen up/down, plotter units), from Part II of the PCL 5 Printer Language Technical Reference Manual. Gives exact command syntax, parameter formats, ranges and defaults for the two-letter mnemonics (IN SP PU PD PA PR PE CI AA AR AT BZ BR PM FP EP EA ER RA RR EW WG LT LA PW WU FT SC IP IR IW RO LB SD SI DI), the command-group map, syntax rules (terminators, optional parameters, LOST mode) and the <Esc>%0B / <Esc>%0A mode switch. Use when generating, parsing, debugging or converting to HP-GL or HP-GL/2 (for example SVG to HP-GL plotter output), or when you need to check what a command accepts. Start here, then open the subskill for the command group.'
---

# HP-GL/2 Vector Graphics (PCL 5 Printers)

HP-GL/2 is the vector graphics language of PCL 5 printers: a stream of two-letter commands that move an imaginary pen to draw lines, arcs, curves, polygons, fills and text labels. This skill is built from Part II of the *PCL 5 Printer Language Technical Reference Manual* (HP part no. 5961-0509). It gives exact command syntax, parameters, ranges and defaults so you can generate, parse or debug HP-GL/2 output (for example when converting vector drawings such as SVG to HP-GL/2). Open the subskill for the group of commands you need; the verbatim manual pages are in each skill's `references/` folder.

## Two command classes

| Class | Used when | Purpose |
|---|---|---|
| **PCL** commands (`<Esc>...`) | printer is in PCL mode | define the picture frame on the page, enter HP-GL/2 mode |
| **HP-GL/2** commands (`IN;SP1;...`) | printer is in HP-GL/2 mode | define the image, and return to PCL mode |

Printing vector graphics always means leaving PCL mode and entering HP-GL/2 mode. The mode switches and picture frame are in [pcl-integration](pcl-integration/SKILL.md).

```text
<Esc>E          reset the printer
<Esc>%0B        enter HP-GL/2 mode (pen at its previous HP-GL/2 position)
IN;SP1;PA10,10;PD2500,10,10,1500,10,10;
<Esc>%0A        enter PCL mode
<Esc>E          reset: end the job and eject the page
```

The same job from BASIC (`<Esc>` is `CHR$(27)`):

```basic
10 LPRINT CHR$(27);"E";             :REM Reset the printer
20 LPRINT CHR$(27);"%0B";           :REM Enter HP-GL/2 Mode
30 LPRINT "IN";                     :REM Initialize HP-GL/2 Mode
40 LPRINT "SP1PA10,10";             :REM Select Pen & move to 10,10
50 LPRINT "PD2500,10,10,1500,10,10;";  :REM Pen down & draw
60 LPRINT CHR$(27);"%0A";           :REM Enter PCL Mode
70 LPRINT CHR$(27);"E";             :REM Reset to end job/eject page
```

In C, write the escape as `\033` and double the percent sign for `fprintf` (`fprintf(prn, "\033%%0B")`); the manual's own C example opens `PRN`, sends the reset, enters HP-GL/2, sends `IN`, `SP1PA10,10`, the `PD` line, then `%%0A` and the final reset. Examples in the manual are "generic": they show the commands, not a particular language's quoting.

## Command syntax

An HP-GL/2 command has four parts: **mnemonic**, **parameters**, **separators**, **terminator**.

- **Mnemonic**: two letters, upper or lower case (`IN`, `SP`, `CI`).
- **Parameters**: some commands have none; others have required or optional ones.
- **Separators**: a comma or space; for numeric parameters also a `+` or `-` sign. Commas are recommended (some computers drop spaces).
- **Terminator**: a semicolon, or the first letter of the next mnemonic, a white space, or a tab. Exceptions: `LB` ends with a user-defined character (default ETX, decimal 3); `PE` cannot use the first letter of the next mnemonic and **must** end with `;`; the `CO` comment string must be delimited by double quotes. The **last command before leaving HP-GL/2 mode must end with a semicolon.**

The recommended compact style uses the next mnemonic as terminator, no space between mnemonic and parameters, and commas between parameters; the manual's examples use semicolons for clarity.

### Notation used in command descriptions

| Notation | Meaning |
|---|---|
| `AA` | mnemonic, shown upper case and separated from parameters |
| *param* | parameter (italic in the manual) |
| `[ ]` | optional parameter(s) |
| `[p1,p2...[,p1,p2]]` | optional parameters that must be given as a pair |
| `params...params` | repeat the group as often as the command allows |
| `text...text` | range of ASCII characters (as in `LB`) |
| `(....)` | a range of the previous parameter, but every X needs a Y |
| `(;)` | terminator; semicolon is optional for most commands |
| `(3,4)` in prose | parentheses are **not** part of the syntax |

### Omitting optional parameters

If you omit an optional parameter you must omit **all later parameters** of that command (`DT` is the exception). Omitted parameters keep their last value, or the default if none was given since the last `DF` or `IN`. Example: `LT6,25,1` sets type, pattern length and mode; `LT6` changes only the type; `LT6,1` makes `1` the **second** parameter (pattern length).

### Parameter formats

| Format | Range | Behavior |
|---|---|---|
| Integer | -1,073,741,823 (-2^30 + 1) to 1,073,741,823 (2^30 - 1) | fractions rounded to nearest integer; out-of-range gives unexpected results |
| Clamped integer | -32,768 to 32,767 | rounded; values outside are **clamped** to the limits (no error) |
| Real | integer part within the integer range | at least 6 significant digits; decimal point may be omitted |
| Clamped real | integer part -32,768 to 32,767 | at least 6 significant digits; clamped |
| Label | any characters | text for `LB` |

- Many commands narrow the range; the command's parameter table says so.
- "**Current units**" in a parameter table means user-units when scaling is on (`SC`) and plotter units when it is off.
- Exponential notation (`6.03E8`) is **not** accepted: send fixed-point numbers.
- Coordinates beyond the effective window are clipped, not rejected.

### LOST mode

If scaled parameters become larger than the device can represent internally (e.g. at 7200 units/inch), the device enters **LOST mode**: the pen is raised and all relative drawing commands are ignored until an absolute move to an in-range point.

- Ignored in LOST mode: `AA AR AT CI CP EA ER EW LB PE PM PR RA RR RT WG`.
- Still allowed: `AC AD CF CO DF DI DR DT DV ES FT IN IP IR IW LA LO LT PA PD PG PU PW RF RO RP SA SB SC SD SI SL SM SP SR SS TD UL WU` and the `PM1`/`PM2` forms of `PM`.
- `IN`, `PG`, `RP` and `PA` with in-range parameters clear it; `PD` and `PU` in absolute mode with in-range parameters also clear it. When `PD` clears it, a line is drawn from the last valid position to the first point; when `PA` clears it the pen stays up until a `PD`.

## Commands by group

Mnemonics are two letters; footnotes from the manual: `PG` and `RP` are ignored by HP LaserJet printers; `FI`, `FN` belong to the Dual Context Extensions; `SV`, `TR` belong to the Palette Extensions.

| Group | Commands | Skill |
|---|---|---|
| Configuration and Status | `CO` Comment, `DF` Default Values, `IN` Initialize, `IP` Input P1 and P2, `IR` Input Relative P1 and P2, `IW` Input Window, `PG` Advance Page, `RO` Rotate Coordinate System, `RP` Replot, `SC` Scale | [configuration-and-status](configuration-and-status/SKILL.md) |
| Vector | `AA` Arc Absolute, `AR` Arc Relative, `AT` Absolute Arc Three Point, `BR` Bezier Relative, `BZ` Bezier Absolute, `CI` Circle, `PA` Plot Absolute, `PD` Pen Down, `PE` Polyline Encoded, `PR` Plot Relative, `PU` Pen Up, `RT` Relative Arc Three Point | [vector-group](vector-group/SKILL.md) |
| Polygon | `EA` Edge Rectangle Absolute, `EP` Edge Polygon, `ER` Edge Rectangle Relative, `EW` Edge Wedge, `FP` Fill Polygon, `PM` Polygon Mode, `RA` Fill Rectangle Absolute, `RR` Fill Rectangle Relative, `WG` Fill Wedge | [polygon-group](polygon-group/SKILL.md) |
| Line and Fill Attributes | `AC` Anchor Corner, `FT` Fill Type, `LA` Line Attributes, `LT` Line Type, `PW` Pen Width, `RF` Raster Fill Definition, `SM` Symbol Mode, `SP` Select Pen, `SV` Screened Vectors, `TR` Transparency Mode, `UL` User-defined Line Type, `WU` Pen Width Unit Selection | [line-and-fill-attributes](line-and-fill-attributes/SKILL.md) |
| Character | `AD` Alternate Font Definition, `CF` Character Fill Mode, `CP` Character Plot, `DI` Absolute Direction, `DR` Relative Direction, `DT` Define Label Terminator, `DV` Define Variable Text Path, `ES` Extra Space, `FI` Select Primary Font, `FN` Select Secondary Font, `LB` Label, `LO` Label Origin, `SA` Select Alternate Font, `SB` Scalable or Bitmap Fonts, `SD` Standard Font Definition, `SI` Absolute Character Size, `SL` Character Slant, `SR` Relative Character Size, `SS` Select Standard Font, `TD` Transparent Data | [character-group](character-group/SKILL.md) |

## Which skill for which task

| Task | Open |
|---|---|
| Coordinates, plotter units vs user-units, pen up/down, absolute vs relative, effective window | [coordinate-system](coordinate-system/SKILL.md) |
| Place a plot on the page, enter/leave HP-GL/2, picture frame, scale a plot to fit, defaults after PCL changes | [pcl-integration](pcl-integration/SKILL.md) |
| `IN`, `DF`, `IP`, `IR`, `IW`, `RO`, `SC`, `PG`, `RP`, `CO` | [configuration-and-status](configuration-and-status/SKILL.md) |
| Lines, polylines, `PE` encoding, circles, arcs, Béziers | [vector-group](vector-group/SKILL.md) |
| Rectangles, wedges, polygons, filled shapes | [polygon-group](polygon-group/SKILL.md) |
| Pens, widths, line types, fills, hatching, transparency, symbols | [line-and-fill-attributes](line-and-fill-attributes/SKILL.md) |
| Text labels, fonts, size, direction | [character-group](character-group/SKILL.md) |
| Parsing, job control, performance, troubleshooting | [programming-hints](programming-hints/SKILL.md) |
| Meaning of a term | [glossary](glossary/SKILL.md) |

## Practical rules from the manual

- After a reset no pen is selected and the pen is up, so nothing prints until you send `SP` (the manual's examples always start `IN;SP1;`). On entering HP-GL/2 mode, select a pen and pen-up move to the starting position.
- Mnemonics may be upper or lower case.
- Numbers (3,4) in the manual are never written with parentheses in real data.
- Keep the semicolon after the last command before `<Esc>%0A`.

> Text conversion notes: the manual's stacked "E over C" Esc symbol is written `<Esc>`, slashed zeros are `0`, powers of two in ranges are `2^30` etc., and figures are not included (only their captions).

## Coding Golden Rules (MANDATORY)

Always honour these when writing code:

- **KISS:** do **NOT** write **overcomplicated** code!
- **Principle of Least Surprise:** do **NOT** surprise other code readers!
- Make code **intuitive:**
    - So **familiar** it's easy to **learn**.
    - So **simple** it's easy to **understand**.
    - So **idiomatic** it's easy to **read and write**.
    - So **self-explanatory** that **code documentation** is mostly **code itself**.
    - So **lean** there is **just what's needed**, no more no less.
- **Add code comments** for other agents to follow:
    - **ONLY** when strictly required, i.e. when code itself would't be enough.
    - **Helpful** for **understanding the codebase.**
    - **Useful** to resume work by other agents.
    - **Same intuitiveness principles** as for code.

## Subskills

Read the one that matches your task:

- [coordinate-system](coordinate-system/SKILL.md): HP-GL/2 coordinate system, units and pen model: default origin and +Y direction versus PCL, plotter units (40 per mm, 1016 per inch) versus user-units, the effective window (hard clip, soft clip, logical page, picture frame), pen up/down status and current pen location, commands with an automatic pen down (CI EA ER EW FP RA RR WG LB SM), scaling overview, and absolute versus relative plotting (PA PR). Use before computing coordinates, converting units or choosing absolute or relative output, or when lines are missing or clipped.
- [pcl-integration](pcl-integration/SKILL.md): How HP-GL/2 is embedded in a PCL 5 job: entering and leaving HP-GL/2 mode (<Esc>%0B, <Esc>%1B, <Esc>%0A, <Esc>%1A), the PCL Picture Frame (<Esc>*c#X, <Esc>*c#Y, <Esc>*c0T anchor point), plot size commands <Esc>*c#K and <Esc>*c#L that scale an imported plot to the frame, page size-independent plots, orientation interactions with RO, and what PCL resets or page changes reset in HP-GL/2 (IN, P1/P2, window, polygon buffer, pen position). Use to place and scale a plot on the page, build the PCL wrapper around HP-GL/2 data, or debug why HP-GL/2 state changed.
- [configuration-and-status](configuration-and-status/SKILL.md): Overview of the HP-GL/2 Configuration and Status group: CO comment, DF default values, IN initialize, IP and IR scaling points, IW input window, PG and RP (ignored), RO rotate, SC scale. Use to find which of these commands to read; it routes to the initialization and the scaling/windowing subskills.
- [vector-group](vector-group/SKILL.md): Overview of the HP-GL/2 Vector group: pen movement and lines (PA PR PD PU PE) and curves (CI AA AR AT RT BZ BR). Use to pick the right drawing command; it routes to the lines-and-pen-movement and circles-arcs-and-curves subskills.
- [polygon-group](polygon-group/SKILL.md): Overview of the HP-GL/2 Polygon group and the polygon buffer: EA ER RA RR rectangles, EW WG wedges, PM polygon mode, EP edge polygon, FP fill polygon. Use to choose between rectangle, wedge and polygon-mode commands; it routes to the subskills.
- [line-and-fill-attributes](line-and-fill-attributes/SKILL.md): Overview of the HP-GL/2 Line and Fill Attributes group: SP PW WU LA LT UL SM (pens, widths, line types, line ends and joins, symbols) and FT AC RF SV TR (fills, anchor corner, raster fills, screening, transparency). Use to choose the attribute command; it routes to the pens-lines-and-symbols and fill-and-transparency subskills.
- [character-group](character-group/SKILL.md): Overview of the HP-GL/2 Character group for text labels: LB DT LO CP ES TD (printing and placement), DI DR DV SI SR SL (direction, size, slant) and SD AD SS SA FI FN SB CF (fonts). Use to choose the text command; it routes to the labels, direction-and-size and fonts subskills.
- [programming-hints](programming-hints/SKILL.md): Programming hints for PCL 5 and HP-GL/2 jobs: job structure with UEL and <Esc>E resets, page, cursor, font and raster behavior, efficient HP-GL/2 techniques (PE, polygon mode, Bezier, joins), performance limits, print overrun and page protection (ERROR 21), end-of-line wrap, display functions mode, and common printer errors 20, 21, 22, 40. Use to structure or debug a job stream and improve speed.
- [glossary](glossary/SKILL.md): Glossary of HP-GL/2 and PCL terms: CAP and cursor, logical page and printable area, positive and negative angles of rotation, decipoint, point, dot and resolution, escape character and sequences, reset and UEL, PJL, print environment, macros, fonts (spacing, pitch, height, stroke weight, symbol set, scalable, bitmap, primary/secondary), HMI and VMI. Use to look up the meaning of a term.

## Source docs

Verbatim copies, for details not covered above:

- [index.md](references/index.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/00-overview.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-00-overview.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/02-hp-gl-2-commands-and-syntax.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-02-hp-gl-2-commands-and-syntax.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/03-using-hp-gl-2-with-programming-languages.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-03-using-hp-gl-2-with-programming-languages.md)
