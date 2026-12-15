"""Private physical coordinates: millimeters, X right, Y up."""

import math
from dataclasses import dataclass

from .errors import ConversionError

type Point = tuple[float, float]
type Stroke = tuple[Point, ...]
type RGB = tuple[int, int, int]
BLACK = (0, 0, 0)
PEN_WIDTH_MM = 0.35
MITER_LIMIT = 5
UNITS_PER_MM = 40
MAX_COORDINATE = 2**30 - 1


@dataclass(frozen=True)
class Pen:
    rgb: RGB = BLACK
    width: float = PEN_WIDTH_MM
    index: int | None = None


@dataclass(frozen=True)
class Trace:
    points: Stroke
    pen: Pen


def number(value: float) -> str:
    return format(0.0 if abs(value) < 1e-12 else value, ".12g")


def page_size(size: tuple[float, float]) -> tuple[float, float]:
    if len(size) != 2 or any(not math.isfinite(x) or x <= 0 for x in size):
        raise ConversionError("Page width and height must be finite positive millimeters")
    return tuple(map(float, size))


@dataclass(frozen=True)
class Frame:
    x: float
    y: float
    width: float
    height: float

    @classmethod
    def page(cls, size: tuple[float, float]) -> "Frame":
        return cls(0, 0, *page_size(size))

    @classmethod
    def ink(cls, points) -> "Frame":
        left = bottom = math.inf
        right = top = -math.inf
        for x, y, width in points:
            pad = width / 2
            left, bottom = min(left, x - pad), min(bottom, y - pad)
            right, top = max(right, x + pad), max(top, y + pad)
        if left == math.inf:
            raise ConversionError("Input contains no drawable geometry")
        return cls(left, bottom, right - left, top - bottom)


@dataclass
class Drawing:
    traces: list[Trace]
    page: Frame | None = None

    @property
    def strokes(self) -> list[Stroke]:
        return [trace.points for trace in self.traces]

    def require_ink(self) -> "Drawing":
        if not self.traces:
            raise ConversionError("Input contains no drawable geometry")
        return self

    def ink_frame(self) -> Frame:
        return Frame.ink((x, y, t.pen.width) for t in self.traces for x, y in t.points)
