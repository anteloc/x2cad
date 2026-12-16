"""Double-grid flat-pack BBQ: how the two grids are used, on an A3 sheet, from bbq_model.py.

Sheet 3 of 3 after bbq-double.py and bbq-double-parts.py. Each grid rests on rails and the long
sides are open, so the lower grid slides out sideways and the upper grid lifts off, with nothing
to take apart. The three states and a cross-section come from the same 3D model.
Run: uv run --extra preview --extra cad svg2hpgl draw examples/bbq-double-use.py
"""

import math
import sys
from pathlib import Path

# `draw` does not put the script's folder on the path, so the model is found explicitly.
sys.path.insert(0, str(Path(__file__).parent))

from bbq_model import (
    GAP,
    PLATE_H,
    PULL,
    RAIL_H,
    TAB_X,
    Z_LOW,
    Z_UP,
    assembly,
    parts,
)
from bbq_model import T as SHEET  # `T` is the sheet thickness here, and the name of a view below.
from build123d import Compound, Pos

from svg2hpgl import Plot, cad
from svg2hpgl import drafting as d

F = "front"
ISO = ((1, 1, -1), (0, 0, 1))  # From the front, left and above.
LIFT = 200  # How far the upper grid is lifted in the third state.
FREE = Z_UP - SHEET - RAIL_H - Z_LOW  # Free height above the lower grid, under the upper rails.
CUT_Y = 70  # The cross-section passes through the handle tabs.

plot = Plot(420, 297)  # A3 landscape.
d.pens(plot, 0.5)
plot.comment("Sheet: ISO 5457 frame, centring marks and zones", id="sheet")
sheet = d.sheet(plot)

cooking = d.View(plot, (85, 185), 1 / 8)
pulled = d.View(plot, (225, 185), 1 / 8)
lifted = d.View(plot, (350, 185), 1 / 8)
cross = d.View(plot, (110, 33), 1 / 5)


def at(point, look):
    return cad.project(point, look)


def arrow(view, start, end, look=ISO):
    """A thick arrow from a model point to another, drawn over a view."""
    (x0, y0), (x1, y1) = (view(*at(p, look)) for p in (start, end))
    angle = math.atan2(y1 - y0, x1 - x0)
    ux, uy = math.cos(angle), math.sin(angle)
    base = (x1 - 4 * ux, y1 - 4 * uy)
    plot.pen(d.THICK)
    plot.line((x0, y0), base)
    head = [
        (x1, y1),
        (base[0] - 1.4 * uy, base[1] + 1.4 * ux),
        (base[0] + 1.4 * uy, base[1] - 1.4 * ux),
    ]
    plot.polygon(head, fill=True, outline=False)


plot.comment("State 1: cooking, both grids in place", id="cooking")
cad.view(cooking, assembly(), ISO, hidden=False)
cooking.title((35, 140), "1  COOKING")

plot.comment("State 2: the lower grid slid out sideways on its rails", id="pulled")
cad.view(pulled, assembly(lower_out=PULL), ISO, hidden=False)
plot.comment("State 2: pull arrow and title", id="pulled-arrow")
arrow(pulled, (TAB_X + PULL + 10, 0, Z_LOW + 25), (TAB_X + PULL + 160, 0, Z_LOW + 25))
pulled.title((165, 140), "2  SLIDE THE LOWER GRID OUT")

plot.comment("State 3: the upper grid lifted off", id="lifted")
cad.view(lifted, assembly(upper_lift=LIFT), ISO, hidden=False)
plot.comment("State 3: lift arrow and title", id="lifted-arrow")
arrow(lifted, (TAB_X + 30, 0, Z_UP + 20), (TAB_X + 30, 0, Z_UP + LIFT))
lifted.title((285, 140), "3  LIFT THE UPPER GRID OFF")

# The cross-section shows the lower grid slid out by PULL, and the free height above it.
built = parts()
lower, upper = built["grid"]
shown = {**built, "grid": [Pos(PULL, 0, 0) * lower, upper]}
PARTS = [(Compound(shapes), None) for shapes in shown.values()]
plot.comment("Cross-section at Y = 70 with the lower grid pulled out", id="section")
cad.section(cross, PARTS, F, CUT_Y)

plot.comment("Cross-section: pull and free-height dimensions, title", id="section-dims")
cross.linear(at((TAB_X, CUT_Y, Z_LOW), F), at((TAB_X + PULL, CUT_Y, Z_LOW), F), 12, axis="x")
cross.chain(
    [at((-TAB_X, CUT_Y, z), F) for z in (Z_LOW, Z_UP - SHEET - RAIL_H, Z_UP)], -14, axis="y"
)
cross.linear(at((-TAB_X, CUT_Y, 0), F), at((-TAB_X, CUT_Y, PLATE_H), F), -28, axis="y")
cross.title((40, 18), "CROSS-SECTION, LOWER GRID PULLED OUT")

plot.comment("Notes", id="notes")
plot.pen(d.THIN)
notes = [
    "USING THE BBQ",
    "1. BOTH GRIDS REST ON RAILS. THE LONG SIDES ARE OPEN.",
    "2. REACH THE LOWER GRID WITH TONGS FROM EITHER SIDE:",
    f"   {FREE} MM ARE FREE UNDER THE UPPER RAILS.",
    "3. TO SERVE OR TURN FOOD, TAKE THE LOWER GRID BY A HANDLE",
    f"   AND SLIDE IT OUT SIDEWAYS, UP TO {PULL} MM, EITHER WAY.",
    "4. THE UPPER GRID LIFTS STRAIGHT OFF BY ITS HANDLES.",
    "5. NOTHING PASSES THROUGH AN END PLATE: NOTHING TO TAKE APART.",
    "6. CARRY THE BBQ BY THE SLOT IN EACH END PLATE.",
    "7. DRIPS FROM THE UPPER GRID FALL ON THE LOWER ONE.",
    f"8. THE UPPER LEVEL IS {GAP} MM HIGHER AND COOKS SLOWER.",
]
for i, line in enumerate(notes):
    plot.text((215, 122 - 4.6 * i), line, size=3.5 if i == 0 else 2.5)

plot.comment("Title block", id="title-block")
d.title_block(
    plot,
    sheet.frame,
    "DOUBLE-GRID FLAT-PACK BBQ",
    {
        "DRAWING NO.": "EX-BBQ-003",
        "SCALE": "1:5, ISO 1:8",
        "SHEET": "3 OF 3",
        "REVISION": "B",
        "DATE": "2026-12-16",
        "DRAWN": "SVG2HPGL",
        "UNITS": "MM",
    },
    subtitle="USE: THE LOWER GRID SLIDES OUT, THE UPPER GRID LIFTS OFF",
)
