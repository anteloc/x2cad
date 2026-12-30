---
name: x2cad-dsl
description: Draw or edit illustrations, patterns, schematics and pen plots with Python Plot scripts. Use for HP-GL/2 drawing, PNG output, preview warnings and editing named sections.
---

# Draw with Python

Choose one starting point. For scale drawings use `x2cad-drafting`, for floor plans `x2cad-architecture`, for LEGO `x2cad-bricks`, and for supplied photographs `x2cad-photo`. Open only the relevant guide.

## The loop

For new work choose `illustration`, `pattern` or `schematic`. Use a fresh lowercase name with hyphens. When editing an existing script, keep its structure and skip initialization.

```sh
uv run x2cad init hills --template illustration
uv run x2cad draw out/hills/hills.py --draft
```

1. Adapt the starter to the subject. Make a recognizable complete silhouette first. Share coordinates at joints, loop over repeats and give distinct parts stable IDs. Include only requested features.
2. Run `draw --check` to validate without writing output. For a first visual pass go straight to `--draft`. It includes validation and writes HPGL and a PNG up to 1500 pixels on the long side. Use the plain command when a millimeter grid or an independent preview will help.
3. Inspect the preview against the request. Fix clipped ink, missing details, line crossings and illegible text. Use `--json` for complete diagnostics or `--timings` to locate slow stages. Pass multiple trusted scripts to one draw command to share startup costs.
4. After two attempts without improvement, simplify the failing part or change technique. Keep completed work. Finish once the request is met and warnings are resolved or explained.

The script assigns a `Plot` to `plot`. Units are millimeters from bottom left, X right and Y up.

```python
from x2cad import Plot

plot = Plot(120, 80)
plot.comment("Dial", id="dial")
plot.pen(1, width=0.4)
plot.circle((60, 40), 30)
plot.line((60, 40), (75, 58))
```

See [Plot methods](references/plot.md) for curves, fills, line types and text. Do not copy previous work from out/ or gallery/.

## Fix one part at a time

Find the named section in the source and edit that function. Inspect only the changed area when possible.

```sh
uv run x2cad sections render out/hills/hills.hgl -s sun --isolate -o out/hills/sun.png
```

See [sections](references/sections.md) for selection, extraction, replacement and differences. Raw streams can depend on previous pen positions.

## Deliver a PNG image

Run `uv run x2cad draw out/hills/hills.py --final` for a page with margins and a 3000 pixel long edge. Inspect the delivered image. See [custom output](references/images.md) for exact sizes, cropping and DPI. Keep the script and deliverables together.

## Set up

If a dependency is missing, see [installation and extra sizes](references/setup.md). Describe what is needed and get authorization before installing.
