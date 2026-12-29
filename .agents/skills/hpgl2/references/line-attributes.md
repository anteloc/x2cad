# Pens, Line Width, Line Types, Ends and Joins, Symbols

These commands control how every stroked line looks. The group overview is `references/docs/ch22-the-line-and-fill-attributes-group-00-overview.md`. The task pages are `references/docs/ch22-the-line-and-fill-attributes-group-01-using-line-attributes-and-types.md` and `references/docs/ch22-the-line-and-fill-attributes-group-03-selecting-a-pen-and-changing-line-width.md`.

## Pens: `SP`

- `SP1` selects black and `SP0` selects white. Numbers above 1 count as 1. The default is **no pen**, and nothing draws without one.
- `SP;` cancels the selection.
- White only shows over other ink with transparency off (`TR0`). Without `TR`, white is always transparent.
- `IN` defines two pens (1 black, 0 white). Change width with `PW`, not with a new `SP`.
- See `references/docs/ch22-the-line-and-fill-attributes-group-11-sp-select-pen.md`.

## Width: `WU` then `PW`

- `WU0` sets metric widths in mm (default). `WU1` sets relative widths, as % of the P1–P2 diagonal.
- **`WU` resets all pen widths** (to 0.35 mm, or to 0.1% of the diagonal), so send it **before** `PW`. `DF` resets neither of them, and `IN` sets metric and 0.35 mm.
- `PW width[,pen]`: with no pen number it sets both pens. A pen number other than 0 or 1 makes it ignored. Width 0 is the thinnest line, 1 dot wide.
- Metric widths scale with the picture frame / plot size ratio: `WU;PW.3;` on a plot twice the frame size gives 0.15 mm.
- `PW` does **not** set label stroke width. Labels use the font's stroke weight, except 9999 on Stick/Arc fonts.
- Pages: `references/docs/ch22-the-line-and-fill-attributes-group-15-wu-pen-width-unit-selection.md` and `references/docs/ch22-the-line-and-fill-attributes-group-08-pw-pen-width.md`.

## Ends, joins, miter: `LA`

`LA kind,value[,kind,value...]` takes these pairs:

- **1 = ends:** 1 butt, 2 square, 3 triangular, 4 round.
- **2 = joins:** 1 mitered, 2 mitered/beveled, 3 triangular, 4 round, 5 beveled, 6 none.
- **3 = miter limit:** default 5, values below 1 become 1.

`LA;` equals `LA1,1,2,1,3,5`.

- **Lines 0.35 mm or thinner always get butt ends and no join.** `LA` only matters for thicker lines.
- **Labels always have round ends and joins.**
- Dash ends use the current line ends.
- Details and examples: `references/docs/ch22-the-line-and-fill-attributes-group-06-la-line-attributes.md`.

## Dashes: `LT` and `UL`

- `LT type[,length[,mode]]` takes type −8 to 8. `LT;` is solid and `LT0` draws dots only at the given points.
- Pattern length defaults to 4% of the P1–P2 diagonal in **mode 0 (relative)**. **Mode 1** is millimeters. A length of 0 or less, or a bad mode, voids the command.
- **Fixed** types (1 to 8) carry the unfinished pattern (the "residue") into the next line. **Adaptive** types (−1 to −8) stretch so each line holds whole patterns. **Never use adaptive types** with circles, arcs, wedges or polygons, because each chord gets the full pattern.
- `LT99` goes back to the previous non-solid type after an `LT;`, but only if the pen has not moved. Many commands (Table 22-12) make it forget.
- Line types also dash fill hatch lines.
- The dash percentages for each type are in the "Transcription of Figure 22-17" note in `references/docs/ch22-the-line-and-fill-attributes-group-07-lt-line-type.md`.
- `UL index,gap1,...` redefines types 1 to 8 with up to 20 gaps. Gaps alternate down and up, starting down, as percentages of the `LT` length. A zero odd gap makes a dot.
- `UL` does not select the type, so follow it with `LT`. `UL n;` restores one type and `UL;` restores all. Redefining a fixed type also redefines its adaptive twin. The gaps must sum to more than 0.
- See `references/docs/ch22-the-line-and-fill-attributes-group-14-ul-user-defined-line-type.md`.

## Symbols at points: `SM`

- `SM c` draws character `c` centered at every point of later `PA PD PE PR PU`, on top of their normal action. Other commands, such as `CI` or `EA`, get no symbols.
- Use it for scatter plots (pen up) or marked line graphs (pen down).
- The character comes from the current font, size, slant and direction. Code 59 (`;`) cannot be a symbol. `SM;` or a non-printing character ends symbol mode.
- See `references/docs/ch22-the-line-and-fill-attributes-group-10-sm-symbol-mode.md`.

## Source docs

- `references/docs/ch22-the-line-and-fill-attributes-group-00-overview.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-01-using-line-attributes-and-types.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-03-selecting-a-pen-and-changing-line-width.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-11-sp-select-pen.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-08-pw-pen-width.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-15-wu-pen-width-unit-selection.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-06-la-line-attributes.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-07-lt-line-type.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-14-ul-user-defined-line-type.md`
- `references/docs/ch22-the-line-and-fill-attributes-group-10-sm-symbol-mode.md`
