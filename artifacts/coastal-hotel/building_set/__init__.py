"""Coordinated concept drawings for a small coastal hotel.

Model units are millimetres. North is up; the sea is south. The plans, elevations
and site layout share one footprint and one set of floor levels.
"""

from dataclasses import replace

from x2cad import drafting as d
from x2cad.architecture import Building, Opening, Plan

WIDTH = 46_000
DEPTH = 24_000
HEIGHTS = (5_000, 3_600, 3_600, 3_600)
LEVELS = Building(WIDTH, DEPTH, HEIGHTS)
CORE_X = (18_000, 28_000)
ROOM_BAYS = (0, 6_000, 12_000, 28_000, 34_000, 40_000)
SOUTH_GUEST_WINDOWS = tuple((x + 1_400, 3_200) for x in ROOM_BAYS)
NORTH_GUEST_WINDOWS = tuple((x + 1_500, 3_000) for x in ROOM_BAYS)

TITLES = (
    "Site plan",
    "Ground floor plan",
    "Level 2 guest floor plan",
    "Level 3 guest floor plan",
    "Level 4 guest floor plan",
    "Roof plan",
    "South elevation - sea front",
    "North elevation - arrival front",
    "East elevation",
    "West elevation",
    "Building section A-A",
    "Room and opening schedules",
    "Envelope details",
    "Typical suite entry and ensuite",
    "Hotel axonometric model",
    "Typical suite axonometric cutaway",
)
SCALES = (
    1 / 400,
    1 / 200,
    1 / 200,
    1 / 200,
    1 / 200,
    1 / 200,
    1 / 150,
    1 / 150,
    1 / 100,
    1 / 100,
    1 / 100,
    1 / 100,
    1 / 25,
    1 / 60,
    1 / 400,
    1 / 50,
)
SHEETS = d.SheetSet("MAREA COAST HOTEL", TITLES)


def _sheet(number):
    return replace(SHEETS, scale=SCALES[number - 1]).new(number)


def _plan(plot, area, bounds, scale=1 / 200):
    fit = d.fit(plot, area, bounds, scale=scale)
    return Plan(plot, fit.origin, fit.scale)


def _label(view, point, text, size=2.2, anchor="center"):
    view.plot.pen(d.THIN)
    view.plot.text(view(point), text, size=size, anchor=anchor)


def _rect(view, x, y, width, height, *, fill=False, pen=d.THIN):
    view.plot.pen(pen)
    view.plot.rect(view(x, y), (view.length(width), view.length(height)), fill=fill)


def _dimension_plan(view, *, guest=False):
    if guest:
        view.chain(
            ((0, 0), (6_000, 0), (12_000, 0), (18_000, 0), (28_000, 0), (34_000, 0), (40_000, 0), (WIDTH, 0)),
            -14,
            axis="x",
        )
        view.linear((0, 0), (WIDTH, 0), -23, axis="x")
        view.chain(
            ((WIDTH, 0), (WIDTH, 8_000), (WIDTH, 10_500), (WIDTH, 13_500), (WIDTH, 16_000), (WIDTH, DEPTH)),
            8,
            axis="y",
        )
        view.linear((WIDTH, 0), (WIDTH, DEPTH), 18, axis="y")
    else:
        view.linear((0, 0), (WIDTH, 0), -12, axis="x")
        view.linear((WIDTH, 0), (WIDTH, DEPTH), 12, axis="y")


def _site(plot, area):
    v = _plan(plot, area, (-4_000, -5_000, 100_000, 78_000), 1 / 400)
    plot.comment("Coast and site boundary", id="site-boundary")
    plot.pen(d.THIN)
    # Water, beach, dune planting, and the public coastal walk.
    plot.line(v(-2_000, 3_000), v(98_000, 3_000))
    plot.line(v(-2_000, 6_000), v(98_000, 6_000))
    plot.line(v(4_000, 8_000), v(94_000, 8_000))
    plot.line(v(4_000, 12_000), v(94_000, 12_000))
    plot.line(v(4_000, 16_000), v(94_000, 16_000))
    plot.line(v(4_000, 20_000), v(94_000, 20_000))
    _label(v, (48_000, 4_000), "MEDITERRANEAN SEA", 3.2)
    _label(v, (48_000, 10_000), "NATIVE DUNE GARDEN", 2.4)
    _label(v, (48_000, 14_000), "PUBLIC COASTAL WALK", 2.4)

    # Site edge and the planted setting.
    plot.pen(d.THICK)
    plot.polygon(v.points([(4_000, 8_000), (94_000, 8_000), (94_000, 72_000), (4_000, 72_000)]))
    plot.pen(d.THIN)
    for x, y in ((9, 24), (15, 58), (84, 58), (88, 24), (10, 65), (89, 66)):
        plot.circle(v(x * 1000, y * 1000), v.length(1_100))
        plot.circle(v(x * 1000, y * 1000), v.length(450))

    # Main hotel, positioned behind the coastal walk.
    plot.comment("Hotel footprint and outdoor rooms", id="hotel-footprint")
    _rect(v, 27_000, 25_000, WIDTH, DEPTH, pen=d.THICK)
    _label(v, (50_000, 38_000), "MAREA COAST HOTEL", 3.4)
    _label(v, (50_000, 35_200), "G + 3  /  36 SEA AND GARDEN SUITES", 2.2)

    # Pool deck and water.
    _rect(v, 29_000, 18_000, 22_000, 7_000)
    _rect(v, 33_000, 19_500, 14_000, 3_800, pen=d.THIN)
    _label(v, (40_000, 21_400), "HEATED POOL", 2.0)
    _label(v, (56_000, 23_000), "SEA TERRACE", 2.0)

    # Arrival court, drop-off, parking and back-of-house service.
    _rect(v, 34_000, 49_000, 32_000, 12_000)
    plot.line(v(50_000, 49_000), v(50_000, 61_000))
    plot.line(v(34_000, 55_000), v(66_000, 55_000))
    _label(v, (42_000, 58_000), "ARRIVAL COURT", 2.5)
    plot.line(v(50_000, 49_000), v(50_000, 56_000))
    plot.line(v(50_000, 56_000), v(74_000, 56_000))
    plot.line(v(74_000, 56_000), v(74_000, 30_000))
    _label(v, (60_000, 52_500), "DROP-OFF", 2.1)

    _rect(v, 77_000, 25_000, 15_000, 23_000)
    for row in range(5):
        y = 27_000 + row * 4_000
        for col in range(3):
            x = 78_000 + col * 4_500
            _rect(v, x, y, 3_700, 2_000)
    _label(v, (84_000, 50_500), "GUEST PARKING", 2.2)

    _rect(v, 8_000, 28_000, 15_000, 17_000)
    _rect(v, 10_000, 31_000, 5_000, 7_000)
    _label(v, (16_500, 40_500), "SERVICE YARD", 2.3)
    plot.line(v(8_000, 35_000), v(4_000, 35_000))
    _label(v, (14_000, 50_000), "COURTYARD", 2.6)
    plot.line(v(4_000, 72_000), v(94_000, 72_000))
    _label(v, (49_000, 74_000), "LOCAL ROAD / NORTH ARRIVAL", 2.4)

    # North arrow and drawing note.
    plot.pen(d.THIN)
    plot.line(v(88_000, 61_000), v(88_000, 68_000))
    plot.polygon([v(88_000, 69_000), v(87_200, 67_000), v(88_000, 67_500), v(88_800, 67_000)], fill=True)
    _label(v, (88_000, 70_200), "N", 2.6)
    _label(v, (48_000, 1_000), "SOUTH TO SEA", 2.4)
    return plot


