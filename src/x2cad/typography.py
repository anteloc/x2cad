"""Reproducible font outlines without depending on installed system fonts."""

from functools import lru_cache
from io import BytesIO
from pathlib import Path

import font_roboto
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from .curves import bezier_points
from .errors import ConversionError, UnsupportedFeatureError
from .geometry import number

_WEIGHTS = {
    "normal": "",
    "bold": "Bold",
    "100": "Thin",
    "200": "Light",
    "300": "Light",
    "400": "",
    "500": "Medium",
    "600": "Bold",
    "700": "Bold",
    "800": "Black",
    "900": "Black",
}


@lru_cache(maxsize=12)
def face(weight="normal", posture="normal"):
    if weight not in _WEIGHTS or posture not in {"normal", "italic", "oblique"}:
        raise UnsupportedFeatureError("Unsupported font weight or style")
    key = "Roboto" + _WEIGHTS[weight] + ("" if posture == "normal" else "Italic")
    raw = Path(font_roboto.font_files[key]).read_bytes()
    font = TTFont(BytesIO(raw))
    return font, font.getGlyphSet(), hb.Font(hb.Face(raw))


def svg_run(text, size, style):
    """Shape one left-to-right run. Return local SVG path data and baseline advance."""
    if not text or not size:
        return "", 0
    if size < 0:
        raise ConversionError("Negative SVG font-size")
    font, glyphs, shaper = face(style["font-weight"], style["font-style"])
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    if buffer.direction != "ltr":
        raise UnsupportedFeatureError("Only left-to-right SVG text is supported")
    hb.shape(shaper, buffer)
    scale = size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=number)
    x = 0
    for info, position in zip(buffer.glyph_infos, buffer.glyph_positions, strict=True):
        if not info.codepoint:
            raise UnsupportedFeatureError(f"Missing Roboto glyph for {text[info.cluster]!r}")
        transform = (
            scale,
            0,
            0,
            -scale,
            (x + position.x_offset) * scale,
            -position.y_offset * scale,
        )
        glyphs[font.getGlyphName(info.codepoint)].draw(TransformPen(pen, transform))
        x += position.x_advance
    return pen.getCommands(), x * scale


class OutlinePen(BasePen):
    """Sample transformed HPGL glyphs directly in physical millimeters."""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.contours = []
        self.points = []

    def _moveTo(self, point):
        self.points = [point]

    def _lineTo(self, point):
        self.points.append(point)

    def _qCurveToOne(self, control, end):
        self.points.extend(bezier_points([self.points[-1], control, end]))

    def _curveToOne(self, first, second, end):
        self.points.extend(bezier_points([self.points[-1], first, second, end]))

    def _closePath(self):
        if len(self.points) >= 3:
            self.contours.append(tuple(self.points))
        self.points = []

    _endPath = _closePath


@lru_cache(maxsize=256)
def label_glyphs(text, origin, baseline, vertical, advance, slant):
    """Fit Roboto glyph advances to fixed HP-GL/2 cells and scale cap height."""
    font, glyphs, _ = face()
    cmap = font.getBestCmap()
    pen = OutlinePen(glyphs)
    cap = font["OS/2"].sCapHeight
    for i, char in enumerate(text):
        name = cmap.get(ord(char))
        if name is None:
            raise UnsupportedFeatureError(f"Missing label glyph for {char!r}")
        nominal = font["hmtx"][name][0]
        width = max(nominal, font["hmtx"]["H"][0])
        a, b = (v / width for v in baseline)
        c, d = (v / cap for v in vertical)
        inset = (width - nominal) / 2
        x, y = (o + i * step + inset * unit for o, step, unit in zip(origin, advance, (a, b)))
        glyphs[name].draw(TransformPen(pen, (a, b, c + d * slant, d - c * slant, x, y)))
    return tuple(pen.contours)
