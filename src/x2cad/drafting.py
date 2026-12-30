"""Engineering drawing conventions on a Plot: sheets, views, dimensions and symbols.

It follows ISO practice: sheet frames with grid zones (ISO 5457), title blocks (ISO 7200),
line types and widths (ISO 128), dimensions (ISO 129-1), and simplified springs, threads
and bearings (ISO 2162, 6410 and 8826). Model points are in model millimeters. Offsets,
radii of dimension arcs and text sizes are in sheet millimeters.

Each call selects the pens it needs, and leaves the line type and the fill style solid.
"""

import math
from dataclasses import dataclass
from itertools import combinations, pairwise

from .checks import MIN_TEXT
from .dsl import CHARACTER_WIDTH, Plot
from .errors import ConversionError
from .geometry import Frame, segments_cross

THICK, THIN = 1, 2  # Default pens: visible outlines and frames; dimensions, symbols and text.
LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"  # Zone letters skip I and O.
ARROW_HALF_ANGLE = math.radians(15)  # A closed, filled arrowhead with a 30° point.
HATCH_ANGLES = (45, -45, 30, -30, 60, -60)  # Adjacent parts get different directions.


def pens(plot: Plot, group: float = 0.5, *, thick: int = THICK, thin: int = THIN) -> None:
    """Define black pens for an ISO 128 line group: 0.5 gives 0.5 mm thick and 0.25 mm thin."""
    plot.pen(thin, color="black", width=group / 2)
    plot.pen(thick, color="black", width=group)


def _unit(a, b):
    d = math.dist(a, b)
    if d == 0:
        raise ConversionError("Dimension points must be distinct")
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def _along(p, u, t):
    return (p[0] + u[0] * t, p[1] + u[1] * t)


def _width(text: str, size: float) -> float:
    return len(text) * CHARACTER_WIDTH * size


def _number(value: float, decimals: int) -> str:
    text = f"{value:.{decimals}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def _arrow(plot: Plot, tip, u, length: float) -> None:
    """A filled arrowhead with its tip at `tip`, pointing along the unit vector u."""
    base = _along(tip, u, -length)
    half = length * math.tan(ARROW_HALF_ANGLE)
    left, right = _along(base, (-u[1], u[0]), half), _along(base, (u[1], -u[0]), half)
    plot.polygon([tip, left, right], fill=True, outline=False)


def _solid(plot: Plot, pen: int) -> None:
    plot.line_type()
    plot.fill_style("solid")
    plot.pen(pen)


