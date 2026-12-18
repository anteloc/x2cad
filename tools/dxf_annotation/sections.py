"""Name the parts of a prepared DXF and write them as the CO sections of an HP-GL/2 program.

A section is a layer, or part of one: the lines of one meaningful linetype on a generic layer
(center or hidden lines on layer 0), the parts of one named block, or, in a drawing of mechanical
parts, one kind of shape: part outlines, round holes, cutouts and open lines.

A description comes from the settings file, else the layer's own description, else the glossary
of layer names, else the linetype. Block names and text labels found there are added as hints.
"""

import io
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from itertools import pairwise

import ezdxf

from x2cad import ConversionError, write_hpgl
from x2cad.dxf import read_dxf
from x2cad.geometry import Drawing, Fill

from .prepare import DIMENSION, Prepared, dump

# (pattern on the layer name, what the layer holds, kind). The first match wins, so specific
# patterns come first. A "plan" layer shows a building or a process, so the drawing is no part.
# A "part" layer outlines a part and may split by shape. A "view" layer means the drawing has
# projected views, whose outlines are open lines, so nothing splits by shape.
GLOSSARY = [
    (r"DOOR.*WINDOW|WINDOW.*DOOR", "Doors and windows", "plan"),
    (r"TTLB|TITLE|BORDER|FRAME", "Sheet frame and title block", None),
    (r"DIM", "Dimension lines and arrows (dimension text is not plotted)", None),
    (r"SECT", "Section marks", None),
    (r"ANNO|NOTE", "Annotation symbols and text frames", None),
    (r"CONTEXT", "Context: ground lines and flow arrows", None),
    (r"MATERIAL", "Material hatch marks", None),
    (r"GRID", "Column grid lines and bubbles", "plan"),
    (r"CENTER|CENTRE|SMART|AXES", "Center lines", "view"),
    (r"HIDDEN|INVISIBLE|CACHE", "Hidden edges", "view"),
    (r"WALL.*(PRTN|INTR)|PARTITION", "Interior partition walls", "plan"),
    (r"WALL.*EXTR", "Exterior walls", "plan"),
    (r"WALL.*HEAD", "Wall headers over openings", "plan"),
    (r"WALL.*PATT|WALL FILL", "Wall fill areas", "plan"),
    (r"MURO.*CUT", "Walls cut by the plan section", "plan"),
    (r"MURO.*PROJ", "Walls seen beyond the cut", "plan"),
    (r"WALL|MURO", "Walls", "plan"),
    (r"GLAZ|WINDOW", "Windows and glazing", "plan"),
    (r"DOOR|PUERTA|OPENING", "Doors and openings", "plan"),
    (r"STAIR|STRS", "Stairs", "plan"),
    (r"COLS|COLUMN", "Columns", "plan"),
    (r"CHIM", "Chimney or fireplace", "plan"),
    (r"FURN|MOBILIARIO|CASE|SOFT|DINE", "Furniture", "plan"),
    (r"PLMB|FIXT|EQPM|EQUIP", "Fixtures and equipment", "plan"),
    (r"PANEL", "Electrical panels", "plan"),
    (r"TRAY", "Cable trays", "plan"),
    (r"RISER", "Risers", "plan"),
    (r"CABLE", "Cable runs", "plan"),
    (r"LITE|(?<!HIGH)LIGHT", "Light fixtures", "plan"),
    (r"ELEC", "Electrical symbols", "plan"),
    (r"PLNT|PLANT|LANDSCAPE|DECO", "Plants and decoration", "plan"),
    (r"ROAD", "Roads", "plan"),
    (r"WATR", "Water features", "plan"),
    (r"PROP-LINE|PROPERTY", "Property lines", "plan"),
    (r"AREA|ROOM", "Area and room boundaries", "plan"),
    (r"ELEV", "Elevation view", "plan"),
    (r"DETL|DETAIL", "Detail view", None),
    (r"CONSTRUCTION|GUIDES", "Construction geometry", None),
    (r"STRC|STRUCT", "Structure", "plan"),
    (r"ROOF", "Roof", "plan"),
    (r"CORE", "Building core outlines", "plan"),
    (r"OVHD", "Overhead elements above the cut plane", "plan"),
    (r"PISOS", "Floors", "plan"),
    (r"PROYECC", "Projected elements", "plan"),
    (r"RAILING", "Railing", "plan"),
    (r"CHWR", "Chilled water return piping", "plan"),
    (r"CHWS", "Chilled water supply piping", "plan"),
    (r"PIPING|PIPE|PROCESS|HYDRAULICS", "Piping and process lines", "plan"),
    (r"VALVE", "Valves", "plan"),
    (r"DRIVE", "Drives: pumps and motors", "plan"),
    (r"INSTRUMENT", "Instruments and their signal lines", "plan"),
    (r"VESSEL", "Vessels", "plan"),
    (r"CUT", "Cut profile", "part"),
    (r"VISIBLE|OBJECT|GEAR$|SHEET_LAYER|OUTLINE|CONTOUR", "Visible outlines", "part"),
    (r"HATCH|FILL|PATT", "Solid fills and hatch outlines", None),
]  # fmt: skip
# Linetype names that say what their lines are, whatever the layer.
LINETYPES = [
    (r"CENTER|CENTRE|DASHDOT|AXES|CHAIN|ISO04|ISO10", "Center lines"),
    (r"PHANTOM|DIVIDE|ISO05|ISO12", "Phantom lines"),
    (r"HIDDEN|DASH|CACHE|DOT|ISO02", "Hidden or dashed lines"),
]
SHAPES = {  # id: (description, what it counts)
    "outer-profile": ("Part outlines: the closed outer contour of each part", "parts"),
    "round-holes": ("Round holes", "holes"),
    "cutouts": ("Cutouts: closed slots, notches and pockets inside a part", "cutouts"),
    "marks": ("Open lines: text, dimension and center marks drawn as lines", "groups"),
}
SPLITS = {"none", "shape", "type", "block", "linetype"}
ROUND = 0.01  # Largest deviation from a circle, as a fraction of its radius.
TOLERANCE = 0.01  # Points closer than this, in mm, are the same point.
POOL_LIMIT = 3  # More generic layers than this are layers worth keeping apart.
PART_SIZE = 2000  # A drawing longer than this, in mm, is no mechanical part.
HINTS = 3  # Block names and labels to quote in a description.
OPEN_LIMIT = 0.7  # A pool that is mostly open lines holds views, not parts: keep its layers.
# Words in a drawing's labels that say it shows a building or a process, not a part.
PLAN_WORDS = re.compile(
    r"\b(FLOOR|PLAN|ROOM|KITCHEN|BEDROOM|BATH|LIVING|OFFICE|P&ID|PIPING|SCHEMATIC|CIRCUIT)\b",
    re.IGNORECASE,
)


