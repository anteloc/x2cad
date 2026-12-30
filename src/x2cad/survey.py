"""Measure a thing from several photos of it, and draw it from any side.

`Survey.solve` finds where each photo was taken, from points that several photos show. Then a line
that two photos show has one place in space, and so has a line in one photo that lies on a known
surface or that runs across the middle of a symmetric thing. Every part is kept as lines in space,
and the views on the sheet all project those same lines.

Positions are (x, y, z) in millimeters: x to the right, as seen from the side that is 0 degrees,
y from the middle of the thing towards that side, and z up from the ground. Needs the photo extra.
"""

import math
from dataclasses import dataclass, field, replace
from functools import partial
from pathlib import Path

from ._photo_cache import cached
from .drafting import View
from .dsl import Plot, spline_spans
from .errors import ConversionError, install_hint
from .sections import check_id

try:
    import numpy as np
    import shapely
    from PIL import ImageDraw
    from PIL.ExifTags import Base
    from scipy.interpolate import CubicSpline, RBFInterpolator, splev, splprep
    from scipy.optimize import least_squares
    from scipy.spatial.transform import Rotation
except ImportError as exc:  # pragma: no cover - exercised only without the extra
    raise ImportError(install_hint("photo")) from exc

from .photo import (
    CACHE,
    CLICK,
    INK,
    MARGIN_PX,
    MARK,
    Photo,
    _box,
    _gridded,
    _label,
    _merged,
    _once,
    _png,
    _smooth,
)

FAR = np.array([1, -1, 1])  # Mirrors a position to the far side.
LEVEL = np.radians([10, 20, 3])  # How far a camera may tilt, pan and roll from what is given.
MISS = 2.5  # Clicks that a point may be off before it is a warning.
DEPTHS = 240  # Places tried along the ray of each pixel.
SAMPLES = 48  # Points of a line that are matched with the other photos.
KNOTS = 12  # Points that shape its depth.
BENDS = 0.03, 0.006  # How far each may be off the line of its neighbors, in lengths of the line.
KINK = 4  # Millimeters that a line across the middle may move to be smooth there.
SURE = 12  # Millimeters. A line whose depth is less sure than this gets the stiffer one.
RIDGE = 1e-3  # Keeps points that few photos tie down from flying off at first.
LOST = 12  # Clicks at which a line is not the same one any more.
ALONE = 4  # The same for its mirror image, of which photos show less.
VAGUE = 50  # Millimeters. A line whose depth is less sure than this gets a warning.
EDGE, FINE = 3, 4  # Pens for lines inside the outline, and for the finest ones.
LOOKS = {
    "side": np.array([[1, 0, 0], [0, 0, 1]]),
    "right": np.array([[0, -1, 0], [0, 0, 1]]),  # From its right end.
    "left": np.array([[0, 1, 0], [0, 0, 1]]),
    "top": np.array([[1, 0, 0], [0, -1, 0]]),
}
OPTIONS = {
    "refine",
    "candidates",
    "closed",
    "exclude",
    "id",
    "include",
    "mirror",
    "on",
    "over",
    "single",
    "title",
} | set("xyz")


@dataclass(frozen=True)
class Shot:
    """Where a photo was taken from, and how."""

    turn: np.ndarray  # The directions to the right, down and ahead in the photo, as rows.
    position: np.ndarray
    focal: float  # In pixels.
    middle: np.ndarray

    def pixels(self, points) -> np.ndarray:
        seen = (np.asarray(points, float) - self.position) @ self.turn.T
        return self.middle + self.focal * seen[:, :2] / np.maximum(seen[:, 2:], 1e-6)

    def rays(self, pixels) -> np.ndarray:
        """What to go along from the camera, per millimeter ahead, to reach what pixels show."""
        pixels = np.asarray(pixels, float).reshape(-1, 2)
        return np.column_stack([(pixels - self.middle) / self.focal, np.ones(len(pixels))]) @ (
            self.turn
        )

    def ahead(self, points) -> np.ndarray:
        return (np.asarray(points, float) - self.position) @ self.turn[2]


@dataclass(frozen=True)
class Part:
    lines: list  # Of positions, one array per line.
    closed: bool = False
    mirror: bool = False  # It runs across the middle. The lines are its near half.
    single: bool = False  # The far side does not have it.
    title: str = ""
    angle: float | None = None  # Where the photos that show it were taken from, on average.
    seen: dict = field(default_factory=dict)  # How many pixels it is off in each other photo.
    sure: float | None = None  # How exact its depth is, in millimeters.
    problems: tuple[str, ...] = ()
    joined: bool = False  # It is made of other parts.


def _facing(angle: float) -> np.ndarray:
    """The axes of a level camera that stands at an angle around the thing."""
    s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
    return np.array([[c, -s, 0], [0, 0, -1], [-s, -c, 0]])


def _lens(data, size):
    """The focal lengths in pixels that the photo's data may mean, how sure they are, and how far
    the optical axis may be from the middle, as fractions of the longer side."""
    long, short = max(size), min(size)
    lens = float(data.get(Base.FocalLengthIn35mmFilm) or 0) / 35
    zoom = float(data.get(Base.DigitalZoomRatio) or 1) or 1
    if not lens:
        return (1.2 * long,) * 2, 0.5, 0.05
    whole = [int(data.get(tag) or 0) for tag in (Base.ExifImageWidth, Base.ExifImageHeight)]
    was, high = max(whole), min(whole)
    if not high:
        sure, aside = 0.25, 0.08  # It may have been cropped.
        was = long
    elif abs(long * high / (short * was) - 1) < 0.01 or was < long or high < short:
        was, sure, aside = long, 0.08, 0.01
    else:
        sure, aside = 0.08, max(was - long, high - short) / 3 / long + 0.01
    return (lens * was * zoom, lens * was), sure, aside  # Some cameras count the zoom already.


