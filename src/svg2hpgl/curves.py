"""Sample curves in output coordinates, keeping the endpoints and axis extrema."""

import math
from collections.abc import Callable, Iterator

from fontTools.misc.bezierTools import (
    calcCubicParameters,
    calcQuadraticParameters,
    segmentPointAtT,
    solveQuadratic,
)
from svgelements import Arc

from .errors import ConversionError, UnsupportedFeatureError
from .geometry import Point

TOLERANCE_MM = 0.02


def _parameters(acceleration: float, tolerance: float, extrema: list[float]) -> Iterator[float]:
    # Linear interpolation over a parameter interval h errs by at most max|p''| h² / 8.
    steps = math.sqrt(acceleration / (8 * tolerance))
    if not math.isfinite(steps) or steps > 100_000:
        raise ConversionError("Curve is too large to approximate at the required precision")
    start = 0.0
    for stop in sorted([t for t in extrema if 0 < t < 1] + [1.0]):
        if stop - start < 1e-12:
            continue
        count = max(1, math.ceil(steps * (stop - start)))
        for i in range(1, count):
            yield start + (stop - start) * i / count
        if stop < 1 - 1e-12:
            yield stop
        start = stop


def bezier_points(points: list[Point], tolerance: float = TOLERANCE_MM) -> Iterator[Point]:
    """Yield the chord endpoints of a quadratic or cubic, excluding the starting point."""
    if len(points) == 3:
        a = (0, 0)
        b, c, _ = calcQuadraticParameters(*points)
    else:
        a, b, c, _ = calcCubicParameters(*points)
    # p'' is linear, so its largest norm is at an endpoint.
    acceleration = max(math.hypot(*(6 * x * t + 2 * y for x, y in zip(a, b))) for t in (0, 1))
    extrema = []
    for x, y, z in zip(a, b, c):
        extrema.extend(solveQuadratic(3 * x, 2 * y, z))
    for t in _parameters(acceleration, tolerance, extrema):
        yield segmentPointAtT(points, t)
    yield points[-1]


def svg_arc_points(arc: Arc, transform: Callable) -> Iterator[Point]:
    if not arc.sweep:
        if arc.start != arc.end:
            yield transform(arc.end)
        return

    # Apply the affine map to both ellipse axes. Shear can make them nonorthogonal.
    center = transform(arc.center)
    u = [x - y for x, y in zip(transform(arc.prx), center)]
    v = [x - y for x, y in zip(transform(arc.pry), center)]
    acceleration = math.hypot(*u, *v) * arc.sweep**2
    start = arc.get_start_t()
    extrema = []
    for x, y in zip(u, v):
        angle = math.atan2(y, x)
        for theta in (angle, angle + math.pi):
            extrema.append(((theta - start) % math.copysign(math.tau, arc.sweep)) / arc.sweep)
    for t in _parameters(acceleration, TOLERANCE_MM, extrema):
        yield transform(arc.point_at_t(start + t * arc.sweep))
    yield transform(arc.end)


def chord_count(sweep: float, chord: float) -> int:
    # Allow for roundoff in a sweep computed from three points.
    return max(1, math.ceil(abs(sweep) / chord - 1e-10))


def circular_arc(start: Point, center: Point, sweep: float, chord: float) -> Iterator[Point]:
    """Rotate the original radius vector to avoid accumulating endpoint drift."""
    dx, dy = start[0] - center[0], start[1] - center[1]
    count = chord_count(sweep, chord)
    for i in range(1, count + 1):
        angle = sweep * i / count
        if angle % 360 == 0:
            yield start
            continue
        if angle % 90 == 0:
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[int(angle / 90) % 4]
        else:
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        yield center[0] + dx * c - dy * s, center[1] + dx * s + dy * c


def three_point_kind(start: Point, via: Point, end: Point) -> str:
    """Classify the special AT/RT cases before asking a library for a circle."""
    if via == start or via == end:
        return "line"
    if start == end:
        return "circle"
    ax, ay = via[0] - start[0], via[1] - start[1]
    bx, by = via[0] - end[0], via[1] - end[1]
    if not math.isclose(ax * by, ay * bx, rel_tol=1e-14, abs_tol=1e-14):
        return "arc"
    if ax * bx + ay * by > 0:
        raise UnsupportedFeatureError(
            "Collinear AT/RT reversal requires picture-frame window limits"
        )
    return "line"


def three_point_arc(start: Point, via: Point, end: Point, chord: float) -> Iterator[Point]:
    if three_point_kind(start, via, end) == "line":
        yield end
        return
    arc = Arc(start=start, control=via, end=end)
    vertices = list(circular_arc(start, tuple(arc.center), math.degrees(arc.sweep), chord))
    vertices[-1] = end
    yield from vertices
