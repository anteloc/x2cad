# Fonts for Labels: SD, AD, SS, SA, FI, FN, SB, CF

Labels default to the **Stick font**, which needs no font commands. Anything else is a two-step job: **designate** a font (`SD` standard, `AD` alternate), then **select** it (`SS`, `SA`). The concepts are in `references/docs/ch23-the-character-group-05-using-fonts.md` and `references/docs/ch23-the-character-group-06-designating-and-selecting-fonts.md`.

## Font kinds

| Kind of font | Can it be scaled, rotated and slanted? |
|---|---|
| Scalable (outline) | yes, exactly |
| Stick (fixed-spaced) and Arc (proportional) | yes. They are drawn as vectors on a 32 × 32 grid |
| Bitmap | only when `SB1` allows them, and then with limits (below) |

## `SD` / `AD`: describe the font

`SD kind,value[,kind,value...]` uses the same kinds as `AD`. `SD;`/`AD;` (and `DF`) restore Stick.

| Kind | Meaning | Default |
|---|---|---|
| 1 | symbol set (PCL number) | 277, Roman-8 |
| 2 | spacing: 0 fixed, 1 proportional | 0 |
| 3 | pitch (chars per inch). Only fixed fonts use it | 9 |
| 4 | height in points. Proportional fonts use it | 11.5 |
| 5 | posture: 0 upright, 1 italic, 2 alternate italic | 0 |
| 6 | stroke weight, −7 to 7 (0 medium, 3 bold). **9999 (Stick/Arc): use the pen width** | 0 |
| 7 | typeface number | 48, Stick |

- **Omit pitch for proportional fonts.** The printer picks the closest available font, in the priority order of the kinds: symbol set first, typeface last. This is the same as PCL font selection.
- Stick exists only in ASCII, Roman-8 and Roman Extension.
- `SD`/`AD` keep the font's own aspect ratio. Stretched characters need `SI`/`SR`.
- The manual's example is `SD1,21,2,1,4,25,5,0,6,3,7,4148;SS;` (25-pt Univers Bold, ASCII, proportional).
- Value tables for every kind are in `references/docs/ch23-the-character-group-21-sd-standard-font-definition.md`. The alternate version is `references/docs/ch23-the-character-group-07-ad-alternate-font-definition.md`.

## Selecting: `SS`, `SA`, Shift In/Out

- `SS` selects the standard font (the default), and `SA` the alternate. Labels start in the standard font unless `SA` is active.
- Inside label text, **Shift Out (14) switches to the alternate and Shift In (15) back**. That is cheaper than `SA`/`SS` mid-text. Outside a label, SO/SI are ignored.
- Pages: `references/docs/ch23-the-character-group-25-ss-select-standard-font.md` and `references/docs/ch23-the-character-group-19-sa-select-alternate-font.md`.

## `FI` / `FN`: a PCL font by ID

- `FI id` sets the standard font and `FN id` the alternate (`id` 0–32767). The font must be accessible **and already have a font ID assigned in PCL mode** (`<Esc>*c#D`).
- For scalable fonts, send `SD` with the size before `FI`, or `AD` with the size together with `FN`.
- **They change `SB` implicitly.** Picking a bitmap font while `SB0` is active switches to `SB1`.
- They are Dual Context Extensions.
- Full PCL-to-HP-GL/2 examples: `references/docs/ch23-the-character-group-15-fi-select-primary-font.md` and `references/docs/ch23-the-character-group-16-fn-select-secondary-font.md`.

## `SB`: allow bitmap fonts?

`SB0` (default) allows scalable fonts only, and `SB1` allows bitmaps too. Under `SB1` **every** font gets bitmap limits: directions only at 0/90/180/270°, approximate `SI`/`SR` sizes, no `SL` slant and no `CF` edging. See `references/docs/ch23-the-character-group-20-sb-scalable-or-bitmap-fonts.md`.

## `CF`: fill and edge characters

`CF mode[,edge pen]` applies to scalable fonts. Bitmap and Stick characters cannot be edged.

| Mode | Fill | Edge |
|---|---|---|
| 0 (default) | solid, current pen | edge pen, or the current pen |
| 1 | none (filled with the edge pen if it cannot be edged) | edge pen, or the current pen |
| 2 | current `FT` fill | none |
| 3 | current `FT` fill | edge pen, or the current pen |

- An edge pen of 0 means no edging. `CF;` equals `CF0,0`: solid fill, no edge.
- Edge width cannot be set: it grows with the point size.
- Hatch fills use the `PW` width and can poke out up to half a pen width. A thin `PW` with a black edge covers that.
- Fill patterns do not turn with `DI`/`DR`.
- See `references/docs/ch23-the-character-group-08-cf-character-fill-mode.md`.

## Source docs

- `references/docs/ch23-the-character-group-05-using-fonts.md`
- `references/docs/ch23-the-character-group-06-designating-and-selecting-fonts.md`
- `references/docs/ch23-the-character-group-21-sd-standard-font-definition.md`
- `references/docs/ch23-the-character-group-07-ad-alternate-font-definition.md`
- `references/docs/ch23-the-character-group-25-ss-select-standard-font.md`
- `references/docs/ch23-the-character-group-19-sa-select-alternate-font.md`
- `references/docs/ch23-the-character-group-15-fi-select-primary-font.md`
- `references/docs/ch23-the-character-group-16-fn-select-secondary-font.md`
- `references/docs/ch23-the-character-group-20-sb-scalable-or-bitmap-fonts.md`
- `references/docs/ch23-the-character-group-08-cf-character-fill-mode.md`