class View:
    """A view of a model on the sheet. `origin` is where model (0, 0) lies on the sheet,
    and `scale` is sheet millimeters per model millimeter, such as 1/20 or 2.

    Dimensions measure the model, so their values are model millimeters.
    """

    unit = 1.0  # Millimeters per model unit, for models drawn in other units.

    def __init__(self, plot: Plot, origin, scale: float = 1, *, size=2.5, thick=THICK, thin=THIN):
        if not isinstance(plot, Plot):
            raise ConversionError("View needs a Plot")
        if not math.isfinite(scale) or scale <= 0:
            raise ConversionError("View scale must be a positive number")
        self.plot, self.origin, self.scale = plot, tuple(origin), scale
        self.size, self.thick, self.thin = size, thick, thin
        self.arrow = size  # Arrowhead length.

    def __call__(self, x, y=None):
        """The sheet point of a model point, given as (x, y) or as x, y."""
        if y is None:
            x, y = x
        return (self.origin[0] + self.length(x), self.origin[1] + self.length(y))

    def points(self, points) -> list:
        return [self(p) for p in points]

    def length(self, value: float) -> float:
        return value * self.unit * self.scale

    @property
    def ratio(self) -> str:
        """The scale as drawings write it, such as 1:20 or 2:1."""
        if self.scale >= 1:
            return f"{self.scale:g}:1"
        return f"1:{1 / self.scale:.6g}"

    def title(self, at, name: str, subtitle: str | None = None, *, anchor="bottom-left") -> None:
        """Write the view's name and scale, such as SECTION A-A  1:2, with an optional subtitle."""
        _solid(self.plot, self.thin)
        self.plot.text(at, f"{name}  {self.ratio}", size=2 * self.size, anchor=anchor)
        if subtitle:
            below = (at[0], at[1] - 0.9 * self.size)
            small = max(MIN_TEXT, 0.75 * self.size)
            self.plot.text(below, subtitle, size=small, anchor=anchor.replace("bottom", "top"))

    # Dimensions

    def _value(self, sheet_length: float, text: str, decimals: int) -> str:
        return text.replace("{}", _number(sheet_length / self.length(1), decimals))

    def _dimension_line(self, a, b, text, *, arrows=(True, True), text_inside=None, at=0.5):
        """Draw a dimension line from a to b with arrowheads, and its text above it at the
        fraction `at` of the way from a to b.

        Arrows go outside, pointing in, when the line is too short for them. The text goes
        beyond b when it does not fit between the ends, or when `text_inside` is False.
        """
        plot, size, arrow = self.plot, self.size, self.arrow
        u = _unit(a, b)
        length = math.dist(a, b)
        roomy = length >= 2 * arrow + 1
        fits = _width(text, size) + 2 <= length if text_inside is None else text_inside
        _solid(plot, self.thin)
        plot._annotation("dimension", a, b)
        if roomy:
            plot.line(a, b)
        else:
            plot.line(_along(a, u, -arrow - 1.5), _along(b, u, arrow + 1.5))
        for point, outward, wanted in ((a, (-u[0], -u[1]), arrows[0]), (b, u, arrows[1])):
            if wanted:
                _arrow(plot, point, outward if roomy else (-outward[0], -outward[1]), arrow)
        # Text reads from the bottom or the right of the sheet, above the line.
        flip = not -90 < math.degrees(math.atan2(u[1], u[0])) <= 90 + 1e-9
        reading = (-u[0], -u[1]) if flip else u
        up = (-reading[1], reading[0])
        angle = math.degrees(math.atan2(reading[1], reading[0]))
        gap = 0.4 * size
        if fits:
            half = (_width(text, size) / 2 + 1) / length  # Keep the text between the ends.
            middle = _along(a, u, length * min(max(at, half), 1 - half))
            plot.text(_along(middle, up, gap), text, size=size, anchor="bottom", angle=angle)
        else:  # On an extension of the line beyond b.
            start = _along(b, u, 1 if roomy else arrow + 1.5)
            plot.line(b, _along(start, u, _width(text, size) + 0.5))
            at = _along(_along(start, u, 0.5), up, gap)
            anchor = "bottom-right" if flip else "bottom-left"
            plot.text(at, text, size=size, anchor=anchor, angle=angle)

    def _extension(self, point, line_point, n) -> None:
        """An extension line from a feature point across to just beyond the dimension line."""
        d = (line_point[0] - point[0]) * n[0] + (line_point[1] - point[1]) * n[1]
        if abs(d) > 1.5:
            s = 1 if d > 0 else -1
            self.plot.line(_along(point, n, s * 1), _along(point, n, d + s * 2))

    def linear(self, a, b, offset: float, *, axis=None, text="{}", decimals=0, at=0.5) -> None:
        """Dimension the distance between model points a and b, `offset` sheet mm from a.

        `axis` "x" measures horizontally (positive offsets go up), "y" vertically (positive
        go right), and None along a→b (positive go left of a→b). `{}` in `text` is the value,
        written at the fraction `at` of the way along the dimension line, such as 0.7 to keep
        a diameter's text off the axis.
        """
        A, B = self(a), self(b)
        if axis == "x":
            u, n = (1.0 if B[0] >= A[0] else -1.0, 0.0), (0.0, 1.0)
        elif axis == "y":
            u, n = (0.0, 1.0 if B[1] >= A[1] else -1.0), (1.0, 0.0)
        elif axis is None:
            u = _unit(A, B)
            n = (-u[1], u[0])
        else:
            raise ConversionError('axis must be "x", "y" or None')
        reach = (B[0] - A[0]) * u[0] + (B[1] - A[1]) * u[1]
        P = _along(A, n, offset)
        Q = _along(P, u, reach)
        _solid(self.plot, self.thin)
        self._extension(A, P, n)
        self._extension(B, Q, n)
        self._dimension_line(P, Q, self._value(abs(reach), text, decimals), at=at)

    def chain(self, points, offset: float, *, axis="x", text="{}", decimals=0) -> None:
        """Dimension consecutive model points on one line, `offset` sheet mm from the first."""
        n = (0, 1) if axis == "x" else (1, 0)
        first = self(points[0])
        for a, b in pairwise(points):
            A = self(a)
            shift = (first[0] - A[0]) * n[0] + (first[1] - A[1]) * n[1]
            self.linear(a, b, offset + shift, axis=axis, text=text, decimals=decimals)

    def baseline(self, points, offset: float, *, step=None, axis="x", text="{}", decimals=0):
        """Dimension every model point from the first, on lines stacked `step` sheet mm apart."""
        step = 3 * self.size if step is None else step
        for i, b in enumerate(points[1:]):
            away = offset + math.copysign(step * i, offset)
            self.linear(points[0], b, away, axis=axis, text=text, decimals=decimals)

    def radius(
        self, center, r: float, *, angle=45, text="R{}", decimals=0, at=0.5, outside=False
    ) -> None:
        """Dimension the radius of an arc from its center, with one arrowhead on the arc.
        `at` places the text along the line, such as 0.8 to keep it near the arc, and
        `outside` puts it beyond the arc instead, for arcs around other parts."""
        C = self(center)
        a = math.radians(angle)
        P = _along(C, (math.cos(a), math.sin(a)), self.length(r))
        value = self._value(self.length(r), text, decimals)
        inside = False if outside else None
        self._dimension_line(C, P, value, arrows=(False, True), text_inside=inside, at=at)

    def diameter(self, center, r: float, *, angle=45, text="Ø{}", decimals=0) -> None:
        """Dimension a circle's diameter across its center, with the text outside the circle."""
        C = self(center)
        u = (math.cos(math.radians(angle)), math.sin(math.radians(angle)))
        R = self.length(r)
        value = self._value(2 * R, text, decimals)
        self._dimension_line(_along(C, u, -R), _along(C, u, R), value, text_inside=False)

    def angular(self, vertex, start: float, end: float, radius: float, *, text="{}°", decimals=0):
        """Dimension the angle from `start` to `end` degrees, counterclockwise, with an arc of
        `radius` sheet mm about the model vertex, and extension lines along both sides."""
        V = self(vertex)
        sweep = (end - start) % 360 or 360
        _solid(self.plot, self.thin)
        for a in (start, start + sweep):
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            self.plot.line(V, _along(V, u, radius + 2))
        self.plot.arc(V, radius, start, sweep)
        for a, sign in ((math.radians(start), -1), (math.radians(start + sweep), 1)):
            tip = _along(V, (math.cos(a), math.sin(a)), radius)
            _arrow(self.plot, tip, (-math.sin(a) * sign, math.cos(a) * sign), self.arrow)
        value = text.replace("{}", _number(sweep, decimals))
        m = math.radians(start + sweep / 2)
        # Clear the arc by half the text's extent along the radius, plus a gap.
        reach = abs(_width(value, self.size) / 2 * math.cos(m)) + abs(self.size / 2 * math.sin(m))
        at = _along(V, (math.cos(m), math.sin(m)), radius + reach + 0.6)
        self.plot.text(at, value, size=self.size, anchor="center")

    def leader(self, target, at, text: str, *, dot=False) -> None:
        """A note on a leader from the sheet point `at` to a model target: an arrowhead on
        an edge or, with `dot`, a dot on a surface. The text sits on a horizontal shoulder
        that points away from the target."""
        T = self(target)
        _solid(self.plot, self.thin)
        self.plot.line(at, T)
        self.plot._annotation("leader", at, T)
        if dot:
            self.plot.circle(T, 0.4, fill=True)
        else:
            _arrow(self.plot, T, _unit(at, T), self.arrow)
        side = -1 if T[0] > at[0] else 1
        end = (at[0] + side * (_width(text, self.size) + 1), at[1])
        self.plot.line(at, end)
        anchor = "bottom-right" if side < 0 else "bottom-left"
        self.plot.text(
            (at[0] + side * 0.5, at[1] + 0.4 * self.size), text, size=self.size, anchor=anchor
        )

    # Lines and marks

    def center_line(self, a, b, *, extend=2.0) -> None:
        """A center line between model points, extending `extend` sheet mm beyond both."""
        A, B = self(a), self(b)
        u = _unit(A, B)
        _solid(self.plot, self.thin)
        self.plot.line_type("center")
        self.plot.line(_along(A, u, -extend), _along(B, u, extend))
        self.plot.line_type()

    def center_mark(self, center, r: float, *, extend=2.0) -> None:
        """Center lines across a circle of model radius r. Each starts on a dash at the center."""
        C = self(center)
        _solid(self.plot, self.thin)
        self.plot.line_type("center")
        for a in (0, 90, 180, 270):
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            self.plot.line(C, _along(C, u, self.length(r) + extend))
        self.plot.line_type()

    def cutting_plane(self, a, b, name: str, *, look="left") -> None:
        """A section plane from model point a to b: a thin center line with thick ends,
        arrows looking to the `look` side of a→b, and the section letter at each arrow."""
        A, B = self(a), self(b)
        u = _unit(A, B)
        side = 1 if look == "left" else -1 if look == "right" else None
        if side is None:
            raise ConversionError('look must be "left" or "right"')
        n = (-u[1] * side, u[0] * side)
        end = 2 * self.size
        _solid(self.plot, self.thick)
        self.plot.line(A, _along(A, u, end))
        self.plot.line(_along(B, u, -end), B)
        self.plot.pen(self.thin)
        self.plot.line_type("center")
        self.plot.line(_along(A, u, end), _along(B, u, -end))
        self.plot.line_type()
        for point, out in ((A, -1), (B, 1)):
            tip = _along(point, n, 2.5 * self.size)
            self.plot.line(point, tip)
            _arrow(self.plot, tip, n, self.arrow)
            letter = _along(_along(point, n, 1.5 * self.size), u, out * 1.2 * self.size)
            self.plot.text(letter, name, size=1.6 * self.size, anchor="center")

    def detail(self, center, r: float, name: str) -> None:
        """Ring a detail with a thin circle of model radius r, lettered outside it."""
        C = self(center)
        R = self.length(r)
        _solid(self.plot, self.thin)
        self.plot.circle(C, R)
        at = _along(C, (math.sqrt(0.5), math.sqrt(0.5)), R + 0.6 * self.size)
        self.plot.text(at, name, size=1.6 * self.size, anchor="bottom-left")

    def balloons(self, items, *, y=None, x=None, gap=1.0) -> None:
        """Number parts with balloons on a straight rail at sheet `y` (or `x`), with leaders
        ending in a dot on each model target. Leaders never cross."""
        if (x is None) == (y is None):
            raise ConversionError("balloons need either a rail y or a rail x")
        r = self.size
        horizontal = y is not None
        targets = [self(t) for _, t in items]
        along = [t[0] if horizontal else t[1] for t in targets]
        order = sorted(range(len(items)), key=along.__getitem__)
        slots, last = [], -math.inf
        for i in order:  # Spread the balloons along the rail so they do not overlap.
            last = max(along[i], last + 2 * r + gap)
            slots.append(last)
        shift = sum(slots) / len(slots) - sum(along) / len(along) if slots else 0
        centers = [(s - shift, y) if horizontal else (x, s - shift) for s in slots]
        owner = list(order)
        untangled = False
        while not untangled:  # Swapping crossing leaders shortens them, so this ends.
            untangled = True
            for i, j in combinations(range(len(owner)), 2):
                if segments_cross(centers[i], targets[owner[i]], centers[j], targets[owner[j]]):
                    owner[i], owner[j] = owner[j], owner[i]
                    untangled = False
        _solid(self.plot, self.thin)
        for center, k in zip(centers, owner):
            target = targets[k]
            if math.dist(center, target) > r:
                start = _along(center, _unit(center, target), r)
                self.plot.line(start, target)
                self.plot._annotation("leader", start, target)
            self.plot.circle(target, 0.4, fill=True)  # The leader's dot on the part.
            self.plot.circle(center, r)
            self.plot.text(center, str(items[k][0]), size=self.size, anchor="center")

    def grid(self, step: float, xs, ys, *, names=("X", "Z"), pen=None) -> None:
        """Model coordinate grid lines every `step` model mm over the ranges xs and ys,
        labeled with `names`, such as the X and Z body grid of vehicle drawings. Labels sit
        beside their lines at the low ends, clear of datum lines drawn along the ranges."""
        _solid(self.plot, self.thin if pen is None else pen)
        size = max(MIN_TEXT, 0.72 * self.size)
        for k in range(math.ceil(xs[0] / step), math.floor(xs[1] / step) + 1):
            v = k * step
            x, y = self(v, ys[0])
            self.plot.line((x, y), self(v, ys[1]))
            self.plot.text((x - 0.6, y - 0.8), f"{names[0]}{v:g}", size=size, anchor="top-right")
        for k in range(math.ceil(ys[0] / step), math.floor(ys[1] / step) + 1):
            v = k * step
            x, y = self(xs[0], v)
            self.plot.line((x, y), self(xs[1], v))
            self.plot.text((x - 0.8, y + 0.6), f"{names[1]}{v:g}", size=size, anchor="bottom-right")

    # Simplified representations

    def spring(self, a, b, diameter: float, coils: int) -> None:
        """A compression spring in view from model point a to b (ISO 2162 simplified)."""
        A, B = self(a), self(b)
        u = _unit(A, B)
        n = (-u[1], u[0])
        half, length = self.length(diameter) / 2, math.dist(A, B)
        points = [  # From the outer diameter at a, crossing it 2 × coils times.
            _along(_along(A, u, length * k / (2 * coils)), n, half if k % 2 else -half)
            for k in range(2 * coils + 1)
        ]
        _solid(self.plot, self.thick)
        self.plot.line(*points)

    def bearing(self, center, width: float, height: float) -> None:
        """A rolling bearing as a rectangle with a free-standing upright cross (ISO 8826-1)."""
        cx, cy = center
        corner = self(cx - width / 2, cy - height / 2)
        _solid(self.plot, self.thick)
        self.plot.rect(corner, (self.length(width), self.length(height)))
        arm = 0.3 * self.length(min(width, height))
        C = self(center)
        self.plot.line((C[0] - arm, C[1]), (C[0] + arm, C[1]))
        self.plot.line((C[0], C[1] - arm), (C[0], C[1] + arm))

    def thread(self, a, b, major: float, minor=None, *, end=True) -> None:
        """An external thread in view along the model axis a→b (ISO 6410): crests thick,
        roots thin, and a thick limit line across at b."""
        minor = 0.85 * major if minor is None else minor
        A, B = self(a), self(b)
        n = (-_unit(A, B)[1], _unit(A, B)[0])
        for d, pen in ((major, self.thick), (minor, self.thin)):
            _solid(self.plot, pen)
            for s in (1, -1):
                h = s * self.length(d) / 2
                self.plot.line(_along(A, n, h), _along(B, n, h))
        if end:
            _solid(self.plot, self.thick)
            h = self.length(major) / 2
            self.plot.line(_along(B, n, -h), _along(B, n, h))

    def break_line(self, a, b) -> None:
        """A thin break line from model point a to b with a zigzag in the middle."""
        A, B = self(a), self(b)
        u = _unit(A, B)
        n = (-u[1], u[0])
        s = 0.6 * self.size
        middle = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        zig = [
            _along(middle, u, -s),
            _along(_along(middle, u, -s / 3), n, 1.2 * s),
            _along(_along(middle, u, s / 3), n, -1.2 * s),
            _along(middle, u, s),
        ]
        _solid(self.plot, self.thin)
        self.plot.line(A, *zig, B)


