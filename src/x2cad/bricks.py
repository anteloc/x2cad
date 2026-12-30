"""LEGO-style drafting: real LDraw parts and models as views, sections and parts lists.

Everything about a build is in LDU, in LDraw's own coordinates: x to the right, y down (so up
is negative) and z to the back, with each part at its LDraw origin. A stud is 20 LDU wide, a
brick 24 high and a plate 8. To count in those, place parts with STUD, BRICK and PLATE, and
write {studs}, {bricks} or {plates} in dimensions. Only the sheet is in millimeters.

Needs the bricks extra, and the LDraw parts library, which it finds in LDRAWDIR or the usual
folders.

Parts are read by ldraw2svg (see _vendor), whose hidden-line rules occlusion.py follows.
"""

import math
import re
from collections import Counter
from dataclasses import dataclass
from difflib import get_close_matches
from functools import cache, cached_property
from pathlib import Path

from .errors import ConversionError, install_hint

try:
    import numpy as np
    import shapely
except ImportError as exc:  # pragma: no cover - depends on the environment
    raise ImportError(install_hint("bricks")) from exc

from . import drafting
from ._vendor import ldraw2svg as ldraw
from .checks import MIN_TEXT
from .geometry import UNITS_PER_MM, Fill, Frame, Pen
from .metrics import record_cache
from .occlusion import cross, nearest, visible
from .polygons import hatch as hatch_lines

STUD, BRICK, PLATE = 20, 24, 8  # LDU: the stud pitch, and the heights of bricks and plates.
UNITS = {"studs": STUD, "bricks": BRICK, "plates": PLATE}  # Other units to write sizes in.
LDU = 0.4  # Millimeters.
TOOTH = 1.25  # LDU of pitch radius per gear tooth.
SCALES = (5, 2, 1, 1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 10, 1 / 20, 1 / 50, 1 / 100)
CLEAR = 0.7  # Sheet mm: details drawn smaller than this, such as studs, run together.
PENS = 100  # Filled views and grids define pens from this number on, each time they draw.
NO_COLOR = 16  # LDraw's code for a part whose color is not given.
SNAP = 0.05  # LDU: lines are joined on this grid. Hidden ones end 0.01 off: never on a tie.
REACH = 0.3  # LDU: lines are extended this much to close the outlines of areas.
NAME = 40  # Characters: longer names are cut short in parts lists.
NUDGE = 0.013  # LDU: cuts are moved this much, off the round numbers where faces lie.
LIBRARY = "https://library.ldraw.org/library/updates/complete.zip"

# Rotations as LDraw files write them, for the direction in which the studs face.
UPS = {
    "up": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "down": ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
    "front": ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    "back": ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
    "left": ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
    "right": ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
}


# The parts library


@cache
def _library() -> ldraw.Library:
    root = ldraw.find_ldraw_dir(None)
    if root is None:
        raise ConversionError(
            f"No LDraw parts library found. Download {LIBRARY} and unzip it in your home folder, "
            "which makes ~/ldraw, or set LDRAWDIR to the folder that holds parts/ and p/"
        )
    return ldraw.Library(root)


@cache
def _colors() -> ldraw.Colors:
    return ldraw.Colors(_library().ldconfig())


@cache
def _color_names() -> dict[int, str]:
    path = _library().ldconfig()
    lines = ldraw.read_text(path) if path else []
    found = (re.match(r"0\s+!COLOUR\s+(\S+)\s+CODE\s+(\d+)", line) for line in lines)
    return {int(m[2]): m[1].replace("_", " ") for m in found if m}


def _plain(name: str) -> str:
    return re.sub(r"[\s_-]", "", name).lower()


def _color(color) -> int:
    """The LDraw code of a color given as a name, a code or None."""
    if color is None:
        return NO_COLOR
    if isinstance(color, int) and not isinstance(color, bool) and color >= 0:
        return color
    names = {_plain(name): code for code, name in _color_names().items()}
    if isinstance(color, str) and _plain(color) in names:
        return names[_plain(color)]
    close = get_close_matches(_plain(str(color)), names, 3)
    hint = ", ".join(_color_names()[names[c]] for c in close) or "Red, Light Bluish Grey or Tan"
    raise ConversionError(f"No LDraw color {color!r}. Use a code, or a name such as {hint}")


def _color_name(code: int) -> str:
    if code == NO_COLOR:
        return ""
    return _color_names().get(code) or f"#{code & 0xFFFFFF:06X}"


def _rgb(key) -> tuple[int, int, int]:
    """The color of a face on white paper, mixing transparent colors with the white."""
    if key == NO_COLOR:
        return (255, 255, 255)
    alpha = _colors().alpha(key)
    return tuple(round(255 + (min(max(v, 0), 255) - 255) * alpha) for v in _colors().main(key))


_EMBEDDED: dict[str, list[str]] = {}  # The text of parts that model files bring along.


class _Loader(ldraw.Loader):
    """Reads parts, with or without their studs."""

    def __init__(self, studs: bool):
        super().__init__(_library(), _colors())
        self.mpd, self.local_dirs, self.studs = {}, [], studs

    def get(self, name):
        key = name.replace("\\", "/").lower()
        if not self.studs and key.rsplit("/", 1)[-1].startswith(("stud", "stug")):
            return ldraw.LFile()
        if key in _EMBEDDED:
            return ldraw.parse_lines(_EMBEDDED[key])
        return super().get(name)


@cache
def _loader(studs: bool) -> _Loader:
    return _Loader(studs)


def _text(number: str) -> list[str] | None:
    key = f"{number}.dat"
    if key in _EMBEDDED:
        return _EMBEDDED[key]
    path = _library().find(key, [])
    return ldraw.read_text(path) if path else None


