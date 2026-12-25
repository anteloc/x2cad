---
name: x2cad-photo
description: 'Vectorize chosen parts of a photo as line drawings in SVG, HP-GL/2, DXF or PNG, with the x2cad photo module and the SAM 2.1 segmentation model, which runs on this computer. You look at the photo and point at each part with a box in pixels, and SAM returns its exact outline. Use when the user gives a photo and asks to trace, vectorize, outline or extract something in it, such as only the main door, the windows or the roof of a house, a machine part or a logo, or to turn a photo into a schematic or a CAD file. The result keeps the perspective of the photo. For a clean redrawn picture use the x2cad-dsl skill, and for a dimensioned drawing the x2cad-drafting skill.'
---

# Trace parts of a photo

SAM 2.1 finds the exact outline of whatever you put a box around, but it does not understand words. You are its eyes: find "the main door" in the photo, split it into parts, and give a box for each. The drawing goes on an ordinary `Plot` from the [x2cad-dsl skill](../x2cad-dsl/SKILL.md), whose loop and warnings apply here too.

This needs the `preview`, `dxf` and `photo` extras: see [Set up](../x2cad-dsl/SKILL.md#set-up). The first trace downloads the model once (184 MB, Apache 2.0 license). The photo never leaves the computer.

## The loop

1. **Copy the photo** to `out/name/`, next to the script you will write. Convert HEIC photos from iPhones to JPEG first, such as with `sips -s format jpeg photo.heic --out photo.jpg` on a Mac.
2. **Look at it** under a grid labeled in pixels, first whole and then enlarged around what the user asked for:
   ```sh
   uv run x2cad photo-grid out/front-door/house.jpg -o out/front-door/house-grid.png
   uv run x2cad photo-grid out/front-door/house.jpg -o out/front-door/house-grid.png --crop 850 1900 1750 4400
   ```
3. **Choose the parts.** See [What to trace](#what-to-trace).
4. **Write the script** with one `trace` per part, and run it:
   ```sh
   uv run x2cad draw out/front-door/front-door.py
   ```
5. **Check `front-door-photo.png`**: the plotted lines in magenta over the photo, with the ids of the parts and the same pixel grid. Zoom in on small parts by running `draw` again with `--photo-crop 850 3350 1100 3700`. Then look at `front-door.png`, the drawing alone.
6. **Fix** the boxes and points of the parts that are wrong, and draw again. See [Fix an outline](#fix-an-outline).

```python
from pathlib import Path

from x2cad import Plot
from x2cad import photo as p

house = p.Photo(Path(__file__).with_name("house.jpg"))
house.trace("leaf", (890, 2350, 1665, 4350), title="Door leaf", include=[(935, 3500)])
house.trace("transom", (925, 1955, 1600, 2165), title="Transom window")
house.trace("top-panel", (985, 2425, 1555, 2750))
house.trace("handle", (905, 3410, 1025, 3620), title="Handle and its plate")

plot = Plot(210, 297)
view = house.fit(plot)
house.draw(view)
plot.comment("Edge of the kick board, by hand", id="kick-board")
plot.line(view(house.at(893, 4207)), view(house.at(1662, 4202)))
```

## API (`from x2cad import photo as p`)

| Call | Does |
| --- | --- |
| `photo = p.Photo(path, mm_per_px=1)` | Opens the photo. `mm_per_px` gives it a [real size](#real-size). |
| `photo.trace(id, (left, top, right, bottom), include=(), exclude=(), title=None)` | Traces what the box encloses. `include` and `exclude` are lists of points `(x, y)` that are part of it, or not. All are pixels of the whole photo, from its top left, as on the grid. Returns the outline as a [Shapely](https://shapely.readthedocs.io) geometry in model millimeters, with Y up. |
| `view = photo.fit(plot, scale=None, margin=15)` | A [drafting](../x2cad-drafting/SKILL.md) `View` with the traced parts in the middle of the page, as large as fits or at a scale such as `1 / 20`. Call it after the traces. |
| `photo.draw(view)` | Draws every outline with the current pen. Each part is a section with its `id`. Call it once. |
| `photo.at(x, y)` | The model point of a pixel. `view(photo.at(x, y))` is its place on the page, for lines that you draw by hand. |

## What to trace

- **Only what was asked.** "Just the main door" is the door, without the wall, the step or the lamp beside it. If the photo has two doors that could be the main one, ask the user.
- **Split it into what a person would name:** for a door its leaf, panels, glass, handle and letter box, and for a window its frame, panes and shutters. One outline alone is seldom a schematic. 5 to 15 parts are usual.
- **One box per part, tight around it**, a few pixels outside its edge. SAM looks at 1.5 times the box, so a part gets a finer outline from its own box than from that of the whole.
- **Draw thin lines by hand.** SAM finds areas, not lines. For grooves, glazing bars, joints and cables, read the ends off an enlarged grid, then use `plot.line` or `plot.spline` with `at`.
- **What hides a part cuts its outline.** A roof behind a tree ends at the leaves. Draw the hidden edge by hand only if the user wants the whole part, and tell them that it is a guess.

## Fix an outline

| Problem | Fix |
| --- | --- |
| It takes in a neighbor, or `WARNING: the outline goes 40 pixels past its box` | Tighten the box, or add an `exclude` point on the neighbor |
| It leaves out something of the part, such as the glass or the wall behind a handle | Add an `include` point on what is missing |
| It follows a molding or a shadow instead of the edge | Move that side of the box to the right edge. Then add an `exclude` point between both. |
| `WARNING: SAM is unsure of the outline` | Zoom in on it with `--photo-crop`. If it is wrong and points do not help, draw the part by hand. |
| `SAM found nothing in the box` | The box is in the wrong place. Check it on the grid. |
| Two parts share an edge, and it shows as a double line | Trace only one of them, and draw the rest of the other by hand |

After a fix, `draw` lists the sections that changed. If a part changed that you did not mean to change, undo that edit.

## Deliver

```sh
uv run x2cad to-svg out/front-door/front-door.hgl -o out/front-door/front-door.svg --page-size-mm 210 297
uv run x2cad to-dxf out/front-door/front-door.hgl -o out/front-door/front-door.dxf --layers sections
```

- Give the user the format they asked for, or SVG if they named none. Leave out `--page-size-mm` to crop the SVG to the drawing.
- `--layers sections` gives each part a DXF layer with its id, such as `leaf` or `handle`.
- For PNG, see [Deliver a PNG image](../x2cad-dsl/SKILL.md#deliver-a-png-image).
- Tell the user which parts you drew by hand, and which sizes are estimates.

## Real size

A photo has no size. If the user knows one length, or you can estimate it, such as a door leaf of about 2000 mm, divide it by its pixels, and draw at a standard scale:

```python
house = p.Photo(photo_path, mm_per_px=2000 / (4340 - 2355))
...
view = house.fit(plot, scale=1 / 10)
```

Then `to-dxf` with `--scale 1:10` writes the door 2000 mm high instead of 200.

The outline keeps the perspective of the photo, so sizes are right only near the length you measured, and only if the camera faced the part. Say so to the user. For a measured drawing, use the traced shapes as a guide and draw the part again with the [x2cad-drafting skill](../x2cad-drafting/SKILL.md).
