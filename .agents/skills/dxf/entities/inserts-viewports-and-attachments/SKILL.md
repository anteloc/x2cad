---
name: inserts-viewports-and-attachments
description: DXF group codes for INSERT block references (scale, rotation, rectangular arrays, attributes-follow flag 66), VIEWPORT paper space windows with status flags, IMAGE and WIPEOUT raster entities with clip boundaries, DWF and DGN UNDERLAY references and OLEFRAME and OLE2FRAME objects. Use when placing blocks, building paper space layouts, or reading image and underlay attachments in a DXF file.
---

# INSERT, VIEWPORT, IMAGE, UNDERLAY, WIPEOUT and OLE frames

Group codes for entities that reference other content: block references (INSERT, with array and attribute support), paper space viewports, raster images, DWF/DGN underlays, wipeouts and embedded OLE objects. Use it to place blocks, build layouts, or read attachments. Common entity codes are in [entities](../SKILL.md); block definitions are in [tables-and-blocks](../../tables-and-blocks/SKILL.md); IMAGEDEF and UNDERLAYDEFINITION objects are in [layouts-and-plot-settings](../../objects/layouts-and-plot-settings/SKILL.md).

## INSERT (block reference)

`100 AcDbBlockReference`.

| Code | Meaning |
|---|---|
| 66 | attributes-follow flag (optional, default 0): **1 means ATTRIB entities follow the INSERT, ended by a SEQEND** |
| 2 | block name |
| 10, 20, 30 | insertion point (OCS) |
| 41, 42, 43 | X, Y, Z scale factors (optional, default 1) |
| 50 | rotation angle (optional, default 0; degrees) |
| 70 | column count (optional, default 1) |
| 71 | row count (optional, default 1) |
| 44 | column spacing (optional, default 0) |
| 45 | row spacing (optional, default 0) |
| 210, 220, 230 | extrusion direction (optional, default 0,0,1) |

Setting 70/71 above 1 makes a rectangular array of the block. The block is looked up by name in the BLOCKS section, and its entities are positioned relative to the block's base point (see [tables-and-blocks](../../tables-and-blocks/SKILL.md)).

```text
  0
INSERT
  8
0
  2
BOLT
 10
25.0
 20
10.0
 30
0.0
 41
1.0
 42
1.0
 50
90.0
```

## VIEWPORT (paper space window onto model space)

`100 AcDbViewport`.

| Code | Meaning |
|---|---|
| 10, 20, 30 | center point (WCS, in paper space) |
| 40, 41 | width and height in paper space units |
| 68 | status: -1 on but fully off screen (or inactive because `$MAXACTVP` is exceeded); 0 off; positive = on and active, value is the stacking order (1 is the active viewport) |
| 69 | viewport id |
| 12, 22 | view center point (DCS) |
| 13, 23 / 14, 24 / 15, 25 | snap base point / snap spacing / grid spacing |
| 16, 26, 36 | view direction vector (WCS) |
| 17, 27, 37 | view target point (WCS) |
| 42 | perspective lens length |
| 43, 44 | front and back clip plane Z values |
| 45 | view height (model space units) |
| 50, 51 | snap angle, view twist angle |
| 72 | circle zoom percent |
| 331 | frozen layer handle (repeatable, optional) |
| 90 | status bit flags (below) |
| 340 | hard-pointer handle of the entity used as clipping boundary (only for a non-rectangular viewport) |
| 1 | plot style sheet name assigned to the viewport |
| 281 | render mode: 0 2D optimized, 1 wireframe, 2 hidden line, 3 flat shaded, 4 Gouraud shaded, 5 flat shaded with wireframe, 6 Gouraud shaded with wireframe |
| 71 | UCS per viewport: 0 UCS unchanged when this viewport is activated, 1 the viewport stores its own UCS |
| 74 | UCS icon at origin flag (currently ignored; the icon represents the viewport UCS) |
| 110, 111, 112 (+ 120/130 etc.) | UCS origin, X axis, Y axis |
| 345, 346, 79, 146 | named UCS handle, base UCS handle (orthographic), orthographic type (0 none, 1 top, 2 bottom, 3 front, 4 back, 5 left, 6 right), elevation |
| 170 | ShadePlot mode: 0 as displayed, 1 wireframe, 2 hidden, 3 rendered |
| 61 | frequency of major grid lines compared to minor |
| 332, 333, 348 | handles: background, shade plot, visual style (optional) |
| 292, 282 | default lighting flag (on when no user lights), default lighting type (0 one distant light, 1 two distant lights) |
| 141, 142 | view brightness, contrast |
| 63, 421, 431 | ambient light color (written only if not black) |
| 361 | sun handle (optional) |
| 335, 343, 344, 91 | soft-pointer references to viewport objects (layer VP property override) |

