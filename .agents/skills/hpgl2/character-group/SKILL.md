---
name: character-group
description: 'Overview of the HP-GL/2 Character group for text labels: LB DT LO CP ES TD (printing and placement), DI DR DV SI SR SL (direction, size, slant) and SD AD SS SA FI FN SB CF (fonts). Use to choose the text command; it routes to the labels, direction-and-size and fonts subskills.'
---

# Character Group (Labels / Text)

HP-GL/2 prints text as **labels** with the `LB` command, in any LaserJet font (or the built-in Stick/Arc vector fonts). You can add text to a plot from PCL mode or from HP-GL/2 mode; this group covers the HP-GL/2 way: position and print labels, change size, slant and direction, designate and select fonts, use fixed or proportional fonts, and work with the character cell.

| Command | Summary | Skill |
|---|---|---|
| `LB` Label | prints text with the selected font | [labels-and-text-placement](labels-and-text-placement/SKILL.md) |
| `DT` Define Label Terminator | the character that ends a label | [labels-and-text-placement](labels-and-text-placement/SKILL.md) |
| `LO` Label Origin | positions labels relative to the pen | [labels-and-text-placement](labels-and-text-placement/SKILL.md) |
| `CP` Character Plot | moves the pen by character cells | [labels-and-text-placement](labels-and-text-placement/SKILL.md) |
| `ES` Extra Space | extra space between characters and lines | [labels-and-text-placement](labels-and-text-placement/SKILL.md) |
| `TD` Transparent Data | print control codes as characters | [labels-and-text-placement](labels-and-text-placement/SKILL.md) |
| `DI` / `DR` Absolute / Relative Direction | label slope | [text-direction-and-size](text-direction-and-size/SKILL.md) |
| `DV` Define Variable Text Path | text path right/left/up/down | [text-direction-and-size](text-direction-and-size/SKILL.md) |
| `SI` / `SR` Absolute / Relative Character Size | character size | [text-direction-and-size](text-direction-and-size/SKILL.md) |
| `SL` Character Slant | slant | [text-direction-and-size](text-direction-and-size/SKILL.md) |
| `SD` / `AD` Standard / Alternate Font Definition | designate fonts | [fonts](fonts/SKILL.md) |
| `SS` / `SA` Select Standard / Alternate Font | select a designated font | [fonts](fonts/SKILL.md) |
| `FI` / `FN` Select Primary / Secondary Font | select a PCL font by ID | [fonts](fonts/SKILL.md) |
| `SB` Scalable or Bitmap Fonts | restrict font type | [fonts](fonts/SKILL.md) |
| `CF` Character Fill Mode | how outline fonts are filled/edged | [fonts](fonts/SKILL.md) |

Typical sequence: designate a font (`SD`/`AD`), select it (`SS`/`SA`), define a terminator (`DT`), set size (`SI`/`SR`), position (`PA`, `LO`), then `LB text<terminator>`. Without a font designation the default 11.5-point **Stick font** is used.

Label defaults (at initialization / `DF`): symbol set Roman-8; fixed spacing; 9 characters per inch; height 11.5 pt; upright; medium stroke weight; typeface HP-GL/2 Stick; label terminator ETX (decimal 3); starting point = current pen location (`LO1`); horizontal direction; no extra space; no slant; solid character fill with no edging.

## Subskills

Read the one that matches your task:

- [labels-and-text-placement](labels-and-text-placement/SKILL.md): HP-GL/2 text labels and placement: LB label with its terminator, DT define terminator, LO label origin positions 1-9/11-19/21, CP character plot, ES extra space, TD transparent data, Carriage Return point rules, control codes in labels, label defaults and the character cell. Use to print text in a plot, center or justify it, or step the pen in character cells.
- [text-direction-and-size](text-direction-and-size/SKILL.md): HP-GL/2 label direction, text path, size and slant: DI absolute and DR relative direction (run/rise), DV text path right/down/left/up and line feed direction, SI absolute size in cm and SR relative size as a percentage of P1/P2, negative values for mirroring, SL slant as a tangent, bitmap font limits. Use to rotate, size, mirror or slant text, or to set vertical text.
- [fonts](fonts/SKILL.md): HP-GL/2 fonts for labels: SD standard and AD alternate font definitions (kinds 1-7: symbol set, spacing, pitch, height, posture, stroke weight, typeface), SS and SA selection and Shift In/Out, FI and FN selecting PCL fonts by ID, SB scalable versus bitmap fonts, CF character fill and edge mode, and the Stick, Arc, scalable and bitmap font types. Use to choose and configure the font for HP-GL/2 text.

## Source docs

Verbatim copies, for details not covered above:

- [ch23-the-character-group/00-overview.md](references/ch23-the-character-group-00-overview.md)
