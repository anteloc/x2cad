# Fills, Anchor Corner, Raster Fills, Screened Vectors and Transparency

These set how filled areas look: `RA`, `RR`, `WG`, `FP` and character fill (`CF`). The concepts are in `references/docs/ch22-the-line-and-fill-attributes-group-02-using-fill-types.md`.

## `FT`: choose the fill

| `FT` type | Fill | option1 | option2 |
|---|---|---|---|
| 1, 2 (default) | solid | — | — |
| 3 | hatching (parallel lines) | spacing | angle |
| 4 | cross-hatch | spacing | angle (the second set is +90°) |
| 10 | shading | level 0–100 % | — |
| 11 | raster pattern from `RF` | `RF` index | — |
| 21 | PCL cross-hatch | pattern 1–6 | — |
| 22 | PCL user-defined pattern (`<Esc>*c#W`) | pattern ID | — |

- `FT;` means solid and resets every `FT` option. A type with omitted options reuses that type's last values.
- **Spacing** is in current units, measured along X. The default (and the value for 0) is 1% of the P1–P2 diagonal. In user-units it follows P1/P2. Turning scaling off freezes it at its plotter-unit equivalent.
- **Angle** is in degrees from the plotter-unit +X axis toward +Y.
- **Hatch lines are real vectors.** They use the current pen width, line type (dashed types give dashed hatching) and line cap, and they are **not clipped to the polygon**.
- Shading levels fall into 8 bands. The PCL cross-hatch numbers are 1 horizontal, 2 vertical, 3 "/", 4 "\", 5 grid and 6 diagonal grid. Both are given in the "Transcription of Figure" notes in `references/docs/ch22-the-line-and-fill-attributes-group-05-ft-fill-type.md`.
- `FT11` without an `RF` definition falls back to solid.

## `AC`: where patterns start

Every pattern repeats from an anchor corner, by default the frame's lower-left corner in the current coordinate system. Adjacent shapes therefore share one pattern grid. `AC x,y` (current units) moves the anchor, for example to a shape's own corner, to align or contrast neighbors. `AC;` is `AC0,0`. All `SV` screens use it too. See `references/docs/ch22-the-line-and-fill-attributes-group-04-ac-anchor-corner.md`.

## `RF`: your own raster pattern

- `RF index,width,height,pen,...` takes index 1–8 and a size of 1–255 pixels, where one pixel is one printer dot.
- Pens give pixels **left to right, top to bottom**: 0 is white and greater than 0 is black. Missing pixels are white, and rows run parallel to the plotter-unit X axis.
- `RF` only defines a pattern. Select it with `FT11,index` or `SV2,index`. `RF n;` resets one pattern to solid and `RF;` resets all.
- See `references/docs/ch22-the-line-and-fill-attributes-group-09-rf-raster-fill-definition.md`.

## `SV`: screen the vectors

`SV type[,opt1[,opt2]]` fills the *strokes* themselves with a pattern: lines, hatch lines, arcs, circles and shape edges. It does **not** affect solid fill types, stroked characters or character edges.

| `SV` type | Screen | opt1 | opt2 |
|---|---|---|---|
| 0 (default) | none | | |
| 1 | shading | percent | |
| 2 | `RF` pattern | index | 0 = pen 1, 1 = current pen |
| 21 | PCL cross-hatch | 1–6 | |
| 22 | PCL user pattern | ID | |

`SV` and `TR` belong to the Palette Extensions. See `references/docs/ch22-the-line-and-fill-attributes-group-12-sv-screened-vectors.md`.

## `TR`: does white cover?

- `TR1` (default) is transparent: white source pixels leave the page underneath visible. `TR0` writes every pixel, so white covers.
- **The white pen `SP0` and white raster pixels only show with `TR0`.** `IN`, `DF` and `<Esc>E` restore `TR1`.
- See `references/docs/ch22-the-line-and-fill-attributes-group-13-tr-transparency-mode.md`.

The examples in the FT, AC and RF pages show the commands in context, for example `FT10,36;RR2500,300;ER2500,300;`.

## Source docs

- `references/docs/ch22-the-line-and-fill-attributes-group-02-using-fill-types.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-05-ft-fill-type.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-04-ac-anchor-corner.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-09-rf-raster-fill-definition.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-12-sv-screened-vectors.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-13-tr-transparency-mode.md`
