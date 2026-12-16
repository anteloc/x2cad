"""Fixed-cell label placement for HP-GL/2 labels in ASCII and HP Roman-8."""

import math
import re

from .errors import ConversionError, UnsupportedFeatureError
from .geometry import UNITS_PER_MM, Fill, check_point
from .polygons import clipped_fill
from .typography import label_glyphs

LABEL_COMMANDS = {"LB", "SI", "SR", "DI", "DR", "LO", "CP", "ES", "SL"}
_RESET_MARGIN = {"AA", "AR", "AT", "BZ", "BR", "DI", "DR", "LO", "PA", "PR", "RO", "RT"}


def terminator(text, pos):
    if pos == len(text) or text[pos] == ";":
        return "\x03", False, pos
    char = text[pos]
    if char in "\x00\x05\x1b":
        raise ConversionError("Invalid DT terminator")
    pos += 1
    print_end = False
    if text[pos : pos + 1] == ",":
        mode = re.match(r",\s*([01])(?=;|\s|[a-zA-Z]|$)", text[pos:])
        if not mode:
            raise ConversionError("Invalid DT mode")
        print_end = mode[1] == "0"
        pos += mode.end()
    return char, print_end, pos


def validate_label(name, values):
    if not values:
        return
    if name == "LO":
        valid = len(values) == 1 and (
            values[0] in range(1, 10) or values[0] in range(11, 20) or values[0] == 21
        )
    elif name == "SL":
        valid = len(values) == 1
    elif name == "ES":
        valid = len(values) <= 2
    else:
        valid = len(values) == 2
        if name in {"DI", "DR"}:
            valid = valid and any(values)
        if name in {"SI", "SR"}:
            valid = valid and all(values)
    if not valid or any(not -32768 <= v <= 32767 for v in values):
        raise ConversionError(f"Invalid {name} label parameters")


class Labels:
    def __init__(self):
        self.settings = {}
        self.margin = None

    def observe(self, name, values):
        if name in {"IN", "DF"}:
            self.settings.clear()
            self.margin = None
        elif name in _RESET_MARGIN or (name in {"PU", "PD"} and values):
            self.margin = None

    def _metrics(self, coordinates):
        def percent(pair):
            if coordinates.p2 is None:
                raise ConversionError(
                    "Relative label size or direction requires IP or --page-size-mm"
                )
            return tuple(v * (b - a) / 100 for v, a, b in zip(pair, coordinates.p1, coordinates.p2))

        if "SR" in self.settings:
            width, height = (v / UNITS_PER_MM for v in percent(self.settings["SR"] or (0.75, 1.5)))
        elif self.settings.get("SI"):
            width, height = (v * 10 for v in self.settings["SI"])
        else:
            width, height = 25.4 / 9, 2.69
        if "DR" in self.settings:
            run, rise = percent(self.settings["DR"] or (1, 0))
        else:
            run, rise = self.settings.get("DI") or (1, 0)
        theta = math.atan2(rise, run) + math.radians(coordinates.angle)
        c, s = math.cos(theta), math.sin(theta)
        return (c * width, s * width), (-s * height, c * height)

    def command(self, command, position, coordinates, pen):
        name, values = command.name, command.values
        if name not in {"LB", "CP"}:
            other = {"SI": "SR", "SR": "SI", "DI": "DR", "DR": "DI"}.get(name)
            self.settings.pop(other, None)
            self.settings[name] = values
            return position, []
        if self.margin is None:
            self.margin = position
        base, vertical = self._metrics(coordinates)
        extra, leading = (self.settings.get("ES", ()) + (0, 0))[:2]
        advance = tuple(v * (1 + extra) for v in base)
        line = tuple(v * 1.5 * (1 + leading) for v in vertical)

        def shift(point, delta, count):
            result = tuple(p + v * count * UNITS_PER_MM for p, v in zip(point, delta))
            check_point(result, scale=1)
            return result

        def lines(point, count):
            self.margin = shift(self.margin, line, count)
            return shift(point, line, count)

        if name == "CP":
            if not values:
                return lines(self.margin, -1), []
            return lines(shift(position, advance, values[0]), values[1]), []

        origin = int((self.settings.get("LO") or (1,))[0])
        column, row = divmod((origin % 10) - 1, 3)
        slant = (self.settings.get("SL") or (0,))[0]
        items = []
        # Runs of characters, split at control codes such as CR and LF.
        for text in re.findall(r"[^\x00-\x1f\x7f]+|[\x00-\x1f\x7f]", command.text):
            if text == "\r":
                position = self.margin
            elif text == "\n":
                position = lines(position, -1)
            elif text == "\b":
                position = shift(position, advance, -1)
            elif text == "\t":
                position = shift(position, advance, 8)
            elif not text.isprintable():
                raise UnsupportedFeatureError(f"Unsupported label control {text!r}")
            else:
                start = shift(position, advance, -column * len(text) / 2)
                start = shift(start, vertical, -row / 2)
                if 11 <= origin <= 19:
                    start = shift(shift(start, base, (1 - column) / 3), vertical, (1 - row) / 3)
                if pen.index:
                    rings = label_glyphs(
                        text, tuple(v / UNITS_PER_MM for v in start), base, vertical, advance, slant
                    )
                    if rings:
                        fill = clipped_fill(Fill(rings, pen), coordinates.bounds)
                        if fill:
                            items.append(fill)
                if column == 0:
                    position = shift(position, advance, len(text))
        return position, items