# Sheet-level parts


@dataclass(frozen=True)
class Sheet:
    """The drawing area inside the frame, divided into lettered rows and numbered columns."""

    frame: Frame
    columns: int
    rows: int

    def zone(self, point) -> str:
        """The grid reference of a sheet point, such as C4: row letter from the top, column."""
        f = self.frame
        col = min(max(int((point[0] - f.x) / f.width * self.columns), 0), self.columns - 1)
        row = min(max(int((f.y + f.height - point[1]) / f.height * self.rows), 0), self.rows - 1)
        return f"{LETTERS[row]}{col + 1}"


def sheet(plot: Plot, *, zones=True, size=3.5, thick=THICK, thin=THIN) -> Sheet:
    """Frame the page as ISO 5457 does: 20 mm margin on the left, 10 mm elsewhere, with
    centring marks and a grid of zones about 50 mm long, numbered and lettered in the margin."""
    width, height = plot.page
    frame = Frame(20, 10, width - 30, height - 20)
    if frame.width < 100 or frame.height < 100:
        raise ConversionError("The page is too small for an ISO 5457 frame")
    columns = 2 * round(frame.width / 100)
    rows = 2 * round(frame.height / 100)
    _solid(plot, thick)
    plot.rect((frame.x, frame.y), (frame.width, frame.height))
    right, top = frame.x + frame.width, frame.y + frame.height
    # Centring marks: from the trimmed edge, less 1 mm for the pen, to 5 mm inside the frame.
    plot.line((width / 2, 1), (width / 2, frame.y + 5))
    plot.line((width / 2, height - 1), (width / 2, top - 5))
    plot.line((1, height / 2), (frame.x + 5, height / 2))
    plot.line((width - 1, height / 2), (right - 5, height / 2))
    if zones:
        plot.pen(thin)
        for i in range(columns + 1):
            x = frame.x + frame.width * i / columns
            if 0 < i < columns:
                plot.line((x, frame.y), (x, frame.y - 5))
                plot.line((x, top), (x, top + 5))
            if i < columns:
                middle = x + frame.width / columns / 2
                for y in (frame.y - 5, top + 5):
                    plot.text((middle, y), str(i + 1), size=size, anchor="center")
        for j in range(rows + 1):
            y = top - frame.height * j / rows
            if 0 < j < rows:
                plot.line((frame.x, y), (frame.x - 5, y))
                plot.line((right, y), (right + 5, y))
            if j < rows:
                middle = y - frame.height / rows / 2
                for x in (frame.x - 5, right + 5):
                    plot.text((x, middle), LETTERS[j], size=size, anchor="center")
    return Sheet(frame, columns, rows)