@cache
def describe(number: str) -> str:
    """A part's name in the LDraw library, following parts that were renumbered."""
    number = _number(number)
    lines = _text(number)
    if lines is None:
        raise ConversionError(f"No LDraw part {number!r}. Look for it with: x2cad parts QUERY")
    name = " ".join(lines[0].split()[1:]).lstrip("=_") if lines else ""
    if moved := re.match(r"~Moved to (\S+)", name):
        return describe(moved[1].replace("\\", "/"))
    return name


def _number(number) -> str:
    return re.sub(r"\.dat$", "", str(number).strip().replace("\\", "/").lower())


class _Shape:
    """A part's triangles and lines as arrays, in the part's own coordinates."""

    def __init__(self, number: str, studs: bool):
        describe(number)  # Raises an error for an unknown part.
        loader = _loader(studs)
        faces, lines, conditional = loader.flatten(loader.get(f"{number}.dat"), NO_COLOR)
        self.colors = list(dict.fromkeys(color for _, color, _, _ in faces))
        position = {color: i for i, color in enumerate(self.colors)}
        triangles, info = [], []
        for points, color, cull, ccw in faces:
            for k in range(1, len(points) - 1):
                triangles.append((points[0], points[k], points[k + 1]))
                info.append((position[color], cull, ccw))
        info = np.array(info, int).reshape(-1, 3)
        self.triangles = np.array(triangles, float).reshape(-1, 3, 3)
        self.color, self.cull, self.ccw = info[:, 0], info[:, 1] == 1, info[:, 2] == 1
        self.lines = np.array([p for p, _ in lines], float).reshape(-1, 2, 3)
        self.conditional = np.array([p for p, _ in conditional], float).reshape(-1, 4, 3)
        points = np.concatenate([self.triangles.reshape(-1, 3), self.lines.reshape(-1, 3)])
        if not len(points):
            points = np.zeros((1, 3))
        self.low, self.high = points.min(0), points.max(0)
        self.sides, self.between = _shared_sides(self.triangles)


def _shared_sides(triangles):
    """The sides that two triangles share, as lines, and the indices of both triangles."""
    corners, index = np.unique(np.round(triangles.reshape(-1, 3), 3), axis=0, return_inverse=True)
    index = index.reshape(-1, 3)
    sides = np.sort(np.concatenate([index[:, [0, 1]], index[:, [1, 2]], index[:, [2, 0]]]), axis=1)
    owner = np.tile(np.arange(len(index)), 3)
    ends, side, count = np.unique(sides, axis=0, return_inverse=True, return_counts=True)
    order = np.argsort(side.ravel(), kind="stable")
    first = (np.cumsum(count) - count)[count == 2]
    return corners[ends[count == 2]], owner[order[np.stack([first, first + 1], 1)]]


@cache
def _shape(number: str, studs: bool) -> _Shape:
    return _Shape(number, studs)


def search(query: str) -> list[tuple[str, str]]:
    """The (number, name) of every part whose name has all the query's words, simplest first."""
    query = re.sub(r"(?<=\d)x(?=\d)", " x ", query.lower())
    words = query.split()
    found = []
    for folder in _library().search:
        if Path(folder).name.lower() != "parts":
            continue
        for path in Path(folder).glob("*.dat"):
            with path.open(encoding="utf-8", errors="replace") as file:
                name = " ".join(file.readline().split()[1:])
            if name[:1] in "~=_":  # Subparts, aliases and shortcuts to colored parts.
                continue
            tokens = [path.stem.lower(), *re.split(r"[\s,()]+", name.lower())]
            if all(any(t == w if w.isdigit() else t.startswith(w) for t in tokens) for w in words):
                found.append((path.stem, name))
    return sorted(found, key=lambda p: (len(p[1].split()), len(p[0]), p[0]))


# Placing parts


@dataclass(frozen=True)
class Part:
    """An LDraw part, with its origin `at` a point in LDU."""

    number: str
    at: tuple[float, float, float]
    color: int = NO_COLOR
    matrix: tuple[tuple[float, float, float], ...] = UPS["up"]

    def __str__(self) -> str:
        at = ", ".join(f"{v:g}" for v in self.at)
        return " ".join(filter(None, (_color_name(self.color), self.number, f"at ({at})")))


def _place(at, turn, up, matrix):
    """A position and a rotation, checked."""
    at = tuple(float(v) for v in at)
    if len(at) != 3 or not all(map(math.isfinite, at)):
        raise ConversionError("Place parts at an (x, y, z) point in LDU")
    if matrix is not None:
        if turn or up != "up":
            raise ConversionError("Give either a matrix, or turn and up")
        rows = np.array(matrix, float)
        if rows.size != 9 or not np.isfinite(rows).all():
            raise ConversionError("A matrix has 9 numbers: a b c d e f g h i, as in LDraw files")
        return np.array(at), rows.reshape(3, 3)
    if up not in UPS:
        raise ConversionError(f"up must be one of {', '.join(UPS)}")
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return np.array(at), np.round(np.array(UPS[up]) @ ((c, 0, -s), (0, 1, 0), (s, 0, c)), 12)


def _part(number, color, at, matrix) -> Part:
    number = _number(number)
    describe(number)
    at = tuple(np.round(at, 6).tolist())
    return Part(number, at, color, tuple(map(tuple, np.round(matrix, 9).tolist())))


def part(number, at, color=None, *, turn=0, up="up", matrix=None) -> Part:
    """Place a part with its LDraw origin at the point `at`, such as (40, -24, 0).

    `color` is an LDraw color name or code. `turn` spins the part about its studs' direction,
    in degrees counterclockwise seen from the studs' side, which is above. `up` is where the
    studs then face: up, down, front, back, left or right. `matrix` replaces both with a
    rotation as LDraw files write it.
    """
    return _part(number, _color(color), *_place(at, turn, up, matrix))


