"""Parametric 3D concept model for the Marea Coast Hotel, dimensions in mm."""

from pathlib import Path

from build123d import Align, Box, Color, Compound, Pos, export_step, export_stl

WIDTH = 46_000
DEPTH = 24_000
LEVELS = (0, 5_000, 8_600, 12_200, 15_800)
ROOM_BAYS = (0, 6_000, 12_000, 28_000, 34_000, 40_000)
MIN = (Align.MIN, Align.MIN, Align.MIN)

COLORS = {
    "concrete": (0.57, 0.56, 0.53),
    "render": (0.79, 0.77, 0.71),
    "stone": (0.69, 0.66, 0.59),
    "glass": (0.26, 0.49, 0.56),
    "timber": (0.38, 0.24, 0.13),
    "metal": (0.35, 0.38, 0.38),
    "green": (0.29, 0.42, 0.26),
    "pv": (0.11, 0.19, 0.25),
    "interior": (0.86, 0.83, 0.76),
    "furniture": (0.52, 0.36, 0.25),
}


def _block(parts, name, x, y, z, width, depth, height, material):
    if min(width, depth, height) <= 0:
        return None
    shape = Pos(x, y, z) * Box(width, depth, height, align=MIN)
    shape.label = name
    shape.color = Color(*COLORS[material])
    parts.append(shape)
    return shape


def _wall_x(parts, name, x0, y, z, length, height, thickness, openings=(), material="render"):
    """Build a wall parallel to X; each opening is (at, width, sill, head, kind)."""
    cursor = 0
    center_y = y - thickness / 2
    for opening in sorted(openings, key=lambda item: item[0]):
        at, width, sill, head, *rest = opening
        kind = rest[0] if rest else "door"
        if at < cursor or at + width > length or not 0 <= sill < head <= height:
            raise ValueError(f"Opening outside {name}: {opening}")
        _block(parts, f"{name} panel", x0 + cursor, center_y, z, at - cursor, thickness, height, material)
        _block(parts, f"{name} sill", x0 + at, center_y, z, width, thickness, sill, material)
        _block(parts, f"{name} head", x0 + at, center_y, z + head, width, thickness, height - head, material)
        if kind == "glass":
            _block(parts, f"{name} glazing", x0 + at + 35, y - 30, z + sill, width - 70, 60, head - sill, "glass")
            for frame_x in (x0 + at, x0 + at + width - 70):
                _block(parts, f"{name} frame", frame_x, y - 55, z + sill, 70, 110, head - sill, "metal")
            _block(parts, f"{name} mullion", x0 + at + width / 2 - 35, y - 55, z + sill, 70, 110, head - sill, "metal")
        cursor = at + width
    _block(parts, f"{name} panel", x0 + cursor, center_y, z, length - cursor, thickness, height, material)


def _wall_y(parts, name, x, y0, z, length, height, thickness, openings=(), material="render"):
    """Build a wall parallel to Y; each opening is (at, width, sill, head, kind)."""
    cursor = 0
    center_x = x - thickness / 2
    for opening in sorted(openings, key=lambda item: item[0]):
        at, width, sill, head, *rest = opening
        kind = rest[0] if rest else "door"
        if at < cursor or at + width > length or not 0 <= sill < head <= height:
            raise ValueError(f"Opening outside {name}: {opening}")
        _block(parts, f"{name} panel", center_x, y0 + cursor, z, thickness, at - cursor, height, material)
        _block(parts, f"{name} sill", center_x, y0 + at, z, thickness, width, sill, material)
        _block(parts, f"{name} head", center_x, y0 + at, z + head, thickness, width, height - head, material)
        if kind == "glass":
            _block(parts, f"{name} glazing", x - 30, y0 + at + 35, z + sill, 60, width - 70, head - sill, "glass")
            for frame_y in (y0 + at, y0 + at + width - 70):
                _block(parts, f"{name} frame", x - 55, frame_y, z + sill, 110, 70, head - sill, "metal")
        cursor = at + width
    _block(parts, f"{name} panel", center_x, y0 + cursor, z, thickness, length - cursor, height, material)


