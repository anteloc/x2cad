"""Strict interpreter and deterministic writer for monochrome line drawings."""

import math
import re
from dataclasses import dataclass

from .coordinates import (
    CONFIGURATION,
    Coordinates,
    clip_segment,
    extend_rays,
    validate_configuration,
)
from .curves import TOLERANCE_MM, bezier_points, circular_arc, three_point_arc, three_point_kind
from .errors import ConversionError, UnsupportedFeatureError
from .geometry import MAX_COORDINATE, UNITS_PER_MM, Drawing, Frame, Point

_NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)")
_COMMAND = re.compile(r"[a-zA-Z]{2}")
_ARC_PARAMETERS = {"CI": 1, "AA": 3, "AR": 3, "AT": 4, "RT": 4}
_SUPPORTED = {
    "IN",
    "DF",
    "SP",
    "PA",
    "PR",
    "PU",
    "PD",
    "BZ",
    "BR",
    *_ARC_PARAMETERS,
    *CONFIGURATION,
}


@dataclass(frozen=True)
class Command:
    name: str
    values: tuple[float, ...]
    offset: int


def commands(data: bytes) -> list[Command]:
    if b"\x1b" in data:
        raise UnsupportedFeatureError("PCL wrappers are unsupported; provide raw HP-GL/2")
    try:
        text = data.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ConversionError("The supported HPGL profile requires ASCII input") from exc
    result = []
    pos = 0
    while pos < len(text):
        if text[pos] in " \t\r\n;":
            pos += 1
            continue
        start = pos
        match = _COMMAND.match(text, pos)
        if not match:
            raise ConversionError(f"Expected an HPGL command at byte {pos}")
        name = match[0].upper()
        if name not in _SUPPORTED:
            raise UnsupportedFeatureError(f"Unsupported HPGL command {name} at byte {pos}")
        pos = match.end()
        values = []
        comma = False
        while pos < len(text) and text[pos] != ";" and not text[pos].isalpha():
            if text[pos].isspace():
                pos += 1
                continue
            if text[pos] == ",":
                if not values or comma:
                    raise ConversionError(f"Unexpected comma in {name} at byte {pos}")
                comma = True
                pos += 1
                continue
            match = _NUMBER.match(text, pos)
            if not match:
                raise ConversionError(f"Invalid parameter in {name} at byte {pos}")
            value = float(match[0])
            if not math.isfinite(value) or abs(value) > MAX_COORDINATE:
                raise ConversionError(f"Out-of-range parameter in {name} at byte {pos}")
            values.append(value)
            comma = False
            pos = match.end()
            if pos < len(text) and text[pos] == ".":
                raise ConversionError(f"Missing numeric separator in {name} at byte {pos}")
        if comma:
            raise ConversionError(f"Missing parameter in {name} at byte {pos}")
        if name in {"IN", "DF"} and values:
            raise ConversionError(f"{name} takes no parameters (byte {start})")
        if name in CONFIGURATION:
            validate_configuration(name, values, start)
        if name == "SP" and (len(values) > 1 or (values and values[0] not in (0, 1))):
            raise UnsupportedFeatureError(f"Only SP0 and SP1 are supported (byte {start})")
        if name in {"PA", "PR", "PU", "PD"} and len(values) % 2:
            raise ConversionError(f"Unpaired coordinate in {name} at byte {start}")
        if name in _ARC_PARAMETERS:
            required = _ARC_PARAMETERS[name]
            if len(values) == required:
                values.append(5.0)
            if len(values) != required + 1 or not 0.5 <= values[-1] <= 180:
                raise ConversionError(f"Invalid {name} parameters or chord angle at byte {start}")
            if name in {"AA", "AR"} and not -32768 <= values[2] <= 32767:
                raise ConversionError(f"Invalid {name} sweep angle at byte {start}")
        if name in {"BZ", "BR"} and (
            not values or len(values) % 6 or any(not -(2**23) <= v <= 2**23 - 1 for v in values)
        ):
            raise ConversionError(f"Invalid {name} Bézier controls at byte {start}")
        result.append(Command(name, tuple(values), start))
    return result