def _ground(plot, area):
    v = _plan(plot, area, (0, -2_000, WIDTH, DEPTH), 1 / 200)
    plot.comment("Ground floor envelope", id="ground-envelope")
    LEVELS.perimeter(
        v,
        thickness=350,
        south=[
            Opening(500, 5_000, "window"),
            Opening(6_500, 5_000, "window"),
            Opening(12_500, 5_000, "window"),
            Opening(18_500, 9_000, "gap"),
            Opening(28_500, 5_000, "window"),
            Opening(34_500, 5_000, "window"),
            Opening(40_500, 5_000, "window"),
        ],
        north=[
            Opening(900, 4_200, "window"),
            Opening(6_900, 4_200, "window"),
            Opening(12_900, 4_200, "window"),
            Opening(18_500, 9_000, "gap"),
            Opening(28_900, 4_200, "window"),
            Opening(34_900, 4_200, "window"),
            Opening(40_900, 4_200, "window"),
        ],
        west=[Opening(1_200, 3_000, "window"), Opening(9_500, 5_000, "window"), Opening(19_500, 3_000, "window")],
        east=[Opening(1_200, 3_000, "window"), Opening(9_500, 5_000, "window"), Opening(19_500, 3_000, "window")],
    )
    # Double-leaf doors sit within the north and south curtain wall bands.
    v.wall((18_500, 0), (27_500, 0), thickness=150, openings=[Opening(2_700, 3_600, "double")])
    v.wall((18_500, DEPTH), (27_500, DEPTH), thickness=150, openings=[Opening(2_700, 3_600, "double")])

    plot.comment("Public rooms and back of house", id="ground-partitions")
    # Public front and service band.
    v.wall((0, 12_000), (18_000, 12_000), openings=[Opening(7_500, 3_000, "gap")])
    v.wall((28_000, 12_000), (46_000, 12_000), openings=[Opening(7_500, 3_000, "gap")])
    v.wall((18_000, 0), (18_000, 24_000), openings=[Opening(9_500, 3_000, "gap")])
    v.wall((28_000, 0), (28_000, 24_000), openings=[Opening(9_500, 3_000, "gap")])
    v.wall((0, 18_000), (18_000, 18_000), openings=[Opening(7_500, 1_200)])
    v.wall((10_000, 12_000), (10_000, 24_000), openings=[Opening(1_000, 1_200)])
    v.wall((36_000, 12_000), (36_000, 24_000), openings=[Opening(1_000, 1_200)])
    v.wall((36_000, 18_000), (46_000, 18_000), openings=[Opening(3_800, 1_200)])

    # Central arrival, lift lobby, and two protected stairs.
    _rect(v, 18_500, 1_200, 4_500, 8_100)
    _rect(v, 18_500, 14_800, 4_500, 8_000)
    _rect(v, 23_500, 20_000, 2_100, 2_500)
    _rect(v, 26_000, 20_000, 2_000, 2_500)
    v.stairs((18_800, 1_500), (4_000, 7_500), 16)
    v.stairs((18_800, 15_100), (4_000, 7_300), 16)
    _label(v, (20_700, 9_750), "STAIR 1", 1.9)
    _label(v, (20_700, 23_350), "STAIR 2", 1.9)
    _label(v, (24_550, 21_200), "LIFT 1", 1.8)
    _label(v, (27_000, 21_200), "LIFT 2", 1.8)
    _label(v, (23_000, 13_950), "RECEPTION / ARRIVAL", 2.1)
    _label(v, (25_500, 6_000), "LOBBY", 3.0)
    _rect(v, 23_600, 15_000, 3_900, 850)
    _label(v, (25_550, 15_400), "CHECK-IN", 1.8)

    v.room("ALL-DAY DINING", (200, 200), (17_600, 11_500))
    v.room("SEA LOUNGE + BAR", (28_200, 200), (17_600, 11_500))
    v.room("HOT KITCHEN", (300, 18_200), (9_400, 5_500))
    v.room("PREP + DISH", (10_200, 18_200), (7_600, 5_500))
    v.room("FITNESS STUDIO", (28_200, 18_200), (7_600, 5_500))
    v.room("TREATMENT + WC", (36_200, 18_200), (9_600, 5_500))
    _label(v, (6_000, 14_800), "SERVICE PASS", 2.0)
    _label(v, (40_000, 14_800), "SPA ACCESS", 2.0)
    _label(v, (23_000, -1_000), "SEA TERRACE", 2.2)

    plot.comment("Dining tables and lounge furniture", id="ground-furniture")
    for x in (4_500, 13_500):
        for y in (3_500, 8_500):
            plot.pen(d.THIN)
            plot.circle(v(x, y), v.length(650))
            for dx, dy in ((0, 1_050), (0, -1_050), (1_050, 0), (-1_050, 0)):
                _rect(v, x + dx - 300, y + dy - 250, 600, 500)
    for x in (29_500, 38_500):
        _rect(v, x, 1_500, 5_000, 1_200)
        _rect(v, x + 1_000, 4_000, 3_000, 1_500)
        _rect(v, x, 8_500, 5_000, 1_200)
    # Kitchen counters, island and a hot line sit behind the dining room.
    _rect(v, 500, 18_500, 8_800, 700)
    _rect(v, 500, 22_800, 7_800, 700)
    _rect(v, 11_000, 18_500, 5_000, 700)
    _rect(v, 11_000, 22_800, 5_000, 700)
    # Spa treatment table and a compact accessible WC fixture group.
    _rect(v, 38_000, 22_200, 3_000, 1_000)
    plot.pen(d.THIN)
    plot.circle(v(43_000, 19_400), v.length(350))
    _rect(v, 42_500, 22_000, 1_200, 600)
    _dimension_plan(v)
    return plot