**ZOOM XP factor** = group 41 / group 45 (paper space height / model space height).

Group **90** status flags (hex): 0x1 perspective mode; 0x2 front clipping; 0x4 back clipping; 0x8 UCS follow; 0x10 front clip not at eye; 0x20 UCS icon visible; 0x40 UCS icon at origin; 0x80 fast zoom; 0x100 snap mode; 0x200 grid mode; 0x400 isometric snap style; 0x800 hide plot mode; 0x1000 and 0x2000 isopair top / right (top only = top, right only = right, both = left); 0x4000 viewport zoom locking; 0x8000 currently always on; 0x10000 non-rectangular clipping; 0x20000 viewport off; 0x40000 grid beyond drawing limits; 0x80000 adaptive grid; 0x100000 grid subdivision below grid spacing; 0x200000 grid follows workplane switching.

## IMAGE and WIPEOUT

Both use `100 AcDbRasterImage` and the same codes (a wipeout is a masking image with no picture).

| Code | Meaning |
|---|---|
| 90 | class version |
| 10, 20, 30 | insertion point (WCS) |
| 11, 21, 31 | U-vector of a single pixel (along the visual bottom, from the insertion point) (WCS) |
| 12, 22, 32 | V-vector of a single pixel (along the visual left side, from the insertion point) (WCS) |
| 13, 23 | image size in pixels (U, V) |
| 340 | hard reference to the IMAGEDEF object |
| 70 | display properties: 1 show image, 2 show when not aligned with screen, 4 use clipping boundary, 8 transparency on |
| 280 | clipping state: 0 off, 1 on |
| 281, 282, 283 | brightness (0-100, default 50), contrast (0-100, default 50), fade (0-100, default 0) |
| 360 | hard reference to the IMAGEDEF_REACTOR object |
| 71 | clipping boundary type: 1 rectangular, 2 polygonal |
| 91 | number of clip boundary vertices that follow |
| 14, 24 | clip boundary vertex (OCS), repeated |
| 290 | clip mode: 0 outside, 1 inside (IMAGE) |

Rectangular clip boundaries need two opposite corners (default `(-0.5,-0.5)` and `(size.x-0.5, size.y-0.5)`); polygonal ones need three or more vertices listed sequentially.

## UNDERLAY (DWFUNDERLAY and DGNUNDERLAY)

The same codes serve both; the entity name in code `0` (`DWFUNDERLAY` or `DGNUNDERLAY`) tells them apart. `100 AcDbUnderlayReference`.

| Code | Meaning |
|---|---|
| 340 | handle of the underlay definition object (AcDbUnderlayDefinition) |
| 10, 20, 30 | insertion point (OCS) |
| 41, 42, 43 | X, Y, Z scale factors |
| 50 | rotation angle (OCS, counterclockwise from the X axis around Z) |
| 210, 220, 230 | normal vector (WCS) |
| 280 | flags: 1 clipping on, 2 underlay on, 4 monochrome, 8 adjust for background, 16 clip is inside mode |
| 281 | contrast, 20 to 100 |
| 282 | fade, 0 to 80 |
| 11, 21 | repeating 2D clip points (OCS): two points are the lower-left and upper-right of a rectangle; more are polygon vertices |

## OLEFRAME and OLE2FRAME

Both carry the OLE data as chunked binary (`310`) ending with a `1` group holding the string `OLE`.

- **OLEFRAME** `100 AcDbOleFrame`: `70` OLE version number; `90` length of binary data; `310` binary data; `1` end marker.
- **OLE2FRAME** `100 AcDbOle2Frame`, read-only (values are ignored on OPEN because they are part of the OLE binary object): `70` OLE version number; `3` description (the manual calls it "length of binary data" but the sample output shows an object name such as `Paintbrush Picture`); `10, 20, 30` upper-left corner (WCS); `11, 21, 31` lower-right corner (WCS); `71` object type: 1 link, 2 embedded, 3 static; `72` tile mode: 0 model space, 1 paper space; `90` length of binary data; `310` binary data; `1` end marker `OLE`.

## Source docs

Verbatim copies, for details not covered above:

- [ch06-entities-section/15-insert.md](references/ch06-entities-section-15-insert.md)
- [ch06-entities-section/44-viewport.md](references/ch06-entities-section-44-viewport.md)
- [ch06-entities-section/14-image.md](references/ch06-entities-section-14-image.md)
- [ch06-entities-section/42-underlay.md](references/ch06-entities-section-42-underlay.md)
- [ch06-entities-section/45-wipeout.md](references/ch06-entities-section-45-wipeout.md)
- [ch06-entities-section/25-oleframe.md](references/ch06-entities-section-25-oleframe.md)
- [ch06-entities-section/26-ole2frame.md](references/ch06-entities-section-26-ole2frame.md)
