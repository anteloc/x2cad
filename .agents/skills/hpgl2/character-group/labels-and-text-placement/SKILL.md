---
name: labels-and-text-placement
description: 'HP-GL/2 text labels and placement: LB label with its terminator, DT define terminator, LO label origin positions 1-9/11-19/21, CP character plot, ES extra space, TD transparent data, Carriage Return point rules, control codes in labels, label defaults and the character cell. Use to print text in a plot, center or justify it, or step the pen in character cells.'
---

# Labels and Text Placement: LB, DT, LO, CP, ES, TD

Print text and position it: the label command, its terminator, the label origin (centering / justification), moving the pen in character cells, extra spacing, and transparent data. Sizes, directions and fonts are in [text-direction-and-size](../text-direction-and-size/SKILL.md) and [fonts](../fonts/SKILL.md). `LB` includes an automatic pen down ([coordinate-system](../../coordinate-system/SKILL.md)).

## Printing a label: `LB`

```text
LB text . . . text <label terminator>
```

- Draws the text in the **currently selected font** (see `SD`/`AD`, `SS`/`SA`), starting at the current pen location (or as moved by `LO`). Includes an **automatic pen down**; the original pen up/down status is restored afterwards. After each character the pen moves to the next character origin.
- The text may contain control codes. **You must end the label with the terminator**: the default is the non-printing ETX (decimal 3), or the character you set with `DT`. Without it **everything that follows, including later commands, is printed as text**. The semicolon can be used in text because the terminator is special.
- Usable control codes in labels: Backspace (8), Horizontal tab (9), Line feed (10), Carriage return (13), Shift Out (14, = `SA`), Shift In (15, = `SS`), Space (32). All other control codes are ignored. Symbol mode (`SM`) is a special case of a label.
- When showing examples, a label that continues on a second line is only for display; a real label is one continuous string.

```text
IN;SP1;PA1500,2500;
SD1,21,2,1,4,25,5,1,6,0,7,52;           25-point Univers italic, standard font
DT*,1;SA;                               terminator "*", not printed; select the alternate (default Stick) font
LBThis is the Stick Font Default)<CR><LF>*;
SS;LBThis is Univers Italic*;
```

### Carriage Return point

At the start of labeling the pen location is the **Carriage Return point** (where a CR returns the pen, adjusted up or down by line feeds). A CR in a label or a `CP` command returns there.

- Commands that **update the Carriage Return point to the current pen location**: `AA AR AT BZ BR DF DI DR DV IN LO PA PE PR RO RT`; also `PD` or `PU` **with** parameters; `CP` with a non-zero `lines` parameter updates its vertical location.
- `LB` does **not** update it: consecutive `LB` commands continue from the current pen location, so several can form one long label and a CR still returns to the start of the whole label.

## Define Label Terminator: `DT`

```text
DT label terminator[,mode][;]      or      DT;
```

| Parameter | Format | Range | Default |
|---|---|---|---|
| label terminator | any character except NULL (0), ENQ (5), ESC (27), `;` (59) | | ETX (3) |
| mode | clamped integer | 0 or 1 | 1 (non-printing) |

- The **single character right after `DT`** is the terminator (a space after `DT` becomes the terminator). All following `LB` commands must end with it.
- `DT;` defaults to ETX (not a semicolon) and non-printing mode. Mode 1: the terminator is not printed (and a control-code terminator does not act); mode 0: it prints if printable, or acts if a control code.
- Examples: `DT#;LBThe label terminator WILL NOT print.#;` and `DT#,0;LBThe label terminator WILL print.#;` (prints the `#`). Stays until another `DT`, initialization or default.

## Label origin: `LO`

```text
LO position[;]      or      LO[;]          position 1 to 9, 11 to 19, or 21; default 1
```

Positions the label relative to the current pen location (center, left/right justify, above/below). `LO` with no parameters is `LO1`.

| | left | center | right |
|---|---|---|---|
| top | 3 | 6 | 9 |
| middle | 2 | 5 | 8 |
| bottom | 1 | 4 | 7 |

