# Initialization, Defaults, Comments and Page Commands

Start every plot from a known state. "Leftover" parameters from an earlier job or plot are the usual cause of surprises. The group overview is `references/docs/ch19-the-configuration-and-status-group-00-overview.md`.

## `IN` or `DF`?

| | `IN` (Initialize) | `DF` (Default Values) |
|---|---|---|
| Resets | **all** programmable HP-GL/2 features | most features (Table 19-7) |
| P1 and P2 | moved to the frame's lower-left and upper-right corners (`IP`) | **kept** |
| Pen | raised (`PU`), moved to the frame's lower left (`PA0,0`) | current pen, location, up/down, width and `WU` mode **kept** |
| Rotation | `RO` cancelled | kept |
| Pen width | `WU` metric (mm), `PW` 0.35 mm | kept |
| Pens | number of pens set to 2: black `1` and white `0` | kept |
| Label carriage return | — | set to the current pen location |

- Use `IN` at the start of each plot. The manual's examples always begin `IN;`. `<Esc>E` runs an `IN` itself, but only the **first** entry into HP-GL/2 after the reset is at defaults. When you re-enter HP-GL/2 later, send `IN` again if you want defaults.
- Use `DF` to clear drawing state (scaling, fills, line types, labels, polygon buffer) while keeping your P1/P2, pen and rotation.
- Syntax: `IN [;]` and `DF [;]`, with no parameters. See `references/docs/ch19-the-configuration-and-status-group-08-in-initialize.md` and `references/docs/ch19-the-configuration-and-status-group-07-df-default-values.md`. The reasons to reset are in `references/docs/ch19-the-configuration-and-status-group-01-establishing-default-conditions.md`.

## What the defaults are

Table 19-7 in the `DF` page lists every default. These ones catch people out:

- `SC`: user-unit scaling **off**, so coordinates are plotter units.
- `IW`: the window equals the PCL Picture Frame.
- `PA`: absolute plotting.
- `LT`: a solid line. Its pattern length, when used, is 4% of the P1–P2 diagonal, in relative mode.
- `LA`: butt caps, mitered joins, miter limit 5.
- `FT`: solid fill. `TR1`: transparency on. `SV`: no screening.
- Fonts: `SD` and `AD` are Stick Font (11.5 pt, 9 cpi, upright, medium). `SB0` gives scalable fonts only.
- Labels: `DI1,0` (along X), `LO1`, `DT` = ETX with no printing, `DV` left to right, no `SL` slant, `ES` 0.
- `PM`: the polygon buffer is cleared. `UL`: all 8 line types revert.

## Comments: `CO`

`CO "text ... text"` must enclose its text in double quotes. The printer ignores it. Use it to label sections of generated HP-GL/2. See `references/docs/ch19-the-configuration-and-status-group-06-co-comment.md`.

## `PG` and `RP` do nothing

PCL 5 printers **ignore** Advance Full Page (`PG`) and Replot (`RP`). A page can only be ejected from PCL mode:

- **Conditional ejects** happen only if the buffer holds printable data: `<Esc>E`, UEL, Flush All Pages, Page Length, Page Size, Orientation and Paper Source. The PCL cursor goes to top of form, 3/4 of a line below the top margin.
- **Form Feed** ejects unconditionally and keeps the horizontal cursor position. It does **not** move the HP-GL/2 pen, which stays at the same place on the next page.
- An eject by any of the commands above except Paper Source **defaults the HP-GL/2 pen position**.
- For several copies, use the PCL Number of Copies command, not `RP`.

Details are in `references/docs/ch19-the-configuration-and-status-group-12-pg-advance-full-page.md` and `references/docs/ch19-the-configuration-and-status-group-14-rp-replot.md`.

## Source docs

- `references/docs/ch19-the-configuration-and-status-group-00-overview.md`
- `references/docs/ch19-the-configuration-and-status-group-01-establishing-default-conditions.md`
- `references/docs/ch19-the-configuration-and-status-group-06-co-comment.md`
- `references/docs/ch19-the-configuration-and-status-group-07-df-default-values.md`
- `references/docs/ch19-the-configuration-and-status-group-08-in-initialize.md`
- `references/docs/ch19-the-configuration-and-status-group-12-pg-advance-full-page.md`
- `references/docs/ch19-the-configuration-and-status-group-14-rp-replot.md`
