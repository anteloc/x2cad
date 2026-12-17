"""HP-GL/2 user coordinates, oriented plotter units and physical page bounds."""

import math

from .errors import ConversionError, UnsupportedFeatureError
from .geometry import MAX_COORDINATE, UNITS_PER_MM, Frame, Point

CONFIGURATION = {"IP", "IR", "SC", "IW", "RO"}
type Bounds = tuple[float, float, float, float]


def validate_configuration(name: str, values: list[float], offset: int) -> None:
    if not values:
        return
    if name in {"IP", "IR"}:
        valid = len(values) in {2, 4} and (name == "IR" or all(v.is_integer() for v in values))
    elif name == "SC":
        kind = values[4] if len(values) >= 5 else 0
        if kind == 2:
            valid = len(values) == 5 and values[1] != 0 and values[3] != 0
        else:
            valid = (
                kind in {0, 1}
                and len(values) in {4, 5, 7}
                and values[0] != values[1]
                and values[2] != values[3]
            )
    elif name == "IW":
        valid = len(values) == 4
    else:
        valid = len(values) == 1 and values[0] in {0, 90, 180, 270}
    if not valid:
        raise ConversionError(f"Invalid {name} parameters at byte {offset}")


class Coordinates:
    def __init__(self, page: Frame | None):
        self.size = (page.width * UNITS_PER_MM, page.height * UNITS_PER_MM) if page else None
        self.angle = 0
        self.p1 = (0.0, 0.0)
        self.p2 = self.size
        self.scale = ()
        self.factors = (1.0, 1.0)
        self.offset = (0.0, 0.0)
        self.window = ()
        self.tracking = False
        self.bounds = self._bounds()

    def _extent(self, name):
        if self.size is None:
            raise ConversionError(
                f"{name} requires a page size. Supply --page-size-mm WIDTH HEIGHT"
            )
        return self.size[::-1] if self.angle in {90, 270} else self.size

    def _points(self, name, values):
        if not values:
            self.p1 = (0.0, 0.0)
            self.p2 = self._extent(name) if self.size else None
            return
        if name == "IR":
            size = self._extent(name)
            values = tuple(v * size[i % 2] / 100 for i, v in enumerate(values))
        p1 = values[:2]
        if len(values) == 4:
            self.p2 = tuple(b + 1 if b == a else b for a, b in zip(p1, values[2:]))
        elif self.p2 is not None:
            self.p2 = tuple(new + b - a for new, a, b in zip(p1, self.p1, self.p2))
        self.p1 = p1

    def _rescale(self):
        if not self.scale:
            self.factors, self.offset = (1.0, 1.0), (0.0, 0.0)
            return
        x0, x1, y0, y1 = self.scale[:4]
        kind = self.scale[4] if len(self.scale) > 4 else 0
        x, y = self.p1
        if kind == 2:
            sx, sy = x1, y1
        else:
            if self.p2 is None:
                raise ConversionError(
                    "SC requires explicit IP points or --page-size-mm WIDTH HEIGHT"
                )
            dx, dy = self.p2[0] - x, self.p2[1] - y
            sx, sy = dx / (x1 - x0), dy / (y1 - y0)
            if kind == 1:
                unit = min(abs(sx), abs(sy))
                sx, sy = math.copysign(unit, sx), math.copysign(unit, sy)
                left, bottom = self.scale[5:] or (50, 50)
                x += (dx - sx * (x1 - x0)) * min(100, max(0, left)) / 100
                y += (dy - sy * (y1 - y0)) * min(100, max(0, bottom)) / 100
        self.factors = sx, sy
        self.offset = x - sx * x0, y - sy * y0
        if not sx or not sy or not all(map(math.isfinite, (*self.factors, *self.offset))):
            raise ConversionError("Invalid SC transform")

    def configure(self, name: str, values: tuple[float, ...]):
        if name in {"IP", "IR"}:
            self._points(name, values)
            self._rescale()
        elif name == "SC":
            # A new scale freezes the old user window in oriented plotter units.
            if self.tracking:
                self.window = self._window_points()
                self.tracking = False
            self.scale = values
            self._rescale()
        elif name == "RO":
            self.angle = int(values[0]) if values else 0
            if self.angle:
                self._extent(name)
        elif name == "IW":
            self.window = values
            self.tracking = bool(values and self.scale)
        elif name == "DF":
            self.window = self.scale = ()
            self.tracking = False
            self._rescale()
        self.bounds = self._bounds()

    def _scaled(self, x, y):
        return self.offset[0] + x * self.factors[0], self.offset[1] + y * self.factors[1]

    def _rotate(self, x, y):
        if self.angle == 90:
            return self.size[0] - y, x
        if self.angle == 180:
            return self.size[0] - x, self.size[1] - y
        if self.angle == 270:
            return y, self.size[1] - x
        return x, y

    def physical(self, point: Point) -> Point:
        result = self._rotate(*self._scaled(*point))
        if any(not math.isfinite(v) or abs(v) > MAX_COORDINATE for v in result):
            raise ConversionError("Coordinate overflow in transformed HPGL")
        return result

    def user(self, point: Point) -> Point:
        x, y = point
        if self.angle == 90:
            x, y = y, self.size[0] - x
        elif self.angle == 180:
            x, y = self.size[0] - x, self.size[1] - y
        elif self.angle == 270:
            x, y = self.size[1] - y, x
        return (x - self.offset[0]) / self.factors[0], (y - self.offset[1]) / self.factors[1]

    def _window_points(self):
        if not self.tracking:
            return self.window
        return (*self._scaled(*self.window[:2]), *self._scaled(*self.window[2:]))

    def _bounds(self) -> Bounds | None:
        if not self.window:
            return (0, 0, *self.size) if self.size else None
        corners = self._window_points()
        a, b = self._rotate(*corners[:2]), self._rotate(*corners[2:])
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        if self.size:
            x0, y0 = max(x0, 0), max(y0, 0)
            x1, y1 = min(x1, self.size[0]), min(y1, self.size[1])
        return x0, y0, x1, y1


def extend_rays(a: Point, b: Point, bounds: Bounds | None) -> tuple[Point, Point]:
    """Extend both ends of a collinear AT/RT past the window for clipping."""
    if bounds is None:
        raise UnsupportedFeatureError("Collinear AT/RT reversal needs IW or a page window")
    dx, dy = b[0] - a[0], b[1] - a[1]
    axis = 0 if abs(dx) >= abs(dy) else 1
    distance = max(abs(p[axis] - edge) for p in (a, b) for edge in bounds[axis::2])
    factor = (distance + 1) / max(abs(dx), abs(dy))
    return (a[0] - dx * factor, a[1] - dy * factor), (b[0] + dx * factor, b[1] + dy * factor)


def clip_segment(a: Point, b: Point, bounds: Bounds | None) -> tuple[Point, Point] | None:
    """Intersect the segment's parameter interval with each axis (Liang–Barsky)."""
    if bounds is None:
        return a, b
    start, stop = 0.0, 1.0
    for p, q, low, high in zip(a, b, bounds[:2], bounds[2:]):
        if low > high:
            return None
        if p == q:
            if not low <= p <= high:
                return None
            continue
        enter, leave = sorted(((low - p) / (q - p), (high - p) / (q - p)))
        start, stop = max(start, enter), min(stop, leave)
        if start >= stop:
            return None

    def at(t):
        return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])

    return (a if start == 0 else at(start), b if stop == 1 else at(stop))