def _guest(plot, area, level):
    v = _plan(plot, area, (0, -2_000, WIDTH, DEPTH), 1 / 200)
    plot.comment("Guest floor envelope and balconies", id=f"level-{level}-envelope")
    LEVELS.perimeter(
        v,
        thickness=350,
        south=[Opening(x, width, "window") for x, width in SOUTH_GUEST_WINDOWS],
        north=[Opening(x, width, "window") for x, width in NORTH_GUEST_WINDOWS],
        west=[Opening(2_000, 2_400, "window"), Opening(10_800, 2_200, "window"), Opening(19_000, 2_400, "window")],
        east=[Opening(2_000, 2_400, "window"), Opening(10_800, 2_200, "window"), Opening(19_000, 2_400, "window")],
    )

    plot.comment("Guest rooms and corridor", id=f"level-{level}-rooms")
    # Six sea suites and six garden suites; each gets an ensuite and a balcony or bay window.
    for index, x in enumerate(ROOM_BAYS, start=1):
        _rect(v, x + 300, -1_700, 5_400, 1_700)
        plot.line(v(x + 300, -1_100), v(x + 5_700, -1_100))
        plot.line(v(x + 300, -600), v(x + 5_700, -600))
        v.wall((x + 6_000, 0), (x + 6_000, 10_500), thickness=150)
        # A short entry foyer now sits between the corridor door, bedroom door,
        # and a separately enclosed ensuite. The bathroom is no longer the
        # first space entered from the guest corridor.
        v.wall((x, 8_000), (x + 6_000, 8_000), thickness=150, openings=[Opening(1_100, 900, swing=-1)])
        v.wall((x + 3_200, 8_000), (x + 3_200, 10_500), thickness=150, openings=[Opening(850, 900)])
        _label(v, (x + 2_500, 5_300), f"SEA SUITE {index:02d}", 1.9)
        _label(v, (x + 2_500, 4_700), "60.3 m2", 1.8)

        north_index = index + 6
        v.wall((x + 6_000, 13_500), (x + 6_000, 24_000), thickness=150)
        v.wall((x, 16_000), (x + 6_000, 16_000), thickness=150, openings=[Opening(1_100, 900, swing=1)])
        v.wall((x + 3_200, 13_500), (x + 3_200, 16_000), thickness=150, openings=[Opening(850, 900)])
        _label(v, (x + 2_500, 18_800), f"GARDEN SUITE {north_index:02d}", 1.9)
        _label(v, (x + 2_500, 18_200), "60.3 m2", 1.8)
        # Bathroom fixtures: shower, WC and vanity, set behind the ensuite door.
        _rect(v, x + 4_750, 8_150, 950, 1_000)
        plot.line(v(x + 4_750, 8_150), v(x + 5_700, 9_150))
        _rect(v, x + 3_450, 8_250, 800, 850)
        plot.circle(v(x + 3_850, 8_675), v.length(250))
        _rect(v, x + 3_650, 9_650, 1_650, 550)
        plot.circle(v(x + 4_450, 9_925), v.length(180))
        _rect(v, x + 4_750, 13_650, 950, 1_000)
        plot.line(v(x + 4_750, 13_650), v(x + 5_700, 14_650))
        _rect(v, x + 3_450, 13_750, 800, 850)
        plot.circle(v(x + 3_850, 14_175), v.length(250))
        _rect(v, x + 3_650, 15_150, 1_650, 550)
        plot.circle(v(x + 4_450, 15_425), v.length(180))
        # Furnishings are sized as a 1.8 x 2.0 m bed and 0.6 m deep wardrobe.
        _rect(v, x + 2_100, 1_500, 1_800, 2_000)
        _rect(v, x + 2_250, 3_050, 700, 350)
        _rect(v, x + 3_050, 3_050, 700, 350)
        _rect(v, x + 1_450, 2_100, 550, 550)
        _rect(v, x + 4_000, 2_100, 550, 550)
        _rect(v, x + 2_550, 6_400, 2_700, 600)
        _rect(v, x + 2_100, 20_000, 1_800, 2_000)
        _rect(v, x + 2_250, 20_100, 700, 350)
        _rect(v, x + 3_050, 20_100, 700, 350)
        _rect(v, x + 1_450, 20_650, 550, 550)
        _rect(v, x + 4_000, 20_650, 550, 550)
        _rect(v, x + 2_550, 16_200, 2_700, 600)
        # Wardrobes in the foyer screen sightlines from each room entrance.
        _rect(v, x + 250, 8_250, 600, 1_700)
        _rect(v, x + 250, 13_750, 600, 1_700)

    # Guest corridor doors, with a continuous accessible path through the core.
    south_door_set = [Opening(at, 1_000, swing=-1) for at in (1_000, 7_000, 13_000)]
    north_door_set = [Opening(at, 1_000, swing=1) for at in (1_000, 7_000, 13_000)]
    v.wall((0, 10_500), (18_000, 10_500), thickness=180, openings=south_door_set)
    v.wall((28_000, 10_500), (46_000, 10_500), thickness=180, openings=south_door_set)
    v.wall((0, 13_500), (18_000, 13_500), thickness=180, openings=north_door_set)
    v.wall((28_000, 13_500), (46_000, 13_500), thickness=180, openings=north_door_set)
    v.wall((18_000, 0), (18_000, 24_000), thickness=250, openings=[Opening(10_500, 3_000, "gap")])
    v.wall((28_000, 0), (28_000, 24_000), thickness=250, openings=[Opening(10_500, 3_000, "gap")])

    # Central vertical core: two stairs and three lifts. The corridor passes between them.
    _rect(v, 18_500, 1_200, 4_500, 8_100)
    _rect(v, 23_500, 1_200, 4_000, 8_100)
    v.stairs((18_800, 1_500), (4_000, 7_500), 16)
    _label(v, (20_700, 9_750), "STAIR 1", 1.9)
    _rect(v, 18_500, 14_800, 4_500, 8_000)
    v.stairs((18_800, 15_100), (4_000, 7_300), 16)
    _label(v, (20_700, 23_350), "STAIR 2", 1.9)
    for i, x in enumerate((23_500, 26_000), start=1):
        _rect(v, x, 16_000, 2_200, 2_400)
        _label(v, (x + 1_100, 17_200), f"LIFT {i}", 1.8)
    _rect(v, 23_500, 19_000, 4_700, 2_000)
    _label(v, (25_850, 20_000), "HOUSEKEEPING", 1.8)
    _label(v, (23_000, 12_000), f"LEVEL {level}  /  12 SUITES", 2.4)

    v.cutting_plane((18_000, 0), (18_000, DEPTH), "A", look="right")
    _dimension_plan(v, guest=True)
    return plot


