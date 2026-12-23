"""Convert drawings to PNG images of a chosen size, whatever the size of the drawing."""

import math
from dataclasses import replace
from typing import TypedDict, Unpack
from xml.etree import ElementTree as ET

from svgelements import Matrix

from .errors import ConversionError, PreviewError
from .geometry import Drawing, Frame
from .preview import (
    MAX_PIXELS,
    _drawing_image,
    _dxf_player,
    _hpgl_player,
    _image_modules,
    _png,
    _prepared_svg_image,
)
from .svg import _numbers, prepare_svg

LONGER_SIDE_PX = 3000
SHEET_DPI = 300
THINNEST_LINE_MM = 0.13  # On the sheet, as in ISO 128. Thinner lines fade to gray.


class ImageSize(TypedDict, total=False):
    """Either pixels or a scale. By default, the longer side has LONGER_SIDE_PX pixels.

    With both sides in pixels, the drawing is centered on a white image of that exact size.
    A scale is the size on the printed sheet over the real one, 0.02 for 1:50, at `dpi`.
    """

    width_px: int | None
    height_px: int | None
    scale: float | None
    dpi: int | None


def _resolution(frame: Frame, *, width_px=None, height_px=None, scale=None, dpi=None) -> float:
    """Pixels per inch of the drawing, not of the sheet."""
    if any(v is not None and not 0 < v < math.inf for v in (width_px, height_px, scale, dpi)):
        raise ConversionError("Image width, height, scale and DPI must be positive numbers")
    if width_px is None and height_px is None:
        if scale is not None or dpi is not None:
            return (scale or 1) * (dpi or SHEET_DPI)
        fits = [(LONGER_SIDE_PX, max(frame.width, frame.height))]
    elif scale is not None or dpi is not None:
        raise ConversionError("Size the image in pixels or by scale and DPI, not both")
    elif (width_px or 0) * (height_px or 0) > MAX_PIXELS:
        raise PreviewError("Image exceeds 64 million pixels. Lower its width or height")
    else:
        fits = [(width_px, frame.width), (height_px, frame.height)]
    if any(px and not mm for px, mm in fits):
        raise ConversionError("The drawing is a line without width. Size the image by its length")
    return min(25.4 * px / mm for px, mm in fits if px)


def _sheet_scale(frame: Frame, size: ImageSize) -> float:
    """An image sized in pixels stands for a sheet as long as the default image at SHEET_DPI."""
    if size.get("scale") or size.get("dpi"):
        return size.get("scale") or 1
    return LONGER_SIDE_PX / SHEET_DPI * 25.4 / max(frame.width, frame.height)


def _thinnest(frame: Frame, resolution: float, size: ImageSize) -> float:
    """The width in drawing millimeters that the thinnest line needs, at least one pixel."""
    return max(25.4 / resolution, THINNEST_LINE_MM / _sheet_scale(frame, size))


def _finish(image, *, width_px=None, height_px=None, scale=None, dpi=None) -> bytes:
    if width_px and height_px:
        Image, _, _ = _image_modules()
        canvas = Image.new("RGB", (width_px, height_px), "white")
        canvas.paste(image, ((width_px - image.width) // 2, (height_px - image.height) // 2))
        image = canvas
    return _png(image, dpi or SHEET_DPI)


def _drawing_to_img(drawing: Drawing, page: Frame | None, size: ImageSize, *, cad=False) -> bytes:
    frame = page or drawing.ink_frame()
    for _ in range(2):  # The line widths change the ink frame, which changes the resolution.
        resolution = _resolution(frame, **size)
        thinnest = _thinnest(frame, resolution, size)
        # CAD line widths are millimeters on the sheet, at any scale.
        factor = 1 / _sheet_scale(frame, size) if cad else 1
        items = [
            replace(item, pen=replace(item.pen, width=max(thinnest, item.pen.width * factor)))
            for item in drawing.items
        ]
        frame = page or Drawing(items).ink_frame()
    return _finish(_drawing_image(Drawing(items), frame, _resolution(frame, **size)), **size)


def _widen_strokes(element: ET.Element, scale: float, thinnest: float) -> None:
    """Give strokes at least the thinnest width. `scale` converts the element's units to it."""
    scale *= math.sqrt(abs(Matrix(element.get("transform", "")).determinant))
    if scale and element.get("stroke", "none") != "none":
        width = max(float(element.get("stroke-width")), thinnest / scale)
        element.set("stroke-width", str(width))
    for child in element:
        _widen_strokes(child, scale, thinnest)


def svg_to_img(
    svg: str, *, page_size_mm: tuple[float, float] | None = None, **size: Unpack[ImageSize]
) -> bytes:
    """Convert SVG to a PNG image. See ImageSize for its size."""
    prepared, source = prepare_svg(svg)
    frame = Frame.page(page_size_mm) if page_size_mm is not None else source
    resolution = _resolution(frame, **size)
    unit = 25.4 / 96
    if "viewBox" in prepared.attrib:
        *_, width, height = _numbers(prepared.get("viewBox"))
        unit = min(source.width / width, source.height / height)
    _widen_strokes(prepared, unit, _thinnest(frame, resolution, size))
    return _finish(_prepared_svg_image(prepared, source, frame, resolution), **size)


def hpgl_to_img(
    hpgl: bytes, *, page_size_mm: tuple[float, float] | None = None, **size: Unpack[ImageSize]
) -> bytes:
    """Convert raw HPGL to a PNG image. See ImageSize for its size."""
    page = Frame.page(page_size_mm) if page_size_mm is not None else None
    drawing, _ = _hpgl_player(hpgl, page)
    return _drawing_to_img(drawing, page, size)


def dxf_to_img(
    dxf: bytes,
    *,
    dxf_units: str | None = None,
    page_size_mm: tuple[float, float] | None = None,
    **size: Unpack[ImageSize],
) -> bytes:
    """Convert DXF model space to a PNG image. See ImageSize for its size."""
    page = Frame.page(page_size_mm) if page_size_mm is not None else None
    # Without a page or a scale, any unit gives the same image.
    fitted = page is None and size.get("scale") is None and size.get("dpi") is None
    drawing, _ = _dxf_player(dxf, dxf_units, default_units="mm" if fitted else None)
    return _drawing_to_img(drawing, page, size, cad=True)
