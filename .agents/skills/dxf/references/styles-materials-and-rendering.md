# Styles, Materials and Rendering Objects

Use this when reading the styles referenced by MLINE and TABLE entities, or when preserving appearance data. Each object has its own page, `references/docs/ch07-objects-section-NN-<name>.md`.

## MLINESTYLE (`references/docs/ch07-objects-section-21-mlinestyle.md`)

`100 AcDbMlineStyle`, owned by the `ACAD_MLINESTYLE` dictionary, takes these codes:

- 2 name;
- 70 flags: 1 fill, 2 miters, 16/32/64 start square, inner-arc and round caps, 256/512/1024 the end caps;
- 3 description, 62 fill color, 51/52 start and end angles (default 90);
- 71 element count, then **per element: 49 offset, 62 color, 6 linetype**.

To draw an MLINE, offset its path by each element's 49 times the MLINE scale (40). That is an inference from the fields.

**Pitfall:** the 2 name in MLINE and MLINESTYLE is redundant. To rename or relink, change the dictionary's 3 entry name and the MLINE's 340 handle.

## TABLESTYLE (`references/docs/ch07-objects-section-30-tablestyle.md`)

`100 AcDbTableStyle`, owned by `ACAD_TABLESTYLE`, takes these codes:

- 280 version, 3 description, 70 flow direction (0 down, 1 up);
- 40/41 cell margins;
- title and heading suppression flags;
- then repeated cell settings: 7 text style, 140 height, 170 alignment, 62 text color, 63 fill color, 283 background flag, 90 data type, and border lineweights, visibility and colors.

## VISUALSTYLE (`references/docs/ch07-objects-section-32-visualstyle.md`)

`100 AcDbVisualStyle` holds the face lighting model and quality, the face color mode, edge model, style, colors and widths, display settings, and the internal-use flag. Preserve it as is.

## MATERIAL (`references/docs/ch07-objects-section-20-material.md`)

`100 AcDbMaterial`, owned by `ACAD_MATERIAL`, has 1 name and 2 description, then these channels:

- ambient: 70 method, 40 factor, 90 color;
- diffuse: 71 method, 41 factor, 91 color;
- specular: 76 method, 45 factor, 92 color, 44 gloss.

Then come texture maps (diffuse, specular, reflection, opacity, bump, refraction). Each has blend, source, file name, projection, tiling, auto-transform and a 16-value matrix. The code table per map is in the page. After those: 140 opacity, 145 refraction index, and the newer mental-ray settings.

## Render settings (`references/docs/ch07-objects-section-25-render.md`)

- **Record names are `RENDERENVIRONMENT`, `MENTALRAYRENDERSETTINGS` and `RENDERGLOBAL`**, not "RENDER".
- They hold fog and environment, renderer quality, and the global output settings.

## LIGHTLIST (`references/docs/ch07-objects-section-19-lightlist.md`)

A version, a light count, then 5 handle and 1 name per light, listing the LIGHT entities.

For 2D conversion all of these can be skipped, except MLINESTYLE, which you need to draw MLINEs.

## Source docs

- `references/docs/ch07-objects-section-21-mlinestyle.md`
- `references/docs/ch07-objects-section-30-tablestyle.md`
- `references/docs/ch07-objects-section-32-visualstyle.md`
- `references/docs/ch07-objects-section-20-material.md`
- `references/docs/ch07-objects-section-25-render.md`
- `references/docs/ch07-objects-section-19-lightlist.md`