@dataclass
class Settings:
    """What the settings file says about one drawing."""

    units: str | None = None
    kind: str = "auto"  # auto, part or plan
    split: dict[str, str] = field(default_factory=dict)  # Layer -> one of SPLITS
    text: dict[str, str] = field(default_factory=dict)  # Section id -> description
    blocks: dict[str, str] = field(default_factory=dict)  # Block name -> description


@dataclass
class Section:
    id: str
    text: str
    items: list


def plain(text: str) -> str:
    """Printable ASCII without the characters that delimit a CO comment."""
    return re.sub(r'[^ -~]|["{};]', "", text)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "x"


def meaning(layer: str):
    """What the glossary says a layer holds, and its kind."""
    for pattern, text, kind in GLOSSARY:
        if re.search(pattern, layer, re.IGNORECASE):
            return text, kind
    return None, None


def line_meaning(linetype: str) -> str | None:
    for pattern, text in LINETYPES:
        if re.search(pattern, linetype, re.IGNORECASE):
            return text
    return None


def counted(kinds: Counter) -> str:
    def plural(name):
        return name + ("es" if name.endswith(("s", "sh", "ch", "x")) else "s")

    return ", ".join(f"{n} {plural(name)}" for name, n in kinds.most_common(HINTS))


# Geometry: connected outlines, closed or not, round or not, held inside another.


