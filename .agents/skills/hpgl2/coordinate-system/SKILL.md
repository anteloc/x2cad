---
name: coordinate-system
description: 'HP-GL/2 coordinate system, units and pen model: default origin and +Y direction versus PCL, plotter units (40 per mm, 1016 per inch) versus user-units, the effective window (hard clip, soft clip, logical page, picture frame), pen up/down status and current pen location, commands with an automatic pen down (CI EA ER EW FP RA RR WG LB SM), scaling overview, and absolute versus relative plotting (PA PR). Use before computing coordinates, converting units or choosing absolute or relative output, or when lines are missing or clipped.'
---

# HP-GL/2 Coordinate System, Units and the Pen

How HP-GL/2 positions things: the Cartesian grid and its origin, how it relates to PCL's, plotter units versus user-units, the effective window that limits what prints, the imaginary pen (up/down, location), scaling in outline, and absolute versus relative moves. Use it before computing coordinates or choosing units. The commands themselves are in [vector-group](../vector-group/SKILL.md) and [configuration-and-status](../configuration-and-status/SKILL.md); syntax is in the [root skill](../SKILL.md).

## Coordinate system

- Both PCL and HP-GL/2 use Cartesian coordinates; the **default HP-GL/2 system differs from PCL's**: in HP-GL/2 **+Y is up** and the origin is at the **lower left** of the PCL Picture Frame; in PCL **+Y is down** and the origin is at the upper left. X increases in the same direction in both.
- A point is always a complete **X,Y pair** (X first). The origin is (0,0); positive X is to the right, positive Y above the origin.
- `IP` or `IR` move the origin / scaling points; `SC` then defines practically any unit system. The HP-GL/2 system can be set up to match PCL's (see "Adapting the HP-GL/2 Coordinate System to Match the PCL System" in [scaling-and-windowing](../configuration-and-status/scaling-and-windowing/SKILL.md)).
- Orientation interplay with PCL and `RO` is in [pcl-integration](../pcl-integration/SKILL.md).

## Units of measure

| Unit | Definition |
|---|---|
| **plotter unit** (plu) | 0.025 mm (≈ 0.00098 in); the default |
| conversions | 40 plu = 1 mm; 1016 plu = 1 in; 3.39 plu = 1 dot at 300 dpi |
| **user-unit** | any size you define along X and Y with `SC` (e.g. 31 units for days, 12 for months) |

The printer converts both to dot positions before printing. Another source states that 400 plotter units equal 1 centimeter, which is the same 40 per mm.

## The effective window (what can print)

An image appears only inside the intersection of four boundaries, the **effective window**:

1. **Hard-clip limits**: physical limits of the printer (the PCL printable area).
2. **Soft-clip window**: set with `IW` (Input Window).
3. **PCL logical page**.
4. **PCL Picture Frame**.

Graphics falling outside are clipped. A line drawn exactly on the window border is clipped to half its width. Only the part of the pen inside the effective window is printed; the pen is centered on the line between start and end, half the pen width on each side.

## The pen: status and location

The "pen" is the HP-GL/2 cursor, also called the **current active position (CAP)**. Commands such as `PU`, `PD` and phrases like "current pen position" apply to this imaginary pen.

- **Status**: up or down. `PU x,y` moves without drawing; `PD x,y` lowers the pen and draws from the current location to the first coordinate.
- After a reset (`<Esc>E`), the first entry into HP-GL/2 mode has **no pen selected and the pen up**: nothing prints until `SP` selects a pen. A good habit: on entry select a pen and pen-up move to the start.
- Once down, the pen stays down for later commands until `PU` or `IN`; a pen stays selected until the next `SP`. Track the state to avoid stray lines.
- Each `PU`/`PD` updates the status. Commands with an **automatic pen down** restore the previous state afterwards:

| Command | Group |
|---|---|
| `CI` | Vector |
| `EA`, `EP`, `ER`, `EW`, `FP`, `RA`, `RR`, `WG` | Polygon |
| `LB` | Character |
| `SM` | Line and Fill Attributes |

- Every pen-down produces a **dot at the current location**. If the pen is already down when a command with an automatic pen down runs, that extra dot can mar the output: put a `PU` before such commands. If part of an image is missing, check you sent `PD` before the affected commands.
- **Pen location**: most commands update the CAP when done; the command description says whether it is updated or restored. `DF` does **not** reset the pen location; `IN` moves it to the lower-left corner of the PCL Picture Frame. Always specify the starting pen location of each drawing.

## Scaling (overview)

Scaling lets you use your own units instead of plotter units. It starts with the **scaling points P1 and P2**: opposite corners of a rectangle, defaulting to the lower-left and upper-right corners of the picture frame, movable with `IP`/`IR`. `SC` says how many units the rectangle spans in X and in Y. Moving P1/P2 with `IP`/`IR` enlarges or reduces the image to the new rectangle. Scaling does **not** change font size. Details: [scaling-and-windowing](../configuration-and-status/scaling-and-windowing/SKILL.md). An alternative for imported plots (resizing the picture frame, which keeps aspect ratio including fonts) is in [pcl-integration](../pcl-integration/SKILL.md).

## Absolute and relative movement

- **Absolute** (default): X,Y name fixed points relative to the origin; coordinates in `PU`/`PD` are absolute plotter units unless `PR` establishes relative mode. `PA` sets absolute mode.
- **Relative**: X,Y are increments from the current pen location (`PR`, and commands with "Relative" in the name, e.g. `ER`; `PE` is the one relative-capable command without it). Example: from (0,0) the absolute points (3,8), (5,4), (8,1) are relative moves (3,8), (5,-7), (-3,3).
- Units are user-units or plotter units depending on whether `SC` is in effect.
- Relative increments are added to the current location; the printer converts to absolute and updates the CAP. Relative data is usually smaller, so it can transmit faster when I/O limits speed.

Example: `ER` draws a box with the pen location as one corner and the relative coordinates as the opposite corner, so a 4 x 8 box needs no corner arithmetic.

## Source docs

Verbatim copies, for details not covered above:

- [ch17-an-introduction-to-hp-gl-2-vector-graphics/04-the-hp-gl-2-coordinate-system.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-04-the-hp-gl-2-coordinate-system.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/06-the-vector-graphics-limits.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-06-the-vector-graphics-limits.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/07-hp-gl-2-units-of-measure.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-07-hp-gl-2-units-of-measure.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/08-pen-status-and-location.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-08-pen-status-and-location.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/09-scaling.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-09-scaling.md)
- [ch17-an-introduction-to-hp-gl-2-vector-graphics/10-absolute-and-relative-pen-movement.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-10-absolute-and-relative-pen-movement.md)
