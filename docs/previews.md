# Render and compare drawings

Previews need the `preview` extra. SVG previews also need the native Cairo library.

## Install Cairo

Install CairoSVG's native Cairo library with `brew install cairo` on macOS or
`sudo apt-get install libcairo2` on Debian or Ubuntu. For other platforms,
see the [CairoSVG instructions](https://cairosvg.org/documentation/).
The other preview dependencies come with the `preview` extra.

The renderer checks the default Homebrew library directory on Apple Silicon.
If macOS still cannot find Cairo, set the search path in your shell.

```sh
export DYLD_FALLBACK_LIBRARY_PATH="$(brew --prefix)/lib${DYLD_FALLBACK_LIBRARY_PATH:+:$DYLD_FALLBACK_LIBRARY_PATH}"
```

## Render and compare

Use `render` for one PNG or `compare` to pair HPGL with SVG or DXF.
Put the original file first.

```sh
uv run --extra preview x2cad render tests/fixtures/drawings/line-art.svg -o before.png
uv run --extra preview x2cad render tests/fixtures/drawings/line-art.hgl -o after.png --page-size-mm 60 40
uv run --extra preview x2cad compare tests/fixtures/drawings/line-art.svg tests/fixtures/drawings/line-art.hgl --output-dir comparison
uv run --extra preview x2cad compare tests/fixtures/drawings/line-art.hgl tests/fixtures/drawings/roundtrip.svg --page-size-mm 60 40 --output-dir reverse-comparison
```

Previews default to 300 DPI. Use `--dpi` to change resolution and `--grid-mm 10`
to draw a labeled millimeter grid under the drawing. The HPGL and DXF previews
use separate ezdxf interpreters and draw with PyMuPDF. CairoSVG renders the SVG.
All three use a white background.

`compare` writes six files to the output directory.

| File | Purpose |
| --- | --- |
| `before.png`, `after.png` | Rendered input and output on the same physical frame |
| `side-by-side.png` | Labeled comparison |
| `overlay.png` | Before-only ink is magenta, after-only ink is cyan, overlap is blue |
| `difference.png` | Absolute pixel differences. Black means identical pixels. |
| `report.json` | Physical frame, source bounds, pixel size, versions, and difference fraction |

The source determines the comparison frame unless `--page-size-mm` is supplied.
For HPGL sources with a self-contained scale and no page size, the visible
drawing bounds define the expected fit-to-drawing translation. An explicit
page is anchored at the lower left. Its dimensions also determine the default
scaling points and rotation offsets for HPGL.

Use pixel differences to locate changes. Stroke appearance and antialiasing can
differ between renderers even when coordinates match. Tests check coordinates
separately. For pages above 64 million pixels, lower the DPI.
