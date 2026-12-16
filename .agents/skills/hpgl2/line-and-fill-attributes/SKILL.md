---
name: line-and-fill-attributes
description: 'Overview of the HP-GL/2 Line and Fill Attributes group: SP PW WU LA LT UL SM (pens, widths, line types, line ends and joins, symbols) and FT AC RF SV TR (fills, anchor corner, raster fills, screening, transparency). Use to choose the attribute command; it routes to the pens-lines-and-symbols and fill-and-transparency subskills.'
---

# Line and Fill Attributes Group

Commands that select the pen, set line width, line type, ends and joins, fill patterns and their placement, symbols, and transparency.

| Command | Summary | Skill |
|---|---|---|
| `SP` Select Pen | selects the logical pen (nothing prints without it) | [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md) |
| `PW` Pen Width | pen width | [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md) |
| `WU` Pen Width Unit Selection | metric or relative pen width | [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md) |
| `LA` Line Attributes | line ends, joins, miter limit | [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md) |
| `LT` Line Type | dash/dot pattern for lines | [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md) |
| `UL` User-Defined Line Type | defines line patterns | [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md) |
| `SM` Symbol Mode | draws a symbol at each plotted point | [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md) |
| `FT` Fill Type | pattern for filling polygons, rectangles, wedges, characters | [fill-and-transparency](fill-and-transparency/SKILL.md) |
| `AC` Anchor Corner | start point of fill patterns | [fill-and-transparency](fill-and-transparency/SKILL.md) |
| `RF` Raster Fill Definition | user-defined fill pattern | [fill-and-transparency](fill-and-transparency/SKILL.md) |
| `SV` Screened Vectors | area fill applied to vectors | [fill-and-transparency](fill-and-transparency/SKILL.md) |
| `TR` Transparency Mode | how white source areas affect the destination | [fill-and-transparency](fill-and-transparency/SKILL.md) |

Use the printer's **logical pen**: even though there is no physical pen, you must send `SP1` to draw black lines. Line types, ends and joins apply to all line-drawing commands of the [vector-group](../vector-group/SKILL.md) and the edge/fill commands of the [polygon-group](../polygon-group/SKILL.md) (`AA AR AT BR BZ CI PA PD PE PR RT EA EP ER EW FP RA RR WG`). Fill types affect `RA RR WG FP` and `CF` (see [fonts](../character-group/fonts/SKILL.md)).

## Subskills

Read the one that matches your task:

- [pens-lines-and-symbols](pens-lines-and-symbols/SKILL.md): HP-GL/2 pens and stroke attributes: SP select pen (required before anything prints), WU and PW pen width in mm or relative, LA line ends/joins/miter limit (butt, square, triangular, round; mitered, beveled, none), LT line types 1-8 fixed and -1 to -8 adaptive with their dash percentages, pattern length and mode, LT99, UL user-defined line types, and SM symbol mode. Use to control line width, dashes, caps and joins, or mark points with symbols.
- [fill-and-transparency](fill-and-transparency/SKILL.md): HP-GL/2 fills and transparency: FT fill types (1/2 solid, 3 hatching, 4 cross-hatch, 10 shading levels, 11 raster, 21 PCL cross-hatch 1-6, 22 PCL user pattern) with spacing and angle, AC anchor corner, RF raster fill definition, SV screened vectors, TR transparency mode (white pen needs TR0). Use to fill polygons, rectangles and wedges with solid, hatched or patterned fills.

## Source docs

Verbatim copies, for details not covered above:

- [ch22-the-line-and-fill-attributes-group/00-overview.md](references/ch22-the-line-and-fill-attributes-group-00-overview.md)
