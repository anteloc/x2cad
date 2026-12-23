"""What a viewer sees of triangles and edges: hidden-line removal for the bricks module.

It follows the rules of ldraw2svg (see _vendor), computed with numpy. Coordinates are view
space, in LDU: x to the right, y down and z away from the viewer.
"""

import math

import numpy as np

DEPTH = 0.2  # An edge this close behind a face lies on it, as parts are made of flat facets.
GROW = 0.01  # Triangles grow this much, so that neighbors close without gaps.
CELL = 20.0  # Edges and points are handled in square cells of this size.
BLOCK = 2_000_000  # Pairs compared at once, to bound memory.
LARGEST = 100  # Faces tried first in a cell, as large faces hide most of the hidden edges.


def cross(u, v):
    """The z of the cross product of 2D vectors in the last axis."""
    return u[..., 0] * v[..., 1] - u[..., 1] * v[..., 0]


class Faces:
    """Triangles prepared as occluders: those seen edge-on are dropped, keeping `index`."""

    def __init__(self, triangles):
        area = cross(
            triangles[:, 1, :2] - triangles[:, 0, :2], triangles[:, 2, :2] - triangles[:, 0, :2]
        )
        normal = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
        flat = np.abs(normal[:, 2]) > 1e-9 * np.linalg.norm(normal, axis=1)
        self.index = np.flatnonzero((np.abs(area) > 1e-9) & flat)
        corners, normal = triangles[self.index], normal[self.index]
        clockwise = area[self.index] < 0
        corners[clockwise] = corners[clockwise][:, ::-1]
        self.area = np.abs(area[self.index])
        self.low, self.high = corners.min(1), corners.max(1)
        # Inside is where all three sides are positive: side = a x + b y + c.
        start = corners[:, :, :2]
        along = np.roll(start, -1, 1) - start
        length = np.hypot(along[..., 0], along[..., 1])
        a, b = -along[..., 1] / length, along[..., 0] / length
        slope = np.hypot(normal[:, 0], normal[:, 1]) / np.abs(normal[:, 2])
        # Faces seen almost edge-on barely grow, so that their depth does not change much.
        grow = np.minimum(GROW, 0.5 * DEPTH / np.maximum(slope, 1e-12))[:, None]
        self.sides = np.stack([a, b, grow - a * start[..., 0] - b * start[..., 1]], -1)
        # The face's depth at x, y: p x + q y + r.
        p, q = -normal[:, 0] / normal[:, 2], -normal[:, 1] / normal[:, 2]
        r = corners[:, 0, 2] - p * corners[:, 0, 0] - q * corners[:, 0, 1]
        self.plane = np.stack([p, q, r], -1)

    def near(self, low, high):
        """The faces that a box from low to high may be behind."""
        return np.flatnonzero(self.over(slice(None), low[None], high[None])[0])

    def over(self, faces, low, high):
        """Whether each box from low to high may be behind each face: (boxes, faces)."""
        near, far = self.low[faces], self.high[faces]
        return (
            (near[:, 0] < high[:, None, 0] + GROW)
            & (far[:, 0] > low[:, None, 0] - GROW)
            & (near[:, 1] < high[:, None, 1] + GROW)
            & (far[:, 1] > low[:, None, 1] - GROW)
            & (near[:, 2] < high[:, None, 2] - DEPTH)
        )

    def inside(self, faces, points):
        """How far each point is inside the three sides of its face."""
        s = self.sides[faces]
        return points[:, None, 0] * s[..., 0] + points[:, None, 1] * s[..., 1] + s[..., 2]

    def depth(self, faces, points):
        """The depth of each face under its point."""
        p = self.plane[faces]
        return points[:, 0] * p[:, 0] + points[:, 1] * p[:, 1] + p[:, 2]


def _groups(keys):
    """Groups of indices of equal rows."""
    _, group = np.unique(keys, axis=0, return_inverse=True)
    order = np.argsort(group.ravel(), kind="stable")
    return np.split(order, np.flatnonzero(np.diff(group.ravel()[order])) + 1) if len(order) else []


