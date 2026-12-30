# Labels: LB, LO, DT, CP, ES, TD, DI, DR, DV, SI, SR, SL

How to print text and place, orient and size it. The chapter overview is `references/docs/ch23-the-character-group-00-overview.md`, and default label settings are in `references/docs/ch23-the-character-group-02-default-label-conditions.md`.

## `LB` and its terminator

- `LB text<terminator>` prints in the current font from the pen location. It lowers the pen **automatically**, then restores the pen state.
- **Always end the label with the terminator**: ETX (byte 3) by default, or the `DT` character. Without it, everything that follows, commands included, prints as text. A `;` inside the text is plain text.
- Control codes that work inside labels: BS 8, HT 9, LF 10, CR 13, SO 14 (= `SA`), SI 15 (= `SS`) and space 32. All others are ignored. `TD1` prints them as glyphs instead.
- `DT c[,mode]` makes the **very next character** the terminator. `DT ;` with a space makes the space the terminator.
- `DT;` restores ETX. Mode 1 (default) hides the terminator, and mode 0 prints it.
- The terminator cannot be NULL, EC or `;`. The manual also names LF but gives the codes "0, 5, 27, 59", so avoid both 5 and 10.
- Syntax pages: `references/docs/ch23-the-character-group-17-lb-label.md`, `references/docs/ch23-the-character-group-12-dt-define-label-terminator.md` and `references/docs/ch23-the-character-group-26-td-transparent-data.md`.

## The carriage return point

A CR in a label, and `CP;`, return the pen to the **carriage return point**, moved down by line feeds.

- `LB` does **not** update that point, so consecutive `LB`s continue one label.
- `PA PR PE`, `PD`/`PU` with coordinates, the arc and Bézier commands, `DI DR DV LO RO DF IN` all reset it to the pen.
- The full list is Table 23-3 in `references/docs/ch23-the-character-group-01-printing-labels.md`.

## Placement: `LO`, `CP`, `ES`

- `LO n` puts a point of the label's box on the pen:

  | | left | center | right |
  |---|---|---|---|
  | top | 3 | 6 | 9 |
  | middle | 2 | 5 | 8 |
  | bottom | 1 (default) | 4 | 7 |

- `LO 11`–`19` use the same layout, pushed out by 0.25 × the point size (0.33 for Stick). `LO21` matches PCL text placement.
- **Pitfall:** two `LB`s only continue each other for certain text path and origin pairs. These are DV0: 1–3, 11–13, 21. DV1: 3, 6, 9, 13, 16, 19. DV2: 7–9, 17–19. DV3: 1, 4, 7, 11, 14, 17, 21. For any other pair, the pen goes back to where it was before the `LB`.
- The grid and offsets are in the "Transcription of Figure 23-33" note in `references/docs/ch23-the-character-group-18-lo-label-origin.md`.
- `CP spaces,lines` moves by character cells along the label direction. Positive lines go **up**, and `-1` is a line feed. It lifts the pen automatically. `CP;` is CR+LF. See `references/docs/ch23-the-character-group-09-cp-character-plot.md`.
- `ES width[,height]` adds or removes space between characters and lines, in cells. See `references/docs/ch23-the-character-group-14-es-extra-space.md`.
- Cell terms (baseline, cap height, linefeed) are in `references/docs/ch23-the-character-group-04-working-with-the-character-cell.md`.

## Direction and path

- `DI run,rise` gives an absolute direction, and only the ratio matters: `DI1,0` is horizontal and `DI.866,.5` is 30°. `DR run,rise` uses percentages of P2−P1, so it **stretches with P1/P2**.
- Labels run *parallel* to the direction, starting at the pen. Page size-independent drawings need `DR` and `SR`.
- `DV path[,line]` gives the direction of each next character: 0 right, 1 down (stacked), 2 left, 3 up. `line` 1 reverses line feeds.
- **Bitmap fonts (`SB1`) only print at 0/90/180/270°.** Other angles snap to the nearest, and a tie rounds down, so 45° becomes 0°.
- Pages: `references/docs/ch23-the-character-group-10-di-absolute-direction.md`, `references/docs/ch23-the-character-group-11-dr-relative-direction.md` and `references/docs/ch23-the-character-group-13-dv-define-variable-text-path.md`.

## Size and slant

- `SI width,height` takes **centimeters**, where height is the cap height. It does not depend on P1/P2.
- `SR width,height` takes percentages of P2X−P1X and P2Y−P1Y (default 0.75 and 1.5), so text scales with P1/P2.
- A negative width or height **mirrors** the text. With `SR`, swapped P1/P2 also mirror it.
- `SL tan θ` slants characters from vertical, for example `SL.36` ≈ 20° forward.
- Under `SB1`, sizes are approximate, mirroring is unavailable and `SL` has no effect.
- Pages: `references/docs/ch23-the-character-group-22-si-absolute-character-size.md`, `references/docs/ch23-the-character-group-24-sr-relative-character-size.md` and `references/docs/ch23-the-character-group-23-sl-character-slant.md`. The task pages are `references/docs/ch23-the-character-group-03-enhancing-labels.md` and the printing-labels page.

## Source docs

- `references/docs/ch23-the-character-group-00-overview.md`
- `references/docs/ch23-the-character-group-01-printing-labels.md`
- `references/docs/ch23-the-character-group-02-default-label-conditions.md`
- `references/docs/ch23-the-character-group-03-enhancing-labels.md`
- `references/docs/ch23-the-character-group-04-working-with-the-character-cell.md`
- `references/docs/ch23-the-character-group-17-lb-label.md`
- `references/docs/ch23-the-character-group-18-lo-label-origin.md`
- `references/docs/ch23-the-character-group-12-dt-define-label-terminator.md`
- `references/docs/ch23-the-character-group-09-cp-character-plot.md`
- `references/docs/ch23-the-character-group-14-es-extra-space.md`
- `references/docs/ch23-the-character-group-10-di-absolute-direction.md`
- `references/docs/ch23-the-character-group-11-dr-relative-direction.md`
- `references/docs/ch23-the-character-group-13-dv-define-variable-text-path.md`
- `references/docs/ch23-the-character-group-22-si-absolute-character-size.md`
- `references/docs/ch23-the-character-group-24-sr-relative-character-size.md`
- `references/docs/ch23-the-character-group-23-sl-character-slant.md`
- `references/docs/ch23-the-character-group-26-td-transparent-data.md`
