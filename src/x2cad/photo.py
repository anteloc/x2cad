"""Trace chosen parts of a photo as outlines, with Meta's segmentation model SAM 2.1.

You point at each part with a box in photo pixels (origin top left, Y down). The outlines are
Shapely geometries in model millimeters (Y up), which a drafting View puts on the page.
`Photo.calibrate` removes the perspective, by points whose real position is known.
The model runs on this computer, and downloads once, on the first trace. Needs the photo extra.
"""

import math
import os
from collections import OrderedDict
from dataclasses import dataclass
from functools import lru_cache, partial
from hashlib import sha256
from io import BytesIO
from itertools import pairwise
from pathlib import Path

from ._photo_cache import cached
from .errors import ConversionError, install_hint
from .metrics import record_cache

try:
    import numpy as np
    import shapely
    from contourpy import contour_generator
    from PIL import Image, ImageDraw, ImageOps
    from PIL.ExifTags import IFD, Base
    from scipy.interpolate import splev, splprep
    from shapely.ops import substring

    from .camera import CLICK, Car, solve
except ImportError as exc:  # pragma: no cover - exercised only without the extra
    raise ImportError(install_hint("photo")) from exc

from .curves import bezier_points
from .drafting import View
from .dsl import Plot, spline_spans
from .geometry import Fill
from .sections import Program, check_id

MODEL = "facebook/sam2.1-hiera-small"
REVISION = "ee5bba1d82bb8749febdf90f45e84b687142ba03"
MODEL_PX = 1024  # The side of the square image that SAM sees.
CONTEXT = 1.5  # Sides of a part's box that SAM sees. With more, its mask is too coarse.
SPECK = 0.01  # Areas and holes below this fraction of the part are noise.
UNSURE = 0.8  # SAM's own estimate of how well an outline fits, up to 1.
OVERFLOW = 0.1  # How far an outline may go past its box, in sides of the box.
CACHE = Path(os.environ.get("XDG_CACHE_HOME", "~/.cache")).expanduser() / "x2cad"
MISS = 2.5 * CLICK  # How far the camera may put a mark from its pixel, in sides of the photo.
LENS = 0.4  # How far its focal length may be from that in the photo's own data, which is better.
APART = 25  # Millimeters between the places that two parts give an edge that they share.
WOBBLE = 0.5  # How far a smooth line may be from the traced one, in cells.
CORNER = 50  # Turns sharper than this, in degrees, stay sharp when a line is made smooth.
REACH = 10  # Half cells on both sides of a point, in which it turns.

VIEW_PX = 1500  # The longer side of images for agents, who see larger ones scaled down.
MARGIN_PX = 48  # Around those images, for the labels of the grid.
INK = "#ff00d4"
MARK = "#ffe600"


@lru_cache(maxsize=1)
def _model():
    """Load SAM."""
    try:
        import torch
        from transformers import Sam2Model, Sam2Processor
        from transformers.utils import logging
    except ImportError as exc:  # pragma: no cover - exercised only without the extra
        raise ImportError(install_hint("photo")) from exc
    logging.set_verbosity_error()  # It warns that the weights can also track videos.
    logging.disable_progress_bar()  # Of loading. That of the download stays.
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if torch.backends.mps.is_available():
        device = "mps"
    processor = Sam2Processor.from_pretrained(MODEL, revision=REVISION)
    return processor, Sam2Model.from_pretrained(MODEL, revision=REVISION).to(device).eval()


# Keep at most eight recent crops (16 MiB per feature pyramid for SAM 2.1 small).
_features = OrderedDict()


