# Scaling, P1/P2, Windowing and Rotation

Use this to map drawing coordinates (for example SVG user units) onto the page, to clip, or to rotate. The concept pages are `references/docs/ch17-an-introduction-to-hp-gl-2-vector-graphics-09-scaling.md`, `references/docs/ch19-the-configuration-and-status-group-02-the-scaling-points-p1-and-p2.md` and `references/docs/ch19-the-configuration-and-status-group-03-using-the-scale-command.md`.

## The model

- **P1 and P2** are two opposite corners in plotter units, relative to the PCL Picture Frame. By default they are its lower-left and upper-right corners. `IP` sets them in plotter units, and `IR` as percentages of the frame.
- `SC` gives P1 and P2 user-unit values. It never moves them. **Moving P1/P2 after `SC` changes the size of a user-unit.** That is the intended way to enlarge, reduce or mirror a scaled drawing.
- P1/P2 are **not a clip limit**. You may draw beyond them, and only the effective window clips.
- With scaling on, only parameters documented as "current units" become user-units. Plotter-unit-only parameters stay in plotter units.
- These commands depend on P1/P2: `IW RO SC FT LT PW WU DR LB SR`.

## `SC` forms

| Form | Syntax | Use |
|---|---|---|
| 0 anisotropic (default) | `SC xmin,xmax,ymin,ymax` | X and Y units may differ, so circles can become ellipses |
| 1 isotropic | `SC xmin,xmax,ymin,ymax,1[,left,bottom]` | square units in the largest area that fits inside P1/P2. `left`/`bottom` (0–100%, default 50) place the unused space. Give both, though only one applies |
| 2 point factor | `SC xmin,xfactor,ymin,yfactor,2` | P1 gets user coordinate (xmin,ymin), with *factor* plotter units per user-unit |
| off | `SC;` | back to plotter units |

- `SC0,40,0,40,2` gives millimeters and `SC0,1.016,0,1.016,2` gives thousandths of an inch.
- The forms with types 0 and 1 take **ranges** (`xmin,xmax`), not point pairs like `IP`. Swapped min and max mirror the drawing.
- `SC` is **silently ignored** when xmin = xmax or ymin = ymax, a factor is 0, a number is out of range, or the parameter count is wrong: types 0/1 need 4, 5 or 7 parameters and type 2 needs exactly 5. More than 7 runs the first 7. See Table 19-23 in `references/docs/ch19-the-configuration-and-status-group-15-sc-scale.md`.

## `IP` and `IR`

- `IP x1,y1[,x2,y2]` takes integer plotter units. `IR x1,y1[,x2,y2]` takes percentages of the frame (0–100, beyond is allowed). With no parameters, both restore the default corners.
- Given **P1 only, P2 tracks it** at the same distance. Use this to repeat equal-sized drawings: move P1 and redraw with the same user coordinates.
- Equal coordinates of P1 and P2 are bumped by 1 plotter unit.
- `IR` keeps the scaled area **page size-independent**, while `IP` does not.
- Syntax pages: `references/docs/ch19-the-configuration-and-status-group-09-ip-input-p1-and-p2.md` and `references/docs/ch19-the-configuration-and-status-group-10-ir-input-relative-p1-and-p2.md`.

## `IW` soft clip

`IW xll,yll,xur,yur` is in current units, and `IW;` resets to the frame. A window entirely outside the frame draws nothing.

**Pitfall:** with scaling on, later `IP`/`IR` move the window along with the user coordinates. A later **`SC` binds it to plotter units**, and after that `IP`/`IR` no longer change it. The Table 19-15 example in `references/docs/ch19-the-configuration-and-status-group-11-iw-input-window.md` clips a label and a line. Background: `references/docs/ch19-the-configuration-and-status-group-05-windowing-setting-up-soft-clip-limits.md`.

## `RO` rotation

- `RO 0|90|180|270`, positive from +X toward +Y (scaling can change that direction). Negative angles are not allowed.
- The pen stays physically still. P1/P2 rotate but keep their values, so **follow `RO90`/`RO270` with `IP;` or `IR;`**.
- A defined window rotates too and is clipped to the frame. `IP` leaves the window alone, so send `IW;` to reset it.
- `RO` also rotates the polygon buffer.
- See `references/docs/ch19-the-configuration-and-status-group-13-ro-rotate-coordinate-system.md`.

## Recipes

`references/docs/ch19-the-configuration-and-status-group-04-using-scaling-effectively.md` has complete sequences for these:

- **Enlarge or reduce** (scaled drawings only): give P1/P2 a larger or smaller rectangle with the same aspect ratio. For plots made without `SC`, use picture frame scaling instead.
- **Equal-size pictures:** `IP` with P1 only, then redraw.
- **Mirror images:** swap P1/P2 corners, for example `IP3000,3600,1500,5100`.
- **Match the PCL system** (Table 19-5): origin at the top left, +Y down, one unit per 300-dpi dot. It uses `SC0,3.3867,0,-3.3867,2` with the frame set to the logical page. It relies on the default top margin and text length.

## Source docs

- `references/docs/ch17-an-introduction-to-hp-gl-2-vector-graphics-09-scaling.md`
- `references/docs/ch19-the-configuration-and-status-group-02-the-scaling-points-p1-and-p2.md`
- `references/docs/ch19-the-configuration-and-status-group-03-using-the-scale-command.md`
- `references/docs/ch19-the-configuration-and-status-group-04-using-scaling-effectively.md`
- `references/docs/ch19-the-configuration-and-status-group-05-windowing-setting-up-soft-clip-limits.md`
- `references/docs/ch19-the-configuration-and-status-group-09-ip-input-p1-and-p2.md`
- `references/docs/ch19-the-configuration-and-status-group-10-ir-input-relative-p1-and-p2.md`
- `references/docs/ch19-the-configuration-and-status-group-11-iw-input-window.md`
- `references/docs/ch19-the-configuration-and-status-group-13-ro-rotate-coordinate-system.md`
- `references/docs/ch19-the-configuration-and-status-group-15-sc-scale.md`