def _guest_floor(parts, floor_index, zbase, floor_height, include_interiors):
    z = zbase + 300
    height = floor_height - 300
    south = [(x + 1_400, 3_200, 350, 2_550, "glass") for x in ROOM_BAYS]
    north = [(x + 1_500, 3_000, 500, 2_500, "glass") for x in ROOM_BAYS]
    south.append((18_500, 9_000, 350, 3_050, "glass"))
    north.append((18_500, 9_000, 350, 3_050, "glass"))
    _wall_x(parts, f"L{floor_index} south facade", 0, 0, z, WIDTH, height, 300, south)
    _wall_x(parts, f"L{floor_index} north facade", 0, DEPTH, z, WIDTH, height, 300, north)
    side = [(2_000, 2_400, 400, 2_500, "glass"), (10_800, 2_200, 600, 2_400, "glass"), (19_000, 2_400, 400, 2_500, "glass")]
    _wall_y(parts, f"L{floor_index} west facade", 0, 0, z, DEPTH, height, 300, side)
    _wall_y(parts, f"L{floor_index} east facade", WIDTH, 0, z, DEPTH, height, 300, side)

    # Balcony slabs and laminated guards on the sea facade.
    for bay in ROOM_BAYS:
        _block(parts, f"L{floor_index} balcony slab", bay + 250, -1_700, zbase + 300, 5_500, 1_700, 160, "concrete")
        _block(parts, f"L{floor_index} balcony glass guard", bay + 250, -1_790, zbase + 460, 5_500, 70, 1_100, "glass")
        _block(parts, f"L{floor_index} balcony top rail", bay + 250, -1_830, zbase + 1_500, 5_500, 150, 70, "metal")
        for post in range(8):
            _block(parts, f"L{floor_index} balcony post", bay + 250 + post * 785, -1_850, zbase + 460, 60, 190, 1_100, "metal")

    # Shaded vertical fins on the north guest facade and the central screen.
    for bay in ROOM_BAYS:
        for x in (bay + 450, bay + 5_550):
            _block(parts, f"L{floor_index} north timber fin", x, DEPTH - 100, z + 100, 100, 250, height - 250, "timber")
    for x in range(18_750, 27_751, 750):
        _block(parts, f"L{floor_index} core timber screen", x, DEPTH - 140, z + 350, 90, 260, height - 700, "timber")
        _block(parts, f"L{floor_index} sea core screen", x, -120, z + 350, 90, 260, height - 700, "timber")

    if not include_interiors:
        return

    # Guest wing partitions; corridor doors open into foyer zones.
    corridor_doors = [(1_000, 1_000, 0, height, "door"),
                      (7_000, 1_000, 0, height, "door"),
                      (13_000, 1_000, 0, height, "door")]
    for wing_x in (0, 28_000):
        _wall_x(parts, f"L{floor_index} south corridor wall", wing_x, 10_500, z,
                18_000, height, 180, corridor_doors, "interior")
        _wall_x(parts, f"L{floor_index} north corridor wall", wing_x, 13_500, z,
                18_000, height, 180, corridor_doors, "interior")
    for bay in ROOM_BAYS:
        for x in (bay, bay + 6_000):
            if x < 18_000:
                _wall_y(parts, f"L{floor_index} suite divider", x, 0, z, 10_500, height, 150)
                _wall_y(parts, f"L{floor_index} suite divider", x, 13_500, z, 10_500, height, 150)
            else:
                _wall_y(parts, f"L{floor_index} suite divider", x, 0, z, 10_500, height, 150)
                _wall_y(parts, f"L{floor_index} suite divider", x, 13_500, z, 10_500, height, 150)
        # Bedroom / foyer boundary and the perpendicular ensuite privacy wall.
        _wall_x(parts, f"L{floor_index} sea bedroom partition", bay, 8_000, z, 6_000, height, 150,
                [(1_100, 900, 0, height, "door")])
        _wall_x(parts, f"L{floor_index} garden bedroom partition", bay, 16_000, z, 6_000, height, 150,
                [(1_100, 900, 0, height, "door")])
        _wall_y(parts, f"L{floor_index} sea ensuite partition", bay + 3_200, 8_000, z, 2_500, height, 150,
                [(850, 900, 0, height, "door")])
        _wall_y(parts, f"L{floor_index} garden ensuite partition", bay + 3_200, 13_500, z, 2_500, height, 150,
                [(850, 900, 0, height, "door")])
        # Bed, side tables and wardrobe blocks are deliberately simple in this massing model.
        for yy in (1_500, 18_000):
            _block(parts, f"L{floor_index} suite bed", bay + 2_100, yy, z, 1_800, 2_000, 450, "furniture")
            _block(parts, f"L{floor_index} suite headboard", bay + 2_000, yy + 1_900, z, 2_000, 120, 1_050, "timber")
            for xx in (bay + 1_450, bay + 4_000):
                _block(parts, f"L{floor_index} bedside table", xx, yy + 500, z, 550, 550, 500, "furniture")
        _block(parts, f"L{floor_index} entry wardrobe", bay + 250, 8_250, z, 600, 1_700, 2_200, "timber")
        _block(parts, f"L{floor_index} entry wardrobe", bay + 250, 13_750, z, 600, 1_700, 2_200, "timber")
        for y in (8_150, 13_650):
            _block(parts, f"L{floor_index} shower tray", bay + 4_750, y, z, 950, 1_000, 90, "stone")
            _block(parts, f"L{floor_index} shower screen", bay + 4_700, y, z + 90, 70, 1_050, 2_000, "glass")
            _block(parts, f"L{floor_index} vanity", bay + 3_650, y + 1_500, z, 1_650, 550, 850, "stone")
            _block(parts, f"L{floor_index} WC pan", bay + 3_450, y + 100, z, 800, 850, 400, "interior")