def _segment(image, box, points, labels, revision, *, refine=False, candidates=False):
    """Decode a new prompt on a previously encoded crop whenever possible."""
    processor, model = _model()
    import torch

    def encode():
        inputs = processor(images=Image.fromarray(image), return_tensors="pt").to(model.device)
        return tuple(v.cpu().numpy() for v in model.get_image_embeddings(inputs.pixel_values))

    key = (CACHE, revision, sha256(image).digest())
    with torch.inference_mode():
        if key not in _features:
            arrays = cached(CACHE, "features", key, encode, budget="160M")
            _features[key] = [torch.from_numpy(a).to(model.device) for a in arrays]
            if len(_features) > 8:
                _features.popitem(last=False)
        else:
            record_cache("features", True)
            _features.move_to_end(key)
        prompts = {"input_boxes": [[box]]}

        def predict(previous=None):
            inputs = processor(
                original_sizes=[list(image.shape[:2])], return_tensors="pt", **prompts
            ).to(model.device)
            return model(
                **inputs,
                image_embeddings=_features[key],
                input_masks=previous,
                multimask_output=candidates,
            )

        previous = None
        if refine and points:
            initial = predict()
            previous = initial.pred_masks[:, :, initial.iou_scores.argmax().item()]
        if points:
            prompts |= {"input_points": [[points]], "input_labels": [[labels]]}
        found = predict(previous)
        best = found.iou_scores.argmax().item()
        return found.pred_masks[0, 0, best].float().cpu().numpy(), found.iou_scores[
            0, 0, best
        ].item()


@lru_cache(maxsize=1)
def _sam():
    """Exact hits skip loading torch and the model, even in a new process."""
    from importlib.metadata import version

    try:
        revision = (MODEL, REVISION, version("transformers"), version("torch"))
    except ImportError:
        revision = (MODEL, REVISION)

    def run(image, box, points, labels, **options):
        pixels = np.asarray(image)
        key = (sha256(pixels).digest(), box, points, labels, revision, options)
        return cached(
            CACHE,
            "masks",
            key,
            lambda: _segment(pixels, box, points, labels, revision, **options),
            budget="200M",
        )

    return run


def _areas(x, y, scores) -> list:
    """The areas where the scores are above 0, without specks and pinholes."""
    found = contour_generator(x, y, scores, fill_type="OuterOffset").filled(0, math.inf)
    areas = [
        shapely.Polygon(points[ends[0] : ends[1]], [points[a:b] for a, b in pairwise(ends[1:])])
        for points, ends in zip(*found)
    ]
    least = SPECK * max((area.area for area in areas), default=0)
    return [
        shapely.Polygon(
            area.exterior, [hole for hole in area.interiors if shapely.Polygon(hole).area >= least]
        )
        for area in areas
        if area.area >= least
    ]


def _smooth(points, cell: float):
    """A line of SAM without its wobble, which is up to a cell high. Its corners stay sharp."""
    line = shapely.LineString(points)
    count = max(4 * REACH, math.ceil(2 * line.length / cell))
    closed = line.is_closed
    p = np.array([line.interpolate(i / count, normalized=True).coords[0] for i in range(count + 1)])
    around = np.pad(p[:-1], ((REACH, REACH + 1), (0, 0)), "wrap") if closed else p
    ahead, here, behind = around[2 * REACH :], around[REACH:-REACH], around[: -2 * REACH]
    back, on = (np.arctan2(*(v.T[::-1])) for v in (here - behind, ahead - here))
    turn = np.abs(np.degrees((on - back + np.pi) % (2 * np.pi) - np.pi))
    if not closed:
        turn = np.pad(turn, REACH)
    corners = [
        i
        for i in range(count + (not closed))
        if turn[i] > CORNER
        and turn[i] == max(turn[max(0, i - REACH) : i + REACH + 1])
        and (closed or 0 < i < count)
    ]
    whole = closed and not corners
    if closed and corners:  # Start at a corner.
        p = np.vstack([p[corners[0] : -1], p[: corners[0] + 1]])
        corners = [i - corners[0] for i in corners[1:]]
    pieces = [p[a : b + 1] for a, b in pairwise([0, *corners, count])]
    smooth = [p[:1]]
    for piece in pieces:
        if len(piece) > 5:
            weights = np.ones(len(piece))
            if not whole:
                weights[[0, -1]] = 100  # Keep the ends.
            knots, _ = splprep(
                piece.T, w=weights, s=len(piece) * (WOBBLE * cell) ** 2, per=whole, quiet=2
            )
            curve = np.column_stack(splev(np.linspace(0, 1, len(piece)), knots))
            curve[-1] = curve[0] if whole else piece[-1]
            piece = curve
        smooth.append(piece[1:])
    return shapely.simplify(shapely.LineString(np.vstack(smooth)), cell / 20).coords


