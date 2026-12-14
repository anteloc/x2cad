---
name: pens-lines-and-symbols
description: 'HP-GL/2 pens and stroke attributes: SP select pen (required before anything prints), WU and PW pen width in mm or relative, LA line ends/joins/miter limit (butt, square, triangular, round; mitered, beveled, none), LT line types 1-8 fixed and -1 to -8 adaptive with their dash percentages, pattern length and mode, LT99, UL user-defined line types, and SM symbol mode. Use to control line width, dashes, caps and joins, or mark points with symbols.'
---

# Pens, Line Width, Line Types, Line Attributes and Symbols

Select the logical pen, set its width, choose dash patterns (`LT`, `UL`), shape line ends and joins (`LA`), and plot symbols at points (`SM`). Use it to control how every stroked line looks. Fills, anchor corners and transparency are in [fill-and-transparency](../fill-and-transparency/SKILL.md).

## Pens: `SP`

```text
SP pen number[;]      or      SP[;]
```

`pen number`: integer 0 or 1; default **no pen**. The printer does not draw unless a pen is selected, so every sequence starts with `SP1` (examples: `IN;SP1;`).

- `SP` with no parameters cancels pen selection (same as `SP0`); later plotting commands are not drawn.
- `0` selects the **white** pen; to see it on a non-white background turn transparency off (`TR0;`). `1` selects black; numbers above 1 are read as 1.
- Without `TR`, white is always transparent. Pen width is changed with `PW` without a new `SP`. `IN` sets two pens: black (1) and white (0).

## Pen width: `WU` and `PW`

```text
WU type[;]      or      WU[;]          type 0 = metric (mm, default), 1 = relative
PW width[,pen][;]      or      PW[;]
```

| Parameter | Format | Range | Default |
|---|---|---|---|
| `WU` type | clamped integer | 0 or 1 | 0 (metric) |
| `PW` width | clamped real | -32768 to 32767 | 0.35 mm (metric) / 0.1% of the P1-P2 diagonal (relative) |
| `PW` pen | integer | 0 or 1 | both pens when omitted; other pen numbers make the command ignored |

- `WU` **defaults all pen widths** (to 0.35 mm for type 0, 0.1% of the P1-P2 diagonal for type 1), so **send `WU` before `PW`**. A `WU` type other than 0/1 is ignored. `WU` and `PW` are **not** reset by `DF` (but `IN` sets metric and 0.35 mm).
- Width 0 gives the thinnest line (1 dot wide). Metric widths are scaled by the ratio of the picture frame to the HP-GL/2 plot size (a plot twice the frame size: `WU;PW.3;` gives 0.15 mm; with different X/Y ratios the smaller one is used; below the thinnest available width the thinnest is used).
- If the pen is down while you change width, the new width applies from the next line.
- `PW` does not set label stroke width (except stroke weight 9999 on Stick/Arc fonts); labels use the `AD`/`SD` stroke weight.

## Line ends, joins, miter: `LA`

```text
LA kind,value[,kind,value[,kind,value]][;]      or      LA[;]
```

| Attribute | Kind | Values | Default |
|---|---|---|---|
| Line ends | 1 | 1 butt, 2 square, 3 triangular, 4 round | 1 butt |
| Line joins | 2 | 1 mitered, 2 mitered/beveled, 3 triangular, 4 round, 5 beveled, 6 no join | 1 mitered |
| Miter limit | 3 | 1 to 32,767 (values below 1 become 1) | 5 |

`LA` with no parameters = `LA1,1,2,1,3,5`. Pairs may be omitted (current values stay). Notes:

- Lines **0.35 mm or thinner always have butt ends and no join**, whatever `LA` says; use `LA` for lines thicker than 0.35 mm. **Labels are always drawn with rounded ends and joins.**
- If a series of lines starts and ends at the same point, they join per the current join and miter limit. `LA2,6;` (no join) just overlaps the two lines' ends.
- **Miter limit** = maximum ratio of miter length (diagonal through the join) to line width; above it the miter point is clipped (equivalent to a bevel). The default 5 only clips at very narrow angles.
- Ends of dashes in a dashed line also use the current line ends.
- Stays until another `LA`, initialization or default. Example: `PW2;LA1,3;PD3500,2500,4000,2000;` (2 mm, triangular ends), `LA2,2,3,20;` (mitered/beveled joins, limit 20).

## Line types: `LT`

```text
LT line type[,pattern length[,mode]][;]      or      LT[;]      or      LT99[;]
```

| Parameter | Format | Range | Default |
|---|---|---|---|
| line type | clamped integer | -8 to 8 (or 99) | solid line |
| pattern length | clamped real | > 0 (command ignored otherwise) | 4% of the P1-P2 diagonal |
| mode | clamped integer | 0 or 1 (other values invalidate the command) | 0 (relative) |

- `LT;` = solid (saves the previous type, length and residue). `LT99;` **restores** the previous line type (and residue, for fixed types); it is ignored if a non-solid type is in effect or the pen moved from where the previous non-solid line ended. The previous type is forgotten (so `LT99` no longer works) when commands such as `AC LA LT PW RF SP TR UL WU DF IN IP IR IW RO SC` are sent during solid plotting.
- **Mode 0 (relative)**: pattern length is a percentage of the P1-P2 diagonal, so it changes with P1/P2. **Mode 1 (absolute)**: millimeters. If you omit length or mode the last values are kept.
- **Fixed types 1 to 8** use the pattern length as is; the unused part of a pattern (**residue**) carries over into the next line. **Adaptive types -1 to -8** adjust the length so every line contains one or more complete patterns. **Type 0** draws only a dot at each specified point; zero-length lines also draw dots (a dot is a one-plotter-unit vector using the current line end and width).
- Patterns alternate pen down / pen up percentages of the length, the first always pen down. The standard patterns (percentages of one pattern length: down, up, down, ...):

