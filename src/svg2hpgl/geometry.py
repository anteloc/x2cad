"""Private physical coordinates: millimeters, X right, Y up."""

import math
from dataclasses import dataclass

from .errors import ConversionError

type Point = tuple[float, float]
type Stroke = tuple[Point, ...]
PEN_WIDTH_MM = 0.35
MITER_LIMIT = 5
UNITS_PER_MM = 40
MAX_COORDINATE = 2**30 - 1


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


@dataclass
class Drawing:
    strokes: list[Stroke]
    page: Frame | None = None

    def require_ink(self) -> "Drawing":
        if not self.strokes:
            raise ConversionError("Input contains no drawable geometry")
        return self

    def ink_frame(self) -> Frame:
        self.require_ink()
        xs, ys = zip(*(point for stroke in self.strokes for point in stroke))
        pad = PEN_WIDTH_MM / 2
        return Frame(
            min(xs) - pad, min(ys) - pad, max(xs) - min(xs) + 2 * pad, max(ys) - min(ys) + 2 * pad
        )