def _dense(points, closed=False, steps=12) -> np.ndarray:
    """The points of the smooth line that `Plot.spline` draws. A repeated point is a corner."""
    points = [tuple(map(float, p)) for p in points]
    spans = np.array(list(spline_spans(points, closed)))
    if not len(spans):
        raise ConversionError("A line needs at least two distinct points")
    t = np.linspace(0, 1, steps, endpoint=False)[:, None, None]
    a, b, c, d = (spans[:, i] for i in range(4))
    curve = (1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t**2 * (1 - t) * c + t**3 * d
    return np.vstack([curve.transpose(1, 0, 2).reshape(-1, len(points[0])), spans[-1:, 3]])


def circle(center, radius: float, look: str = "side") -> np.ndarray:
    """The positions of a circle that a view shows round, such as a tire, for `Survey.put`."""
    turn = np.linspace(0, 2 * np.pi, 97)
    return np.asarray(center, float) + radius * (
        np.column_stack([np.cos(turn), np.sin(turn)]) @ LOOKS[look]
    )


class Survey:
    """Photos of one thing, as {name: (file, angle)}.

    The angle is roughly where the photographer stood: 0 squarely before the side to draw, 90
    before its right end as that photo shows it, and -90 before its left end.
    """

    def __init__(self, folder, photos: dict):
        for name in photos:
            if not name.isidentifier() or name in OPTIONS:
                raise ConversionError(
                    f"A photo cannot be named {name!r}. Take a word that is no option of `line`"
                )
        self.photos = {name: Photo(Path(folder) / file) for name, (file, _) in photos.items()}
        self.angles = {name: float(angle) for name, (_, angle) in photos.items()}
        self._lenses = {
            name: _lens(photo._exif, photo.image.size) for name, photo in self.photos.items()
        }
        self.points: dict[str, np.ndarray] = {}  # The position of every point.
        self.parts: dict[str, Part] = {}
        self._shots: dict[str, Shot] = {}
        self._marks: dict[str, list] = {name: [] for name in photos}
        self._notes: list[str] = []
        self._problems: list[str] = []

    def _click(self, name: str) -> float:
        """How exact a pixel read off that photo is."""
        return CLICK * max(self.photos[name].image.size)

    def center(self, photo: str, box, *, include=(), exclude=()) -> tuple[float, float]:
        """The pixel in the middle of what the box encloses in a photo, such as a wheel's rim."""
        return self.photos[photo].center(box, include=include, exclude=exclude)

    # Cameras

    def solve(self, near: dict, *, far=None, middle=(), ground=(), origin: str, scale) -> dict:
        """Find where every photo was taken from. Return the position of every point.

        `near` are points on the near side or the middle, as {name: {photo: pixel}}, each in two
        photos or more. `far` has pixels of the same points on the far side, under the same names.
        `middle` names points that lie halfway between both sides, and `ground` points at z = 0.
        x is 0 at the `origin`. `scale` is (name, name, mm), the distance between two points.
        """
        far = far or {}
        names = list(near)
        index = {name: i for i, name in enumerate(names)}
        for name in [*far, *middle, *ground, origin, *scale[:2]]:
            if name not in index:
                raise ConversionError(f"{name!r} is not one of the near points")
        shots = list(self.photos)
        seen = [
            (shots.index(self._known(photo)), index[name], sign, *pixel)
            for side, sign in ((near, 1), (far, -1))
            for name, pixels in side.items()
            for photo, pixel in pixels.items()
        ]
        shot, point, sign, u, v = np.array(seen, float).T
        shot, point, pixel = shot.astype(int), point.astype(int), np.column_stack([u, v])
        flip = np.column_stack([np.ones(len(sign)), sign, np.ones(len(sign))])
        ground = list(ground) or [origin]
        middle = list(middle) or ([] if far else [origin])
        for name in names:
            if (point == index[name]).sum() < 2:
                raise ConversionError(f"Point {name!r} needs its pixel in a second photo")
        for k, name in enumerate(shots):
            if len(set(point[shot == k])) < 4:
                raise ConversionError(f"Photo {name!r} needs at least 4 points, better 8 or more")

        best = None
        for counted in (0, 1) if any(a != b for (a, b), _, _ in self._lenses.values()) else (0,):
            args = (
                shots, shot, point, flip, pixel, len(names), counted,
                [index[n] for n in middle], [index[n] for n in ground], index[origin],
                (index[scale[0]], index[scale[1]], scale[2]),
            )  # fmt: skip
            sizes = tuple(p.image.size for p in self.photos.values())
            found = cached(
                CACHE,
                "survey",
                (args, sizes, self.angles, self._lenses),
                partial(self._adjust, *args),
            )
            if best is None or found[0] < best[0]:
                best = found
        _, self._shots, positions, exact = best
        self.points = dict(zip(names, positions))
        off = np.zeros(len(seen))
        for i, (k, n) in enumerate(zip(shot, point)):
            place = self._shots[shots[k]].pixels(positions[n : n + 1] * flip[i])[0]
            off[i] = math.dist(place, pixel[i])
            self._marks[shots[k]].append((names[n], sign[i], tuple(pixel[i]), tuple(place)))
        self._report(shots, names, shot, point, sign, off, exact)
        return self.points

    def _known(self, photo: str) -> str:
        if photo not in self.photos:
            raise ConversionError(f"No photo is named {photo!r}. There are {list(self.photos)}")
        return photo

    def _adjust(
        self, shots, shot, point, flip, pixel, count, counted, middle, ground, origin, scale
    ):
        """Bundle adjustment. Return its cost, the shots, the positions and how exact they are."""
        many = len(shots)
        level = np.array([_facing(self.angles[name]) for name in shots])
        side = np.array([max(self.photos[name].image.size) for name in shots], float)
        center = np.array([self.photos[name].image.size for name in shots], float) / 2
        focal = np.array([self._lenses[name][0][counted] for name in shots])
        sure = np.array([self._lenses[name][1] for name in shots])
        aside = np.array([self._lenses[name][2] for name in shots])

        # First with the angles as given, which makes every condition linear: the way from the
        # camera to a point has no part across the ray. So that not everything shrinks to nothing,
        # points must spread in space as they do on the photos.
        rays = np.column_stack([(pixel - center[shot]) / focal[shot, None], np.ones(len(shot))])
        across = np.stack([np.cross(rays, [0, 1, 0]), np.cross(rays, [1, 0, 0])], 1)
        across = np.einsum("nij,njk->nik", across, level[shot])
        rows = np.zeros((2 * len(shot) + 1 + len(middle) + len(ground), 3 * (count + many)))
        spread = np.zeros(3 * (count + many))
        for i, (k, n) in enumerate(zip(shot, point)):
            rows[2 * i : 2 * i + 2, 3 * n : 3 * n + 3] = across[i] * flip[i]
            rows[2 * i : 2 * i + 2, 3 * (count + k) : 3 * (count + k) + 3] = -across[i]
            aside_px = pixel[i] - pixel[shot == k].mean(0)
            spread[3 * n : 3 * n + 3] += aside_px @ level[k][:2] * flip[i] / side[k]
        fixed = [(origin, 0), *((i, 1) for i in middle), *((i, 2) for i in ground)]
        for row, (i, axis) in zip(rows[2 * len(shot) :], fixed):
            row[3 * i + axis] = 1
        start = np.linalg.solve(rows.T @ rows + RIDGE * np.eye(rows.shape[1]), spread)
        start = start.reshape(-1, 3)
        a, b, length = scale
        apart = np.linalg.norm(start[a] - start[b])
        if apart < 1e-9:
            raise ConversionError("The two points of the scale are in the same place")
        start *= length / apart
        unit = np.abs(start).max()

        def unpack(v):
            turn, place, zoom, aim = np.split(v[: 9 * many], [3 * many, 6 * many, 7 * many])
            turn = Rotation.from_rotvec(turn.reshape(-1, 3)).as_matrix() @ level
            return (
                turn,
                place.reshape(-1, 3) * unit,
                focal * np.exp(zoom),
                center + aim.reshape(-1, 2) * side[:, None],
                v[9 * many :].reshape(-1, 3) * unit,
            )

        def misses(v):
            turn, place, zoom, aim, at = unpack(v)
            way = np.einsum("nij,nj->ni", turn[shot], at[point] * flip - place[shot])
            seen = aim[shot] + zoom[shot, None] * way[:, :2] / np.maximum(way[:, 2:], 1)
            return np.concatenate(
                [
                    ((seen - pixel) / (CLICK * side[shot, None])).ravel(),
                    (v[: 3 * many].reshape(-1, 3) / LEVEL).ravel(),
                    v[6 * many : 7 * many] / sure,
                    (v[7 * many : 9 * many].reshape(-1, 2) / aside[:, None]).ravel(),
                    [(np.linalg.norm(at[a] - at[b]) / length - 1) / 1e-4, at[origin, 0]],
                    at[middle, 1] / 5,  # Millimeters.
                    at[ground, 2] / 3,
                ]
            )

        guess = np.zeros(9 * many + 3 * count)
        guess[3 * many : 6 * many] = start[count:].ravel() / unit
        guess[9 * many :] = start[:count].ravel() / unit
        done = least_squares(misses, guess, loss="soft_l1", ftol=1e-5, max_nfev=300)
        turn, place, zoom, aim, at = unpack(done.x)
        spread = np.sqrt(np.diag(np.linalg.pinv(done.jac.T @ done.jac))[9 * many :]) * unit
        return (
            done.cost,
            {name: Shot(turn[k], place[k], zoom[k], aim[k]) for k, name in enumerate(shots)},
            at,
            spread.reshape(-1, 3).max(1),
        )

    def _report(self, shots, names, shot, point, sign, off, exact) -> None:
        for k, name in enumerate(shots):
            x, y, z = self._shots[name].position
            mine = off[shot == k]
            angle = math.degrees(math.atan2(x - np.mean([p[0] for p in self.points.values()]), y))
            self._notes.append(
                f"photo {name}: taken from {angle:.0f} degrees, {z / 1000:.1f} m high; "
                f"{len(mine)} points miss by {mine.mean():.0f} pixels, {mine.max():.0f} at most"
            )
        self._notes.append("points, in mm: x, y towards the near side, z up")
        for i, name in enumerate(names):
            x, y, z = self.points[name]
            self._notes.append(f"  {name:20} {x:6.0f} {y:6.0f} {z:6.0f}   +-{exact[i]:.0f}")
        for i in np.argsort(-off):
            photo = shots[shot[i]]
            if off[i] > MISS * self._click(photo):
                side = "far " if sign[i] < 0 else ""
                self._problems.append(
                    f"{side}point {names[point[i]]!r} is {off[i]:.0f} pixels off in {photo!r}. "
                    "Check that it is the same point in every photo"
                )

    # Parts

    def trace(
        self, id: str, *, include=None, exclude=None, mirror=False, single=False, on=None,
        title=None, x=None, y=None, z=None, refine=False, candidates=False, **boxes,
    ) -> np.ndarray:  # fmt: skip
        """Trace what a box (left, top, right, bottom) encloses, in one photo or more.

        `side=box, front=box` finds its place in space. The first photo gives the shape, so begin
        with the one that sees the part most squarely. `include` and `exclude` are {photo: pixels}
        to correct SAM. The other options are those of `line`.
        """
        lines, problems = {}, []
        for name, box in boxes.items():
            points = ((some or {}).get(name, ()) for some in (include, exclude))
            shape, cells, found = self.photos[self._known(name)]._segment(
                id, box, *points, refine=refine, candidates=candidates
            )
            problems += [f"{problem} in {name!r}" for problem in found]
            largest = max(shapely.get_parts(shape), key=lambda area: area.area)
            if shape.geom_type == "MultiPolygon" or largest.interiors:
                problems.append(
                    f"only the largest exterior in {name!r} was used. Trace separate parts and openings individually"
                )
            lines[name] = np.array(_smooth(largest.exterior.coords, min(cells)))
        return self._place(id, lines, [], True, mirror, single, on, (x, y, z), title, problems)

    def line(
        self, id: str, *, closed=False, mirror=False, single=False, on=None, title=None,
        x=None, y=None, z=None, **lines,
    ) -> np.ndarray:  # fmt: skip
        """Add a smooth line through pixels, in one photo or more. Repeat a pixel for a corner.

        `side=[(u, v), ...], front=[...]` finds its place in space. In every photo, give what you
        see of the line. The number of pixels may differ. The first photo gives the shape, so
        begin with the one that sees the line best.
        The name of a point stands for its pixel in that photo, and "far NAME" for that of the
        same point on the far side. The line then passes exactly through that point.
        `mirror`: it runs across the middle of a symmetric thing, and the pixels may go on to the
        far side. `single`: the far side does not have it.
        For a line in one photo, give the `x`, `y` or `z` that all of it has, or `on`, the ids of
        parts and points on the same surface, at least three around it.
        """
        drawn, ties = {}, []
        for name, pixels in lines.items():
            pixels = list(pixels)
            for i, pixel in enumerate(pixels):
                if isinstance(pixel, str):
                    pixels[i], place = self._mark(self._known(name), pixel)
                    if not drawn:
                        ties.append((pixels[i], place, pixel))
            drawn[self._known(name)] = _dense(pixels, closed)
        return self._place(id, drawn, ties, closed, mirror, single, on, (x, y, z), title, [])

    def _mark(self, photo: str, name: str):
        """The pixel of a point in a photo, and its position."""
        plain = name.removeprefix("far ")
        for mark, sign, pixel, _ in self._marks[photo]:
            if mark == plain and (sign < 0) == (plain != name):
                return pixel, self.points[plain] * (FAR if sign < 0 else 1)
        raise ConversionError(f"Photo {photo!r} has no point {name!r}")

    def _place(self, id, lines, ties, closed, mirror, single, on, plane, title, problems):
        self._check_new(id)
        if not lines:
            raise ConversionError(f"Give the pixels of {id!r} in at least one photo")
        first = next(iter(lines))
        shot, pixels, seen, sure = self._shots[first], lines[first], {}, None
        rays = shot.rays(pixels)
        lengths = np.linalg.norm(np.diff(pixels, axis=0), axis=1)
        along = np.r_[0, np.cumsum(lengths)] / lengths.sum()
        ties = [
            (along[np.linalg.norm(pixels - pixel, axis=1).argmin()], place, name)
            for pixel, place, name in ties
        ]
        if any(value is not None for value in plane):
            axis, value = next((i, v) for i, v in enumerate(plane) if v is not None)
            away = (value - shot.position[axis]) / rays[:, axis]
        elif on is not None:
            away = self._surface(id, first, pixels, on)
        elif len(lines) > 1:
            known = [(at, float(shot.ahead(place[None])[0])) for at, place, _ in ties]
            args = (first, lines, known, along, closed, mirror)
            inputs = (tuple(lines), args, self._shots, self.points, [self._click(n) for n in lines])
            away, seen, sure = cached(CACHE, "match", inputs, partial(self._match, *args))
            problems += [
                f"it is {off:.0f} pixels off in {name!r}. Check that both photos show the same line"
                for name, off in seen.items()
                if off > MISS * self._click(name)
            ]
            if sure > VAGUE:
                problems.append(
                    f"the photos tell its depth only to {sure:.0f} mm. Let it pass through points, "
                    "add a photo from another direction, or give x, y, z or on instead"
                )
        else:
            raise ConversionError(
                f"{id!r} is in one photo only. Add what another one shows of it, or say where it "
                "lies with x, y, z or on"
            )
        points = shot.position + away[:, None] * rays
        if ties:
            points, problem = _tied(points, along, ties)
            problems += problem
        if not (away > 0).all():
            raise ConversionError(f"{id!r} would be behind the camera of {first!r}")
        points = [_half(points, closed)] if mirror else [points]
        angle = float(np.mean([self.angles[name] for name in lines]))
        part = Part(points, closed, mirror, single, title or id, angle, seen, sure, tuple(problems))
        self.parts[id] = part
        return part.lines[0]

    def _check_new(self, id: str) -> None:
        if not self._shots:
            raise ConversionError("Call solve before you add parts")
        if check_id(id) in self.parts:
            raise ConversionError(f"Part {id!r} is already there")

    def _on(self, ids) -> np.ndarray:
        """The positions of points and parts, both halves of those that run across the middle."""
        found = []
        for id in [ids] if isinstance(ids, str) else ids:
            if id in self.points:
                found.append(self.points[id][None])
            elif id in self.parts:
                for line in self.parts[id].lines:
                    some = line[:: max(1, len(line) // 40)]
                    found += [some, some * FAR] if self.parts[id].mirror else [some]
            else:
                raise ConversionError(f"No part or point is named {id!r}")
        return np.vstack(found)

    def _surface(self, id, name, pixels, on) -> np.ndarray:
        """How far ahead pixels are, if they lie on the smooth surface through parts and points."""
        shot, side = self._shots[name], max(self.photos[name].image.size)
        known = self._on(on)
        try:
            # The inverse of the distance changes evenly over the photo of a flat thing.
            near = RBFInterpolator(
                shot.pixels(known) / side, 1000 / shot.ahead(known), smoothing=1e-4, degree=1
            )(np.asarray(pixels) / side)
        except (np.linalg.LinAlgError, ValueError) as exc:
            raise ConversionError(
                f"The surface of {id!r} needs parts or points around it, not in one line"
            ) from exc
        return 1000 / near

    def _match(self, first, lines, known, along, closed, mirror):
        """How far ahead a line is, so that the other photos show it where they do, how many
        pixels it is off in them, and how sure that is, in millimeters."""
        shot = self._shots[first]
        curve = shapely.LineString(lines[first])
        at = np.linspace(0, 1, SAMPLES)
        rays = shot.rays(shapely.get_coordinates(curve.interpolate(at, normalized=True)))
        targets = [
            (self._shots[n], flip, shapely.LineString(p), self._click(n), lost)
            for flip, lost in ((np.ones(3), LOST), (FAR, ALONE))[: 1 + mirror]
            for n, p in lines.items()
            if n != first or flip is FAR
        ]

        def off(near, beyond=1.0):
            """In clicks, per target and ray, for inverse distances in 1/m. What a photo shows
            less of counts only as much as `beyond`."""
            points = shot.position + (1000 / near)[..., None] * rays
            found = []
            for view, flip, line, click, lost in targets:
                pixels = shapely.points(view.pixels(points.reshape(-1, 3) * flip))
                miss = np.minimum(shapely.distance(line, pixels) / click, 2 * lost)
                if beyond < 1 and not closed:
                    where = shapely.line_locate_point(line, pixels)
                    miss = np.where((where <= 0) | (where >= line.length), beyond, 1) * miss
                found.append(miss)
            return np.array(found).reshape(len(targets), *near.shape), points

        # First the best of many depths for every sample, then a smooth line close to them.
        around = shot.ahead(np.vstack([[p, p * FAR] for p in self.points.values()]))
        tries = np.linspace(1000 / (1.2 * around.max()), 1000 / (0.75 * around.min()), DEPTHS)
        apart, points = off(np.repeat(tries[:, None], SAMPLES, 1))
        lost = np.array([target[-1] for target in targets])
        cost = np.minimum(apart, lost[:, None, None]).sum(0)
        if mirror:  # In the middle plane, everything is its own mirror image.
            cost += 1.5 * ALONE * np.exp(-((points[..., 1] / 60) ** 2))
        for where, away in known:
            cost[:, round(where * (SAMPLES - 1))] += np.abs(1000 / tries - away) / 10
        start = tries[_path(cost.T)]
        knots, least = np.linspace(0, 1, KNOTS), tries[0] / 2
        length = curve.length / shot.focal * 1000 / np.median(start)

        def shape(v, at=at):
            return np.maximum(
                CubicSpline(knots, np.maximum(v, least), bc_type="natural")(at), least
            )

        def misses(v, bend):
            away = 1000 / np.maximum(v, least)
            ring = [(away[0] - away[-1]) / 5] if closed else []
            tied = [(1000 / shape(v, where) - away) / 5 for where, away in known]
            return np.concatenate(
                [
                    off(shape(v), 0.4)[0].ravel(),
                    np.diff(away, 2) / max(3, bend * length),
                    ring,
                    tied,
                ]
            )

        best = np.interp(knots, at, start)
        for bend in BENDS:
            found = least_squares(
                misses, best, loss="soft_l1", ftol=1e-4, max_nfev=60, args=(bend,)
            )
            best, near = found.x, shape(found.x)
            spread = np.sqrt(np.diag(np.linalg.pinv(found.jac.T @ found.jac)))
            sure = float(np.median(spread * 1000 / np.maximum(best, least) ** 2))
            if sure < SURE:
                break
        seen = {}
        for (_, flip, _, click, _), name, miss in zip(targets, list(lines)[1:], off(near)[0]):
            # Where a photo shows less of the line, the samples beyond its end do not count.
            seen[name] = np.sort(miss)[: SAMPLES * 3 // 4].mean() * click
        return 1000 / np.interp(along, at, near), seen, sure

    def outline(self, id: str, *, over, title=None, **lines) -> np.ndarray:
        """The outline of the thing in the middle plane, from the one that a photo shows.

        A camera sees the outline of a rounded thing where its ray touches the surface, which is
        not in the middle. `over` are ids of parts across the middle, with `mirror=True`, that
        bulge as the thing does near them: the top and bottom edges of the windscreen and the front
        edge of the hood for the upper outline of a car. The nearest ones count most.
        """
        self._check_new(id)
        if len(lines) != 1:
            raise ConversionError("An outline needs one photo, taken from the side")
        name, pixels = next(iter(lines.items()))
        shot = self._shots[self._known(name)]
        pixels = _dense([self._mark(name, p)[0] if isinstance(p, str) else p for p in pixels])
        bows = []
        for part in [over] if isinstance(over, str) else over:
            if part not in self.parts or not self.parts[part].mirror:
                raise ConversionError(f"{part!r} must be a part with mirror=True")
            bow = self.parts[part].lines[0]
            bows.append(bow if abs(bow[0, 1]) < abs(bow[-1, 1]) else bow[::-1])
        ys = np.linspace(0, max(bow[-1, 1] for bow in bows), 60)
        bulge = np.array([_bulge(bow, ys) for bow in bows])
        apart = np.array([np.linalg.norm(pixels - shot.pixels(bow[:1]), axis=1) for bow in bows])
        share = 1 / np.maximum(apart, 1) ** 2
        bulge = np.einsum("bp,byk->ypk", share / share.sum(0), bulge)

        rays = shot.rays(pixels)
        away = (ys - shot.position[1])[:, None] / rays[:, 1]  # Per y and pixel.
        places = shot.position[[0, 2]] + away[..., None] * rays[:, [0, 2]] - bulge
        # The ray touches where it is farthest in. Outwards is away from the middle of the thing.
        way = _even(np.gradient(pixels, axis=0)[:, ::-1])
        inside = shot.pixels([np.mean(list(self.points.values()), axis=0) * (1, 0, 1)])[0]
        way *= np.sign((way * (pixels - inside) * (1, -1)).sum(1))[:, None]
        touch = _even((places * way).sum(-1).argmin(0)[:, None].astype(float), 25)[:, 0]
        x, z = np.array(
            [
                [np.interp(t, range(len(ys)), v) for v in p.T]
                for t, p in zip(touch, places.swapaxes(0, 1))
            ]
        ).T
        line = np.column_stack([x, np.zeros(len(x)), z])
        self.parts[id] = Part([line], single=True, title=title or id)
        return line

    def put(self, id: str, points, *, closed=False, mirror=False, single=False, title=None):
        """Add a line by its positions (x, y, z), smooth unless it has over 60 points.

        With `mirror`, give its near half, up to y = 0.
        """
        self._check_new(id)
        points = np.asarray(points, float).reshape(-1, 3)
        if len(points) <= 60:
            points = _dense(points, closed)
        elif closed and tuple(points[0]) != tuple(points[-1]):
            points = np.vstack([points, points[:1]])
        self.parts[id] = Part([points], closed, mirror, single, title or id)
        return points

    def turned(self, id: str, part: str, about, count: int, *, title=None) -> None:
        """Add copies of a part turned about a point in the side view, `count` in a full circle,
        such as the openings between the spokes of a wheel. The part itself is one of them."""
        self._check_new(id)
        source = self.parts[part]
        about = self.points[about] if isinstance(about, str) else np.asarray(about, float)
        lines = [
            about + Rotation.from_rotvec([0, 2 * np.pi * i / count, 0]).apply(line - about)
            for i in range(count)
            for line in source.lines
        ]
        self.parts[id] = replace(source, lines=lines, title=title or id, seen={}, problems=())

    def join(self, id: str, *parts: str, title=None) -> np.ndarray:
        """Close an outline out of parts that follow each other around it, such as roof, nose,
        sill and tail. Each may run either way. Where two that follow each other cross, both end
        there. Otherwise their ends are connected straight."""
        self._check_new(id)
        lines = [self.parts[part].lines[0] for part in parts]
        if len(lines) > 1:
            ends = lines[1][[0, -1]]
            gap = lambda end: np.linalg.norm((ends - end) * (1, 0, 1), axis=1).min()
            if gap(lines[0][0]) < gap(lines[0][-1]):
                lines[0] = lines[0][::-1]
        turned = [lines[0]]
        for line in lines[1:]:
            apart = np.linalg.norm((line[[0, -1]] - turned[-1][-1]) * (1, 0, 1), axis=1)
            turned.append(line if apart[0] <= apart[1] else line[::-1])
        for i in range(len(turned)):  # The last one meets the first one.
            turned[i - 1], turned[i] = _trimmed(turned[i - 1], turned[i])
        joined = np.vstack(turned)
        joined = np.vstack([joined, joined[:1]])
        self.parts[id] = Part([joined], closed=True, single=True, title=title or id, joined=True)
        return joined

    # Views

    def view(self, plot: Plot, look: str, origin, scale: float, *, width: float = 0.5):
        """A drafting View from the "side", its "right" or "left" end, or the "top".

        `origin` is where x or y = 0 and z = 0 are on the sheet. `width` is that of outlines.
        """
        if look not in LOOKS:
            raise ConversionError(f"look must be one of {list(LOOKS)}")
        if not plot._overlays:
            plot._notes += self._notes + [self._size(id) for id in self.parts]
            plot._warnings += self._problems
            plot._warnings += [
                f"{id!r}: {text}" for id, part in self.parts.items() for text in part.problems
            ]
            plot._overlays = {f"photo-{name}": partial(self._overlay, name) for name in self.photos}
        return Look(self, look, plot, origin, scale, width)

    def _size(self, id: str) -> str:
        part = self.parts[id]
        low, high = (f(np.vstack(part.lines), axis=0) for f in (np.min, np.max))
        ranges = "   ".join(f"{axis} {a:5.0f} to {b:5.0f}" for axis, a, b in zip("xyz", low, high))
        if not part.seen:
            return f"  {id:20} {ranges}"
        seen = ", ".join(f"{miss:.0f} in {name}" for name, miss in part.seen.items())
        return f"  {id:20} {ranges}   +-{part.sure:.0f}, pixels off: {seen}"

    def _overlay(self, name: str, hpgl, crop=None, *, draft=False) -> bytes:
        """All parts over a photo, where its camera would see them, to check them."""
        photo, shot = self.photos[name].image, self._shots[name]
        if crop is None:
            known = np.vstack([[p, p * FAR] for p in self.points.values()])
            left, top = shot.pixels(known).min(0)
            right, bottom = shot.pixels(known).max(0)
            crop = self.photos[name]._around(
                (left, top, right, bottom), 0.6 * max(right - left, bottom - top)
            )
        image, place = _gridded(photo, _box(crop, photo.size), draft=draft)
        lined = image.copy()
        ink = ImageDraw.Draw(lined)
        for id, part in self.parts.items():
            other_end = part.angle is not None and abs(part.angle - self.angles[name]) > 60
            if other_end or part.joined:
                continue
            for line in part.lines:
                for flip, color in ((FAR, MARK), (np.ones(3), INK)):
                    if color == MARK and not part.mirror:
                        continue
                    ink.line([place(*p) for p in shot.pixels(line * flip)], fill=color, width=2)
            low = shot.pixels(part.lines[0]).min(0)
            _label(ink, place(*low), id)
        for mark, _, pixel, seen in self._marks[name]:
            x, y = place(*pixel)
            ink.line([(x - 8, y), (x + 8, y)], fill="cyan", width=2)
            ink.line([(x, y - 8), (x, y + 8)], fill="cyan", width=2)
            x, y = place(*seen)
            ink.ellipse((x - 5, y - 5, x + 5, y + 5), outline="cyan", width=2)
            if not self.parts:
                _label(ink, (x + 8, y - 4), mark, "cyan")
        inside = MARGIN_PX, MARGIN_PX, image.width - MARGIN_PX, image.height - MARGIN_PX
        image.paste(lined.crop(inside), inside)
        return _png(image)


def _tied(points, along, ties):
    """Move a line so that it passes through its points, less and less further away from them."""
    at, places, names = zip(*sorted(ties, key=lambda tie: tie[0]))
    moves = [p - [np.interp(t, along, axis) for axis in points.T] for t, p in zip(at, places)]
    problems = [
        f"it passes {np.linalg.norm(move):.0f} mm from {name!r}. Check their pixels"
        for name, move in zip(names, moves)
        if np.linalg.norm(move) > VAGUE
    ]
    start = [] if at[0] < 0.02 else [0]
    stop = [] if at[-1] > 0.98 else [1]
    at = [*start, *at, *stop]
    moves = np.array([*[np.zeros(3)] * len(start), *moves, *[np.zeros(3)] * len(stop)])
    return points + np.column_stack([np.interp(along, at, m) for m in moves.T]), problems


def _even(values, width=9):
    """The average of each row and its neighbors."""
    width = min(width, (len(values) - 1) // 2 * 2 + 1)
    around = np.pad(values, ((width // 2, width // 2), (0, 0)), "edge")
    return np.column_stack([np.convolve(v, np.ones(width) / width, "valid") for v in around.T])


def _bulge(bow, ys):
    """How far a line across the middle lies in x and z from its middle, at each y."""
    y, off = bow[:, 1], (bow - bow[0])[:, [0, 2]]
    order = np.argsort(y)
    y, off = y[order], off[order]
    slope = (off[-1] - off[-len(off) // 5]) / max(1, y[-1] - y[-len(off) // 5])
    inside = np.column_stack([np.interp(ys, y, v) for v in off.T])
    return inside + np.maximum(ys - y[-1], 0)[:, None] * slope


def _trimmed(first, second):
    """Two lines that follow each other in the side view, cut where they cross, if they do."""
    one, two = (shapely.LineString(line[:, [0, 2]]) for line in (first, second))
    crossings = [p for p in shapely.get_parts(one.intersection(two)) if p.geom_type == "Point"]
    if not crossings:
        return first, second
    # The one that cuts off the least.
    cut = min(crossings, key=lambda p: one.length - one.project(p) + two.project(p))
    place = np.array([cut.x, 0, cut.y])
    along = [
        np.r_[0, np.cumsum(np.hypot(*np.diff(x[:, [0, 2]], axis=0).T))] for x in (first, second)
    ]
    kept, after = first[along[0] < one.project(cut)], second[along[1] > two.project(cut)]
    place[1] = first[len(kept) - 1, 1]
    return np.vstack([kept, place]), np.vstack([place, after])


def _path(cost) -> np.ndarray:
    """The cheapest try for each sample, when neighbors should not differ much."""
    reach, price = 12, 0.25
    total, came = cost[0], []
    for row in cost[1:]:
        padded = np.pad(total, reach, constant_values=np.inf)
        ways = np.stack(
            [
                padded[reach + step : reach + step + len(total)] + price * abs(step)
                for step in range(-reach, reach + 1)
            ]
        )
        pick = ways.argmin(0)
        came.append(np.arange(len(total)) + pick - reach)
        total = ways[pick, np.arange(len(total))] + row
    path = [int(total.argmin())]
    for back in reversed(came):
        path.append(int(back[path[-1]]))
    return np.array(path[::-1])


def _half(points, closed) -> np.ndarray:
    """The near half of a line across the middle, which it reaches at y = 0."""
    if closed:  # Start on the far side, so that the near half is in one piece.
        points = np.roll(points[:-1], -int(points[:-1, 1].argmin()), axis=0)
        points = np.vstack([points, points[:1]])
    elif points[0, 1] < points[-1, 1]:
        points = points[::-1]
    near = points[:, 1] > 0
    if not near.any():
        raise ConversionError("A line with mirror=True must show some of the near side")
    a, b = np.flatnonzero(near)[[0, -1]]
    half = [points[a : b + 1]]
    for inside, outside, front in ((a, a - 1, True), (b, b + 1, False)):
        if not 0 <= outside < len(points):
            if front:
                continue
            end = half[-1][-1] * (1, 0, 1)
        else:
            t = points[inside, 1] / (points[inside, 1] - points[outside, 1])
            end = points[inside] + t * (points[outside] - points[inside])
        end = np.array([end * (1, 0, 1)])
        half = [end, *half] if front else [*half, end]
    half = np.vstack(half)
    if closed or len(half) < 8:
        return half
    # Both halves are one smooth line, without a kink in the middle.
    whole = np.vstack([half, half[-2::-1] * FAR])
    whole = whole[np.r_[True, np.linalg.norm(np.diff(whole, axis=0), axis=1) > 1e-6]]
    weights = np.ones(len(whole))
    weights[[0, -1]] = 100
    knots, _ = splprep(whole.T, w=weights, s=len(whole) * KINK**2, quiet=2)
    half = np.column_stack(splev(np.linspace(0, 0.5, len(half)), knots))
    half[-1, 1] = 0
    return half


class Look(View):
    """A view of a survey. What you draw first hides what you draw later."""

    def __init__(self, survey, look, plot, origin, scale, width):
        super().__init__(plot, origin, scale)
        self.survey, self.look = survey, look
        self.pens = {"outline": (self.thick, 1), "edge": (EDGE, 0.5), "fine": (FINE, 0.35)}
        for pen, share in self.pens.values():
            plot.pen(pen, color="black", width=share * width)
        self.hidden = shapely.Polygon()
        self._drawn = shapely.MultiLineString()

    def shapes(self, id: str) -> list:
        """The lines and areas of a part in this view, in millimeters, on both sides."""
        part = self.survey.parts[id]
        both = self.look != "side" and not part.single
        found = []
        for line in part.lines:
            near, far = (line * flip @ LOOKS[self.look].T for flip in (np.ones(3), FAR))
            if part.mirror and self.look != "side":
                near, both = np.vstack([near, far[::-1]]), False
            for points in (near, far) if both else (near,):
                line = shapely.LineString(points)
                if part.closed:  # Seen edge-on, a flat part has no area.
                    areas = _polygons(shapely.make_valid(shapely.Polygon(points)))
                    line = shapely.union_all(areas or [line], grid_size=0.01)
                found.append(line)
        return found

    def draw(self, *parts, weight: str = "edge", within=None, id=None, title=None) -> None:
        """Draw parts by their ids, or Shapely geometries in the millimeters of this view.

        Closed parts and areas hide whatever you draw after them, so begin with what lies on top:
        mirror, lamps, door, and at last the outline of the body. `weight` is "outline", "edge"
        or "fine". `within` is a part or an area, to draw only what is inside of it.
        Each part becomes a section named after the view and the part.
        """
        pen = self.pens[weight][0]
        if isinstance(within, str):
            within = shapely.union_all(self.shapes(within))
        for part in parts:
            named = isinstance(part, str)
            shapes = self.shapes(part) if named else list(shapely.get_parts(part))
            if named or id:
                name = title or (self.survey.parts[part].title if named else id)
                self.plot.comment(f"{self.look}: {name}", id=id or f"{self.look}-{part}")
            self.plot.line_type()
            self.plot.pen(pen)
            areas = [s for shape in shapes for s in _polygons(shape)]
            for shape in shapes:
                self._ink(shape, within)
            self.hidden = shapely.union_all([self.hidden, *areas])

    def _ink(self, shape, within) -> None:
        near = max(4, 0.25 / self.length(1))  # Lines this close would run into each other.
        lines = shapely.boundary(shape) if _polygons(shape) else shape
        lines = shapely.difference(lines, shapely.buffer(self.hidden, -0.5))
        if within is not None:
            lines = shapely.intersection(lines, within)
        lines = shapely.MultiLineString(_merged(lines))
        if not self._drawn.is_empty and not lines.is_empty:
            lines = _once(lines, self._drawn, near)
        for line in shapely.get_parts(lines):
            if self.length(line.length) > 0.3:  # Shorter ones are left over from hiding.
                self.plot.line(*self.points(line.simplify(0.01 / self.length(1)).coords))
        self._drawn = shapely.MultiLineString(
            [part for some in (self._drawn, lines) for part in shapely.get_parts(some)]
        )


def _polygons(shape) -> list:
    return [
        part
        for some in shapely.get_parts(shape)
        for part in shapely.get_parts(some)
        if part.geom_type == "Polygon" and part.area > 1
    ]
