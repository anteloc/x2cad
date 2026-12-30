"""Calibrate with known corners in mm, then draw the front face at 1:5."""

import json
from pathlib import Path

from x2cad import Plot
from x2cad.photo import Photo

folder = Path(__file__).parent / "inputs"
photo = Photo(folder / "side.png")
marks = json.loads((folder / "marks.json").read_text())
corners = {"a": (0, 0), "b": (1200, 0), "c": (1200, 700), "d": (0, 700)}
points = photo.calibrate(
    {
        f"{side}-{key}": (marks[side][key]["side"], (x, y, depth))
        for side, depth in (("near", 0), ("far", 600))
        for key, (x, y) in corners.items()
    }
)
photo.line(
    "face", [p["side"] for p in marks["near"].values() for _ in range(2)], closed=True, depth=0
)
plot = Plot(297, 210)
plot.pen(1)
view = photo.fit(plot, scale=1 / 5)
photo.draw(view)
view.linear(points["near-a"], points["near-b"], -12)
