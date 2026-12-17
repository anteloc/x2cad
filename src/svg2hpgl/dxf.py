"""Optional ASCII DXF support. All drawing coordinates are converted to mm."""

import math
import re
import warnings
from io import StringIO
from itertools import pairwise

from .coordinates import clip_segment
from .curves import TOLERANCE_MM
from .errors import ConversionError, UnsupportedFeatureError
from .geometry import MAX_COORDINATE, UNITS_PER_MM, Drawing, Fill, Frame, Pen, Trace, check_point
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
    raise ConversionError("Install DXF support: pip install 'svg2hpgl[dxf]'") from exc

_UNIT_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4, "ft": 304.8}
_DECLARED = {1: "in", 2: "ft", 4: "mm", 5: "cm", 6: "m"}


def load_dxf(data: bytes, dxf_units: str | None = None) -> tuple[ezdxf.document.Drawing, float]:
    """Return model data and mm per unit, inspecting the actual file before ezdxf adds defaults."""
    if data.startswith(b"AutoCAD Binary DXF"):
        raise UnsupportedFeatureError("Binary DXF is unsupported. Export ASCII DXF")
    data = data.removeprefix(b"\xef\xbb\xbf")
    if not data.rstrip().endswith(b"\nEOF"):
        raise ConversionError("Invalid DXF, expected a final EOF record")
    try:
        # A headerless file acquires $INSUNITS=6 when loaded into a new document.
        info = dxf_stream_info(StringIO(data.decode("latin1")))
        if not "AC1009" <= info.version <= "AC1032":
            raise UnsupportedFeatureError(f"Unsupported DXF version {info.version}")
        doc = ezdxf.read(StringIO(data.decode(info.encoding)))
    except ConversionError:
        raise
    except (ezdxf.DXFError, ValueError, IndexError, KeyError, StopIteration, OverflowError) as exc:
        raise ConversionError(f"Invalid DXF: {exc}") from exc
    name = dxf_units if dxf_units is not None else _DECLARED.get(info.insert_units)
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
    elif kind not in {"ARC", "CIRCLE", "SOLID", "TRACE"}:
        unsupported(entity, "expected 2D model-space geometry")


def _vertices(entity, tolerance):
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
                    arc = _vertices(segment, tolerance)
                    if a.distance(arc[0]) > a.distance(arc[-1]):
                        arc.reverse()
                    path.extend(arc[1:-1])
                path.append(b)
            return path
        return points
    if kind in {"ARC", "CIRCLE", "ELLIPSE", "SPLINE"}:
        if kind in {"CIRCLE", "ARC"}:
            radius = entity.dxf.radius
            if (
                not math.isfinite(radius)
                or not 0 < radius * TOLERANCE_MM / tolerance <= MAX_COORDINATE / UNITS_PER_MM
            ):
                raise ConversionError(f"Invalid or excessive DXF {kind} radius")
            tolerance = min(tolerance, radius / 8)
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


def _hatch_boundary(entity, path, tolerance):
    if isinstance(path, PolylinePath):
        poly = LWPolyline.new()
        poly.set_points(path.vertices, format="xyb")
        poly.closed = True
        points = _vertices(poly, tolerance)
    else:
        points = []
        for edge in path.edges:
            if isinstance(edge, LineEdge):
                part = [edge.start_point, edge.end_point]
            elif isinstance(edge, ArcEdge):
                if edge.radius <= 0 or not math.isfinite(edge.radius):
                    raise ConversionError("Invalid DXF hatch radius")
                part = list(edge.construction_tool().flattening(min(tolerance, edge.radius / 8)))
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
        rings = [_hatch_boundary(entity, path, TOLERANCE_MM / scale) for path in paths]
    else:
        rings = [entity.wcs_vertices()]
    contours = tuple(tuple((p.x * scale, p.y * scale) for p in ring) for ring in rings)
    if not contours or any(len(set(ring)) < 3 for ring in contours):
        raise ConversionError("Invalid DXF fill boundary")
    bounds = (0, 0, page.width * UNITS_PER_MM, page.height * UNITS_PER_MM) if page else None
    return clipped_fill(Fill(contours, pen, "evenodd"), bounds)


def plot_context(doc):
    # Minimal R12 files can name undeclared layers. Their default ACI 7 is black on paper.
    for entity in list(doc.entitydb.values()):
        layer = getattr(entity.dxf, "layer", "0")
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
        if props.linetype_name != "CONTINUOUS":
            unsupported(entity, f"linetype {props.linetype_name}")
        _validate_geometry(entity)
        yield entity, props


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
        try:
            if entity.dxftype() in {"HATCH", "SOLID", "TRACE"}:
                area = _area(entity, pen, scale, page)
                if area:
                    items.append(area)
                continue
            points = [(p.x * scale, p.y * scale) for p in _vertices(entity, TOLERANCE_MM / scale)]
        except ConversionError:
            raise
        except (ezdxf.DXFError, ValueError, IndexError, ArithmeticError, RecursionError) as exc:
            raise ConversionError(f"Invalid DXF {entity.dxftype()}: {exc}") from exc
        if len(points) < 2:
            raise ConversionError("Invalid DXF path with fewer than two vertices")
        for point in points:
            check_point(point)
        items.extend(_strokes(points, pen, page))
    return Drawing(items, page).require_ink()


def write_dxf(drawing: Drawing) -> bytes:
    doc = ezdxf.new("R2010", units=units.MM)
    model = doc.modelspace()
    rounded = {}
    for item in drawing.items:
        pen = item.pen
        layer = f"PEN_{pen.index or 1:03d}"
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
            hatch.paths.add_edge_path().add_arc(points[0], pen.width / 2, 0, 360)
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
