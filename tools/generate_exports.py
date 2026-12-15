# /// script
# requires-python = ">=3.13"
# dependencies = ["cairocffi==1.7.1", "chiplotle3==0.4.5", "vpype==1.15.0"]
# ///
"""Regenerate the original interoperability fixtures with three external writers."""

import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

OUT = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "exports"

# Millimeters from the top left. The boat is inset 6 mm horizontally and 4 mm vertically.
BOAT = [
    [(12, 29), (56, 29), (49, 35), (19, 35), (12, 29)],
    [(33, 1), (33, 26), (14, 26), (33, 1)],
    [(36, 7), (53, 26), (36, 26), (36, 7)],
    [(33, 1), (41, 3), (33, 5)],
    [(0, 35), (5, 34), (10, 35), (14, 34)],
    [(54, 35), (59, 34), (64, 35), (68, 34)],
    [(10, 39), (16, 38), (22, 39), (28, 38)],
    [(37, 39), (43, 38), (49, 39), (55, 38)],
    [(27, 42), (34, 41), (41, 42)],
]


def export_cairo():
    import cairocffi as cairo

    print("Cairo", cairo.cairo_version_string())
    for name in ("boat", "curve"):
        surface = cairo.SVGSurface(str(OUT / f"cairo-{name}.svg"), 80, 50)
        surface.set_document_unit(cairo.SVG_UNIT_MM)
        pen = cairo.Context(surface)
        pen.set_line_width(0.35)
        pen.translate(6, 4)
        if name == "boat":
            for start, *points in BOAT:
                pen.move_to(*start)
                for point in points:
                    pen.line_to(*point)
        else:
            pen.move_to(0, 21)
            pen.curve_to(19, 0, 49, 42, 68, 21)
        pen.stroke()
        surface.finish()


def export_chiplotle():
    # Chiplotle prompts to initialize its configuration in the temporary home.
    with patch("builtins.input", return_value=""):
        from chiplotle3 import hpgl, hpgltools, io

    commands = [hpgl.IN(), hpgl.SP(1)]
    for stroke in BOAT:
        points = [((6 + x) * 40, (46 - y) * 40) for x, y in stroke]
        commands.extend(hpgltools.convert_coordinates_to_hpgl_absolute_path(points))
    io.save_hpgl([*commands, hpgl.SP(0)], OUT / "chiplotle-boat.hgl")


def export_vpype():
    import vpype as vp

    peaks = [
        [(25, 143), (90, 62), (131, 109), (169, 43), (248, 143), (25, 143)],
        [(68, 90), (85, 84), (92, 96), (105, 88), (115, 91)],
        [(148, 80), (165, 72), (173, 86), (183, 76), (197, 79)],
        [(131, 109), (152, 133)],
        [(219, 66), (234, 51), (249, 66), (234, 81), (219, 66)],
        [(44, 153), (108, 153)],
        [(122, 153), (259, 153)],
        [(76, 163), (155, 163)],
        [(192, 163), (229, 163)],
        [(125, 173), (193, 173)],
    ]
    mm = vp.convert_length("1mm")
    doc = vp.Document(page_size=(297 * mm, 210 * mm))
    doc.add([[complex(x, y) * mm for x, y in line] for line in peaks])
    doc[1].set_property(vp.METADATA_FIELD_PEN_WIDTH, 0.35 * mm)
    with (OUT / "vpype-peaks.svg").open("w") as stream:
        vp.write_svg(stream, doc, color_mode="none", source_string="vpype", set_date=False)
    for device, name in (("dxy", "peaks"), ("hp7475a", "hp7475a")):
        with (OUT / f"vpype-{name}.hpgl").open("w") as stream:
            vp.write_hpgl(
                stream,
                doc,
                page_size="a4",
                landscape=True,
                center=False,
                device=device,
                velocity=None,
                quiet=True,
            )


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as home, patch.dict(os.environ, HOME=home):
        export_cairo()
        export_chiplotle()
        export_vpype()