def model(file, at=(0, 0, 0), name=None, *, turn=0, up="up", matrix=None) -> list[Part]:
    """Place a whole .ldr or .mpd file, or the sub-model `name` inside it, and return its parts.
    The model's origin goes to `at`; `turn`, `up` and `matrix` work as in `part`."""
    path = Path(file)
    if not path.is_file():
        raise ConversionError(f"No model file {str(file)!r}")
    lines = ldraw.read_text(path)
    main, files = ldraw.split_mpd(lines)
    _EMBEDDED.update({key: text for key, text in files.items() if key.endswith(".dat")})
    if name is None:
        root = files[main] if main else lines
    elif name.lower() in files or f"{name.lower()}.ldr" in files:
        root = files.get(name.lower()) or files[f"{name.lower()}.ldr"]
    else:
        raise ConversionError(f"No sub-model {name!r} in {path.name}. It has: {', '.join(files)}")
    parts = []

    def walk(lines, at, matrix, color, depth):
        if depth > 64:
            raise ConversionError(f"The sub-models in {path.name} contain each other")
        for command in ldraw.parse_lines(lines).cmds:
            if command[0] != "sub":
                continue
            _, code, rotation, offset, child = command
            code = color if code == NO_COLOR else code
            place = matrix @ offset + at, matrix @ rotation
            key = child.replace("\\", "/").lower()
            if key in files and not key.endswith(".dat"):
                walk(files[key], *place, code, depth + 1)
            elif key.endswith((".ldr", ".mpd")):
                other = _library().find(key, [path.parent])
                if other is None:
                    raise ConversionError(f"{path.name} needs {child!r}, which is not there")
                parts.extend(model(other, place[0], matrix=place[1]))
            else:
                parts.append(_part(child, code, *place))

    walk(root, *_place(at, turn, up, matrix), NO_COLOR, 0)
    if not parts:
        raise ConversionError(f"No parts in {name or path.name}")
    return parts


def _all(parts) -> tuple[Part, ...]:
    """The parts in a part, a list, or lists of lists."""
    if isinstance(parts, Part):
        return (parts,)
    return tuple(p for group in parts for p in _all(group))


def _some(parts) -> tuple[Part, ...]:
    if not (parts := _all(parts)):
        raise ConversionError("Nothing to draw: no parts")
    return parts


@cache
def _box(part: Part) -> tuple:
    """The lowest and highest x, y and z of a part, without its studs."""
    shape = _shape(part.number, False)
    corners = np.array(np.meshgrid(*zip(shape.low, shape.high))).reshape(3, -1).T
    corners = corners @ np.array(part.matrix).T + part.at
    return corners.min(0), corners.max(0)


def bounds(parts) -> tuple:
    """The lowest and highest (x, y, z) of parts in LDU, without their studs. As y points
    down, the first point is the top front left corner."""
    low, high = zip(*map(_box, _some(parts)))
    low, high = np.round(np.min(low, 0), 3) + 0.0, np.round(np.max(high, 0), 3) + 0.0
    return tuple(low.tolist()), tuple(high.tolist())


# What a view shows