def table(plot: Plot, corner, columns, rows, *, size=2.5, row=6.0, pen=THIN) -> Frame:
    """A table from its top-left sheet corner. `columns` are (heading, width) or
    (heading, width, "left" | "center" | "right"); `rows` are lists of cell texts."""
    x0, top = corner
    widths = [c[1] for c in columns]
    lines = [[c[0] for c in columns], *rows]
    height = row * len(lines)
    _solid(plot, pen)
    plot.rect((x0, top - height), (sum(widths), height))
    for i in range(1, len(lines)):
        plot.line((x0, top - i * row), (x0 + sum(widths), top - i * row))
    x = x0
    for k, column in enumerate(columns):
        if k:
            plot.line((x, top), (x, top - height))
        align = column[2] if len(column) > 2 else "left"
        at = {"left": x + 1.5, "center": x + column[1] / 2, "right": x + column[1] - 1.5}[align]
        for i, cells in enumerate(lines):
            if k < len(cells) and str(cells[k]):
                text_size = max(MIN_TEXT, 0.8 * size) if i == 0 else size
                plot.text((at, top - (i + 0.5) * row), str(cells[k]), size=text_size, anchor=align)
        x += column[1]
    return Frame(x0, top - height, sum(widths), height)


def projection_symbol(plot: Plot, center, height=8.0, *, first_angle=True, pen=THIN) -> None:
    """The ISO 5456-2 projection symbol: a truncated cone in side view, narrow end on the
    left, and its end view as two circles: to the right for first angle, left for third."""
    cx, cy = center
    big, small, length, gap = height / 2, height / 4, height, height / 2
    left = cx - (length + gap + 2 * big) / 2
    if first_angle:
        cone, circles = left, left + length + gap + big
    else:
        circles, cone = left + big, left + 2 * big + gap
    _solid(plot, pen)
    plot.polygon(
        [
            (cone, cy - small),
            (cone, cy + small),
            (cone + length, cy + big),
            (cone + length, cy - big),
        ]
    )
    plot.circle((circles, cy), big)
    plot.circle((circles, cy), small)
    plot.line_type("center")
    over = 0.2 * height  # Center lines overshoot the outlines.
    plot.line((left - over, cy), (left + length + gap + 2 * big + over, cy))
    plot.line((circles, cy - big - over), (circles, cy + big + over))
    plot.line_type()


