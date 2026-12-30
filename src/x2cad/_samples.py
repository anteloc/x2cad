"""Generate small local calibration targets for photo starters without model downloads."""

import json
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw

from .survey import Shot, _facing


def sources(template):
    files = {}
    near, far = {}, {}
    views = {"side": 0, "east": 42, "west": -42} if template == "survey" else {"side": 0}
    for view, angle in views.items():
        turn = _facing(angle)
        shot = Shot(turn, np.array([600, 0, 350]) - turn[2] * 2600, 1200, np.array([500, 350]))
        image = Image.new("RGB", (1000, 700), "white")
        draw = ImageDraw.Draw(image)
        # A transparent wireframe lets all three cameras see the same corners.
        for marks, y in ((near, 300), (far, -300)):
            corners = shot.pixels([(0, y, 0), (1200, y, 0), (1200, y, 700), (0, y, 700)]).tolist()
            for name, point in zip("abcd", corners):
                marks.setdefault(name, {})[view] = point
            draw.line([tuple(p) for p in corners + corners[:1]], fill="navy", width=3)
        for key in near:
            draw.line([tuple(near[key][view]), tuple(far[key][view])], fill="navy", width=3)
        content = BytesIO()
        image.save(content, format="PNG")
        files[f"{view}.png"] = content.getvalue()
    files["marks.json"] = json.dumps({"near": near, "far": far}, indent=2).encode()
    return files
