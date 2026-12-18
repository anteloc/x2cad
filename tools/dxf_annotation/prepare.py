"""Load a DXF, keep the hints it carries for naming its parts, and reduce it to the 2D geometry
that x2cad plots.

What real-world files need:
- x2cad rejects text, dimensions, pattern hatches, dashed linetypes, 3D data and nested blocks.
  The clean-up replaces or drops each of them, and the result is saved again through ezdxf.
- ezdxf invents $INSUNITS=6 for a headerless file, so the declared units come from the raw header.
- Legacy and damaged files need ezdxf's recover loader.

The hints are what the clean-up would otherwise throw away: the block each entity came from, its
linetype, the text labels and the layer descriptions.
"""

import io
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import ezdxf
from ezdxf import recover, units
from ezdxf.filemanagement import dxf_stream_info
from ezdxf.math import Z_AXIS
from ezdxf.upright import upright_all

from x2cad import ConversionError
from x2cad.dxf import read_dxf

PLOTTED = {
    "LINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE", "LWPOLYLINE", "POLYLINE", "SOLID", "TRACE", "HATCH"
}  # fmt: skip
SIMPLE = {"LINE", "ARC", "CIRCLE"}  # Always plottable once upright, so they skip the probe.
TEXTS = {"TEXT", "MTEXT", "ATTRIB"}
DECLARED = {1: "in", 2: "ft", 4: "mm", 5: "cm", 6: "m"}
MM_PER_UNIT = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4, "ft": 304.8}
DIMENSION = "*dimension"  # The origin of the lines and arrows of an exploded dimension.


@dataclass(frozen=True)
class Label:
    text: str
    layer: str
    x: float  # Millimeters, like the plotted items.
    y: float
    height: float


@dataclass
class Prepared:
    doc: ezdxf.document.Drawing
    units: str
    declared_units: str | None
    dropped: Counter
    blocks: dict[str, str] = field(default_factory=dict)  # Entity handle -> innermost named block.
    inserts: Counter = field(default_factory=Counter)  # Block name -> references exploded.
    linetypes: dict[str, str] = field(default_factory=dict)  # Entity handle -> linetype it had.
    labels: list[Label] = field(default_factory=list)
    descriptions: dict[str, str] = field(default_factory=dict)  # Layer -> its description.


def dump(doc) -> bytes:
    stream = io.StringIO()
    doc.write(stream)
    return stream.getvalue().encode(doc.output_encoding)


def ascii_text(text: str) -> str:
    """Text as plain ASCII words: accents dropped, ² as 2, whitespace collapsed."""
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return " ".join(plain.split())


def declared_units(raw: bytes) -> str | None:
    """The units in the file's own header, read past CRLF line endings."""
    text = raw.removeprefix(b"\xef\xbb\xbf").replace(b"\r\n", b"\n").decode("latin1")
    try:
        info = dxf_stream_info(io.StringIO(text))
    except (ezdxf.DXFError, ValueError):
        return None
    return DECLARED.get(info.insert_units)


def load(path: Path):
    try:
        return ezdxf.readfile(path)
    except (ezdxf.DXFError, LookupError, ValueError):  # Legacy and damaged files
        return recover.readfile(path)[0]


def explode(prepared: Prepared):
    """Replace blocks and dimensions by their parts, a level at a time, noting each part's block."""
    msp, blocks = prepared.doc.modelspace(), prepared.blocks
    for _ in range(5):
        for entity in list(msp):
            kind = entity.dxftype()
            try:
                if kind == "INSERT":
                    name, layer = entity.dxf.name, entity.dxf.layer
                    named = not name.startswith("*")  # Anonymous blocks have no useful name.
                    origin = blocks.get(entity.dxf.handle)
                    if named and origin != DIMENSION:  # Arrowheads stay part of their dimension.
                        origin = name
                        prepared.inserts[name] += 1
                    for part in entity.explode():
                        if part.dxf.layer == "0":  # As in AutoCAD, layer 0 takes the insert's.
                            part.dxf.layer = layer
                        if origin:
                            blocks[part.dxf.handle] = origin
                elif kind == "DIMENSION":
                    for part in entity.virtual_entities():
                        if part.dxf.layer == "0":
                            part.dxf.layer = entity.dxf.layer
                        msp.add_entity(part)
                        blocks[part.dxf.handle] = DIMENSION
                    msp.delete_entity(entity)
            except (ezdxf.DXFError, LookupError, ValueError, TypeError):
                msp.delete_entity(entity)
                prepared.dropped[kind] += 1


