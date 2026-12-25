"""Find where a photo was taken from, by points of it whose real position is known.

Positions are (x, y, depth) in model millimeters: x to the right and y up, as on the drawing,
and depth away from the camera. Pixels have their origin at the top left, with Y down.
"""

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from .errors import ConversionError

FLIP = (1, -1, 1)  # Pixels count down, and y counts up.
CLICK = 1 / 1000  # How exact a mark is, in sides of the photo.
UNSURE = 0.3  # Of the distance of the camera, as a fraction of it.

# The shape of a usual car. How far its side lies behind the nearest point of it, in halves of the
# width: at a distance from its ends, also in halves of the width, and at a share of its height.
CORNER = np.array(
    [(0, 1), (0.03, 0.67), (0.09, 0.51), (0.16, 0.38), (0.26, 0.26)]
    + [(0.35, 0.15), (0.46, 0.08), (0.59, 0.03), (0.75, 0)]
)
LEAN = np.array(
    [(0.52, 0), (0.57, 0.01), (0.64, 0.07), (0.7, 0.21), (0.75, 0.24)]
    + [(0.88, 0.35), (0.95, 0.46), (0.99, 0.68), (1, 1)]
)
# The same for its outline: that of its underside, then of its fenders, then of its middle.
RISE = np.array([(0.3, 0), (0.45, 0.22), (0.66, 0.22), (0.76, 1)])


@dataclass(frozen=True)
class Car:
    left: tuple[float, float]  # Its outermost pixels.
    right: tuple[float, float]
    length: float
    width: float
    height: float

    def plan(self, start: float) -> np.ndarray:
        """The x and the depth of points along the side, if its left end is at the start."""
        along, depth = CORNER.T * self.width / 2
        stop = start + self.length
        return np.array([[*(start + along), *(stop - along[::-1])], [*depth, *depth[::-1]]])

    def side(self, plan, x, y):
        """The depth of what is on the side."""
        ahead = 1 - np.interp(x, *plan) / (self.width / 2)
        return self.width / 2 * (1 - ahead * (1 - np.interp(y / self.height, *LEAN.T)))

    def outline(self, plan, x, y):
        """The depth of the edge of the car, as seen from the side."""
        return np.maximum(np.interp(x, *plan), self.width / 2 * np.interp(y / self.height, *RISE.T))

    def seen(self, camera: "Camera", start: float) -> np.ndarray:
        """The plan, without what the camera does not see of the ends, so that they are in place."""
        x, depth = self.plan(start)
        half = len(x) // 2
        for pixel, end in ((self.left, 0), (self.right, -1)):
            near, far = camera.positions(np.array([pixel, pixel], float), np.array([0, 1000]))[:, 0]
            ray = 1000 * (x - near) / (far - near)  # Its depth, where it passes each x.
            # It only grazes the corner on its way to the end.
            clear = np.minimum(np.maximum(depth, ray + 5), ray[end])
            part = slice(half) if end == 0 else slice(half, None)
            depth[part] = clear[part]
        return np.array([x, depth])


@dataclass(frozen=True)
class Camera:
    """A camera without lens distortion, whose optical axis is in the middle of the photo."""

    position: np.ndarray
    turn: np.ndarray  # As a rotation vector.
    focal: float  # In pixels.
    middle: np.ndarray
    behind: float = 0  # The largest depth of a surface.

    def pixels(self, points) -> np.ndarray:
        """Where the photo shows points (x, y, depth)."""
        seen = Rotation.from_rotvec(self.turn).apply((points - self.position) * FLIP)
        return self.middle + self.focal * seen[:, :2] / seen[:, 2:]

    def positions(self, pixels, depth) -> np.ndarray:
        """The points (x, y) that the pixels show, at a depth or on a surface depth(x, y)."""
        rays = np.column_stack([(pixels - self.middle) / self.focal, np.ones(len(pixels))])
        rays = Rotation.from_rotvec(self.turn).inv().apply(rays) * FLIP
        rays = rays[:, :2] / rays[:, 2:]
        if callable(depth):
            # Follow each ray to where it goes behind the surface, or to where it is closest to it.
            steps = np.linspace(0, self.behind, 500)[:, None]
            x, y = (self.position[i] + (steps - self.position[2]) * rays[:, i] for i in (0, 1))
            behind = steps - depth(x, y)
            first = np.where((behind >= 0).any(0), (behind >= 0).argmax(0), behind.argmax(0))
            depth = steps[first, 0]
        return self.position[:2] + np.reshape(depth - self.position[2], (-1, 1)) * rays


