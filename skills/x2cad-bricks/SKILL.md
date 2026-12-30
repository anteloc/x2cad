---
name: x2cad-bricks
description: Create LEGO and Technic schematics from real LDraw parts or supplied LDR and MPD files. Use for brick builds, layer plans, stud grids, gears, elevations, sections and parts lists.
---

# Draw a LEGO schematic

Use one build for every view. Prioritize a clear schematic and fix obvious geometry and stability issues that are easy to correct. Write LDraw files only if requested.

## Choose a starter

```sh
uv run x2cad init tower --template bricks
uv run x2cad draw out/tower/tower.py --draft
```

Choose `steps` for cumulative layer views or `mechanism` for a gear train. For existing work keep the original script. The bricks extra and an LDraw parts library are required. If lookup fails, check `LDRAWDIR` and setup in `x2cad-dsl`. Use `uv run x2cad parts 3001` for part dimensions.

## Place and draw

```python
from x2cad import Plot, bricks as b, drafting as d
from x2cad.geometry import Frame

parts = [b.part("3001", (0, -24, 0), "red")]
plot = Plot(420, 210)
d.pens(plot)
for name, view in zip(("Front", "Top"), b.layout(plot, Frame(20, 20, 380, 170), parts)):
    plot.comment(name)
    view.draw(parts)
```

- Work in LDU. X points right, Y down, Z back. A stud pitch is 20, a brick is 24 high and a plate is 8. Origins are typically top centers excluding studs. The first course starts at Y = -24 and the second at -48.
- The sheet, offsets and text heights are in millimeters. `b.layout` fits a row of views at one scale. Draw the main outline before adding item numbers or small details. Hide studs with `studs=False` on crowded drafts.
- Group parts by course or function. Reuse the same tuples and viewing direction when adding detail so projected scenes can be reused. For imported models, sections, grids and numbering open [build methods](references/build.md). For scale, gear spacing, common part numbers and worked examples open [parts and recipes](references/parts.md).

## Finish

Use `b.check(plot, parts)` and `draw --check` for quick feedback. Inspect the draft for alignment, obvious gaps, unsupported pieces, clipped parts lists and readable dimensions. Correct shared offsets once. After two failed fixes simplify the affected detail. Keep the requested views and explain remaining uncertainties.

For HPGL and a page PNG run `uv run x2cad draw out/tower/tower.py --final`. Inspect the delivered sheet. Report any unverified mechanical assumptions.