def _once(shape, drawn, near: float):
    """The lines of a shape, without those that run along lines already drawn."""
    lines = shapely.boundary(shape) if "Polygon" in shape.geom_type else shape
    if lines.length <= 4 * near or not shapely.dwithin(lines, drawn, near):
        return shape
    double = []
    nearby = None
    for run in _merged(shapely.intersection(lines, shapely.buffer(drawn, 2 * near))):
        if run.length <= 4 * near:
            continue
        if nearby is None:
            nearby = shapely.buffer(drawn, near)
        for start, end in _close(run, nearby, near):
            if end - start > 4 * near:  # Shorter ones only cross or end there.
                # Let the lines that stay come as close as they get.
                reach = np.linspace(0, min(6 * near, (end - start) / 2), 30)
                start, end = (
                    along[
                        shapely.distance(drawn, shapely.line_interpolate_point(run, along)).argmin()
                    ]
                    for along in (start + reach, end - reach)
                )
                double.append(substring(run, start, end))
    if not double:
        return shape
    kept = []
    for line in _merged(shapely.difference(lines, shapely.buffer(shapely.union_all(double), 0.01))):
        if line.length > 2 * near:
            ends = [shapely.shortest_line(shapely.Point(line.coords[i]), drawn) for i in (0, -1)]
            start, end = ([e.coords[1]] if 0 < e.length < near else [] for e in ends)
            kept.append(shapely.LineString([*start, *line.coords, *end]))
    return shapely.MultiLineString(kept)


def _close(run, nearby, near: float) -> list:
    """From where to where a line is near those drawn. Short gaps, where it wobbles, count too."""
    found = []
    for part in _merged(shapely.intersection(run, nearby)):
        ends = [run.project(shapely.Point(part.coords[i])) for i in (0, -1)]
        found.append((min(ends), max(ends)) if part.length < run.length - 1e-6 else (0, run.length))
    joined = []
    for start, end in sorted(found):
        if joined and start - joined[-1][1] < 4 * near:
            joined[-1] = joined[-1][0], max(end, joined[-1][1])
        else:
            joined.append((start, end))
    return joined


def _merged(lines) -> list:
    """Lines joined where they meet, without the points that an intersection leaves."""
    found = [part for part in shapely.get_parts(lines) if part.length]  # Not the points.
    return list(shapely.get_parts(shapely.line_merge(shapely.MultiLineString(found))))


@dataclass(frozen=True)
class Part:
    traced: shapely.Geometry  # In pixels.
    shape: shapely.Geometry  # The same in model millimeters.
    depth: float | str | None
    cell: float  # How exact it is, in pixels. For SAM, the longer side of its cells.
    title: str
    problems: tuple[str, ...]


def _lines(shape):
    """The points of each edge of the shape, holes included, and whether it is closed."""
    for part in shapely.get_parts(shape):
        if part.geom_type == "Polygon":
            yield from ((ring.coords[:-1], True) for ring in (part.exterior, *part.interiors))
        else:
            yield part.coords, False


def _edges(shape) -> list:
    return [[*points, points[0]] if closed else points for points, closed in _lines(shape)]


def _outline(plot: Plot, shape) -> None:
    """Draw the edges of the shape with the current pen."""
    for points, closed in _lines(shape):
        plot.polygon(points) if closed else plot.line(*points)


