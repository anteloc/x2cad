"""Optional ASCII DXF support. All drawing coordinates are converted to mm."""

import math
import re
import warnings
from contextlib import contextmanager
from dataclasses import replace
from io import StringIO
from itertools import pairwise, repeat

from .coordinates import clip_segment
from .curves import TOLERANCE_MM
from .errors import ConversionError, UnsupportedFeatureError, install_hint
from .geometry import MAX_COORDINATE, UNITS_PER_MM, Drawing, Fill, Frame, Pen, Trace, check_point
from .linetypes import dash
from .polygons import clipped_fill, solid_regions

try:
    import ezdxf
    from ezdxf import units
    from ezdxf.addons import acadctb
    from ezdxf.addons.drawing import RenderContext
    from ezdxf.entities import LWPolyline
    from ezdxf.entities.boundary_paths import ArcEdge, LineEdge, PolylinePath
    from ezdxf.filemanagement import dxf_stream_info
    from ezdxf.lldxf.const import VALID_DXF_LINEWEIGHTS
    from ezdxf.xclip import XClip
except ImportError as exc:
    raise ConversionError(install_hint("dxf")) from exc

_UNIT_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4, "ft": 304.8}
_DECLARED = {1: "in", 2: "ft", 4: "mm", 5: "cm", 6: "m"}


@contextmanager
def dxf_errors():
    """Translate library failures from parsing, resolving properties and drawing entities."""
    try:
        yield
    except ConversionError:
        raise
    except (
        ezdxf.DXFError,
        ValueError,
        LookupError,
        StopIteration,
        ArithmeticError,
        RecursionError,
    ) as exc:
        raise ConversionError(f"Invalid DXF: {exc}") from exc


@dxf_errors()
def load_dxf(
    data: bytes, dxf_units: str | None = None, default_units: str | None = None
) -> tuple[ezdxf.document.Drawing, float]:
    """Return model data and mm per unit, inspecting the actual file before ezdxf adds defaults.

    `default_units` apply to a file that declares none.
    """
    if data.startswith(b"AutoCAD Binary DXF"):
        raise UnsupportedFeatureError("Binary DXF is unsupported. Export ASCII DXF")
    # Without newline translation, ezdxf reads a file with CR LF line endings as empty.
    data = re.sub(rb"\r\n?", b"\n", data.removeprefix(b"\xef\xbb\xbf"))
    if not data.rstrip().endswith(b"\nEOF"):
        raise ConversionError("Invalid DXF, expected a final EOF record")
    # A headerless file acquires $INSUNITS=6 when loaded into a new document.
    info = dxf_stream_info(StringIO(data.decode("latin1")))
    if not "AC1009" <= info.version <= "AC1032":
        raise UnsupportedFeatureError(f"Unsupported DXF version {info.version}")
    doc = ezdxf.read(StringIO(data.decode(info.encoding)))
    name = dxf_units if dxf_units is not None else _DECLARED.get(info.insert_units)
    if name is None and not info.insert_units:
        name = default_units
    if name in _UNIT_MM:
        return doc, _UNIT_MM[name]
    if name is None and info.insert_units > 0:
        try:
            return doc, units.conversion_factor(info.insert_units, units.MM)
        except (ValueError, TypeError):
            pass
    raise ConversionError(
        "Missing or unsupported DXF units. Supply --dxf-units mm, cm, m, in or ft"
    )


def unsupported(entity, reason):
    raise UnsupportedFeatureError(
        f"Unsupported DXF {entity.dxftype()} on layer {getattr(entity.dxf, 'layer', '0')!r}: {reason}"
    )


def _validate_plane(entity):
    normal = getattr(entity.dxf, "extrusion", None)
    if normal is not None and (normal.x or normal.y or not normal.z):
        unsupported(entity, "3D extrusion")
    if getattr(entity.dxf, "thickness", 0):
        unsupported(entity, "3D thickness")


