"""Model-space DXF exchange in physical millimeters."""

from io import StringIO

import pytest

from svg2hpgl import ConversionError, UnsupportedFeatureError

ezdxf = pytest.importorskip("ezdxf")
pytest.importorskip("PIL")
from svg2hpgl.dxf import load_dxf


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
