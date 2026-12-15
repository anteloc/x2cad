"""SVG profile validation; svgelements supplies geometry and affine transforms."""

import math
import re
from io import StringIO
from xml.etree import ElementTree as ET

import tinycss2
from defusedxml import ElementTree as SafeET
from defusedxml.common import DefusedXmlException
from svgelements import SVG, Arc, Close, CubicBezier, Move, Path, QuadraticBezier, Shape
from tinycss2.color3 import parse_color

from .curves import bezier_points, svg_arc_points
from .errors import ConversionError, UnsupportedFeatureError
from .geometry import MITER_LIMIT, PEN_WIDTH_MM, Drawing, Frame, number

SVG_NS = "http://www.w3.org/2000/svg"
_NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_LENGTH = re.compile(rf"\s*({_NUMBER})(mm|cm|in|pt|pc|px|q)?\s*", re.IGNORECASE)
_FACTORS = {
    None: 25.4 / 96,
    "px": 25.4 / 96,
    "mm": 1,
    "cm": 10,
    "in": 25.4,
    "pt": 25.4 / 72,
    "pc": 25.4 / 6,
    "q": 0.25,
}
_PAINT = {
    "fill",
    "stroke",
    "stroke-width",
    "color",
    "fill-opacity",
    "stroke-opacity",
    "opacity",
    "display",
    "visibility",
    "stroke-linecap",
    "stroke-linejoin",
    "stroke-miterlimit",
    "stroke-dasharray",
}
_GEOMETRY = {
    "svg": {"width", "height", "viewBox", "preserveAspectRatio", "version", "baseProfile"},
    "g": set(),
    "line": {"x1", "x2", "y1", "y2"},
    "polyline": {"points"},
    "polygon": {"points"},
    "rect": {"x", "y", "width", "height", "rx", "ry"},
    "circle": {"cx", "cy", "r"},
    "ellipse": {"cx", "cy", "rx", "ry"},
    "path": {"d"},
}
_LENGTH_ATTRS = {
    "x",
    "y",
    "width",
    "height",
    "x1",
    "x2",
    "y1",
    "y2",
    "cx",
    "cy",
    "r",
    "rx",
    "ry",
    "stroke-width",
}


def length_mm(text: str) -> float:
    match = _LENGTH.fullmatch(text)
    if not match:
        raise ConversionError(f"Expected an absolute SVG length, got {text!r}")
    value = float(match[1]) * _FACTORS[match[2].lower() if match[2] else None]
    if not math.isfinite(value):
        raise ConversionError(f"Non-finite SVG length: {text!r}")
    return value


def _numbers(value: str) -> list[float]:
    remainder = re.sub(_NUMBER, "", value)
    if remainder.strip(" \t\r\n,") or re.search(r",\s*,|^\s*,|,\s*$", value):
        raise ConversionError(f"Invalid SVG numeric list: {value!r}")
    values = [float(m[0]) for m in re.finditer(_NUMBER, value)]
    if not all(math.isfinite(x) for x in values):
        raise ConversionError("Non-finite SVG coordinate")
    return values


def _validate_transform(value: str) -> None:
    pattern = re.compile(r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^()]*)\)")
    pos = 0
    counts = {
        "matrix": {6},
        "translate": {1, 2},
        "scale": {1, 2},
        "rotate": {1, 3},
        "skewX": {1},
        "skewY": {1},
    }
    for match in pattern.finditer(value):
        if (
            value[pos : match.start()].strip(" ,\t\r\n")
            or len(_numbers(match[2])) not in counts[match[1]]
        ):
            raise ConversionError(f"Invalid SVG transform: {value!r}")
        pos = match.end()
    if value[pos:].strip() or (value.strip() and not pos):
        raise ConversionError(f"Invalid SVG transform: {value!r}")


def _validate_path(data: str, label: str) -> None:
    remainder = re.sub(_NUMBER, "", data)
    if (
        remainder.strip("MmLlHhVvZzCcSsQqTtAa ,\t\r\n")
        or (data and data[0] not in "Mm")
        or re.search(r"[a-zA-Z,]\s*,|,\s*(?:[a-zA-Z]|$)", data)
    ):
        raise ConversionError(f"Invalid path data on {label}")
    # CairoSVG can render the valid prefix of a broken path without reporting it.
    try:
        Path(data)
    except (ValueError, TypeError, IndexError, ArithmeticError) as exc:
        raise ConversionError(f"Invalid path data on {label}") from exc