def linetype(doc, entity) -> str:
    """The linetype the entity is drawn with, as its own or its layer's."""
    name = entity.dxf.get("linetype", "BYLAYER")
    if name.upper() == "BYLAYER" and entity.dxf.layer in doc.layers:
        name = doc.layers.get(entity.dxf.layer).dxf.get("linetype", "CONTINUOUS")
    return "CONTINUOUS" if name.upper() in {"BYLAYER", "BYBLOCK"} else name


def keep_label(prepared: Prepared, entity, scale: float):
    if prepared.blocks.get(entity.dxf.handle) == DIMENSION:
        return  # Measured values say nothing about what is drawn.
    text = ascii_text(entity.plain_text())
    if not re.search(r"[A-Za-z].*[A-Za-z]", text):
        return
    at = entity.dxf.insert
    height = entity.dxf.get("char_height" if entity.dxftype() == "MTEXT" else "height", 0)
    prepared.labels.append(
        Label(text, entity.dxf.layer, at.x * scale, at.y * scale, height * scale)
    )


def style(entity) -> dict:
    keys = ("layer", "color", "true_color", "lineweight")
    return {key: entity.dxf.get(key) for key in keys if entity.dxf.hasattr(key)}


def flatten(prepared: Prepared, scale: float):
    """Keep what x2cad plots, as flat continuous lines of zero width."""
    doc = prepared.doc
    msp = doc.modelspace()
    for entity in list(msp):
        kind = entity.dxftype()
        if kind in TEXTS:
            keep_label(prepared, entity, scale)
        pattern = kind == "HATCH" and (not entity.dxf.solid_fill or entity.gradient)
        if kind not in PLOTTED or pattern:
            msp.delete_entity(entity)
            prepared.dropped[f"pattern {kind}" if pattern else kind] += 1
            continue
        prepared.linetypes[entity.dxf.handle] = linetype(doc, entity)
        entity.dxf.linetype = "CONTINUOUS"
        entity.dxf.discard("thickness")
        if kind == "LINE":
            entity.dxf.start = entity.dxf.start.replace(z=0)
            entity.dxf.end = entity.dxf.end.replace(z=0)
            entity.dxf.extrusion = Z_AXIS  # A line's points are WCS, whatever its extrusion.
        elif kind == "LWPOLYLINE" and entity.has_width:
            entity.dxf.const_width = 0
            points = [(x, y, 0, 0, bulge) for x, y, _, _, bulge in entity.get_points("xyseb")]
            entity.set_points(points, format="xyseb")
        elif kind == "POLYLINE" and entity.is_2d_polyline:
            entity.dxf.default_start_width = entity.dxf.default_end_width = 0
            for vertex in entity.vertices:
                vertex.dxf.start_width = vertex.dxf.end_width = 0
            entity.dxf.flags &= ~6  # Curve-fit flags: keep the vertices, skip the fitting.
        elif kind == "POLYLINE":  # A 3D polyline becomes a flat one. A mesh has no outline.
            if entity.is_3d_polyline:
                points = [point.vec2 for point in entity.points()]
                flat = msp.add_lwpolyline(points, close=entity.is_closed, dxfattribs=style(entity))
                for notes in (prepared.blocks, prepared.linetypes):
                    if entity.dxf.handle in notes:
                        notes[flat.dxf.handle] = notes[entity.dxf.handle]
            else:
                prepared.dropped[kind] += 1
            msp.delete_entity(entity)


def plottable(entity) -> bool:
    """Whether x2cad accepts the entity, tried on its own."""
    probe = ezdxf.new("R2010", units=units.MM)
    probe.modelspace().add_entity(entity.copy())
    try:
        read_dxf(dump(probe), "mm")
    except ConversionError:
        return False
    return True


def drop_unplottable(prepared: Prepared):
    msp = prepared.doc.modelspace()
    for entity in list(msp):
        kind = entity.dxftype()
        tilted = (
            kind in SIMPLE and entity.dxf.hasattr("extrusion") and entity.dxf.extrusion != Z_AXIS
        )
        if (kind not in SIMPLE or tilted) and not plottable(entity):
            msp.delete_entity(entity)
            prepared.dropped[f"unplottable {kind}"] += 1


def prepare(path: Path, units_override: str | None = None) -> Prepared:
    """Clean the DXF for x2cad. Units: the override, else the header's, else millimeters."""
    declared = declared_units(path.read_bytes())
    doc = load(path)
    prepared = Prepared(doc, units_override or declared or "mm", declared, Counter())
    prepared.descriptions = {
        layer.dxf.name: ascii_text(layer.description) for layer in doc.layers if layer.description
    }
    explode(prepared)
    flatten(prepared, MM_PER_UNIT[prepared.units])
    upright_all(doc.modelspace())
    drop_unplottable(prepared)
    for layer in doc.layers:
        layer.dxf.linetype = "CONTINUOUS"
    return prepared
