---
name: x2cad-survey
description: Recover dimensions and shared 3D geometry from multiple photos of one subject. Use for measured orthographic side, end and top drawings from matching landmarks and outlines.
---

# Measure from several photos

First follow schematics from photos in `x2cad-photo`. Complete the thorough description, separate outlines with overlays and comparison of all sources before combining them. For a single photo stay with the photo skill.

## Start with a working survey

```sh
uv run x2cad init frame --template survey
uv run x2cad draw out/frame/frame.py --draft
```

The starter uses three synthetic wireframe photos and measured corner pixels. Adapt the script and replace the example inputs, importing existing outline data. Keep corresponding names consistent. If the photo extra is missing see setup in `x2cad-dsl`.

1. Give `Survey(folder, photos)` a mapping of names to (filename, angle). Use 0 for the main side, 90 for its right end and -90 for its left. X points right, Y towards the main camera and Z up. Positions are millimeters.
2. Choose 15 to 30 well-spread landmarks when possible, each visible in at least two photos. Use at least four per photo. Pass `solve` matching pixels, known ground and symmetry constraints, an origin and a reliable distance. Verify crosses against projected circles before adding details. Check scale and the reported uncertainty.
3. Use `line` for corresponding outlines, `trace` for segmentation and `put` for known 3D points. Repeat a point for a corner. Work from the clearest image first. Draw each view from the same geometry, foreground first. See [survey methods](references/survey.md) for constraints, matching and visibility.
4. Keep camera inputs stable while fixing one part. Use `draw --check --timings` to see reuse of the camera solution and line matches. Limit an inspection to one overlay with `--draft --photo side`. Check the part on the remaining photos too. After two failed corrections, use a known surface or a simpler manual line and disclose uncertainty.

## Finish

Inspect every projection and overlay. Check that lines join or disappear behind the right part, curves run smoothly and each view agrees with the description. Resolve or explain warnings. Preserve completed geometry.

Run `uv run x2cad draw out/frame/frame.py --final`. For other formats see delivery in `x2cad-photo`. When exporting a real-size DXF specify the actual scale, such as `--scale 1:5`. Report the scale source, residuals, measurement uncertainty and estimated or hand-drawn details.
