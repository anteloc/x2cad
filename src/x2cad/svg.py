"""SVG profile validation; svgelements supplies geometry and affine transforms."""

import math
import re
from io import StringIO
from xml.etree import ElementTree as ET

from cssselect2 import ElementWrapper
from defusedxml import ElementTree as SafeET
from defusedxml.common import DefusedXmlException
from svgelements import SVG, Arc, Close, CubicBezier, Move, Path, QuadraticBezier, Shape
from tinycss2.color3 import parse_color

from .curves import bezier_points, svg_arc_points
from .errors import ConversionError, UnsupportedFeatureError
from .geometry import BLACK, MITER_LIMIT, PEN_WIDTH_MM, Drawing, Fill, Frame, Pen, Trace, number
from .linetypes import dash
from .styles import INITIAL, computed_style, opaque, stroke_attributes, stylesheet
from .typography import svg_run

SVG_NS = "http://www.w3.org/2000/svg"
_XLINK_HREF = "{http://www.w3.org/1999/xlink}href"
_MAX_INSTANCE_NODES = 100_000
_MAX_DEPTH = 128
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
_GEOMETRY = {
    "svg": {"width", "height", "viewBox", "preserveAspectRatio", "version", "baseProfile"},
    "g": set(),
    "use": {"href", "x", "y", "width", "height"},
    "line": {"x1", "x2", "y1", "y2"},
    "polyline": {"points"},
    "polygon": {"points"},
    "rect": {"x", "y", "width", "height", "rx", "ry"},
    "circle": {"cx", "cy", "r"},
    "ellipse": {"cx", "cy", "rx", "ry"},
    "path": {"d"},
    "text": {"x", "y", "dx", "dy"},
}
_LENGTH_ATTRS = {
    "dx",
    "dy",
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


def _viewport(root: ET.Element) -> Frame:
    box = None
    if "viewBox" in root.attrib:
        box = _numbers(root.attrib["viewBox"])
        if len(box) != 4 or box[2] <= 0 or box[3] <= 0:
            raise ConversionError("viewBox requires four numbers and positive dimensions")

    def dimension(name):
        value = root.get(name, "auto").strip()
        return None if value == "auto" else length_mm(value)

    width, height = dimension("width"), dimension("height")
    if width is None or height is None:
        if box is None:
            raise ConversionError("SVG requires absolute width and height or a viewBox")
        if width is None and height is None:
            width, height = box[2] * _FACTORS["px"], box[3] * _FACTORS["px"]
        elif width is None:
            width = height * box[2] / box[3]
        else:
            height = width * box[3] / box[2]
    return Frame.page((width, height))


def _normalize_geometry(element: ET.Element, tag: str, label: str) -> bool:
    _validate_transform(element.attrib.get("transform", ""))
    if "preserveAspectRatio" in element.attrib:
        if not re.fullmatch(
            r"(?:none|x(?:Min|Mid|Max)Y(?:Min|Mid|Max))(?:\s+(?:meet|slice))?",
            element.attrib["preserveAspectRatio"].strip(),
        ):
            raise ConversionError("Invalid preserveAspectRatio")
        if "slice" in element.attrib["preserveAspectRatio"]:
            raise UnsupportedFeatureError("preserveAspectRatio slice requires clipping support")
    if tag == "svg":
        return True  # Root lengths have already been resolved by _viewport.
    auto_lengths = {"width", "height"} if tag == "use" else {"rx", "ry"}
    for key in _LENGTH_ATTRS & element.attrib.keys():
        if key in auto_lengths and element.get(key) == "auto":
            del element.attrib[key]
            continue
        value = length_mm(element.attrib[key]) * 96 / 25.4
        if key in {"width", "height", "r", "rx", "ry"} and value < 0:
            raise ConversionError(f"Negative {key} on {label}")
        element.set(key, number(value))
    if tag == "use" and any(element.get(key) == "0" for key in ("width", "height")):
        return False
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
    return True


def _apply_paint(element: ET.Element, tag: str, style: dict[str, str], label: str) -> bool:
    if style["visibility"] in {"hidden", "collapse"}:
        return False
    if style["visibility"] != "visible":
        raise UnsupportedFeatureError(f"Unsupported visibility on {label}")

    def paint(key):
        value = style[key]
        if value == "none" or not opaque(style, key + "-opacity", label):
            return "none"
        color = parse_color(style["color"] if value == "currentcolor" else value)
        if color is None or color == "currentColor" or color.alpha != 1:
            raise UnsupportedFeatureError(f"Expected an opaque {key} color on {label}")
        return "#" + bytes(round(min(1, max(0, v)) * 255) for v in color[:3]).hex()

    fill = "none" if tag == "line" else paint("fill")
    width = length_mm(style["stroke-width"]) * 96 / 25.4
    if width < 0:
        raise ConversionError(f"Negative stroke-width on {label}")
    stroke = paint("stroke") if width else "none"
    if fill == stroke == "none":
        return False
    if fill != "none" and style["fill-rule"] not in {"evenodd", "nonzero"}:
        raise UnsupportedFeatureError(f"Unsupported fill-rule on {label}")
    if stroke != "none" and style["stroke-dasharray"] != "none":
        raw = style["stroke-dasharray"]
        lengths = [length_mm(v) * 96 / 25.4 for v in re.split(r"\s*,\s*|\s+", raw)]
        if min(lengths) < 0 or not math.isfinite(sum(lengths)):
            raise ConversionError(f"Invalid stroke-dasharray on {label}")
        if len(lengths) % 2:
            lengths *= 2
        if any(lengths):
            element.set("stroke-dasharray", " ".join(map(number, lengths)))
            element.set(
                "stroke-dashoffset", number(length_mm(style["stroke-dashoffset"]) * 96 / 25.4)
            )
    element.set("fill", fill)
    element.set("fill-rule", style["fill-rule"])
    element.set("stroke", stroke)
    element.set("stroke-width", number(width))
    element.attrib.update(stroke_attributes(style, label))
    return True


def _text_group(node, element, style, matcher):
    """Place shaped runs in chunks. Absolute tspan positions start a new chunk."""
    namespace = element.tag.removesuffix("text")
    group = ET.Element(namespace + "g")
    if "transform" in element.attrib:
        group.set("transform", element.get("transform"))
    x = float(element.get("x", "0")) + float(element.get("dx", "0"))
    y = float(element.get("y", "0")) + float(element.get("dy", "0"))
    anchor = style["text-anchor"]
    start = x
    pending = []
    has_text = False
    space = 0

    def flush():
        nonlocal has_text, space
        if anchor not in {"start", "middle", "end"}:
            raise UnsupportedFeatureError("Invalid SVG text-anchor")
        shift = (x - start) * {"start": 0, "middle": 0.5, "end": 1}[anchor]
        for path, left, baseline in pending:
            path.set("transform", f"translate({number(left - shift)} {number(baseline)})")
            group.append(path)
        pending.clear()
        has_text, space = False, 0

    def length(raw):
        return length_mm(raw) * 96 / 25.4

    def run(text, paint):
        nonlocal x, has_text, space
        if not text:
            return
        size = length(paint["font-size"])
        text = re.sub(r"[ \t\r\n]+", " ", text)
        # Defer a trailing space until more text arrives in this anchored chunk.
        if not has_text or space:
            text = text.lstrip(" ")
        if text == " ":
            space = svg_run(" ", size, paint)[1]
            return
        if not text:
            return
        x += space
        space = svg_run(" ", size, paint)[1] if text.endswith(" ") else 0
        has_text = True
        data, advance = svg_run(text.rstrip(" "), size, paint)
        if data:
            path = ET.Element(namespace + "path", d=data)
            if _apply_paint(path, "path", paint, "<text>"):
                pending.append((path, x, y))
        x += advance

    source = node.etree_element
    run(source.text, style)
    for child in node.iter_children():
        span = child.etree_element
        if span.tag != namespace + "tspan" or len(span):
            raise UnsupportedFeatureError("Only simple <tspan> children are supported in SVG text")
        for attr in span.attrib:
            if attr not in INITIAL and attr not in {"class", "id", "style", "x", "y", "dx", "dy"}:
                raise UnsupportedFeatureError(f"Unsupported tspan attribute {attr}")
        paint = computed_style(child, matcher, style)
        if paint["display"] != "none":
            if not opaque(paint, "opacity", "<tspan>"):
                paint["visibility"] = "hidden"
            if "x" in span.attrib or "y" in span.attrib:
                flush()
                if "x" in span.attrib:
                    x = length(span.get("x"))
                if "y" in span.attrib:
                    y = length(span.get("y"))
                anchor = paint["text-anchor"]
                start = x
            x += length(span.get("dx", "0"))
            y += length(span.get("dy", "0"))
            run(span.text, paint)
        run(span.tail, style)
    flush()
    return group


def _index_ids(root: ET.Element) -> dict[str, ET.Element]:
    targets = {}
    for source in root.iter():
        if ident := source.get("id"):
            if ident in targets:
                raise ConversionError(f"Duplicate SVG id #{ident}")
            targets[ident] = source
    return targets


def _use_target(source, targets):
    href = source.get("href", source.get(_XLINK_HREF, "")).strip()
    if not href or href == "#":
        raise ConversionError("Expected an href fragment on <use>")
    if not href.startswith("#"):
        raise UnsupportedFeatureError("Only local SVG fragments are supported on <use>")
    target = targets.get(href[1:])
    if target is None:
        raise ConversionError(f"Unresolved <use> reference {href}")
    tag = target.tag.removeprefix(f"{{{SVG_NS}}}")
    if tag not in _GEOMETRY or tag == "svg":
        raise UnsupportedFeatureError(f"Unsupported <use> target <{tag}> {href}")
    return target


def prepare_svg(text: str) -> tuple[ET.Element, Frame]:
    if re.search(r"<\?xml-stylesheet\b", text):
        raise UnsupportedFeatureError("External XML stylesheets are unsupported")
    try:
        root = SafeET.fromstring(text, forbid_dtd=True)
    except (ET.ParseError, DefusedXmlException, ValueError) as exc:
        raise ConversionError(f"Invalid SVG XML: {exc}") from exc
    if root.tag not in {"svg", f"{{{SVG_NS}}}svg"}:
        raise ConversionError("Expected an SVG document root")
    frame = _viewport(root)

    matcher = stylesheet(e for e in root.iter() if e.tag in {"style", f"{{{SVG_NS}}}style"})
    targets = _index_ids(root)
    instance_nodes = 0

    def visit(node, inherited, ancestors=(), instance=False):
        nonlocal instance_nodes
        source = node.etree_element
        tag = source.tag.removeprefix(f"{{{SVG_NS}}}")
        label = f"<{tag}>" + (f" #{source.attrib['id']}" if "id" in source.attrib else "")
        if source in ancestors:
            raise ConversionError(f"Circular <use> reference to {label}")
        if len(ancestors) >= _MAX_DEPTH:
            raise ConversionError("SVG nesting depth exceeded")
        if instance:
            instance_nodes += 1
            if instance_nodes > _MAX_INSTANCE_NODES:
                raise ConversionError("SVG <use> expansion limit exceeded")
        if tag in {"title", "desc", "metadata", "defs", "style", "symbol"}:
            return None
        style = computed_style(node, matcher, inherited)
        if style["display"] == "none" or not opaque(style, "opacity", label):
            return None
        if tag not in _GEOMETRY or (tag == "svg" and source is not root):
            raise UnsupportedFeatureError(f"Unsupported SVG element {label}")
        element = ET.Element(source.tag)
        for key, value in source.attrib.items():
            if key == "data-hpgl-pen":
                if not re.fullmatch(r"[0-9]{1,3}", value) or not 1 <= int(value) <= 255:
                    raise ConversionError(f"Invalid data-hpgl-pen on {label}")
                element.set(key, value)
                continue
            if key in INITIAL or key in {"style", "id", "class"} or key.startswith(("{", "data-")):
                continue
            if key not in _GEOMETRY[tag] and key != "transform":
                raise UnsupportedFeatureError(f"Unsupported attribute {key} on {label}")
            element.set(key, value)
        if tag == "svg":
            # Set the resolved viewport on the copy, preserving the original for CSS selectors.
            element.set("width", number(frame.width / _FACTORS["px"]))
            element.set("height", number(frame.height / _FACTORS["px"]))
        if not _normalize_geometry(element, tag, label):
            return None
        ancestors = (*ancestors, source)
        if tag == "text":
            return _text_group(node, element, style, matcher)
        if tag == "use":
            target = _use_target(source, targets)
            # Start a new selector scope while inheriting paint from this instance.
            rendered = visit(ElementWrapper.from_xml_root(target), style, ancestors, True)
            if rendered is None:
                return None
            x, y = element.get("x", "0"), element.get("y", "0")
            transform = f"{element.get('transform', '')} translate({x} {y})".strip()
            group = ET.Element(source.tag.removesuffix("use") + "g", transform=transform)
            group.append(rendered)
            return group
        if tag not in {"svg", "g"} and not _apply_paint(element, tag, style, label):
            return None
        for child in node.iter_children():
            rendered = visit(child, style, ancestors, instance)
            if rendered is not None:
                element.append(rendered)
        return element

    prepared = visit(ElementWrapper.from_xml_root(root), INITIAL)
    if prepared is None or not any(
        node.tag.removeprefix(f"{{{SVG_NS}}}") not in {"svg", "g"} for node in prepared.iter()
    ):
        raise ConversionError("Input contains no drawable geometry")
    return prepared, frame


def read_svg(text: str) -> Drawing:
    prepared, frame = prepare_svg(text)
    items = []

    def finish(points, cap):
        if len(points) > 1 and (any(p != points[0] for p in points) or cap != "butt"):
            contours.append(tuple(points))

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
            contours = []
            cap = element.values.get("stroke-linecap", "butt")
            width = element.implicit_stroke_width * 25.4 / 96
            if math.isclose(width, PEN_WIDTH_MM, abs_tol=0.00001):
                width = PEN_WIDTH_MM
            index = element.values.get("data-hpgl-pen")
            index = int(index) if index else None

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
            if element.values.get("fill") != "none":
                rings = tuple(c for c in contours if len(set(c)) >= 3)
                if rings:
                    rgb = tuple(bytes.fromhex(element.fill.hex[1:]))
                    items.append(Fill(rings, Pen(rgb, index=index), element.values["fill-rule"]))
            if element.values.get("stroke") != "none":
                rgb = tuple(bytes.fromhex(element.stroke.hex[1:]))
                pen = Pen(rgb, width, index)
                if raw := element.values.get("stroke-dasharray"):
                    pattern = _numbers(raw)
                    phase = float(element.values.get("stroke-dashoffset", 0))
                    if not element.transform.determinant:
                        continue
                    # Curves were flattened at physical tolerance. Measure dashes in local units.
                    inverse = ~element.transform
                    for contour in contours:
                        local = [
                            tuple(
                                inverse.point_in_matrix_space(
                                    (x * 96 / 25.4, (frame.height - y) * 96 / 25.4)
                                )
                            )
                            for x, y in contour
                        ]
                        for part in dash(local, pattern, phase)[0]:
                            if len(part) > 1 or cap != "butt":
                                items.append(Trace(tuple(map(physical, part)), pen))
                else:
                    items.extend(Trace(c, pen) for c in contours)
    except (ValueError, TypeError, IndexError, ArithmeticError) as exc:
        if isinstance(exc, ConversionError):
            raise
        raise ConversionError(f"Invalid SVG geometry: {exc}") from exc
    return Drawing(items, frame).require_ink()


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

    def path_data(stroke, closed):
        if closed and stroke[0] == stroke[-1]:
            stroke = stroke[:-1]
        if len(stroke) == 1:
            stroke *= 2
        data = " ".join(
            f"{'M' if i == 0 else 'L'} {number(x - frame.x)} {number(frame.y + frame.height - y)}"
            for i, (x, y) in enumerate(stroke)
        )
        return data + " Z" if closed else data

    for item in drawing.require_ink().items:
        pen = item.pen
        color = "black" if pen.rgb == BLACK else "#" + bytes(pen.rgb).hex()
        if isinstance(item, Fill):
            attributes = {
                "d": " ".join(path_data(ring, True) for ring in item.contours),
                "fill": color,
                "fill-rule": item.rule,
                "stroke": "none",
            }
        else:
            stroke = item.points
            dot = all(point == stroke[0] for point in stroke)
            attributes = {
                "d": path_data(stroke, not dot and stroke[0] == stroke[-1]),
                "fill": "none",
                "stroke": color,
                "stroke-width": number(pen.width),
            }
            if dot:
                attributes["stroke-linecap"] = "round"
        if pen.index and (pen.index != 1 or pen.rgb != BLACK):
            attributes["data-hpgl-pen"] = str(pen.index)
        ET.SubElement(root, "path", attributes)
    return ET.tostring(root, encoding="unicode") + "\n"
