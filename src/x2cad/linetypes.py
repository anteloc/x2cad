"""HP-GL/2 line types: UL defines dash patterns and LT selects one for later lines.

A pattern alternates pen-down and pen-up lengths, starting pen down, as percentages of
the LT pattern length. A zero pen-down length draws a dot. Fixed types (1 to 8) carry the
unused part of the pattern (the residue) into the next line. Adaptive types (-1 to -8)
fit whole patterns into every vector, which starts and ends with half of the first dash.
"""

import math
from bisect import bisect_left, bisect_right
from contextlib import contextmanager
from itertools import accumulate, pairwise

from .errors import ConversionError
from .geometry import UNITS_PER_MM, Trace

LINE_COMMANDS = {"LT", "UL"}
# Commands that restart a fixed pattern from its beginning (Table 22-11 of the manual).
RESTART = {"LT", "UL", "PW", "SP", "WU", "IN", "DF", "IP", "IR", "IW", "RO", "SC"}
DEFAULTS = {
    1: (0, 100),
    2: (50, 50),
    3: (70, 30),
    4: (80, 10, 0, 10),
    5: (70, 10, 10, 10),
    6: (50, 10, 10, 10, 10, 10),
    7: (70, 10, 0, 10, 0, 10),
    8: (50, 10, 0, 10, 10, 10, 0, 10),
}
_EPSILON = 1e-9


def validate_line(name: str, values, offset: int) -> None:
    if name == "LT":
        if list(values) == [99]:
            return
        if len(values) > 3 or (values and (not values[0].is_integer() or abs(values[0]) > 8)):
            raise ConversionError(f"Invalid LT line type at byte {offset}")
        if len(values) > 1 and values[1] <= 0:
            raise ConversionError(f"LT pattern length must be positive (byte {offset})")
        if len(values) > 2 and values[2] not in (0, 1):
            raise ConversionError(f"LT mode must be 0 or 1 (byte {offset})")
    elif values:
        gaps = values[1:]
        if not values[0].is_integer() or not 1 <= abs(values[0]) <= 8:
            raise ConversionError(f"UL index must be 1 to 8 (byte {offset})")
        if len(gaps) > 20 or any(g < 0 for g in gaps) or (gaps and sum(gaps) <= 0):
            raise ConversionError(f"Invalid UL pattern at byte {offset}")


def _at(points, lengths, s):
    i = min(max(bisect_right(lengths, s), 1), len(points) - 1)
    (x0, y0), (x1, y1) = points[i - 1], points[i]
    span = lengths[i] - lengths[i - 1]
    t = (s - lengths[i - 1]) / span if span else 0
    if t <= 0 or t >= 1:  # Exactly on a vertex, so that pieces meet there.
        return points[i - 1] if t <= 0 else points[i]
    return (x0 + t * (x1 - x0), y0 + t * (y1 - y0))


def dash(points, pattern, phase=0.0):
    """Split a polyline into pen-down pieces. `pattern` alternates down and up lengths in mm,
    and `phase` is how much of it earlier lines used. Return the pieces and the new phase."""
    total = sum(pattern)
    lengths = [0.0, *accumulate(math.dist(a, b) for a, b in pairwise(points))]
    length = lengths[-1]
    if not math.isfinite(total) or total <= 0 or not math.isfinite(phase):
        raise ConversionError("Invalid dash pattern length or offset")
    if length / total > 1_000_000:
        raise ConversionError("Line pattern too short. Increase the LT pattern length")
    starts = [0.0, *accumulate(pattern)]
    pieces = []
    base = -(phase % total)
    for _ in range(math.ceil((length - base) / total) + 1):
        for j in range(0, len(pattern), 2):
            a, b = base + starts[j], base + starts[j + 1]
            # Skip dashes that only touch an end of the line; keep dots on it.
            if (
                b < -_EPSILON
                or a > length + _EPSILON
                or (a < b and (b < _EPSILON or a > length - _EPSILON))
            ):
                continue
            a, b = max(a, 0.0), min(b, length)
            lo, hi = bisect_right(lengths, a), bisect_left(lengths, b)
            piece = (_at(points, lengths, a), *points[lo:hi], _at(points, lengths, b))
            pieces.append(piece[:1] if b - a < _EPSILON else piece)
        base += total
    return pieces, (phase + length) % total