def _validate_geometry(entity):
    kind = entity.dxftype()
    _validate_plane(entity)
    if kind == "LINE":
        if not entity.dxf.hasattr("start") or not entity.dxf.hasattr("end"):
            raise ConversionError("Incomplete DXF LINE coordinates")
        if entity.dxf.start.z != entity.dxf.end.z:
            unsupported(entity, "3D line")
    elif kind in {"LWPOLYLINE", "POLYLINE"}:
        if kind == "POLYLINE" and not entity.is_2d_polyline:
            unsupported(entity, "3D or mesh polyline")
        if entity.has_width:
            unsupported(entity, "geometric polyline width")
        if kind == "POLYLINE" and entity.dxf.flags & 6:
            unsupported(entity, "curve-fitted POLYLINE")
    elif kind in {"ELLIPSE", "SPLINE"}:
        if kind == "ELLIPSE" and entity.dxf.major_axis.z:
            unsupported(entity, "3D major axis")
        if kind == "SPLINE":
            for controls in (entity.control_points, entity.fit_points):
                if len({point[2] for point in controls}) > 1:
                    unsupported(entity, "3D spline")
    elif kind == "HATCH":
        if not entity.dxf.solid_fill or entity.gradient:
            unsupported(entity, "pattern or gradient fill")
        for path in entity.paths:
            if not isinstance(path, PolylinePath) and any(
                not isinstance(e, (LineEdge, ArcEdge)) for e in path.edges
            ):
                unsupported(entity, "expected line or circular hatch edges")
    elif kind in {"SOLID", "TRACE"}:
        if len({v.z for v in entity.wcs_vertices()}) > 1:
            unsupported(entity, "3D fill with varying elevation")
    elif kind not in {"ARC", "CIRCLE"}:
        unsupported(entity, "expected 2D model-space geometry")


def _arc_tolerance(radius, scale):
    if not math.isfinite(radius) or not 0 < radius * scale <= MAX_COORDINATE / UNITS_PER_MM:
        raise ConversionError("Invalid or excessive DXF arc radius")
    return min(TOLERANCE_MM / scale, radius / 8)


def _vertices(entity, scale, breaks=None):
    kind = entity.dxftype()
    if kind == "LINE":
        return [entity.dxf.start, entity.dxf.end]
    if kind in {"LWPOLYLINE", "POLYLINE"}:
        points = list(entity.vertices_in_wcs() if kind == "LWPOLYLINE" else entity.points_in_wcs())
        if entity.is_closed and points:
            points.append(points[0])
        if entity.has_arc:
            # DXF arcs run counterclockwise, so a negative bulge swaps endpoints.
            path = points[:1]
            for segment, (a, b) in zip(entity.virtual_entities(), pairwise(points), strict=True):
                if segment.dxftype() == "ARC":
                    arc = _vertices(segment, scale)
                    if a.distance(arc[0]) > a.distance(arc[-1]):
                        arc.reverse()
                    path.extend(arc[1:-1])
                path.append(b)
                if breaks is not None:
                    breaks.append(len(path) - 1)
            return path
        if breaks is not None:
            breaks.extend(range(1, len(points)))
        return points
    if kind in {"ARC", "CIRCLE", "ELLIPSE", "SPLINE"}:
        tolerance = TOLERANCE_MM / scale
        if kind in {"CIRCLE", "ARC"}:
            tolerance = _arc_tolerance(entity.dxf.radius, scale)
        vertices = list(entity.flattening(tolerance))
        if len(vertices) > 2 and vertices[0].isclose(vertices[-1], rel_tol=0, abs_tol=1e-10):
            vertices[-1] = vertices[0]
        return vertices
    unsupported(entity, "expected 2D model-space geometry")


def _strokes(points, pen, page):
    if not page:
        yield Trace(tuple(points), pen)
        return
    bounds = (0, 0, page.width, page.height)
    active = []
    for a, b in pairwise(points):
        part = clip_segment(a, b, bounds)
        if active and (not part or part[0] != active[-1]):
            yield Trace(tuple(active), pen)
            active.clear()
        if part:
            if not active:
                active.append(part[0])
            active.append(part[1])
    if active:
        yield Trace(tuple(active), pen)