(Position *n* is the point of the label's bounding box placed on the pen location.) Positions **11-19** use the same layout but offset the label from the pen by 0.25 x the point size (16 grid units, 0.33 x point size, for the Stick font). **21** is a PCL-compatible origin: characters print where PCL would put them.

- Label origins do not change the text path (use `DV`). Each `LO` updates the Carriage Return point to the pen location at that time; the pen location moves after each character; send a CR after the text but before the terminator to return to the start. A CR embedded in a label starts a new portion positioned by the origin as if separate labels.
- **Concatenation:** two successive `LB` commands behave as one label only for these text path / origin pairs: `DV0` (right): `LO` 1,2,3,11,12,13,21; `DV1` (down): 3,6,9,13,16,19; `DV2` (left): 7,8,9,17,18,19; `DV3` (up): 1,4,7,11,14,17,21. Then the pen ends with the normal delta-X spacing (an average for proportional fonts with pair-wise spacing). For any other combination the pen position **before the `LB` is restored**.
- Examples: `LO4;LBCentered on point#;`, `LO18;LBLeft center offset#;`, `LO13;LBRight offset from point#;`, `LO3;LBRight hang from point#;`. Stays until another `LO`, initialization or default.

## Character plot: `CP`

```text
CP spaces,lines[;]      or      CP[;]
```

`spaces`, `lines`: clamped reals, -32768 to 32767, no default. Moves the pen by character cells from the current location; **includes an automatic pen up** (status restored).

- No parameters: CR + LF (down one line and back to the Carriage Return point).
- `spaces`: positive moves right, negative left, **relative to the label direction**; the width is the font's space (use `ES` to adjust; for proportional fonts the Space code width). `lines`: positive moves **up**, negative **down** (`-1` is a line feed); the Carriage Return point shifts with line moves. `CP` does not set a margin: repeat it for each label that needs the offset.
- Example: `CP5,.35;` (5 spaces right, .35 lines up), `CP0,-.95` (almost one line down).

## Extra space: `ES`

```text
ES width[,height][;]      or      ES[;]
```

`width`, `height`: clamped reals, -32768 to 32767, default 0. `width` adds (positive) or removes (negative) space between **characters**; `height` between **lines**. Character size is unchanged. For legibility: no more than one extra space or half a space removed (width); no more than two extra lines or half a line removed (height). `ES;` = `ES0,0`. Examples: `ES-.1,-.25;` tightens, `ES.2,.25;` loosens. Stays until another `ES`, initialization or default.

## Transparent data: `TD`

```text
TD mode[;]      or      TD[;]      mode 0 (normal, default) or 1
```

Normal: control codes with a function perform it and do not print. Transparent: **all characters print** and perform no other function (except the label terminator); a space is printed for non-printing or undefined characters. Needed to print glyphs whose codes are control functions in normal mode (e.g. the PC-8 left arrow, code 27, which would otherwise be an escape).

## The character cell

Every character or space is based on a rectangular **character cell** (with blank space above and to the right of the glyph):

| Term | Meaning |
|---|---|
| Baseline | line the text rests on; descenders go below |
| Linefeed | baseline-to-baseline distance; about 1.2 x point size (1.33 x for Stick fonts) |
| Point size | roughly the height of a capital M plus a descender depth (about 72 points per inch) |
| Cap height | baseline to the top of a capital letter |
| Character origin | where the baseline meets the cell's left edge |
| CP cell | height of a linefeed, width from one character start to the next |

Proportional fonts have no fixed cell: each character occupies its own width. `SI`, `SR` and `ES` change the CP cell size. For proportional fonts `CP` uses the Space width and the Line Feed height; `ES` uses the horizontal escapement; `SI`/`SR` use cap height and average character width.

## Source docs

Verbatim copies, for details not covered above:

- [ch23-the-character-group/01-printing-labels.md](references/ch23-the-character-group-01-printing-labels.md)
- [ch23-the-character-group/02-default-label-conditions.md](references/ch23-the-character-group-02-default-label-conditions.md)
- [ch23-the-character-group/03-enhancing-labels.md](references/ch23-the-character-group-03-enhancing-labels.md)
- [ch23-the-character-group/04-working-with-the-character-cell.md](references/ch23-the-character-group-04-working-with-the-character-cell.md)
- [ch23-the-character-group/09-cp-character-plot.md](references/ch23-the-character-group-09-cp-character-plot.md)
- [ch23-the-character-group/12-dt-define-label-terminator.md](references/ch23-the-character-group-12-dt-define-label-terminator.md)
- [ch23-the-character-group/14-es-extra-space.md](references/ch23-the-character-group-14-es-extra-space.md)
- [ch23-the-character-group/17-lb-label.md](references/ch23-the-character-group-17-lb-label.md)
- [ch23-the-character-group/18-lo-label-origin.md](references/ch23-the-character-group-18-lo-label-origin.md)
- [ch23-the-character-group/26-td-transparent-data.md](references/ch23-the-character-group-26-td-transparent-data.md)
