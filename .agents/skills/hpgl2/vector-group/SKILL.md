---
name: vector-group
description: 'Overview of the HP-GL/2 Vector group: pen movement and lines (PA PR PD PU PE) and curves (CI AA AR AT RT BZ BR). Use to pick the right drawing command; it routes to the lines-and-pen-movement and circles-arcs-and-curves subskills.'
---

# Vector Group

The vector commands let you plot with absolute or relative coordinates, draw lines, arcs, Bézier curves and circles, and encode coordinates to raise throughput.

| Command | Summary | Skill |
|---|---|---|
| `PA` Plot Absolute | absolute plotting / moves to absolute coordinates | [lines-and-pen-movement](lines-and-pen-movement/SKILL.md) |
| `PR` Plot Relative | relative plotting / moves relative to the pen | [lines-and-pen-movement](lines-and-pen-movement/SKILL.md) |
| `PD` Pen Down | lowers the pen, draws to points | [lines-and-pen-movement](lines-and-pen-movement/SKILL.md) |
| `PU` Pen Up | lifts the pen, moves without drawing | [lines-and-pen-movement](lines-and-pen-movement/SKILL.md) |
| `PE` Polyline Encoded | encoded `PA`/`PR`/`PU`/`PD`/`SP` for throughput | [lines-and-pen-movement](lines-and-pen-movement/SKILL.md) |
| `CI` Circle | circle of a given radius around the pen | [circles-arcs-and-curves](circles-arcs-and-curves/SKILL.md) |
| `AA` / `AR` Arc Absolute / Relative | arc about a center | [circles-arcs-and-curves](circles-arcs-and-curves/SKILL.md) |
| `AT` / `RT` Arc Three Point (absolute / relative) | arc through two points | [circles-arcs-and-curves](circles-arcs-and-curves/SKILL.md) |
| `BZ` / `BR` Bezier Absolute / Relative | cubic Bézier curves | [circles-arcs-and-curves](circles-arcs-and-curves/SKILL.md) |

Shared behavior: every drawing command uses the current pen, up/down status, line type and line attributes (see [line-and-fill-attributes](../line-and-fill-attributes/SKILL.md)); coordinates are **current units** (user-units when scaling is on, otherwise plotter units); an odd trailing coordinate (X without Y) is ignored. Lines are drawn only inside the effective window, and a line exactly on the window border is clipped to half its width ([coordinate-system](../coordinate-system/SKILL.md)). All vector commands that add points also work in polygon mode and symbol mode ([polygon-group](../polygon-group/SKILL.md), `SM`).

## Subskills

Read the one that matches your task:

- [lines-and-pen-movement](lines-and-pen-movement/SKILL.md): HP-GL/2 line drawing and pen movement: PA plot absolute, PR plot relative, PD pen down and PU pen up with coordinate lists, and PE polyline encoded (flags : < > = 7, base 64 and base 32 number encoding, fractional bits, 60-70% data savings) with an encoder implementation. Use to output polylines or paths, move the pen without drawing, or compress coordinate streams.
- [circles-arcs-and-curves](circles-arcs-and-curves/SKILL.md): HP-GL/2 curved shapes: CI circle, AA and AR arcs by center and sweep, AT and RT arcs through three points (degenerate cases), BZ and BR cubic Bezier curves, chord angle smoothness (default 5 degrees, 72 chords per circle), and isotropic scaling needs. Use to draw circles, arcs or Bezier curves, or to convert such curves to HP-GL/2.

## Source docs

Verbatim copies, for details not covered above:

- [ch20-the-vector-group/00-overview.md](references/ch20-the-vector-group-00-overview.md)
