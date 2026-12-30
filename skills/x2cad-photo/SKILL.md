---
name: x2cad-photo
description: Trace, outline or measure a single photograph with x2cad and SAM 2.1. Start here for schematics from photos and documents, including source review before a multi-photo survey.
---

# Work from photos

For a literal trace keep the image perspective and go to the tracing procedure. For a schematic or dimensioned drawing start below. The photo extra handles local processing. The first SAM trace downloads weights if absent. See setup in `x2cad-dsl` for missing dependencies.

## Schematics from photos

1. **Collect every source.** Use all photographs, manuals, plans, notes and data sheets. If none gives sizes, look up published dimensions by model, preferably from the maker. Never upload a photo. Use source pages for facts only. If sizes remain unknown, identify an estimated reference. Published sizes take priority. State the scale source on the drawing.
2. **Describe the subject very thoroughly before outlining anything.** Inspect every whole photo and enlarged areas. Write `description.md` in the drawing folder, first per photo, then for the whole subject part by part. Record location, shape, connections, shared edges, endpoints, smooth continuations, foreground order, gaps, folds, material boundaries, real edges and hidden, cropped or edge-on areas.
3. **Outline every photo separately.** Keep one script per photo with reusable pixel data and consistent part IDs. Inspect each overlay against its source.
4. **Compare all outlines and the description.** Record the best source for each feature, conflicts, occlusions and missing information in the description. For one view use the clearest photo for measurement and the others to complete detail. For several views continue with `x2cad-survey`.
5. **Draft from all evidence.** Use the outlines for position, documents for dimensions and description for relationships. Trim, extend or redraw shared edges. Verify each part against the description, every source and every view.

## Trace and check

```sh
uv run x2cad init door --template photo
uv run x2cad photo-grid out/door/inputs/side.png -o out/door/grid.png
uv run x2cad draw out/door/door.py --draft
```

For calibration use `measured`. These starters supply synthetic targets for practice. Replace their inputs and marks with the user's originals and your own measurements. Keep uncropped images for calibration. Read [measurement](references/measurement.md) for depth and camera marks or [scale](references/scale.md) for a flat target.

Use whole-image pixels from top left. Give `photo.trace("leaf", (left, top, right, bottom))` a tight box. For a misplaced edge add include or exclude points with the same crop. Try `refine=True` to update the initial mask with corrective points or `candidates=True` to select the highest scoring candidate. Inspect the overlay. Scores alone cannot establish accuracy. After two unsuccessful corrections draw that edge with `photo.line`. Repeat a pixel for a corner.

Keep unchanged inputs stable to reuse masks, crop features and calibration. Use `draw --check --timings` for numerical checks and `--draft --photo-crop LEFT TOP RIGHT BOTTOM` for local inspection. See [tracing methods](references/tracing.md) for detailed controls.

## Deliver

Use `draw --final` for the page PNG. For SVG run `uv run x2cad to-svg out/door/door.hgl -o out/door/door.svg`. For DXF use `to-dxf` and `--layers sections`. Deliver the requested format or SVG by default. Identify manual edits and distinguish published, measured and estimated sizes.