class LineTypes:
    """The line type state of an HP-GL/2 program, applied to traces as they finish."""

    def __init__(self):
        self.patterns = dict(DEFAULTS)
        self.kind = None  # Solid.
        self.length, self.relative = 4.0, True  # The default: 4% of the P1-P2 diagonal.
        self.residue = 0.0

        self.previous = None

    def ends_stroke(self, name):
        return name in {"IN", "SP", "PW", "LT", "UL"} or (self.kind is not None and name in RESTART)

    def observe(self, name, values, position):
        # LT temporarily selects solid. LT99 can resume at the same physical point.
        if name == "LT" and not values:
            if self.kind is not None:
                self.previous = (self.kind, self.residue, position)
                self.kind, self.residue = None, 0.0
            return
        if name == "LT" and values[0] == 99:
            if self.kind is None and self.previous and math.dist(position, self.previous[2]) < 1e-8:
                self.kind, self.residue, _ = self.previous
                self.previous = None
            return
        if name in RESTART:
            self.previous = None
            self.residue = 0.0
        if name in {"IN", "DF"}:
            self.__init__()
        elif name == "UL":
            if not values:
                self.patterns = dict(DEFAULTS)
            else:
                index, gaps = abs(int(values[0])), values[1:]
                self.patterns[index] = (
                    tuple(100 * g / sum(gaps) for g in gaps) if gaps else DEFAULTS[index]
                )
        elif name == "LT":
            self.kind = int(values[0]) if values else None
            if len(values) > 1:
                self.length = values[1]
            if len(values) > 2:
                self.relative = values[2] == 0

    def _length(self, coordinates) -> float:
        if not self.relative:
            return self.length
        if coordinates.p2 is None:
            raise ConversionError("A relative LT pattern length requires IP or --page-size-mm")
        return self.length / 100 * math.dist(coordinates.p1, coordinates.p2) / UNITS_PER_MM

    def apply(self, items, coordinates) -> list:
        """Dash the traces among `items` in the current line type. Fills stay as they are."""
        if self.kind is None:
            return list(items)
        result = []
        for item in items:
            if not isinstance(item, Trace) or len(item.points) < 2:
                result.append(item)
            elif self.kind == 0:  # A dot at each point.
                result.extend(Trace((p,), item.pen) for p in item.points)
            else:
                result.extend(Trace(p, item.pen) for p in self._pieces(item.points, coordinates))
        return result

    def _pieces(self, points, coordinates):
        length = self._length(coordinates)
        pattern = self.patterns[abs(self.kind)]
        if self.kind > 0:
            pieces, self.residue = dash(points, [v * length / 100 for v in pattern], self.residue)
            return pieces
        pieces = []
        for a, b in pairwise(points):
            span = math.dist(a, b)
            if span:
                scaled = [v * span / max(1, round(span / length)) / 100 for v in pattern]
                # Start half a dash into the pattern, so the vector ends on half dashes too.
                for piece in dash((a, b), scaled, scaled[0] / 2)[0]:
                    if (
                        pieces
                        and len(piece) > 1
                        and len(pieces[-1]) > 1
                        and pieces[-1][-1] == piece[0]
                    ):
                        pieces[-1] = (*pieces[-1], *piece[1:])  # A dash across a vertex.
                    else:
                        pieces.append(piece)
        return pieces

    @contextmanager
    def fresh(self):
        """Shapes such as CI, EP and ER start their own pattern and keep the residue of lines."""
        saved, self.residue = self.residue, 0.0
        try:
            yield
        finally:
            self.residue = saved
