---
name: polygon-mode
description: 'HP-GL/2 polygon mode and the polygon buffer: PM0 PM1 PM2 to define polygons, subpolygons and holes with drawing commands, allowed commands, CI inside polygon mode, EP edge polygon, FP fill polygon with even/odd or non-zero winding, buffer capacity (8 bytes per point) and point counting. Use to draw or fill arbitrary closed paths and shapes with holes.'
---

# Polygon Mode: PM, EP, FP and the Polygon Buffer

Define arbitrary polygons (and holes) with ordinary drawing commands, then edge (`EP`) and/or fill (`FP`) them. Use it for any closed shape that is not a rectangle or wedge: block letters, outlines with holes, filled paths. Rectangle and wedge commands are in [rectangles-and-wedges](../rectangles-and-wedges/SKILL.md).

## The polygon buffer

- Temporary storage for the polygon you want to print; it persists until replaced by another polygon or cleared by initialization (`IN`, `DF`), a PCL picture frame / anchor / page change ([pcl-integration](../../pcl-integration/SKILL.md)), or `PM0`.
- `EA ER EW RA RR WG` use it automatically (no polygon mode allowed first). `EP`/`FP` read it **without changing or clearing it**.
- Capacity: each point uses **8 bytes**; the printer holds at least **512 points** (4 KB), and each extra 4 KB of free user memory adds 512 points. Space used = points x 8.
- Counting points: the starting location and each later point define a polygon, and the start is counted again as the end, so a **rectangle has 5 points**. A circle or arc has **chords + 1** points: a full circle at 5° is 360/5 + 1 = **73**, a 45° arc at 3° is 45/3 + 1 = 16; if the chord angle does not divide evenly, round the chord count up before adding one (45/2 = 22.5 rounds up to 23, so 24 points). Smaller chord angles store more points.

## `PM`: Polygon Mode

```text
PM [polygon definition][;]      0, 1 or 2; default 0
```

| Value | Effect |
|---|---|
| `PM0` or `PM` | clears the buffer and **enters** polygon mode |
| `PM1` | **closes** the current polygon/subpolygon and stays in polygon mode; the next point starts a new subpolygon |
| `PM2` | closes the current polygon/subpolygon and **exits** polygon mode |

- The pen location **before** `PM0` is the first vertex of the polygon (e.g. `PA0,1750;PM0` starts at (0,1750)); each later coordinate pair is another vertex. Pen-up and pen-down points are both stored.
- **Allowed inside polygon mode:** `DF`, `IN` (both exit polygon mode and clear the buffer), `AA AR AT BR BZ CI PA PD PE PR PU RT`, and `PM1`/`PM2`. Other graphics commands must wait until you exit.
- Close polygons yourself (last point equals the first). If you do not, `PM1`/`PM2` add a closing point.
- After `PM1`, the move to the first point of the next subpolygon is always made pen-up and is not a fill boundary; the line joining subpolygons is never drawn.
- `<Esc>E` in polygon mode exits it, clears the buffer, leaves HP-GL/2 and ejects the page (a way to recover from a job that left the printer in polygon mode; not recommended otherwise).
- **Circles in polygon mode**: `CI` is a complete subpolygon. The printer closes the open polygon before the circle (adding a point back at the subpolygon's start, which can change the pen location and the circle's placement) and starts a new subpolygon from the next coordinates.

### Polygons, subpolygons and holes

One polygon (letter C): move the pen to the start, `PM0`, define the shape, `PM2`. Subpolygons (letter D = outline + hole): `PM0`, outer shape, `PM1`, inner shape, `PM2`.

```text
PA2000,2000;
PM0;PD3000,2000,3000,3000,2000,3000,2000,2000;      first polygon (a rectangle)
PM1;PD2080,2160,2480,2160,2480,2340,2080,2340,2080,2160;   subpolygon 2
PM1;PD2080,2660,2480,2660,2480,2840,2080,2840,2080,2660;   subpolygon 3
PM1;PD2920,2340,2920,2660,2720,2660;AA2720,2500,180;PD2920,2340;   subpolygon 4 with an arc
PM2;FP;EP;                                          exit, fill (even/odd), then edge
```

Example with a circle: `PA2000,10;PM0;PD10,2000,10,10,2000,10;PM1;PU610,610;CI500;PM2;EP;`.

## `EP`: Edge Polygon

```text
EP[;]
```

Outlines the polygon in the buffer (including those from `EA ER EW RA RR WG`) with the current pen, line type and attributes. It **only draws between points defined with the pen down**. The original pen location and state are restored afterwards.

## `FP`: Fill Polygon

```text
FP [fill method][;]            0 or 1, default 0
```

Fills the buffer's polygon using the current pen, fill type, line type and attributes (line type/attributes only if the fill type is not raster). It fills between **all** points, pen up or down. Includes an automatic pen down; pen location and state are restored.

| Method | Rule |
|---|---|
| `FP0` / `FP` (default) | **even/odd**: a point is inside if a line from it to outside the polygon crosses the edges an odd number of times |
| `FP1` | **non-zero winding**: from the point draw a ray; +1 for each crossing segment going left-to-right or bottom-to-top, -1 for right-to-left or top-to-bottom; filled if the sum is non-zero |

Example: two nested circles (`PM0;CI1000,60;PA1500,1500;CI500;PM2;`) with `LT4;FT3,50,45;FP;` fill alternate areas starting with the outside area.

To fill and outline, send `FP;` then `EP;` (or the reverse); the buffer is not consumed. Fill attributes: [fill-and-transparency](../../line-and-fill-attributes/fill-and-transparency/SKILL.md).

## Source docs

Verbatim copies, for details not covered above:

- [ch21-the-polygon-group/01-using-the-polygon-buffer.md](references/ch21-the-polygon-group-01-using-the-polygon-buffer.md)
- [ch21-the-polygon-group/04-drawing-polygons.md](references/ch21-the-polygon-group-04-drawing-polygons.md)
- [ch21-the-polygon-group/06-ep-edge-polygon.md](references/ch21-the-polygon-group-06-ep-edge-polygon.md)
- [ch21-the-polygon-group/09-fp-fill-polygon.md](references/ch21-the-polygon-group-09-fp-fill-polygon.md)
- [ch21-the-polygon-group/10-pm-polygon-mode-command.md](references/ch21-the-polygon-group-10-pm-polygon-mode-command.md)
