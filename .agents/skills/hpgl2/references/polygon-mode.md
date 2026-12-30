# Polygon Mode: PM, EP, FP and the Polygon Buffer

Use polygon mode for any closed shape that is not a rectangle or wedge: outlines with holes, filled paths, block letters. You define the shape with ordinary drawing commands, then outline it with `EP` and/or fill it with `FP`. The group overview is `references/docs/ch21-the-polygon-group-00-overview.md`.

## The recipe

```text
PU x0,y0;        the pen location before PM0 is the first vertex
PM0;             clear the buffer, enter polygon mode
PD ...;          outer boundary (PA/PR/PD/PU/PE, arcs, Béziers, CI)
PM1;             close it, start a subpolygon (a hole or another part)
PD ...;
PM2;             close it and exit polygon mode
FP;EP;           fill, then outline; the buffer is not consumed
```

- `PM`/`PM0` clears the buffer and enters the mode. `PM1` closes the current (sub)polygon and stays in. `PM2` closes it and exits.
- **Only these are allowed inside:** `AA AR AT BR BZ CI PA PD PE PR PU RT`, `PM1`/`PM2`, plus `IN`/`DF`, which exit and clear the buffer. Send attribute commands (`SP`, `FT`, `LT`...) before `PM0` or after `PM2`.
- Close each shape yourself, with the last point equal to the first. Otherwise `PM1`/`PM2` add a closing point.
- The move to the first point after `PM1` is always pen-up, and the line joining subpolygons is never drawn.
- `CI` inside polygon mode is a complete subpolygon. The printer first closes the open polygon, which can shift the pen and so the circle's position.
- `<Esc>E` in polygon mode exits it, clears the buffer and ejects the page. It can rescue a job that left the printer in polygon mode.

The full rules and the letter "C" and "D" examples are in `references/docs/ch21-the-polygon-group-10-pm-polygon-mode-command.md` and `references/docs/ch21-the-polygon-group-04-drawing-polygons.md`.

## `EP` and `FP`

| | `EP` | `FP [method]` |
|---|---|---|
| Draws | the outline, with the current pen, line type and attributes | the fill, with the current pen and fill type (line type and attributes too, unless the fill is raster) |
| Uses | **only segments stored pen down** | **all** points, pen up or down |
| Pen | location and state restored afterwards | automatic pen down, then restored |

- `FP0` (default) is **even/odd**: a point is inside if a line from it to the outside crosses the edges an odd number of times. With two nested circles it fills alternate areas, starting with the outside one. `FP1` is **non-zero winding**, which counts the edge directions crossed. Both rules are explained under "Filling Polygons" in the drawing-polygons page. The example is in `references/docs/ch21-the-polygon-group-09-fp-fill-polygon.md`.
- `EP` and `FP` also work on shapes left in the buffer by `EA ER EW RA RR WG`.
- Syntax: `references/docs/ch21-the-polygon-group-06-ep-edge-polygon.md`.

## Buffer capacity

- The buffer holds a polygon until another replaces it, or until `IN`, `DF`, `PM0` or a PCL frame, anchor or page change clears it.
- Each point costs 8 bytes. The guaranteed minimum is **512 points** (4 KB), with 512 more points for every extra 4 KB of free user memory.
- Count points this way. A rectangle is **5** (the start counts again as the end). A circle or arc is **chords + 1**: a 5° full circle is 360/5 + 1 = **73**, and a 45° arc at 3° is 16. If the chord angle does not divide evenly, round up first: 45/2 → 23, giving 24.
- Lower chord angles make smoother curves and fill the buffer faster.
- See `references/docs/ch21-the-polygon-group-01-using-the-polygon-buffer.md` and the formula in the drawing-polygons page.

## Source docs

- `references/docs/ch21-the-polygon-group-00-overview.md`
- `references/docs/ch21-the-polygon-group-01-using-the-polygon-buffer.md`
- `references/docs/ch21-the-polygon-group-04-drawing-polygons.md`
- `references/docs/ch21-the-polygon-group-10-pm-polygon-mode-command.md`
- `references/docs/ch21-the-polygon-group-06-ep-edge-polygon.md`
- `references/docs/ch21-the-polygon-group-09-fp-fill-polygon.md`
