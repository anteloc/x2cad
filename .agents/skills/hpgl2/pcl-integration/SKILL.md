---
name: pcl-integration
description: 'How HP-GL/2 is embedded in a PCL 5 job: entering and leaving HP-GL/2 mode (<Esc>%0B, <Esc>%1B, <Esc>%0A, <Esc>%1A), the PCL Picture Frame (<Esc>*c#X, <Esc>*c#Y, <Esc>*c0T anchor point), plot size commands <Esc>*c#K and <Esc>*c#L that scale an imported plot to the frame, page size-independent plots, orientation interactions with RO, and what PCL resets or page changes reset in HP-GL/2 (IN, P1/P2, window, polygon buffer, pen position). Use to place and scale a plot on the page, build the PCL wrapper around HP-GL/2 data, or debug why HP-GL/2 state changed.'
---

# Embedding HP-GL/2 in a PCL Job: Picture Frame and Mode Switching

Everything in the PCL layer around an HP-GL/2 plot: entering and leaving HP-GL/2 mode, the **PCL Picture Frame** (size and anchor point), the HP-GL/2 **plot size** that scales imported plots to fit, how the PCL and HP-GL/2 orientations interact, and which PCL changes reset HP-GL/2 state. Use it to set up where a plot lands on the page, to import an existing plot at a different size, or to understand why HP-GL/2 state changed. HP-GL/2 commands are in the group skills; syntax is in the [root skill](../SKILL.md).

## Vocabulary

| Term | Meaning |
|---|---|
| Picture presentation directives | PCL commands that enter/exit HP-GL/2, define the bounding rectangle for the image, and set a scaling factor so existing plots can be scaled and placed anywhere on the logical page |
| Picture frame | the destination rectangle on the PCL logical page |
| Picture frame scaling factor | ratio of picture frame size to source HP-GL/2 plot size (one for X, one for Y) |
| Picture frame anchor point | the **upper left** corner of the picture frame, set to the PCL cursor (CAP) when the anchor command runs |

The picture frame, the PCL logical page, the soft-clip window and the hard-clip limit together define the effective window (see [coordinate-system](../coordinate-system/SKILL.md)).

## Standard command sequence

1. Job control and page control PCL commands (see Chapters 3 to 5 of the manual).
2. Picture frame size: `<Esc>*c#X` (horizontal) and `<Esc>*c#Y` (vertical), in decipoints.
3. Anchor point: move the PCL cursor, then `<Esc>*c0T`.
4. **Only when importing a plot defined in absolute units:** plot size `<Esc>*c#K` and `<Esc>*c#L`. Do not send them when creating a drawing inside an application.
5. Enter HP-GL/2: `<Esc>%#B`.
6. HP-GL/2 commands (`IN;SP1;...`).
7. Return to PCL: `<Esc>%#A`.
8. More PCL, or `<Esc>E` to end the job and eject the page.

A printer reset (`<Esc>E`) at the start of a job should be preceded by a UEL (`<Esc>%-12345X`); a reset at the end of a job should be followed by a UEL.

Worked example (import an 8.5 x 11 in plot into a 4.25 x 5.5 in frame, 2:1 reduction):

```text
<Esc>E
<Esc>&l2A              set page size to letter
<Esc>&l0O              portrait
<Esc>*c3060x3960Y      frame 4.25 x 5.5 in (x 720 decipoints/in)
<Esc>*p565x600Y        move the cursor to the anchor position
<Esc>*c0T              set anchor point to the cursor
<Esc>*c8.5k11L         original plot is 8.5 x 11 in: scale factor 2:1
<Esc>%1B               enter HP-GL/2, pen at the PCL cursor
IN;SP1;PU50,50;        ...HP-GL/2 commands...
<Esc>%1A               back to PCL, cursor at the HP-GL/2 pen position
<Esc>E
```

Creating a drawing directly (no plot size): `<Esc>*c3600x3600Y` (5 x 5 in), `<Esc>*p450x675Y`, `<Esc>*c0T`, `<Esc>%1B`, `IN;SP1;SC0,100,0,100;PD100,0,100,100,0,100,0,0;PU50,50;CI25;`, `<Esc>%1A`, `<Esc>E`. Lines drawn exactly on the window border are clipped to half the pen width.

## PCL commands

| Command | Meaning | Value, default, range |
|---|---|---|
| `<Esc>*c#X` Horizontal Picture Frame Size | width of the frame (parallel to PCL X at 0° print direction) | `#` in decipoints (1/720 in); default = logical page width; range 0 to 32767 (valid to 4 decimals); `0`, PCL reset, UEL, page length, paper size or orientation commands restore the default. Example: 5 in is `<Esc>*c3600X` |
| `<Esc>*c#Y` Vertical Picture Frame Size | height of the frame | decipoints; default = distance between default top and bottom margins (default text length); range 0 to 32767. Example: 6.5 in is `<Esc>*c4680Y` |
| `<Esc>*c0T` Set Picture Frame Anchor Point | anchor = current PCL cursor | only `0` is meaningful; other values ignored; without it the anchor defaults to the left edge of the logical page and the default top margin. Print direction does not move the anchor or the frame |
| `<Esc>*c#K` HP-GL/2 Plot Horizontal Size | horizontal size of the imported drawing | `#` in inches; default = width of the current picture frame; range 0 to 32767. e.g. 12 in plot in a 4 in frame is 3:1 reduction |
| `<Esc>*c#L` HP-GL/2 Plot Vertical Size | vertical size of the imported drawing | inches; default = frame height. e.g. 7 in plot in a 14 in frame enlarges 1:2. `0` or reset/page length/paper size/orientation restore the default (no scaling) |
| `<Esc>%#B` Enter HP-GL/2 Mode | subsequent data is HP-GL/2 | `0` = pen at the previous HP-GL/2 pen position (first entry after reset: lower-left corner of the frame, (0,0)); `1` = pen at the current PCL cursor; default `0`; even values map to 0, odd to 1; `<Esc>%B` = `<Esc>%0B`. Stays until Enter PCL Mode, `<Esc>E`, UEL, or power cycle |
| `<Esc>%#A` Enter PCL Mode | subsequent data is PCL | `0` = cursor at the previous PCL position (before entering HP-GL/2); `1` = cursor at the current HP-GL/2 pen position (clamped to the nearest logical-page boundary point if outside). Only the cursor position carries over; no other PCL variable is affected |

