"""Three views of a symmetric frame, scaled by a known 1200 mm edge."""

import json
from pathlib import Path

from x2cad import Plot
from x2cad import drafting as d
from x2cad.survey import Survey

folder = Path(__file__).parent / "inputs"
frame = Survey(
    folder, {"side": ("side.png", 0), "east": ("east.png", 42), "west": ("west.png", -42)}
)
marks = json.loads((folder / "marks.json").read_text())
points = frame.solve(**marks, ground=["a", "b"], origin="a", scale=("a", "b", 1200))
frame.put("face", [points[key] for key in "abcd" for _ in range(2)], closed=True)
for key, point in points.items():
    frame.put(f"edge-{key}", [point, point * (1, -1, 1)], single=True)

plot = Plot(420, 297)
d.pens(plot)
for look, origin in (("side", (30, 30)), ("top", (30, 220)), ("right", (335, 30))):
    view = frame.view(plot, look, origin, 1 / 5)
    view.draw("face", *[f"edge-{key}" for key in points])
