---
name: text-direction-and-size
description: 'HP-GL/2 label direction, text path, size and slant: DI absolute and DR relative direction (run/rise), DV text path right/down/left/up and line feed direction, SI absolute size in cm and SR relative size as a percentage of P1/P2, negative values for mirroring, SL slant as a tangent, bitmap font limits. Use to rotate, size, mirror or slant text, or to set vertical text.'
---

# Label Direction, Text Path, Size and Slant: DI, DR, DV, SI, SR, SL

Control how labels are oriented and scaled: slope (`DI` absolute, `DR` relative to P1/P2), text path (`DV`), character size (`SI` in centimeters, `SR` as a percentage of the P1-P2 distance) and slant (`SL`). Positioning and printing are in [labels-and-text-placement](../labels-and-text-placement/SKILL.md); fonts in [fonts](../fonts/SKILL.md).

## Direction: `DI` and `DR`

```text
DI run,rise[;]      or      DI[;]        absolute (independent of P1/P2); default DI1,0
DR run,rise[;]      or      DR[;]        relative to P1/P2; default DR1,0
```

| | `DI` | `DR` |
|---|---|---|
| run (cos θ) | clamped real, -32768 to 32767, default 1 | clamped real, default 1% of P2X-P1X |
| rise (sin θ) | clamped real, default 0 | clamped real, default 0 |
| meaning | direction vector in plain units | run = percent of (P2X-P1X), rise = percent of (P2Y-P1Y): actual run = run/100 x (P2X-P1X), actual rise = rise/100 x (P2Y-P1Y) |

- Both **update the Carriage Return point** to the current location. `DI` ignores later changes to P1/P2; `DR` follows them (the baseline slope stretches with the P1/P2 rectangle, staying parallel to the P1-P2 diagonal for equal run and rise). If the P1/P2 rectangle is square they are identical.
- No parameters: horizontal (`DI1,0` / `DR1,0`). At least one parameter must be non-zero; only the **ratio** matters. `DI1,0` horizontal, `DI0,1` vertical, `DI1,1` (or `DI.7,.7`) 45°. With θ: `run = cos θ`, `rise = sin θ`, `tan θ = rise/run`; e.g. 30° is `DI.866,.5`; a measured run 8.5 and rise 4.9 is `DI8.5,4.9`. Signs choose the quadrant. For `DR`, `DR1,1` is the P1-to-P2 diagonal.
- Labels start at the pen and run **parallel** to the direction line, not necessarily on it.
- With a vertical text path (`DV1`) the label appears to slant the opposite way for the same run/rise although each character base lies on the same slope.
- **Bitmap fonts** (`SB1`) are always printed orthogonally (0°, 90°, 180°, 270°): the label is drawn along the nearest perpendicular, and exact bisections round down (45° becomes 0°). Scalable fonts follow the exact direction.
- `DI` stays until another `DI` or `DR` or initialization; `DR` likewise.
- Example: `PA3500,2500;DT*;DI1,1;LBDIRECTION<CR>*;` then other signs for the other quadrants; `DR0,1;LB __1990#;DR1,1;...`.

## Text path: `DV`

```text
DV path[,line][;]      or      DV[;]        path 0 to 3 (default 0), line 0 or 1 (default 0)
```

Sets the direction the current location moves after each character and the direction of line feeds, relative to the label direction from `DI`/`DR`. Not affected by P1/P2.

| path | Direction | |
|---|---|---|
| 0 | 0°, right | each character to the right of the previous (horizontal) |
| 1 | -90°, down | each character below the previous (vertical, "stacked") |
| 2 | -180°, left | each character to the left |
| 3 | -270°, up | each character above |

| line | Line feed direction |
|---|---|
| 0 | normal: -90° to the text path |
| 1 | reverse: +90° to the text path |

`DV` updates the Carriage Return point; no parameters = `DV0,0`. Use it to stack characters in a column. Example: `PA2000,3000;DV1;DT@;LBABC<CR><LF>@LBDEF<LF>@` stacks vertical labels; `DV0;` returns to horizontal. Specific `LO` values allow concatenation of successive labels (see [labels-and-text-placement](../labels-and-text-placement/SKILL.md)).

## Size: `SI` and `SR`

```text
SI width,height[;]      or      SI[;]        absolute, centimeters
SR width,height[;]      or      SR[;]        relative, percent of P1/P2 distance
```

| | `SI` | `SR` |
|---|---|---|
| width | clamped real, -32768 to 32767; default from the current pitch/height of `AD`/`SD` | clamped real; default **0.75% of (P2X-P1X)** |
| height (cap height) | clamped real; default likewise | clamped real; default **1.5% of (P2Y-P1Y)** |

- `SI`: nominal character width and **cap height in centimeters**, independent of P1/P2 and page size. No parameters: size from the `SD`/`AD` definitions. Stays until another `SI`, an `SR`, or initialization.
- `SR`: `actual width = width/100 x (P2X-P1X)`, `actual height = height/100 x (P2Y-P1Y)`. Example: P1 (-6956,-4388), P2 (6956,4388), `SR2,3.5` gives 278.24 x 307.16 plu (0.695 x 0.768 cm); with P1 (100,100), P2 (5000,5000) the same command gives 98 x 171.5 plu. Characters change size when P1/P2 change, and the apparent stroke weight changes proportionally. A square P1/P2 area with equal parameters gives square characters. Stays until another `SR`, an `SI`, or initialization.
- Changing size also changes the CP cell and proportionally the line width of Stick fonts. A Shift In/Out font change reverts the size to that of `SD`/`AD`.
- **Negative width mirrors** right-to-left; **negative height mirrors** top-to-bottom. For `SR`, swapping P1/P2 positions also mirrors (P1 right of P2: mirrored left-right; P1 above P2: top-bottom); two inversions cancel. Letters are normally narrower than tall: unusual aspect ratios look odd.
- With **`SB1`** (bitmap fonts allowed) `SI`/`SR` are only approximate: the closest bitmap size is used (by height for proportional, width for fixed-spaced fonts) and mirroring with negative values is not available.
- Example: `SI1,1.5;LBPrint#;` (1 x 1.5 cm); `SI-.6,.9;` mirrors horizontally.

## Slant: `SL`

```text
SL tangent of angle[;]      or      SL[;]        clamped real, -32768 to 32767; default 0
```

Slants characters by the angle θ from vertical, given as **tan θ**; the base of each character stays on the baseline. `SL;` = `SL0` (upright). Positive slants forward: `SL.36` is about 20° forward, `SL-.36` about 20° backward. It has **no effect when `SB1` is active** (bitmap fonts) and does not alter the CP cell. The slant follows `DI`/`DR` (the baseline) but not P1/P2. Many languages compute tangents in radians. Stays until another `SL`, initialization or default.

## Source docs

Verbatim copies, for details not covered above:

- [ch23-the-character-group/10-di-absolute-direction.md](references/ch23-the-character-group-10-di-absolute-direction.md)
- [ch23-the-character-group/11-dr-relative-direction.md](references/ch23-the-character-group-11-dr-relative-direction.md)
- [ch23-the-character-group/13-dv-define-variable-text-path.md](references/ch23-the-character-group-13-dv-define-variable-text-path.md)
- [ch23-the-character-group/22-si-absolute-character-size.md](references/ch23-the-character-group-22-si-absolute-character-size.md)
- [ch23-the-character-group/23-sl-character-slant.md](references/ch23-the-character-group-23-sl-character-slant.md)
- [ch23-the-character-group/24-sr-relative-character-size.md](references/ch23-the-character-group-24-sr-relative-character-size.md)