def _stairs(parts, name, x, y, zbase, rise, run, width, steps):
    tread = run / steps
    riser = rise / steps
    for index in range(steps):
        _block(parts, f"{name} tread {index + 1:02d}", x, y + index * tread, zbase + index * riser,
               width, tread + 10, riser + 20, "concrete")


def build_model(include_interiors=True):
    parts = []
    # Continuous concrete floor plates keep the storey heights and facade datum aligned.
    for level, top in zip(LEVELS[:-1], LEVELS[1:]):
        _block(parts, "hotel floor plate", 0, 0, level, WIDTH, DEPTH, 300, "concrete")

    # Public ground floor facade, with storefront bays and full height lobby curtain walls.
    ground_south = [(x, 5_000, 400, 3_800, "glass") for x in (500, 6_500, 12_500, 28_500, 34_500, 40_500)]
    ground_south.append((18_500, 9_000, 0, 4_100, "glass"))
    ground_north = [(x + 400, 4_200, 600, 3_100, "glass") for x in (500, 6_500, 12_500, 28_500, 34_500, 40_500)]
    ground_north.append((18_500, 9_000, 0, 4_100, "glass"))
    ground_z, ground_h = 300, 4_700
    _wall_x(parts, "ground south facade", 0, 0, ground_z, WIDTH, ground_h, 350, ground_south, "stone")
    _wall_x(parts, "ground north facade", 0, DEPTH, ground_z, WIDTH, ground_h, 350, ground_north, "stone")
    side_ground = [(1_200, 3_000, 500, 3_200, "glass"), (9_500, 5_000, 800, 3_300, "glass"), (19_500, 3_000, 500, 3_200, "glass")]
    _wall_y(parts, "ground west facade", 0, 0, ground_z, DEPTH, ground_h, 350, side_ground, "stone")
    _wall_y(parts, "ground east facade", WIDTH, 0, ground_z, DEPTH, ground_h, 350, side_ground, "stone")

    # Ground floor restaurant, lobby, service and wellness partitions are simplified but coordinated.
    if include_interiors:
        for x in (18_000, 28_000):
            _wall_y(parts, "ground core wall", x, 0, ground_z, DEPTH, ground_h, 250,
                    [(9_500, 3_000, 0, ground_h, "door")])
        for x0, y, length, name in ((0, 12_000, 18_000, "ground dining partition"),
                                     (28_000, 12_000, 18_000, "ground lounge partition")):
            _wall_x(parts, name, x0, y, ground_z, length, ground_h, 180,
                    [(7_500, 3_000, 0, ground_h, "door")])
        _block(parts, "reception desk", 23_600, 15_000, ground_z, 3_900, 850, 1_100, "stone")
        for xx in (3_000, 7_000, 12_000, 16_000):
            _block(parts, "dining table", xx, 3_500, ground_z, 1_300, 1_300, 750, "timber")
        for xx in (30_000, 36_500):
            _block(parts, "lounge sofa", xx, 2_000, ground_z, 4_500, 900, 800, "furniture")
        for xx in (500, 11_000):
            _block(parts, "kitchen counter", xx, 18_500, ground_z, 7_000 if xx == 500 else 5_000, 700, 900, "stone")

    # Upper floor slabs and walls match the four elevations and guest floor plans.
    _guest_floor(parts, 2, 5_000, 3_600, include_interiors)
    _guest_floor(parts, 3, 8_600, 3_600, include_interiors)
    _guest_floor(parts, 4, 12_200, 3_600, include_interiors)

    # Stair flights and elevator cores for a legible cutaway-ready interior model.
    if include_interiors:
        for floor_index, (zbase, rise) in enumerate(((300, 4_700), (5_300, 3_300), (8_900, 3_300), (12_500, 3_300)), start=1):
            _stairs(parts, f"stair 1 flight {floor_index}", 18_800, 1_500, zbase, rise, 4_400, 4_000, 18)
            _stairs(parts, f"stair 2 flight {floor_index}", 18_800, 15_100, zbase, rise, 4_400, 4_000, 18)
        for level in range(4):
            for x in (23_500, 26_000):
                _block(parts, "lift shaft enclosure", x, 16_000, 300 + level * 3_600 if level else 300,
                       2_200, 2_400, 3_300 if level else 4_700, "interior")
                _block(parts, "lift door", x + 650, 15_865, 300 + level * 3_600 if level else 300,
                       900, 60, 2_200, "metal")

    # Roof slab, protected parapet, planted roof, PV field and shaded lounge.
    _block(parts, "roof slab", 0, 0, 15_800, WIDTH, DEPTH, 300, "concrete")
    _block(parts, "south parapet", 0, 0, 16_100, WIDTH, 250, 800, "render")
    _block(parts, "north parapet", 0, DEPTH - 250, 16_100, WIDTH, 250, 800, "render")
    _block(parts, "west parapet", 0, 250, 16_100, 250, DEPTH - 500, 800, "render")
    _block(parts, "east parapet", WIDTH - 250, 250, 16_100, 250, DEPTH - 500, 800, "render")
    _block(parts, "green roof substrate", 1_000, 1_000, 16_100, 16_000, 5_000, 220, "green")
    # Screened plant enclosure above the central service core.
    for x, y, w, dep in ((18_000, 8_000, 10_000, 9_500),):
        _block(parts, "roof plant floor", x, y, 16_100, w, dep, 120, "concrete")
        for px, py, pw, pd in ((x, y, w, 180), (x, y + dep - 180, w, 180), (x, y, 180, dep), (x + w - 180, y, 180, dep)):
            _block(parts, "roof plant screen base", px, py, 16_220, pw, pd, 2_000, "metal")
        for fin_x in range(x + 250, x + w - 200, 500):
            _block(parts, "roof plant louver", fin_x, y - 50, 16_300, 60, dep + 100, 1_800, "timber")
        for px in (19_000, 23_000):
            _block(parts, "rooftop mechanical unit", px, 9_000, 16_220, 3_600, 3_200, 1_200, "metal")
        _block(parts, "rooftop mechanical unit", 19_000, 13_000, 16_220, 7_600, 3_500, 1_200, "metal")

    # Photovoltaics on low tilted stands and a pergola over the sea-facing roof lounge.
    for row in range(3):
        for col in range(5):
            x, y = 2_000 + col * 3_100, 3_000 + row * 3_600
            _block(parts, "PV panel", x, y, 16_250, 2_400, 2_600, 80, "pv")
            _block(parts, "PV support", x + 200, y + 200, 16_100, 2_000, 80, 150, "metal")
    for x in range(32_000, 44_001, 3_500):
        for y in (4_000, 12_000):
            _block(parts, "pergola post", x, y, 16_100, 150, 150, 2_700, "timber")
    for y in range(4_000, 12_001, 2_000):
        _block(parts, "pergola beam", 32_000, y, 18_650, 11_000, 120, 140, "timber")
    for x in range(32_000, 43_001, 2_000):
        _block(parts, "pergola rafter", x, 4_000, 18_650, 120, 8_000, 140, "timber")
    _block(parts, "roof lounge deck", 32_000, 4_000, 16_100, 11_000, 8_000, 120, "stone")
    for x in (33_000, 39_000):
        _block(parts, "roof lounge seat", x, 5_500, 16_220, 4_500, 900, 750, "furniture")

    return parts


