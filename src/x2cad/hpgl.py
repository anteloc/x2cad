"""Strict interpreter and deterministic writer for raw plotter drawings."""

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
from .geometry import MAX_COORDINATE, UNITS_PER_MM, Drawing, Fill, Frame, Point, Trace, check_point
from .labels import LABEL_COMMANDS, Labels, terminator, validate_label
from .linetypes import LINE_COMMANDS, LineTypes, validate_line
from .pens import PEN_COMMANDS, Pens, PenWriter, validate_pen
from .polygons import POLYGON_COMMANDS, Polygons, hatch, validate_polygon

# HP-GL/2's default label character set. Its first half is ASCII, which the rest of a
# program must use; labels may also use the second half, such as Ø ± ° for dimensions.
ENCODING = "hp_roman8"
_NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)")
_COMMAND = re.compile(r"[a-zA-Z]{2}")
_COMMENT = re.compile(r'\s*"([^"]*)"')
_ARC_PARAMETERS = {"CI": 1, "AA": 3, "AR": 3, "AT": 4, "RT": 4}
_SUPPORTED = {
    "CO",
    "DT",
    *LABEL_COMMANDS,
    *LINE_COMMANDS,
    "IN",
    "DF",
    *PEN_COMMANDS,
    *POLYGON_COMMANDS,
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
    text: str = ""


def commands(data: bytes) -> list[Command]:
    if b"\x1b" in data:
        raise UnsupportedFeatureError("PCL wrappers are unsupported; provide raw HP-GL/2")
    try:
        text = data.decode(ENCODING)
    except UnicodeDecodeError as exc:
        raise ConversionError("The supported HPGL profile requires Roman-8 (ASCII) input") from exc
    result = []
    polygon = False
    end_label, print_end = "\x03", False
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
        if name in {"IN", "DF"}:
            end_label, print_end = "\x03", False
        if name == "CO":
            comment = _COMMENT.match(text, pos)
            if not comment:
                raise ConversionError(f"CO at byte {start} needs its comment in double quotes")
            if not comment[1].isascii():
                raise ConversionError(f"CO at byte {start} must be ASCII")
            result.append(Command(name, (), start, comment[1]))
            pos = comment.end()
            continue
        if name in {"DT", "LB"}:
            if polygon:
                raise ConversionError(f"{name} is invalid inside polygon mode")
            if name == "DT":
                end_label, print_end, pos = terminator(text, pos)
                result.append(Command(name, (), start, end_label))  # Readers already applied it.
            else:
                end = text.find(end_label, pos)
                if end < 0:
                    raise ConversionError(f"Unterminated LB at byte {start}")
                payload = text[pos:end]
                if print_end and (end_label.isprintable() or end_label in "\n\r\b\t"):
                    payload += end_label
                result.append(Command(name, (), start, payload))
                pos = end + 1
            continue
        values = []
        comma = False
        while pos < len(text) and text[pos] != ";" and not text[pos].isalpha():
            if text[pos] in " \t\r\n":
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
        if name in PEN_COMMANDS:
            validate_pen(name, values, start)
        if name in LABEL_COMMANDS:
            validate_label(name, values)
        if name in LINE_COMMANDS:
            validate_line(name, values, start)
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
        polygon = validate_polygon(name, values, polygon)
        result.append(Command(name, tuple(values), start))
    if polygon:
        raise ConversionError("Unclosed polygon. Expected PM2")
    return result


def read_hpgl(data: bytes, page: Frame | None = None) -> Drawing:
    return interpret(data, page).require_ink()


def interpret(data: bytes, page: Frame | None = None) -> Drawing:
    """Read the drawing, which may be empty."""
    return interpret_commands(commands(data), page)


def interpret_commands(tokens, page, boundaries=None):
    """Optionally record painted item offsets at comment boundaries in one pass."""
    coordinates = Coordinates(page)
    polygons = Polygons()
    labels = Labels()
    strokes = []
    active = []
    position = (0.0, 0.0)
    absolute, down = True, False
    pens = Pens()
    lines = LineTypes()
    active_pen = None
    active_section = 0

    def finish():
        if active:
            points = tuple((x / UNITS_PER_MM, y / UNITS_PER_MM) for x, y in active)
            strokes.extend(lines.apply([Trace(points, active_pen)], coordinates))
            # A bare PD followed by a pen lift makes a dot in its original section.
            if len(active) == 1 and boundaries is not None:
                for i in range(active_section, len(boundaries)):
                    boundaries[i] = len(strokes)
            active.clear()

    def begin(start):
        nonlocal active_pen, active_section
        pen = pens.current(coordinates)
        if active and (active[-1] != start or active_pen != pen):
            finish()
        if not active:
            active_pen = pen
            active_section = len(boundaries) if boundaries is not None else 0
            active.append(start)

    def move(target: Point):
        nonlocal position
        if polygons.active:
            polygons.move(target, down)
        elif down and pens.selected:
            visible = clip_segment(position, target, coordinates.bounds)
            if visible is None:
                finish()
            else:
                start, end = visible
                begin(start)
                active.append(end)
                if end != target:
                    finish()
        position = target

    def resolve(x, y, relative):
        if not relative:
            return x, y
        u, v = coordinates.user(position)
        return u + x, v + y

    for command in tokens:
        name, values = command.name, command.values
        if name == "CO" and boundaries is not None:
            # A bare PD belongs to the following move if one follows.
            if len(active) > 1:
                finish()
            boundaries.append(len(strokes))
        if name in {"CO", "DT"}:
            continue  # Comments do not draw, and the tokenizer applied DT.
        labels.observe(name, values)
        if lines.ends_stroke(name):
            finish()  # The pattern changes from the next line on.
        lines.observe(name, values, position)
        if name in {"IN", "DF"}:
            polygons = Polygons()
        if name == "IN":
            finish()
            coordinates = Coordinates(page)
            pens = Pens(pens.selected)
            position, absolute, down = (0.0, 0.0), True, False
        elif name in CONFIGURATION or name == "DF":
            polygons.configure(coordinates, name, values)
            if name == "DF":
                absolute = True
        elif name in LABEL_COMMANDS:
            if name in {"LB", "CP"}:
                finish()
            position, items = labels.command(
                command, position, coordinates, pens.current(coordinates)
            )
            strokes.extend(items)
        elif name in POLYGON_COMMANDS:
            finish()
            position, down, items = polygons.command(
                name, values, position, down, coordinates, pens.current(coordinates)
            )
            with lines.fresh():
                strokes.extend(lines.apply(items, coordinates))
        elif name in PEN_COMMANDS:
            if name == "SP":
                finish()
            pens.configure(name, values)
        elif name in LINE_COMMANDS:
            pass  # LineTypes observed it above.
        elif name == "CI":
            finish()
            radius, chord = values
            if pens.selected or polygons.active:
                if polygons.active:
                    position = polygons.close(position, down)
                previous = position
                center = coordinates.user(position)
                start = (center[0] + radius, center[1])
                position = coordinates.physical(start)
                if polygons.active:
                    polygons.move(position, False)
                previous_down, down = down, True
                with lines.fresh():
                    for point in circular_arc(start, center, 360, chord):
                        move(coordinates.physical(point))
                    finish()
                if polygons.active:
                    polygons.close(position, True)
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
            if kind == "line" or (not polygons.active and (not down or not pens.selected)):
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
                    pens.selected
                    and not polygons.active
                    and not active
                    and not values
                    and clip_segment(position, position, coordinates.bounds)
                ):
                    begin(position)
            for x, y in zip(values[::2], values[1::2]):
                move(coordinates.physical(resolve(x, y, not absolute)))
    finish()
    return Drawing(strokes, page)


