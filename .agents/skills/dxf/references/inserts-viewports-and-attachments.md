# Block References, Viewports and Attached Content

Use this to place blocks, read layouts, or handle images, underlays, wipeouts and OLE objects. The common entity codes come first in every record.

## INSERT (`references/docs/ch06-entities-section-15-insert.md`)

`100 AcDbBlockReference` takes these codes:

| Code | Meaning | Default |
|---|---|---|
| 66 | 1 = ATTRIB entities follow, ended by SEQEND | 0 |
| 2 | block name | |
| 10/20/30 | insertion point (**OCS**) | |
| 41/42/43 | X/Y/Z scale | 1 |
| 50 | rotation (degrees) | 0 |
| 70/71 | column/row count (a rectangular array) | 1 |
| 44/45 | column/row spacing | 0 |
| 210 | extrusion | 0,0,1 |

**Expanding a block** (the usual composition; the manual gives the parts, not the formula):

1. Take each entity in the block definition, whose coordinates are relative to the block **base point** (BLOCK 10/20/30).
2. Subtract the base point and scale by 41/42/43.
3. Rotate by 50, then translate to the insertion point. For arrays, also offset each copy by column and row spacing in the rotated frame.
4. Apply the INSERT's OCS (210).

Nested INSERTs compose recursively. Entities on layer 0 and with BYBLOCK properties take the INSERT's layer, color and linetype. That is AutoCAD behavior, not covered by this reference.

## VIEWPORT (`references/docs/ch06-entities-section-44-viewport.md`)

A paper-space window onto model space. `100 AcDbViewport` takes these codes:

- 10 center and 40/41 width and height, in paper-space units;
- 68 status: −1 on but off screen, 0 off, >0 on (stacking order, 1 = active);
- 69 id;
- 12 view center (DCS), 45 view height (model units), 16/17 direction and target, 51 twist;
- 331 frozen layers;
- 90 status bits;
- 340 clip-boundary entity for non-rectangular viewports;
- 281 render mode;
- plus UCS-per-viewport codes (110–146), which are listed in the page.

The viewport shows model space scaled by 41 / 45, paper height over model height. That is an inference from the fields, not stated in the manual.

## IMAGE (`references/docs/ch06-entities-section-14-image.md`)

`100 AcDbRasterImage` takes these codes:

- 90 class version;
- 10 insertion point, the lower-left corner (**WCS**);
- **11 U and 12 V: the vectors of one pixel** along the image's bottom and left edges, so 13 pixel size × U/V gives the extent;
- 340 IMAGEDEF (the file) and 360 IMAGEDEF_REACTOR;
- 70 display flags, 280 clipping on, 281–283 brightness, contrast and fade;
- 71 clip type (1 rectangle, 2 polygon), 91 vertex count, 14 vertices (OCS), 290 clip mode.

The image file itself is in the IMAGEDEF object, which belongs to the layouts and plot-settings objects.

## UNDERLAY (`references/docs/ch06-entities-section-42-underlay.md`)

- **The record name is `DWFUNDERLAY` or `DGNUNDERLAY`**, not UNDERLAY.
- `100 AcDbUnderlayReference` takes 340 definition object, 10 insertion, 41–43 scale, 50 rotation, 210, 280 flags, 281/282 contrast and fade, and 11 boundary points.

## WIPEOUT (`references/docs/ch06-entities-section-45-wipeout.md`)

WIPEOUT uses the IMAGE layout (U/V vectors, clip boundary) to mask what lies behind it. Its settings object is WIPEOUTVARIABLES.

## OLE frames

- OLEFRAME (`references/docs/ch06-entities-section-25-oleframe.md`): 70 version, 90 length, 310 binary data, `1 OLE` end marker.
- OLE2FRAME (`references/docs/ch06-entities-section-26-ole2frame.md`): 70 version, 3 data length, 10 upper-left and 11 lower-right corner (WCS), 71 type (1 link, 2 embedded, 3 static), 72 (0 model space, 1 paper space), 90 byte count, 310 data chunks, `1 OLE` end marker.

A converter can draw the frame rectangle and skip the payload.

## Source docs

- `references/docs/ch06-entities-section-15-insert.md`
- `references/docs/ch06-entities-section-44-viewport.md`
- `references/docs/ch06-entities-section-14-image.md`
- `references/docs/ch06-entities-section-42-underlay.md`
- `references/docs/ch06-entities-section-45-wipeout.md`
- `references/docs/ch06-entities-section-25-oleframe.md`
- `references/docs/ch06-entities-section-26-ole2frame.md`