def _roof(plot, area):
    v = _plan(plot, area, (-1_000, -1_000, WIDTH + 1_000, DEPTH + 1_000), 1 / 200)
    plot.comment("Roof parapet and terraces", id="roof-edge")
    _rect(v, 0, 0, WIDTH, DEPTH, pen=d.THICK)
    _rect(v, 1_200, 1_200, WIDTH - 2_400, DEPTH - 2_400)
    _label(v, (23_000, 2_400), "GREEN ROOF + PARAPET", 2.0)

    # Screened plant zone above the central service core.
    plot.comment("Screened mechanical plant", id="roof-plant")
    _rect(v, 18_000, 8_000, 10_000, 9_500, pen=d.THICK)
    _rect(v, 19_000, 9_000, 3_600, 3_200)
    _rect(v, 23_000, 9_000, 3_600, 3_200)
    _rect(v, 19_000, 13_000, 7_600, 3_500)
    _label(v, (23_000, 18_500), "SCREENED PLANT", 2.1)

    # Solar panels and a shaded guest lounge.
    plot.comment("Photovoltaics and roof garden", id="roof-amenities")
    for row in range(3):
        for col in range(5):
            x = 2_000 + col * 3_100
            y = 3_000 + row * 3_600
            _rect(v, x, y, 2_400, 2_600)
            plot.line(v(x + 1_200, y), v(x + 1_200, y + 2_600))
    _label(v, (9_000, 14_000), "PV ARRAY", 2.1)
    _rect(v, 32_000, 4_000, 11_000, 8_000, pen=d.THICK)
    for x in range(33_000, 44_000, 2_000):
        plot.line(v(x, 4_000), v(x, 12_000))
    _label(v, (37_500, 13_000), "ROOF LOUNGE", 2.5)
    _rect(v, 32_000, 14_500, 11_000, 6_000)
    _label(v, (37_500, 17_500), "HERB + POLLINATOR GARDEN", 2.2)
    _dimension_plan(v)
    return plot


def _window(v, x, z, width, height, *, mullion=True):
    _rect(v, x, z, width, height)
    if mullion:
        v.plot.pen(d.THIN)
        v.plot.line(v(x + width / 2, z), v(x + width / 2, z + height))
        v.plot.line(v(x, z + height / 2), v(x + width, z + height / 2))


def _elevation_frame(plot, area, span, name, scale=1 / 200):
    v = d.fit(plot, area, (0, -2_000, span, 17_200), scale=scale)
    v.title((area.x + 2, area.y + area.height - 4), name)
    # Main outline and parapet.
    plot.pen(d.THICK)
    plot.rect(v(0, 0), (v.length(span), v.length(15_800)))
    plot.line(v(0, 15_800), v(0, 16_900))
    plot.line(v(0, 16_900), v(span, 16_900))
    plot.line(v(span, 16_900), v(span, 15_800))
    plot.pen(d.THIN)
    for z in LEVELS.levels[1:]:
        plot.line(v(0, z), v(span, z))
    return v


def _south(plot, area):
    v = _elevation_frame(plot, area, WIDTH, "SOUTH / SEA ELEVATION", scale=1 / 150)
    # Ground floor restaurant, lobby, and lounge glazing.
    for x in (500, 6_500, 12_500, 28_500, 34_500, 40_500):
        _window(v, x, 700, 5_000, 3_400)
    _window(v, 18_500, 0, 9_000, 4_400)
    # Three upper guest levels, private balconies, and slender timber screens.
    for floor, base in enumerate((5_000, 8_600, 12_200), start=1):
        for bay in ROOM_BAYS:
            _window(v, bay + 1_400, base + 650, 3_200, 2_200)
            left, right = bay + 250, bay + 5_750
            plot.pen(d.THIN)
            plot.line(v(left, base + 250), v(right, base + 250))
            plot.line(v(left, base + 1_250), v(right, base + 1_250))
            for baluster in range(1, 8):
                x = left + (right - left) * baluster / 8
                plot.line(v(x, base + 250), v(x, base + 1_250))
            plot.line(v(bay + 150, base + 200), v(bay + 150, base + 3_200))
            plot.line(v(bay + 5_850, base + 200), v(bay + 5_850, base + 3_200))
        # Screen the central stair core with a quieter vertical timber rhythm.
        plot.pen(d.THIN)
        plot.rect(v(18_500, base + 350), (v.length(9_000), v.length(2_700)))
        for x in range(19_000, 27_501, 750):
            plot.line(v(x, base + 350), v(x, base + 3_050))
    # A thin arrival canopy and a planted roof edge.
    plot.pen(d.THICK)
    plot.line(v(18_000, 4_650), v(28_000, 4_650))
    plot.pen(d.THIN)
    plot.line(v(0, 16_250), v(WIDTH, 16_250))
    v.linear((0, 0), (WIDTH, 0), -13, axis="x")
    v.linear((WIDTH, 0), (WIDTH, 15_800), 12, axis="y")
    _label(v, (23_000, 16_550), "TIMBER SCREEN  /  GLASS BALCONY  /  PALE MINERAL RENDER", 2.1)
    return plot


