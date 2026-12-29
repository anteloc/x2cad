# Programming Hints: Job Structure, Efficiency, Errors

This guide covers structuring a PCL 5 job around HP-GL/2, making plots print fast, and debugging output that is missing, clipped or slow.

## Job skeleton

HP strongly recommends this order, from Table 24-1 in `references/docs/ch24-programming-hints-02-job-control.md`:

```text
<Esc>%-12345X    UEL first at the start
<Esc>E           printer reset (also runs IN)
...preamble, then page control and data for each page...
<Esc>E           reset first at the end
<Esc>%-12345X    UEL
```

- UEL acts like `<Esc>E` and also enters PJL on printers that support PJL. Keep `<Esc>E` anyway, because printers without PJL ignore UEL.
- **Do not reset inside a job.**
- Page-control commands shared by consecutive pages need to be sent only once.
- Unsupported device commands are ignored (`references/docs/ch24-programming-hints-01-pcl-command-parsing.md`).

## Making HP-GL/2 efficient

These come from `references/docs/ch24-programming-hints-08-hp-gl-2-vector-graphics.md`:

- **`PE` cuts data by 60–70%.**
- Use the command made for the shape, such as `ER` for a rectangle instead of four strokes.
- Draw arcs and circles with **Bézier** commands (`BZ`/`BR`). That avoids chord-angle work and gives better quality.
- Use polygon mode for polygons of **1000 points or fewer**.
- Default pen widths (5 dots or less) are fastest. A round join with butt caps is the fastest end and join pair, and a round join with triangular caps the slowest.
- Size text through the font (`SD`/`AD` height with scalable fonts) rather than `SI`/`SR`, which is much slower.
- Mirroring, slanting, rotating and outlining text cost a lot and can cause ERROR 21.
- `LO21` places text where PCL would.
- Horizontal and vertical lines are cheapest as PCL rules (filled rectangles). Diagonals are cheapest as HP-GL/2 vectors. See `references/docs/ch24-programming-hints-06-pcl-raster-graphics.md`.

## Speed limits and ERROR 21

- There is a limit on the data and commands a page can hold while printing at full speed. Many font selections per page slow it down.
- **Print overrun (ERROR 21):** the page's intermediate data cannot be processed as fast as the paper moves. A common graphics cause is printing **the same single point many times**.
- Fix it by simplifying the page or turning on **Page Protection**. That often needs extra memory, and it is set per paper size (letter, A4 or legal).
- Parallel I/O beats RS-232C for raster and soft fonts.
- See `references/docs/ch24-programming-hints-09-performance.md`.

## Errors

| Code | Meaning | Fix |
|---|---|---|
| 20 | out of memory (fonts, macros, raster, page) | send less, use lower raster resolution, or add memory |
| 21 | page too complex (print overrun) | simplify, or enable Page Protection |
| 22 | I/O protocol mismatch | match the hardware or Xon/Xoff handshake, and check the cable |
| 40 | data transfer error (baud, parity, power cycling) | CONTINUE/RESET, then match the settings |

The table comes from `references/docs/ch24-programming-hints-11-common-errors.md`.

## Debugging a job stream

These are in `references/docs/ch24-programming-hints-10-troubleshooting-commands.md`:

- **Display Functions** (`<Esc>Y` on, `<Esc>Z` off) prints every control code and escape sequence instead of running it. Send `<Esc>&s0C` first so long lines wrap.
- **End-of-Line Wrap** `<Esc>&s#C`: 0 enables it and 1 disables it (the default).
- **Auto-Continue** (control panel) shows each error for 10 seconds, then keeps printing.

## PCL details that affect plots

- Send top margin **before** text length. Keep both inside the printable area.
- Cursor positioning ignores margins: absolute vertical moves count from the top margin, and horizontal ones from the left edge of the logical page. The anchor point `<Esc>*c0T` depends on this. See `references/docs/ch24-programming-hints-03-pcl-page-control-1.md` and `references/docs/ch24-programming-hints-04-pcl-cursor-positioning.md`.
- Select PCL fonts by giving **all** their characteristics. A missing character prints as a space. See `references/docs/ch24-programming-hints-05-fonts.md`.
- HP-GL/2 inside macros works on some printers. An auto-overlay macro repeats on every page until it is disabled or the page setup changes. See `references/docs/ch24-programming-hints-07-macros.md`.

## Source docs

- `references/docs/ch24-programming-hints-01-pcl-command-parsing.md`
- `references/docs/ch24-programming-hints-02-job-control.md`
- `references/docs/ch24-programming-hints-03-pcl-page-control-1.md`
- `references/docs/ch24-programming-hints-04-pcl-cursor-positioning.md`
- `references/docs/ch24-programming-hints-05-fonts.md`
- `references/docs/ch24-programming-hints-06-pcl-raster-graphics.md`
- `references/docs/ch24-programming-hints-07-macros.md`
- `references/docs/ch24-programming-hints-08-hp-gl-2-vector-graphics.md`
- `references/docs/ch24-programming-hints-09-performance.md`
- `references/docs/ch24-programming-hints-10-troubleshooting-commands.md`
- `references/docs/ch24-programming-hints-11-common-errors.md`
