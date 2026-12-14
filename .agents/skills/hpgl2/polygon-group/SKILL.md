---
name: polygon-group
description: 'Overview of the HP-GL/2 Polygon group and the polygon buffer: EA ER RA RR rectangles, EW WG wedges, PM polygon mode, EP edge polygon, FP fill polygon. Use to choose between rectangle, wedge and polygon-mode commands; it routes to the subskills.'
---

# Polygon Group

The polygon commands draw rectangles, wedges (pie slices) and arbitrary polygons, edged (outlined) and/or filled. Every command in this group uses the **polygon buffer**, a temporary storage area in the printer.

| Command | Summary | Skill |
|---|---|---|
| `EA` Edge Rectangle Absolute | outlines a rectangle given by absolute coordinates | [rectangles-and-wedges](rectangles-and-wedges/SKILL.md) |
| `ER` Edge Rectangle Relative | outlines a rectangle given by relative coordinates | [rectangles-and-wedges](rectangles-and-wedges/SKILL.md) |
| `RA` Fill Rectangle Absolute | fills an absolute rectangle | [rectangles-and-wedges](rectangles-and-wedges/SKILL.md) |
| `RR` Fill Rectangle Relative | fills a relative rectangle | [rectangles-and-wedges](rectangles-and-wedges/SKILL.md) |
| `EW` Edge Wedge | defines and outlines a wedge | [rectangles-and-wedges](rectangles-and-wedges/SKILL.md) |
| `WG` Fill Wedge | defines and fills a wedge | [rectangles-and-wedges](rectangles-and-wedges/SKILL.md) |
| `PM` Polygon Mode | create user-defined polygons in the buffer | [polygon-mode](polygon-mode/SKILL.md) |
| `EP` Edge Polygon | outlines the buffer's polygon | [polygon-mode](polygon-mode/SKILL.md) |
| `FP` Fill Polygon | fills the buffer's polygon | [polygon-mode](polygon-mode/SKILL.md) |

Which commands use the buffer without allowing polygon mode: `EA`, `ER`, `EW`, `RA`, `RR`, `WG`. Fill patterns and pen/line settings come from the [line-and-fill-attributes](../line-and-fill-attributes/SKILL.md) group (`FT`, `RF`, `LT`, `PW`, `SP`).

## Subskills

Read the one that matches your task:

- [rectangles-and-wedges](rectangles-and-wedges/SKILL.md): HP-GL/2 rectangles and wedges: EA and ER edge rectangles, RA and RR fill rectangles (absolute or relative opposite corner), EW and WG edge or fill wedges (radius sign sets the zero reference, start and sweep angle, 360 degree sweep for a filled circle), automatic pen down and polygon buffer side effects. Use to draw boxes, bars, pie slices or filled circles.
- [polygon-mode](polygon-mode/SKILL.md): HP-GL/2 polygon mode and the polygon buffer: PM0 PM1 PM2 to define polygons, subpolygons and holes with drawing commands, allowed commands, CI inside polygon mode, EP edge polygon, FP fill polygon with even/odd or non-zero winding, buffer capacity (8 bytes per point) and point counting. Use to draw or fill arbitrary closed paths and shapes with holes.

## Source docs

Verbatim copies, for details not covered above:

- [ch21-the-polygon-group/00-overview.md](references/ch21-the-polygon-group-00-overview.md)
