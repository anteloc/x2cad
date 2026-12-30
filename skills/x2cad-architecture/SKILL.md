---
name: x2cad-architecture
description: Design conceptual floor plans, elevations, sections and coordinated building sheets. Use for architectural drawings, room layouts, museums and multi-storey plans in x2cad.
---

# Draw a building

For an existing building measured from photographs, first follow schematics from photos in `x2cad-photo`. For a brick model use `x2cad-bricks`.

## Start with a complete set

```sh
uv run x2cad init museum --template building
uv run x2cad draw out/museum/*.py --check
uv run x2cad draw out/museum/museum.py --draft
```

Choose `plan` for a single floor. For existing work edit the script directly. The building starter creates three levels, a section and an elevation sheet. Edit `building_set/__init__.py` once for shared geometry. Each small sheet script selects its sheet number. Adjust titles, the dispatch in `sheet` and the scripts together when changing the count.

1. Establish the brief, orientation, gross floor area, site constraints, floor heights and main circulation. Distinguish gross floor area from the sum of clear rooms. Declare unknowns as assumptions.
2. Set dimensions in model millimeters and scale as a fraction. The starter uses 50000 by 40000 over three floors for 6000 m2 gross at 1:200. Reserve sheet space for labels, dimensions and the title block.
3. Lay out exterior walls, entrances, vertical circulation and structure. Put repeating geometry in one function. Draw distinct rooms and connections on each floor. Reuse shared openings and levels in elevations and cuts.

## Geometry

`Building(width, depth, heights)` stores a rectangular footprint and floor-to-floor heights. `model.levels` includes the base and roof. `Plan(plot, origin, scale)` is a drafting view. The origin is a sheet point in millimeters, with Y up.

```python
from x2cad import Plot
from x2cad.architecture import Opening, Plan

plot = Plot(210, 148)
view = Plan(plot, (30, 25), 1/100)
plot.comment("South wall", id="south")
view.wall((0, 0), (12000, 0), openings=[Opening(1200, 900), Opening(4000, 3200, "window")])
```

Wall coordinates are centerlines. Offsets run from the start to the first jamb. Choose door, double, window or gap. Swing +1 opens left looking along the wall. Use `room(name, corner, size)` with clear dimensions for rectangular room areas. Use `stairs(corner, size, steps, landing=...)` for a symbolic flight rising along +Y and `columns(origin, columns, rows, pitch)` for a grid.

## Finish

Inspect one draft before propagating a layout. Check door swings, circulation, stair alignment, floor areas, section heights, facade openings and label collisions on every sheet. Change shared rules once. If two edits fail, simplify the problem area. Keep completed sheets.

Run `uv run x2cad draw out/museum/*.py --final` and inspect each PNG. State any unresolved assumptions. Treat the result as a concept unless independently validated for construction. See `x2cad-drafting` for additional symbols and dimensions.
