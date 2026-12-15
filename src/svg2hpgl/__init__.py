"""Convert a deliberately small, documented subset of SVG and raw HP-GL/2."""

from .errors import ConversionError, PreviewError, UnsupportedFeatureError
from .geometry import Frame
from .hpgl import read_hpgl, write_hpgl
from .preview import compare_files, render_hpgl, render_svg
from .svg import read_svg, write_svg

__all__ = [
    "ConversionError",
    "PreviewError",
    "UnsupportedFeatureError",
    "compare_files",
    "hpgl_to_svg",
    "render_hpgl",
    "render_svg",
    "svg_to_hpgl",
]


def svg_to_hpgl(svg: str) -> bytes:
    """Convert SVG strokes to raw ASCII HP-GL/2 with physical pen widths."""
    return write_hpgl(read_svg(svg))


def hpgl_to_svg(hpgl: bytes, *, page_size_mm: tuple[float, float] | None = None) -> str:
    """Fit visible ink or use page_size_mm for page-relative scaling, rotation and clipping."""
    page = Frame.page(page_size_mm) if page_size_mm is not None else None
    drawing = read_hpgl(hpgl, page)
    return write_svg(drawing, page or drawing.ink_frame())


def main() -> None:
    from .cli import main as cli_main

    cli_main()