def title_block(
    plot: Plot,
    area: Frame,
    title: str,
    fields,
    *,
    subtitle=None,
    width=180.0,
    columns=4,
    first_angle=True,
    size=2.5,
    thick=THICK,
    thin=THIN,
) -> Frame:
    """An ISO 7200 title block in the bottom-right corner of the drawing area, at most 180 mm
    wide: the title on top, then `fields` as (label, value) cells, and the projection symbol."""
    fields = list(fields.items() if isinstance(fields, dict) else fields)
    cells = [*fields, ("PROJECTION", None)]
    rows = math.ceil(len(cells) / columns)
    cell_w, cell_h, head = width / columns, 3.6 * size, 7 * size
    x0, y0 = area.x + area.width - width, area.y
    height = head + rows * cell_h
    _solid(plot, thin)
    for r in range(1, rows + 1):
        plot.line((x0, y0 + r * cell_h), (x0 + width, y0 + r * cell_h))
    for k, (label, value) in enumerate(cells):
        r, c = divmod(k, columns)
        x, top = x0 + c * cell_w, y0 + (rows - r) * cell_h
        if c:
            plot.line((x, top), (x, top - cell_h))
        plot.text((x + 1.2, top - 1.0), label, size=max(MIN_TEXT, 0.72 * size), anchor="top-left")
        if value is None:
            projection_symbol(
                plot,
                (x + 0.62 * cell_w, top - 0.58 * cell_h),
                0.5 * cell_h,
                first_angle=first_angle,
                pen=thin,
            )
        elif str(value):
            plot.text((x + 1.2, top - cell_h + 1.2), str(value), size=size, anchor="bottom-left")
    plot.text((x0 + 3, y0 + height - 0.42 * head), title, size=2 * size, anchor="left")
    if subtitle:
        small = max(MIN_TEXT, 0.8 * size)
        plot.text((x0 + 3, y0 + height - 0.8 * head), subtitle, size=small, anchor="left")
    plot.pen(thick)
    plot.rect((x0, y0), (width, height))
    return Frame(x0, y0, width, height)