class Photo:
    """A photo to trace. One of its pixels is `mm_per_px` model millimeters.

    Get `mm_per_px` from one known length: 2100 / 480 if a 2100 mm door is 480 pixels high.
    For a measured drawing, call `calibrate` instead.
    """

    def __init__(self, path, mm_per_px: float = 1):
        if not math.isfinite(mm_per_px) or mm_per_px <= 0:
            raise ConversionError("mm_per_px must be a positive number")
        with Image.open(path) as image:  # Phones store photos sideways, with a note to turn them.
            self._exif = image.getexif().get_ifd(IFD.Exif)
            self._lenses = _lenses(image)
            self.image = ImageOps.exif_transpose(image).convert("RGB")
        self.mm_per_px = mm_per_px
        self._camera = None
        self._marks = {}
        self._side = self._outline = 0  # Their depth.
        self._notes: list[str] = []
        self._problems: list[str] = []
        self._parts: dict[str, Part] = {}

    def calibrate(self, marks: dict, *, ends=None, size=None) -> dict:
        """Find the camera by points of known position, so that all shapes are in real size.

        `marks` are {name: (pixel, (x, y, depth))}. Positions are millimeters on the drawing, x to
        the right and y up. The depth is how far a point lies behind the nearest side. Give None
        for an x or y that is not known.
        For a car, `ends` are its leftmost and rightmost pixel, without hooks and plates, and
        `size` is its (length, width, height). Parts then lie on the side of a usual car, which
        curves away at the ends and leans in towards the roof, unless they get another depth.
        Return the position (x, y) of every mark, and of the ends as "left" and "right", with y 0.
        """
        if self._parts:
            raise ConversionError("Calibrate the photo before you trace its parts")
        if (ends is None) != (size is None):
            raise ConversionError("Give both ends and size, or none of them")
        car = Car(*ends, *size) if ends else None

        def calibrated(lens=None):
            # The solver uses mark order when packing its arrays.
            key = (tuple(marks.items()), self.image.size, car, lens)
            return cached(
                CACHE, "calibration", key, lambda: solve(marks, self.image.size, car, lens)
            )

        solution = calibrated()
        lens = min(self._lenses, key=lambda known: self._zoom(solution, known), default=None)
        if lens and (solution.unsure or self._zoom(solution, lens) < LENS):
            solution = calibrated(lens)
        self._camera = solution.camera
        self._marks = {name: (pixel, solution.found[name]) for name, (pixel, _) in marks.items()}
        found = {name: position[:2] for name, position in solution.found.items()}
        if car:
            left, right = solution.start, solution.start + car.length
            found |= {"left": (left, 0.0), "right": (right, 0.0)}
            plan = car.seen(solution.camera, left)
            self._side = partial(car.side, plan)
            self._outline = partial(car.outline, plan)
        self._check(solution)
        return found

    @staticmethod
    def _zoom(solution, lens: float) -> float:
        """How far a focal length is from the one that the marks give, as a fraction."""
        return abs(math.log(solution.camera.focal / lens))

    def _check(self, solution) -> None:
        """Note what is known about the camera, and what is wrong with it."""
        away, side = -solution.camera.position[2] / 1000, max(self.image.size)
        worst = max(solution.off.values())
        self._notes = [f"camera {away:.1f} m away; marks miss by {worst:.0f} pixels at most"]
        self._problems += [
            f"mark {name!r} is {miss:.0f} pixels off. Check its pixel and its position"
            for name, miss in solution.off.items()
            if miss > MISS * side
        ]
        lens = solution.camera.focal
        if solution.unsure:
            self._problems.append(
                "the marks do not tell how far away the camera was, so sizes at other depths are "
                "wrong. Give the ends and the size of the car, or a mark at another depth"
            )
        elif self._lenses and lens not in self._lenses:
            self._problems.append(
                f"the marks put the camera {away:.1f} m away with a {35 * lens / side:.0f} mm lens, "
                f"but the data in the photo says {35 * self._lenses[-1] / side:.0f} mm. Check the "
                "ends, and the marks at other depths, unless the photo was cropped"
            )

    def at(self, x: float, y: float, depth: float | None = None) -> tuple[float, float]:
        """The model point of a photo pixel, to draw by hand what SAM cannot trace."""
        points = self._positions(np.column_stack([x, y]).astype(float), depth)
        return tuple(points.T if np.ndim(x) else points[0].tolist())

    def _positions(self, pixels, depth):
        """The model points of photo pixels. Without a depth, they are on the nearest side."""
        if self._camera is None:
            if depth:
                raise ConversionError("depth needs a calibrated photo. Call calibrate first")
            return (
                np.column_stack([pixels[:, 0], self.image.height - pixels[:, 1]]) * self.mm_per_px
            )
        surfaces = {None: self._side, "edge": self._outline}
        return self._camera.positions(pixels, surfaces.get(depth, depth))

    def _pixel(self, x: float, y: float, depth: float = 0) -> tuple[float, float]:
        if self._camera is None:
            return (x / self.mm_per_px, self.image.height - y / self.mm_per_px)
        return tuple(self._camera.pixels(np.array([(x, y, depth)], float))[0])

    def _around(self, box, reach: float) -> tuple[float, float, float, float]:
        """The part of the photo up to `reach` pixels from the center of the box."""
        x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        width, height = self.image.size
        return max(0, x - reach), max(0, y - reach), min(width, x + reach), min(height, y + reach)

    def _segment(self, name: str, box, include, exclude, *, refine=False, candidates=False):
        """The areas that SAM finds in a box, in pixels, the sides of its cells, and problems."""
        left, top, right, bottom = box = _box(box, self.image.size)
        side = max(right - left, bottom - top)
        x0, y0, x1, y1 = crop = self._around(box, CONTEXT * side / 2)
        points = [*include, *exclude]
        if any(not (x0 <= x <= x1 and y0 <= y <= y1) for x, y in points):
            raise ConversionError(f"The points of {name!r} must be in its box or close to it")

        def seen(x, y):
            return [(x - x0) / (x1 - x0) * MODEL_PX, (y - y0) / (y1 - y0) * MODEL_PX]

        scores, score = _sam()(
            self.image.resize((MODEL_PX, MODEL_PX), Image.Resampling.BICUBIC, box=crop),
            seen(left, top) + seen(right, bottom),
            [seen(x, y) for x, y in points],
            [1] * len(include) + [0] * len(exclude),
            **({"refine": refine, "candidates": candidates} if refine or candidates else {}),
        )
        rows, columns = scores.shape
        width, height = (x1 - x0) / columns, (y1 - y0) / rows  # Of a cell, in pixels.
        # The scores alternate from cell to cell, which makes edges ragged. Averaging the four
        # cells around each corner cancels it.
        corners = (scores[1:, 1:] + scores[1:, :-1] + scores[:-1, 1:] + scores[:-1, :-1]) / 4
        areas = _areas(
            x0 + width * np.arange(1, columns), y0 + height * np.arange(1, rows), corners
        )
        if not areas:
            raise ConversionError(
                f"SAM found nothing in the box of {name!r}. Check it on the photo"
            )
        shape = shapely.MultiPolygon(areas) if len(areas) > 1 else areas[0]
        problems = []
        if score < UNSURE:
            problems.append(f"SAM is unsure of the outline, {score:.2f} of 1,")
        a, b, c, d = shape.bounds
        past = max(left - a, top - b, c - right, d - bottom)
        if past > OVERFLOW * side:
            problems.append(f"the outline goes {past:.0f} pixels past its box")
        return shape, (width, height), problems

    def center(self, box, *, include=(), exclude=()) -> tuple[float, float]:
        """The pixel in the middle of what the box encloses, such as a wheel, for a mark."""
        shape, _, problems = self._segment("center", box, include, exclude)
        self._problems += [f"{problem} in the center of {tuple(box)}" for problem in problems]
        largest = max(shapely.get_parts(shape), key=lambda area: area.area)
        middle = shapely.Polygon(largest.exterior).centroid
        return middle.x, middle.y

    def _add(self, id: str, traced, depth, title: str | None, cell: float, problems=()):
        shape = self._placed(traced, depth)
        self._parts[id] = Part(traced, shape, depth, cell, title or id, tuple(problems))
        return shape

    def _placed(self, traced, depth):
        def positions(pixels):  # Equal pixels must stay equal to the last bit, to close rings.
            pixels, order = np.unique(pixels, axis=0, return_inverse=True)
            return self._positions(pixels, depth)[order]

        return shapely.transform(traced, positions)

    def _check_new(self, id: str) -> None:
        if check_id(id) in self._parts:
            raise ConversionError(f"Part {id!r} is already traced")

    def trace(
        self,
        id: str,
        box,
        *,
        include=(),
        exclude=(),
        depth=None,
        keep=None,
        title=None,
        refine=False,
        candidates=False,
    ):
        """Trace what the box (left, top, right, bottom) encloses, and return its shape.

        `include` and `exclude` are pixels (x, y) that are part of it, or not, to correct SAM.
        With `refine`, corrective points update the box mask. With `candidates`, pick the best of three.
        In a calibrated photo, `depth` is how far the part lies behind the nearest side, or "edge"
        for the edge of a car as seen from the side, which lies deeper than its side.
        `keep` is a box, to draw only the lines in it. Let its other sides be those of the photo.
        """
        self._check_new(id)
        shape, sides, problems = self._segment(
            id, box, include, exclude, refine=refine, candidates=candidates
        )
        cell = min(sides)
        if self._camera is None:
            shape = shapely.simplify(shape, cell / 4)  # Finer detail is noise.
        else:
            rings = [
                [_smooth(ring.coords, cell) for ring in (area.exterior, *area.interiors)]
                for area in shapely.get_parts(shape)
            ]
            areas = [shapely.Polygon(outer, holes) for outer, *holes in rings]
            shape = shapely.MultiPolygon(areas) if len(areas) > 1 else areas[0]
        if keep is not None:
            kept = shapely.intersection(shape.boundary, shapely.box(*_box(keep, self.image.size)))
            shape = shapely.line_merge(kept) if kept.geom_type == "MultiLineString" else kept
            if shape.is_empty:
                raise ConversionError(f"No line of {id!r} is in the box to keep")
        return self._add(id, shape, depth, title, max(sides), problems)

    def outline(self, id: str, box, **options):
        """Trace a whole car, or a part at its edge. Options are those of `trace`."""
        return self.trace(id, box, depth="edge", **options)

    def line(self, id: str, pixels, *, depth=None, closed: bool = False, title=None):
        """Add a line through pixels that you read off the grid, for what SAM cannot trace.

        It is smooth. Repeat a pixel for a corner. Return its shape.
        """
        self._check_new(id)
        points = [tuple(map(float, pixel)) for pixel in pixels]
        spans = list(spline_spans(points, closed))
        if not spans:
            raise ConversionError(f"The line {id!r} needs at least two distinct pixels")
        curve = [spans[0][0]]
        for span in spans:
            curve += bezier_points(span, 0.2)
        shape = shapely.Polygon(curve) if closed else shapely.LineString(curve)
        return self._add(id, shape, depth, title, CLICK * max(self.image.size))

    def _bounds(self):
        if not self._parts:
            raise ConversionError("Trace a part of the photo first")
        return shapely.total_bounds([part.shape for part in self._parts.values()])

    def fit(self, plot: Plot, scale: float | None = None, margin: float = 15) -> View:
        """A view with the traced parts in the middle of the page, as large as fits.

        Or give a `scale`, such as 1 / 20, if `mm_per_px` makes the parts real size.
        """
        x0, y0, x1, y1 = map(float, self._bounds())
        width, height = plot.page
        if scale is None:
            if not 0 <= margin < min(width, height) / 2:
                raise ConversionError("Margin must leave room for the drawing")
            spans = [(width, x1 - x0), (height, y1 - y0)]
            if not any(span > 0 for _, span in spans):
                raise ConversionError("Cannot fit a part with no length")
            scale = min((side - 2 * margin) / span for side, span in spans if span > 0)
        middle = (width - scale * (x0 + x1)) / 2, (height - scale * (y0 + y1)) / 2
        return View(plot, middle, scale)

    def draw(self, view: View) -> None:
        """Draw each part's outline with the current pen, as a section with the part's id.

        In a calibrated photo, an edge that parts share is drawn once, as the finest part has it.
        """
        self._bounds()
        plot = view.plot
        shapes = {id: part.shape for id, part in self._parts.items()}
        if self._camera:
            drawn, least = [], 2 * CLICK * max(self.image.size)
            for id, part in sorted(self._parts.items(), key=lambda item: item[1].cell):
                once = part.traced
                for name, other, lines in drawn:
                    left = _once(once, lines, max(part.cell + other.cell, least))
                    if {part.depth, other.depth} == {None, "edge"} and left is not once:
                        gap = self._gap(once, left)
                        if gap > APART:
                            plot._warnings.append(
                                f"{id!r} and {name!r} share an edge on the photo, but on the "
                                f'drawing it lies {gap:.0f} mm apart. Give both depth="edge"'
                            )
                    once = left
                drawn.append((id, part, shapely.MultiLineString(_edges(once))))
                shapes[id] = self._placed(once, part.depth)
        for problem in self._problems:
            plot._warnings.append(problem)
        plot._notes += self._notes
        for id, part in self._parts.items():
            plot.comment(part.title, id=id)
            for problem in part.problems:
                plot._warning(problem)
            _outline(plot, shapely.transform(shapes[id], lambda p: np.column_stack(view(*p.T))))
            if self._camera:
                x0, y0, x1, y1 = part.shape.bounds
                plot._notes.append(
                    f"  {id:20} x {x0:6.0f} to {x1:5.0f}   y {y0:5.0f} to {y1:5.0f}   "
                    f"{x1 - x0:.0f} x {y1 - y0:.0f} mm"
                )
        plot._overlays["photo"] = partial(self._overlay, view)

    def _gap(self, before, after) -> float:
        """How far the lines that are gone are from the side of a car to its edge, in millimeters."""
        gone = shapely.difference(
            shapely.MultiLineString(_edges(before)), shapely.buffer(after, 0.1)
        )
        pixels = shapely.get_coordinates(shapely.segmentize(gone, 10))
        off = self._positions(pixels, None) - self._positions(pixels, "edge")
        return np.linalg.norm(off, axis=1).max(initial=0)

    def _overlay(self, view: View, hpgl: bytes | Program, crop=None, *, draft=False) -> bytes:
        """The plotted lines and the ids of the parts over the photo, to check them."""
        if crop is None:
            box = shapely.total_bounds([part.traced for part in self._parts.values()])
            crop = self._around(box, 0.6 * max(box[2] - box[0], box[3] - box[1]))
        image, place = _gridded(self.image, _box(crop, self.image.size), draft=draft)
        lined = image.copy()
        ink = ImageDraw.Draw(lined)

        def on_image(x, y):  # From a sheet point.
            return place(
                *self._pixel(*((v - o) / view.length(1) for v, o in zip((x, y), view.origin)))
            )

        program = hpgl if isinstance(hpgl, Program) else Program.read(hpgl)
        for id, item in program.drawn():
            if self._camera and id in self._parts:
                continue  # Its depth is not that of the sheet.
            for points in item.contours if isinstance(item, Fill) else [item.points]:
                ink.line([on_image(*p) for p in points], fill=INK, width=2)
        for id, part in self._parts.items():
            if self._camera:
                for points in _edges(part.traced):
                    ink.line([place(*p) for p in points], fill=INK, width=2)
            left, top, _, _ = part.traced.bounds
            _label(ink, place(left, top), id)
        for name, (pixel, position) in self._marks.items():
            x, y = place(*pixel)
            ink.line([(x - 8, y), (x + 8, y)], fill=MARK, width=2)
            ink.line([(x, y - 8), (x, y + 8)], fill=MARK, width=2)
            x, y = place(*self._pixel(*position))
            ink.ellipse((x - 5, y - 5, x + 5, y + 5), outline=MARK, width=2)
            _label(ink, (x + 8, y - 4), name, MARK)
        # Keep the lines that leave the crop out of the margin with the labels.
        inside = MARGIN_PX, MARGIN_PX, image.width - MARGIN_PX, image.height - MARGIN_PX
        image.paste(lined.crop(inside), inside)
        return _png(image)