| Fixed | Pattern | Adaptive | Pattern |
|---|---|---|---|
| `LT1` | 0 100 (dot) | `LT-1` | 0 100 0 |
| `LT2` | 50 50 | `LT-2` | 25 50 25 |
| `LT3` | 70 30 | `LT-3` | 35 30 35 |
| `LT4` | 80 10 0 10 | `LT-4` | 40 10 0 10 40 |
| `LT5` | 70 10 10 10 | `LT-5` | 35 10 10 10 35 |
| `LT6` | 50 10 10 10 10 10 | `LT-6` | 25 10 10 10 10 10 25 |
| `LT7` | 70 10 0 10 0 10 | `LT-7` | 35 10 0 10 0 10 35 |
| `LT8` | 50 10 0 10 10 10 0 10 | `LT-8` | 25 10 0 10 10 10 0 10 25 |

- **Do not use adaptive types with circles, arcs, wedges or polygons**: the whole pattern is attempted in every chord (72 per default circle).
- A negative circle radius and line types: `LT0;CI-12;` is a dotted circle starting at 180° (see [circles-arcs-and-curves](../../vector-group/circles-arcs-and-curves/SKILL.md)).
- `LT` applies to lines of `AA AR AT CI EA EP ER EW FP RA RR WG PA PD PE PR RT`, and to hatch lines of fills (a dashed type plus hatching gives dashed parallel lines). Stays until another `LT`, initialization or default.

## User-defined line types: `UL`

```text
UL index[,gap1,...,gap20][;]      or      UL[;]
```

`index`: clamped integer 1 to 8 (absolute value is used, `UL-3` = `UL3`; 0 is invalid); gaps: clamped reals 0 to 32767, **at most 20**. `UL` does not select a type: use `LT`.

- Gaps alternate pen down / pen up, starting with pen down (odd gaps down, even gaps up). They are converted to percentages of the `LT` pattern length. A zero odd gap produces a **dot** when adjacent even gaps are non-zero. The sum must be > 0.
- `UL index` alone restores that line type's default pattern; `UL` alone restores all 8. Redefining a fixed type redefines the matching adaptive type too.
- Errors (command ignored): gaps sum to 0, a negative gap, index 0 or |index| above 8.
- Example: `UL8,0,15,0,15,0,15,40,15;LT8,10;` (dot, space, dot, space, dot, space, 40% line, space; pattern length 10% of the P1-P2 distance).

## Symbol mode: `SM`

```text
SM character[;]      or      SM[;]
```

Draws a symbol (a character, decimal codes 33-58, 60-126, 161 and 254; **not** the semicolon, code 59) centered at each point of subsequent `PA`, `PD`, `PE`, `PR`, `PU` commands, **in addition** to their normal function. Use for scattergrams, marking points, multi-line graphs.

- `SM;` (or a non-printing character) cancels symbol mode. It includes an automatic pen down; afterwards pen position and dash residue are restored. The symbol is drawn in the font selected when the vectors are drawn; `SI`/`SR` size, `SL` slant and `DI`/`DR` direction apply ([text-direction-and-size](../../character-group/text-direction-and-size/SKILL.md)).
- Only `PA PD PE PR PU` coordinates get symbols (a `CI` or `EA` draws a symbol only at its starting `PA` point). Stays until another `SM`, initialization or default.
- Example: `SM*;PA200,1000;PD200,1230,400,1560;` (line graph with `*`), `SM3;PA700,500,900,450;` (pen up: scattergram), `SM;` to leave.

## Source docs

Verbatim copies, for details not covered above:

- [ch22-the-line-and-fill-attributes-group/01-using-line-attributes-and-types.md](references/ch22-the-line-and-fill-attributes-group-01-using-line-attributes-and-types.md)
- [ch22-the-line-and-fill-attributes-group/03-selecting-a-pen-and-changing-line-width.md](references/ch22-the-line-and-fill-attributes-group-03-selecting-a-pen-and-changing-line-width.md)
- [ch22-the-line-and-fill-attributes-group/06-la-line-attributes.md](references/ch22-the-line-and-fill-attributes-group-06-la-line-attributes.md)
- [ch22-the-line-and-fill-attributes-group/07-lt-line-type.md](references/ch22-the-line-and-fill-attributes-group-07-lt-line-type.md)
- [ch22-the-line-and-fill-attributes-group/08-pw-pen-width.md](references/ch22-the-line-and-fill-attributes-group-08-pw-pen-width.md)
- [ch22-the-line-and-fill-attributes-group/10-sm-symbol-mode.md](references/ch22-the-line-and-fill-attributes-group-10-sm-symbol-mode.md)
- [ch22-the-line-and-fill-attributes-group/11-sp-select-pen.md](references/ch22-the-line-and-fill-attributes-group-11-sp-select-pen.md)
- [ch22-the-line-and-fill-attributes-group/14-ul-user-defined-line-type.md](references/ch22-the-line-and-fill-attributes-group-14-ul-user-defined-line-type.md)
- [ch22-the-line-and-fill-attributes-group/15-wu-pen-width-unit-selection.md](references/ch22-the-line-and-fill-attributes-group-15-wu-pen-width-unit-selection.md)