def array(origin, columns, rows, pitch):
    """Points in row order, starting at the bottom left, in the caller's units."""
    if columns < 1 or rows < 1:
        raise ConversionError("An array needs positive row and column counts")
    for row in range(rows):
        for col in range(columns):
            yield origin[0] + col * pitch[0], origin[1] + row * pitch[1]


def cells(area: Frame, columns: int, rows: int, *, gap=10) -> list[Frame]:
    """Split a sheet area into equal frames in reading order."""
    if min(columns, rows) < 1 or gap < 0:
        raise ConversionError("Give positive rows and columns and a nonnegative gap")
    w = (area.width - (columns - 1) * gap) / columns
    h = (area.height - (rows - 1) * gap) / rows
    if min(w, h) <= 0:
        raise ConversionError("The gap leaves no space for views")
    top = area.y + area.height - h
    return [Frame(x, y, w, h) for x, y in array((area.x, top), columns, rows, (w + gap, -h - gap))]


def fit(plot, area: Frame, bounds, *, scale=None, **options) -> View:
    """Center (left, bottom, right, top) model bounds in a sheet frame at a usual scale."""
    x0, y0, x1, y1 = bounds
    if x1 < x0 or y1 < y0 or (x1 == x0 and y1 == y0):
        raise ConversionError("Give ordered model bounds with a nonzero span")
    if scale is None:
        room = min(
            size / span for size, span in ((area.width, x1 - x0), (area.height, y1 - y0)) if span
        )
        if not math.isfinite(room) or room <= 0:
            raise ConversionError("A view needs a positive drawing area")
        step = 10.0 ** math.floor(math.log10(room))
        scale = max(s * step for s in (0.5, 1, 2, 2.5, 5) if s * step <= room + 1e-12)
    if (x1 - x0) * scale > area.width + 1e-6 or (y1 - y0) * scale > area.height + 1e-6:
        raise ConversionError("The view does not fit at this scale")
    center = (
        area.x + (area.width - (x0 + x1) * scale) / 2,
        area.y + (area.height - (y0 + y1) * scale) / 2,
    )
    return View(plot, center, scale, **options)


