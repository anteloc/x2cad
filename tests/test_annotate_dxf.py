"""tools/annotate_dxf.py on small drawings that have the faults of real DXF files."""

import sys
from pathlib import Path

import pytest

ezdxf = pytest.importorskip("ezdxf")
pytest.importorskip("PIL")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from dxf_annotation.prepare import dump, prepare
from dxf_annotation.preview import drawn
from dxf_annotation.sections import Settings, annotate, sections
from dxf_annotation.settings import dump as dump_settings
from dxf_annotation.settings import load as load_settings

from x2cad import ConversionError, dxf_to_hpgl
from x2cad.sections import Program


def save(doc, path, crlf=False):
    doc.saveas(path)
    if crlf:
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    return path


@pytest.fixture
def plan(tmp_path):
    """A room with a label, two door blocks, a center line and a dimension, saved with CRLF."""
    doc = ezdxf.new("R2010", units=4, setup=True)
    msp = doc.modelspace()
    room = [(0, 0), (4000, 0), (4000, 3000), (0, 3000)]
    msp.add_lwpolyline(room, close=True, dxfattribs={"layer": "A-WALL"})
    msp.add_text("KITCHEN", height=200, dxfattribs={"layer": "A-WALL", "insert": (500, 500)})
    door = doc.blocks.new("DOOR-90")
    door.add_line((0, 0), (900, 0))
    door.add_arc((0, 0), 900, 0, 90)
    for x in (1000, 2500):
        msp.add_blockref("DOOR-90", (x, 0))
    msp.add_line((0, 1500), (4000, 1500), dxfattribs={"linetype": "CENTER"})
    dim = msp.add_linear_dim(base=(0, -500), p1=(0, 0), p2=(4000, 0), dxfattribs={"layer": "DIMS"})
    dim.render()
    return save(doc, tmp_path / "plan.dxf", crlf=True)


@pytest.fixture
def plate(tmp_path):
    """A headerless-unit plate with two round holes, a slot and an open center mark."""
    doc = ezdxf.new("R2010", units=0)
    msp = doc.modelspace()
    msp.add_lwpolyline([(0, 0), (100, 0), (100, 60), (0, 60)], close=True)
    for x in (20, 80):
        msp.add_circle((x, 30), 5)
    msp.add_lwpolyline([(40, 20), (60, 20), (60, 26), (40, 26)], close=True)
    msp.add_line((50, 35), (50, 45))
    return save(doc, tmp_path / "plate.dxf")


def test_crlf_file_keeps_geometry_units_and_labels(plan):
    prepared = prepare(plan)
    assert prepared.declared_units == "mm"
    assert dxf_to_hpgl(dump(prepared.doc), dxf_units=prepared.units)
    assert [label.text for label in prepared.labels] == ["KITCHEN"]
    assert prepared.inserts["DOOR-90"] == 2
    assert prepared.dropped["TEXT"] == 1


def test_sections_come_from_layers_blocks_and_linetypes(plan):
    found, part = sections(prepare(plan), Settings())
    text = {s.id: s.text for s in found}
    assert not part
    assert set(text) == {"layer-a-wall", "0-door-90", "0-center", "layer-dims"}
    assert text["layer-a-wall"].startswith("Walls (layer A-WALL)")
    assert text["layer-a-wall"].endswith("Labels: KITCHEN")
    assert text["0-door-90"].startswith("Block DOOR-90 (layer 0): 2 references")
    assert text["0-center"].startswith("Center lines (layer 0, linetype CENTER)")
    assert text["layer-dims"].startswith("Dimension lines")


def test_annotated_program_draws_the_same_ink(plan):
    prepared = prepare(plan)
    found, _ = sections(prepared, Settings())
    annotated = annotate(found)
    assert drawn(annotated) == drawn(dxf_to_hpgl(dump(prepared.doc), dxf_units=prepared.units))
    assert [s.id for s in Program.read(annotated).sections] == [s.id for s in found]


def test_settings_replace_descriptions_and_splits(plan, tmp_path):
    choice = Settings(split={"0": "none"}, text={"layer-a-wall": "Outer walls"})
    found, _ = sections(prepare(plan), choice)
    text = {s.id: s.text for s in found}
    assert text["layer-a-wall"] == "Outer walls"
    assert "layer-0" in text and "0-door-90" not in text
    path = tmp_path / "settings.toml"
    path.write_text(dump_settings({"plan": choice}))
    assert load_settings(path)["plan"].text == choice.text


def test_unknown_settings_fail(tmp_path):
    path = tmp_path / "settings.toml"
    path.write_text('[drawings.plan]\nsplit = { "0" = "sideways" }\n')
    with pytest.raises(ConversionError, match="sideways"):
        load_settings(path)


def test_part_splits_by_shape_and_assumes_millimeters(plate):
    prepared = prepare(plate)
    assert (prepared.units, prepared.declared_units) == ("mm", None)
    found, part = sections(prepared, Settings())
    assert part
    counts = {s.id: s.text.split(": ")[-1] for s in found}
    assert counts == {
        "outer-profile": "1 parts",
        "round-holes": "2 holes",
        "cutouts": "1 cutouts",
        "marks": "1 groups",
    }
    assert prepare(plate, "in").units == "in"
