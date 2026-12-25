"""Trace chosen parts of a photo as outlines, with Meta's segmentation model SAM 2.1.

You point at each part with a box in photo pixels (origin top left, Y down). The outlines are
Shapely geometries in model millimeters (Y up), which a drafting View puts on the page.
The model runs on this computer, and downloads once, on the first trace. Needs the photo extra.
"""

import math
from dataclasses import dataclass
from functools import lru_cache, partial
from io import BytesIO
from itertools import pairwise

from .errors import ConversionError, install_hint

try:
    import numpy as np
    import shapely
    from contourpy import contour_generator
    from PIL import Image, ImageDraw, ImageOps
except ImportError as exc:  # pragma: no cover - exercised only without the extra
    raise ImportError(install_hint("photo")) from exc

from .drafting import View
from .dsl import Plot
from .geometry import Fill
from .hpgl import read_hpgl
from .sections import check_id

MODEL = "facebook/sam2.1-hiera-small"
REVISION = "ee5bba1d82bb8749febdf90f45e84b687142ba03"
MODEL_PX = 1024  # The side of the square image that SAM sees.
CONTEXT = 1.5  # Sides of a part's box that SAM sees. With more, its mask is too coarse.
SPECK = 0.01  # Areas and holes below this fraction of the part are noise.
UNSURE = 0.8  # SAM's own estimate of how well an outline fits, up to 1.
OVERFLOW = 0.1  # How far an outline may go past its box, in sides of the box.

VIEW_PX = 1500  # The longer side of images for agents, who see larger ones scaled down.
MARGIN_PX = 48  # Around those images, for the labels of the grid.
INK = "#ff00d4"


@lru_cache(maxsize=1)
def _sam():
    """Load SAM. Return a function that scores each cell of an image, above 0 in the part."""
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
    model = Sam2Model.from_pretrained(MODEL, revision=REVISION).to(device).eval()

    def segment(image, box, points, labels):
        prompts = {"input_boxes": [[box]]}
        if points:
            prompts |= {"input_points": [[points]], "input_labels": [[labels]]}
        inputs = processor(images=image, return_tensors="pt", **prompts).to(device)
        with torch.inference_mode():
            found = model(**inputs, multimask_output=False)
        return found.pred_masks[0, 0, 0].float().cpu().numpy(), found.iou_scores.item()

    return segment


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


@dataclass(frozen=True)
class Part:
    shape: shapely.Geometry
    title: str
    problems: tuple[str, ...]


def _outline(plot: Plot, shape) -> None:
    """Draw the edges of the shape, holes included, with the current pen."""
    for area in shapely.get_parts(shape):
        for ring in (area.exterior, *area.interiors):
            plot.polygon(ring.coords[:-1])