def _label(ink, at, text: str, color="white") -> None:
    ink.text(at, text, anchor="lb", fill=color, stroke_width=2, stroke_fill="black", font_size=15)


def _lenses(image) -> list[float]:
    """The focal lengths that a photo's own data may mean, in pixels: without and with its zoom."""
    data = image.getexif().get_ifd(IFD.Exif)
    lens = float(data.get(Base.FocalLengthIn35mmFilm) or 0) * max(image.size) / 35
    zoom = float(data.get(Base.DigitalZoomRatio) or 1) or 1  # Some cameras count it already.
    return [lens, lens * zoom] if lens else []


def _box(box, size) -> tuple[float, float, float, float]:
    box = tuple(box)
    if (
        len(box) != 4
        or not (0 <= box[0] < box[2] <= size[0])
        or not (0 <= box[1] < box[3] <= size[1])
    ):
        raise ConversionError(
            f"A box is (left, top, right, bottom) in pixels of the {size[0]} x {size[1]} photo, "
            f"got {box}"
        )
    return box


def _png(image) -> bytes:
    output = BytesIO()
    image.save(output, "PNG", compress_level=1)
    return output.getvalue()


def _gridded(photo, box, *, draft=False):
    """The part of the photo in the box, enlarged under a grid labeled in photo pixels.

    Also return the function that places a photo pixel on that image.
    """
    x0, y0, x1, y1 = box
    zoom = ((900 if draft else VIEW_PX) - 2 * MARGIN_PX) / max(x1 - x0, y1 - y0)
    size = max(1, round((x1 - x0) * zoom)), max(1, round((y1 - y0) * zoom))
    shown = photo.resize(size, Image.Resampling.BICUBIC, box=box)
    draw = ImageDraw.Draw(shown, "RGBA")
    image = Image.new("RGB", tuple(side + 2 * MARGIN_PX for side in size), "white")
    labels = ImageDraw.Draw(image)

    def place(x, y):
        return MARGIN_PX + (x - x0) * zoom, MARGIN_PX + (y - y0) * zoom

    step = 10 ** math.floor(math.log10(60 / zoom))  # Lines at least 60 pixels apart.
    step = max(1, next(step * n for n in (1, 2, 5, 10) if step * n * zoom >= 60))
    for v in range(math.ceil(x0 / step), math.floor(x1 / step) + 1):
        x, _ = place(v * step, y0)
        draw.line([(x - MARGIN_PX, 0), (x - MARGIN_PX, size[1])], fill=(255, 255, 255, 110))
        for y, anchor in ((MARGIN_PX - 6, "mb"), (MARGIN_PX + size[1] + 6, "mt")):
            labels.text((x, y), f"{v * step:g}", anchor=anchor, fill="black", font_size=14)
    for v in range(math.ceil(y0 / step), math.floor(y1 / step) + 1):
        _, y = place(x0, v * step)
        draw.line([(0, y - MARGIN_PX), (size[0], y - MARGIN_PX)], fill=(255, 255, 255, 110))
        for x, anchor in ((MARGIN_PX - 6, "rm"), (MARGIN_PX + size[0] + 6, "lm")):
            labels.text((x, y), f"{v * step:g}", anchor=anchor, fill="black", font_size=14)
    image.paste(shown, (MARGIN_PX, MARGIN_PX))
    return image, place


def grid(path, crop=None) -> bytes:
    """The photo as a PNG image, or the `crop` box of it, under a grid labeled in pixels."""
    photo = Photo(path).image
    return _png(_gridded(photo, _box(crop or (0, 0, *photo.size), photo.size))[0])
