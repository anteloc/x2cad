"""PNG previews, a colour-coded review sheet of the sections, and checks that regrouping kept the ink."""

import colorsys
import dataclasses
import io
import re
from collections import Counter

from PIL import Image, ImageChops, ImageDraw

from x2cad import hpgl_to_svg, read_hpgl, render_svg, write_hpgl
from x2cad.geometry import Drawing, Pen

PREVIEW_MM, PREVIEW_DPI = 300, 200


def preview_png(svg: str) -> bytes:
    """Render the SVG with its long side scaled to PREVIEW_MM and its lines kept visible.

    The viewBox stays, so the geometry is the same. At real size, a floor plan exceeds the
    renderer's pixel limit and its lines turn to hairlines.
    """
    root = re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', svg)
    width, height = float(root[1]), float(root[2])
    k = max(width, height) / PREVIEW_MM
    svg = svg.replace(root[0], f'width="{width / k:.6f}mm" height="{height / k:.6f}mm"', 1)

    def clamp(match):
        return f'stroke-width="{min(max(float(match[1]), 0.25 * k), 0.8 * k):.6f}"'

    return render_svg(re.sub(r'stroke-width="([\d.]+)"', clamp, svg), dpi=PREVIEW_DPI)


def review_png(sections, title: str) -> bytes:
    """Each section in its own colour over a legend of ids, descriptions and stroke counts."""
    items, legend = [], []
    for k, section in enumerate(sections):
        hue = k / max(len(sections), 1) * 0.92
        rgb = tuple(round(255 * c) for c in colorsys.hsv_to_rgb(hue, 0.9, 0.8 if k % 2 else 0.95))
        legend.append((rgb, f"{section.id}: {section.text}  [{len(section.items)}]"))
        items += [dataclasses.replace(item, pen=Pen(rgb, 0.25)) for item in section.items]
    png = preview_png(hpgl_to_svg(write_hpgl(Drawing(items))))
    image = Image.open(io.BytesIO(png)).convert("RGB")
    scale = min(1400 / image.width, 760 / image.height)
    image = image.resize((round(image.width * scale), round(image.height * scale)))
    sheet = Image.new(
        "RGB", (max(1400, image.width), image.height + 24 + 16 * len(legend)), "white"
    )
    sheet.paste(image, (0, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((6, 6), title[:200], fill="black")
    for k, (rgb, text) in enumerate(legend):
        y = image.height + 28 + 16 * k
        draw.rectangle((6, y, 16, y + 10), fill=rgb)
        draw.text((22, y - 1), text[:230], fill="black")
    out = io.BytesIO()
    sheet.save(out, format="PNG")
    return out.getvalue()


def same_picture(a: bytes, b: bytes) -> bool:
    """Whether two PNGs differ in at most 1% of their pixels. Regrouping changes the paint order,
    so where a solid fill overlaps lines, one file may hide lines that the other shows."""
    diff = ImageChops.difference(*(Image.open(io.BytesIO(png)).convert("L") for png in (a, b)))
    changed = diff.point(lambda v: 255 if v > 64 else 0).histogram()[255]
    return changed <= 0.01 * diff.width * diff.height


def drawn(hpgl: bytes) -> Counter:
    """What a program draws. Pen numbers follow first use, so a pen is its colour and width."""
    return Counter(
        (
            type(item).__name__,
            item.pen.rgb,
            item.pen.width,
            getattr(item, "points", None) or item.contours,
        )
        for item in read_hpgl(hpgl).items
    )
