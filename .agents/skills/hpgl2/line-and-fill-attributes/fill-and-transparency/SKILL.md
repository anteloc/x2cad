---
name: fill-and-transparency
description: 'HP-GL/2 fills and transparency: FT fill types (1/2 solid, 3 hatching, 4 cross-hatch, 10 shading levels, 11 raster, 21 PCL cross-hatch 1-6, 22 PCL user pattern) with spacing and angle, AC anchor corner, RF raster fill definition, SV screened vectors, TR transparency mode (white pen needs TR0). Use to fill polygons, rectangles and wedges with solid, hatched or patterned fills.'
---

# Fills, Anchor Corner, Raster Fills, Screened Vectors and Transparency

Choose how filled shapes look: `FT` (solid, shading, hatching, cross-hatching, raster and PCL patterns), `AC` (where the pattern starts), `RF` (your own raster patterns), `SV` (screening applied to vectors) and `TR` (transparency of white). Use it with the fill commands `RA`, `RR`, `WG`, `FP` and the character fill `CF`. Pens, line types and ends are in [pens-lines-and-symbols](../pens-lines-and-symbols/SKILL.md).

## How fills work

- `FT` affects `RA`, `RR`, `WG`, `FP` and `CF` ([fonts](../../character-group/fonts/SKILL.md)). Supported: solid, parallel lines (hatching), HP-GL/2 cross-hatch, raster fill (shading is a special raster fill), PCL cross-hatch and PCL user-defined fills (created in PCL, e.g. `<Esc>*c#W`).
- HP-GL/2 **hatching and cross-hatching are drawn as lines** with the current pen width, line type and line attributes (a dashed line type gives dashed hatch lines). Their end points use the current line cap and **lines are not clipped to the polygon** boundary.
- Every fill has an **anchor corner** (default: lower-left of the PCL Picture Frame, relative to the current coordinate system); the pattern replicates from it in +X and +Y, and a figure shows the part of the pattern that lies over it. `AC` changes the anchor to align or contrast adjacent figures.

## `FT`: Fill Type

```text
FT fill type[,option1[,option2]][;]      or      FT[;]
```

| Parameter | Format | Range | Default |
|---|---|---|---|
| fill type | clamped integer | 1-4, 10, 11, 21, 22 | 1 |
| option1, option2 | clamped real | type dependent | type dependent |

`FT` with no parameters defaults all `FT` parameters and selects solid (= `FT1`). If you give a type but omit an option, the previous value for that type (or its default) is used.

| Type | Description | option1 | option2 |
|---|---|---|---|
| 1 and 2 | solid black | ignored | ignored |
| 3 | hatching (parallel lines) | line spacing | line angle |
| 4 | cross-hatch | line spacing | line angle |
| 10 | shading | shading level (0 to 100 percent) | ignored |
| 11 | HP-GL/2 user-defined raster fill | raster fill index (from `RF`) | ignored |
| 21 | PCL cross-hatch patterns | pattern type 1 to 6 | ignored |
| 22 | PCL user-defined pattern | pattern ID | ignored |

- **Spacing (types 3, 4)**: distance between lines in **current units measured along the X axis**; must be positive (0 means 1% of the P1-P2 diagonal, which is also the default). If given in user-units (`SC` in effect) it changes with P1/P2; in plotter units it is unaffected by scaling or P1/P2 changes; turning scaling off freezes the plotter-unit equivalent of the user-unit value; a percentage-of-diagonal spacing keeps the percentage.
- **Angle (types 3, 4)**: degrees, positive from the +X axis toward +Y, referenced to the plotter-unit X axis (0 and 180 are horizontal, 90 and 270 vertical). For cross-hatch the first lines are at the angle and the second set at angle + 90°.
- **Shading (type 10)**: the level selects one of eight patterns: 1-2%, 3-10%, 11-20%, 21-35%, 36-55%, 56-80%, 81-99%, 100% (solid).
- **Type 11** needs an `RF` definition; without one the printer uses solid fill.
- **Type 21 patterns**: 1 horizontal lines, 2 vertical lines, 3 diagonal rising right (/), 4 diagonal falling right (\\), 5 square grid, 6 diagonal cross-hatch.
- **Type 22** selects a pattern defined with `<Esc>*c#W` (see Chapter 13 of the manual).

