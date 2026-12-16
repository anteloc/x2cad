---
name: scaling-and-windowing
description: 'HP-GL/2 scaling, scaling points P1/P2, soft-clip windows and rotation: SC (anisotropic, isotropic with left/bottom, point-factor types), IP (plotter units) and IR (percent of picture frame), IW input window, RO rotate 0/90/180/270, plus recipes for enlarging or reducing, equal-size pictures, mirror images, and matching the PCL coordinate system. Use when mapping drawing coordinates (such as SVG user units) to the page, clipping to a region, or rotating or mirroring output.'
---

# Scaling, P1/P2, Windowing and Rotation

How to define your own units (`SC`), where the scaling points sit (`IP`, `IR`), how to restrict drawing to a window (`IW`), and how to rotate the coordinate system (`RO`); plus recipes for enlarging/reducing, equal-size pictures, mirror images, and matching the PCL coordinate system. Use it whenever you map drawing coordinates (for example SVG user units) onto the page. Basic coordinate and unit concepts are in [coordinate-system](../../coordinate-system/SKILL.md); defaults in [initialization-and-defaults](../initialization-and-defaults/SKILL.md).

## Concepts

- **P1 and P2** are the *scaling points*: opposite corners of a rectangle given in plotter units, absolute with respect to the PCL Picture Frame. They take on the user-unit values you give `SC`. They may be moved anywhere in or even outside the picture frame. Defaults: P1 lower-left, P2 upper-right corner of the picture frame.
- Scaling maps the `SC` ranges onto the current P1 and P2. **P1/P2 are not a graphics limit**: the user-unit system extends over the whole picture frame, and you may print beyond P1/P2 as long as you are inside the effective window. Points off the frame or page are allowed; only the part inside the effective window prints (e.g. a small arc of a 5-foot-radius circle).
- `SC` does not move P1/P2, only changes their coordinate values. Moving P1/P2 later **changes the size of a user-unit**.
- Three scaling types: **anisotropic** (X and Y units may differ), **isotropic** (same size on both axes), **point-factor** (fixed ratio of plotter units to user-units).
- While scaling is on, only parameters documented as "current units" are user-units; plotter-unit-only parameters stay in plotter units.

## `SC`: Scale

```text
SC XMIN,XMAX,YMIN,YMAX[,type[,left,bottom]][;]    types 0 and 1
SC XMIN,XFACTOR,YMIN,YFACTOR,type[;]              type 2 (point factor)
SC[;]                                             scaling off (plotter units)
```

| Parameter | Format | Range | Default |
|---|---|---|---|
| XMIN, XMAX, YMIN, YMAX | real | -2^30 to 2^30 - 1 | no default |
| type | clamped integer | 0, 1, 2 | 0 |
| left, bottom | clamped real | 0 to 100% | 50% |
| XFACTOR, YFACTOR | real | -2^30 to 2^30 - 1 | no default |

- **Type 0 (anisotropic)**: `XMIN,YMIN` map to P1 and `XMAX,YMAX` map to P2 (`SC0,15,0,10` gives P1 = (0,0), P2 = (15,10)); note these are ranges, unlike `IP`'s coordinate pairs. Circles may print as ellipses; `left`/`bottom` ignored. `XMIN` must differ from `XMAX` and `YMIN` from `YMAX`. If both min values exceed their max values the drawing is mirrored/reversed/upside down depending on P1/P2.
- **Type 1 (isotropic)**: square units; the printer adjusts the area to the **largest isotropic area** inside P1/P2. `left` and `bottom` give the percentage of unused space on the left / below (both must be given together, only one is applied: `left` for extra horizontal space, `bottom` for extra vertical). Default 50%,50% centers the area.
- **Type 2 (point factor)**: `XMIN,YMIN` are the user coordinates of P1; `XFACTOR`/`YFACTOR` are plotter units per user-unit. Examples: `SC0,40,0,40,2` = millimeters (40 plu per mm); `SC0,1.016,0,1.016,2` = thousandths of an inch (1016 plu per inch).
- No parameters turn scaling off. An `SC` stays in effect until another `SC`, initialization or `DF`.