class _Scene:
    """Parts as a view shows them, in view space: their visible lines and areas.

    With `cut`, a depth in view space, only what lies beyond it is there, and `regions` has
    the area where the plane cuts each part. `uncut` parts stay whole when the plane cuts them.
    """

    def __init__(self, matrix, parts, studs, cut=None, solid=False, uncut=()):
        self.parts = parts
        self.regions, self.open = {}, []
        triangles, owners, colors, edges, edge_owners = [], [], [], [], []
        whole = []  # Uncut parts that cross the plane.
        for i, part in enumerate(parts):
            shape = _shape(part.number, studs)
            rotation, at = matrix @ np.array(part.matrix), matrix @ part.at
            t = shape.triangles @ rotation.T + at
            e = shape.lines @ rotation.T + at
            c = shape.conditional @ rotation.T + at
            a, b = c[:, 0, :2], c[:, 1, :2]
            outline = cross(b - a, c[:, 2, :2] - a) * cross(b - a, c[:, 3, :2] - a) > 0
            ccw = shape.ccw ^ (np.linalg.det(rotation) < 0)
            # Part files miss some outlines of round shapes: they run between a face that
            # looks at the viewer and one that looks away.
            facing = np.where(ccw, -_areas(t), _areas(t)) > 1e-6
            turns = (facing[shape.between[:, 0]] != facing[shape.between[:, 1]]) & (
                shape.cull[shape.between].all(1)
            )
            e = np.concatenate([e, c[outline][:, :2], shape.sides[turns] @ rotation.T + at])
            color, cull = shape.color, shape.cull
            if cut is not None and len(t):
                near, far = t[:, :, 2].min() < cut, t[:, :, 2].max() > cut
                if near and far and part in uncut:
                    whole.append(i)
                elif near:
                    normal = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
                    normal[~ccw] *= -1
                    t, index, chords, across = _cut(t, cut)
                    color, cull, ccw = color[index], cull[index], ccw[index]
                    e = _cut_lines(e, cut)
                    if len(chords):
                        self._region(i, chords, normal[across, :2], solid)
            keep = ~(cull & ((_areas(t) < 0) != ccw))  # Faces that look away are not seen.
            triangles.append(t[keep])
            owners.append(np.full(keep.sum(), i))
            colors += [_part_color(shape.colors[k], part.color) for k in color[keep]]
            edges.append(e)
            edge_owners.append(np.full(len(e), i))
        if whole:
            shadows = np.concatenate([triangles[i] for i in whole])
            shadows = shapely.polygons(shadows[np.abs(_areas(shadows)) > 1e-3][:, :, :2])
            shown = shapely.union_all(shadows)
            self.regions = {i: r.difference(shown) for i, r in self.regions.items()}
        plain = sum(map(len, edges))
        self.caps = sum(map(len, triangles))  # The index of the first triangle of a cut face.
        self._cap(cut, triangles, owners, colors, edges, edge_owners)
        self.triangles, self.owners = np.concatenate(triangles), np.concatenate(owners)
        self.colors = colors
        self.lines, index = visible(np.concatenate(edges), self.triangles)
        self.line_owners = np.concatenate(edge_owners)[index]
        self.line_cut = index >= plain

    def _region(self, i, chords, normals, solid):
        """Find the area where the plane cuts part i, from the segments of its faces there."""
        joined = shapely.union_all(shapely.linestrings(_extended(chords)), grid_size=SNAP)
        areas, cuts, dangles, _ = shapely.polygonize_full([joined])
        areas = [a for a in areas.geoms if a.area > 0.05]
        if solid:
            areas = [shapely.Polygon(a.exterior) for a in areas]
        else:
            areas = [a for a in areas if _material(a, chords, normals)]
        region = shapely.union_all(areas) if areas else shapely.Polygon()
        loose = [line for line in (*cuts.geoms, *dangles.geoms) if line.length > 4 * REACH]
        loose = sum(line.length for line in loose if not region.buffer(REACH).covers(line))
        if region.area < 0.05 or loose > 0.1 * joined.length:
            self.open.append(i)
        if region.area > 0.05:
            self.regions[i] = region

    def _cap(self, cut, triangles, owners, colors, edges, edge_owners):
        """Close the cut parts with faces, just in front of the plane to hide what is behind."""
        done = shapely.Polygon()
        for i, region in sorted(self.regions.items(), key=lambda r: r[1].area):
            region = shapely.make_valid(region.difference(done))
            region = shapely.MultiPolygon(_polygons(region))  # Empty when other parts cover it.
            self.regions[i] = region
            if region.is_empty:
                continue
            done = done.union(region)
            pieces = shapely.get_parts(shapely.constrained_delaunay_triangles(region))
            flat = np.array([p.exterior.coords[:3] for p in pieces])[:, :, :2]
            triangles.append(np.dstack([flat, np.full(flat.shape[:2], cut - REACH)]))
            owners.append(np.full(len(flat), i))
            colors += [self.parts[i].color] * len(flat)
            for ring in _rings(region):
                ring = np.column_stack([ring, np.full(len(ring), cut - 1.1 * REACH)])
                edges.append(np.stack([ring[:-1], ring[1:]], 1))
                edge_owners.append(np.full(len(ring) - 1, i))

    @cached_property
    def areas(self):
        """The areas between visible lines, as polygons, and the triangle seen in each."""
        joined = shapely.union_all(shapely.linestrings(_extended(self.lines)), grid_size=SNAP)
        areas = [a for a in shapely.polygonize([joined]).geoms if a.area > 0.05]
        if not areas:
            return []
        points = shapely.get_coordinates(shapely.point_on_surface(areas))
        found = nearest(points, self.triangles)
        return [(a, k) for a, k in zip(areas, found.tolist()) if k >= 0]


def _areas(triangles):
    """Twice the area of each triangle as seen, negative when counterclockwise."""
    a, b, c = (triangles[:, i, :2] for i in range(3))
    return cross(b - a, c - a)


def _part_color(key, main):
    """The color of a face, given its part's color."""
    if isinstance(key, tuple):
        return ("edge", _part_color(key[1], main))
    return main if key == NO_COLOR else key


def _polygons(shape) -> list:
    return [p for p in shapely.get_parts(shape) if p.geom_type == "Polygon" and p.area > 0.05]


def _rings(shape) -> list:
    """The outlines of polygons and of their holes, as arrays of points."""
    return [np.array(ring.coords) for p in _polygons(shape) for ring in (p.exterior, *p.interiors)]


def _plotted(points) -> list:
    return [(round(x * UNITS_PER_MM), round(y * UNITS_PER_MM)) for x, y in points]


def _extended(segments):
    along = segments[:, 1] - segments[:, 0]
    length = np.hypot(along[:, 0], along[:, 1])[:, None]
    along = np.divide(along, length, out=np.zeros_like(along), where=length > 0) * REACH
    return np.stack([segments[:, 0] - along, segments[:, 1] + along], 1)


def _cut(triangles, depth):
    """The triangles beyond a depth, with the index of the one that each comes from, and the
    segments where the plane at that depth cuts triangles, with the index of the triangle."""
    beyond = triangles[:, :, 2] >= depth
    count = beyond.sum(1)
    kept, index = [triangles[count == 3]], [np.flatnonzero(count == 3)]
    chords, across = [], []
    for alone in (1, 2):  # One corner beyond the plane, or two.
        ids = np.flatnonzero(count == alone)
        # Turn each triangle so that the corner alone on its side of the plane comes first.
        first = (beyond[ids] == (alone == 1)).argmax(1)
        a, b, c = (triangles[ids, (first + k) % 3] for k in range(3))
        p, q = (a + (o - a) * ((depth - a[:, 2]) / (o[:, 2] - a[:, 2]))[:, None] for o in (b, c))
        pieces = [(a, p, q)] if alone == 1 else [(p, b, c), (p, c, q)]
        kept += [np.stack(piece, 1) for piece in pieces]
        index += [ids] * len(pieces)
        chords.append(np.stack([p[:, :2], q[:, :2]], 1))
        across.append(ids)
    chords, across = np.concatenate(chords), np.concatenate(across)
    long = np.hypot(*(chords[:, 1] - chords[:, 0]).T) > 1e-6
    return np.concatenate(kept), np.concatenate(index), chords[long], across[long]


