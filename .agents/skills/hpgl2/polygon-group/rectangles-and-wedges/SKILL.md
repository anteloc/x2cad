---
name: rectangles-and-wedges
description: 'HP-GL/2 rectangles and wedges: EA and ER edge rectangles, RA and RR fill rectangles (absolute or relative opposite corner), EW and WG edge or fill wedges (radius sign sets the zero reference, start and sweep angle, 360 degree sweep for a filled circle), automatic pen down and polygon buffer side effects. Use to draw boxes, bars, pie slices or filled circles.'
---

# Rectangles and Wedges: EA, ER, RA, RR, EW, WG

Draw axis-aligned rectangles and pie-chart wedges, outlined (`E*`) or filled (`RA`, `RR`, `WG`). Each command defines the shape itself, stores it in the polygon buffer, and draws it. For arbitrary polygons see [polygon-mode](../polygon-mode/SKILL.md).

## Common behavior

- The **current pen location** is one corner of a rectangle (or the center of a wedge). All six commands include an **automatic pen down**; afterwards the original pen location and up/down status are restored. Put a `PU` before them if the pen might already be down (a pen-down makes a dot).
- Each command **clears the polygon buffer** and uses it to define the shape; the result stays there, so `EP;` or `FP;` immediately afterwards re-edges or fills the same shape without repeating coordinates (e.g. `RR1500,1000;EP;`). A rectangle needs five buffer points, a wedge more (see [polygon-mode](../polygon-mode/SKILL.md)).
- They use the current pen, line type and line attributes; fills (`RA`, `RR`, `WG`) also use the current fill type (default solid black; select with `FT`). "Edge" and "fill" versions of a shape differ only in outline vs fill; for a filled and outlined shape send both (`RA...;EA...;`).
- Lines drawn exactly on the effective window border are clipped to half the pen width.

## Rectangles

| Command | Syntax | Parameters |
|---|---|---|
| `EA` Edge Rectangle Absolute | `EA X,Y[;]` | opposite corner, absolute, current units, -2^30 to 2^30 - 1 |
| `ER` Edge Rectangle Relative | `ER X,Y[;]` | opposite corner as an increment from the pen |
| `RA` Fill Rectangle Absolute | `RA X,Y[;]` | absolute opposite corner |
| `RR` Fill Rectangle Relative | `RR X,Y[;]` | increment to the opposite corner |

The pen location and the given point may be **any two diagonally opposite corners**. Coordinates are in current units.

```text
IN;SP1;PA10,10;EA2500,1500;                      outline from (10,10) to (2500,1500)
PA0,0;FT3;RR1500,1000;EP;                        hatched 1500 x 1000 rectangle, then outlined
PR2000,0;FT4,100,45;RR1500,1000;                 cross-hatched second rectangle 2000 plu to the right
PA400,400;RA800,1200;                            solid fill (default FT)
PA1200,400;FT;RA1600,1200;EA1600,1200;           solid fill plus outline
```

With scaling `SC0,150,0,150,1`: `PA75,105;ER40,25;` equals `PA75,105;EA115,130;`.

## Wedges

A wedge is a section of a circle, commonly for pie charts. The pen location is the **center**; you give a radius, a start angle and a sweep angle.

| Command | Syntax | Parameters |
|---|---|---|
| `EW` Edge Wedge | `EW radius,start angle,sweep angle[,chord angle][;]` | radius: current units, -2^30 to 2^30 - 1; start angle: clamped real -32768 to 32767 (modulo 360); sweep angle: clamped real ±360°; chord angle 0.5° to 180°, default 5° |
| `WG` Fill Wedge | `WG radius,start angle,sweep angle[,chord angle][;]` | same |

- **Radius sign** sets the zero-degree reference: a positive radius puts it on the positive-X side, a **negative radius** on the opposite (left) side. `EW-1000,90,180` draws on the left-reference system.
- **Start angle**: degrees from the zero reference, positive in the +X toward +Y direction; values above 360 use the remainder.
- **Sweep angle**: positive from +X toward +Y, negative the other way (scaling can change which direction that is on the page); a sweep above 360° is treated as 360°. A **360° sweep draws a complete circle**, so `WG400,0,360;` is a filled circle.
- Chord angle: see [circles-arcs-and-curves](../../vector-group/circles-arcs-and-curves/SKILL.md) (default 5°; smaller is smoother).
- **Always use isotropic scaling** (`SC...,1`) with wedges, otherwise they stretch into elliptical wedges.

```text
PA2500,3500;EW600,90,60;                       outline: radius 600, start 90°, sweep 60°
SC-3000,3000,-2000,2000,1;PA0,0;FT3,75,45;WG-1000,90,180;EW-1000,90,180;    hatch, then edge
FT4,60,45;WG-1000,330,120;                     cross-hatched wedge
PA3500,2500;WG400,0,360;                       filled circle
```

Fill types: `FT1` solid, `FT3,spacing,angle` hatching (parallel lines), `FT4,spacing,angle` cross-hatching, `FT;` back to the default solid; details in [fill-and-transparency](../../line-and-fill-attributes/fill-and-transparency/SKILL.md).

## Source docs

Verbatim copies, for details not covered above:

- [ch21-the-polygon-group/02-drawing-rectangles.md](references/ch21-the-polygon-group-02-drawing-rectangles.md)
- [ch21-the-polygon-group/03-drawing-wedges.md](references/ch21-the-polygon-group-03-drawing-wedges.md)
- [ch21-the-polygon-group/05-ea-edge-rectangle-absolute.md](references/ch21-the-polygon-group-05-ea-edge-rectangle-absolute.md)
- [ch21-the-polygon-group/07-er-edge-rectangle-relative.md](references/ch21-the-polygon-group-07-er-edge-rectangle-relative.md)
- [ch21-the-polygon-group/08-ew-edge-wedge.md](references/ch21-the-polygon-group-08-ew-edge-wedge.md)
- [ch21-the-polygon-group/11-ra-fill-rectangle-absolute.md](references/ch21-the-polygon-group-11-ra-fill-rectangle-absolute.md)
- [ch21-the-polygon-group/12-rr-fill-rectangle-relative.md](references/ch21-the-polygon-group-12-rr-fill-rectangle-relative.md)
- [ch21-the-polygon-group/13-wg-fill-wedge.md](references/ch21-the-polygon-group-13-wg-fill-wedge.md)
