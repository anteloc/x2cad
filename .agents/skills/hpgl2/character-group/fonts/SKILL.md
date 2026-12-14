---
name: fonts
description: 'HP-GL/2 fonts for labels: SD standard and AD alternate font definitions (kinds 1-7: symbol set, spacing, pitch, height, posture, stroke weight, typeface), SS and SA selection and Shift In/Out, FI and FN selecting PCL fonts by ID, SB scalable versus bitmap fonts, CF character fill and edge mode, and the Stick, Arc, scalable and bitmap font types. Use to choose and configure the font for HP-GL/2 text.'
---

# Fonts for Labels: SD, AD, SS, SA, FI, FN, SB, CF

Designate fonts (`SD` standard, `AD` alternate), select them (`SS`, `SA`, or Shift In/Out inside text), pick PCL fonts by ID (`FI`, `FN`), restrict to scalable fonts (`SB`), and control how outline characters are filled and edged (`CF`). Positioning and printing labels are in [labels-and-text-placement](../labels-and-text-placement/SKILL.md); size and slant in [text-direction-and-size](../text-direction-and-size/SKILL.md).

## Font types

| Type | Behavior |
|---|---|
| **Scalable (outline)** | defined by outline points; can be resized (`SI`, `SR`), rotated (`DI`, `DR`) and slanted (`SL`) |
| **Bitmap** | raster dot arrays; cannot use `SI`, `SR`, `SL`; only orthogonal directions; only allowed when `SB1` |
| **Stick and Arc** | drawn as vectors on a dimensionless grid (main body within 32 x 32 units, descenders below); resizable, rotatable, slantable. Stick is fixed-spaced, Arc proportional |

Proportional fonts give each character its own width, so `CP`/`ES`/`SI`/`SR` use space width, escapement, cap height and average width (see the character cell in [labels-and-text-placement](../labels-and-text-placement/SKILL.md)).

## Designating and selecting

- With the **default Stick font** you need neither `SD` nor `AD`. For any other font, **designate** it with `SD` (standard) or `AD` (alternate), then **select** it for labeling with `SS` or `SA`. If Stick is your standard font you only specify the alternate.
- Labeling always starts with the standard font unless `SA` was sent (or the previous label ended in the alternate font).
- Switch inside a string with Shift Out (SO, decimal 14 = `SA`) to alternate and Shift In (SI, decimal 15 = `SS`) back; a Shift In/Out outside a label string is ignored. This is usually more efficient than `SS`/`SA` mid-text.

## `SD` / `AD`: font definitions

```text
SD kind,value[,kind,value...][;]      or      SD[;]
AD kind,value[,kind,value...][;]      or      AD[;]
```

`kind`: clamped integer 1 to 7; `value`: clamped real, kind dependent. No parameters default the font to the Stick definition. Font selection priority is the kind order (symbol set highest, typeface lowest), the same as PCL font selection.

