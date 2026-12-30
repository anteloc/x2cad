"""Model-space DXF exchange in physical millimeters."""

from io import StringIO
from itertools import pairwise

import pytest

from x2cad import ConversionError, UnsupportedFeatureError, dxf_to_hpgl, hpgl_to_dxf
from x2cad.hpgl import read_hpgl
from x2cad.sections import Program

ezdxf = pytest.importorskip("ezdxf")
pytest.importorskip("PIL")
from x2cad.dxf import load_dxf


def encode(doc):
    output = StringIO()
    doc.write(output)
    return output.getvalue().encode(doc.output_encoding)


# ENTITIES only, so a reader that synthesizes a HEADER can invent drawing units.
MINIMAL = b"0\nSECTION\n2\nENTITIES\n0\nLINE\n8\nProfile\n10\n-1\n20\n0\n11\n2\n21\n1\n0\nENDSEC\n0\nEOF\n"


@pytest.mark.parametrize("data", [MINIMAL, encode(ezdxf.new(units=0))])
def test_unspecified_units_require_override(data):
    with pytest.raises(ConversionError, match="--dxf-units"):
        load_dxf(data)
    assert load_dxf(data, "mm")[1] == 1


@pytest.mark.parametrize(
    "code,name,mm", [(1, "in", 25.4), (2, "ft", 304.8), (4, "mm", 1), (5, "cm", 10), (6, "m", 1000)]
)
def test_header_units_and_override(code, name, mm):
    data = encode(ezdxf.new("R2010", units=code))
    assert load_dxf(data)[1] == mm
    assert load_dxf(MINIMAL, name)[1] == mm
    assert load_dxf(data, "cm")[1] == 10


@pytest.mark.parametrize("newline", [b"\r\n", b"\r"])
def test_windows_and_classic_mac_line_endings_keep_geometry_and_units(newline):
    doc = ezdxf.new("R2010", units=5)
    doc.modelspace().add_line((1, 2), (4, 5))
    data = encode(doc).replace(b"\n", newline)
    assert load_dxf(data)[1] == 10
    assert read_hpgl(dxf_to_hpgl(data)).strokes == [((10, 20), (40, 50))]


@pytest.mark.parametrize("data", [b"", b"not DXF", MINIMAL[:-6], b"AutoCAD Binary DXF\r\n\x1a\x00"])
def test_malformed_or_binary_input_fails(data):
    with pytest.raises(ConversionError, match="DXF"):
        load_dxf(data, "mm")


def test_unknown_units_fail():
    with pytest.raises(ConversionError, match="units"):
        load_dxf(MINIMAL, "cubits")


def test_binary_profile_is_explicitly_unsupported():
    with pytest.raises(UnsupportedFeatureError, match="Binary"):
        load_dxf(b"AutoCAD Binary DXF\r\n\x1a\x00")


def decode(data):
    doc = ezdxf.read(StringIO(data.decode()))
    audit = doc.audit()
    assert not audit.errors and not audit.fixes
    return doc


def test_dxf_line_round_trip_keeps_negative_origin_and_units():
    plot = dxf_to_hpgl(MINIMAL, dxf_units="in")
    assert b"PU-1016,0;PD2032,1016;" in plot
    doc = decode(hpgl_to_dxf(plot))
    assert doc.dxfversion == "AC1024" and doc.units == 4
    (line,) = doc.modelspace()
    assert line.dxftype() == "LINE"
    assert tuple(line.dxf.start) == pytest.approx((-25.4, 0, 0))
    assert tuple(line.dxf.end) == pytest.approx((50.8, 25.4, 0))


@pytest.mark.parametrize("legacy", [False, True])
def test_closed_polylines_and_paper_space(legacy):
    doc = ezdxf.new("R2010", units=4)
    add = doc.modelspace().add_polyline2d if legacy else doc.modelspace().add_lwpolyline
    add([(1, 2), (4, 2), (4, 5)], close=True)
    doc.paperspace().add_line((0, 0), (100, 100))
    plot = dxf_to_hpgl(encode(doc))
    assert read_hpgl(plot).strokes == [((1, 2), (4, 2), (4, 5), (1, 2))]
    (poly,) = decode(hpgl_to_dxf(plot)).modelspace()
    assert poly.dxftype() == "LWPOLYLINE" and poly.closed
    assert len(poly) == 3