```text
IN;SP1;PA2000,2000;
FT;RR2500,300;ER2500,300;            solid black, then outline
PR0,300;FT3,80,30;RR2500,300;        parallel lines 80 plu apart at 30°
PR0,300;FT10,36;RR2500,300;ER2500,300;   36% shading with outline
```

## `AC`: Anchor Corner

```text
AC X,Y[;]      or      AC[;]
```

`X,Y`: current units, -2^30 to 2^30 - 1, no default. Guarantees a corner of the selected fill pattern is at that coordinate, aligned both ways; the coordinate is the starting point for **any** fill pattern. No parameters = `AC0,0` (lower-left of the picture frame, relative to the current coordinate system). Example: `PA3000,1500;AC3000,1500;FT3,400,45;RR1000,1000;` anchors the pattern in the rectangle's own lower-left corner.

## `RF`: Raster Fill Definition

```text
RF index,width,height,pen number[,...pen number][;]      or      RF index[;]      or      RF[;]
```

| Parameter | Range | Default |
|---|---|---|
| index | 1 to 8 | 1 (solid) |
| width, height | 1 to 255 (pixels) | none |
| pen number | 0 (white) or >0 (black); integer | none |

- Defines a rectangular pattern for area fill and for screened vectors. It does **not** select it: use `FT11,index` (e.g. `FT11,3`). Eight patterns can exist at once.
- `RF index` alone resets that pattern to solid; `RF` alone resets all to solid.
- A pixel is one dot at the current printer resolution. Pen numbers give pixels **left to right, top to bottom**; there should be `width x height` of them (an 8 x 16 pattern needs 128); missing pixels are white. Patterns print in rows parallel to the plotter-unit X axis.

```text
RF2,8,4,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0;
FT11,2;PA3500,2500;RR4000,800;EP;
```

## `SV`: Screened Vectors

```text
SV [screen_type[,option1[,option2]]][;]      or      SV[;]
```

Applies area fill ("screening") to **vectors**: lines, hatch lines (fill types 3 and 4), arcs, circles, edges of polygons, rectangles, wedges, and PCL user-defined patterns. It does **not** affect solid fill types, stroked characters or character edges.

| screen_type | Meaning | option1 | option2 |
|---|---|---|---|
| 0 (default, also no parameters) | no screening (solid) | | |
| 1 | shaded fill | shading percent 0-100 (e.g. `SV1,15`) | ignored |
| 2 | HP-GL/2 user-defined raster fill (`RF`) | pattern index | 0 = pen 1; 1 = current pen (applied to the 1 pixels) |
| 21 | predefined PCL cross-hatch | 1 to 6 | ignored |
| 22 | PCL user-defined pattern | pattern ID | ignored |

Omitted options reuse earlier values for that type, or defaults if none since power-on, `IN`, `DF` or `<Esc>E`. All screening patterns use the current anchor corner. With one or more extra parameters the extras are ignored.

## `TR`: Transparency Mode

```text
TR [n][;]      n = 0 or 1; default 1 (on)
```

- **On (1, default)**: white pixels of the source image do not affect the destination; whatever is already on the page shows through. **Off (0)**: all source pixels are written and obscure what is underneath. So a **white pen (`SP0`) is only visible with `TR0;`**.
- No parameter = `TR1`. Defaulted by `<Esc>E`, `IN` and `DF`. See the PCL source transparency discussion in Chapter 13 of the manual.

## Source docs

Verbatim copies, for details not covered above:

- [ch22-the-line-and-fill-attributes-group/02-using-fill-types.md](references/ch22-the-line-and-fill-attributes-group-02-using-fill-types.md)
- [ch22-the-line-and-fill-attributes-group/04-ac-anchor-corner.md](references/ch22-the-line-and-fill-attributes-group-04-ac-anchor-corner.md)
- [ch22-the-line-and-fill-attributes-group/05-ft-fill-type.md](references/ch22-the-line-and-fill-attributes-group-05-ft-fill-type.md)
- [ch22-the-line-and-fill-attributes-group/09-rf-raster-fill-definition.md](references/ch22-the-line-and-fill-attributes-group-09-rf-raster-fill-definition.md)
- [ch22-the-line-and-fill-attributes-group/12-sv-screened-vectors.md](references/ch22-the-line-and-fill-attributes-group-12-sv-screened-vectors.md)
- [ch22-the-line-and-fill-attributes-group/13-tr-transparency-mode.md](references/ch22-the-line-and-fill-attributes-group-13-tr-transparency-mode.md)
