---
name: x2cad-drafting
description: Draw dimensioned engineering sheets for parts, assemblies and general arrangements. Use for title blocks, scaled views, dimensions, leaders, sections or projections from build123d solids.
---

# Engineering sheets

For building plans use `x2cad-architecture`. For photos first follow schematics from photos in `x2cad-photo`. For LEGO use `x2cad-bricks`.

## Start with one view

```sh
uv run x2cad init plate --template component
uv run x2cad draw out/plate/plate.py --draft
```

Choose `assembly` instead for a build123d model. It needs the cad extra. See setup in `x2cad-dsl` if dependencies are missing. Edit an existing script in place.

Record the known dimensions, choose a page and reserve margins for dimensions. Establish overall shape and datum lines before adding details. Generate all views from common dimensions. A minimal scaled view looks like this.

```python
from x2cad import drafting as d

plot, area = d.SheetSet("COVER", ("Front",), scale=2).new(1)
v = d.fit(plot, area, (0, 0, 80, 40), scale=2)
plot.comment("Outline", id="outline")
plot.rect(v(0, 0), (v.length(80), v.length(40)))
v.linear((0, 0), (80, 0), -12)
```

- Model dimensions are millimeters. `v(x,y)` maps points to the sheet. Text sizes and dimension offsets stay in sheet millimeters. Use `1/20` for 1:20.
- `SheetSet.new(number)` returns a framed sheet and clear area above the title. `d.cells(area, columns, rows, gap=10)` gives frames in reading order. `d.fit` accepts model bounds (left, bottom, right, top) and selects a standard scale if omitted. Match the title block to the actual scale.
- Use `d.array(origin, columns, rows, pitch)` for repeated features and `d.label(plot, frame, text)` for centered text. Keep the printed size readable.
- Use [drafting methods](references/drawing.md) for dimensions, callouts, line weights and symbols. For hidden lines and hatched cuts open only [CAD projections](references/cad.md).

## Verify and deliver

Give each view a section ID. Use `draw --check` for numerical changes and `--draft` to inspect. Confirm matching projections, units, scale, legible dimensions and room for leaders. Fix a repeated collision in its placement rule. After two unsuccessful local edits change the arrangement or the sheet size. Avoid rebuilding unaffected geometry.

Finish with `uv run x2cad draw out/plate/plate.py --final` for HPGL and PNG. Check the delivered page, identify assumptions and distinguish estimated dimensions. See custom PNG output in `x2cad-dsl` only if needed.
