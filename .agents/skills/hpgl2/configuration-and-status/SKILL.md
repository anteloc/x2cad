---
name: configuration-and-status
description: 'Overview of the HP-GL/2 Configuration and Status group: CO comment, DF default values, IN initialize, IP and IR scaling points, IW input window, PG and RP (ignored), RO rotate, SC scale. Use to find which of these commands to read; it routes to the initialization and the scaling/windowing subskills.'
---

# Configuration and Status Group

The commands that establish default conditions, scale images, enlarge or reduce them, set up a window (soft-clip limits), mirror drawings, rotate the coordinate system, and add comments. Table of the group:

| Command | Summary | Skill |
|---|---|---|
| `CO` Comment | comments inside a command sequence | [initialization-and-defaults](initialization-and-defaults/SKILL.md) |
| `DF` Default Values | sets most programmable features to defaults | [initialization-and-defaults](initialization-and-defaults/SKILL.md) |
| `IN` Initialize | sets **all** programmable features to defaults | [initialization-and-defaults](initialization-and-defaults/SKILL.md) |
| `PG` Advance Full Page | **ignored** | [initialization-and-defaults](initialization-and-defaults/SKILL.md) |
| `RP` Replot | **ignored** | [initialization-and-defaults](initialization-and-defaults/SKILL.md) |
| `IP` Input P1 and P2 | scaling points in plotter units | [scaling-and-windowing](scaling-and-windowing/SKILL.md) |
| `IR` Input Relative P1 and P2 | scaling points as a percentage of the picture frame | [scaling-and-windowing](scaling-and-windowing/SKILL.md) |
| `IW` Input Window | soft-clip window | [scaling-and-windowing](scaling-and-windowing/SKILL.md) |
| `RO` Rotate Coordinate System | rotate by 90, 180, 270 degrees | [scaling-and-windowing](scaling-and-windowing/SKILL.md) |
| `SC` Scale | user-unit coordinate system | [scaling-and-windowing](scaling-and-windowing/SKILL.md) |

`PG` and `RP` are useful in plotter applications but are not the optimal solution for PCL 5 printers; other PCL commands do the same job (Number of Copies, Form Feed).

Start every HP-GL/2 plot with `IN;` (all examples in the manual do). Concepts behind P1/P2, units and the effective window are in [coordinate-system](../coordinate-system/SKILL.md); the PCL side (picture frame, mode switching) is in [pcl-integration](../pcl-integration/SKILL.md).

## Subskills

Read the one that matches your task:

- [initialization-and-defaults](initialization-and-defaults/SKILL.md): HP-GL/2 initialization and defaults: IN (initialize everything, pen up, origin, P1/P2, pen width 0.35 mm), DF (default values table that keeps P1/P2, pen and rotation), CO comment syntax with double quotes, and PG/RP which the printer ignores, plus how a PCL reset executes IN and which PCL commands eject pages. Use at the start of a plot, when resetting leftover state, or when a command seems to be ignored.
- [scaling-and-windowing](scaling-and-windowing/SKILL.md): HP-GL/2 scaling, scaling points P1/P2, soft-clip windows and rotation: SC (anisotropic, isotropic with left/bottom, point-factor types), IP (plotter units) and IR (percent of picture frame), IW input window, RO rotate 0/90/180/270, plus recipes for enlarging or reducing, equal-size pictures, mirror images, and matching the PCL coordinate system. Use when mapping drawing coordinates (such as SVG user units) to the page, clipping to a region, or rotating or mirroring output.

## Source docs

Verbatim copies, for details not covered above:

- [ch19-the-configuration-and-status-group/00-overview.md](references/ch19-the-configuration-and-status-group-00-overview.md)