def _cut_lines(lines, depth):
    a, b = lines[:, 0], lines[:, 1]
    beyond = (a[:, 2] >= depth) | (b[:, 2] >= depth)
    a, b = a[beyond].copy(), b[beyond].copy()
    for p, q in ((a, b), (b, a)):
        near = p[:, 2] < depth
        t = ((depth - p[near, 2]) / (q[near, 2] - p[near, 2]))[:, None]
        p[near] += (q[near] - p[near]) * t
    return np.stack([a, b], 1)


def _material(area, chords, normals) -> bool:
    """Whether an area is inside the part: from there, most first faces are seen from behind."""
    (point,) = shapely.get_coordinates(shapely.point_on_surface(area))
    a, along = chords[:, 0] - point, chords[:, 1] - chords[:, 0]
    votes = 0
    for angle in range(7, 360, 40):
        ray = np.array([math.cos(math.radians(angle)), math.sin(math.radians(angle))])
        slope = cross(ray, along)
        with np.errstate(divide="ignore", invalid="ignore"):
            distance, where = cross(a, along) / slope, cross(a, ray) / slope
        hit = np.flatnonzero((distance > 0) & (where >= 0) & (where <= 1))
        if len(hit):
            votes += np.sign(normals[hit[distance[hit].argmin()]] @ ray)
    return votes > 0


# Views