| Kind | Characteristic | Default | Values |
|---|---|---|---|
| 1 | Symbol set | 277 (Roman-8) | PCL symbol set number (the manual's examples use 21 for ASCII); Stick font is available only in ASCII, Roman-8 and Roman Extension |
| 2 | Font spacing | 0 (fixed) | 0 fixed, 1 proportional |
| 3 | Pitch | 9 characters per inch | 0 to 32,767.9999; **omit for proportional fonts** (they ignore it); fixed-spaced fonts size by pitch |
| 4 | Height (point size) | 11.5 | 0 to 32,767.9999; used by proportional fonts (fixed fonts ignore it, ~72 points per inch) |
| 5 | Posture | 0 (upright) | 0 upright, 1 italic, 2 alternate italic |
| 6 | Stroke weight | 0 (medium) | -7 ultra thin, -6 extra thin, -5 thin, -4 extra light, -3 light, -2 demi light, -1 semi light, 0 medium/book/text, 1 semi bold, 2 demi bold, 3 bold, 4 extra bold, 5 black, 6 extra black, 7 ultra black; **9999 (Stick only): use the current pen width** |
| 7 | Typeface | 48 (Stick) | typeface number; the printer must have the font (internal, soft font, cartridge or SIMM). PCL 5 LaserJet printers have at least Univers (4148), CG Times (4101) and Stick (48) |

You cannot create tall skinny or short wide characters with `SD`/`AD`: the aspect ratio is preserved unless `SI`/`SR` override it. Defaults for a plain `SD;` / `AD;` match the Stick font; `DF` resets `SD`/`AD` to Stick (11.5-pt, 9-cpi, upright, medium).

```text
SD1,21,2,1,4,25,5,0,6,3,7,4148;SS;          25-point Univers Bold, ASCII, proportional: no pitch
AD1,21,2,1,4,30,5,1,6,3,7,4101;SA;          30-point CG Times Bold Italic as the alternate font
```

(The `AD` line is built from the kind table to match the manual's 30-point CG Times Bold Italic ASCII description; the `SD` line is the manual's own. The manual's examples write the typeface as 4148 for Univers, 4101 for CG Times, 48 for Stick; one label example uses 52 for Univers.)

## `SS` and `SA`

`SS;` selects the standard font designated by `SD` (equivalent to Shift In, ASCII 15); it is the default and stays in effect until `SA`. `SA;` selects the alternate font designated by `AD` (equivalent to Shift Out, 14); the default alternate is symbol set 277 Roman-8; it stays until `SS`, a Shift In, or initialization/default.

## `FI` and `FN`: use a PCL font by ID

```text
FI font_ID[;]      select as the primary (standard) font
FN font_ID[;]      select as the secondary (alternate) font     font_ID: integer 0 to 32767, no default
```

The font must be accessible (resident, downloaded or cartridge) **and have been assigned a font ID in PCL mode**. For scalable fonts, `FI` must be preceded by an `SD` giving the point size or pitch; `FN` must be accompanied by `AD` with the point size. A proportional font keeps the pitch characteristic unchanged. They do not select the font for printing if the other font (alternate/standard) is currently in use. **`FI` and `FN` implicitly change `SB`** (if `SB0` and the font is a bitmap font, `SB` becomes 1). They belong to the Dual Context Extensions.

```text
<Esc>*c15D<Esc>(s1p18v0s3b4148T<Esc>*c6F        in PCL: ID 15 = 18-pt Univers Bold, temporary font
<Esc>%0B IN;SP1;PA1500,1500;DT#;
SD4,18;FI15;SS;LBLaserJet Printers#;            use it for labels
```

(`FN`: same idea with `AD4,18;FN28;SA;`.)

## `SB`: scalable or bitmap

```text
SB[n][;]       n = 0 scalable (and Stick/Arc) fonts only (default); 1 bitmap fonts allowed
```

Takes effect immediately for both standard and alternate fonts; `DF` defaults it. With `SB1`, **all** fonts obey the bitmap limitations:

| Command | Limitation with bitmap fonts |
|---|---|
| `CF` | bitmapped characters cannot be edged |
| `DI`, `DR` | only orthogonal directions (0°, 90°, 180°, 270°) |
| `SI`, `SR` | sizes are approximate |
| `SL` | ignored |
| `AD`, `SD`, `CP`, `LB` | affected (scalable fonts respond more accurately) |

## `CF`: character fill mode

```text
CF fill mode[,edge pen][;]      or      CF[;]       fill mode 0-3 (default 0); edge pen integer (default 0 = no edging)
```

Controls how **scalable** fonts are filled and edged; bitmap and Stick fonts cannot be edged and can be filled only with raster fill, shading or PCL cross-hatch. Scalable characters can use any `FT` fill ([fill-and-transparency](../../line-and-fill-attributes/fill-and-transparency/SKILL.md)).

| Mode | Result |
|---|---|
| 0 | solid fill with the current pen, edged with the edge pen (or current pen if none given) |
| 1 | edged with the edge pen (or current pen); characters that cannot be edged (bitmap, stick) are filled with the edge pen |
| 2 | filled with the current fill type and selected pen; **not** edged (edge pen ignored) |
| 3 | filled with the current fill type and pen, **and** edged with the edge pen (or current pen) |

Edge pen: `0` no edging; `1` black. The edge width cannot be chosen: it grows in proportion to the point size. `DI`/`DR` do not rotate fill patterns (they stay fixed to the coordinate system). Hatch lines use the `PW` width and may extend up to half the pen width beyond the outline; use a narrow pen for small point sizes so the black edge covers the overshoot. `CF;` = `CF0,0`. Stays until another `CF`, initialization or default.

## Source docs

Verbatim copies, for details not covered above:

- [ch23-the-character-group/05-using-fonts.md](references/ch23-the-character-group-05-using-fonts.md)
- [ch23-the-character-group/06-designating-and-selecting-fonts.md](references/ch23-the-character-group-06-designating-and-selecting-fonts.md)
- [ch23-the-character-group/07-ad-alternate-font-definition.md](references/ch23-the-character-group-07-ad-alternate-font-definition.md)
- [ch23-the-character-group/08-cf-character-fill-mode.md](references/ch23-the-character-group-08-cf-character-fill-mode.md)
- [ch23-the-character-group/15-fi-select-primary-font.md](references/ch23-the-character-group-15-fi-select-primary-font.md)
- [ch23-the-character-group/16-fn-select-secondary-font.md](references/ch23-the-character-group-16-fn-select-secondary-font.md)
- [ch23-the-character-group/19-sa-select-alternate-font.md](references/ch23-the-character-group-19-sa-select-alternate-font.md)
- [ch23-the-character-group/20-sb-scalable-or-bitmap-fonts.md](references/ch23-the-character-group-20-sb-scalable-or-bitmap-fonts.md)
- [ch23-the-character-group/21-sd-standard-font-definition.md](references/ch23-the-character-group-21-sd-standard-font-definition.md)
- [ch23-the-character-group/25-ss-select-standard-font.md](references/ch23-the-character-group-25-ss-select-standard-font.md)
