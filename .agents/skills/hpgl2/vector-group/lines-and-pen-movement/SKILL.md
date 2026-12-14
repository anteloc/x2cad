---
name: lines-and-pen-movement
description: 'HP-GL/2 line drawing and pen movement: PA plot absolute, PR plot relative, PD pen down and PU pen up with coordinate lists, and PE polyline encoded (flags : < > = 7, base 64 and base 32 number encoding, fractional bits, 60-70% data savings) with an encoder implementation. Use to output polylines or paths, move the pen without drawing, or compress coordinate streams.'
---

# Lines and Pen Movement: PA, PR, PD, PU, PE

Move the pen and draw straight lines. `PA`/`PR` choose absolute or relative coordinates, `PU`/`PD` choose whether moves draw, and `PE` packs all of that into a compact encoded stream. Use these for any polyline or path output. Curves are in [circles-arcs-and-curves](../circles-arcs-and-curves/SKILL.md); pen concepts in [coordinate-system](../../coordinate-system/SKILL.md).

## Drawing lines

Lines are drawn with `PD` and a series of coordinate pairs (absolute or relative). Only the part inside the effective window is drawn. Example:

```text
<Esc>E<Esc>%0B
IN;SP1;                  select a pen: nothing prints without SP
PA0,0;                   absolute plotting, start at (0,0)
PD2500,0,0,1500,0,0;     pen down, draw (0,0)-(2500,0)-(0,1500)-(0,0)
<Esc>%0A<Esc>E
```

Lines on the window border (here the lines at X=0 and Y=0) are clipped to half the pen width.

## Commands

| Command | Syntax | Notes |
|---|---|---|
| `PA` Plot Absolute | `PA X,Y[,...][;]` or `PA[;]` | no parameters: absolute plotting for later commands. Pairs: move (pen up) or draw (pen down) to each point in order with current width, type, attributes |
| `PR` Plot Relative | `PR X,Y[,...][;]` or `PR[;]` | no parameters: relative plotting. Each pair is an increment from the **previous** point |
| `PD` Pen Down | `PD [X,Y[,...]][;]` | no parameters: lower the pen. Pairs: draw to each point; coordinates are absolute or relative depending on the last `PA`/`PR` (default absolute) |
| `PU` Pen Up | `PU [X,Y[,...]][;]` | no parameters: raise the pen (later commands do not draw unless they have an automatic pen down). Pairs: move to each point without drawing |

Parameter table for all four: X,Y coordinates/increments, **current units**, range -2^30 to 2^30 - 1, no default. `PR` and `PE` have extended range -2^30 to 2^30 - 1 plotter units; if the pen position leaves that range the printer ignores commands until an absolute `PA` or `PE` coordinate within range.

Common rules:

- In **symbol mode** (`SM`) these commands draw the symbol at each point; in **polygon mode** (`PM`) the coordinates enter the polygon buffer.
- An odd number of coordinates ignores the last unmatched one.
- `PA`/`PR` set a mode that stays in effect: send `PA` or `PR` before using `PD`/`PU` with coordinates if you rely on one.
- Always send `SP` first: the pen must be selected for anything to print.

Example with relative plotting:

```text
IN;SP1;PA10,10;PD;PR2500,0,-2500,1500,0,-1500;
```

## `PE`: Polyline Encoded

Packs `PA`, `PR`, `PU`, `PD` and `SP` into an encoded stream to shrink the file and transmission time (notably on RS-232-C).

```text
PE [flag[value]]|coord_pair ... [flag[value]]|coord_pair ;
PE;
```

- **No commas anywhere**: values are self-terminating. **PE must be terminated with a semicolon** (the next mnemonic letter does not work).
- Coordinates are **relative** by default unless preceded by the `=` flag; relative integer coordinates give the smallest data. Scale drawings to use integer coordinates and relative mode. After `PE`, the previous plotting mode (absolute or relative) is restored.
- All points are drawn pen down unless a pen-up flag precedes the pair. If the last move is pen up the pen stays up, otherwise it stays down.
- Values are base 64 (default, 8 bit data) or base 32 (7-bit mode). In parameter data, spaces, DEL, control characters and bytes 128-160 and 255 are ignored.
- `PE;` alone only updates the Carriage Return point and leaves pen location and state unchanged.
- In symbol mode `PE` draws symbols; in polygon mode it adds points to the polygon buffer; `SP` inside `PE` is ignored in polygon mode.

