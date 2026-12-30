"""Draw with Python. Each Plot method emits native HP-GL/2 commands.

Coordinates are millimeters with the origin at the bottom left of the page and Y up.
Every shape starts with the pen up and ends with it up, so calls never depend on pen state.
"""

import math

from tinycss2.color3 import parse_color

from .checks import Annotation, Label, warnings
from .errors import ConversionError
from .geometry import PEN_WIDTH_MM, UNITS_PER_MM, page_size
from .hpgl import ENCODING, _pairs
from .sections import Program, check_id, implicit_id

# Label origins (LO) by position of the anchor point on the text.
ANCHORS = {
    "bottom-left": 1,
    "left": 2,
    "top-left": 3,
    "bottom": 4,
    "center": 5,
    "top": 6,
    "bottom-right": 7,
    "right": 8,
    "top-right": 9,
}
FILL_TYPES = {"solid": 1, "hatch": 3, "crosshatch": 4}
# ISO 128-2 line types: (UL index, pen-down and pen-up lengths in line widths).
LINE_TYPES = {
    "hidden": (2, (12, 3)),  # Type 02, dashed: hidden outlines and edges.
    "center": (4, (24, 3, 0.5, 3)),  # Type 04, long dash dot: center and symmetry lines.
    "phantom": (6, (24, 3, 0.5, 3, 0.5, 3)),  # Type 05: adjacent parts, alternative positions.
    "dotted": (1, (0.5, 3)),  # Type 07.
}
CHARACTER_WIDTH = 0.7  # Character advance as a fraction of the text size.


def _decimal(value: float) -> str:
    # HPGL numbers have no exponent form.
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def _floats(points, minimum: int, method: str) -> list[tuple[float, float]]:
    try:
        stroke = [(float(x), float(y)) for x, y in points]
    except (TypeError, ValueError):
        raise ConversionError(f"{method} points must be (x, y) pairs in millimeters") from None
    if len(stroke) < minimum:
        raise ConversionError(f"{method} needs at least {minimum} points")
    return stroke


def _xy(points, minimum: int, method: str) -> list[str]:
    return list(_pairs(_floats(points, minimum, method)))


def _positive(value: float, name: str) -> float:
    if not math.isfinite(value) or value <= 0:
        raise ConversionError(f"{name} must be a positive number")
    return value


def _units(value: float, name: str) -> int:
    units = round(_positive(value, name) * UNITS_PER_MM)
    if units < 1:
        raise ConversionError(f"{name} must be at least 0.025 mm")
    return units


def _sweep(value: float) -> str:
    if not math.isfinite(value) or not 0 < abs(value) <= 360:
        raise ConversionError("sweep must be a nonzero angle from -360 to 360 degrees")
    return _decimal(value)


def _rgb(color) -> tuple[int, int, int]:
    if isinstance(color, str):
        parsed = parse_color(color)
        if parsed is None or parsed == "currentColor" or parsed.alpha != 1:
            raise ConversionError(f"Expected an opaque CSS color, got {color!r}")
        return tuple(round(min(1, max(0, v)) * 255) for v in parsed[:3])
    rgb = tuple(color)
    if len(rgb) != 3 or not all(isinstance(v, int) and 0 <= v <= 255 for v in rgb):
        raise ConversionError("color must be a CSS color or three integers from 0 to 255")
    return rgb


def _tangent(a, b, c, sign=1):
    """Centripetal Catmull-Rom derivative at b, between neighbors a and c, per unit knot."""
    da, dc = math.dist(a, b) ** 0.5, math.dist(b, c) ** 0.5
    if not da:  # An end or a repeated point: aim at the neighbor.
        return tuple(sign * (z - y) / dc for y, z in zip(b, c))
    return tuple(
        sign * ((y - x) / da - (z - x) / (da + dc) + (z - y) / dc) for x, y, z in zip(a, b, c)
    )


def spline_spans(p, closed: bool):
    """The cubic Béziers, as four points each, of the curve that `Plot.spline` draws."""
    n = len(p)
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = (
            p[(i + j) % n] if closed else p[min(max(i + j, 0), n - 1)] for j in (-1, 0, 1, 2)
        )
        if p1 != p2:
            d2 = math.dist(p1, p2) ** 0.5  # Knot spacing of the span.
            c1 = tuple(b + d2 / 3 * m for b, m in zip(p1, _tangent(p0, p1, p2)))
            c2 = tuple(c - d2 / 3 * m for c, m in zip(p2, _tangent(p3, p2, p1, -1)))
            yield p1, c1, c2, p2