def exterior_model():
    return build_model(include_interiors=False)


def typical_suite_model(*, cutaway=False):
    """Open-corner suite showing the entry foyer and separate ensuite."""
    parts = []
    wall_h = 2_800
    partition_h = 1_000 if cutaway else wall_h
    wall_door_h = min(2_100, partition_h)
    _block(parts, "suite floor", 0, 0, -180, 6_000, 10_500, 180, "stone")
    # Keep the south and west edges open so the entry sequence and room partitions are visible.
    _wall_y(parts, "suite east wall", 6_000, 0, 0, 10_500, wall_h, 200)
    _wall_x(parts, "suite corridor wall", 0, 10_500, 0, 6_000, partition_h, 200,
            [(1_000, 1_000, 0, wall_door_h, "door")], "render")
    _wall_x(parts, "bedroom / foyer wall", 0, 8_000, 0, 6_000, partition_h, 150,
            [(1_100, 900, 0, wall_door_h, "door")], "interior")
    _wall_y(parts, "foyer / ensuite wall", 3_200, 8_000, 0, 2_500, partition_h, 150,
            [(850, 900, 0, wall_door_h, "door")], "interior")

    # Door leaves shown open into the foyer, bedroom and ensuite to make the sequence legible.
    _block(parts, "suite entry door leaf", 1_000, 9_500, 0, 80, 1_000, 2_100, "timber")
    _block(parts, "bedroom door leaf", 1_100, 7_000, 0, 80, 1_000, 2_100, "timber")
    _block(parts, "ensuite door leaf", 2_300, 8_850, 0, 900, 80, 2_100, "timber")

    # Bedroom furniture and entry wardrobe.
    _block(parts, "king bed", 2_100, 1_500, 0, 1_800, 2_000, 450, "furniture")
    _block(parts, "headboard", 2_000, 3_400, 0, 2_000, 120, 1_000, "timber")
    for x in (1_450, 4_000):
        _block(parts, "bedside table", x, 2_100, 0, 550, 550, 500, "furniture")
    _block(parts, "entry wardrobe", 250, 8_250, 0, 600, 1_700, 2_200, "timber")

    # Ensuite fixtures: clear shower tray, screen, WC and vanity.
    _block(parts, "level entry shower tray", 4_750, 8_150, 0, 950, 1_000, 90, "stone")
    _block(parts, "shower screen", 4_700, 8_150, 90, 70, 1_050, 2_000, "glass")
    _block(parts, "wall hung WC", 3_450, 8_250, 0, 800, 850, 400, "interior")
    _block(parts, "ensuite vanity", 3_650, 9_650, 0, 1_650, 550, 850, "stone")
    _block(parts, "vanity mirror", 3_750, 10_200, 1_000, 1_400, 70, 1_100, "glass")
    return parts


def main():
    out = Path(__file__).resolve().parent
    model = Compound(children=build_model(include_interiors=True), label="Marea Coast Hotel")
    export_step(model, out / "marea-coast-hotel.step")
    export_stl(model, out / "marea-coast-hotel.stl")
    suite = Compound(children=typical_suite_model(), label="Marea Coast Hotel Typical Suite")
    export_step(suite, out / "marea-typical-suite.step")
    export_stl(suite, out / "marea-typical-suite.stl")
    print(f"Exported {len(model.children)} labeled solids to {out}")


if __name__ == "__main__":
    main()