| Flag | Meaning | Value |
|---|---|---|
| `:` | Select Pen | the following encoded value is the pen number (0 to 1; defaults to the current pen) |
| `<` | Pen Up | raises the pen and moves to the following coordinate pair (everything else is pen down). Always follow it with a relative move (0,0) so the next coordinates draw |
| `>` | Fractional data | the following encoded value is the number of fractional **binary** bits in the data (range -26 to 26; default 0) |
| `=` | Absolute | the next point is absolute |
| `7` | 7-bit mode | all later values use base 32 and eighth bits are ignored for the rest of the command (use when the link needs a parity bit) |

The eighth bit of a flag is ignored (61 and 189 both mean `=`). Flag values are encoded exactly like coordinates.

### Encoding a number

1. If using fractional data: `n = round(decimal_places x 3.33)` bits; `x = x * 2^n`. Round to an integer.
2. Set the sign bit: `x >= 0` gives `2*x`; `x < 0` gives `2*abs(x) + 1`.
3. Write `x` in base 64 (or base 32). Output digits **least significant first**; each non-final digit `d` is the character `63 + d`; the **most significant digit terminates** the number and is encoded as `191 + d` (base 64, characters 191-254) or `95 + d` (base 32, characters 95-126). Non-terminator ranges: base 64 characters 63-126, base 32 characters 63-94. A one-digit number is a terminator.

```python
def pe_number(value, base=64, frac_bits=0):
    n = round(value * 2 ** frac_bits)
    n = 2 * n if n >= 0 else 2 * abs(n) + 1       # sign bit
    out = []
    while n >= base:
        out.append(63 + n % base)                 # digit, least significant first
        n //= base
    out.append((191 if base == 64 else 95) + n)   # terminator digit
    return bytes(out)
```

Check against the manual's worked example: the integer 10,525 gives 21,050 after the sign bit; in base 64 that is digits 58, 8, 5, so bytes 121, 71, 196; in base 32 digits 26, 17, 20, so bytes 89, 80, 115. (The manual's prose computes `82.83 x 2^7` as 10,525.42, but the encoded digits it shows are those of 10,525.) `pe_number(0)` is byte 191 and `pe_number(-1)` is byte 194 in base 64.

Optimization hints: `n DIV 64` is a 6-bit right shift and `n MOD 64` is `n AND 63`.

### Tracking pen location with `PE`

After a label (or any command that updates the pen location) your program no longer knows the pen position, because the default is relative. Keep a flag `lost`: set it true at program start and after labels; when true at the start of a `PE`, send `=` before the **first** coordinate pair only, then clear it.

Manual example (BASIC) converts relative reals to base 64: `IN;SC1,20,1,20,1;SP1;PU5,5;` then `PE>` plus the encoded fractional-bit count, then each coordinate encoded as above, a `;`, and back to PCL.

## Source docs

Verbatim copies, for details not covered above:

- [ch20-the-vector-group/01-drawing-lines.md](references/ch20-the-vector-group-01-drawing-lines.md)
- [ch20-the-vector-group/11-pa-plot-absolute.md](references/ch20-the-vector-group-11-pa-plot-absolute.md)
- [ch20-the-vector-group/12-pd-pen-down.md](references/ch20-the-vector-group-12-pd-pen-down.md)
- [ch20-the-vector-group/13-pe-polyline-encoded.md](references/ch20-the-vector-group-13-pe-polyline-encoded.md)
- [ch20-the-vector-group/14-pr-plot-relative.md](references/ch20-the-vector-group-14-pr-plot-relative.md)
- [ch20-the-vector-group/15-u-pen-up.md](references/ch20-the-vector-group-15-u-pen-up.md)