class Plot:
    """A page of width × height mm. Pen 1 (black, 0.35 mm) is selected."""

    def __init__(self, width: float, height: float):
        self.page = page_size((width, height))
        self._body: list[str] = []
        self._max_pen = 1
        self._ids: set[str] = set()
        self._pen = 1
        self._widths: dict[int, float] = {}
        self._colors = {1: (0, 0, 0)}
        self._dash = None  # (UL index, pattern length in line widths, scale) when not solid.
        self._patterns: set[int] = set()
        self._section = None  # The id of the section being drawn, for the summary's checks.
        self._labels: list[Label] = []
        self._annotations: list[Annotation] = []
        self._notes: list[str] = []  # From drawing modules, for the summary.
        self._warnings: list[str] = []
        self._compiled = None
        self._overlays = {}  # Lay the drawing over the photos that it traces, for `draw`.

    def comment(self, text: str, *, id: str | None = None) -> None:
        """Start a section: a CO comment on its own line names the commands that follow.

        The section id defaults to a slug of the text. Pass `id` to keep it when the text changes.
        """
        if not isinstance(text, str) or not text or not all(" " <= c <= "~" for c in text):
            raise ConversionError("comment must be a nonempty string of printable ASCII characters")
        if '"' in text:
            raise ConversionError("comment cannot contain double quotes, which delimit CO")
        if "{#" in text:
            raise ConversionError("Pass the section id as id=, not as {#...} in the comment")
        key = implicit_id(text) if id is None else check_id(id)
        if key in self._ids:
            raise ConversionError(f"Section id {key!r} is already used. Pass a distinct id=")
        self._ids.add(key)
        self._section = key
        newline = "" if self._body and self._body[-1].endswith("\n") else "\n"
        suffix = "" if id is None else f" {{#{id}}}"
        self._body.append(f'{newline}CO "{text}{suffix}";\n')

    def pen(self, number: int, *, color=None, width: float | None = None) -> None:
        """Select a pen. Pens 1–7 default to black, red, green, yellow, blue, magenta, cyan."""
        if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= 255:
            raise ConversionError("Pen number must be an integer from 1 to 255")
        self._max_pen = max(self._max_pen, number)
        self._pen = number
        if color is not None:
            self._colors[number] = _rgb(color)
            self._body.append(f"PC{number},{','.join(map(str, self._colors[number]))};")
        if width is not None:
            self._widths[number] = _positive(width, "width")
            self._body.append(f"PW{_decimal(width)},{number};")
        self._body.append(f"SP{number};")

    def fill_style(self, kind: str = "solid", *, spacing: float = 1, angle: float = 0) -> None:
        """Fill later shapes solid or with lines `spacing` mm apart at `angle` degrees."""
        if kind not in FILL_TYPES:
            raise ConversionError(f"fill kind must be one of {', '.join(FILL_TYPES)}")
        if kind == "solid":
            self._body.append("FT1;")
        else:
            self._body.append(
                f"FT{FILL_TYPES[kind]},{_units(spacing, 'spacing')},{_decimal(angle)};"
            )

    def line_type(self, kind: str = "solid", *, scale: float = 1) -> None:
        """Draw later lines, outlines and hatch lines solid or in an ISO 128-2 pattern.

        Pattern lengths are proportional to the width of the pen that draws, times `scale`.
        """
        if kind == "solid":
            if self._dash:
                self._body.append("LT;")
            self._dash = None
            return
        if kind not in LINE_TYPES:
            raise ConversionError(f"line type must be solid, {', '.join(LINE_TYPES)}")
        index, pattern = LINE_TYPES[kind]
        if index not in self._patterns:
            percent = ",".join(_decimal(100 * v / sum(pattern)) for v in pattern)
            self._body.append(f"UL{index},{percent};")
            self._patterns.add(index)
        self._dash = (index, sum(pattern), _positive(scale, "scale"))

    def _restart(self) -> str:
        # Restart the pattern for each shape, so that it begins with a whole dash.
        if not self._dash:
            return ""
        index, length, scale = self._dash
        width = self._widths.get(self._pen, PEN_WIDTH_MM)
        return f"LT{index},{_decimal(length * width * scale)},1;"

    def line(self, *points) -> None:
        """Draw an open polyline through two or more points."""
        start, *rest = _xy(points, 2, "line")
        self._body.append(f"{self._restart()}PU{start};PD{','.join(rest)};PU;")

    def polygon(self, points, *, holes=(), fill: bool = False, outline: bool = True) -> None:
        """Draw a closed shape through three or more points, with any holes left unfilled."""
        start, *rest = _xy(points, 3, "polygon")
        shape = f"PU{start};PM0;PD{','.join(rest)};"
        for hole in holes:
            start, *rest = _xy(hole, 3, "polygon hole")
            shape += f"PM1;PU{start};PD{','.join(rest)};"
        self._area(f"{shape}PM2;", "FP;", "EP;", fill, outline)

    def rect(self, corner, size, *, fill: bool = False, outline: bool = True) -> None:
        """Draw a rectangle from a corner with (width, height). Negative sizes extend left/down."""
        (start,) = _xy([corner], 1, "rect")
        (extent,) = _xy([size], 1, "rect size")
        if "0" in extent.split(","):
            raise ConversionError("rect width and height must be nonzero")
        self._area(f"PU{start};", f"RR{extent};", f"ER{extent};", fill, outline)

    def circle(self, center, radius: float, *, fill: bool = False, outline: bool = True) -> None:
        (start,) = _xy([center], 1, "circle")
        circle = f"CI{_units(radius, 'radius')};"
        if not fill:
            self._area(f"PU{start};", "", circle, fill, outline)
        else:
            self._area(f"PU{start};PM0;{circle}PM2;", "FP;", "EP;", fill, outline)

    def arc(self, center, radius: float, start: float, sweep: float) -> None:
        """Draw an arc from angle `start`, turning `sweep` degrees counterclockwise."""
        (middle,) = _xy([center], 1, "arc")
        x, y = center
        a = math.radians(start)
        r = _positive(radius, "radius")
        (begin,) = _xy([(x + r * math.cos(a), y + r * math.sin(a))], 1, "arc")
        self._body.append(f"{self._restart()}PU{begin};PD;AA{middle},{_sweep(sweep)};PU;")

    def wedge(
        self,
        center,
        radius: float,
        start: float,
        sweep: float,
        *,
        fill: bool = False,
        outline: bool = True,
    ) -> None:
        """Draw a pie slice from angle `start`, turning `sweep` degrees counterclockwise."""
        (middle,) = _xy([center], 1, "wedge")
        shape = f"{_units(radius, 'radius')},{_decimal(start)},{_sweep(sweep)};"
        self._area(f"PU{middle};", f"WG{shape}", f"EW{shape}", fill, outline)

    def bezier(self, start, *controls) -> None:
        """Draw cubic Bézier curves: start, then (control 1, control 2, end) per curve."""
        first, *rest = _xy([start, *controls], 4, "bezier")
        if len(rest) % 3:
            raise ConversionError("bezier needs controls in threes: control 1, control 2, end")
        self._body.append(f"{self._restart()}PU{first};PD;BZ{','.join(rest)};PU;")

    def spline(self, points, *, closed=False, fill=False, outline=True) -> None:
        """Draw a smooth curve through the points as native Béziers. Repeat a point for a corner.

        The curve is a centripetal Catmull-Rom spline, which neither overshoots nor loops where
        points are unevenly spaced. Each span between two points is one exact cubic Bézier.
        """
        p = _floats(points, 2, "spline")
        if fill and not closed:
            raise ConversionError("Only a closed spline can be filled")
        controls = [point for span in spline_spans(p, closed) for point in span[1:]]
        if not controls:
            raise ConversionError("spline needs at least two distinct points")
        start, *rest = _xy([p[0], *controls], 1, "spline")
        curve = f"PU{start};PD;BZ{','.join(rest)};"
        if closed:
            self._area(f"{curve.replace('PD;', 'PM0;PD;', 1)}PM2;", "FP;", "EP;", fill, outline)
        elif not outline:
            raise ConversionError("Draw the shape with fill=True, outline=True or both")
        else:
            self._body.append(f"{self._restart()}{curve}PU;")

    def text(
        self, at, string: str, *, size: float = 3.5, anchor: str = "bottom-left", angle: float = 0
    ) -> None:
        """Write a label. `size` is the character height in mm; `anchor` sits at `at`.

        Use printable ASCII, plus Roman-8 symbols such as Ø ± ° for dimensions.
        """
        if not isinstance(string, str) or not string or not string.isprintable():
            raise ConversionError("text must be a nonempty string of printable characters")
        try:
            string.encode(ENCODING)
        except UnicodeEncodeError:
            raise ConversionError(
                f"text {string!r} has characters outside HP Roman-8, such as ² ³ ×. "
                "Use ASCII or Roman-8 symbols such as Ø ± °"
            ) from None
        if anchor not in ANCHORS:
            raise ConversionError(f"anchor must be one of {', '.join(ANCHORS)}")
        (start,) = _xy([at], 1, "text")
        height = _positive(size, "size") / 10  # SI takes centimeters.
        cell = f"{_decimal(CHARACTER_WIDTH * height)},{_decimal(height)}"
        if "0" in cell.split(","):
            raise ConversionError("text size is too small")
        theta = math.radians(angle)
        c, s = math.cos(theta), math.sin(theta)
        column, row = divmod(ANCHORS[anchor] - 1, 3)
        advance, size = CHARACTER_WIDTH * size, height * 10
        shift = advance * len(string) * column / 2
        corner = (at[0] - c * shift + s * size * row / 2, at[1] - s * shift - c * size * row / 2)
        color = self._colors.get(self._pen)
        self._labels.append(Label(string, corner, (c, s), advance, size, self._section, color))
        direction = f"{_decimal(c)},{_decimal(s)}"
        self._body.append(f"SI{cell};LO{ANCHORS[anchor]};DI{direction};PU{start};LB{string}\x03;")

    def _annotation(self, kind: str, a, b) -> None:
        """Record a leader or dimension line, which drawing modules add, for the checks."""
        self._annotations.append(Annotation(kind, tuple(a), tuple(b), self._section))

    def _warning(self, text: str) -> None:
        """Record a problem that a drawing module found, for the summary."""
        self._warnings.append(f"{text} in {self._section}" if self._section else text)

    def _area(self, setup: str, fill_command: str, outline_command: str, fill, outline) -> None:
        if not fill and not outline:
            raise ConversionError("Draw the shape with fill=True, outline=True or both")
        self._body.append(
            self._restart()
            + setup
            + (fill_command if fill else "")
            + (outline_command if outline else "")
        )

    def _compile(self):
        palette = 1 << self._max_pen.bit_length()
        header = f"IN;{f'NP{palette};' if palette > 2 else ''}SP1;PA;"
        data = (header + "".join(self._body) + "PU;SP0;\n").encode(ENCODING)
        if self._compiled is None or self._compiled[0] != data:
            program = Program.read(data)
            self._compiled = data, program, program.drawing().ink_frame()
        return self._compiled

    def hpgl(self) -> bytes:
        """Return the validated HP-GL/2 program."""
        return self._compile()[0]

    def summary(self, *, full=False) -> str:
        """Describe the program and warn about ink outside the page."""
        data, program, ink = self._compile()
        width, height = self.page
        right, top = ink.x + ink.width, ink.y + ink.height
        bounds = f"x {ink.x:.1f}–{right:.1f}, y {ink.y:.1f}–{top:.1f}"
        lines = [
            f"{len(program.tokens)} commands, {len(data)} bytes",
            f"page {width:g} × {height:g} mm; ink {bounds} mm",
        ]
        for edge, overflow in (
            ("left", -ink.x),
            ("bottom", -ink.y),
            ("right", right - width),
            ("top", top - height),
        ):
            if overflow > 0.01:
                lines.append(f"WARNING: ink extends {overflow:.1f} mm past the {edge} edge")
        lines += self._notes
        lines += [f"WARNING: {text}" for text in dict.fromkeys(self._warnings)]
        lines += warnings(self._labels, self._annotations, program, full=full)
        return "\n".join(lines)