def test_explicit_page_clips_segments_without_joining_across_gap():
    doc = ezdxf.new(units=4)
    doc.modelspace().add_lwpolyline([(-2, 1), (4, 1), (4, 2), (-2, 2)])
    plot = dxf_to_hpgl(encode(doc), page_size_mm=(3, 3))
    assert read_hpgl(plot).strokes == [((0, 1), (3, 1)), ((3, 2), (0, 2))]
    (line,) = decode(hpgl_to_dxf(b"SP1;PU-40,40;PD200,40;", page_size_mm=(3, 3))).modelspace()
    assert (line.dxf.start.x, line.dxf.end.x) == (0, 3)


def test_unsupported_entity_identifies_layer_and_preserves_output(tmp_path):
    from x2cad.cli import main

    doc = ezdxf.new(units=4)
    doc.modelspace().add_line((0, 0), (1, 2))
    doc.modelspace().add_text("Visible", dxfattribs={"layer": "Notes"})
    data = encode(doc)
    with pytest.raises(UnsupportedFeatureError, match="TEXT.*Notes"):
        dxf_to_hpgl(data)
    path, out = tmp_path / "test.dxf", tmp_path / "test.hgl"
    path.write_bytes(data)
    out.write_bytes(b"keep")
    with pytest.raises(SystemExit):
        main(["to-hpgl", str(path), "-o", str(out)])
    assert out.read_bytes() == b"keep"


def test_cli_both_directions_uppercase_and_unit_override(tmp_path):
    from x2cad.cli import main

    source, hpgl, target = tmp_path / "in.DXF", tmp_path / "out.plt", tmp_path / "out.dxf"
    source.write_bytes(MINIMAL)
    main(["to-hpgl", str(source), "-o", str(hpgl), "--dxf-units", "cm"])
    assert read_hpgl(hpgl.read_bytes()).strokes == [((-10, 0), (20, 10))]
    main(["to-dxf", str(hpgl), "-o", str(target)])
    assert decode(target.read_bytes()).units == 4
    for cmd in ["to-svg", "to-dxf"]:
        with pytest.raises(SystemExit):
            main([cmd, str(source), "-o", str(target)])


@pytest.mark.parametrize("start,end", [((0, 0, 1), (0, 1, 2)), ((0, 0, 0), (1, 1, 1))])
def test_no_projection_of_3d_lines(start, end):
    doc = ezdxf.new(units=4)
    doc.modelspace().add_line(start, end)
    with pytest.raises(UnsupportedFeatureError, match="3D"):
        dxf_to_hpgl(encode(doc))


@pytest.mark.parametrize("legacy", [False, True])
@pytest.mark.parametrize("bulge, apex", [(1, -5), (-1, 5)])
def test_bulges_keep_traversal_and_close(legacy, bulge, apex):
    doc = ezdxf.new(units=4)
    if legacy:
        poly = doc.modelspace().add_polyline2d([(0, 0), (10, 0), (10, 10)], close=True)
        poly.vertices[0].dxf.bulge = bulge
    else:
        doc.modelspace().add_lwpolyline(
            [(0, 0, bulge), (10, 0, 0), (10, 10, 0)], format="xyb", close=True
        )
    (path,) = read_hpgl(dxf_to_hpgl(encode(doc))).strokes
    assert path[0] == path[-1] == (0, 0)
    assert path[-3:-1] == ((10, 0), (10, 10))
    assert min(abs(y - apex) for x, y in path[:-2]) < 0.035