class Grid:
    """Gives points that are within TOLERANCE of one another the same key."""

    def __init__(self):
        self.cells: set[tuple[int, int]] = set()

    def key(self, point) -> tuple[int, int]:
        cx, cy = round(point[0] / TOLERANCE), round(point[1] / TOLERANCE)
        for cell in ((cx + dx, cy + dy) for dx in (0, -1, 1) for dy in (0, -1, 1)):
            if cell in self.cells:
                return cell
        self.cells.add((cx, cy))
        return cx, cy


def components(point_lists) -> list[list[int]]:
    """Group indexes of point lists that share a vertex."""
    parent = list(range(len(point_lists)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    grid, seen = Grid(), {}
    for i, points in enumerate(point_lists):
        for point in points:
            parent[find(i)] = find(seen.setdefault(grid.key(point), i))
    groups: dict[int, list[int]] = {}
    for i in range(len(point_lists)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


def outlines(item) -> list:
    return [item.points] if not isinstance(item, Fill) else list(item.contours)


def box(items):
    points = [p for item in items for ring in outlines(item) for p in ring]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def size(bounds) -> float:
    return (bounds[2] - bounds[0]) * (bounds[3] - bounds[1])


def within(inner, outer) -> bool:
    return (
        inner[0] >= outer[0]
        and inner[1] >= outer[1]
        and inner[2] <= outer[2]
        and inner[3] <= outer[3]
    )


def is_round(items) -> bool:
    """Whether the outline is a circle: points at one radius, joined by short chords."""
    rings = [ring for item in items for ring in outlines(item)]
    points = [p for ring in rings for p in ring]
    if len(points) < 12 or any(isinstance(item, Fill) for item in items):
        return False
    x0, y0, x1, y1 = box(items)
    centre = (x0 + x1) / 2, (y0 + y1) / 2
    radii = [math.dist(p, centre) for p in points]
    mean = sum(radii) / len(radii)
    chord = max(math.dist(a, b) for ring in rings for a, b in pairwise(ring))
    return mean > 0 and max(abs(r - mean) for r in radii) <= ROUND * mean and chord <= 0.8 * mean


def is_closed(items) -> bool:
    """Whether every free end of a stroke meets another stroke."""
    grid, ends = Grid(), Counter()
    for item in items:
        if not isinstance(item, Fill):
            ends.update([grid.key(item.points[0]), grid.key(item.points[-1])])
    # A ring that closes on itself counts its end twice, and a free end only once.
    return all(count >= 2 for count in ends.values())


def split_by_shape(items) -> dict[str, tuple[list, int]]:
    """Sort connected outlines into open lines, holes (closed and held inside a bigger closed
    outline) and part outlines (the other closed ones). Each kind has its items and count."""
    points = [[p for ring in outlines(item) for p in ring] for item in items]
    parts = [[items[i] for i in group] for group in components(points)]
    boxes = [box(part) for part in parts]
    closed = [is_closed(part) for part in parts]
    found: dict[str, tuple[list, int]] = {}
    for i, part in enumerate(parts):
        held = any(
            closed[j] and j != i and within(boxes[i], boxes[j]) and size(boxes[j]) > size(boxes[i])
            for j in range(len(parts))
        )
        if not closed[i]:
            key = "marks"
        elif held:
            key = "round-holes" if is_round(part) else "cutouts"
        else:
            key = "outer-profile"
        group, n = found.get(key, ([], 0))
        found[key] = (group + part, n + 1)
    return {key: found[key] for key in SHAPES if key in found}


# Grouping: which entities form a section.


def sub_key(prepared: Prepared, entity, mode: str, named: set[str]) -> str | None:
    """What sets the entity apart within its layer, for the layer's split modes, joined by +.

    "symbols" is "block" for the blocks that are symbols only, as automatic splits use it.
    """
    handle = entity.dxf.handle
    for part in mode.split("+"):
        if part == "type":
            return f"type:{entity.dxftype()}"
        if part == "linetype":
            name = prepared.linetypes.get(handle, "CONTINUOUS")
            if line_meaning(name):
                return f"linetype:{name}"
        if part in {"block", "symbols"}:
            origin = prepared.blocks.get(handle)
            if origin and origin != DIMENSION and (part == "block" or origin in named):
                return f"block:{origin}"
    return None


def symbols(prepared: Prepared, by_layer: dict[str, list]) -> set[str]:
    """Blocks that are symbols. A block spread over many layers holds a whole view instead."""
    spread: dict[str, set[str]] = {}
    for layer, entities in by_layer.items():
        for entity in entities:
            origin = prepared.blocks.get(entity.dxf.handle)
            if origin and origin != DIMENSION:
                spread.setdefault(origin, set()).add(layer)
    return {name for name, layers in spread.items() if len(layers) <= 2}


def auto_split(prepared: Prepared, entities, generic: bool, named: set[str]) -> str:
    """A generic layer splits off its center and hidden lines, and its symbol blocks."""
    if not generic:
        return "none"
    modes = []
    names = [prepared.linetypes.get(e.dxf.handle, "CONTINUOUS") for e in entities]
    if any(line_meaning(name) for name in names) and len(set(names)) > 1:
        modes.append("linetype")
    origins = [prepared.blocks.get(e.dxf.handle) for e in entities]
    wordy = [o for o in origins if o in named and re.search(r"[A-Za-z]{4}", o)]
    if len(wordy) * 2 >= len(entities):
        modes.append("symbols")
    return "+".join(modes) or "none"


def read_groups(prepared: Prepared, keys: dict[str, tuple]) -> dict[tuple, list]:
    """Plotted items per group, each read from the whole drawing minus everything else."""
    text = dump(prepared.doc).decode(prepared.doc.output_encoding)
    owned: dict[tuple, set[int]] = {}
    for position, entity in enumerate(prepared.doc.modelspace()):  # Handles change on writing.
        owned.setdefault(keys[entity.dxf.handle], set()).add(position)
    result = {}
    for key, positions in owned.items():
        doc = ezdxf.read(io.StringIO(text))
        for position, entity in enumerate(list(doc.modelspace())):
            if position not in positions:
                doc.modelspace().delete_entity(entity)
        try:
            result[key] = read_dxf(dump(doc), prepared.units).items
        except ConversionError:  # Nothing drawable: the layer is hidden, or has empty shapes.
            pass
    return result


# Descriptions.


def labels(found) -> str:
    texts = list(dict.fromkeys(label.text[:30] for label in found))
    return f". Labels: {', '.join(texts[:HINTS])}" if texts else ""


def block_hint(prepared: Prepared, entities, settings: Settings, named: set[str]) -> str:
    names = Counter(prepared.blocks.get(e.dxf.handle) for e in entities)
    names = Counter({n: prepared.inserts[n] for n in names if n in named})
    if not names:
        return ""
    shown = [settings.blocks.get(n, n)[:30] + f" x{c}" for n, c in names.most_common(HINTS)]
    return f". Blocks: {', '.join(shown)}"


def describe(prepared, settings, layer, sub, entities, what, named) -> str:
    kinds = Counter(e.dxftype().lower() for e in entities)
    counts = counted(kinds)
    own = labels(label for label in prepared.labels if label.layer == layer)
    if sub is None:
        head = f"{what} (layer {layer})" if what else f"Layer {layer}"
        return f"{head}: {counts}{block_hint(prepared, entities, settings, named)}{own}"
    kind, name = sub.split(":", 1)
    if kind == "linetype":
        return f"{line_meaning(name)} (layer {layer}, linetype {name}): {counts}"
    if kind == "block":
        head = settings.blocks.get(name, f"Block {name}")
        return f"{head} (layer {layer}): {prepared.inserts[name]} references, {counts}"
    return f"{name.capitalize()} entities (layer {layer}): {counts}"


def layer_meaning(prepared: Prepared, layer: str, entities):
    """The layer's description, else its glossary meaning, else that of its main linetype."""
    if layer in prepared.descriptions:
        return prepared.descriptions[layer], meaning(layer)[1]
    what, kind = meaning(layer)
    if what is None:
        names = Counter(prepared.linetypes.get(e.dxf.handle, "CONTINUOUS") for e in entities)
        what = line_meaning(names.most_common(1)[0][0])
    return what, kind


def unique(result: list[Section]) -> list[Section]:
    seen = Counter()
    for s in result:
        seen[s.id] += 1
        if seen[s.id] > 1:
            s.id = f"{s.id}-{seen[s.id]}"
    return result


def sections(prepared: Prepared, settings: Settings) -> tuple[list[Section], bool]:
    """The drawing's sections in plot order, and whether it was taken as mechanical parts."""
    by_layer: dict[str, list] = {}
    for entity in prepared.doc.modelspace():
        by_layer.setdefault(entity.dxf.layer, []).append(entity)
    meanings = {layer: layer_meaning(prepared, layer, es) for layer, es in by_layer.items()}
    named = symbols(prepared, by_layer)
    keys, members = {}, {}
    for layer, entities in by_layer.items():
        what, kind = meanings[layer]
        generic = what is None or kind == "part"
        mode = settings.split.get(layer) or auto_split(prepared, entities, generic, named)
        for entity in entities:
            key = (layer, sub_key(prepared, entity, mode, named))
            keys[entity.dxf.handle] = key
            members.setdefault(key, []).append(entity)
    groups = read_groups(prepared, keys)
    if not groups:
        raise ConversionError("Nothing in the drawing can be plotted")

    every = [item for items in groups.values() for item in items]
    x0, y0, x1, y1 = box(every)
    plan = any(kind == "plan" for _, kind in meanings.values())
    plan = plan or any(PLAN_WORDS.search(label.text) for label in prepared.labels)
    part = settings.kind == "part" or (
        settings.kind == "auto" and max(x1 - x0, y1 - y0) <= PART_SIZE and not plan
    )
    views = any(kind == "view" for _, kind in meanings.values())
    shaped = [
        layer
        for layer, sub in groups
        if sub is None
        and (
            settings.split.get(layer) == "shape"
            or meanings[layer][1] == "part"
            or (part and meanings[layer][0] is None)
        )
    ]
    explicit = any(settings.split.get(layer) == "shape" for layer in shaped)
    pooling = explicit or (part and not views and len(shaped) <= POOL_LIMIT)
    found = {}
    if pooling:
        pool = [
            item
            for (layer, sub), items in groups.items()
            if sub is None and layer in shaped
            for item in items
        ]
        found = split_by_shape(pool) if pool else {}
        open_lines = len(found.get("marks", ([], 0))[0])
        pooling = explicit or open_lines <= OPEN_LIMIT * len(pool)

    result = []
    for (layer, sub), items in groups.items():
        if pooling and sub is None and layer in shaped:
            continue
        entities = members[(layer, sub)]
        text = describe(prepared, settings, layer, sub, entities, meanings[layer][0], named)
        name = (
            f"layer-{slug(layer)}" if sub is None else f"{slug(layer)}-{slug(sub.split(':', 1)[1])}"
        )
        result.append(Section(name, plain(text), items))
    shapes = []
    if pooling and found:
        bounds = {key: box(items) for key, (items, _) in found.items()}
        homes: dict[str, list] = {}  # A label belongs to the smallest shape section around it.
        for label in prepared.labels:
            point = (label.x, label.y, label.x, label.y)
            around = [
                key for key, b in bounds.items() if label.layer in shaped and within(point, b)
            ]
            if around:
                homes.setdefault(min(around, key=lambda key: size(bounds[key])), []).append(label)
        layers = ", ".join(shaped)
        for key, (items, n) in found.items():
            what, unit = SHAPES[key]
            text = f"{what} (layer {layers}): {n} {unit}{labels(homes.get(key, []))}"
            shapes.append(Section(key, plain(text), items))
    result = unique(shapes + result)
    for s in result:
        if s.id in settings.text:
            s.text = plain(settings.text[s.id])
    return result, part


def annotate(result: list[Section]) -> bytes:
    """The HP-GL/2 program of the sections in order, each after its CO comment."""
    header = re.compile(rb"IN;(?:NP\d+;)?SP1;PA;")
    footer = b"SP0;\n"
    full = write_hpgl(Drawing([item for s in result for item in s.items]))
    head = header.match(full).group()
    body = full[len(head) : -len(footer)]
    out, start, upto = [head + b"\n"], 0, []
    for s in result:
        upto += s.items
        prefix = write_hpgl(Drawing(upto))
        first = header.match(prefix).end()
        end = len(prefix) - first - len(footer)
        assert prefix[first : -len(footer)] == body[:end], "section blocks do not add up"
        out += [f'CO "{s.text} {{#{s.id}}}";\n'.encode(), body[start:end], b"\n"]
        start = end
    return b"".join(out) + footer