def _hatch_boundary(entity, path, scale):
    if isinstance(path, PolylinePath):
        poly = LWPolyline.new()
        poly.set_points(path.vertices, format="xyb")
        poly.closed = True
        points = _vertices(poly, scale)
    else:
        points = []
        for edge in path.edges:
            if isinstance(edge, LineEdge):
                part = [edge.start_point, edge.end_point]
            elif isinstance(edge, ArcEdge):
                tolerance = _arc_tolerance(edge.radius, scale)
                part = list(edge.construction_tool().flattening(tolerance))
                if not edge.ccw:
                    part.reverse()
            else:
                unsupported(entity, "expected line or circular hatch edges")
            if points and not points[-1].isclose(part[0], rel_tol=0, abs_tol=1e-8):
                raise ConversionError("Disconnected DXF hatch edges")
            points.extend(part[1:] if points else part)
        if points and not points[0].isclose(points[-1], rel_tol=0, abs_tol=1e-8):
            raise ConversionError("Unclosed DXF hatch boundary")
    return entity.ocs().points_to_wcs(points)


def _area(entity, pen, scale, page):
    if entity.dxftype() == "HATCH":
        paths = entity.paths.rendering_paths(entity.dxf.hatch_style)
        rings = [_hatch_boundary(entity, path, scale) for path in paths]
    else:
        rings = [entity.wcs_vertices()]
    contours = tuple(tuple((p.x * scale, p.y * scale) for p in ring) for ring in rings)
    if not contours or any(len(set(ring)) < 3 for ring in contours):
        raise ConversionError("Invalid DXF fill boundary")
    bounds = (0, 0, page.width * UNITS_PER_MM, page.height * UNITS_PER_MM) if page else None
    return clipped_fill(Fill(contours, pen, "evenodd"), bounds)


def plot_context(doc):
    # Minimal R12 files can name undeclared layers. Their default ACI 7 is black on paper.
    for layer in {getattr(entity.dxf, "layer", "0") for entity in doc.entitydb.values()}:
        if layer not in doc.layers:
            doc.layers.add(layer)
    ctx = RenderContext(doc, ctb=acadctb.new_ctb(), export_mode=True)
    ctx.current_layout_properties.set_colors("#ffffff", "#000000")
    return ctx


def visible_entities(entities, ctx):
    for entity in entities:
        if not isinstance(entity, ezdxf.entities.DXFGraphic):
            unsupported(entity, "unknown graphical entity")
        layer = ctx.layers.get(ctx.resolve_layer(entity).lower())
        if (layer and not layer.is_visible) or not ctx.resolve_visible(entity):
            continue
        props = ctx.resolve_all(entity)
        if entity.dxftype() == "INSERT":
            _validate_plane(entity)
            ref = entity.dxf
            block = entity.block()
            if ctx.inside_block_reference or block is None or block.block.is_xref:
                unsupported(entity, "nested, missing or external block")
            if entity.mcount != 1 or entity.attribs or XClip(entity).has_clipping_path:
                unsupported(entity, "array, attributes or clipping")
            if ref.xscale <= 0 or not math.isclose(ref.xscale, ref.yscale):
                unsupported(entity, "requires positive uniform scale")
            ctx.push_state(props)
            try:
                children = entity.virtual_entities(
                    skipped_entity_callback=unsupported, redraw_order=True
                )
                yield from visible_entities(children, ctx)
            finally:
                ctx.pop_state()
            continue
        if len(props.color) == 9 and props.color[7:] != "ff":
            unsupported(entity, "partial transparency")
        if props.linetype_name != "CONTINUOUS" and not props.linetype_pattern:
            unsupported(entity, f"linetype {props.linetype_name}")
        _validate_geometry(entity)
        yield entity, props


@dxf_errors()
def read_dxf(data: bytes, dxf_units: str | None = None, page: Frame | None = None) -> Drawing:
    doc, scale = load_dxf(data, dxf_units)
    items = []
    for entity, props in visible_entities(
        doc.modelspace().entities_in_redraw_order(), plot_context(doc)
    ):
        match = re.fullmatch(r"PEN_(\d{3})", props.layer)
        index = int(match[1]) if match and 1 <= int(match[1]) <= 255 else None
        rgb = tuple(bytes.fromhex(props.color[1:7]))
        pen = Pen(rgb, props.lineweight, index)
        if entity.dxftype() in {"HATCH", "SOLID", "TRACE"}:
            area = _area(entity, pen, scale, page)
            if area:
                items.append(area)
            continue
        # PLINEGEN (bit 128) controls continuity across original polyline vertices.
        restart = (
            props.linetype_pattern
            and entity.dxftype() in {"POLYLINE", "LWPOLYLINE"}
            and not entity.dxf.flags & 128
        )
        breaks = [] if restart else None
        points = [(p.x * scale, p.y * scale) for p in _vertices(entity, scale, breaks)]
        if len(points) < 2:
            raise ConversionError("Invalid DXF path with fewer than two vertices")
        for point in points:
            check_point(point)
        if props.linetype_pattern:
            pattern = [length * scale * props.linetype_scale for length in props.linetype_pattern]
            start = 0
            for end in breaks or [len(points) - 1]:
                for piece in dash(points[start : end + 1], pattern)[0]:
                    if len(piece) == 1:
                        if not page or clip_segment(
                            piece[0], piece[0], (0, 0, page.width, page.height)
                        ):
                            items.append(Trace(piece, pen))
                    else:
                        items.extend(_strokes(piece, pen, page))
                start = end
        else:
            items.extend(_strokes(points, pen, page))
    return Drawing(items, page).require_ink()