def _north(plot, area):
    v = _elevation_frame(plot, area, WIDTH, "NORTH / ARRIVAL ELEVATION", scale=1 / 150)
    for x in (500, 6_500, 12_500, 28_500, 34_500, 40_500):
        _window(v, x + 400, 900, 4_200, 2_500)
    _window(v, 18_500, 0, 9_000, 4_400)
    for base in (5_000, 8_600, 12_200):
        for bay in ROOM_BAYS:
            _window(v, bay + 1_500, base + 800, 3_000, 2_000)
            # Vertical fins give the land front shade and a calm repeated rhythm.
            plot.pen(d.THIN)
            plot.line(v(bay + 450, base + 350), v(bay + 450, base + 3_000))
            plot.line(v(bay + 5_550, base + 350), v(bay + 5_550, base + 3_000))
        plot.pen(d.THIN)
        plot.rect(v(18_500, base + 350), (v.length(9_000), v.length(2_700)))
        for x in range(19_000, 27_501, 750):
            plot.line(v(x, base + 350), v(x, base + 3_050))
    plot.pen(d.THICK)
    plot.line(v(18_000, 4_650), v(28_000, 4_650))
    plot.pen(d.THIN)
    plot.line(v(0, 16_250), v(WIDTH, 16_250))
    v.linear((0, 0), (WIDTH, 0), -13, axis="x")
    v.linear((WIDTH, 0), (WIDTH, 15_800), 12, axis="y")
    _label(v, (23_000, 16_550), "SHADED ARRIVAL  /  LOBBY GLAZING  /  LIMESTONE PLINTH", 2.1)
    return plot


def _side_elevation(plot, area, name, orientation):
    span = DEPTH
    v = _elevation_frame(plot, area, span, name, scale=1 / 100)
    # End walls are quieter: stair slots, small room windows, and projecting sea balconies.
    for base in (5_000, 8_600, 12_200):
        _window(v, 2_000, base + 700, 2_400, 2_100)
        _window(v, 10_800, base + 900, 2_200, 1_800)
        _window(v, 19_000, base + 700, 2_400, 2_100)
    _window(v, 1_200, 800, 3_000, 2_700)
    _window(v, 9_500, 1_100, 5_000, 2_500)
    _window(v, 19_500, 800, 3_000, 2_700)
    for base in (5_000, 8_600, 12_200):
        plot.pen(d.THIN)
        plot.line(v(-1_500, base + 250), v(0, base + 250))
        plot.line(v(-1_500, base + 1_250), v(0, base + 1_250))
        for baluster in range(1, 6):
            z = base + 250 + baluster * 170
            plot.line(v(-1_500, z), v(-1_500, z + 150))
    plot.pen(d.THIN)
    plot.line(v(0, 16_250), v(span, 16_250))
    v.linear((0, 0), (span, 0), -13, axis="x")
    v.linear((span, 0), (span, 15_800), 12, axis="y")
    _label(v, (12_000, 16_550), f"{orientation} END  /  STAIR SLOT + ROOM WINDOWS", 1.9)
    return plot


def _section(plot, area):
    bounds = (-2_500, -700, DEPTH + 1_000, 17_600)
    v = d.fit(plot, area, bounds, scale=1 / 100)
    plot.comment("Section A-A: sea to garden", id="section-envelope")

    # Ground datum, floor plates, and exterior wall cut faces.
    plot.pen(d.THIN)
    plot.line(v(-2_000, 0), v(DEPTH + 500, 0))
    plot.pen(d.THICK)
    for z in LEVELS.levels:
        _rect(v, 0, z - 250, DEPTH, 250, fill=True, pen=d.THICK)

    # Cut the outside walls around glazed openings on every occupied storey.
    for base, top in zip(LEVELS.levels[:-1], LEVELS.levels[1:]):
        sill = 0 if base == 0 else base + 650
        head = 4_300 if base == 0 else base + 2_850
        wall_top = top
        for wall_x in (0, DEPTH - 350):
            if sill > base:
                _rect(v, wall_x, base, 350, sill - base, fill=True, pen=d.THICK)
            if wall_top > head:
                _rect(v, wall_x, head, 350, wall_top - head, fill=True, pen=d.THICK)
            plot.pen(d.THIN)
            for dx in (60, 290):
                plot.line(v(wall_x + dx, sill), v(wall_x + dx, head))
            plot.line(v(wall_x + 175, sill), v(wall_x + 175, head))

    # Typical ensuite and corridor partitions in section.
    plot.comment("Partition cuts and floor labels", id="section-interior")
    for z in (5_000, 8_600, 12_200):
        for x in (8_000, 10_500, 13_500, 16_000):
            _rect(v, x, z, 150, 3_350, pen=d.THIN)
        plot.line(v(8_000, z + 2_500), v(10_500, z + 2_500))
        plot.line(v(13_500, z + 2_500), v(16_000, z + 2_500))
    for x in (8_000, 16_000):
        _rect(v, x, 0, 150, 4_750, pen=d.THIN)

    # South-facing balconies with glass guards.
    plot.comment("Balcony section and roof", id="section-balcony-roof")
    for z in (0, 5_000, 8_600, 12_200):
        _rect(v, -1_800, z - 250, 1_800, 250, pen=d.THIN)
        plot.line(v(-1_600, z), v(-1_600, z + 1_100))
        plot.line(v(-1_800, z + 1_100), v(0, z + 1_100))
        for x in (-1_450, -1_000, -550):
            plot.line(v(x, z), v(x, z + 1_050))
    _rect(v, 0, 15_800, 350, 1_100, pen=d.THICK)
    _rect(v, DEPTH - 350, 15_800, 350, 1_100, pen=d.THICK)

    # Room labels and level heights.
    for base, name in zip((0, 5_000, 8_600, 12_200), ("PUBLIC", "SEA SUITE", "SEA SUITE", "SEA SUITE")):
        _label(v, (4_000, base + 2_100), name, 2.0)
        _label(v, (12_000, base + 2_100), "CORRIDOR", 1.8)
        _label(v, (20_000, base + 2_100), "GARDEN SUITE", 2.0)
    _label(v, (-1_000, 16_450), "SOUTH / SEA", 2.0)
    _label(v, (25_000, 16_450), "NORTH / GARDEN", 2.0)
    v.linear((0, 0), (DEPTH, 0), -12, axis="x")
    v.linear((0, 0), (0, 15_800), -12, axis="y")
    v.linear((0, 5_000), (0, 8_600), -23, axis="y")
    v.linear((0, 8_600), (0, 12_200), -23, axis="y")
    v.linear((0, 12_200), (0, 15_800), -23, axis="y")
    _label(v, (12_000, 17_050), "SECTION A-A  /  SOUTH TO NORTH THROUGH A TYPICAL SUITE BAY", 2.4)
    return plot


