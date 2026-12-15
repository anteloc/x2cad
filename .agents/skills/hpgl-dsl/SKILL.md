---
name: hpgl-dsl
description: 'Draw pictures as HP-GL/2 plotter files by writing Python with the svg2hpgl Plot DSL, then render, inspect and fix them in a loop. Use when asked to draw, plot, sketch or illustrate something as HPGL, HP-GL/2 or for a pen plotter, or to change a drawing script that assigns a Plot to `plot`. Covers the draw command, millimeter coordinates (origin bottom left, Y up), every Plot method and the HPGL it emits, the summary warnings and the grid preview.'
---

# Draw HP-GL/2 with Python

Write a Python script that builds a `Plot`. The `draw` command runs it, writes the HP-GL/2 program and renders two PNGs for you to inspect. Each `Plot` call emits one to three native HP-GL/2 commands, so the `.hgl` file is a readable trace of your code.

For organic or artistic shapes such as hands, figures, trees or landscapes, use the [hpgl-sculpt skill](../hpgl-sculpt/SKILL.md). It builds on this `Plot`.

## The loop

1. Write `name.py`. It must assign the drawing to a module-level variable named `plot`.
2. Run it from the repository root:
   ```sh
   uv run --extra preview svg2hpgl draw name.py   # options: -o out.hgl, --dpi 150, --grid-mm 10
   ```
3. Read the summary on stdout, then view both images with your image reader:
   - `name.png`: the page as plotted.
   - `name-grid.png`: the same page over a millimeter grid. Lines are every 10 mm and every fifth line is darker. The axes are labeled in page millimeters with Y up, so you can read off coordinates for fixes.
4. Compare the image with what was asked. Fix the script and run it again until the drawing is right.

A Python error, including an invalid `Plot` argument, prints a traceback that names your script's line. No files are written in that case.

Summary example:
```text
wrote name.hgl
127 commands, 1092 bytes
page 120 × 80 mm; ink x 4.8–116.2, y 3.4–75.2 mm
WARNING: ink extends 6.2 mm past the right edge
```
A `WARNING` means the renderer clips the ink outside the page. Move or shrink the shapes. Ink bounds include half of each pen width, so a line exactly on the page edge also warns.

## Coordinates

- Millimeters. The origin is at the **bottom left** and **Y points up**, as in HPGL, unlike SVG or screen coordinates.
- Points are `(x, y)` tuples. Angles are degrees, counterclockwise from the +X axis.
- The plotter grid is 0.025 mm (40 units per mm). Coordinates are rounded to it.

## API

```python
from svg2hpgl import Plot

plot = Plot(width, height)   # page size in mm; pen 1 (black, 0.35 mm) is selected
```

| Call | Draws | HPGL |
| --- | --- | --- |
| `plot.comment("Orange sun with rays")` | Nothing. Labels the commands that follow on its own line of the `.hgl` file. Printable ASCII without double quotes. | `CO` |
| `plot.pen(n, color=None, width=None)` | Selects pen `n` (1–255) and sets its color (CSS name, `"#rrggbb"` or `(r, g, b)`) and width in mm for this pen from now on. Pens 1–7 default to black, red, green, yellow, blue, magenta, cyan at 0.35 mm. | `PC` `PW` `SP` |
| `plot.line(p1, p2, ...)` | Open polyline | `PU` `PD` |
| `plot.polygon([p1, p2, p3, ...], fill=False, outline=True)` | Closed polygon | `PM` `FP` `EP` |
| `plot.rect(corner, (w, h), fill=False, outline=True)` | Rectangle. Negative `w` or `h` extends left or down. | `RR` `ER` |
| `plot.circle(center, r, fill=False, outline=True)` | Circle | `CI` |
| `plot.arc(center, r, start, sweep)` | Arc from angle `start` through `sweep` degrees (negative is clockwise) | `AA` |
| `plot.wedge(center, r, start, sweep, fill=False, outline=True)` | Pie slice | `WG` `EW` |
| `plot.bezier(start, c1, c2, end, ...)` | Cubic Bézier curves. Add three more points per extra curve. | `BZ` |
| `plot.text(at, "TEXT", size=3.5, anchor="bottom-left", angle=0)` | Printable ASCII label. `size` is the character height in mm. Each character advances 0.7 × size. | `SI` `LO` `DI` `LB` |
| `plot.fill_style("solid" \| "hatch" \| "crosshatch", spacing=1, angle=0)` | Fill style for later `fill=True` shapes. Hatching uses parallel pen lines `spacing` mm apart. | `FT` |

- `anchor` is the point of the text placed at `at`: `bottom-left`, `left`, `top-left`, `bottom`, `center`, `top`, `bottom-right`, `right` or `top-right`.
- A filled shape is painted in the current pen's color. Pass `outline=False` to drop its edge.
- Later shapes are drawn over earlier ones. Nothing is hidden: a plotter draws every line and fill.
- `plot.hpgl()` returns the validated program as bytes, and `plot.summary()` returns the summary text. Use them in Python code or tests.

## Example

```python
import math
from svg2hpgl import Plot

plot = Plot(60, 45)
plot.comment("Frame")
plot.rect((5, 5), (50, 30))
plot.comment("Orange hatched sun with eight rays")
plot.pen(2, color="orange", width=0.5)
plot.fill_style("hatch", spacing=0.8, angle=45)
plot.circle((30, 20), 8, fill=True)
for i in range(8):
    a = math.radians(i * 45)
    plot.line((30 + 10 * math.cos(a), 20 + 10 * math.sin(a)),
              (30 + 13 * math.cos(a), 20 + 13 * math.sin(a)))
plot.comment("Caption")
plot.pen(1)
plot.text((30, 38), "SUN", size=3, anchor="bottom")  # Above the frame
```

See [examples/house.py](../../../examples/house.py) for every method and [its grid preview](../../../examples/house-grid.png).

## Tips

- Start each part of the picture with `plot.comment(...)` saying what it is. The `.hgl` file then reads as named sections, which helps you find the commands for a part when a fix is needed.
- Use Python for structure: functions for repeated parts (`def tree(x, y, size): ...`), loops for rows and rings, `math` for angles and slopes.
- Work out shared points with code, for example where a chimney meets a roof slope, instead of guessing. Then check them on the grid preview.
- For a physical pen plotter, prefer `fill_style("hatch")` to solid fills, and keep the spacing at or above the pen width.
- For the underlying command semantics, see the [hpgl2 skill](../hpgl2/SKILL.md).
