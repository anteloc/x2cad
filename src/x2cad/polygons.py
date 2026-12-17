"""HP-GL/2 polygon memory, solid clipping and physical hatch lines."""

import math
from copy import copy
from itertools import pairwise

import pyclipper as pc

from .coordinates import clip_segment
from .curves import circular_arc
from .errors import ConversionError, UnsupportedFeatureError
from .geometry import UNITS_PER_MM, Fill, Trace, check_point

RECTANGLES = {"EA", "ER", "RA", "RR"}
POLYGON_COMMANDS = {"PM", "FP", "EP", "FT", "WG", "EW", *RECTANGLES}
_SCALE = 100_000  # Clipper uses integer coordinates. Input distances here are mm.


def validate_polygon(name, values, active):
    if active and name not in {
        "PA",
        "PR",
        "PD",
        "PU",
        "CI",
        "AA",
        "AR",
        "AT",
        "RT",
        "BZ",
        "BR",
        "PM",
        "DF",
        "IN",
    }:
        raise ConversionError(f"{name} is invalid inside polygon mode")
    if name in {"IN", "DF"}:
        return False
    if name == "PM":
        mode = values[0] if values else 0
        if len(values) > 1 or mode not in {0, 1, 2} or active != (mode != 0):
            raise ConversionError("Invalid PM polygon transition")
        return mode != 2
    if name == "FT" and values:
        if values[0] not in {1, 2, 3, 4}:
            raise UnsupportedFeatureError("Only solid and hatched FT fills are supported")
        if len(values) > 3 or (len(values) > 1 and values[1] < 0):
            raise ConversionError("Invalid FT parameters")
    if name in RECTANGLES and len(values) != 2:
        raise ConversionError(f"{name} requires two coordinates")
    if name in {"EW", "WG"}:
        if len(values) == 3:
            values.append(5.0)
        if len(values) != 4 or not 0.5 <= values[3] <= 180:
            raise ConversionError(f"Invalid {name} wedge")
    if name == "FP" and (len(values) > 1 or (values and values[0] not in (0, 1))):
        raise ConversionError("Invalid FP fill rule")
    if name == "EP" and values:
        raise ConversionError("EP takes no parameters")
    return active


def _integer(paths):
    return pc.scale_to_clipper(paths, _SCALE)


def _physical(paths):
    return tuple(tuple((x / _SCALE, y / _SCALE) for x, y in path) for path in paths)


def _rule(fill):
    return pc.PFT_EVENODD if fill.rule == "evenodd" else pc.PFT_NONZERO


def _check_contours(fill):
    # Validate physical coordinates before scaling to Clipper's fixed-width integers.
    for ring in fill.contours:
        for point in ring:
            check_point(point)


def solid_regions(fill: Fill):
    """Resolve winding into distinct outer boundaries and their immediate holes."""
    _check_contours(fill)
    clip = pc.Pyclipper()
    try:
        clip.AddPaths(_integer(fill.contours), pc.PT_SUBJECT, True)
        tree = clip.Execute2(pc.CT_UNION, _rule(fill), _rule(fill))
    except pc.ClipperException as exc:
        raise ConversionError("Invalid polygon during fill normalization") from exc
    pending = list(tree.Childs)
    while pending:
        outer = pending.pop()
        yield _physical([outer.Contour, *(hole.Contour for hole in outer.Childs)])
        for hole in outer.Childs:
            pending.extend(hole.Childs)


