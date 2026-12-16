"""Optional ASCII DXF support. All drawing coordinates are converted to mm."""

import math
from io import StringIO
from itertools import pairwise

from .coordinates import clip_segment
from .curves import TOLERANCE_MM
from .errors import ConversionError, UnsupportedFeatureError
from .geometry import MAX_COORDINATE, UNITS_PER_MM, Drawing, Frame, Pen, Trace, check_point

try:
    import ezdxf
    from ezdxf import units
    from ezdxf.filemanagement import dxf_stream_info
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
        f"Unsupported DXF {entity.dxftype()} on layer {entity.dxf.layer!r}: {reason}"
    )


def _validate_plane(entity):
    normal = getattr(entity.dxf, "extrusion", None)
    if normal is not None and (normal.x or normal.y or not normal.z):
        unsupported(entity, "3D extrusion")
    if getattr(entity.dxf, "thickness", 0):
        unsupported(entity, "3D thickness")


def _vertices(entity, tolerance):
    kind = entity.dxftype()
    _validate_plane(entity)
    if kind == "LINE":
        if entity.dxf.start.z != entity.dxf.end.z:
            unsupported(entity, "3D line")
        return [entity.dxf.start, entity.dxf.end]
    if kind in {"LWPOLYLINE", "POLYLINE"}:
        if kind == "POLYLINE" and not entity.is_2d_polyline:
            unsupported(entity, "3D or mesh polyline")
        if entity.has_width:
            unsupported(entity, "geometric polyline width")
        if kind == "POLYLINE" and entity.dxf.flags & 6:
            unsupported(entity, "curve-fitted POLYLINE")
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
        if kind == "ELLIPSE" and entity.dxf.major_axis.z:
            unsupported(entity, "3D major axis")
        if kind == "SPLINE":
            for controls in (entity.control_points, entity.fit_points):
                if len({point[2] for point in controls}) > 1:
                    unsupported(entity, "3D spline")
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


def read_dxf(data: bytes, dxf_units: str | None = None, page: Frame | None = None) -> Drawing:
    doc, scale = load_dxf(data, dxf_units)
    items = []
    for entity in doc.modelspace():
        try:
            points = [(p.x * scale, p.y * scale) for p in _vertices(entity, TOLERANCE_MM / scale)]
        except ConversionError:
            raise
        except (ezdxf.DXFError, ValueError, IndexError, ArithmeticError, RecursionError) as exc:
            raise ConversionError(f"Invalid DXF {entity.dxftype()}: {exc}") from exc
        if len(points) < 2:
            raise ConversionError("Invalid DXF path with fewer than two vertices")
        for point in points:
            check_point(point)
        items.extend(_strokes(points, Pen(), page))
    return Drawing(items, page).require_ink()


def write_dxf(drawing: Drawing) -> bytes:
    doc = ezdxf.new("R2010", units=units.MM)
    model = doc.modelspace()
    for item in drawing.items:
        if not isinstance(item, Trace) or len(item.points) < 2:
            raise UnsupportedFeatureError("Cannot export DXF areas or dots")
        points = item.points
        if len(points) == 2:
            model.add_line(*points)
        else:
            closed = points[0] == points[-1]
            model.add_lwpolyline(points[:-1] if closed else points, close=closed)
    output = StringIO()
    doc.write(output)
    return output.getvalue().encode("utf-8")