class View(drafting.View):
    """A view of a build on the sheet, where the LDraw point (0, 0, 0) lies at `origin`.

    `scale` is sheet size per real size, such as 1/4, and `look` is where it is seen from:
    front, back, left, right, top, bottom, iso, iso-left, or (degrees from above, degrees
    around). Every drafting method works on it, in LDU. Points are (x, y, z), or in a straight
    view the two coordinates it shows: (x, y) from the front, (z, y) from a side, (x, z) from
    the top.
    """

    unit = LDU

    def __init__(self, plot, origin, scale=1, look="front", **options):
        super().__init__(plot, origin, scale, **options)
        angles = ldraw.VIEWS.get(look, look) if isinstance(look, str) else look
        if isinstance(angles, str) or len(angles) != 2:
            raise ConversionError(f"look must be one of {', '.join(ldraw.VIEWS)} or two angles")
        self.matrix = np.round(np.array(ldraw.view_matrix(*angles)), 12) + 0.0
        # The LDraw axis that a straight view shows across, down and away, or None.
        straight = (np.abs(self.matrix).max(1) == 1).all()
        self.axes = np.abs(self.matrix).argmax(1).tolist() if straight else None
        self._scenes = plot.__dict__.setdefault("_brick_scenes", {})
        self._drawn = None  # The scene drawn last, for numbers.
        self._filled = set()  # Parts drawn in color.

    def __call__(self, *point):
        """The sheet point of an LDraw point, given as a tuple or as separate numbers."""
        point = point[0] if len(point) == 1 else point
        if len(point) == 2:
            if self.axes is None:
                raise ConversionError("A pictorial view needs (x, y, z) points")
            across, down = point
            point = [0, 0, 0]
            point[self.axes[0]], point[self.axes[1]] = across, down
        x, y, _ = (self.matrix @ np.array(point, float)).tolist()
        return self._sheet(x, y)

    def _sheet(self, x, y):
        return (self.origin[0] + self.length(x), self.origin[1] - self.length(y))

    def _value(self, sheet_length, text, decimals):
        if self.axes is None:
            raise ConversionError("Dimension a straight view: pictorial views shorten lengths")
        decimals = decimals or 2  # LDU such as 12.5 stay exact.

        def convert(match):
            if match[1] not in UNITS:
                known = ", ".join(f"{{{unit}}}" for unit in UNITS)
                raise ConversionError(f"{match[0]} is not a unit: use {{}} for LDU, or {known}")
            value = sheet_length / self.length(UNITS[match[1]])
            return drafting._number(value, decimals)

        return super()._value(sheet_length, re.sub(r"\{(\w+)\}", convert, text), decimals)

    def linear(self, a, b, offset, *, axis=None, text="{}", **options) -> None:
        """Dimension the distance between two points, as on any drafting view. In `text`, `{}`
        is the value in LDU, and `{studs}`, `{bricks}` and `{plates}` are the value in those."""
        super().linear(a, b, offset, axis=axis, text=text, **options)
        flat = axis == "x" or (axis is None and abs(self(a)[0] - self(b)[0]) > 1e-6)
        height = self.axes[1] == 1 and not flat
        for unit in UNITS:
            if f"{{{unit}}}" in text and height == (unit == "studs"):
                kinds = (
                    ("widths and depths", "a height") if height else ("heights", "a width or depth")
                )
                self.plot._warning(f"{{{unit}}} measures {kinds[0]}, but is on {kinds[1]}")

    def _straight(self, what: str) -> None:
        if self.axes is None:
            raise ConversionError(
                f"{what} needs a view from the front, back, a side, top or bottom"
            )

    def _scene(self, parts, studs=None, **cut) -> _Scene:
        if studs is None:  # A stud is 4 LDU high, and 12 wide.
            low = self.axes is not None and self.axes[1] == 1
            studs = self.length(4 if low else 12) >= CLEAR
        key = (self.matrix.tobytes(), parts, studs, *cut.items())
        record_cache("scene", key in self._scenes)
        if key not in self._scenes:
            if len(self._scenes) >= 4:
                del self._scenes[next(iter(self._scenes))]
            self._scenes[key] = _Scene(self.matrix, parts, studs, **cut)
        self._drawn = self._scenes[key]
        return self._drawn

    def draw(self, parts, *, among=None, fill=False, studs=None) -> None:
        """Draw parts without their hidden lines: thick around them, and thin inside.

        `among` is the whole build that hides them, to draw only a group such as a layer.
        `fill` shows the parts' colors. `studs` are left out when too small to read, unless set.
        """
        parts = _some(parts)
        among = parts if among is None else tuple(dict.fromkeys((*_some(among), *parts)))
        scene = self._scene(among, studs)
        selected = set(parts)
        drawn = {i for i, part in enumerate(among) if part in selected}
        if fill:
            self._fill(scene, drawn)
            self._filled.update(parts)
        self._lines(scene, drawn, fill)

    def _fill(self, scene, drawn):
        areas = {}
        for area, triangle in scene.areas:
            if scene.owners[triangle] in drawn:
                areas.setdefault(_rgb(scene.colors[triangle]), []).append(area)
        drafting._solid(self.plot, self.thin)
        for i, (rgb, group) in enumerate(sorted(areas.items())):
            self.plot.pen(PENS + i, color=rgb, width=0.1)
            for area in _polygons(shapely.union_all(group).normalize()):
                outer, *holes = (
                    [self._sheet(*p) for p in ring[:-1].tolist()] for ring in _rings(area)
                )
                self.plot.polygon(outer, holes=holes, fill=True, outline=False)

    def _lines(self, scene, drawn, fill):
        mine = np.isin(scene.line_owners, list(drawn))
        lines, owners = scene.lines[mine], scene.line_owners[mine]
        if not len(lines):
            return
        # A line is on the outline when another part, or nothing, is seen on one side of it.
        along = lines[:, 1] - lines[:, 0]
        across = np.column_stack([-along[:, 1], along[:, 0]]) / np.hypot(*along.T)[:, None] * REACH
        middle, inside = lines.mean(1), []
        for side in (middle + across, middle - across):
            seen = nearest(side, scene.triangles)
            inside.append((seen >= 0) & np.isin(scene.owners[seen], list(drawn)))
        outline = (inside[0] != inside[1]) | scene.line_cut[mine]
        dark = np.array([fill and _light(scene.parts[i].color) < 0.075 for i in owners]) & ~outline
        for pale in (True, False):  # Lines inside dark parts are gray, to be seen.
            for thick in (False, True):
                group = lines[(dark == pale) & (outline == thick)]
                if not len(group):
                    continue
                drafting._solid(self.plot, self.thick if thick else self.thin)
                if pale:
                    width = self.plot._widths.get(self.plot._pen)
                    self.plot.pen(PENS - 1, color=(150, 150, 150), width=width)
                joined = shapely.union_all(shapely.linestrings(group), grid_size=SNAP)
                strokes = []
                for line in shapely.get_parts(shapely.line_merge(joined).normalize()):
                    line = line.simplify(0.01 / self.length(1))
                    strokes.append([self._sheet(*p) for p in line.coords])
                # In a fixed order, so that sections change only when the picture does.
                for points in sorted(strokes, key=_plotted):
                    self.plot.line(*points)

    def section(self, parts, at, *, solid=None, uncut=(), spacing=1.0, studs=None) -> None:
        """Cut the parts at an LDU coordinate, and draw the cut parts hatched and what lies
        beyond: seen from the top, `at` is a height y, and this is a floor plan.

        `solid` hatches hollow bricks whole, which is done at small scales unless set. `uncut`
        parts, such as axles, pins and pistons, stay whole, as is usual in sections.
        """
        self._straight("A section")
        parts = _some(parts)
        if solid is None:  # The walls of a brick are 4 LDU thick.
            solid = self.length(4) < 2 * CLEAR
        depth = float(self.matrix[2] @ np.eye(3)[self.axes[2]] * at) + NUDGE
        scene = self._scene(parts, studs, cut=depth, solid=solid, uncut=_all(uncut))
        if not scene.regions and not scene.open:
            raise ConversionError(f"The section at {at:g} cuts no part")
        if scene.open:
            names = ", ".join(dict.fromkeys(parts[i].number for i in scene.open))
            self.plot._warning(f"cut faces that are not closed, so check their hatching: {names}")
        self._lines(scene, set(range(len(parts))), False)
        drafting._solid(self.plot, self.thin)
        angles = {}
        for i, region in scene.regions.items():  # Parts that touch get different directions.
            near = {a for k, a in angles.items() if scene.regions[k].distance(region) < 1}
            free = [a for a in drafting.HATCH_ANGLES if a not in near]
            angles[i] = (free or drafting.HATCH_ANGLES)[0]
            rings = tuple(tuple(self._sheet(*p) for p in r.tolist()) for r in _rings(region))
            if rings:
                for line in hatch_lines(Fill(rings, Pen(), "evenodd"), spacing, angles[i]):
                    self.plot.line(*line.points)

    def stud_grid(self, parts, *, units="ldu") -> None:
        """Draw a pale grid over the parts, labeled with LDraw coordinates: a line for every
        stud, and in elevations for every brick or plate up from y = 0, as the scale allows.
        Draw it before the parts.

        With `units` "bricks" or "plates", the labels count studs across from x = 0 or z = 0,
        and bricks or plates up from the ground at y = 0.
        """
        self._straight("A stud grid")
        if units not in ("ldu", "bricks", "plates"):
            raise ConversionError('units must be "ldu", or "bricks" or "plates" with studs across')
        boxes = [_box(p) for p in _some(parts)]
        low, high = np.min([b[0] for b in boxes], 0), np.max([b[1] for b in boxes], 0)
        size = max(MIN_TEXT, 0.72 * self.size)
        self.plot.pen(PENS - 2, color=(170, 170, 170), width=0.13)
        self.plot.line_type()
        for k, other in (self.axes[:2], self.axes[1::-1]):
            level = k == 1
            if level:  # From the ground at y = 0.
                steps = (PLATE, 4), (BRICK, 2.2), (2 * BRICK, 2.2), (5 * BRICK, 2.2)
                step = next((s for s, room in steps if self.length(s) >= room), 10 * BRICK)
                start, every = 0, 3 if units == "bricks" and step == PLATE else 1
            else:  # On the edges that most parts share.
                edges = Counter(
                    round(v % STUD, 2) % STUD for b in boxes for v in (b[0][k], b[1][k])
                )
                step, start = STUD, edges.most_common(1)[0][0]
                longest, steps = "X-000 ", (1, 2, 5, 10, 20, 50, 100)
                if units != "ldu":
                    longest, steps = "-00 ", (1, 2, 4, 8, 16, 32, 64)
                wide = drafting._width(longest, size) if k == self.axes[0] else size + 0.7
                every = next(n for n in steps if self.length(n * STUD) >= wide)
            first = math.ceil((low[k] - start) / step - 1e-6)
            for n in range(first, math.floor((high[k] - start) / step + 1e-6) + 1):
                value = start + n * step
                ends = []
                for end in (low[other], high[other]):
                    point = [0.0, 0.0, 0.0]
                    point[k], point[other] = value, end
                    ends.append(self(point))
                a, b = sorted(ends)  # From the left, or from below.
                self.plot.pen(PENS - 2)
                self.plot.line(a, b)
                if n % every == 0:
                    label = f"{'XYZ'[k]}{value + 0.0:g}"
                    if units != "ldu":
                        label = f"{(-value / UNITS[units] if level else value / STUD) + 0.0:g}"
                    self.plot.pen(self.thin)
                    if k == self.axes[0]:
                        self.plot.text((a[0], a[1] - 1), label, size=size, anchor="top")
                    else:
                        self.plot.text((a[0] - 1, a[1]), label, size=size, anchor="right")
            if units != "ldu":  # Name the unit at the end of the labels.
                name = units.upper() if level else f"{'XYZ'[k]} STUDS"
                (left, bottom), (right, top) = (
                    map(f, zip(self(low), self(high))) for f in (min, max)
                )
                if k == self.axes[0]:
                    end = right + drafting._width("-00", size)
                    self.plot.text((end, bottom - 1), name, size=size, anchor="top-left")
                else:
                    self.plot.text((left - 1, top + size), name, size=size, anchor="bottom-right")

    def number(self, parts, build=None, *, y=None, x=None, balloons=False) -> None:
        """Write on each part, where it fits, its item number in the parts list of `build`, the
        whole build. Draw the parts first. Kinds of part without room anywhere, or all kinds with
        `balloons`, get a balloon each, on a rail at sheet `y` or `x`."""
        parts = _some(parts)
        build = parts if build is None else (*_some(build), *parts)
        items = {key: i + 1 for i, key in enumerate(_items(build))}
        if self._drawn is None or not set(parts) <= set(self._drawn.parts):
            raise ConversionError("Draw the parts in this view before numbering them")
        scene, shown = self._drawn, self._drawn.parts
        best = {}
        for area, triangle in scene.areas:
            i = int(scene.owners[triangle])
            if shown[i] in parts:
                room, center = _middle(area)
                # Rounded, so that of equal places, as in symmetrical parts, one always wins.
                if i not in best or (round(room), *center) > (round(best[i][0]), *best[i][1]):
                    best[i] = room, center, area, triangle >= scene.caps
        size = max(MIN_TEXT, 0.8 * self.size)
        drafting._solid(self.plot, self.thin)
        written, targets = set(), {}
        for i, (room, center, area, hatched) in sorted(best.items()):
            key = _key(shown[i])
            w = (drafting._width(str(items[key]), size) + 0.6) / self.length(2)
            h = (size + 0.6) / self.length(2)
            box = shapely.box(center[0] - w, center[1] - h, center[0] + w, center[1] + h)
            if not balloons and not hatched and area.contains(box):
                if shown[i] in self._filled and _light(shown[i].color) < 0.18:
                    self.plot.pen(PENS - 3, color="white", width=0.25)
                else:
                    self.plot.pen(self.thin)
                self.plot.text(self._sheet(*center), str(items[key]), size=size, anchor="center")
                written.add(key)
            elif key not in targets or targets[key][0] < room:
                targets[key] = room, center
        self.plot.pen(self.thin)
        rest = {items[key]: target for key, (_, target) in targets.items() if key not in written}
        if hidden := {items[_key(p)] for p in parts} - {items[_key(shown[i])] for i in best}:
            hidden = ", ".join(map(str, sorted(hidden)))
            self.plot._warning(f"not numbered, as other parts hide them: items {hidden}")
        if rest and x is None and y is None:
            missing = ", ".join(map(str, sorted(rest)))
            self.plot._warning(f"no room for the numbers of items {missing}: give a rail y= or x=")
        elif rest:
            flat = drafting.View(self.plot, self.origin, self.scale * LDU, size=self.size)
            flat.thick, flat.thin = self.thick, self.thin
            flat.balloons([(n, (p[0], -p[1])) for n, p in sorted(rest.items())], y=y, x=x)

    def pitch_circle(self, center, teeth: int) -> None:
        """A gear's pitch circle. Two gears mesh when their pitch circles touch, which is at
        1.25 LDU per tooth of both, such as 40 LDU for 8 and 24 teeth."""
        drafting._solid(self.plot, self.thin)
        self.plot.line_type("center")
        self.plot.circle(self(center), self.length(TOOTH * teeth))
        self.plot.line_type()


