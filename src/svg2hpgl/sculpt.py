"""Sculpt organic shapes as signed distance fields and draw them on a Plot.

A Shape is a field f(x, y) in millimeters, on the Plot's page coordinates (origin bottom left,
Y up): negative inside, zero on the outline and positive outside. Combine, blend and warp
shapes freely, then trace them onto a Plot with outline, hatch or contours.
Requires the sculpt extra: pip install 'svg2hpgl[sculpt]'.
"""

import math
from itertools import pairwise

try:
    import contourpy
    import numpy as np
except ImportError as exc:  # pragma: no cover - exercised only without the extra
    raise ImportError("svg2hpgl.sculpt requires: pip install 'svg2hpgl[sculpt]'") from exc

from .dsl import Plot
from .errors import ConversionError
from .geometry import Fill, Pen
from .polygons import hatch as hatch_lines

STEP = 0.25  # Grid spacing in mm used to trace outlines


def _point(p, name):
    try:
        x, y = map(float, p)
    except (TypeError, ValueError):
        raise ConversionError(f"{name} must be an (x, y) pair in millimeters") from None
    if not (math.isfinite(x) and math.isfinite(y)):
        raise ConversionError(f"{name} must be finite")
    return x, y


def _positive(value, name):
    if not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ConversionError(f"{name} must be a positive number of millimeters")
    return float(value)


class Shape:
    """A signed distance field. Operators: a | b union, a & b intersection, a - b difference."""

    def __init__(self, field):
        self.field = field
        self._traced = {}

    def __call__(self, x, y):
        return self.field(x, y)

    def __or__(self, other):
        return Shape(lambda x, y: np.minimum(self(x, y), other(x, y)))

    def __and__(self, other):
        return Shape(lambda x, y: np.maximum(self(x, y), other(x, y)))

    def __sub__(self, other):
        return Shape(lambda x, y: np.maximum(self(x, y), -other(x, y)))

    def move(self, dx, dy):
        return Shape(lambda x, y: self(x - dx, y - dy))

    def rotate(self, degrees, about=(0, 0)):
        """Turn counterclockwise by `degrees` around `about`."""
        cx, cy = _point(about, "about")
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        return Shape(
            lambda x, y: self(cx + c * (x - cx) + s * (y - cy), cy - s * (x - cx) + c * (y - cy))
        )

    def scale(self, factor, about=(0, 0)):
        f = _positive(factor, "factor")
        cx, cy = _point(about, "about")
        return Shape(lambda x, y: self(cx + (x - cx) / f, cy + (y - cy) / f) * f)

    def grow(self, r):
        """Offset the outline outward by r mm (inward if negative), rounding corners."""
        return Shape(lambda x, y: self(x, y) - r)

    def shell(self, thickness):
        """Keep a band of `thickness` mm centered on the outline."""
        t = _positive(thickness, "thickness") / 2
        return Shape(lambda x, y: np.abs(self(x, y)) - t)

    def pull(self, at, by, radius):
        """Drag the material around `at` by the vector `by`, fading out over `radius` mm.

        Pulling outward makes a bulge, pulling inward a dent. Keep |by| below `radius`.
        """
        ax, ay = _point(at, "at")
        bx, by_ = _point(by, "by")
        r2 = _positive(radius, "radius") ** 2

        def field(x, y):
            # Material at q moves to q + by·w(q); find q for each p by fixed-point iteration.
            qx, qy = x, y
            for _ in range(6):
                w = np.exp(-((qx - ax) ** 2 + (qy - ay) ** 2) / r2)
                qx, qy = x - bx * w, y - by_ * w
            return self(qx, qy)

        return Shape(field)

    def wobble(self, amount, size=10, seed=0):
        """Warp the shape with smooth noise of `amount` mm and feature `size` mm."""
        a = _positive(amount, "amount")
        rng = np.random.default_rng(seed)
        waves = rng.normal(size=(2, 6, 2)) / _positive(size, "size")
        phases = rng.uniform(0, math.tau, size=(2, 6))

        def offset(x, y, axis):
            return sum(
                np.sin(x * fx + y * fy + phase)
                for (fx, fy), phase in zip(waves[axis], phases[axis])
            ) / math.sqrt(3)

        return Shape(lambda x, y: self(x + a * offset(x, y, 0), y + a * offset(x, y, 1)))

    def _contours(self, plot, step):
        """Contour generator over the page, closed at the page border."""
        key = (plot.page, step)
        if key not in self._traced:
            width, height = plot.page
            x = np.arange(-step, width + 2 * step, step)
            y = np.arange(-step, height + 2 * step, step)
            z = np.broadcast_to(self(*np.meshgrid(x, y)), (len(y), len(x))).astype(float)
            if not np.isfinite(z).all():
                raise ConversionError("The shape's field is not finite on the page")
            z[[0, -1], :] = z[:, [0, -1]] = np.maximum(step, z.max())
            self._traced[key] = contourpy.contour_generator(
                x, y, z, line_type=contourpy.LineType.Separate
            )
        return self._traced[key]

    def rings(self, plot, level=0.0, step=STEP):
        """Closed outlines at `level` mm from the outline (negative is inside), within the page."""
        width, height = plot.page
        lines = self._contours(plot, _positive(step, "step")).lines(level)
        return [
            tuple(map(tuple, np.clip(line, 0, (width, height)))) for line in lines if len(line) > 2
        ]