Side effects: sending the frame size commands, the anchor command, or a page size/length/orientation command **defaults P1 and P2** (to the lower-left and upper-right corners of the frame), **resets the soft-clip window** to the frame, **clears the polygon buffer**, and moves the **pen to the lower-left corner of the frame (P1)** as seen from the current orientation. A plot size command only changes the scaling factor.

## Fitting a plot to the frame (picture frame scaling)

- With a plot size given, any **unscaled** image (made without `SC`) is enlarged or reduced automatically by the picture frame scaling factor. Without it, the plot and frame are assumed equal in size; a larger drawing is **clipped** to the effective window and no scaling happens.
- A drawing is **page size-independent** (no plot size needed; fits any frame automatically) only if it uses **no absolute units**:
  - only scaled mode (`SC`) with P1/P2 at their defaults or set by `IR`; the window default or set in user-units with `IW`
  - labels use `SR` (relative size), never `SI`
  - `WU` selects relative (not metric) pen width, and `LT` pattern length is relative
  - only scalable fonts, and label direction by `DR` rather than `DI`
- Good practice: if the image is not page size-independent, always set the plot size.

## Orientation interactions

- In the default HP-GL/2 orientation (`RO0`) the origin is the lower-left of the picture frame; X grows the same way in both systems, Y the opposite way. A change of **PCL logical page orientation** changes both coordinate systems.
- The `RO` command rotates the HP-GL/2 system relative to the default orientation. A change of PCL **print direction** has no effect on HP-GL/2 orientation, the physical frame position or the anchor point.

## What resets HP-GL/2 state

On entering HP-GL/2 mode most variables keep their previous HP-GL/2 values, except:

| PCL event | Effect on HP-GL/2 |
|---|---|
| printer reset (`<Esc>E` or control panel) | executes `IN`; defaults frame size, anchor, plot size and PCL logical page orientation |
| page size, page length or orientation | defaults anchor, frame, plot size, P1/P2; resets soft-clip window; clears polygon buffer; pen to the lower-left corner (P1) |
| redefining the picture frame | defaults P1/P2; resets soft-clip window; clears polygon buffer; pen to P1 |
| setting the anchor point | same four effects as redefining the frame |
| setting an HP-GL/2 plot size | changes the picture frame scaling factor |

The first entry since `<Esc>E`, power-on or control panel reset starts with all HP-GL/2 variables at defaults determined by the picture presentation directives.

## Source docs

Verbatim copies, for details not covered above:

- [ch17-an-introduction-to-hp-gl-2-vector-graphics/05-hp-gl-2-pcl-orientation-interactions.md](references/ch17-an-introduction-to-hp-gl-2-vector-graphics-05-hp-gl-2-pcl-orientation-interactions.md)
- [ch18-the-picture-frame/00-overview.md](references/ch18-the-picture-frame-00-overview.md)
- [ch18-the-picture-frame/01-defining-the-image-area-pcl-picture-frame.md](references/ch18-the-picture-frame-01-defining-the-image-area-pcl-picture-frame.md)
- [ch18-the-picture-frame/02-automatically-adjusting-image-size-to-fit-the-pcl-picture-fr.md](references/ch18-the-picture-frame-02-automatically-adjusting-image-size-to-fit-the-pcl-picture-fr.md)
- [ch18-the-picture-frame/03-typical-hp-gl-2-plotcommand-sequence.md](references/ch18-the-picture-frame-03-typical-hp-gl-2-plotcommand-sequence.md)
- [ch18-the-picture-frame/04-horizontal-picture-frame-size.md](references/ch18-the-picture-frame-04-horizontal-picture-frame-size.md)
- [ch18-the-picture-frame/05-vertical-picture-frame-size-decipoints.md](references/ch18-the-picture-frame-05-vertical-picture-frame-size-decipoints.md)
- [ch18-the-picture-frame/06-set-picture-frame-anchor-point.md](references/ch18-the-picture-frame-06-set-picture-frame-anchor-point.md)
- [ch18-the-picture-frame/07-hp-gl-2-plot-horizontal-size.md](references/ch18-the-picture-frame-07-hp-gl-2-plot-horizontal-size.md)
- [ch18-the-picture-frame/08-hp-gl-2-plot-vertical-size.md](references/ch18-the-picture-frame-08-hp-gl-2-plot-vertical-size.md)
- [ch18-the-picture-frame/09-enter-hp-gl-2-mode.md](references/ch18-the-picture-frame-09-enter-hp-gl-2-mode.md)
- [ch18-the-picture-frame/10-enter-pcl-mode.md](references/ch18-the-picture-frame-10-enter-pcl-mode.md)
- [ch18-the-picture-frame/11-default-settings.md](references/ch18-the-picture-frame-11-default-settings.md)
