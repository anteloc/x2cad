# HP-GL/2 scaling, rotation and clipping

The [alpine lake](../tests/fixtures/drawings/alpine-lake.hgl) uses two scales. The first
maps the mountains onto an 84 × 44 mm area. The second reverses the vertical
axis and halves its scale for the reflection. A window clips the lines on both
sides. A 90° rotation places the border 6 mm from each edge of the page.

![Raw plot and converted SVG on a 100 × 60 mm page](../artifacts/scaling/alpine-lake.png)

Run these commands from the checkout after [installing previews](../README.md#render-and-compare).

```sh
uv run x2cad to-svg tests/fixtures/drawings/alpine-lake.hgl -o lake.svg --page-size-mm 100 60
uv run --extra preview x2cad compare tests/fixtures/drawings/alpine-lake.hgl lake.svg --page-size-mm 100 60 --dpi 254 --output-dir lake
```

In Python, pass `page_size_mm=(100, 60)` to `hpgl_to_svg`, `render_hpgl` and
`compare_files`. The output SVG stores physical paths. Plotting it again writes
absolute plotter coordinates, so the original configuration commands disappear.

## Choosing the page

Raw HPGL can describe units without describing paper. The converter fits
visible strokes when the file supplies enough information. A page supplied
by the caller sets both the physical bounds and the default scaling points.
Dimensions refer to the unrotated page, with the origin at bottom left.

| Input | When a page size is needed |
| --- | --- |
| Plotter coordinates, 40 units/mm | Optional for margins and clipping |
| `SC` type 0 or 1 | Required unless `IP` established both scaling points |
| `SC` type 2 | Optional. The two factors specify plotter units per user unit |
| `IR` with percentages | Required to convert percentages to distances |
| `RO90`, `RO180`, `RO270` | Required to locate the rotated origin |
| Collinear `AT` or `RT` reversal | Required unless an `IW` window supplies the limits |

For example, this plot needs no page size. It places scaling points at
(2, 1) and (18, 9) mm. Its 16 × 8 user-unit range makes each unit 1 mm.
The window trims the horizontal stroke to x = 4 through 16 mm at y = 5 mm.

```text
IN;SP1;IP80,40,720,360;SC0,16,0,8;
IW2,1,14,7;PU0,4;PD16,4;PU;SP0;
```

## State and limits

- `IP` sets P1 and P2 in plotter units. `IR` uses percentages of the
  oriented page. Supplying only P1 translates P2 by the same amount.
  The scaling points set distances. Lines may extend beyond them.
- `SC` type 0 scales each axis separately. Type 1 keeps equal units on both
  axes, centered by default. Its optional left and bottom percentages
  distribute spare space. Type 2 anchors explicit factors at P1.
  Reversing an axis mirrors the drawing. Bare `SC` restores plotter units.
- `IW` accepts opposite corners in current units. A scaled window follows
  changes to P1 and P2 until the next `SC` fixes its coordinates in plotter
  units. Bare `IW` resets to the page, or removes the limit if the page is unknown.
- `RO` sets an absolute counterclockwise rotation. It rotates an explicit
  window and keeps the numeric scaling points. Use `IP;` after a quarter
  turn to reset them to the new page axes. The physical pen stays in place.
- `DF` clears the window and scaling and selects absolute motion. It preserves
  the pen state, scaling points and rotation. `IN` additionally resets
  orientation and scaling points and lifts the pen at the page origin.

Clipping operates on stroke centerlines, including the line segments used
to approximate curves. Pen travel continues outside the visible region.
Re-entry starts a separate path so gaps stay open. Stroke edges may extend
past a soft window by part of the pen width. Printer hard margins and PCL
picture-frame setup are outside this profile. Empty drawings and malformed
configuration commands produce errors.

## Verification

The [coordinate tests](../tests/test_scaling.py) check physical endpoints,
pen continuity, clipping, mirroring and command resets. The converter uses
Liang–Barsky segment clipping. The preview uses ezdxf's Cohen–Sutherland
clipper. [Generated cases](../tests/test_preview.py) compare the two.

The [independent tests](../tests/test_reference.py) rendered eight original
plots and their SVG round trips with GNU hp2xx 3.4.4 at 254 DPI. All eight
pairs matched pixel for pixel. For the three rotated plots, hp2xx rotates
about the origin. The test offsets its 20 × 10 mm frame by (−20, 0),
(−20, −10) or (0, −10) mm for 90°, 180° or 270° respectively. These offsets
come from the page dimensions alone.

The lake comparison above uses the package renderers. It produced 40 paths
on a 1,000 × 600 pixel page. At 254 DPI, 274 pixels (0.046%) differed by more
than 16 grayscale levels on the local run. Every dark pixel had a counterpart
within one pixel on each axis in the other image.
