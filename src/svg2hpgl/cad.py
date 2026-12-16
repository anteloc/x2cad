"""Engineering views of 3D models made with build123d, drawn on a drafting View.

Hidden-line removal comes from the OpenCascade kernel, through build123d's drawing_view.
Models use the CAD convention: X to the right, Y to the back and Z up, in millimeters.
Install with the cad extra: pip install 'svg2hpgl[cad]'.
"""

import math

try:
    from build123d import Compound, GeomType, Keep, Plane, Shape, Vector
except ImportError as exc:  # pragma: no cover - depends on the environment
    raise ImportError("Install the cad extra: pip install 'svg2hpgl[cad]'") from exc

from .drafting import View, _solid
from .errors import ConversionError
from .geometry import Fill, Pen
from .polygons import hatch as hatch_lines

# Where each standard view looks (from the viewer into the model) and its up direction.
LOOKS = {
    "front": ((0, 1, 0), (0, 0, 1)),
    "rear": ((0, -1, 0), (0, 0, 1)),
    "top": ((0, 0, -1), (0, 1, 0)),
    "bottom": ((0, 0, 1), (0, -1, 0)),
    "left": ((1, 0, 0), (0, 0, 1)),  # Seen from the left of the model.
    "right": ((-1, 0, 0), (0, 0, 1)),
}
HATCH_ANGLES = (45, -45, 30, -30, 60, -60)  # Adjacent parts get different directions.
STEP = 0.4  # Sheet millimeters between points of curves without a native HP-GL/2 form.


def _look(look):
    """The direction, up and right of a standard view's name, or of (direction, up)."""
    if isinstance(look, str):
        if look not in LOOKS:
            raise ConversionError(f"look must be one of {', '.join(LOOKS)} or (direction, up)")
        look = LOOKS[look]
    direction, up = (Vector(*v) for v in look)
    if direction.length == 0 or direction.cross(up).length == 0:
        raise ConversionError("A view needs a direction and an up that are not parallel")
    direction = direction.normalized()
    up = (up - direction * up.dot(direction)).normalized()  # Square to the direction.
    return direction, up, direction.cross(up)  # The view's right is direction × up.


def project(point, look="front") -> tuple[float, float]:
    """The view coordinates (right, up) in model millimeters of a 3D model point.

    `look` names a standard view, such as "front" or "top", or is a (direction, up) pair
    for a pictorial view, such as ((1, 1, -1), (0, 0, 1)) for an isometric one.
    """
    _, up, right = _look(look)
    p = Vector(*point)
    return (p.dot(right), p.dot(up))


def _shape(shapes) -> Shape:
    if isinstance(shapes, Shape):
        return shapes
    shapes = [s for s in shapes if s is not None]
    if not shapes:
        raise ConversionError("Nothing to draw: no shapes")
    return Compound(shapes)


def _points(edge, view: View) -> list:
    n = max(8, math.ceil(view.length(edge.length) / STEP))
    return [(p.X, p.Y) for p in edge.positions([i / n for i in range(n + 1)])]


def _edge(view: View, edge) -> None:
    """Draw a projected edge: lines and circles natively, other curves as polylines."""
    plot = view.plot
    start, end = edge.start_point(), edge.end_point()
    if edge.geom_type == GeomType.LINE:
        plot.line(view(start.X, start.Y), view(end.X, end.Y))
    elif edge.geom_type == GeomType.CIRCLE:
        c, r = edge.arc_center, edge.radius
        if edge.is_closed:
            plot.circle(view(c.X, c.Y), view.length(r))
            return
        middle = edge.position_at(0.5)
        a0, am, a1 = (math.degrees(math.atan2(p.Y - c.Y, p.X - c.X)) for p in (start, middle, end))
        sweep = (a1 - a0) % 360
        if (am - a0) % 360 > sweep:  # The arc runs clockwise.
            sweep -= 360
        plot.arc(view(c.X, c.Y), view.length(r), a0, sweep)
    else:
        plot.line(*view.points(_points(edge, view)))


def view(drawing_view: View, shapes, look="front", *, hidden=True) -> None:
    """Draw the model as seen from `look`: visible edges thick and, with `hidden`, hidden
    edges as thin hidden lines. A list of shapes is an assembly that hides itself."""
    direction, up, _ = _look(look)
    visible, behind = _shape(shapes).drawing_view(direction * -1000, up, (0, 0, 0))
    plot = drawing_view.plot
    _solid(plot, drawing_view.thick)
    for edge in visible:
        _edge(drawing_view, edge)
    if hidden and behind:
        _solid(plot, drawing_view.thin)
        plot.line_type("hidden")
        for edge in behind:
            _edge(drawing_view, edge)
        plot.line_type()


def _ring(wire, look, drawing_view: View) -> tuple:
    points = []
    for edge in wire.order_edges():
        if edge.geom_type == GeomType.LINE:
            run = [edge.start_point(), edge.end_point()]
        else:
            n = max(8, math.ceil(drawing_view.length(edge.length) / STEP))
            run = edge.positions([i / n for i in range(n + 1)])
        if points and (points[-1] - run[-1]).length < (points[-1] - run[0]).length:
            run.reverse()
        points += run if not points else run[1:]
    return tuple(drawing_view(project(p, look)) for p in points)


def section(drawing_view: View, parts, look="front", at: float = 0, *, spacing=1.5, hidden=False):
    """A section view: cut the parts with the plane `at` model mm along the view direction,
    draw what lies beyond it, and hatch each part's cut faces.

    `parts` are shapes, or (shape, angle) pairs. Parts get 45°, -45°, 30°... in turn, and
    an angle of None leaves a part unhatched, as for shafts, keys and ribs cut lengthwise.
    """
    direction, _, _ = _look(look)
    plane = Plane(origin=direction * at, z_dir=direction)
    entries = [p if isinstance(p, tuple) else (p, HATCH_ANGLES[i % 6]) for i, p in enumerate(parts)]
    beyond = []
    for shape, _ in entries:
        kept = shape.split(plane, keep=Keep.TOP)  # A shape, a list of them, or None.
        pieces = kept if isinstance(kept, list) else [kept]
        beyond += [piece for piece in pieces if piece is not None and piece.volume > 0]
    view(drawing_view, beyond, look, hidden=hidden)
    plot = drawing_view.plot
    _solid(plot, drawing_view.thin)
    for shape, angle in entries:
        if angle is None:
            continue
        for face in shape.intersect(plane) or []:
            rings = [_ring(face.outer_wire(), look, drawing_view)]
            rings += [_ring(w, look, drawing_view) for w in face.inner_wires()]
            for line in hatch_lines(Fill(tuple(rings), Pen(), "evenodd"), spacing, angle):
                plot.line(*line.points)
