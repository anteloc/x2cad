---
name: initialization-and-defaults
description: 'HP-GL/2 initialization and defaults: IN (initialize everything, pen up, origin, P1/P2, pen width 0.35 mm), DF (default values table that keeps P1/P2, pen and rotation), CO comment syntax with double quotes, and PG/RP which the printer ignores, plus how a PCL reset executes IN and which PCL commands eject pages. Use at the start of a plot, when resetting leftover state, or when a command seems to be ignored.'
---

# Initialization, Defaults, Comments and Ignored Page Commands

`IN` and `DF` return HP-GL/2 to a known state; `CO` embeds comments; `PG` and `RP` are accepted but do nothing on PCL 5 printers. Use `IN` at the start of every plot to avoid "leftover" parameters from a previous job. Scaling, windowing and rotation commands are in [scaling-and-windowing](../scaling-and-windowing/SKILL.md).

## Establishing default conditions

- At the start of each print job (HP-GL/2 or PCL only) set defaults to avoid leftovers. Inside HP-GL/2 mode use `IN` (initialization, the user-selected defaults) or the weaker `DF`.
- A printer reset (`<Esc>E`) **executes `IN` automatically**, so after a reset at the start of the job the first entry into HP-GL/2 mode is at defaults. After you change anything and re-enter HP-GL/2 mode later, send `IN` again if you want defaults.

## `IN`: Initialize

```text
IN[;]
```

Resets **all** programmable HP-GL/2 functions to their defaults. It sets the same conditions as `DF`, plus:

- raises the pen (`PU`)
- returns the pen to the lower-left corner of the PCL Picture Frame (`PA0,0`)
- cancels drawing rotation (`RO`)
- sets P1 and P2 to the lower-left and upper-right corners of the picture frame (`IP`)
- sets pen width mode to metric, units millimeters (`WU`)
- sets the pen width to 0.35 mm (`PW`)
- sets the number of pens to 2 (black [1] and white [0])

Affects: `DF`, `RO`, `IP`, `PD`, `PU`, `WU`, `PW`.

## `DF`: Default Values

```text
DF[;]
```

Returns settings to defaults **while keeping the locations of P1 and P2** (unlike `IN`). It also updates the label Carriage Return point to the current pen location. Using `DF` at the start of a sequence defaults character size, slant, scaling and the items below. `DF` does **not** affect: locations of P1 and P2; the current pen, its location, width, width unit selection and up/down position; HP-GL/2 drawing rotation.

| Function | Command | Default condition |
|---|---|---|
| Anchor Corner | `AC` | lower-left corner of the PCL Picture Frame (not the picture frame anchor point), relative to the current coordinate system |
| Alternate Font Definition | `AD` | Stick Font (11.5-pt, 9-cpi, upright, medium) |
| Character Fill Mode | `CF` | solid fill, no edging |
| Absolute Direction | `DI1,0` | character direction parallel to X-axis |
| Define Label Terminator | `DT` | ETX and non-printing mode |
| Define Variable Text Path | `DV` | text printed left to right with normal line feed |
| Extra Space | `ES` | no extra space |
| Fill Type | `FT` | solid fill |
| Input Window | `IW` | equal to the PCL Picture Frame window |
| Line Attributes | `LA` | butt caps, mitered joins, miter limit = 5 |
| Label Origin | `LO1` | standard labeling at the current location |
| Line Type | `LT` | solid line, relative mode, pattern length = 4% of the diagonal from P1 to P2 |
| Plotting Mode | `PA` | absolute plotting |
| Polygon Mode | `PM` | polygon buffer cleared |
| Raster Fill | `RF` | solid black |
| Scalable or Bitmap Fonts | `SB0` | scalable fonts only |
| Scale | `SC` | user-unit scaling off |
| Screened Vectors | `SV` | no screening |
| Standard Font Definition | `SD` | Stick Font (11.5-pt, 9-cpi, upright, medium) |
| Absolute Character Size | `SI` | turns off size transformation |
| Character Slant | `SL` | no slant |
| Symbol Mode | `SM` | turns off symbol mode |
| Select Standard Font | `SS` | standard font selected |
| Transparency Mode | `TR1` | transparency on |
| Transparent Data | `TD` | normal printing mode |
| User-Defined Line Type | `UL` | defaults all 8 line types |

## `CO`: Comment

```text
CO "text ... text"
```

The comment string **must be delimited by double quotes**; the printer ignores comments. (`CO`, `LB` and `PE` are the commands with special terminator rules.)

## `PG` and `RP`: ignored

Both are ignored by the printer because they could cause undesirable results when importing plots; a page eject is possible only from PCL mode. A page is ejected (conditionally, if the print buffer has printable data) by `<Esc>E`, UEL, Flush All Pages, Page Length, Page Size, Orientation and Paper Source; the PCL cursor then goes to the top of form on the new page (3/4 of a line below the top margin). The PCL Form Feed control code ejects **unconditionally** and keeps the horizontal cursor position; the HP-GL/2 pen position is not affected by a Form Feed and stays in the same position on the next page. A page eject caused by any of the commands above **except Paper Source** defaults the HP-GL/2 pen position. To print several copies use the PCL Number of Copies command (Chapter 4 of the manual).

## Source docs

Verbatim copies, for details not covered above:

- [ch19-the-configuration-and-status-group/01-establishing-default-conditions.md](references/ch19-the-configuration-and-status-group-01-establishing-default-conditions.md)
- [ch19-the-configuration-and-status-group/06-co-comment.md](references/ch19-the-configuration-and-status-group-06-co-comment.md)
- [ch19-the-configuration-and-status-group/07-df-default-values.md](references/ch19-the-configuration-and-status-group-07-df-default-values.md)
- [ch19-the-configuration-and-status-group/08-in-initialize.md](references/ch19-the-configuration-and-status-group-08-in-initialize.md)
- [ch19-the-configuration-and-status-group/12-pg-advance-full-page.md](references/ch19-the-configuration-and-status-group-12-pg-advance-full-page.md)
- [ch19-the-configuration-and-status-group/14-rp-replot.md](references/ch19-the-configuration-and-status-group-14-rp-replot.md)