def _schedules(plot, area):
    x = area.x + 5
    top = area.y + area.height - 12
    room_rows = [
        ("Lobby + reception", "1", "approx. 200", "Ground", "Sea-facing arrival and check-in"),
        ("All-day dining", "1", "202.4", "Ground", "Four-seat tables; south terrace"),
        ("Sea lounge + bar", "1", "202.4", "Ground", "Lounge seating and bar"),
        ("Hot kitchen", "1", "51.7", "Ground", "Cookline and prep counter"),
        ("Prep + dish", "1", "41.8", "Ground", "Back-of-house service"),
        ("Fitness studio", "1", "41.8", "Ground", "Sea-side wellness zone"),
        ("Treatment + WC", "1", "52.8", "Ground", "Treatment room and accessible WC"),
        ("Sea suite", "18", "60.3", "L2-L4", "Entry foyer, separate ensuite, private balcony"),
        ("Garden suite", "18", "60.3", "L2-L4", "Entry foyer, separate ensuite, north-facing"),
        ("Roof lounge + garden", "1", "N/A", "Roof", "Pergola, herbs and PV array"),
    ]
    door_rows = [
        ("D01", "Main entrance double", "3600", "1", "North arrival front; two 1800 leaves"),
        ("D02", "Guest suite entry", "1000", "36", "Corridor into private entry foyer"),
        ("D03", "Ensuite door", "900", "36", "Separate side door off entry foyer"),
        ("D04", "Bedroom door", "900", "36", "Foyer into sleeping room"),
        ("D05", "Service / BOH door", "900", "8", "Kitchen, prep and stores"),
        ("D06", "Protected stair door", "1200", "8", "Two stairs, all levels"),
        ("D07", "Sea terrace double", "3600", "1", "South lobby to terrace"),
    ]
    window_rows = [
        ("W01", "Sea suite glazed door", "3200 x 2200", "18", "South; balcony access"),
        ("W02", "Garden suite window", "3000 x 2000", "18", "North; shaded reveal"),
        ("W03", "Public storefront bay", "5000 x 3400", "6", "Ground floor"),
        ("W04", "Lobby curtain wall", "9000 x 4400", "2", "North entry and south terrace"),
        ("W05", "Arrival facade window", "4200 x 2500", "6", "North ground floor"),
        ("W06", "End suite window", "2400 x 2100", "12", "East and west; guest floors"),
        ("W07", "End core window", "2200 x 1800", "6", "East and west; guest floors"),
        ("W08", "Ground end glazing set", "varies", "6", "East and west elevations"),
    ]
    plot.comment("Room area schedule", id="room-schedule")
    heading_y = top - 4
    plot.text((x, heading_y), "ROOM / AREA SCHEDULE  -  APPROXIMATE CLEAR AREAS", size=3, anchor="bottom-left")
    d.table(
        plot,
        (x, top - 8),
        (("SPACE / TYPE", 105), ("QTY", 25, "center"), ("AREA M2", 40, "right"), ("LEVEL", 42, "center"), ("DESIGN NOTE", 168)),
        room_rows,
        size=2.1,
        row=6.0,
    )
    door_top = top - 8 - 6 * (len(room_rows) + 1) - 13
    plot.text((x, door_top + 4), "DOOR SCHEDULE  -  CLEAR OPENING WIDTHS IN MM", size=3, anchor="bottom-left")
    d.table(
        plot,
        (x, door_top),
        (("MARK", 30), ("TYPE", 105), ("CLEAR W", 42, "right"), ("QTY", 25, "center"), ("LOCATION", 178)),
        door_rows,
        size=2.1,
        row=6.0,
    )
    window_top = door_top - 6 * (len(door_rows) + 1) - 13
    plot.text((x, window_top + 4), "WINDOW / GLAZING SCHEDULE  -  NOMINAL FRAME SIZES IN MM", size=3, anchor="bottom-left")
    d.table(
        plot,
        (x, window_top),
        (("MARK", 30), ("TYPE", 115), ("SIZE W X H", 60, "center"), ("QTY", 25, "center"), ("LOCATION", 150)),
        window_rows,
        size=2.1,
        row=6.0,
    )
    plot.text(
        (x, area.y + 5),
        "Counts and frame sizes are schematic; verify with accessibility, egress, wind and coastal corrosion requirements.",
        size=2.0,
        anchor="bottom-left",
    )
    return plot


