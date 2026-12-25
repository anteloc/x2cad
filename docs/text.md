# Text and labels

The converter uses Roboto from the `font-roboto` package on every machine.
Both writers turn glyphs into paths. A viewer can display the result without
the font installed. Keep the source if you need to search or edit the text.

## SVG to HP-GL/2

The [SVG ticket](../tests/fixtures/drawings/ticket.svg) uses accented characters, embedded
CSS, two weights, right and center anchors, and colored spans.

```sh
uv run x2cad to-hpgl tests/fixtures/drawings/ticket.svg -o ticket.hgl
uv run --extra preview x2cad compare tests/fixtures/drawings/ticket.svg ticket.hgl --dpi 254 --output-dir ticket
```

![SVG ticket and its plotted outlines](../artifacts/ticket.png)

HarfBuzz shapes left-to-right runs. FontTools extracts glyph contours.
The same [curve tolerance](curves.md), [fills and optional hatching](converting.md#solid-fills-and-hatching)
apply to letters and other paths. Detailed text can exceed a plotter’s
polygon memory. Use `--hatch-spacing-mm` for a device that needs pen strokes,
and check that the spacing and pen width leave small counters open.

| SVG input | Behavior |
| --- | --- |
| `<text>` and one level of `<tspan>` | Collapses whitespace, inherits presentation attributes and CSS, and applies the text element’s transform |
| `x`, `y`, `dx`, `dy` | One absolute length per attribute. An absolute span position starts a new anchored section |
| `text-anchor` | `start`, `middle` or `end`, based on the advance along the baseline |
| `font-size` | Absolute length or user units, default 16 user units |
| `font-family` | Always resolves to packaged Roboto. Convert lettering to paths in your editor first to preserve another typeface |
| `font-weight` and `font-style` | Normal, bold and steps of 100 from 100 to 900 mapped to available faces. Italic and oblique use italic faces |

Missing glyphs raise `UnsupportedFeatureError`. The profile excludes bidirectional
layout, text on a path, per-character position lists and downloadable fonts.

## HP-GL/2 to SVG

The [HPGL ticket](../tests/fixtures/drawings/labels.hgl) uses fixed character cells. It is
a separate input drawing. Both tickets have a 90 × 45 mm page.

```sh
uv run x2cad to-svg tests/fixtures/drawings/labels.hgl -o labels.svg --page-size-mm 90 45
uv run --extra preview x2cad compare tests/fixtures/drawings/labels.hgl labels.svg --page-size-mm 90 45 --dpi 254 --output-dir labels
```

![HPGL ticket and its reconstructed SVG paths](../artifacts/labels.png)

`LB` consumes ASCII through the next terminator, normally ETX (byte 3).
For example, `DT#;LBTICKET;0815#;` draws `TICKET;0815`. The semicolon inside
the label is literal. `DT#,0;` also prints the terminator. `DT;`, `IN;` and
`DF;` restore the default. An unterminated label raises `ConversionError`.

| Commands | Interpretation |
| --- | --- |
| `SI`, `SR` | Cell width and capital height in centimeters or as percentages of the P1–P2 spans. Negative values mirror the letters |
| `DI`, `DR` | Baseline direction from run and rise, absolute or relative to the P1–P2 spans |
| `LO` | Origins 1–9 use a three-by-three grid, 11–19 add one-third-cell offsets, and 21 uses the left baseline |
| `ES`, `SL` | Extra character and line spacing, and slant relative to the baseline |
| `CP` | Move by cells and lines. With no arguments, return to the margin and move down one line |

For relative metrics, set both scaling points with `IP` or supply a page size.
The default pitch is nine cells per inch, with a 2.69 mm capital height.
A line feed moves 1.5 capital heights before extra spacing. Labels handle
carriage return, line feed, backspace and an eight-cell tab.

Roboto fitted to these cells approximates a plotter font. The profile excludes
device font selection, alternate character sets and vertical text paths.
Placement, line spacing and origin offsets may differ on hardware.

## Verification

Conversion and preview share text layout. The [reference test](../tests/test_reference.py)
also renders the unmodified SVG with librsvg and the same Roboto files.
It checks the bounds of four text regions within two pixels at 254 DPI
(0.2 mm). The [geometry tests](../tests/test_text.py) check physical capital
height, pen position after labels, clipping and SVG round trips separately.