def read_hpgl(data: bytes, page: Frame | None = None) -> Drawing:
    coordinates = Coordinates(page)
    strokes = []
    active = []
    position = (0.0, 0.0)
    absolute, down, selected = True, False, False

    def finish():
        if active:
            strokes.append(tuple((x / UNITS_PER_MM, y / UNITS_PER_MM) for x, y in active))
            active.clear()

    def move(target: Point):
        nonlocal position
        if down and selected:
            visible = clip_segment(position, target, coordinates.bounds)
            if visible is None:
                finish()
            else:
                start, end = visible
                if active and active[-1] != start:
                    finish()
                if not active:
                    active.append(start)
                active.append(end)
                if end != target:
                    finish()
        position = target

    def resolve(x, y, relative):
        if not relative:
            return x, y
        u, v = coordinates.user(position)
        return u + x, v + y

    for command in commands(data):
        name, values = command.name, command.values
        if name == "IN":
            finish()
            coordinates = Coordinates(page)
            position, absolute, down = (0.0, 0.0), True, False
        elif name in CONFIGURATION or name == "DF":
            coordinates.configure(name, values)
            if name == "DF":
                absolute = True
        elif name == "SP":
            finish()
            selected = bool(values and values[0] == 1)
        elif name == "CI":
            finish()
            radius, chord = values
            if selected:
                previous = position
                center = coordinates.user(position)
                start = (center[0] + radius, center[1])
                position = coordinates.physical(start)
                previous_down, down = down, True
                for point in circular_arc(start, center, 360, chord):
                    move(coordinates.physical(point))
                finish()
                position, down = previous, previous_down
        elif name in {"AA", "AR"}:
            x, y, sweep, chord = values
            center = resolve(x, y, name == "AR")
            for point in circular_arc(coordinates.user(position), center, sweep, chord):
                move(coordinates.physical(point))
        elif name in {"AT", "RT"}:
            x, y, u, v, chord = values
            via = resolve(x, y, name == "RT")
            end = resolve(u, v, name == "RT")
            start = coordinates.user(position)
            kind = three_point_kind(start, via, end)
            if kind == "line" or not down or not selected:
                move(coordinates.physical(end))
            elif kind == "rays":
                target = coordinates.physical(end)
                first, second = extend_rays(position, target, coordinates.bounds)
                move(first)
                finish()
                position = second
                move(target)
            else:
                for point in three_point_arc(start, via, end, chord):
                    move(coordinates.physical(point))
        elif name in {"BZ", "BR"}:
            for i in range(0, len(values), 6):
                controls = [
                    coordinates.physical(resolve(values[j], values[j + 1], name == "BR"))
                    for j in range(i, i + 6, 2)
                ]
                for point in bezier_points([position, *controls], TOLERANCE_MM * UNITS_PER_MM):
                    move(point)
        else:
            if name in {"PA", "PR"}:
                absolute = name == "PA"
            elif name == "PU":
                finish()
                down = False
            elif name == "PD":
                down = True
                if (
                    selected
                    and not active
                    and not values
                    and clip_segment(position, position, coordinates.bounds)
                ):
                    active.append(position)
            for x, y in zip(values[::2], values[1::2]):
                move(coordinates.physical(resolve(x, y, not absolute)))
    finish()
    return Drawing(strokes, page).require_ink()


def write_hpgl(drawing: Drawing) -> bytes:
    output = ["IN;SP1;PA;"]
    for stroke in drawing.require_ink().strokes:
        points = []
        for point in stroke:
            if any(not math.isfinite(v) or abs(v * UNITS_PER_MM) > MAX_COORDINATE for v in point):
                raise ConversionError("Drawing exceeds the HPGL coordinate range")
            points.append(",".join(str(round(v * UNITS_PER_MM)) for v in point))
        output.append(f"PU{points[0]};PD{','.join(points[1:])};PU;")
    return ("".join(output) + "SP0;\n").encode("ascii")