def clipped_fill(fill, bounds):
    _check_contours(fill)
    if not bounds:
        return fill
    x0, y0, x1, y1 = (v / UNITS_PER_MM for v in bounds)
    if x0 >= x1 or y0 >= y1:
        return None
    if all(x0 <= x <= x1 and y0 <= y <= y1 for ring in fill.contours for x, y in ring):
        return fill
    check_point((x0, y0))
    check_point((x1, y1))
    clip = pc.Pyclipper()
    try:
        clip.AddPaths(_integer(fill.contours), pc.PT_SUBJECT, True)
        clip.AddPath(_integer([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), pc.PT_CLIP, True)
        result = clip.Execute(pc.CT_INTERSECTION, _rule(fill), pc.PFT_NONZERO)
    except pc.ClipperException as exc:
        raise ConversionError("Invalid polygon during clipping") from exc
    return Fill(_physical(result), fill.pen, fill.rule) if result else None


def hatch(fill, spacing, angle=0):
    """Intersect equally spaced parallel lines with the entire compound path."""
    if not math.isfinite(spacing) or spacing < 1 / UNITS_PER_MM:
        raise ConversionError("Hatch spacing must be at least 0.025 mm")
    _check_contours(fill)
    theta = math.radians(angle)
    c, s = math.cos(theta), math.sin(theta)
    along, across = zip(
        *((x * c + y * s, y * c - x * s) for ring in fill.contours for x, y in ring)
    )
    left, right = min(along) - 1, max(along) + 1
    start, stop = math.ceil(min(across) / spacing), math.floor(max(across) / spacing)
    if stop - start > 100_000:
        raise ConversionError("Too many hatch lines. Increase hatch spacing")
    if start > stop:
        return []
    lines = [
        [(u * c - i * spacing * s, u * s + i * spacing * c) for u in (left, right)]
        for i in range(start, stop + 1)
    ]
    clip = pc.Pyclipper()
    try:
        clip.AddPaths(_integer(lines), pc.PT_SUBJECT, False)
        clip.AddPaths(_integer(fill.contours), pc.PT_CLIP, True)
        result = clip.Execute2(pc.CT_INTERSECTION, pc.PFT_NONZERO, _rule(fill))
    except pc.ClipperException as exc:
        raise ConversionError("Invalid polygon during hatching") from exc
    return [Trace(path, fill.pen) for path in _physical(pc.OpenPathsFromPolyTree(result))]


def _mm(points):
    return tuple((x / UNITS_PER_MM, y / UNITS_PER_MM) for x, y in points)


class Polygons:
    def __init__(self):
        self.active = False
        self.rings = []
        self.edges = []
        self.current = []
        self.edge = []
        self.fill_type = 1
        self.patterns = {}

    def configure(self, coordinates, name, values):
        if name == "SC" and not values:
            for kind, (spacing, angle, scaled) in self.patterns.items():
                if scaled:
                    self.patterns[kind] = (spacing * abs(coordinates.factors[0]), angle, False)
        if name != "RO" or not self.edges and not self.rings:
            coordinates.configure(name, values)
            return
        previous = copy(coordinates)
        coordinates.configure(name, values)

        def rotate(p):
            return coordinates.physical(previous.user(p))

        self.edges = [[rotate(p) for p in edge] for edge in self.edges]
        self.rings = [
            _mm(rotate((x * UNITS_PER_MM, y * UNITS_PER_MM)) for x, y in ring)
            for ring in self.rings
        ]

    def move(self, point, down):
        if self.current and down:
            if not self.edge:
                self.edge.append(self.current[-1])
            self.edge.append(point)
        elif self.edge:
            self.edges.append(self.edge)
            self.edge = []
        self.current.append(point)

    def close(self, position, down):
        if self.current:
            position = self.current[0]
            if position != self.current[-1]:
                self.move(position, down)
            if len(set(self.current)) >= 3:
                self.rings.append(_mm(self.current))
            if self.edge:
                self.edges.append(self.edge)
            self.current, self.edge = [], []
        return position

    def _outline(self, pen, bounds):
        for edge in self.edges:
            active = []
            for a, b in pairwise(edge):
                part = clip_segment(a, b, bounds)
                if active and (not part or active[-1] != part[0]):
                    yield Trace(_mm(active), pen)
                    active = []
                if part:
                    if not active:
                        active.append(part[0])
                    active.append(part[1])
            if active:
                yield Trace(_mm(active), pen)

    def _paint(self, pen, rule, coordinates):
        if not self.rings:
            return []
        fill = clipped_fill(Fill(tuple(self.rings), pen, rule), coordinates.bounds)
        if not fill:
            return []
        if self.fill_type in {1, 2}:
            return [fill]
        spacing, angle, scaled = self.patterns[self.fill_type]
        if spacing:
            if scaled:
                spacing *= abs(coordinates.factors[0])
        elif coordinates.p2 is not None:
            spacing = math.dist(coordinates.p1, coordinates.p2) / 100
        else:
            raise ConversionError("Default hatch spacing requires IP or --page-size-mm")
        return [
            line
            for turn in ([0, 90] if self.fill_type == 4 else [0])
            for line in hatch(fill, spacing / UNITS_PER_MM, angle + coordinates.angle + turn)
        ]

    def command(self, name, values, position, down, coordinates, pen):
        if name == "PM":
            mode = values[0] if values else 0
            if mode == 0:
                self.active = True
                self.saved_down = down
                self.rings, self.edges, self.current = [], [], [position]
            else:
                position = self.close(position, down)
                if mode == 2:
                    self.active = False
                    down = self.saved_down
            return position, down, []
        if name == "FT":
            if not values:
                self.patterns.clear()
            self.fill_type = int(values[0]) if values else 1
            spacing, angle, scaled = self.patterns.get(self.fill_type, (0, 0, False))
            if len(values) >= 2:
                spacing, scaled = values[1], bool(coordinates.scale)
            if len(values) == 3:
                angle = values[2]
            self.patterns[self.fill_type] = spacing, angle, scaled
            return position, down, []
        if name in RECTANGLES:
            target = values
            if name.endswith("R"):
                target = tuple(a + b for a, b in zip(coordinates.user(position), values))
            x, y = position
            u, v = coordinates.physical(target)
            ring = [position, (u, y), (u, v), (x, v), position]
            self.rings = [_mm(ring)] if x != u and y != v else []
            self.edges = [ring]
        if name in {"EW", "WG"}:
            radius, start, sweep, chord = values
            sweep = max(-360, min(360, sweep))
            center = coordinates.user(position)
            a = math.radians(start % 360)
            first = (center[0] + radius * math.cos(a), center[1] + radius * math.sin(a))
            ring = [coordinates.physical(first)]
            ring.extend(coordinates.physical(p) for p in circular_arc(first, center, sweep, chord))
            if abs(sweep) < 360:
                ring = [position, *ring, position]
            self.rings = [_mm(ring)] if len(set(ring)) >= 3 else []
            self.edges = [ring]
        if not pen.index:
            return position, down, []
        if name.startswith("E"):
            items = list(self._outline(pen, coordinates.bounds))
        else:
            rule = "nonzero" if name == "FP" and values and values[0] else "evenodd"
            items = self._paint(pen, rule, coordinates)
        return position, down, items
