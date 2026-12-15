"""Command-line interfaces delegate conversion and rendering to the public API."""

import argparse
import runpy
import sys
from pathlib import Path

from . import Plot, compare_files, hpgl_to_svg, render_hpgl, render_svg, svg_to_hpgl
from .errors import ConversionError
from .io import atomic_write
from .preview import file_format


def _page_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--page-size-mm",
        type=float,
        nargs=2,
        metavar=("WIDTH", "HEIGHT"),
        help="Set the physical page and clipping bounds. Required for page-relative HPGL scaling and rotation.",
    )


def _grid_option(parser: argparse.ArgumentParser, default: float | None) -> None:
    parser.add_argument(
        "--grid-mm",
        type=float,
        default=default,
        metavar="SPACING",
        help="Draw a labeled millimeter grid under the drawing at this spacing",
    )


def _script_plot(script: Path) -> Plot:
    plot = runpy.run_path(str(script), run_name="__main__").get("plot")
    if not isinstance(plot, Plot):
        raise SystemExit(f"svg2hpgl: {script} must assign a Plot to a variable named plot")
    return plot


def _draw(plot: Plot, args: argparse.Namespace) -> None:
    output = args.output or args.script.with_suffix(".hgl")
    if output.resolve() == args.script.resolve():
        raise ConversionError("The HPGL output must not overwrite the script")
    data = plot.hpgl()
    atomic_write(output, data)
    print(f"wrote {output}\n{plot.summary()}", flush=True)
    preview, grid = output.with_suffix(".png"), output.with_name(f"{output.stem}-grid.png")
    atomic_write(preview, render_hpgl(data, dpi=args.dpi, page_size_mm=plot.page))
    atomic_write(
        grid, render_hpgl(data, dpi=args.dpi, page_size_mm=plot.page, grid_mm=args.grid_mm)
    )
    print(f"preview {preview}\ngrid {grid} ({args.grid_mm:g} mm)")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Convert drawings between SVG and raw HP-GL/2.")
    subcommands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("to-hpgl", "Convert SVG to raw HPGL"),
        ("to-svg", "Convert raw HPGL to SVG"),
        ("render", "Render SVG or HPGL to PNG (requires preview extra)"),
    ):
        command = subcommands.add_parser(name, help=description)
        command.add_argument("input", type=Path)
        command.add_argument("-o", "--output", type=Path, required=True)
        if name != "to-hpgl":
            _page_option(command)
        else:
            command.add_argument(
                "--hatch-spacing-mm",
                type=float,
                help="Draw solid fills with parallel pen strokes at this spacing in mm",
            )
        if name == "render":
            command.add_argument("--dpi", type=int, default=300)
            _grid_option(command, None)
    compare = subcommands.add_parser(
        "compare", help="Render before/after comparison artifacts (requires preview extra)"
    )
    compare.add_argument("before", type=Path)
    compare.add_argument("after", type=Path)
    compare.add_argument("--output-dir", type=Path, required=True)
    compare.add_argument("--dpi", type=int, default=300)
    _page_option(compare)
    draw = subcommands.add_parser(
        "draw",
        help="Run a Python drawing script, then write its HPGL and PNG previews "
        "(previews require the preview extra)",
    )
    draw.add_argument("script", type=Path, help="Python file that assigns a Plot to `plot`")
    draw.add_argument(
        "-o", "--output", type=Path, help="HPGL file (default: the script path with .hgl)"
    )
    draw.add_argument("--dpi", type=int, default=150)
    _grid_option(draw, 10)
    args = parser.parse_args(argv)
    # Run the script outside the error handler: its traceback locates the mistake.
    plot = _script_plot(args.script) if args.command == "draw" else None
    try:
        if args.command == "draw":
            _draw(plot, args)
            return
        if args.command == "compare":
            compare_files(
                args.before,
                args.after,
                output_dir=args.output_dir,
                dpi=args.dpi,
                page_size_mm=args.page_size_mm,
            )
            print(args.output_dir / "side-by-side.png")
            return
        if args.input.resolve() == args.output.resolve():
            raise ConversionError("Input and output paths must be different")
        if args.command == "to-hpgl":
            result = svg_to_hpgl(
                args.input.read_text(encoding="utf-8"), hatch_spacing_mm=args.hatch_spacing_mm
            )
        elif args.command == "to-svg":
            result = hpgl_to_svg(args.input.read_bytes(), page_size_mm=args.page_size_mm).encode()
        elif file_format(args.input) == "svg":
            result = render_svg(
                args.input.read_text(encoding="utf-8"),
                dpi=args.dpi,
                page_size_mm=args.page_size_mm,
                grid_mm=args.grid_mm,
            )
        else:
            result = render_hpgl(
                args.input.read_bytes(),
                dpi=args.dpi,
                page_size_mm=args.page_size_mm,
                grid_mm=args.grid_mm,
            )
        atomic_write(args.output, result)
    except (ConversionError, OSError, UnicodeError) as exc:
        print(f"svg2hpgl: {exc}", file=sys.stderr)
        raise SystemExit(1) from None