Error conditions:

| Condition | Printer response |
|---|---|
| no parameters | scaling off |
| more than 7 parameters | executes the first 7 |
| types 0/1 with 6 parameters or fewer than 4 | ignores command |
| type 2 with more or fewer than 5 parameters | ignores command |
| XMIN = XMAX, YMIN = YMAX, or number out of range | ignores command |
| XFACTOR = 0 or YFACTOR = 0 | ignores command |

## `IP`: Input P1 and P2

```text
IP XP1,YP1[,XP2,YP2][;]      or      IP[;]
```

Parameters are **integers**, -2^30 to 2^30 - 1, in **plotter units**.

- No parameters: P1/P2 back to defaults (lower-left / upper-right of the picture frame), adjusted for any current axis rotation.
- With P1 only, **P2 tracks P1** (keeps the same X,Y distances), possibly landing outside the effective window; use it to place several equal-sized drawings.
- Neither coordinate of P1 may equal the corresponding coordinate of P2; if equal, P2's coordinate is incremented by 1 plotter unit.
- The plotter-unit position is maintained when the orientation later changes; an `IP` without parameters after `RO` reflects the rotation.
- Stays in effect until another `IP` or `IR`, or initialization. Commands affected by P1/P2: `IW`, `RO`, `SC`, `FT`, `LT`, `PW`, `WU`, `DR`, `LB`, `SR`.

## `IR`: Input Relative P1 and P2

```text
IR XP1,YP1[,XP2,YP2][;]      or      IR[;]
```

Clamped reals, **percent of the PCL Picture Frame**, range 0 to 100% (values below 0 or above 100 place points outside the frame), default `0,0,100,100`. Because P1/P2 keep their relative position, the scaled area is **page size-independent**. `IR25,25,75,75` makes an area half as wide and high, centered. `IR-50,0,200,100` extends beyond the frame (only the part in the effective window prints). Same tracking and equal-coordinate rules as `IP`. The percentages are converted to plotter units; orientation changes maintain the plotter-unit position.

## `IW`: Input Window

```text
IW XLL,YLL,XUR,YUR[;]      or      IW[;]
```

Soft-clip limits; subsequent drawing is restricted to the window. Parameters are **current units** (user-units with scaling on, otherwise plotter units), -2^30 to 2^30 - 1; default = the PCL Picture Frame window. No parameters reset the window to the picture frame.

- Corners are opposite diagonal corners (usually lower-left and upper-right).
- With scaling on, later `IP`/`IR` move the window with P1/P2 (same user coordinates); a later **`SC` binds the window to its plotter-unit equivalent**, after which `IP`/`IR` no longer change it.
- A window may extend past the frame, but the printer cannot draw beyond the effective window; a window entirely outside the frame draws nothing. Remains until another `IW` or initialization/default.
- The window is the soft-clip limit of the four-boundary effective window; line segments may start/end inside or outside it, and are clipped to it.

## `RO`: Rotate Coordinate System

```text
RO angle[;]      or      RO[;]
```

`angle` is a clamped integer: 0, 90, 180 or 270 (default 0); relative to the default HP-GL/2 orientation, which matches PCL's current orientation. A positive angle goes from the +X axis toward the +Y axis; negative angles are not allowed. No parameter equals `RO0`.

- The pen's physical location does not change; its X,Y values are updated for the new orientation.
- **P1 and P2 rotate with the system** but keep their X,Y values, so they can end up outside the frame: follow `RO90`/`RO270` with `IP` or `IR`.
- A defined soft-clip window rotates too (anything pushed outside the picture frame is clipped); `IP` does not touch the window: use `IW;` to set it back to the frame. `RO` also rotates the contents of the **polygon buffer**.
- Stays until another `RO` or initialization.

