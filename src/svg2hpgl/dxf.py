"""Optional ASCII DXF support. All drawing coordinates are converted to mm."""

from io import StringIO

from .errors import ConversionError, UnsupportedFeatureError

try:
    import ezdxf
    from ezdxf import units
    from ezdxf.filemanagement import dxf_stream_info
except ImportError as exc:
    raise ConversionError("Install DXF support: pip install 'svg2hpgl[dxf]'") from exc

_UNIT_MM = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4, "ft": 304.8}
_DECLARED = {1: "in", 2: "ft", 4: "mm", 5: "cm", 6: "m"}


def load_dxf(data: bytes, dxf_units: str | None = None) -> tuple[ezdxf.document.Drawing, float]:
    """Return model data and mm per unit, inspecting the actual file before ezdxf adds defaults."""
    if data.startswith(b"AutoCAD Binary DXF"):
        raise UnsupportedFeatureError("Binary DXF is unsupported. Export ASCII DXF")
    data = data.removeprefix(b"\xef\xbb\xbf")
    if not data.rstrip().endswith(b"\nEOF"):
        raise ConversionError("Invalid DXF, expected a final EOF record")
    try:
        # A headerless file acquires $INSUNITS=6 when loaded into a new document.
        info = dxf_stream_info(StringIO(data.decode("latin1")))
        if not "AC1009" <= info.version <= "AC1032":
            raise UnsupportedFeatureError(f"Unsupported DXF version {info.version}")
        doc = ezdxf.read(StringIO(data.decode(info.encoding)))
    except ConversionError:
        raise
    except (ezdxf.DXFError, ValueError, IndexError, KeyError, StopIteration, OverflowError) as exc:
        raise ConversionError(f"Invalid DXF: {exc}") from exc
    name = dxf_units if dxf_units is not None else _DECLARED.get(info.insert_units)
    if name in _UNIT_MM:
        return doc, _UNIT_MM[name]
    if name is None and info.insert_units > 0:
        try:
            return doc, units.conversion_factor(info.insert_units, units.MM)
        except (ValueError, TypeError):
            pass
    raise ConversionError(
        "Missing or unsupported DXF units. Supply --dxf-units mm, cm, m, in or ft"
    )