def _envelope_details(plot, area):
    left, right = d.cells(area, 2, 1, gap=12)
    plot.comment("Typical balcony and glazed door", id="balcony-detail")
    plot.text((left.x + 2, left.y + left.height - 5), "D01  TYPICAL SEA BALCONY / GLAZED DOOR", size=3.0, anchor="bottom-left")
    v = d.fit(plot, left, (-2_200, -500, 2_300, 3_000), scale=1 / 25)
    # Concrete slab, a thermally broken balcony edge, wall layers, and guardrail.
    _rect(v, -2_000, -300, 4_000, 300, pen=d.THICK)
    _rect(v, -350, 0, 20, 2_700)
    _rect(v, -330, 0, 130, 2_700)
    _rect(v, -200, 0, 200, 2_700, pen=d.THICK)
    _rect(v, 0, 0, 15, 2_700)
    # Glazed door opening, sill track, and head lintel.
    _rect(v, -190, 0, 180, 2_350)
    plot.line(v(-120, 0), v(-120, 2_350))
    plot.line(v(-55, 0), v(-55, 2_350))
    plot.line(v(-200, 2_350), v(0, 2_350))
    plot.line(v(-250, 0), v(0, 0))
    # Sloped balcony surface and laminated glass guard.
    plot.line(v(-1_850, 10), v(-250, 35))
    plot.line(v(-1_600, 0), v(-1_600, 1_100))
    plot.line(v(-1_600, 1_100), v(-100, 1_100))
    for x in (-1_350, -1_050, -750, -450):
        plot.line(v(x, 0), v(x, 1_050))
    v.linear((-1_800, 0), (0, 0), -12, axis="x")
    v.linear((-1_600, 0), (-1_600, 1_100), -10, axis="y")
    plot.text((left.x + 7, left.y + 17), "1  Concrete slab with thermal break at threshold", size=2.0, anchor="bottom-left")
    plot.text((left.x + 7, left.y + 12), "2  Laminated glass guard, 1100 high", size=2.0, anchor="bottom-left")
    plot.text((left.x + 7, left.y + 7), "3  Insulated render wall; low-e sliding door", size=2.0, anchor="bottom-left")

    plot.comment("Typical planted roof parapet", id="roof-detail")
    plot.text((right.x + 2, right.y + right.height - 5), "D02  PLANTED ROOF / PARAPET", size=3.0, anchor="bottom-left")
    r = d.fit(plot, right, (-600, -450, 3_000, 1_900), scale=1 / 25)
    _rect(r, 0, -250, 3_000, 250, pen=d.THICK)
    # Waterproofing, insulation, drainage layer, filter, and planting substrate.
    _rect(r, 0, 0, 3_000, 120)
    _rect(r, 0, 120, 3_000, 140)
    _rect(r, 0, 260, 3_000, 20)
    _rect(r, 0, 280, 3_000, 80)
    _rect(r, 0, 360, 3_000, 300)
    _rect(r, 0, 0, 250, 1_550, pen=d.THICK)
    _rect(r, -180, 0, 120, 1_550)
    _rect(r, -230, 1_550, 350, 100, pen=d.THICK)
    # Drain and overflow route.
    plot.line(r(2_450, 360), r(2_600, 250))
    plot.line(r(2_600, 250), r(2_600, 0))
    plot.line(r(2_600, 0), r(2_800, 0))
    r.linear((0, 0), (3_000, 0), -18, axis="x", at=0.3)
    plot.text((right.x + 7, right.y + 17), "1  300 mm planting substrate over filter and drainage", size=2.0, anchor="bottom-left")
    plot.text((right.x + 7, right.y + 12), "2  Continuous waterproofing turned up at parapet", size=2.0, anchor="bottom-left")
    plot.text((right.x + 7, right.y + 7), "3  Insulated concrete deck; falls to internal roof drain", size=2.0, anchor="bottom-left")
    return plot


def _suite_detail(plot, area):
    left, right = d.cells(area, 2, 1, gap=12)
    plot.comment("Typical suite plan with a private entry foyer", id="suite-detail-plan")
    plot.text((left.x + 2, left.y + left.height - 5), "TYPICAL SUITE  /  ENTRY + SLEEPING ROOM", size=2.8, anchor="bottom-left")
    fitted = d.fit(plot, left, (-2_000, -2_600, 8_000, 11_400), scale=1 / 60)
    v = Plan(plot, (fitted.origin[0], fitted.origin[1] - 10), fitted.scale)
    v.title((left.x + 5, left.y + left.height - 13), "TYPICAL SUITE PLAN", "6,000 X 10,500  /  SEA SUITE SHOWN")
    v.wall((0, 0), (6_000, 0), thickness=250, openings=[Opening(1_400, 3_200, "window")])
    v.wall((0, 0), (0, 10_500), thickness=250)
    v.wall((6_000, 0), (6_000, 10_500), thickness=250)
    v.wall((0, 10_500), (6_000, 10_500), thickness=200, openings=[Opening(1_000, 1_000, swing=-1)])
    v.wall((0, 8_000), (6_000, 8_000), thickness=150, openings=[Opening(1_100, 900, swing=-1)])
    v.wall((3_200, 8_000), (3_200, 10_500), thickness=150, openings=[Opening(850, 900)])
    _rect(v, -200, -1_700, 6_400, 1_700)
    v.plot.line(v(-200, -1_700), v(6_200, -1_700))
    for bx in range(500, 5_501, 700):
        v.plot.line(v(bx, -1_700), v(bx, -1_400))
    v.room("SUITE / SLEEPING + LOUNGE", (200, 200), (5_600, 7_600), area=False)
    _label(v, (1_400, 9_200), "FOYER", 1.9)
    _label(v, (3_000, -2_100), "PRIVATE SEA BALCONY", 1.8)
    # King bed, side tables and a full-height entry wardrobe.
    _rect(v, 2_100, 1_500, 1_800, 2_000)
    _rect(v, 2_250, 3_050, 700, 350)
    _rect(v, 3_050, 3_050, 700, 350)
    _rect(v, 1_450, 2_100, 550, 550)
    _rect(v, 4_000, 2_100, 550, 550)
    _rect(v, 250, 8_250, 600, 1_700)
    _label(v, (550, 9_100), "WARD.", 1.8)
    # Ensuite fixtures and clear standing space.
    _rect(v, 4_750, 8_150, 950, 1_000)
    v.plot.line(v(4_750, 8_150), v(5_700, 9_150))
    _rect(v, 3_450, 8_250, 800, 850)
    v.plot.circle(v(3_850, 8_675), v.length(250))
    _rect(v, 3_650, 9_650, 1_650, 550)
    v.plot.circle(v(4_450, 9_925), v.length(180))
    v.chain(((0, 0), (3_200, 0), (6_000, 0)), -13, axis="x")
    v.linear((0, 0), (6_000, 0), -22, axis="x")
    v.chain(((6_000, 0), (6_000, 8_000), (6_000, 10_500)), 12, axis="y")
    v.linear((6_000, 0), (6_000, 10_500), 21, axis="y")

    plot.comment("Enlarged ensuite plan", id="ensuite-detail-plan")
    plot.text((right.x + 2, right.y + right.height - 5), "D03  ENSUITE  /  SEPARATE FROM BEDROOM", size=2.8, anchor="bottom-left")
    fitted = d.fit(plot, right, (-650, -1_000, 3_450, 3_150), scale=1 / 25)
    r = Plan(plot, fitted.origin, fitted.scale)
    r.title((right.x + 5, right.y + right.height - 13), "ENSUITE PLAN", "2,800 X 2,500 WALL CENTRES")
    r.wall((0, 0), (2_800, 0), thickness=150)
    r.wall((0, 0), (0, 2_500), thickness=150, openings=[Opening(850, 900)])
    r.wall((0, 2_500), (2_800, 2_500), thickness=150)
    r.wall((2_800, 0), (2_800, 2_500), thickness=150)
    _rect(r, 1_550, 150, 950, 1_000)
    r.plot.line(r(1_550, 150), r(2_500, 1_150))
    _rect(r, 250, 250, 800, 850)
    r.plot.circle(r(650, 675), r.length(230))
    _label(r, (675, 1_250), "WC", 1.8)
    _rect(r, 450, 1_650, 1_650, 550)
    r.plot.circle(r(1_250, 1_925), r.length(180))
    _label(r, (1_250, 1_450), "VANITY", 1.8)
    r.linear((0, 0), (2_800, 0), -12, axis="x")
    r.linear((2_800, 0), (2_800, 2_500), 12, axis="y")
    plot.text((right.x + 5, right.y + 21), "FIXTURE / FINISH NOTES", size=2.5, anchor="bottom-left")
    for line, note in enumerate((
        "900 clear ensuite door opens into foyer",
        "Separate bedroom door protects sleep area from corridor",
        "Level-entry shower, wall-hung WC and 1650 vanity",
        "Frosted high-level glazing; mechanical extract",
    )):
        plot.text((right.x + 5, right.y + 16 - line * 4), f"{line + 1}  {note}", size=1.8, anchor="bottom-left")
    return plot