def label(plot, area: Frame, text: str, *, size=3.5):
    """Center a one-line label in a sheet frame, shrinking it to fit."""
    if not text or min(area.width, area.height, size) <= 0:
        raise ConversionError("A label needs text, a positive size and a positive frame")
    height = min(size, area.height, area.width / _width(text, 1))
    plot.text(
        (area.x + area.width / 2, area.y + area.height / 2), text, size=height, anchor="center"
    )


@dataclass(frozen=True)
class SheetSet:
    """A consistent page, scale and title block for a set of named drawings."""

    project: str
    titles: tuple[str, ...]
    page: tuple[float, float] = (420, 297)
    scale: float = 1

    def new(self, number: int):
        """Return a Plot and the free Frame above its title block, numbered from one."""
        if not 1 <= number <= len(self.titles):
            raise ConversionError("Sheet number outside the set")
        plot = Plot(*self.page)
        pens(plot)
        plot.comment("Sheet", id="sheet")
        frame = sheet(plot).frame
        block = title_block(
            plot,
            frame,
            self.project,
            {
                "SHEET": f"{number} OF {len(self.titles)}",
                "SCALE": View(plot, (0, 0), self.scale).ratio,
                "UNITS": "mm",
            },
            subtitle=self.titles[number - 1],
        )
        return plot, Frame(
            frame.x + 5,
            frame.y + block.height + 5,
            frame.width - 10,
            frame.height - block.height - 10,
        )