def test_circular_geometry_in_inches_and_reverse_normal():
    import math

    from x2cad.dxf import read_dxf

    doc = ezdxf.new(units=1)
    model = doc.modelspace()
    model.add_circle((0, 0), 2)
    model.add_arc((2, 0), 1, 0, 90, dxfattribs={"extrusion": (0, 0, -1)})
    circle, arc = read_dxf(encode(doc)).strokes
    assert circle[0] == circle[-1]
    for a, b in pairwise(circle):
        assert 50.8 - math.hypot((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) <= 0.02
    assert arc[0] == pytest.approx((-76.2, 0))
    assert arc[-1] == pytest.approx((-50.8, 25.4))


def test_ellipse_and_spline():
    doc = ezdxf.new(units=4)
    model = doc.modelspace()
    model.add_ellipse((10, 10), major_axis=(4, 0), ratio=0.5)
    model.add_spline([(0, 0), (2, 2), (4, 0)])
    ellipse, spline = read_hpgl(dxf_to_hpgl(encode(doc))).strokes
    assert ellipse[0] == ellipse[-1] == (14, 10)
    assert max(y for x, y in ellipse) == 12
    assert spline[0] == (0, 0) and spline[-1] == (4, 0)
    assert max(y for x, y in spline) == pytest.approx(2, abs=0.03)


def test_tilted_extrusion_and_wide_paths_rejected():
    doc = ezdxf.new(units=4)
    circle = doc.modelspace().add_circle((0, 0), 1, dxfattribs={"extrusion": (1, 0, 1)})
    with pytest.raises(UnsupportedFeatureError, match="CIRCLE.*3D"):
        dxf_to_hpgl(encode(doc))
    doc.modelspace().delete_entity(circle)
    doc.modelspace().add_lwpolyline([(0, 0), (1, 1)], dxfattribs={"const_width": 1})
    with pytest.raises(UnsupportedFeatureError, match="width"):
        dxf_to_hpgl(encode(doc))


def test_color_weights_and_visibility_are_resolved_in_plot_order():
    doc = ezdxf.new(units=1)
    doc.layers.add("Profile", color=1, lineweight=50)
    doc.layers.add("Hidden").off()
    doc.layers.add("Cold").freeze()
    doc.layers.add("NoPlot").dxf.plot = 0
    m = doc.modelspace()
    for layer in ("Hidden", "Cold", "NoPlot"):
        m.add_text("excluded", dxfattribs={"layer": layer})
    m.add_line((0, 0), (0, 1), dxfattribs={"invisible": 1})
    m.add_line((0, 1), (1, 1), dxfattribs={"layer": "Profile"})
    m.add_line(
        (1, 1), (2, 2), dxfattribs={"layer": "Profile", "color": 5, "lineweight": 13}
    ).rgb = (23, 77, 124)
    m.add_line((2, 2), (3, 3), dxfattribs={"color": 7})
    lines = read_hpgl(dxf_to_hpgl(encode(doc))).items
    assert [t.pen.rgb for t in lines] == [(255, 0, 0), (23, 77, 124), (0, 0, 0)]
    assert [t.pen.width for t in lines] == [0.5, 0.13, 0.25]
    assert read_hpgl(dxf_to_hpgl(MINIMAL, dxf_units="mm")).items[0].pen.rgb == (0, 0, 0)


def test_pen_layer_ids_round_trip_color_changes_and_standard_widths():
    data = b"SP5;PW0.18;PU40,40;PD80,40;PU;PC5,34,56,78;PW0.7;PU80,80;PD40,80;PU;SP2;PD40,200;"
    exported = hpgl_to_dxf(data)
    lines = list(decode(exported).modelspace())
    assert [e.dxf.layer for e in lines] == ["PEN_005", "PEN_005", "PEN_002"]
    assert [e.rgb for e in lines] == [(0, 0, 255), (34, 56, 78), (255, 0, 0)]
    assert [e.dxf.lineweight for e in lines] == [18, 70, 70]
    assert read_hpgl(dxf_to_hpgl(exported)).items == read_hpgl(data).items


def test_scale_writes_the_real_size_of_what_is_drawn():
    # 10 x 5 mm on the sheet, at 1:20, with a filled square and a dot.
    data = b"SP1;PW.5;PU400,200;PD800,400;PU0,0;PM0;PD40,0,40,40,0,40;PM2;FP;PU80,80;PD;PU;"
    sheet, real = (decode(hpgl_to_dxf(data, scale=scale)).modelspace() for scale in (1, 1 / 20))
    line, square, dot = real
    assert (line.dxf.start, line.dxf.end) == ((200, 100), (400, 200))
    assert line.dxf.lineweight == sheet[0].dxf.lineweight == 50
    assert max(square.paths[0].vertices)[:2] == (20, 20)
    assert dot.paths[0].edges[0].radius == pytest.approx(5)  # Half the pen, at the same scale.
    for scale in (0, -1, float("inf")):
        with pytest.raises(ConversionError, match="positive"):
            hpgl_to_dxf(data, scale=scale)


def test_sections_can_have_layers():
    data = (
        b'SP2;PD40,0;PU;CO "Door {#door}";PC2,34,56,78;PU0,40;PD40,40;PU;'
        b'CO "Glass pane";PU0,80;PD40,80;PU;SP1;PU0,120;PD40,120;PU;'
    )
    lines = list(decode(hpgl_to_dxf(data, layers="sections")).modelspace())
    assert [e.dxf.layer for e in lines] == ["PEN_002", "door", "glass-pane", "glass-pane"]
    assert [e.rgb for e in lines] == [(255, 0, 0), (34, 56, 78), (34, 56, 78), (0, 0, 0)]
    assert [e.dxf.layer for e in decode(hpgl_to_dxf(data)).modelspace()][-1] == "PEN_001"
    with pytest.raises(ConversionError, match="CO comments"):
        hpgl_to_dxf(b"SP1;PD40,40;", layers="sections")
    with pytest.raises(ConversionError, match="pens or sections"):
        hpgl_to_dxf(data, layers="colors")


@pytest.mark.parametrize("name", ["house", "cad-bracket", "drafting"])
def test_the_sections_draw_what_the_whole_file_draws(fixtures, name):
    data = (fixtures / f"drawings/{name}.hgl").read_bytes()
    assert [item for _, item in Program.read(data).drawn()] == read_hpgl(data).items


def test_nonstandard_width_is_reported_once_and_rounded():
    with pytest.warns(UserWarning, match="0.47.*0.5") as caught:
        doc = decode(hpgl_to_dxf(b"SP1;PW.47;PD40,40;PU;PD80,80;"))
    assert len(caught) == 1
    assert [e.dxf.lineweight for e in doc.modelspace()] == [50, 50]


def test_transparent_and_complex_strokes_rejected():
    doc = ezdxf.new(units=4, setup=True)
    line = doc.modelspace().add_line((1, 2), (10, 20))
    line.transparency = 0.4
    with pytest.raises(UnsupportedFeatureError, match="transparency"):
        dxf_to_hpgl(encode(doc))
    line.transparency = 0
    doc.linetypes.add("GAS", pattern='A,.5,-.2,["GAS",STANDARD,S=.1],-.2', length=0.9)
    line.dxf.linetype = "GAS"
    with pytest.raises(UnsupportedFeatureError, match="linetype"):
        dxf_to_hpgl(encode(doc))


def test_block_transform_and_inheritance():
    doc = ezdxf.new(units=4)
    doc.layers.add("Part", color=1, lineweight=50)
    b = doc.blocks.new("bolt", base_point=(1, 1))
    b.add_line((1, 1), (3, 1), dxfattribs={"color": 0, "lineweight": -2})
    b.add_line((2, 2), (4, 2))
    doc.modelspace().add_blockref(
        "bolt",
        (10, 5),
        dxfattribs={
            "layer": "Part",
            "color": 5,
            "rotation": 90,
            "xscale": 2,
            "yscale": 2,
            "lineweight": 18,
        },
    )
    a, b = read_hpgl(dxf_to_hpgl(encode(doc))).items
    assert a.points == ((10, 5), (10, 9)) and b.points == ((8, 7), (8, 11))
    assert a.pen.rgb == (0, 0, 255) and a.pen.width == 0.18
    assert b.pen.rgb == (255, 0, 0) and b.pen.width == 0.5


@pytest.mark.parametrize("kind", ["nested", "array", "nonuniform", "missing"])
def test_unsupported_block_refs_are_not_partially_exported(kind):
    doc = ezdxf.new(units=4)
    part = doc.blocks.new("Block")
    part.add_line((0, 0), (2, 3))
    if kind == "nested":
        part.add_blockref("Block", (1, 2))
    ref = doc.modelspace().add_blockref("Missing" if kind == "missing" else "Block", (1, 1))
    if kind == "array":
        ref.grid((2, 2), (10, 10))
    if kind == "nonuniform":
        ref.dxf.xscale = 2
    with pytest.raises(UnsupportedFeatureError, match="INSERT"):
        dxf_to_hpgl(encode(doc))


def test_hatch_hole_and_circular_edge_are_preserved_and_clippable():
    doc = ezdxf.new(units=4)
    hatch = doc.modelspace().add_hatch(color=1)
    hatch.paths.add_polyline_path([(0, 0), (10, 0), (10, 10), (0, 10)], is_closed=True)
    hatch.paths.add_edge_path(flags=0).add_arc((5, 5), 2, 0, 360, ccw=False)
    data = encode(doc)
    plot = dxf_to_hpgl(data)
    assert b"FP0;" in plot
    (area,) = read_hpgl(plot).items
    assert area.pen.rgb == (255, 0, 0) and len(area.contours) == 2
    assert read_hpgl(dxf_to_hpgl(data, page_size_mm=(4, 4))).ink_frame().width == 4
    lines = read_hpgl(dxf_to_hpgl(data, hatch_spacing_mm=1)).strokes
    mid = sorted(sorted((a[0], b[0])) for a, b in lines if a[1] == b[1] == 5)
    assert len(mid) == 2
    assert mid[0] == pytest.approx((0, 3), abs=0.025)
    assert mid[1] == pytest.approx((7, 10), abs=0.025)


def test_hatch_bulge_and_solid_triangle():
    doc = ezdxf.new(units=4)
    hatch = doc.modelspace().add_hatch()
    hatch.paths.add_polyline_path([(0, 0, 1), (10, 0, 0)], is_closed=True)
    doc.modelspace().add_solid([(0, 0), (2, 2), (4, 0)])
    a, b = read_hpgl(dxf_to_hpgl(encode(doc))).items
    assert min(y for x, y in a.contours[0]) == pytest.approx(-5, abs=0.025)
    assert set(b.contours[0]) == {(0, 0), (2, 2), (4, 0)}


@pytest.mark.parametrize("command,loops", [(b"FP1;", 1), (b"FP0;", 2)])
def test_hatch_export_resolves_nonzero_and_even_odd(command, loops):
    plot = (
        b"SP2;PU0,0;PM0;PD400,0,400,400,0,400;PM1;PU100,100;PD300,100,300,300,100,300;PM2;"
        + command
    )
    data = hpgl_to_dxf(plot)
    (hatch,) = decode(data).modelspace()
    assert hatch.dxftype() == "HATCH" and hatch.dxf.solid_fill
    assert len(hatch.paths) == loops
    assert hatch.rgb == (255, 0, 0)
    assert len(read_hpgl(dxf_to_hpgl(data)).items[0].contours) == loops


def test_label_dots_and_dashes_survive_as_geometry():
    data = hpgl_to_dxf(b"SP1;PW.5;PU40,40;PD;PU;PU80,80;LBBO\x03;PU40,400;LT2,2,1;PD440,400;")
    model = decode(data).modelspace()
    assert len(model.query("HATCH")) >= 2 and len(model.query("LINE")) == 5
    output = read_hpgl(dxf_to_hpgl(data))
    assert len(output.strokes) == 5
    assert output.ink_frame().x == pytest.approx(0.75)


def test_pattern_fill_rejected():
    doc = ezdxf.new(units=4)
    hatch = doc.modelspace().add_hatch()
    hatch.set_pattern_fill("ANSI31")
    hatch.paths.add_polyline_path([(0, 0), (4, 0), (4, 2)], is_closed=True)
    with pytest.raises(UnsupportedFeatureError, match="HATCH.*pattern"):
        dxf_to_hpgl(encode(doc))


@pytest.mark.parametrize(
    "old,new", [(b"Profile", b"bad<:>"), (b"11\n2\n21\n1\n", b""), (b"10\n-1", b"10\nNaN")]
)
def test_bad_layer_or_incomplete_line_gives_conversion_error(old, new):
    with pytest.raises(ConversionError):
        dxf_to_hpgl(MINIMAL.replace(old, new), dxf_units="mm")


def test_viewport_frames_offset_ink_without_changing_cad_origin():
    doc = decode(hpgl_to_dxf(b"SP1;PU4000,4000;PD4400,4800;"))
    view = doc.viewports.get("*Active")[0]
    assert tuple(view.dxf.center)[:2] == pytest.approx((105, 110))
    assert view.dxf.height > 20
    assert doc.header["$EXTMIN"][0] == pytest.approx(99.825)
    assert doc.header["$EXTMAX"][1] == pytest.approx(120.175)


def test_openscad_drawing_world_extents_and_round_trip(fixtures):
    original = (fixtures / "drawings/plate.dxf").read_bytes()
    with pytest.raises(ConversionError, match="--dxf-units"):
        dxf_to_hpgl(original)
    plot = dxf_to_hpgl(original, dxf_units="mm")
    strokes = read_hpgl(plot).strokes
    assert len(strokes) == 680
    xs, ys = zip(*(point for stroke in strokes for point in stroke))
    assert (min(xs), min(ys), max(xs), max(ys)) == (-50, -30, 50, 30)
    assert read_hpgl(dxf_to_hpgl(hpgl_to_dxf(plot))).strokes == strokes


@pytest.mark.filterwarnings("ignore:Rounded DXF lineweights")
def test_every_hpgl_drawing_survives_dxf_audit_and_reimport(fixtures):
    drawings = (fixtures / "drawings").rglob("*.hgl", case_sensitive=False)
    for path in [fixtures / "Tiger.hgl", *sorted(drawings)]:
        page = (100, 60) if path.stem == "alpine-lake" else None
        data = hpgl_to_dxf(path.read_bytes(), page_size_mm=page)
        doc = decode(data)
        assert len(doc.modelspace()), path.name
        assert dxf_to_hpgl(data).endswith(b"SP0;\n"), path.name


@pytest.mark.parametrize("release", ["R12", "R2000", "R2004", "R2007", "R2010", "R2013", "R2018"])
def test_ascii_dxf_versions_and_legacy_codepages(release):
    doc = ezdxf.new(release, units=4)
    doc.layers.add("Pièce", color=1)
    doc.modelspace().add_line((1, 2), (4, 5), dxfattribs={"layer": "Pièce"})
    data = encode(doc)
    plot = dxf_to_hpgl(data, dxf_units="mm" if release == "R12" else None)
    (line,) = read_hpgl(plot).items
    assert line.points == ((1, 2), (4, 5)) and line.pen.rgb == (255, 0, 0)


def test_closed_curve_in_block_uses_final_size_and_explicit_negative_page_clip():
    doc = ezdxf.new(units=4)
    b = doc.blocks.new("B")
    b.add_circle((0, 0), 1)
    doc.modelspace().add_blockref("B", (0, 0), dxfattribs={"xscale": 5, "yscale": 5})
    clipped = read_hpgl(dxf_to_hpgl(encode(doc), page_size_mm=(10, 10)))
    (arc,) = clipped.strokes
    assert arc[0] == (5, 0) and arc[-1] == (0, 5)
    assert all(0 <= x <= 5 and 0 <= y <= 5 for x, y in arc)


def test_reserved_colors_exhausted_dxf_diagnostic():
    doc = ezdxf.new(units=4)
    for i in range(256):
        doc.modelspace().add_line((i, 1), (i, 2)).rgb = (0, 1, i)
    with pytest.raises(UnsupportedFeatureError, match="255 plotter pens"):
        dxf_to_hpgl(encode(doc))


def test_simple_dashes_use_entity_and_document_scale():
    doc = ezdxf.new(units=4)
    doc.linetypes.add("DASHED", pattern=[3, 2, -1])
    doc.header["$LTSCALE"] = 2
    doc.modelspace().add_line((0, 0), (30, 0), dxfattribs={"linetype": "DASHED", "ltscale": 2})
    items = read_hpgl(dxf_to_hpgl(encode(doc))).items
    assert [i.points for i in items] == [((0, 0), (8, 0)), ((12, 0), (20, 0)), ((24, 0), (30, 0))]


@pytest.mark.parametrize("kind", ["solid", "trace"])
def test_nonplanar_fills_are_rejected(kind):
    doc = ezdxf.new(units=4)
    getattr(doc.modelspace(), f"add_{kind}")([(0, 0, 0), (10, 0, 1), (10, 10, 0)])
    with pytest.raises(UnsupportedFeatureError, match="varying elevation"):
        dxf_to_hpgl(encode(doc))


@pytest.mark.parametrize("flag,second", [(0, 4), (128, 6)])
def test_polyline_linetype_restart(flag, second):
    from x2cad.dxf import read_dxf

    doc = ezdxf.new(units=4)
    doc.linetypes.add("DASHED", pattern=[6, 3, -3])
    doc.modelspace().add_lwpolyline(
        [(0, 0), (4, 0), (10, 0)], dxfattribs={"flags": flag, "linetype": "DASHED"}
    )
    assert read_dxf(encode(doc)).items[1].points[0] == (second, 0)