def _axonometric(plot, area):
    import importlib.util
    from pathlib import Path

    from x2cad import cad
    from x2cad.geometry import Frame

    model_path = Path(__file__).resolve().parent.parent / "3d" / "marea_hotel_model.py"
    spec = importlib.util.spec_from_file_location("marea_hotel_model", model_path)
    model_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model_module)

    plot.comment("3D exterior axonometric from the coordinated hotel model", id="hotel-axonometric")
    look = ((-1, 1, -1), (0, 0, 1))
    corners = [
        cad.project((x, y, z), look)
        for x in (-2_000, 48_000)
        for y in (-2_000, 26_000)
        for z in (0, 19_000)
    ]
    bounds = (
        min(point[0] for point in corners),
        min(point[1] for point in corners),
        max(point[0] for point in corners),
        max(point[1] for point in corners),
    )
    view_area = Frame(area.x + 8, area.y + 34, area.width - 16, area.height - 48)
    view = d.fit(plot, view_area, bounds, size=1.8)
    cad.view(view, model_module.exterior_model(), look, hidden=False)
    view.title((area.x + 8, area.y + area.height - 10), "HOTEL AXONOMETRIC", "MASSING, BALCONIES, GLAZING, ROOF AMENITIES")
    plot.text((area.x + 8, area.y + 22), "Parametric source and STEP/STL exports are in the 3D folder.", size=2.0, anchor="bottom-left")
    return plot


def _suite_axonometric(plot, area):
    import importlib.util
    from pathlib import Path

    from x2cad import cad
    from x2cad.geometry import Frame

    model_path = Path(__file__).resolve().parent.parent / "3d" / "marea_hotel_model.py"
    spec = importlib.util.spec_from_file_location("marea_hotel_model", model_path)
    model_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model_module)

    look = ((1, 1, -1), (0, 0, 1))
    corners = [
        cad.project((x, y, z), look)
        for x in (-300, 6_300)
        for y in (-300, 10_800)
        for z in (-200, 3_000)
    ]
    bounds = (
        min(point[0] for point in corners),
        min(point[1] for point in corners),
        max(point[0] for point in corners),
        max(point[1] for point in corners),
    )
    view_area = Frame(area.x + 8, area.y + 8, area.width - 16, area.height - 38)
    view = d.fit(plot, view_area, bounds, size=1.8)
    cad.view(view, model_module.typical_suite_model(cutaway=True), look, hidden=False)
    view.title((area.x + 8, area.y + area.height - 10), "SUITE ENTRY AXONOMETRIC", "OPEN-CORNER CUTAWAY / FOYER + ENSUITE + SLEEPING ROOM")
    plot.text((area.x + 8, area.y + 4), "Corridor and interior walls clipped at 1,000 mm; door panels show full height.", size=2.0, anchor="bottom-left")
    return plot


def sheet(number):
    """Return one numbered drawing sheet."""
    plot, area = _sheet(number)
    builders = {
        1: _site,
        2: _ground,
        3: lambda p, a: _guest(p, a, 2),
        4: lambda p, a: _guest(p, a, 3),
        5: lambda p, a: _guest(p, a, 4),
        6: _roof,
        7: _south,
        8: _north,
        9: lambda p, a: _side_elevation(p, a, "EAST ELEVATION", "EAST"),
        10: lambda p, a: _side_elevation(p, a, "WEST ELEVATION", "WEST"),
        11: _section,
        12: _schedules,
        13: _envelope_details,
        14: _suite_detail,
        15: _axonometric,
        16: _suite_axonometric,
    }
    builders[number](plot, area)
    return plot
