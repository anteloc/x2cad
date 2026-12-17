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


def check_point(point: Point, *, scale: float = UNITS_PER_MM) -> None:
    if any(not math.isfinite(v) or abs(v * scale) > MAX_COORDINATE for v in point):
        raise ConversionError("Drawing exceeds the HPGL coordinate range")


@dataclass(frozen=True)
class Pen:
    rgb: RGB = BLACK
    width: float = PEN_WIDTH_MM
    index: int | None = None


@dataclass(frozen=True)
class Trace:
    points: Stroke
    pen: Pen


@dataclass(frozen=True)
class Fill:
    contours: tuple[Stroke, ...]
    pen: Pen
    rule: str = "nonzero"


def segments_cross(a, b, c, d) -> bool:
    """Whether segments a-b and c-d cross at a point inside both. Touching does not count."""

    def turn(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    return turn(a, b, c) * turn(a, b, d) < 0 and turn(c, d, a) * turn(c, d, b) < 0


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
    items: list[Trace | Fill]
    page: Frame | None = None

    @property
    def strokes(self) -> list[Stroke]:
        return [item.points for item in self.items if isinstance(item, Trace)]

    def require_ink(self) -> "Drawing":
        if not self.items:
            raise ConversionError("Input contains no drawable geometry")
        return self

    def ink_frame(self) -> Frame:
        def points():
            for item in self.items:
                if isinstance(item, Fill):
                    for ring in item.contours:
                        for x, y in ring:
                            yield x, y, 0
                else:
                    for x, y in item.points:
                        yield x, y, item.pen.width

        return Frame.ink(points())
