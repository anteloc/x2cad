# Rectangles and Wedges: EA, ER, RA, RR, EW, WG

These commands define a shape, store it in the polygon buffer and draw it in one step. "Edge" commands outline it and fill commands paint it.

| Shape | Outline | Fill | Syntax |
|---|---|---|---|
| rectangle, opposite corner absolute | `EA` | `RA` | `EA X,Y` |
| rectangle, opposite corner relative to the pen | `ER` | `RR` | `ER dX,dY` |
| wedge (pie slice) centered on the pen | `EW` | `WG` | `EW radius,start,sweep[,chord]` |

## Shared behavior

- The pen is one rectangle corner, or the wedge's center. The point you give can be **any** diagonally opposite corner.
- All six lower the pen **automatically**, then restore the pen location and up/down state. Send `PU` first if the pen may be down, or a dot appears.
- Each one **clears the polygon buffer** and leaves its shape there. `EP;` or `FP;` right after re-uses that shape without new coordinates: `RR1500,1000;EP;` fills and outlines.
- These commands cannot run inside polygon mode.
- Outlines use the current pen, line type and line attributes. Fills also use the current `FT` fill type (default solid). For fill and outline together, send both: `RA x,y;EA x,y;`.
- Coordinates are in current units, from −2^30 to 2^30 − 1. With scaling on, `PA75,105;ER40,25;` equals `PA75,105;EA115,130;`.
- An edge on the effective window's border prints at half width.

## Wedges

- **Radius** is in current units. Its **sign moves the 0° reference**: positive puts 0° on the +X side, and negative on the opposite side. The figure is in `references/docs/ch21-the-polygon-group-08-ew-edge-wedge.md`.
- **Start angle** is a clamped real, taken modulo 360. **Sweep** is ±360°, positive from +X toward +Y (scaling can flip which way that is).
- A **360° sweep is a full circle**, so `WG r,0,360` is the way to get a **filled circle**.
- Chord angle is 0.5° to 180°, default 5°. Smaller values give smoother arcs but store more buffer points.
- **Use isotropic scaling** (`SC ...,1`) with wedges, or they stretch into elliptical wedges.
- If the polygon buffer overflows, the printer edges what the buffer holds.

## Examples in the manual

- `references/docs/ch21-the-polygon-group-02-drawing-rectangles.md` builds hatched, cross-hatched and solid rectangles with `FT3`, `FT4`, `RR`, `RA` and `EP`.
- `references/docs/ch21-the-polygon-group-03-drawing-wedges.md` builds a pie chart with hatching, edges and a filled circle.
- Syntax, ranges and full examples for each command: `references/docs/ch21-the-polygon-group-05-ea-edge-rectangle-absolute.md`, `references/docs/ch21-the-polygon-group-07-er-edge-rectangle-relative.md`, `references/docs/ch21-the-polygon-group-11-ra-fill-rectangle-absolute.md`, `references/docs/ch21-the-polygon-group-12-rr-fill-rectangle-relative.md`, `references/docs/ch21-the-polygon-group-08-ew-edge-wedge.md` and `references/docs/ch21-the-polygon-group-13-wg-fill-wedge.md`.

Hatch spacing and angle (`FT3,spacing,angle`), cross-hatch (`FT4`) and shading belong to the fill attributes. In LOST mode, `EA ER EW RA RR WG` are ignored.

## Source docs

- `references/docs/ch21-the-polygon-group-02-drawing-rectangles.md`
- `references/docs/ch21-the-polygon-group-03-drawing-wedges.md`
- `references/docs/ch21-the-polygon-group-05-ea-edge-rectangle-absolute.md`
- `references/docs/ch21-the-polygon-group-07-er-edge-rectangle-relative.md`
- `references/docs/ch21-the-polygon-group-11-ra-fill-rectangle-absolute.md`
- `references/docs/ch21-the-polygon-group-12-rr-fill-rectangle-relative.md`
- `references/docs/ch21-the-polygon-group-08-ew-edge-wedge.md`
- `references/docs/ch21-the-polygon-group-13-wg-fill-wedge.md`
