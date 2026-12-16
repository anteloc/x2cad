---
name: hatches
description: 'DXF group codes for the HATCH entity: solid, pattern and gradient fills, boundary paths made of polylines or line, arc, ellipse and spline edges, pattern definition lines, seed points and styles. Use when reading or writing hatched or filled regions in a DXF file, or extracting hatch outlines.'
---

# HATCH

Group codes of the HATCH entity: pattern or solid or gradient fill, its boundary paths (polyline or edge lists), pattern definition lines and seed points. Use it to read or write filled regions. HATCH is a registered class in the CLASSES section (see [header-and-classes](../../header-and-classes/SKILL.md)); the codes also apply to MPOLYGON where noted. Common entity codes are in [entities](../SKILL.md).

## Header

`100 AcDbHatch`.

| Code | Meaning |
|---|---|
| 10, 20, 30 | elevation point (OCS): X and Y are 0, Z is the elevation |
| 210, 220, 230 | extrusion direction (optional, default 0,0,1) |
| 2 | hatch pattern name |
| 70 | solid fill flag: 1 solid fill, 0 pattern fill (MPOLYGON: the version) |
| 63 | MPOLYGON only: pattern fill color as ACI |
| 71 | associativity flag: 1 associative, 0 not (MPOLYGON: solid-fill flag) |
| 91 | number of boundary paths (loops) |
| (path data) | boundary path data, repeated per 91, see below |
| 75 | hatch style: 0 hatch odd-parity area (Normal), 1 outermost area only (Outer), 2 through the entire area (Ignore) |
| 76 | pattern type: 0 user-defined, 1 predefined, 2 custom |
| 52 | pattern angle (pattern fill only) |
| 41 | pattern scale or spacing (pattern fill only) |
| 73 | MPOLYGON only: boundary annotation flag |
| 77 | pattern double flag (pattern fill only): 0 not double, 1 double |
| 78 | number of pattern definition lines |
| (pattern data) | repeated per 78, see below |
| 47 | pixel size for intersection and ray casting density (associative hatches and flood-method hatches) |
| 98 | number of seed points |
| 11 | MPOLYGON only: offset vector |
| 99 | MPOLYGON only: number of degenerate boundary paths |
| 10, 20 | seed point (OCS), repeated per 98 |

### Solid and gradient fill

Code **450** distinguishes solid hatch (0) from gradient (1); it is optional, but if present then 451, 452, 453, 460, 461, 462 and 470 **must** all be present (for a solid hatch their values are ignored but must exist), and if absent none of them may appear.

| Code | Meaning |
|---|---|
| 450 | 0 solid hatch, 1 gradient |
| 451 | zero (reserved) |
| 452 | how colors were defined (dialog use): 0 two-color gradient, 1 single-color gradient |
| 453 | number of colors: 0 solid hatch, 2 gradient |
| 460 | gradient rotation angle in **radians** (default 0) |
| 461 | gradient definition, "Centered" option: each gradient has a shifted and an unshifted definition; the value is the blend, 0.0 only unshifted and 1.0 only shifted |
| 462 | color tint, 0.0 to 1.0 (default 0); effective when 452 is 1 |
| 463 | reserved: 0 first value, 1 second value |
| 470 | gradient name string (default `LINEAR`) |

## Boundary path data (repeated per code 91)

Each loop is one path of one or more segments:

| Code | Meaning |
|---|---|
| 92 | boundary path type flag (bit coded): 0 default, 1 external, 2 polyline, 4 derived, 8 textbox, 16 outermost |
| (polyline data) | only if bit 2 of 92 is set (see below) |
| 93 | number of edges in this path (non-polyline only) |
| 72 | edge type (non-polyline only): 1 line, 2 circular arc, 3 elliptic arc, 4 spline |
| (edge data) | repeated per 93 |
| 97 | number of source boundary objects |
| 330 | reference to a source boundary object, repeated per 97 |

**Polyline boundary:** `72` has-bulge flag; `73` is-closed flag; `93` number of vertices; per vertex `10, 20` (OCS) and, if bulge, `42` (default 0).

**Line edge:** `10, 20` start; `11, 21` end (OCS).

**Circular arc edge:** `10, 20` center; `40` radius; `50` start angle; `51` end angle; `73` is-counterclockwise flag.

**Elliptic arc edge:** `10, 20` center; `11, 21` major axis endpoint relative to the center; `40` length of the minor axis (as a percentage of the major axis length); `50` start angle; `51` end angle; `73` is-counterclockwise flag.

**Spline edge:** `94` degree; `73` rational; `74` periodic; `95` number of knots; `96` number of control points; `40` knot values (per knot); `10, 20` control points; `42` weights (optional, default 1); `97` number of fit data; `11, 21` fit data (OCS); `12, 22` start tangent; `13, 23` end tangent.

## Pattern data (repeated per code 78, one set per pattern definition line)

`53` line angle; `43`, `44` line base point X and Y; `45`, `46` line offset X and Y; `79` number of dash length items; `49` dash length, repeated per 79.

## Reading notes

An external polyline boundary has `92` = 3 (external + polyline). Associative hatches reference their boundary objects through 330 (97 counts them). A renderer that only wants the outline should read each path, convert its edges (lines, arcs, ellipse arcs, splines, bulged polyline segments) to points, and ignore the pattern data.

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/12-hatch.md](references/ch06-entities-section-12-hatch.md)
