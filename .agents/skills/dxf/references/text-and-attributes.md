# Text, Multiline Text, Attributes and Tables

Use this to read or write text content and placement, interpret justification, or attach attribute values to INSERTs. The common entity codes come first in every record.

## TEXT (`references/docs/ch06-entities-section-39-text.md`)

`100 AcDbText` appears **twice**: once at the start, and again just before 73.

| Code | Meaning |
|---|---|
| 10/20/30 | first alignment point (OCS) |
| 11/21/31 | second alignment point (OCS), used only when 72 or 73 is nonzero |
| 40 | height |
| 1 | the string |
| 50 | rotation in **degrees** |
| 41 | width factor (default 1) |
| 51 | oblique angle |
| 7 | style (default STANDARD) |
| 71 | 2 backward, 4 upside down |
| 72 | horizontal: 0 left, 1 center, 2 right, 3 aligned, 4 middle, 5 fit (3–5 only with 73 = 0) |
| 73 | vertical: 0 baseline, 1 bottom, 2 middle, 3 top |
| 39, 210 | thickness, extrusion |

**Pitfall:** when 72 or 73 is nonzero, AutoCAD **ignores 10/20/30** and recomputes it from the second point (11) and the text size. Write the anchor in 11 and treat 10 as a placeholder.

Readers should place justified text by 11. With 72 = 73 = 0, 11 means nothing. The 72 × 73 combination table (TLeft … Fit) is in the page.

## MTEXT (`references/docs/ch06-entities-section-24-mtext.md`)

`100 AcDbMText` takes these codes:

| Code | Meaning |
|---|---|
| 10 | insertion point |
| 40 | nominal height |
| 41 | reference rectangle width |
| 71 | attachment point 1–9: TL, TC, TR, ML, MC, MR, BL, BC, BR |
| 72 | drawing direction: 1 left to right, 3 top to bottom, 5 by style |
| 1, 3 | text, in **250-character chunks** |
| 7 | style |
| 11 | X-axis direction vector (WCS) |
| 50 | rotation in **radians** |
| 73/44 | line spacing style and factor |
| 90/63/420/45 | background fill |
| 75–79, 48, 49, 50 | columns |

- **Text chunks:** strings over 250 characters are split into `3` groups of exactly 250, then a final `1` with fewer than 250. Concatenate the 3s in order, then the 1.
- **Pitfall:** MTEXT `50` is in **radians**, while TEXT `50` is in degrees. When both 50 and 11 are given on input, the last one wins.
- 42/43 (actual width and height) are read-only and ignored on input.
- This reference does **not** document the inline formatting codes in the MTEXT string. Expect them in the string, and strip or interpret them with another source.

## ATTDEF and ATTRIB (`references/docs/ch06-entities-section-06-attdef.md`, `references/docs/ch06-entities-section-07-attrib.md`)

- ATTDEF sits inside a block definition and declares a tag. ATTRIB follows an INSERT and carries a value.
- Both start with the TEXT fields under `100 AcDbText`, with **74** (not 73) for vertical justification. Then come `100 AcDbAttributeDefinition` or `AcDbAttribute` with:
  - 280 version;
  - 2 tag (no spaces) and 3 prompt (ATTDEF only);
  - 70 flags: 1 invisible, 2 constant, 4 verify, 8 preset;
  - 73 field length;
  - and, in newer files, an embedded MTEXT block for multiline attributes.
- **Sequence:** an INSERT with `66 1` is followed by its ATTRIB entities, then a SEQEND.

## TABLE (`references/docs/ch06-entities-section-38-table.md`)

- **The record name is `0 ACAD_TABLE`**, not `TABLE`.
- It is a block reference (`100 AcDbBlockReference`, 2 = an anonymous block named `*T…`, 10 insertion point), followed by `100 AcDbTable`. That part has:
  - 280 version, 342 TABLESTYLE and 343 owning block record;
  - 11 direction;
  - 91/92 rows and columns, then row heights, column widths and per-cell data.
- The page is long. Search it for the code you need.

## Source docs

- `references/docs/ch06-entities-section-39-text.md`
- `references/docs/ch06-entities-section-24-mtext.md`
- `references/docs/ch06-entities-section-06-attdef.md`
- `references/docs/ch06-entities-section-07-attrib.md`
- `references/docs/ch06-entities-section-38-table.md`
