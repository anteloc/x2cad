"""Physical pen attributes and the indexed RGB plotter palette."""

import math

from .errors import ConversionError, UnsupportedFeatureError
from .geometry import BLACK, PEN_WIDTH_MM, UNITS_PER_MM, Pen

PEN_COMMANDS = {"SP", "NP", "PC", "WU", "PW"}
PALETTE = (
    (255, 255, 255),
    BLACK,
    (255, 0, 0),
    (0, 255, 0),
    (255, 255, 0),
    (0, 0, 255),
    (255, 0, 255),
    (0, 255, 255),
)


def validate_pen(name, values, offset):
    def index(v):
        return v.is_integer() and 0 <= v < 256

    if not values:
        return
    if name == "NP":
        valid = len(values) == 1 and values[0] in {2, 4, 8, 16, 32, 64, 128, 256}
    elif name == "SP":
        valid = len(values) == 1 and index(values[0])
    elif name == "PC":
        valid = len(values) in {1, 4} and all(map(index, values))
    elif name == "WU":
        valid = len(values) == 1 and values[0] in {0, 1}
    else:
        valid = 0 <= values[0] <= 32767 and (
            len(values) == 1 or (len(values) == 2 and index(values[1]))
        )
    if not valid:
        raise ConversionError(f"Invalid {name} pen parameters at byte {offset}")


class Pens:
    def __init__(self, selected=0):
        self.selected = selected
        self.limit = 256
        self.colors = {}
        self.relative = False
        self.widths = {}
        self.default = PEN_WIDTH_MM

    def configure(self, name, values):
        if name == "NP":
            self.limit = int(values[0]) if values else 256
            return
        if name == "WU":
            self.relative = bool(values and values[0])
            self.widths.clear()
            self.default = 0.1 if self.relative else PEN_WIDTH_MM
            return
        index = int(values[-1 if name == "PW" else 0]) if values else 0
        if name == "PW" and len(values) < 2:
            self.widths.clear()
            self.default = values[0] if values else (0.1 if self.relative else PEN_WIDTH_MM)
        elif index >= self.limit:
            raise ConversionError(f"{name} pen {index} exceeds NP palette size")
        elif name == "SP":
            self.selected = index
        elif name == "PW":
            self.widths[index] = values[0]
        elif not values:
            self.colors.clear()
        elif len(values) == 1:
            self.colors.pop(index, None)
        else:
            self.colors[index] = tuple(map(int, values[1:]))

    def current(self, coordinates) -> Pen:
        i = self.selected
        rgb = self.colors.get(i, PALETTE[i] if i < len(PALETTE) else BLACK)
        width = self.widths.get(i, self.default)
        if self.relative and width:
            if coordinates.p2 is None:
                raise ConversionError(
                    "WU1 requires explicit IP points or --page-size-mm WIDTH HEIGHT"
                )
            width *= math.dist(coordinates.p1, coordinates.p2) / (100 * UNITS_PER_MM)
        return Pen(rgb, width or 1 / UNITS_PER_MM, i)


class PenWriter:
    """Reserve explicit pen IDs, then assign other colors in first-use order."""

    def __init__(self, traces):
        reserved = {t.pen.index for t in traces if t.pen.index is not None}
        free = (i for i in range(2, 256) if i not in reserved)
        self.indices = {BLACK: 1}
        for trace in traces:
            pen = trace.pen
            if pen.index is None and pen.rgb not in self.indices:
                index = next(free, None)
                if index is None:
                    raise UnsupportedFeatureError("Too many SVG colors for 255 plotter pens")
                self.indices[pen.rgb] = index
        self.size = 1 << max(reserved | set(self.indices.values())).bit_length()
        self.colors = {1: BLACK}
        self.widths = {}
        self.selected = 1

    def select(self, pen):
        i = pen.index or self.indices[pen.rgb]
        output = []
        if self.colors.get(i) != pen.rgb:
            output.append(f"PC{i},{','.join(map(str, pen.rgb))};")
            self.colors[i] = pen.rgb
        if self.widths.get(i, PEN_WIDTH_MM) != pen.width:
            if not 0 < pen.width <= 32767:
                raise ConversionError("Stroke width outside PW range")
            width = f"{pen.width:.8f}".rstrip("0").rstrip(".")
            if width == "0":
                raise ConversionError("Stroke too thin for PW")
            output.append(f"PW{width},{i};")
            self.widths[i] = pen.width
        if i != self.selected:
            output.append(f"SP{i};")
            self.selected = i
        return "".join(output)
