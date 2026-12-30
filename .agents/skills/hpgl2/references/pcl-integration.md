# Embedding HP-GL/2 in a PCL Job

The PCL layer around a plot decides where it lands, how big it is, and which HP-GL/2 state survives. The full job order is in `references/docs/ch18-the-picture-frame-03-typical-hp-gl-2-plot-command-sequence.md`.

## The PCL commands

| Command | Unit and default | Page |
|---|---|---|
| `<Esc>*c#X` frame width | decipoints (720 per inch). Default: logical page width | `references/docs/ch18-the-picture-frame-04-horizontal-picture-frame-size.md` |
| `<Esc>*c#Y` frame height | decipoints. Default: the distance between the default top and bottom margins | `references/docs/ch18-the-picture-frame-05-vertical-picture-frame-size-decipoints.md` |
| `<Esc>*c0T` anchor | puts the frame's upper-left corner at the PCL cursor. Other values are ignored | `references/docs/ch18-the-picture-frame-06-set-picture-frame-anchor-point.md` |
| `<Esc>*c#K` / `<Esc>*c#L` plot size | **inches**. Default: frame size (no scaling) | `references/docs/ch18-the-picture-frame-07-hp-gl-2-plot-horizontal-size.md`, `references/docs/ch18-the-picture-frame-08-hp-gl-2-plot-vertical-size.md` |
| `<Esc>%#B` enter HP-GL/2 | `0`: previous HP-GL/2 pen (the frame's lower left on first entry). `1`: the PCL cursor | `references/docs/ch18-the-picture-frame-09-enter-hp-gl-2-mode.md` |
| `<Esc>%#A` enter PCL | `0`: previous PCL cursor. `1`: the HP-GL/2 pen, clamped to the logical page | `references/docs/ch18-the-picture-frame-10-enter-pcl-mode.md` |

Even values of `#` in the mode switches map to 0 and odd values to 1. Ranges for X, Y, K and L are 0 to 32767. A `0` restores the default. Move the cursor (for example `<Esc>*p450x675Y`) **before** `<Esc>*c0T`.

## Pitfalls

- **Frame and anchor commands reset HP-GL/2 state.** Frame size, anchor point, page size, page length and orientation commands all default P1/P2, reset the `IW` window to the frame, clear the polygon buffer and move the pen to P1. Send them before entering HP-GL/2, never between two parts of a plot. The table of what each PCL event resets is in `references/docs/ch18-the-picture-frame-11-default-settings.md`.
- `<Esc>E` executes `IN` and defaults the frame, anchor, plot size and orientation. Otherwise most HP-GL/2 variables keep their values across mode switches. Only the cursor position passes between the two modes.
- A line drawn exactly on the effective window's border is clipped to **half its width**. The worked example in the default-settings page shows this.
- Without a plot size, a drawing larger than the frame is **clipped**, not scaled.

## Imported plot or new drawing?

- **Importing a plot drawn in absolute units:** send `<Esc>*c#K` and `<Esc>*c#L` with its original size. The frame-to-plot ratio then scales every unscaled image, one factor for X and one for Y. Example: an 8.5 × 11 in plot in a 4.25 × 5.5 in frame prints at half size (the manual's 2:1 factor). It is in Table 18-1 of the sequence page.
- **Creating the drawing yourself:** do not send the plot size. Draw in user-units with `SC` instead, as Table 18-2 does: `SC0,100,0,100`, then a frame box and `CI25`.
- A **page size-independent** drawing fits any frame with no plot size. It uses no absolute units anywhere: only `SC` scaling with default or `IR` P1/P2, a default or user-unit `IW` window, `SR` (never `SI`), relative `WU` and `LT` lengths, scalable fonts, and `DR` (never `DI`). The full list is in `references/docs/ch18-the-picture-frame-02-automatically-adjusting-image-size-to-fit-the-pcl-picture-fr.md`.

## Orientation

In `RO0` both systems share X, but Y runs opposite. Changing the PCL logical page orientation turns both systems. `RO` rotates HP-GL/2 relative to that default. A PCL *print direction* change moves neither the HP-GL/2 axes, the frame nor the anchor. See `references/docs/ch17-an-introduction-to-hp-gl-2-vector-graphics-05-hp-gl-2-pcl-orientation-interactions.md`.

## Sending it from a program

`<Esc>` is `CHR$(27)` in BASIC and `\033` in C. In C `fprintf`, double the percent sign (`"\033%%0B"`). The manual's C listing prints these strings wrongly, and its erratum note corrects them. Full BASIC and C jobs are in `references/docs/ch17-an-introduction-to-hp-gl-2-vector-graphics-03-using-hp-gl-2-with-programming-languages.md`. The overview of the picture-frame terms is `references/docs/ch18-the-picture-frame-00-overview.md`, and the frame's role is in `references/docs/ch18-the-picture-frame-01-defining-the-image-area-pcl-picture-frame.md`.

## Source docs

- `references/docs/ch18-the-picture-frame-00-overview.md`
- `references/docs/ch18-the-picture-frame-01-defining-the-image-area-pcl-picture-frame.md`
- `references/docs/ch18-the-picture-frame-02-automatically-adjusting-image-size-to-fit-the-pcl-picture-fr.md`
- `references/docs/ch18-the-picture-frame-04-horizontal-picture-frame-size.md`
- `references/docs/ch18-the-picture-frame-05-vertical-picture-frame-size-decipoints.md`
- `references/docs/ch18-the-picture-frame-06-set-picture-frame-anchor-point.md`
- `references/docs/ch18-the-picture-frame-07-hp-gl-2-plot-horizontal-size.md`
- `references/docs/ch18-the-picture-frame-08-hp-gl-2-plot-vertical-size.md`
- `references/docs/ch18-the-picture-frame-09-enter-hp-gl-2-mode.md`
- `references/docs/ch18-the-picture-frame-10-enter-pcl-mode.md`
- `references/docs/ch18-the-picture-frame-11-default-settings.md`
- `references/docs/ch17-an-introduction-to-hp-gl-2-vector-graphics-03-using-hp-gl-2-with-programming-languages.md`
- `references/docs/ch17-an-introduction-to-hp-gl-2-vector-graphics-05-hp-gl-2-pcl-orientation-interactions.md`