# ------------------------------------------------------------------------- primitives


def circle(center, r):
    cx, cy = _point(center, "center")
    r = _positive(r, "r")
    return Shape(lambda x, y: np.hypot(x - cx, y - cy) - r)


def ellipse(center, rx, ry, angle=0):
    """Approximate distance field of an ellipse with semi-axes rx, ry turned by `angle`."""
    rx, ry = _positive(rx, "rx"), _positive(ry, "ry")
    cx, cy = _point(center, "center")
    shape = Shape(lambda x, y: (np.hypot((x - cx) / rx, (y - cy) / ry) - 1) * min(rx, ry))
    return shape.rotate(angle, (cx, cy)) if angle else shape


def box(center, size, round=0, angle=0):
    """Rectangle of (width, height) with corners rounded by `round` mm."""
    cx, cy = _point(center, "center")
    w, h = _point(size, "size")
    hx, hy = _positive(w, "width") / 2 - round, _positive(h, "height") / 2 - round
    if hx < 0 or hy < 0 or round < 0:
        raise ConversionError("box round must be between 0 and half the smaller side")

    def field(x, y):
        qx, qy = np.abs(x - cx) - hx, np.abs(y - cy) - hy
        outside = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
        return outside + np.minimum(np.maximum(qx, qy), 0) - round

    shape = Shape(field)
    return shape.rotate(angle, (cx, cy)) if angle else shape


def polygon(points, round=0):
    """Closed polygon through the points, optionally grown by `round` mm."""
    pts = [_point(p, "polygon point") for p in points]
    if len(pts) < 3:
        raise ConversionError("polygon needs at least 3 points")
    edges = list(pairwise(pts + pts[:1]))

    def field(x, y):
        d = np.full(np.shape(x), np.inf)
        inside = np.zeros(np.shape(x), bool)
        for (ax, ay), (bx, by) in edges:
            ex, ey, wx, wy = bx - ax, by - ay, x - ax, y - ay
            t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
            d = np.minimum(d, np.hypot(wx - ex * t, wy - ey * t))
            if ay != by:
                inside ^= ((ay > y) != (by > y)) & (x < ax + (y - ay) * ex / ey)
        return np.where(inside, -d, d) - round

    return Shape(field)


