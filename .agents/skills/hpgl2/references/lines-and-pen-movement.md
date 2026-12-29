# Lines and Pen Movement: PA, PR, PU, PD, PE

Use these for any polyline or path. `PA`/`PR` set absolute or relative mode, `PU`/`PD` decide whether moves draw, and `PE` packs all of it into a compact stream. The group overview is `references/docs/ch20-the-vector-group-00-overview.md`, and a first example is in `references/docs/ch20-the-vector-group-01-drawing-lines.md`.

## The four plain commands

| Command | Without parameters | With `X,Y` pairs |
|---|---|---|
| `PA` | absolute mode from now on | move or draw to each absolute point (pen state decides) |
| `PR` | relative mode from now on | move or draw by each increment from the previous point |
| `PD` | lower the pen | draw to each point, in the current `PA`/`PR` mode |
| `PU` | raise the pen | move to each point without drawing |

- All coordinates are in **current units**, from −2^30 to 2^30 − 1.
- An odd count drops the last unmatched X.
- In symbol mode (`SM`) they draw the symbol at each point. In polygon mode (`PM`) the points go into the polygon buffer.
- The mode **persists**. `PD`/`PU` coordinates follow the last `PA` or `PR`, absolute by default. Send `PA` or `PR` explicitly when you mix code paths.
- Typical start: `IN;SP1;PU x0,y0;PD x1,y1,x2,y2...;PU;`. Without `SP` nothing prints.
- Every pen down marks a dot at the current point. If the pen is already down when `CI`, `EA` or another shape command lowers it, the extra dot shows, so send `PU` first.
- If the pen position leaves the extended range of `PR`/`PE` (±2^30 plotter units), plotting is ignored until an absolute `PA` or `PE` point is back in range.
- Syntax pages: `references/docs/ch20-the-vector-group-11-pa-plot-absolute.md`, `references/docs/ch20-the-vector-group-14-pr-plot-relative.md`, `references/docs/ch20-the-vector-group-12-pd-pen-down.md` and `references/docs/ch20-the-vector-group-15-pu-pen-up.md`.

## `PE`: Polyline Encoded

`PE [flag[value]]|coord_pair...;` packs `PA`, `PR`, `PU`, `PD` and `SP` together.

- **No commas.** Values terminate themselves. **End with `;`**, because the next mnemonic does not terminate it.
- Points are **relative** unless preceded by `=`. Every point draws unless preceded by `<` (pen up).
- After `PE`, the previous `PA`/`PR` mode comes back. The pen stays up if the last move was pen up, and down otherwise.
- `PE;` alone only updates the label carriage return point.

| Flag | Meaning |
|---|---|
| `:` | the next value is a pen number (0 or 1). Ignored in polygon mode |
| `<` | pen up for the next pair. Follow it with a relative (0,0) move so the next points draw |
| `>` | the next value is the number of fractional **binary** bits (−26 to 26, default 0) |
| `=` | the next pair is absolute |
| `7` | 7-bit mode: base 32 for the rest of the command (use it when the link needs parity) |

Flags are plain ASCII, and their eighth bit is ignored. Flag values are encoded like coordinates.

### Encoding one number

1. Fractional data only: n = round(decimal places × 3.33) bits, then x = round(x × 2^n).
2. Sign bit: x ≥ 0 gives 2x, and x < 0 gives 2|x| + 1.
3. Emit base-64 digits **least significant first**. Each lower digit d is byte 63 + d (63–126). The last, most significant digit d is byte 191 + d (191–254) and ends the number. In base 32 the ranges are 63–94 and 95–126. A one-digit number is a terminator alone.

```python
def pe_number(value, base=64, frac_bits=0):
    n = round(value * 2 ** frac_bits)
    n = 2 * n if n >= 0 else 2 * abs(n) + 1
    out = []
    while n >= base:
        out.append(63 + n % base)
        n //= base
    out.append((191 if base == 64 else 95) + n)
    return bytes(out)
```

Check it against the manual: 10,525 becomes 21,050, which encodes as bytes 121, 71, 196 in base 64 and 89, 80, 115 in base 32. `pe_number(0)` is byte 191.

### Pitfalls

- After a label or any command that moves the pen, your program no longer knows where the pen is. Keep a `lost` flag: set it at start-up and after labels, then send `=` before the **first** pair of the next `PE` only.
- Scale drawings to integer user-units and stay relative to get the smallest data.
- In the manual's BASIC encoder, lines 180, 190 and 210 lost their `>=` and `\` symbols. The erratum below the listing gives them.

Everything is in `references/docs/ch20-the-vector-group-13-pe-polyline-encoded.md`: Table 20-24 (encoding steps), Table 20-25 (character ranges), the worked base-64/32 example and the BASIC program.

## Source docs

- `references/docs/ch20-the-vector-group-00-overview.md`
- `references/docs/ch20-the-vector-group-01-drawing-lines.md`
- `references/docs/ch20-the-vector-group-11-pa-plot-absolute.md`
- `references/docs/ch20-the-vector-group-12-pd-pen-down.md`
- `references/docs/ch20-the-vector-group-14-pr-plot-relative.md`
- `references/docs/ch20-the-vector-group-15-pu-pen-up.md`
- `references/docs/ch20-the-vector-group-13-pe-polyline-encoded.md`
