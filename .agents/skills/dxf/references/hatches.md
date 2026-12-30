# HATCH

Use this to read or write filled regions: solid, pattern and gradient fills, and their boundaries. Everything is in `references/docs/ch06-entities-section-12-hatch.md`. HATCH is a class, so it has a CLASSES entry.

## Record outline

`100 AcDbHatch` carries, in this order:

1. 10/20/30 elevation point: X = Y = 0 and Z = elevation (OCS).
2. 210 extrusion.
3. 2 pattern name, 70 (1 solid, 0 pattern), 71 (1 associative).
4. **91 boundary-path count, then each path** (below).
5. 75 style: 0 normal (odd parity), 1 outer, 2 ignore.
6. 76 pattern type: 0 user, 1 predefined, 2 custom.
7. For pattern fills: 52 angle, 41 scale or spacing, 77 double.
8. **78 pattern-line count, then each line**.
9. 47 pixel size, then **98 seed-point count with 10/20 per seed**.
10. Optional gradient codes (450–470).

Codes that appear only for MPOLYGON (63, 73, 11, 99) are marked in the page.

## Boundary paths (repeat 91 times)

- **92** path flags (bits): 1 external, **2 polyline**, 4 derived, 8 textbox, 16 outermost. An external polyline loop has 92 = 3.
- **When bit 2 is set**, the path is polyline data:
  - **72 has-bulge**, 73 closed, 93 vertex count;
  - then per vertex 10/20 (OCS), and 42 bulge if 72 = 1.
- **Otherwise** the path is a list of edges: 93 edge count, then per edge **72 edge type** (1 line, 2 circular arc, 3 elliptic arc, 4 spline) and its data:

  | Edge | Codes |
  |---|---|
  | line | 10/20 start, 11/21 end |
  | arc | 10/20 center, 40 radius, 50/51 start/end angle, **73 counterclockwise** |
  | elliptic arc | 10/20 center, 11/21 major-axis end (relative), **40 minor axis as a fraction of the major**, 50/51, 73 counterclockwise |
  | spline | 94 degree, 73 rational, 74 periodic, 95/96 knot and control counts, 40 knots, 10/20 control points, 42 weights, 97 fit count with 11/21, 12/13 tangents |

- Then 97 source-object count with 330 handles (associative boundaries).
- **Pitfall:** code **72 means "has bulge" in a polyline path but "edge type" in an edge path**, and 73 changes meaning in the same way. Decide the meaning from bit 2 of 92 before you read on.
- Bulges follow the polyline rule: tan(θ/4), negative means clockwise.
- The page labels the elliptic minor axis "percentage of major axis length". Files store it as a ratio, so read it as a fraction. That reading is not in the manual.

## Pattern lines (repeat 78 times)

53 angle, 43/44 base point, 45/46 offset, 79 dash count with **49 per dash**. Pattern-line codes don't apply to solid fills.

## Gradients

450 is 0 for a solid fill and 1 for a gradient. **If 450 is present, then 451, 452, 453, 460, 461, 462 and 470 must all be present. If it is absent, none of them may appear.**

- 452: 0 two-color, 1 one-color. 453: color count (0 solid, 2 gradient).
- **460 angle in radians**, 461 shift, 462 tint, 470 name (default `LINEAR`).

## Rendering only the outline

Walk each path, convert edges and bulges to points, and close each loop. Fill with the 75 rule, or stroke the loops. The 98 seed points and the pattern data can be ignored.

## Source docs

- `references/docs/ch06-entities-section-12-hatch.md`