def visible(edges, triangles, shortest: float = 0.1):
    """The pieces of 3D edges that no triangle hides, as 2D segments and their edge's index.
    Pieces shorter than `shortest` are dropped."""
    faces = Faces(triangles)
    length = np.hypot(*(edges[:, 1, :2] - edges[:, 0, :2]).T)
    kept = np.flatnonzero(length >= shortest)
    low, high = edges.min(1), edges.max(1)
    long = (high - low)[kept, :2].max(1) > CELL  # Apart, as they pass near many more faces.
    pieces = []  # (edge, start, end), as fractions of the edge.
    for group in _groups(np.column_stack([np.floor(low[kept, :2] / CELL), long])):
        ids = kept[group]
        near = faces.near(low[ids].min(0), high[ids].max(0))
        near = near[np.argsort(-faces.area[near])]
        hidden = []
        # Large faces hide most of the hidden edges, so the rest are compared with fewer.
        for some in (near[:LARGEST], near[LARGEST:]):
            step = max(1, BLOCK // max(1, len(some)))
            for block in [ids[i : i + step] for i in range(0, len(ids), step)]:
                edge, face = np.nonzero(faces.over(some, low[block], high[block]))
                hidden.append(_hidden(edges, faces, block[edge], some[face]))
            whole = [edge[(start <= 0) & (end >= 1)] for edge, start, end in hidden]
            ids = ids[~np.isin(ids, np.concatenate(whole or [ids[:0]]))]
        spans = {i: [] for i in ids.tolist()}
        for edge, start, end in hidden:
            mine = np.isin(edge, ids)
            for i, *span in zip(*(v[mine].tolist() for v in (edge, start, end))):
                spans[i].append(span)
        for i, hides in spans.items():
            position = 0.0
            for start, end in [*sorted(hides), (1.0, 1.0)]:
                if (start - position) * length[i] >= shortest:
                    pieces.append((i, position, start))
                position = max(position, end)
    owners = np.array([p[0] for p in pieces], int)
    spans = np.array([p[1:] for p in pieces], float).reshape(-1, 2, 1)
    start, along = edges[owners, :1, :2], edges[owners, 1:, :2] - edges[owners, :1, :2]
    return start + along * spans, owners


def _hidden(edges, faces, edge, face):
    """For pairs of an edge and a face, the edge and the start and end of the part of it that
    the face hides, leaving out the pairs where it hides nothing."""
    # An edge is hidden where it is inside all sides of a face, and behind it.
    f0, f1 = (
        np.column_stack([faces.inside(face, ends), ends[:, 2] - faces.depth(face, ends) - DEPTH])
        for ends in (edges[edge, 0], edges[edge, 1])
    )
    change = f1 - f0
    with np.errstate(divide="ignore", invalid="ignore"):
        root = -f0 / change
    start = np.where(change > 1e-12, root, 0).max(1, initial=0)
    end = np.where(change < -1e-12, root, 1).min(1, initial=1)
    never = ((np.abs(change) <= 1e-12) & (f0 < 0)).any(1)
    hides = ~never & (end > start)
    return edge[hides], start[hides], end[hides]


def nearest(points, triangles):
    """The index of the triangle that a viewer sees at each 2D point, or -1 for none."""
    faces = Faces(triangles)
    found = np.full(len(points), -1)
    low = np.column_stack([points, np.full(len(points), -math.inf)])
    high = np.column_stack([points, np.full(len(points), math.inf)])
    for ids in _groups(np.floor(points / CELL)):
        near = faces.near(low[ids].min(0), high[ids].max(0))
        step = max(1, BLOCK // max(1, len(near)))
        for block in [ids[i : i + step] for i in range(0, len(ids), step)]:
            point, face = np.nonzero(faces.over(near, low[block], high[block]))
            point, face = block[point], near[face]
            hit = (faces.inside(face, points[point]) >= 0).all(1)
            point, face = point[hit], face[hit]
            order = np.argsort(-faces.depth(face, points[point]), kind="stable")
            found[point[order]] = faces.index[face[order]]  # The nearest comes last, and stays.
    return found