def _middle(area) -> tuple:
    """The room around the best place for a number in an area, and that place."""
    circle = shapely.maximum_inscribed_circle(area, 0.5)
    center = area.centroid  # Long areas have room all along, so prefer their middle.
    if area.contains(center) and area.boundary.distance(center) > 0.9 * circle.length:
        return circle.length, center.coords[0]
    return circle.length, circle.coords[0]


def _light(color) -> float:
    """The relative luminance of a color, from 0 for black to 1 for white."""
    r, g, b = ((v / 255) ** 2.2 for v in _rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def fit(plot, area: Frame, parts, look="front", *, scale=None, **options) -> View:
    """A view of the parts centered in an area of the sheet, at the largest usual scale that
    fits, or at a given `scale`, such as another view's."""
    view = View(plot, (0, 0), 1, look, **options)
    low, high = np.full(2, np.inf), np.full(2, -np.inf)
    for part in _some(parts):
        shape = _shape(part.number, True)
        at = shape.triangles.reshape(-1, 3) @ np.array(part.matrix).T + part.at
        xy = (at @ view.matrix.T)[:, :2]
        low, high = np.minimum(low, xy.min(0)), np.maximum(high, xy.max(0))
    width, height = (high - low) * LDU
    for view.scale in SCALES if scale is None else (scale,):
        if width * view.scale <= area.width + 1e-6 and height * view.scale <= area.height + 1e-6:
            x, y = (low + high) / 2
            middle = area.x + area.width / 2, area.y + area.height / 2
            view.origin = (middle[0] - view.length(x), middle[1] + view.length(y))
            return view
    raise ConversionError(
        f"The view is {width * view.scale:.1f} x {height * view.scale:.1f} mm at {view.ratio}, "
        f"which does not fit in {area.width:g} x {area.height:g} mm"
    )


def layout(plot, area: Frame, parts, looks=("front", "top"), *, gap=10, scale=None, **options):
    """Fit a row of views of the same build at a common scale."""
    parts = _some(parts)
    frames = drafting.cells(area, len(looks), 1, gap=gap)
    views = [
        fit(plot, frame, parts, look, scale=scale, **options) for frame, look in zip(frames, looks)
    ]
    common = min(view.scale for view in views)
    for frame, view in zip(frames, views):
        if view.scale != common:
            center = (frame.x + frame.width / 2, frame.y + frame.height / 2)
            view.origin = tuple(
                c + (o - c) * common / view.scale for c, o in zip(center, view.origin)
            )
            view.scale = common
    return views


# Lists and checks


def _key(part: Part) -> tuple[str, int]:
    return part.number, part.color


def _items(parts) -> Counter:
    """How many there are of each kind of part, in the order they come."""
    return Counter(map(_key, parts))


def _short(name: str) -> str:
    return name if len(name) <= NAME else name[: NAME - 3].rstrip() + "..."


def parts_list(plot, corner, parts, *, size=2.5, row=6.0, pen=drafting.THIN) -> Frame:
    """A table of the parts to buy or pick, from its top-left sheet corner. `View.number`
    writes the same item numbers."""
    rows = [
        [str(i), str(quantity), number, _short(describe(number)), _color_name(color)]
        for i, ((number, color), quantity) in enumerate(_items(_some(parts)).items(), 1)
    ]
    columns = []
    for k, heading in enumerate(("ITEM", "QTY", "PART", "DESCRIPTION", "COLOR")):
        width = max(
            drafting._width(heading, max(MIN_TEXT, 0.8 * size)),
            *(drafting._width(r[k], size) for r in rows),
        )
        columns.append((heading, math.ceil(width + 3), "right" if k < 2 else "left"))
    return drafting.table(plot, corner, columns, rows, size=size, row=row, pen=pen)


def _is_box(number: str) -> bool:
    """Whether a part is a plain brick, plate or tile, which fills its bounds."""
    name = describe(number)
    return bool(
        re.fullmatch(r"(Brick|Plate|Tile|Baseplate) \d+ x \d+( x \d+)?( with(out)? Groove)?", name)
    )


def _on_studs(part: Part) -> bool:
    """Whether a part stands upright and covers whole studs, so that its edges show where they
    are. Tiles have no studs, and jumpers have theirs elsewhere."""
    size = np.subtract(*_box(part)[::-1])[[0, 2]] / STUD
    upright = abs(part.matrix[1][1] - 1) < 1e-6
    return bool(upright and (abs(size - np.round(size)) < 0.01).all() and (size > 0.5).all())


def check(plot, parts) -> None:
    """Add warnings to the summary for mistakes with bricks: plain bricks, plates or tiles that
    overlap, or that nothing holds up to the ground (the lowest point), and parts that stand on
    others off their studs."""
    parts = _some(parts)
    names = [describe(p.number) for p in parts]
    low, high = (np.array(v) for v in zip(*map(_box, parts)))
    plain = np.array([_is_box(p.number) for p in parts])
    shared = np.minimum(high[:, None], high) - np.maximum(low[:, None], low)
    overlap = (shared > 0.5).all(2) & plain & plain[:, None]
    for i, j in np.argwhere(np.triu(overlap, 1)):
        plot._warning(f"{parts[i]} overlaps {parts[j]}")
    # A part holds those that touch its top or bottom, and any that go into it.
    beside = (shared[:, :, 0] > 0.5) & (shared[:, :, 2] > 0.5)
    touch = beside & (shared[:, :, 1] > -0.5)
    touch |= ~(plain & plain[:, None]) & (shared > -0.5).all(2)
    held = high[:, 1] > high[:, 1].max() - 0.5
    while (more := held | touch[held].any(0)).sum() > held.sum():
        held = more
    for i in np.flatnonzero(plain & ~held):
        plot._warning(f"{parts[i]} rests on nothing")
    studded = np.array([_on_studs(p) for p in parts])
    below = studded & [not re.match("Tile|.*(Cent(re|er) Stud|Jumper)", name) for name in names]
    for i in np.flatnonzero(studded):
        under = beside[i] & below & (abs(low[:, 1] - high[i, 1]) < 0.5)
        off = np.abs((low[i] - low + STUD / 2) % STUD - STUD / 2)[:, [0, 2]].max(1) > 0.5
        for j in np.flatnonzero(under & off)[:1]:
            plot._warning(f"{parts[i]} is off the studs of {parts[j]}")
