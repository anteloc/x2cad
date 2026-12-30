"""Replace the wireframe and marks with your source photo and pixel coordinates."""

import json
from pathlib import Path

from x2cad import Plot
from x2cad.photo import Photo

folder = Path(__file__).parent / "inputs"
photo = Photo(folder / "side.png")
marks = json.loads((folder / "marks.json").read_text())
for side, corners in marks.items():
    photo.line(side, [p["side"] for p in corners.values() for _ in range(2)], closed=True)
for key in marks["near"]:
    photo.line(f"edge-{key}", [marks[side][key]["side"] for side in ("near", "far")])
plot = Plot(297, 210)
plot.pen(1)
photo.draw(photo.fit(plot))
