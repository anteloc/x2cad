"""Conceptual floor plans and building views in model millimeters."""

import math
from dataclasses import dataclass
from itertools import accumulate, pairwise

from . import drafting as d
from .errors import ConversionError
from .geometry import Frame


@dataclass(frozen=True)
class Opening:
    """Distance from wall start to first jamb, clear width and opening type.

    Swing +1 opens to the left when looking along the wall, -1 to the right.
    """

    at: float
    width: float
    kind: str = "door"
    swing: int = 1

    def __post_init__(self):
        if self.kind not in {"door", "double", "window", "gap"} or self.swing not in (-1, 1):
            raise ConversionError("Use door, double, window or gap and swing 1 or -1")
        if not (0 <= self.at < math.inf and 0 < self.width < math.inf):
            raise ConversionError("Opening offset must be nonnegative and width positive")


class Plan(d.View):
    """A drafting view with architectural symbols. Wall points lie on the centerline."""

    def wall(self, a, b, *, thickness=200, openings=()):
        length = math.dist(a, b)
        direction = d._unit(a, b)
        normal = (-direction[1], direction[0])
        half = thickness / 2
        if not 0 < half < math.inf:
            raise ConversionError("Wall thickness must be positive")

        def point(x, y=0):
            return self(d._along(d._along(a, direction, x), normal, y))

        def solid(start, end):
            if end > start:
                d._solid(self.plot, self.thick)
                self.plot.polygon(
                    [point(start, -half), point(end, -half), point(end, half), point(start, half)],
                    fill=True,
                )

        cursor = 0
        for opening in sorted(openings, key=lambda item: item.at):
            left = opening.at
            right = left + opening.width
            if left < cursor or right > length:
                raise ConversionError("Openings must fit inside the wall without overlap")
            solid(cursor, left)
            cursor = right
            d._solid(self.plot, self.thin)
            if opening.kind == "window":
                for y in (-half, 0, half):
                    self.plot.line(point(left, y), point(right, y))
            elif opening.kind != "gap":
                angle = math.degrees(math.atan2(*direction[::-1]))
                count = 2 if opening.kind == "double" else 1
                radius = opening.width / count
                y = opening.swing * half
                for i, x in enumerate((left, right)[:count]):
                    hinge = point(x, y)
                    self.plot.line(hinge, point(x, y + opening.swing * radius))
                    self.plot.arc(
                        hinge,
                        self.length(radius),
                        angle + 180 * i,
                        opening.swing * (1 - 2 * i) * 90,
                    )
        solid(cursor, length)

    def room(self, name, corner, size, *, area=True):
        """Label a clear rectangular room and return its floor area in square meters."""
        w, h = size
        if min(w, h) <= 0:
            raise ConversionError("Room dimensions must be positive")
        square = w * h / 1_000_000
        x, y = self(corner)
        width = self.length(w)
        center = y + self.length(h) / 2
        d._solid(self.plot, self.thin)
        lines = [name, f"{square:.1f} m2"] if area else [name]
        height = min(self.size, self.length(h) / (2 * len(lines)))
        for i, text in enumerate(lines):
            offset = ((len(lines) - 1) / 2 - i) * height * 1.6
            d.label(
                self.plot,
                Frame(x + width * 0.05, center + offset - height / 2, width * 0.9, height),
                text,
                size=height,
            )
        return square

    def columns(self, origin, columns, rows, pitch, *, width=400):
        """Draw square structural columns centered at regular grid intersections."""
        if width <= 0:
            raise ConversionError("Column width must be positive")
        d._solid(self.plot, self.thick)
        for x, y in d.array(origin, columns, rows, pitch):
            self.plot.rect(self(x - width / 2, y - width / 2), (self.length(width),) * 2, fill=True)

    def stairs(self, corner, size, steps, *, landing=0):
        """Rectangular stair rising along +Y with a landing at its upper end."""
        x, y = corner
        w, h = size
        if steps < 1 or w <= 0 or not 0 <= landing < h:
            raise ConversionError("Stairs need positive dimensions, steps and room for the flight")
        d._solid(self.plot, self.thin)
        self.plot.rect(self(corner), (self.length(w), self.length(h)))
        for i in range(1, steps + bool(landing)):
            at = y + (h - landing) * i / steps
            self.plot.line(self(x, at), self(x + w, at))
        tip = self(x + w / 2, y + 0.9 * (h - landing))
        self.plot.line(self(x + w / 2, y + 0.1 * (h - landing)), tip)
        d._arrow(self.plot, tip, (0, 1), min(self.size, self.length(h - landing) / 4))


@dataclass(frozen=True)
class Building:
    """A rectangular footprint and floor-to-floor heights shared by all sheets."""

    width: float
    depth: float
    heights: tuple[float, ...]

    def __post_init__(self):
        if not self.heights or not all(
            0 < v < math.inf for v in (self.width, self.depth, *self.heights)
        ):
            raise ConversionError("Give positive width, depth and storey heights")

    @property
    def levels(self):
        return tuple(accumulate(self.heights, initial=0))

    def perimeter(self, view: Plan, *, thickness=200, **walls):
        """Openings are measured from the left on horizontal walls and bottom on vertical ones."""
        w, h = self.width, self.depth
        sides = {
            "south": ((0, 0), (w, 0)),
            "north": ((0, h), (w, h)),
            "west": ((0, 0), (0, h)),
            "east": ((w, 0), (w, h)),
        }
        if walls.keys() - sides.keys():
            raise ConversionError("Use south, north, west or east for openings")
        for side, ends in sides.items():
            view.wall(*ends, thickness=thickness, openings=walls.get(side, ()))

    def elevation(self, view, *, end=False, windows=(), sill=900, height=1600):
        """Repeat window bays (offset, width) on each floor of the facade."""
        span = self.depth if end else self.width
        windows = tuple(windows)
        d._solid(view.plot, view.thick)
        view.plot.rect(view(0, 0), (view.length(span), view.length(self.levels[-1])))
        d._solid(view.plot, view.thin)
        for base, top in pairwise(self.levels):
            if base:
                view.plot.line(view(0, base), view(span, base))
            for x, w in windows:
                if (
                    x < 0
                    or w <= 0
                    or x + w > span
                    or sill < 0
                    or height <= 0
                    or base + sill + height > top
                ):
                    raise ConversionError("Window must fit its facade and storey")
                view.plot.rect(view(x, base + sill), (view.length(w), view.length(height)))

    def section(self, view, *, end=False, slab=250, wall=200):
        """Cut across the exterior walls and floor slabs."""
        span = self.depth if end else self.width
        if not 0 < slab < min(self.heights) or not 0 < wall < span / 2:
            raise ConversionError("Slab and wall thickness must fit the building")
        d._solid(view.plot, view.thick)
        for y in self.levels:
            view.plot.rect(view(0, y - slab), (view.length(span), view.length(slab)), fill=True)
        for x in (0, span - wall):
            view.plot.rect(view(x, 0), (view.length(wall), view.length(self.levels[-1])), fill=True)