@dataclass(frozen=True)
class Solution:
    camera: Camera
    found: dict[str, tuple[float, float, float]]  # The position of every mark.
    off: dict[str, float]  # How many pixels each mark is from where the camera sees it.
    start: float  # The x of the left end of the car.
    unsure: bool  # The marks do not tell how far away the camera was.


def solve(marks: dict, size, car: Car | None = None, lens: float | None = None) -> Solution:
    """`marks` are {name: (pixel, (x, y, depth))}, with None for an x or y that is not known."""
    names = list(marks)
    pixels = np.array([marks[name][0] for name in names], float).reshape(-1, 2)
    known = np.array([marks[name][1] for name in names], float).reshape(-1, 3)  # None is NaN.
    if np.isnan(known[:, 2]).any() or np.isnan(pixels).any():
        raise ConversionError("Each mark needs its pixel and its depth. Only x or y may be None")
    free = np.isnan(known)
    missing = 7 + free.sum() - 2 * len(names) - (1 if car else 0)
    if missing > 0:
        raise ConversionError(
            f"The marks are too few to find the camera. Numbers still missing: {missing}. "
            "Each mark gives 2, and each None takes 1 away. The ends of a car together give 1"
        )

    side, middle = max(size), np.array(size) / 2
    scale = _first_scale(names, pixels, known, car)
    unit = scale * side
    away = (pixels - middle) * scale * FLIP[:2]
    offset = known[:, :2] - away
    first = np.array([np.nanmean(v) if not np.isnan(v).all() else 0 for v in offset.T])
    focal = 1.2 * side  # As phones have.
    reach = car.width / 2 if car else 0

    def unpack(v):
        found = known.copy()
        found[free] = v[8:] * unit
        camera = Camera(v[3:6] * unit, v[:3], lens or focal * math.exp(v[6]), middle, reach)
        return camera, found, v[7] * unit

    def misses(v):
        camera, found, start = unpack(v)
        off = (camera.pixels(found) - pixels) / (CLICK * side)
        touch = v[7:8]  # Nothing depends on the start if there is no car.
        if car:
            # The rays through the outermost pixels touch the plan, and leave it on one side.
            x, depth = car.plan(start)
            left, right = (
                camera.positions(np.tile(pixel, (len(x), 1)), depth)[:, 0] - x
                for pixel in (car.left, car.right)
            )
            half = len(x) // 2
            touch = np.array([left[:half].max(), right[half:].min()]) / (CLICK * unit)
        return np.concatenate([off.ravel(), touch, v[:3], v[6:7]])  # The last ones barely count.

    begin = first[0] + (car.left[0] - middle[0]) * scale if car else 0
    guess = [
        0,
        0,
        0,
        *first / unit,
        -focal / side,
        0,
        begin / unit,
        *(first + away)[free[:, :2]] / unit,
    ]
    # A mark in the wrong place should stand out, not bend the camera to fit it.
    best = least_squares(misses, guess, loss="soft_l1")
    camera, found, start = unpack(best.x)
    off = np.linalg.norm(camera.pixels(found) - pixels, axis=1)
    return Solution(
        camera,
        {name: tuple(map(float, position)) for name, position in zip(names, found)},
        dict(zip(names, map(float, off))),
        float(start),
        math.sqrt(np.linalg.pinv(best.jac.T @ best.jac)[6, 6]) > UNSURE and not lens,
    )


def _first_scale(names, pixels, known, car: Car | None) -> float:
    """Millimeters per pixel before perspective, from the two marks farthest apart, or the car."""
    apart, mm = 0, 0
    for axis in (0, 1):
        order = [i for i in np.argsort(known[:, axis]) if not np.isnan(known[i, axis])]
        span = np.ptp(known[order, axis]) if order else 0
        if span:
            low, high = order[0], order[-1]
            found = (pixels[high, axis] - pixels[low, axis]) * FLIP[axis]
            if found <= 0:
                raise ConversionError(
                    f"x must grow to the right and y up, but {names[low]!r} is not "
                    f"{('left of', 'below')[axis]} {names[high]!r} on the photo"
                )
            if found > apart:
                apart, mm = found, span
    if car:
        if car.right[0] <= car.left[0]:
            raise ConversionError("The left end must be left of the right end on the photo")
        return car.length / (car.right[0] - car.left[0])
    if not apart:
        raise ConversionError("Two marks need different known positions")
    return mm / apart