def _real_size(drawing: Drawing, scale: float) -> Drawing:
    """The geometry divided by the scale. Line widths stay those of the sheet, as in CAD."""

    def real(points):
        return tuple((x / scale, y / scale) for x, y in points)

    page = drawing.page
    if page:
        page = Frame(*(v / scale for v in (page.x, page.y, page.width, page.height)))
    items = [
        replace(item, contours=tuple(map(real, item.contours)))
        if isinstance(item, Fill)
        else replace(item, points=real(item.points))
        for item in drawing.items
    ]
    return Drawing(items, page)


@dxf_errors()
def write_dxf(drawing: Drawing, *, scale: float = 1, layers=None) -> bytes:
    """Write what the drawing shows at its real size: the sheet size divided by `scale`.

    `layers` names the layer of each item. An item without a name goes on the layer of its pen.
    """
    if not math.isfinite(scale) or scale <= 0:
        raise ConversionError("The scale of the drawing must be a positive number")
    if scale != 1:
        drawing = _real_size(drawing, scale)
    doc = ezdxf.new("R2010", units=units.MM)
    model = doc.modelspace()
    ink = drawing.ink_frame()
    doc.header["$EXTMIN"] = model.dxf.extmin = (ink.x, ink.y, 0)
    doc.header["$EXTMAX"] = model.dxf.extmax = (ink.x + ink.width, ink.y + ink.height, 0)
    frame = drawing.page or ink
    doc.set_modelspace_vport(
        height=1.1 * max(frame.width, frame.height),
        center=(frame.x + frame.width / 2, frame.y + frame.height / 2),
    )
    rounded = {}
    for item, name in zip(drawing.items, layers or repeat(None)):
        pen = item.pen
        layer = name or f"PEN_{pen.index or 1:03d}"
        if layer not in doc.layers:
            doc.layers.add(layer).rgb = pen.rgb
        attrs = {"layer": layer, "true_color": ezdxf.colors.rgb2int(pen.rgb)}
        if isinstance(item, Fill):
            for outer, *holes in solid_regions(item):
                hatch = model.add_hatch(dxfattribs=attrs)
                hatch.paths.add_polyline_path(outer, is_closed=True, flags=1)
                for hole in holes:
                    hatch.paths.add_polyline_path(hole, is_closed=True, flags=0)
            continue
        points = item.points
        if all(p == points[0] for p in points):
            hatch = model.add_hatch(dxfattribs=attrs)
            hatch.paths.add_edge_path().add_arc(points[0], pen.width / 2 / scale, 0, 360)
            continue
        weight = min(VALID_DXF_LINEWEIGHTS[1:], key=lambda w: abs(w - 100 * pen.width))
        if not math.isclose(weight / 100, pen.width):
            rounded[pen.width] = weight / 100
        attrs["lineweight"] = weight
        if len(points) == 2:
            model.add_line(*points, dxfattribs=attrs)
        else:
            closed = points[0] == points[-1]
            model.add_lwpolyline(points[:-1] if closed else points, close=closed, dxfattribs=attrs)
    if rounded:
        detail = ", ".join(f"{old:g} → {new:g}" for old, new in sorted(rounded.items()))
        warnings.warn(f"Rounded DXF lineweights (mm): {detail}", stacklevel=2)
    output = StringIO()
    doc.write(output)
    return output.getvalue().encode("utf-8")