def prepare_svg(text: str) -> tuple[ET.Element, Frame]:
    if re.search(r"<\?xml-stylesheet\b", text):
        raise UnsupportedFeatureError("External XML stylesheets are unsupported")
    try:
        root = SafeET.fromstring(text, forbid_dtd=True)
    except (ET.ParseError, DefusedXmlException, ValueError) as exc:
        raise ConversionError(f"Invalid SVG XML: {exc}") from exc
    if root.tag not in {"svg", f"{{{SVG_NS}}}svg"}:
        raise ConversionError("Expected an SVG document root")
    try:
        frame = Frame.page((length_mm(root.attrib["width"]), length_mm(root.attrib["height"])))
    except KeyError as exc:
        raise ConversionError("SVG requires explicit absolute width and height") from exc

    def visit(element, inherited, is_root=False):
        tag = element.tag.removeprefix(f"{{{SVG_NS}}}")
        label = f"<{tag}>" + (f" #{element.attrib['id']}" if "id" in element.attrib else "")
        if tag in {"title", "desc", "metadata"} or (tag == "defs" and len(element) == 0):
            return False
        style = element.attrib.pop("style", "")
        for declaration in tinycss2.parse_declaration_list(
            style, skip_comments=True, skip_whitespace=True
        ):
            if declaration.type != "declaration":
                raise ConversionError(f"Invalid inline style on {label}")
            if declaration.lower_name not in _PAINT:
                raise UnsupportedFeatureError(f"Unsupported style {declaration.name} on {label}")
            element.set(declaration.lower_name, tinycss2.serialize(declaration.value).strip())
        for key in ("opacity", "fill-opacity", "stroke-opacity"):
            if key in element.attrib:
                try:
                    raw = element.attrib[key].strip()
                    value = float(raw[:-1]) / 100 if raw.endswith("%") else float(raw)
                except ValueError as exc:
                    raise ConversionError(f"Invalid {key} on {label}") from exc
                if value not in (0, 1):
                    raise UnsupportedFeatureError(f"Partial {key} on {label}")
                element.set(key, str(int(value)))
        effective = inherited | {k: v for k, v in element.attrib.items() if k in _PAINT}
        if effective.get("display") == "none":
            return False
        if element.attrib.get("opacity") == "0":
            return False
        if tag not in _GEOMETRY or (tag == "svg" and not is_root):
            raise UnsupportedFeatureError(f"Unsupported SVG element {label}")
        for key in element.attrib:
            if key.startswith(("{", "data-")):
                continue
            if key not in _GEOMETRY[tag] | _PAINT | {"id", "class", "transform"}:
                raise UnsupportedFeatureError(f"Unsupported attribute {key} on {label}")
        _validate_transform(element.attrib.get("transform", ""))
        if "viewBox" in element.attrib:
            box = _numbers(element.attrib["viewBox"])
            if len(box) != 4 or box[2] <= 0 or box[3] <= 0:
                raise ConversionError("viewBox requires four numbers and positive dimensions")
        if "preserveAspectRatio" in element.attrib:
            if not re.fullmatch(
                r"(?:none|x(?:Min|Mid|Max)Y(?:Min|Mid|Max))(?:\s+(?:meet|slice))?",
                element.attrib["preserveAspectRatio"].strip(),
            ):
                raise ConversionError("Invalid preserveAspectRatio")
            if "slice" in element.attrib["preserveAspectRatio"]:
                raise UnsupportedFeatureError("preserveAspectRatio slice requires clipping support")
        for key in _LENGTH_ATTRS & element.attrib.keys():
            if key in {"rx", "ry"} and element.get(key) == "auto":
                del element.attrib[key]
                continue
            value = length_mm(element.attrib[key]) * 96 / 25.4
            if key in {"width", "height", "r", "rx", "ry", "stroke-width"} and value < 0:
                raise ConversionError(f"Negative {key} on {label}")
            element.set(key, number(value))
        if tag == "circle" and not float(element.get("r", "0")):
            return False
        if tag in {"rect", "ellipse"}:
            rx = float(element.get("rx", element.get("ry", "0")))
            ry = float(element.get("ry", element.get("rx", "0")))
            if tag == "rect":
                width, height = float(element.get("width", "0")), float(element.get("height", "0"))
                if not width or not height:
                    return False
                rx, ry = min(rx, width / 2), min(ry, height / 2)
                if not rx or not ry:
                    rx = ry = 0
            elif not rx or not ry:
                return False
            element.set("rx", number(rx))
            element.set("ry", number(ry))
        if tag in {"polygon", "polyline"}:
            coordinates = _numbers(element.get("points", ""))
            if len(coordinates) % 2:
                raise ConversionError(f"Unpaired coordinate on {label}")
            if len(coordinates) < 4:
                return False
        if tag == "path":
            data = element.get("d", "").strip()
            if not data or data == "none":
                return False
            _validate_path(data, label)
        if tag not in {"svg", "g"}:
            if effective.get("visibility", "visible") in {"hidden", "collapse"}:
                return False
            fill = effective.get("fill", "black")
            if tag != "line" and fill != "none" and effective.get("fill-opacity", "1") != "0":
                raise UnsupportedFeatureError(f"Filled geometry on {label}; use fill='none'")
            stroke = effective.get("stroke", "none")
            if (
                stroke == "none"
                or effective.get("stroke-opacity", "1") == "0"
                or length_mm(effective.get("stroke-width", "1")) == 0
            ):
                return False
            if stroke == "currentColor":
                stroke = effective.get("color", "black")
            if parse_color(stroke) != (0, 0, 0, 1):
                raise UnsupportedFeatureError(f"Only opaque black strokes are supported on {label}")
            if effective.get("stroke-dasharray", "none") != "none":
                raise UnsupportedFeatureError(f"Dashed stroke on {label}")
        for child in list(element):
            if not visit(child, effective):
                element.remove(child)
        return True

    if not visit(root, {}, True) or not any(
        node.tag.removeprefix(f"{{{SVG_NS}}}") not in {"svg", "g"} for node in root.iter()
    ):
        raise ConversionError("Input contains no drawable geometry")
    return root, frame


