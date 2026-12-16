"""Drawing checks for the agent loop: text that overlaps text, text crossed by lines,
crossing leaders and dimension lines, and text too small to read.

Each warning names the section of each part involved, as its CO comment's id.
"""

import math
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations, pairwise

from .geometry import Trace, segments_cross
from .hpgl import ENCODING, interpret
from .sections import Program

MIN_TEXT = 1.8  # mm: the smallest ISO 3098 lettering, for A4 and A3 sheets.
CELL = 4.0  # mm: the grid that finds lines near text.
SHOWN = 20  # Warnings listed before the rest are only counted.


@dataclass(frozen=True)
class Label:
    """A label as Plot.text placed it: its origin corner, unit direction and cell size."""

    text: str
    start: tuple[float, float]
    direction: tuple[float, float]
    advance: float  # Per character, in mm.
    size: float
    section: str | None

    def bounds(self):
        """The inked area in the label's frame: its character cells, less the space that
        glyphs leave around them, as (left, low, right, high)."""
        length = len(self.text) * self.advance
        return (
            0.12 * self.advance,
            0.08 * self.size,
            length - 0.12 * self.advance,
            0.92 * self.size,
        )

    def box(self):
        """The inked area's corners on the sheet."""
        (x, y), (c, s) = self.start, self.direction
        left, low, right, high = self.bounds()
        return [
            (x + c * u - s * v, y + s * u + c * v)
            for u, v in ((left, low), (right, low), (right, high), (left, high))
        ]

    def local(self, point):
        """A point in the label's frame: along the text, then up from the baseline."""
        (x, y), (c, s) = self.start, self.direction
        dx, dy = point[0] - x, point[1] - y
        return (dx * c + dy * s, -dx * s + dy * c)


@dataclass(frozen=True)
class Annotation:
    kind: str  # "leader" or "dimension"
    a: tuple[float, float]
    b: tuple[float, float]
    section: str | None


def _in(section) -> str:
    """Where a part of the drawing is, as words to append: nothing before any comment."""
    return f" in {section}" if section else ""


def _where(point) -> str:
    return f"x {point[0]:.1f}, y {point[1]:.1f} mm"


def _cells(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    for i in range(math.floor(min(xs) / CELL), math.floor(max(xs) / CELL) + 1):
        for j in range(math.floor(min(ys) / CELL), math.floor(max(ys) / CELL) + 1):
            yield i, j


def _clip(label: Label, a, b):
    """The part of segment a-b inside the label's box, as a point and a length, or None."""
    (u0, v0), (u1, v1) = label.local(a), label.local(b)
    lo_u, lo_v, hi_u, hi_v = label.bounds()
    t0, t1 = 0.0, 1.0  # Liang-Barsky clipping in the label's frame.
    for p, q in (
        (-(u1 - u0), u0 - lo_u),
        (u1 - u0, hi_u - u0),
        (-(v1 - v0), v0 - lo_v),
        (v1 - v0, hi_v - v0),
    ):
        if p == 0:
            if q < 0:
                return None
        elif p < 0:
            t0 = max(t0, q / p)
        else:
            t1 = min(t1, q / p)
    if t1 - t0 <= 0:
        return None
    length = (t1 - t0) * math.dist(a, b)
    t = (t0 + t1) / 2
    return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])), length


def _separated(p, q) -> bool:
    """Whether two convex quadrilaterals do not overlap (separating axis theorem)."""
    for shape in (p, q):
        for (x0, y0), (x1, y1) in zip(shape, shape[1:] + shape[:1]):
            axis = (y0 - y1, x1 - x0)
            a = [axis[0] * x + axis[1] * y for x, y in p]
            b = [axis[0] * x + axis[1] * y for x, y in q]
            if max(a) <= min(b) or max(b) <= min(a):
                return True
    return False


def _segments(data: bytes):
    """Every drawn line segment with the id of the section that draws it."""
    program = Program.read(data)
    parts = [(None, interpret(program.preamble.encode(ENCODING)).items)]
    parts += [(s.id, program.items(s)) for s in program.sections if s.draws]
    for section, items in parts:
        for item in items:
            if isinstance(item, Trace):
                for a, b in pairwise(item.points):
                    if a != b:
                        yield section, a, b


def warnings(labels: list[Label], annotations: list[Annotation], data: bytes) -> list[str]:
    found = []
    small = defaultdict(list)
    for label in labels:
        if label.size < MIN_TEXT - 1e-9:
            small[label.section].append(label.size)
    for section, sizes in small.items():
        many = len(sizes) > 1
        smallest = f"{min(sizes):.2f}".rstrip("0").rstrip(".")
        found.append(
            f"{len(sizes)} {'texts' if many else 'text'}{_in(section)} "
            f"{'are' if many else 'is'} below {MIN_TEXT} mm high (smallest {smallest} mm)"
        )
    # Text over text.
    grid = defaultdict(list)
    for i, label in enumerate(labels):
        for cell in _cells(label.box()):
            grid[cell].append(i)
    pairs = {(i, j) for members in grid.values() for i, j in combinations(sorted(set(members)), 2)}
    for i, j in sorted(pairs):
        p, q = labels[i], labels[j]
        if not _separated(p.box(), q.box()):
            found.append(
                f'text "{p.text}"{_in(p.section)} overlaps "{q.text}"{_in(q.section)} '
                f"at {_where(p.box()[0])}"
            )
    # Lines through text.
    lines = defaultdict(list)
    for k, segment in enumerate(segments := list(_segments(data))):
        for cell in _cells(segment[1:]):
            lines[cell].append(k)
    for label in labels:
        near = sorted({k for cell in _cells(label.box()) for k in lines.get(cell, ())})
        crossing = {}
        for k in near:
            section, a, b = segments[k]
            hit = _clip(label, a, b)
            if hit and hit[1] > 0.05:
                crossing.setdefault(section, hit[0])
        if crossing:
            named = [s for s in crossing if s]
            owners = f" of {', '.join(named)}" if named else ""
            found.append(
                f'text "{label.text}"{_in(label.section)} is crossed by lines{owners} '
                f"at {_where(next(iter(crossing.values())))}"
            )
    # Leaders and dimension lines over each other.
    for p, q in combinations(annotations, 2):
        if segments_cross(p.a, p.b, q.a, q.b):
            kinds = f"{p.kind}s" if p.kind == q.kind else f"a {p.kind} and a {q.kind}"
            where = _where(_meet(p.a, p.b, q.a, q.b))
            named = list(dict.fromkeys(s for s in (p.section, q.section) if s))
            sections = f" in {' and '.join(named)}" if named else ""
            found.append(f"{kinds} cross{sections} at {where}")
    if len(found) > SHOWN:
        found = [*found[:SHOWN], f"and {len(found) - SHOWN} more drawing warnings"]
    return [f"WARNING: {text}" for text in found]


def _meet(a, b, c, d):
    """Where the lines through a-b and c-d meet."""
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