def _pairs(stroke):
    for point in stroke:
        check_point(point)
        yield ",".join(str(round(v * UNITS_PER_MM)) for v in point)


def write_hpgl(drawing: Drawing, *, hatch_spacing_mm: float | None = None) -> bytes:
    items = drawing.require_ink().items
    if hatch_spacing_mm is not None:
        if not math.isfinite(hatch_spacing_mm) or hatch_spacing_mm < 1 / UNITS_PER_MM:
            raise ConversionError("Hatch spacing must be at least 0.025 mm")
        items = [
            trace
            for item in items
            for trace in (hatch(item, hatch_spacing_mm) if isinstance(item, Fill) else [item])
        ]
        if not items:
            raise ConversionError("No hatch lines intersect the drawing. Reduce hatch spacing")
    pens = PenWriter(items)
    output = ["IN;", f"NP{pens.size};" if pens.size > 2 else "", "SP1;PA;"]
    for item in items:
        output.append(pens.select(item.pen))
        if isinstance(item, Fill):
            for i, ring in enumerate(item.contours):
                points = list(_pairs(ring))
                if points[-1] != points[0]:
                    points.append(points[0])
                if i:
                    output.append("PM1;")
                output.append(f"PU{points[0]};")
                if not i:
                    output.append("PM0;")
                output.append(f"PD{','.join(points[1:])};")
            output.append("PM2;FP1;" if item.rule == "nonzero" else "PM2;FP0;")
        else:
            points = list(_pairs(item.points))
            output.append(f"PU{points[0]};PD{','.join(points[1:])};PU;")
    return ("".join(output) + "SP0;\n").encode("ascii")