def capsule(a, b, ra, rb=None):
    """Segment from a to b with end radii ra and rb (a tapered, rounded stick)."""
    (ax, ay), (bx, by) = _point(a, "a"), _point(b, "b")
    ra = _positive(ra, "ra")
    rb = ra if rb is None else _positive(rb, "rb")
    length = math.dist((ax, ay), (bx, by))
    if length <= abs(ra - rb):  # One end circle contains the other.
        return circle((ax, ay), ra) if ra > rb else circle((bx, by), rb)
    # Exact uneven capsule distance (Inigo Quilez, sdUnevenCapsule).
    h = length**2
    ux, uy = bx - ax, by - ay
    k = ra - rb
    c = math.sqrt(h - k * k)

    def field(x, y):
        px, py = x - ax, y - ay
        qx = np.abs(px * uy - py * ux) / h
        qy = (px * ux + py * uy) / h
        cross = c * qy - k * qx
        n = qx * qx + qy * qy
        return np.where(
            cross < 0,
            np.sqrt(h * n) - ra,
            np.where(cross > c, np.sqrt(h * (n + 1 - 2 * qy)) - rb, c * qx + k * qy - ra),
        )

    return Shape(field)


def stroke(points, widths):
    """Brush stroke through joint points; `widths` is one diameter or one per point."""
    pts = [_point(p, "stroke point") for p in points]
    if len(pts) < 2:
        raise ConversionError("stroke needs at least 2 points")
    if isinstance(widths, (int, float)):
        widths = [widths] * len(pts)
    if len(widths) != len(pts):
        raise ConversionError("stroke needs one width or one width per point")
    radii = [_positive(w, "width") / 2 for w in widths]
    parts = [capsule(a, b, ra, rb) for a, b, ra, rb in zip(pts, pts[1:], radii, radii[1:])]
    return union(*parts)


# ------------------------------------------------------------------------- combinators


def union(*shapes):
    if not shapes:
        raise ConversionError("union needs at least one shape")
    return Shape(lambda x, y: np.minimum.reduce([s(x, y) for s in shapes]))


def smooth_union(*shapes, k):
    """Union that blends the joins over about `k` mm, like clay pressed together."""
    k = _positive(k, "k")
    if not shapes:
        raise ConversionError("smooth_union needs at least one shape")

    def field(x, y):
        d = shapes[0](x, y)
        for shape in shapes[1:]:
            e = shape(x, y)
            h = np.clip(0.5 + 0.5 * (e - d) / k, 0, 1)
            d = e + (d - e) * h - k * h * (1 - h)
        return d

    return Shape(field)


# ------------------------------------------------------------------------- rendering


def _draw(plot: Plot, ring):
    """Draw a ring, leaving out the parts that only run along the page border."""
    width, height = plot.page

    def on_border(a, b):
        return any(a[i] == b[i] in (0, size) for i, size in ((0, width), (1, height)))

    run = [ring[0]]
    for a, b in pairwise(ring):
        if on_border(a, b):
            if len(run) > 1:
                plot.line(*run)
            run = [b]
        else:
            run.append(b)
    if len(run) > 1:
        plot.line(*run)


def outline(plot: Plot, shape: Shape, step=STEP):
    """Draw the shape's outlines with the current pen."""
    for ring in shape.rings(plot, 0.0, step):
        _draw(plot, ring)


def contours(plot: Plot, shape: Shape, spacing, count, step=STEP):
    """Draw `count` lines inside the outline, every `spacing` mm, like an engraving."""
    spacing = _positive(spacing, "spacing")
    for i in range(1, count + 1):
        for ring in shape.rings(plot, -i * spacing, step):
            _draw(plot, ring)


def hatch(plot: Plot, shape: Shape, spacing, angle=0, cross=False, step=STEP):
    """Fill the shape, holes excluded, with parallel lines `spacing` mm apart."""
    rings = shape.rings(plot, 0.0, step)
    if not rings:
        return
    fill = Fill(tuple(rings), Pen(), "evenodd")
    for turn in (0, 90) if cross else (0,):
        for line in hatch_lines(fill, _positive(spacing, "spacing"), angle + turn):
            plot.line(*line.points)
