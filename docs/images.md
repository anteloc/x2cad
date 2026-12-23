# PNG images

`to-img` converts an SVG, DXF or HPGL drawing to a PNG image on a white background.
By default the longer side has 3000 pixels, whether the drawing is a 6 mm icon or
the plan of a 12 m wall. It needs the `preview` extra, and SVG input also needs
[Cairo](../README.md#render-and-compare). Run these commands from a checkout.

```sh
uv run --extra preview x2cad to-img tests/fixtures/drawings/compass.svg -o compass.png
uv run --extra preview x2cad to-img tests/fixtures/drawings/plate.dxf -o plate.png --width-px 1200
uv run --extra preview x2cad to-img tests/fixtures/drawings/drafting.hgl -o shaft.png --page-size-mm 420 297
```

## Size and scale

| Options | Image size |
| --- | --- |
| None | Longer side of 3000 pixels |
| `--width-px 1600` or `--height-px 900` | That side in pixels. The other follows the proportions of the drawing |
| `--width-px 1920 --height-px 1080` | Exactly that size, with the drawing centered |
| `--scale 1:50` | The drawing printed at 1:50 and 300 DPI |
| `--scale 1:50 --dpi 150` | The same print with half the pixels per side |
| `--dpi 300` | True size, as with `--scale 1:1` |

- Use pixels for screens and documents, and a scale for prints. They cannot be combined.
- The PNG file records its DPI, so programs that respect it print to scale.
- Images are limited to 64 million pixels. A 12 m wall fits at 1:50, but not at true size.
- DXF and HPGL images are cropped to the ink. Set `--page-size-mm` to keep the margins of the
  page. It starts at (0, 0) and clips the drawing. HPGL that relies on the page
  [needs it](scaling.md).
- A DXF file without units needs `--dxf-units` only with a page size, a scale or a DPI.

## Line widths

Lines get thinner as a drawing shrinks, and those below one pixel fade to gray. `to-img`
draws every line at least one pixel wide, and at least 0.13 mm wide on the sheet, the thinnest
line in ISO 128. For an image sized in pixels, the sheet is 254 mm long, so 0.13 mm is
1.5 pixels at the default size.

DXF lineweights are widths on the sheet, as when plotting from CAD. They look the same at 1:50
and 1:100. SVG and HPGL line widths belong to the drawing and shrink or grow with it.

## `to-img` or `render`

`render` shows a drawing at true size and a fixed DPI, with its exact line widths and an optional
millimeter grid. Use it to check a conversion. It refuses drawings that are too large.
Both use the same [renderers](../README.md#render-and-compare).

## Python

```python
from pathlib import Path
from x2cad import dxf_to_img, hpgl_to_img, svg_to_img

plate = Path("tests/fixtures/drawings/plate.dxf").read_bytes()
Path("plate.png").write_bytes(dxf_to_img(plate, width_px=1200))
Path("print.png").write_bytes(dxf_to_img(plate, dxf_units="mm", scale=1 / 2, dpi=300))
```

The three functions accept `width_px`, `height_px`, `scale`, `dpi` and `page_size_mm`, and return
the PNG as bytes. `svg_to_img` takes the SVG text, and the others take bytes.
