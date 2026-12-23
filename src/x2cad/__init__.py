"""Convert SVG and DXF drawings to and from raw HP-GL/2."""

from .dsl import Plot
from .errors import ConversionError, PreviewError, UnsupportedFeatureError
from .geometry import Frame
from .hpgl import read_hpgl, write_hpgl
from .image import dxf_to_img, hpgl_to_img, svg_to_img
from .preview import compare_files, render_dxf, render_hpgl, render_svg
from .svg import read_svg, write_svg

__all__ = [
    "ConversionError",
    "Plot",
    "PreviewError",
    "UnsupportedFeatureError",
    "compare_files",
    "dxf_to_hpgl",
    "dxf_to_img",
    "hpgl_to_dxf",
    "hpgl_to_img",
    "hpgl_to_svg",
    "render_dxf",
    "render_hpgl",
    "render_svg",
    "svg_to_hpgl",
    "svg_to_img",
]


def svg_to_hpgl(svg: str, *, hatch_spacing_mm: float | None = None) -> bytes:
    """Convert SVG to raw HP-GL/2. Optional spacing replaces solid fills with pen strokes."""
    return write_hpgl(read_svg(svg), hatch_spacing_mm=hatch_spacing_mm)


def hpgl_to_svg(hpgl: bytes, *, page_size_mm: tuple[float, float] | None = None) -> str:
    """Fit visible ink or use page_size_mm for page-relative scaling, rotation and clipping."""
    page = Frame.page(page_size_mm) if page_size_mm is not None else None
    drawing = read_hpgl(hpgl, page)
    return write_svg(drawing, page or drawing.ink_frame())


def dxf_to_hpgl(
    dxf: bytes,
    *,
    dxf_units: str | None = None,
    page_size_mm: tuple[float, float] | None = None,
    hatch_spacing_mm: float | None = None,
) -> bytes:
    """Plot DXF model space at its physical scale, retaining the CAD origin."""
    from .dxf import read_dxf

    page = Frame.page(page_size_mm) if page_size_mm is not None else None
    return write_hpgl(read_dxf(dxf, dxf_units, page), hatch_spacing_mm=hatch_spacing_mm)


def hpgl_to_dxf(hpgl: bytes, *, page_size_mm: tuple[float, float] | None = None) -> bytes:
    """Export plotted geometry as ASCII DXF R2010 in millimeters."""
    from .dxf import write_dxf

    page = Frame.page(page_size_mm) if page_size_mm is not None else None
    return write_dxf(read_hpgl(hpgl, page))


def main() -> None:
    from .cli import main as cli_main

    cli_main()
