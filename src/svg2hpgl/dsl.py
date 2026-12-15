"""Draw with Python. Each Plot method emits native HP-GL/2 commands.

Coordinates are millimeters with the origin at the bottom left of the page and Y up.
Every shape starts with the pen up and ends with it up, so calls never depend on pen state.
"""

import math

from tinycss2.color3 import parse_color

from .errors import ConversionError
from .geometry import UNITS_PER_MM, page_size
from .hpgl import _pairs, commands, read_hpgl
from .sections import check_id, implicit_id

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
CHARACTER_WIDTH = 0.7  # Character advance as a fraction of the text size.


def _decimal(value: float) -> str:
    # HPGL numbers have no exponent form.
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def _xy(points, minimum: int, method: str) -> list[str]:
    try:
        stroke = [(float(x), float(y)) for x, y in points]
    except (TypeError, ValueError):
        raise ConversionError(f"{method} points must be (x, y) pairs in millimeters") from None
    if len(stroke) < minimum:
        raise ConversionError(f"{method} needs at least {minimum} points")
    return list(_pairs(stroke))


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


class Plot:
    """A page of width × height mm. Pen 1 (black, 0.35 mm) is selected."""

    def __init__(self, width: float, height: float):
        self.page = page_size((width, height))
        self._body: list[str] = []
        self._max_pen = 1
        self._ids: set[str] = set()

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
        newline = "" if self._body and self._body[-1].endswith("\n") else "\n"
        suffix = "" if id is None else f" {{#{id}}}"
        self._body.append(f'{newline}CO "{text}{suffix}";\n')

    def pen(self, number: int, *, color=None, width: float | None = None) -> None:
        """Select a pen. Pens 1–7 default to black, red, green, yellow, blue, magenta, cyan."""
        if not isinstance(number, int) or isinstance(number, bool) or not 1 <= number <= 255:
            raise ConversionError("Pen number must be an integer from 1 to 255")
        self._max_pen = max(self._max_pen, number)
        if color is not None:
            self._body.append(f"PC{number},{','.join(map(str, _rgb(color)))};")
        if width is not None:
            self._body.append(f"PW{_decimal(_positive(width, 'width'))},{number};")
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

    def line(self, *points) -> None:
        """Draw an open polyline through two or more points."""
        start, *rest = _xy(points, 2, "line")
        self._body.append(f"PU{start};PD{','.join(rest)};PU;")

    def polygon(self, points, *, fill: bool = False, outline: bool = True) -> None:
        """Draw a closed shape through three or more points."""
        start, *rest = _xy(points, 3, "polygon")
        self._area(f"PU{start};PM0;PD{','.join(rest)};PM2;", "FP;", "EP;", fill, outline)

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
        self._body.append(f"PU{begin};PD;AA{middle},{_sweep(sweep)};PU;")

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
        self._body.append(f"PU{first};PD;BZ{','.join(rest)};PU;")

    def text(
        self, at, string: str, *, size: float = 3.5, anchor: str = "bottom-left", angle: float = 0
    ) -> None:
        """Write printable ASCII. `size` is the character height in mm; `anchor` sits at `at`."""
        if not isinstance(string, str) or not string or not all(" " <= c <= "~" for c in string):
            raise ConversionError("text must be a nonempty string of printable ASCII characters")
        if anchor not in ANCHORS:
            raise ConversionError(f"anchor must be one of {', '.join(ANCHORS)}")
        (start,) = _xy([at], 1, "text")
        height = _positive(size, "size") / 10  # SI takes centimeters.
        cell = f"{_decimal(CHARACTER_WIDTH * height)},{_decimal(height)}"
        if "0" in cell.split(","):
            raise ConversionError("text size is too small")
        theta = math.radians(angle)
        direction = f"{_decimal(math.cos(theta))},{_decimal(math.sin(theta))}"
        self._body.append(f"SI{cell};LO{ANCHORS[anchor]};DI{direction};PU{start};LB{string}\x03;")

    def _area(self, setup: str, fill_command: str, outline_command: str, fill, outline) -> None:
        if not fill and not outline:
            raise ConversionError("Draw the shape with fill=True, outline=True or both")
        self._body.append(
            setup + (fill_command if fill else "") + (outline_command if outline else "")
        )

    def hpgl(self) -> bytes:
        """Return the validated HP-GL/2 program."""
        palette = 1 << self._max_pen.bit_length()
        header = f"IN;{f'NP{palette};' if palette > 2 else ''}SP1;PA;"
        data = (header + "".join(self._body) + "PU;SP0;\n").encode("ascii")
        read_hpgl(data)  # Raise ConversionError now rather than in a renderer or plotter.
        return data

    def summary(self) -> str:
        """Describe the program and warn about ink outside the page."""
        data = self.hpgl()
        ink = read_hpgl(data).ink_frame()  # Without a page, so nothing is clipped.
        width, height = self.page
        right, top = ink.x + ink.width, ink.y + ink.height
        bounds = f"x {ink.x:.1f}–{right:.1f}, y {ink.y:.1f}–{top:.1f}"
        lines = [
            f"{len(commands(data))} commands, {len(data)} bytes",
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
        return "\n".join(lines)