def read_svg(text: str) -> Drawing:
    prepared, frame = prepare_svg(text)
    strokes = []

    def finish(points, cap):
        if len(points) > 1 and (any(p != points[0] for p in points) or cap != "butt"):
            strokes.append(tuple(points))

    try:
        document = SVG.parse(
            StringIO(ET.tostring(prepared, encoding="unicode")),
            ppi=96,
            reify=False,
            on_error="raise",
        )
        for element in document.elements():
            if not isinstance(element, Shape):
                continue
            active = []
            cap = element.values.get("stroke-linecap", "butt")

            def physical(point, matrix=element.transform):
                x, y = matrix.point_in_matrix_space(point)
                result = (x * 25.4 / 96, frame.height - y * 25.4 / 96)
                if not all(math.isfinite(v) for v in result):
                    raise ConversionError("Non-finite transformed SVG coordinate")
                return result

            for segment in element.segments(transformed=False):
                if isinstance(segment, Move):
                    finish(active, cap)
                    active = [physical(segment.end)]
                elif isinstance(segment, (CubicBezier, QuadraticBezier)):
                    active.extend(bezier_points([physical(p) for p in segment]))
                elif isinstance(segment, Arc):
                    active.extend(svg_arc_points(segment, physical))
                elif segment.end is not None:
                    end = physical(segment.end)
                    # Basic shapes can include a redundant implicit close after the last arc.
                    if (
                        isinstance(segment, Close)
                        and not isinstance(element, Path)
                        and math.dist(active[-1], end) < 1e-10
                    ):
                        active[-1] = end
                    else:
                        active.append(end)
            finish(active, cap)
    except (ValueError, TypeError, IndexError, ArithmeticError) as exc:
        if isinstance(exc, ConversionError):
            raise
        raise ConversionError(f"Invalid SVG geometry: {exc}") from exc
    return Drawing(strokes, frame).require_ink()


def write_svg(drawing: Drawing, frame: Frame) -> str:
    root = ET.Element(
        "svg",
        {
            "xmlns": SVG_NS,
            "width": f"{number(frame.width)}mm",
            "height": f"{number(frame.height)}mm",
            "viewBox": f"0 0 {number(frame.width)} {number(frame.height)}",
            "stroke-miterlimit": str(MITER_LIMIT),
        },
    )
    for stroke in drawing.require_ink().strokes:
        points = [(x - frame.x, frame.y + frame.height - y) for x, y in stroke]
        dot = all(point == stroke[0] for point in stroke)
        closed = not dot and stroke[0] == stroke[-1]
        if closed:
            points.pop()
        elif len(points) == 1:
            points *= 2
        data = " ".join(
            f"{'M' if i == 0 else 'L'} {number(x)} {number(y)}" for i, (x, y) in enumerate(points)
        )
        attributes = {
            "d": data + " Z" if closed else data,
            "fill": "none",
            "stroke": "black",
            "stroke-width": number(PEN_WIDTH_MM),
        }
        if dot:
            attributes["stroke-linecap"] = "round"
        ET.SubElement(root, "path", attributes)
    return ET.tostring(root, encoding="unicode") + "\n"