class Photo:
    """A photo to trace. One of its pixels is `mm_per_px` model millimeters.

    Get `mm_per_px` from one known length: 2100 / 480 if a 2100 mm door is 480 pixels high.
    """

    def __init__(self, path, mm_per_px: float = 1):
        if not math.isfinite(mm_per_px) or mm_per_px <= 0:
            raise ConversionError("mm_per_px must be a positive number")
        with Image.open(path) as image:  # Phones store photos sideways, with a note to turn them.
            self.image = ImageOps.exif_transpose(image).convert("RGB")
        self.mm_per_px = mm_per_px
        self._parts: dict[str, Part] = {}

    def at(self, x: float, y: float) -> tuple[float, float]:
        """The model point of a photo pixel, to draw by hand what SAM cannot trace."""
        return (x * self.mm_per_px, (self.image.height - y) * self.mm_per_px)

    def _pixel(self, x: float, y: float) -> tuple[float, float]:
        return (x / self.mm_per_px, self.image.height - y / self.mm_per_px)

    def _around(self, box, reach: float) -> tuple[float, float, float, float]:
        """The part of the photo up to `reach` pixels from the center of the box."""
        x, y = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        width, height = self.image.size
        return max(0, x - reach), max(0, y - reach), min(width, x + reach), min(height, y + reach)

    def trace(self, id: str, box, *, include=(), exclude=(), title: str | None = None):
        """Trace what the box (left, top, right, bottom) encloses, and return its shape.

        `include` and `exclude` are pixels (x, y) that are part of it, or not, to correct SAM.
        """
        if check_id(id) in self._parts:
            raise ConversionError(f"Part {id!r} is already traced")
        left, top, right, bottom = box = _box(box, self.image.size)
        side = max(right - left, bottom - top)
        x0, y0, x1, y1 = crop = self._around(box, CONTEXT * side / 2)
        points = [*include, *exclude]
        if any(not (x0 <= x <= x1 and y0 <= y <= y1) for x, y in points):
            raise ConversionError(f"The points of {id!r} must be in its box or close to it")

        def seen(x, y):
            return [(x - x0) / (x1 - x0) * MODEL_PX, (y - y0) / (y1 - y0) * MODEL_PX]

        scores, score = _sam()(
            self.image.resize((MODEL_PX, MODEL_PX), Image.Resampling.BICUBIC, box=crop),
            seen(left, top) + seen(right, bottom),
            [seen(x, y) for x, y in points],
            [1] * len(include) + [0] * len(exclude),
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
            raise ConversionError(f"SAM found nothing in the box of {id!r}. Check it on the photo")
        # Finer detail than a quarter of a cell is noise.
        shape = shapely.simplify(
            shapely.MultiPolygon(areas) if len(areas) > 1 else areas[0], min(width, height) / 4
        )
        problems = []
        if score < UNSURE:
            problems.append(f"SAM is unsure of the outline, {score:.2f} of 1,")
        a, b, c, d = shape.bounds
        past = max(left - a, top - b, c - right, d - bottom)
        if past > OVERFLOW * side:
            problems.append(f"the outline goes {past:.0f} pixels past its box")
        shape = shapely.transform(shape, lambda p: np.column_stack(self.at(p[:, 0], p[:, 1])))
        self._parts[id] = Part(shape, title or id, tuple(problems))
        return shape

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
            scale = min((width - 2 * margin) / (x1 - x0), (height - 2 * margin) / (y1 - y0))
        middle = (width - scale * (x0 + x1)) / 2, (height - scale * (y0 + y1)) / 2
        return View(plot, middle, scale)

    def draw(self, view: View) -> None:
        """Draw each part's outline with the current pen, as a section with the part's id."""
        self._bounds()
        plot = view.plot
        for id, part in self._parts.items():
            plot.comment(part.title, id=id)
            for problem in part.problems:
                plot._warning(problem)
            _outline(plot, shapely.transform(part.shape, lambda p: np.column_stack(view(*p.T))))
        plot._overlay = partial(self._overlay, view)

    def _overlay(self, view: View, hpgl: bytes, crop=None) -> bytes:
        """The plotted lines and the ids of the parts over the photo, to check them."""
        if crop is None:
            x0, y0, x1, y1 = self._bounds()
            box = (*self._pixel(x0, y1), *self._pixel(x1, y0))
            crop = self._around(box, 0.6 * max(box[2] - box[0], box[3] - box[1]))
        image, place = _gridded(self.image, _box(crop, self.image.size))
        lined = image.copy()
        ink = ImageDraw.Draw(lined)

        def on_image(x, y):  # From a sheet point.
            return place(
                *self._pixel(*((v - o) / view.length(1) for v, o in zip((x, y), view.origin)))
            )

        for item in read_hpgl(hpgl).items:
            for points in item.contours if isinstance(item, Fill) else [item.points]:
                ink.line([on_image(*p) for p in points], fill=INK, width=2)
        for id, part in self._parts.items():
            left, _, _, top = part.shape.bounds
            at = place(*self._pixel(left, top))
            ink.text(
                at, id, anchor="lb", fill="white", stroke_width=2, stroke_fill="black", font_size=15
            )
        # Keep the lines that leave the crop out of the margin with the labels.
        inside = MARGIN_PX, MARGIN_PX, image.width - MARGIN_PX, image.height - MARGIN_PX
        image.paste(lined.crop(inside), inside)
        return _png(image)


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
    image.save(output, "PNG")
    return output.getvalue()


def _gridded(photo, box):
    """The part of the photo in the box, enlarged under a grid labeled in photo pixels.

    Also return the function that places a photo pixel on that image.
    """
    x0, y0, x1, y1 = box
    zoom = (VIEW_PX - 2 * MARGIN_PX) / max(x1 - x0, y1 - y0)
    size = max(1, round((x1 - x0) * zoom)), max(1, round((y1 - y0) * zoom))
    lines = Image.new("RGBA", size)
    draw = ImageDraw.Draw(lines)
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
    shown = photo.resize(size, Image.Resampling.BICUBIC, box=box).convert("RGBA")
    image.paste(Image.alpha_composite(shown, lines).convert("RGB"), (MARGIN_PX, MARGIN_PX))
    return image, place


def grid(path, crop=None) -> bytes:
    """The photo as a PNG image, or the `crop` box of it, under a grid labeled in pixels."""
    photo = Photo(path).image
    return _png(_gridded(photo, _box(crop or (0, 0, *photo.size), photo.size))[0])