## Recipes

**Enlarge or reduce a scaled plot**: change P1/P2 to a larger/smaller rectangle with the same aspect ratio (3000 x 2000 plu = 3:2; keep 3:2). Only drawings using `SC` change size this way; for plots made without `SC` use picture frame scaling ([pcl-integration](../../pcl-integration/SKILL.md)).

```text
IN;IP0,0,2000,2000;SC0,10,0,10;SP1;PA5,5;CI3;      circle in a 2000-plu square
IP2500,500,3500,1500;PA5,5;CI3;                    same circle, smaller square
```

**Equal-sized pictures on one page**: because P2 tracks P1, move only P1 and redraw:

```text
IN;IP500,500,5450,7500;SC0,10,0,15;SP1;
PA0,0;PD10,0,10,15,0,15,0,0;PU;
IP5550,500;PA0,0;PD10,0,10,15,0,15,0,0;PU;         second copy, same user coordinates
```

**Mirror image**: change the relative positions of P1 and P2 (or the `SC` ranges), e.g. `IP1500,3600,3000,5100;SC-15,15,-10,10;` then `IP3000,3600,1500,5100;` (flip left), `IP1500,5100,3000,3600;` (flip down), `IP3000,5100,1500,3600;` (both). Labels can be mirrored with `DI`, `DR`, `SR` or `SI`.

**Match the PCL coordinate system** (origin top-left, +Y down, one unit = one 300-dpi dot), portrait letter page with top margin 0:

```text
<Esc>E<Esc>&l2A<Esc>&l0O<Esc>&l0E
<Esc>*p0x0Y<Esc>*c5760x7920Y<Esc>*c0T      frame = logical page, anchor at (0,0)
<Esc>%1B
IN;SP1;
SC0,3.3867,0,-3.3867,2                     1 user-unit = 1/300 in (1016/300 = 3.3867 plu); negative Y factor flips Y
IR0,100,0,100                              P1 (0,0) at the top of the picture frame
PU0,0;PU300,300;PD600,600;                 same numbers work in PCL and HP-GL/2
<Esc>%1A ...
```

Notes: `IN` or `DF` revert to the HP-GL/2 default system; changing the top margin or text length misaligns the two systems because the example relies on the default top margin and text length.

## Source docs

Verbatim copies, for details not covered above:

- [ch19-the-configuration-and-status-group/02-the-scaling-points-p1-and-p2.md](references/ch19-the-configuration-and-status-group-02-the-scaling-points-p1-and-p2.md)
- [ch19-the-configuration-and-status-group/03-using-the-scale-command.md](references/ch19-the-configuration-and-status-group-03-using-the-scale-command.md)
- [ch19-the-configuration-and-status-group/04-using-scaling-effectively.md](references/ch19-the-configuration-and-status-group-04-using-scaling-effectively.md)
- [ch19-the-configuration-and-status-group/05-windowing-setting-up-soft-clip-limits.md](references/ch19-the-configuration-and-status-group-05-windowing-setting-up-soft-clip-limits.md)
- [ch19-the-configuration-and-status-group/09-ip-input-p1-and-p2.md](references/ch19-the-configuration-and-status-group-09-ip-input-p1-and-p2.md)
- [ch19-the-configuration-and-status-group/10-ir-input-relative-p1-and-p2.md](references/ch19-the-configuration-and-status-group-10-ir-input-relative-p1-and-p2.md)
- [ch19-the-configuration-and-status-group/11-iw-input-window.md](references/ch19-the-configuration-and-status-group-11-iw-input-window.md)
- [ch19-the-configuration-and-status-group/13-ro-rotate-coordinate-system.md](references/ch19-the-configuration-and-status-group-13-ro-rotate-coordinate-system.md)
- [ch19-the-configuration-and-status-group/15-sc-scale.md](references/ch19-the-configuration-and-status-group-15-sc-scale.md)
