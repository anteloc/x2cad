"""Physical alignment between the two CAD preview interpreters."""

from io import BytesIO, StringIO

import pytest

from svg2hpgl import (
    ConversionError,
    UnsupportedFeatureError,
    compare_files,
    dxf_to_hpgl,
    hpgl_to_dxf,
    render_dxf,
)
from svg2hpgl.cli import main

pytestmark = pytest.mark.preview
ezdxf = pytest.importorskip("ezdxf")
Image = pytest.importorskip("PIL.Image")


def profile(offset=0, units=4):
    doc = ezdxf.new("R2010", units=units)
    m = doc.modelspace()
    m.add_line((-10 + offset, -2), (10 + offset, -2), dxfattribs={"lineweight": 50})
    m.add_circle((offset, 0), 2, dxfattribs={"color": 1, "lineweight": 50})
    h = m.add_hatch(color=5)
    h.paths.add_polyline_path(
        [(-5 + offset, 3), (5 + offset, 3), (5 + offset, 7), (-5 + offset, 7)]
    )
    h.paths.add_polyline_path(
        [(-2 + offset, 4), (2 + offset, 4), (2 + offset, 6), (-2 + offset, 6)], flags=0
    )
    out = StringIO()
    doc.write(out)
    return out.getvalue().encode()


def test_dxf_preview_uses_frontend_and_preserves_size_colors_holes(monkeypatch):
    from svg2hpgl import dxf

    def forbidden(*args, **kwargs):
        pytest.fail("conversion geometry used to preview DXF")

    monkeypatch.setattr(dxf, "read_dxf", forbidden)
    monkeypatch.setattr(dxf, "_vertices", forbidden)
    image = Image.open(BytesIO(render_dxf(profile(), dpi=254)))
    assert image.size == (205, 92)
    assert image.getpixel((67, 18)) == (0, 0, 255)
    assert image.getpixel((102, 18)) == (255, 255, 255)
    assert image.getpixel((102, 50)) == (255, 0, 0)
    assert image.getpixel((12, 90)) == (0, 0, 0)


@pytest.mark.parametrize("reverse", [False, True])
def test_comparison_has_one_world_origin_and_exposes_shift(tmp_path, reverse):
    source, plot = tmp_path / "shape.DXF", tmp_path / "shape.plt"
    source.write_bytes(profile())
    plot.write_bytes(dxf_to_hpgl(source.read_bytes()))

    def compare(name):
        pair = (plot, source) if reverse else (source, plot)
        return compare_files(*pair, dpi=254, output_dir=tmp_path / name)

    ok = compare("matching")
    assert ok["frame_mm"]["x"] == -10.25
    assert ok["dxf_mm_per_unit"] == 1
    assert ok["different_pixel_fraction"] < 0.025
    source.write_bytes(profile(3))
    assert compare("offset")["different_pixel_fraction"] > 0.05
    assert len(list((tmp_path / "matching").iterdir())) == 6


def test_cli_unitless_preview_compare_and_grid(tmp_path):
    source, plot = tmp_path / "part.dxf", tmp_path / "part.hgl"
    source.write_bytes(profile(units=0))
    plot.write_bytes(dxf_to_hpgl(source.read_bytes(), dxf_units="cm"))
    with pytest.raises(ConversionError, match="units"):
        render_dxf(source.read_bytes())
    args = ["--dxf-units", "cm", "--dpi", "254", "--page-size-mm", "120", "100"]
    main(["render", str(source), "-o", str(tmp_path / "part.png"), "--grid-mm", "10", *args])
    assert Image.open(tmp_path / "part.png").width > 1200
    main(["compare", str(source), str(plot), "--output-dir", str(tmp_path / "output"), *args])
    assert Image.open(tmp_path / "output/before.png").size == (1200, 1000)


def test_preview_rejects_unsupported_inputs_and_pairs(tmp_path):
    with pytest.raises(UnsupportedFeatureError, match="TEXT"):
        doc = ezdxf.new(units=4)
        doc.modelspace().add_text("No labels")
        output = StringIO()
        doc.write(output)
        render_dxf(output.getvalue().encode())
    with pytest.raises(ConversionError, match="HPGL"):
        compare_files("a.svg", "b.dxf", output_dir=tmp_path)


def test_hpgl_to_dxf_preview_matches_on_explicit_page(tmp_path):
    a, b = tmp_path / "before.hpgl", tmp_path / "after.dxf"
    a.write_bytes(b"SP1;PU40,40;EA760,360;PU400,200;CI100;SP2;PU80,80;RR80,200;")
    b.write_bytes(hpgl_to_dxf(a.read_bytes()))
    report = compare_files(a, b, output_dir=tmp_path, dpi=254, page_size_mm=(20, 10))
    assert report["different_pixel_fraction"] < 0.01


@pytest.mark.parametrize("value", ["nan", "inf", "-inf"])
def test_preview_rejects_nonfinite_coordinates(value):
    data = f"0\nSECTION\n2\nENTITIES\n0\nLINE\n8\n0\n10\n{value}\n20\n2\n11\n4\n21\n3\n0\nENDSEC\n0\nEOF\n".encode()
    with pytest.raises(ConversionError):
        render_dxf(data, dxf_units="mm")
