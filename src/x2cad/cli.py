"""Command-line interfaces delegate conversion and rendering to the public API."""

import argparse
import runpy
import sys
from collections import Counter
from pathlib import Path

from . import (
    Plot,
    compare_files,
    dxf_to_hpgl,
    dxf_to_img,
    hpgl_to_dxf,
    hpgl_to_img,
    hpgl_to_svg,
    render_dxf,
    render_hpgl,
    render_svg,
    svg_to_hpgl,
    svg_to_img,
)
from .errors import ConversionError
from .geometry import Drawing, Frame
from .io import atomic_write
from .preview import file_format
from .sections import Program, diff

STATUSES = ("changed", "added", "removed", "moved", "affected")


def _page_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--page-size-mm",
        type=float,
        nargs=2,
        metavar=("WIDTH", "HEIGHT"),
        help="Set the physical page and clipping bounds. Required for page-relative HPGL scaling and rotation.",
    )


def _units_option(parser, required_for="unitless input"):
    parser.add_argument(
        "--dxf-units",
        choices=("mm", "cm", "m", "in", "ft"),
        help=f"Override DXF drawing units. Required for {required_for}.",
    )


def _grid_option(parser: argparse.ArgumentParser, default: float | None) -> None:
    parser.add_argument(
        "--grid-mm",
        type=float,
        default=default,
        metavar="SPACING",
        help="Draw a labeled millimeter grid under the drawing at this spacing",
    )


def _crop_option(parser: argparse.ArgumentParser, name: str, help: str) -> None:
    parser.add_argument(
        name,
        type=float,
        nargs=4,
        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
        help=f"{help}, in pixels",
    )


def _scale(text: str) -> float:
    """Read a drawing scale such as 1:50, or its value, 0.02."""
    size, _, real = text.partition(":")
    try:
        return float(size) / float(real or 1)
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError(f"expected a scale such as 1:50, got {text!r}") from None


def _image_options(parser: argparse.ArgumentParser) -> None:
    for side, other in (("width", "height"), ("height", "width")):
        parser.add_argument(
            f"--{side}-px",
            type=int,
            metavar="PIXELS",
            help=f"Set the image {side}. The {other} follows, unless you set it too: "
            "then the drawing is centered on an image of that exact size. "
            "By default, the longer side is 3000 pixels.",
        )
    parser.add_argument(
        "--scale",
        type=_scale,
        help="Set the size by scale instead, such as 1:50, for an image to print at --dpi",
    )
    parser.add_argument(
        "--dpi", type=int, help="Pixels per inch of the printed image, for --scale (default: 300)"
    )


def _to_png(args: argparse.Namespace) -> bytes:
    kind = file_format(args.input)
    if args.dxf_units and kind != "dxf":
        raise ConversionError("--dxf-units requires a DXF file")
    options = {"dpi": args.dpi, "page_size_mm": args.page_size_mm}
    if args.command == "to-img":
        if args.output.suffix.lower() != ".png":
            raise ConversionError("to-img writes PNG images. Name the output .png")
        options |= {"width_px": args.width_px, "height_px": args.height_px, "scale": args.scale}
        convert = {"svg": svg_to_img, "dxf": dxf_to_img, "hpgl": hpgl_to_img}[kind]
    else:
        options["grid_mm"] = args.grid_mm
        convert = {"svg": render_svg, "dxf": render_dxf, "hpgl": render_hpgl}[kind]
    if kind == "dxf":
        options["dxf_units"] = args.dxf_units
    data = args.input.read_bytes()
    return convert(data.decode("utf-8") if kind == "svg" else data, **options)


def _script_plot(script: Path) -> Plot:
    sys.path.insert(0, str(script.resolve().parent))  # So it can import its neighbors, as usual.
    plot = runpy.run_path(str(script), run_name="__main__").get("plot")
    if not isinstance(plot, Plot):
        raise SystemExit(f"x2cad: {script} must assign a Plot to a variable named plot")
    return plot


def _read_previous(path: Path) -> Program | None:
    try:
        return Program.read(path.read_bytes())
    except (ConversionError, OSError, UnicodeError):
        return None  # Nothing to compare with.


def _draw(plot: Plot, args: argparse.Namespace) -> None:
    output = args.output or args.script.with_suffix(".hgl")
    if output.resolve() == args.script.resolve():
        raise ConversionError("The HPGL output must not overwrite the script")
    data = plot.hpgl()
    previous = _read_previous(output)
    atomic_write(output, data)
    print(f"wrote {output}\n{plot.summary()}", flush=True)
    program = Program.read(data)
    if previous is not None and (previous.sections or program.sections):
        print(_changes(diff(previous, program), program), flush=True)
    preview, grid = output.with_suffix(".png"), output.with_name(f"{output.stem}-grid.png")
    atomic_write(preview, render_hpgl(data, dpi=args.dpi, page_size_mm=plot.page))
    atomic_write(
        grid, render_hpgl(data, dpi=args.dpi, page_size_mm=plot.page, grid_mm=args.grid_mm)
    )
    print(f"preview {preview}\ngrid {grid} ({args.grid_mm:g} mm)")
    if args.photo_crop and len(plot._overlays) != 1 and not args.photo:
        raise ConversionError(
            f"--photo-crop needs --photo, one of {_photos(plot)}"
            if plot._overlays
            else "--photo-crop requires a drawing that traces a photo"
        )
    if args.photo and f"photo-{args.photo}" not in plot._overlays:
        raise ConversionError(f"--photo must be one of {_photos(plot)}")
    for name, overlay in plot._overlays.items():
        if args.photo in (None, name.removeprefix("photo-")):
            over = output.with_name(f"{output.stem}-{name}.png")
            atomic_write(over, overlay(data, args.photo_crop))
            print(f"photo {over}")


def _photos(plot) -> list[str]:
    return [name.removeprefix("photo-") for name in plot._overlays]


def _changes(changes, new: Program) -> str:
    """Count the changes, then list them one section per line."""
    counts = Counter(word for status, _ in changes for word in status.split(", "))
    unchanged = len(new.sections) - sum(status != "removed" for status, _ in changes)
    totals = [f"{counts[word]} {word}" for word in STATUSES if counts[word]]
    width = max((len(status) for status, _ in changes), default=0)
    key = max((len(s.id) for _, s in changes), default=0)
    lines = [f"sections: {', '.join([*totals, f'{unchanged} unchanged'])}"]
    lines += [f"  {status:<{width}}  {s.id:<{key}}  {s.title}" for status, s in changes]
    return "\n".join(lines)


def _table(program: Program, chosen, page: Frame | None) -> str:
    """One row per section, with the pens and ink bounds it draws in the whole program."""
    if not program.sections:
        return "no sections: the file has no CO comments"
    index = {s.id: i for i, s in enumerate(program.sections, 1)}
    rows = [("#", "id", "line", "bytes", "pens", "ink mm", "title")]
    for s in chosen:
        items = program.items(s, page)
        pens = sorted({item.pen.index for item in items if item.pen.index is not None})
        ink = "none"
        if items:
            f = Drawing(items).ink_frame()
            ink = f"x {f.x:.1f}–{f.x + f.width:.1f}, y {f.y:.1f}–{f.y + f.height:.1f}"
        key = s.id if s.explicit else f"{s.id}*"
        row = (str(index[s.id]), key, str(s.line), str(len(s.text)), ",".join(map(str, pens)))
        rows.append((*row, ink, s.title))
    widths = [max(len(row[i]) for row in rows) for i in range(6)]
    lines = ["  ".join(c.ljust(w) for c, w in zip(row, widths)) + "  " + row[6] for row in rows]
    if any(not s.explicit for s in chosen):
        lines.append("* implicit id, a slug of the title. Pin it with id= in the script or stamp")
    return "\n".join(lines)


def _sections_parser(subcommands) -> None:
    parser = subcommands.add_parser(
        "sections",
        help="List, show, render, extract, replace, compare or stamp the sections "
        "that CO comments name",
    )
    actions = parser.add_subparsers(dest="action", required=True)

    def action(name, help, *, select=True):
        command = actions.add_parser(name, help=help)
        if name == "diff":
            command.add_argument("old", type=Path)
            command.add_argument("new", type=Path)
        else:
            command.add_argument("file", type=Path)
        if select is not None:
            command.add_argument(
                "-s",
                "--select",
                action="append",
                required=select,
                metavar="SECTION",
                help="Section id, 1-based index or part of the title, ignoring case (repeatable)",
            )
        return command

    _page_option(action("list", "List sections with their ids, pens and ink bounds", select=False))
    action("show", "Print the HPGL of the selected sections")
    render = action("render", "Render the selected sections over the faded drawing")
    render.add_argument("-o", "--output", type=Path, required=True)
    render.add_argument(
        "--isolate", action="store_true", help="Render only the selection, cropped to its ink"
    )
    render.add_argument("--dpi", type=int, default=150)
    _grid_option(render, 10)
    _page_option(render)
    extract = action(
        "extract", "Write the selected sections with the state they need, to fix on their own"
    )
    extract.add_argument("-o", "--output", type=Path, required=True)
    replace = action("replace", "Put the edited sections of PART back, matched by id", select=None)
    replace.add_argument("part", type=Path)
    replace.add_argument("-o", "--output", type=Path, help="Output file (default: FILE)")
    _page_option(replace)
    _page_option(
        action("diff", "Report changed, added, removed, moved and affected sections", select=None)
    )
    stamp = action("stamp", "Write each implicit id into its comment", select=None)
    stamp.add_argument("-o", "--output", type=Path, help="Output file (default: FILE)")


def _sections(args: argparse.Namespace) -> None:
    page = Frame.page(args.page_size_mm) if getattr(args, "page_size_mm", None) else None
    if args.action == "diff":
        old, new = (Program.read(path.read_bytes()) for path in (args.old, args.new))
        print(_changes(diff(old, new, page), new))
        return
    program = Program.read(args.file.read_bytes())
    chosen = program.select(*args.select) if getattr(args, "select", None) else program.sections
    if args.action == "list":
        print(_table(program, chosen, page))
    elif args.action == "show":
        print("".join(s.text for s in chosen), end="")
    elif args.action in {"render", "extract"}:
        isolated = program.isolate(chosen).hpgl()
        if args.action == "extract":
            atomic_write(args.output, isolated)
        elif not any(s.draws for s in chosen):
            raise ConversionError("The selected sections draw nothing")
        else:
            background = None if args.isolate else program.hpgl()
            atomic_write(
                args.output,
                render_hpgl(
                    isolated,
                    dpi=args.dpi,
                    page_size_mm=args.page_size_mm,
                    grid_mm=args.grid_mm,
                    background=background,
                ),
            )
        print("\n".join([f"wrote {args.output}", *(f"  {s.id}  {s.title}" for s in chosen)]))
    else:
        new = (
            program.replace(Program.read(args.part.read_bytes()))
            if args.action == "replace"
            else program.stamp()
        )
        output = args.output or args.file
        atomic_write(output, new.hpgl())
        print(f"wrote {output}\n{_changes(diff(program, new, page), new)}")


def _parts(args: argparse.Namespace) -> None:
    try:
        from . import bricks
    except ImportError as exc:
        raise ConversionError(str(exc)) from exc
    found = bricks.search(" ".join(args.query))
    if not found:
        raise ConversionError("No part has all those words. Try fewer, or other names")
    rows = [("PART", "NAME", "SIZE X Y Z", "FROM ITS ORIGIN, IN LDU WITHOUT STUDS")]
    for number, name in found[: args.limit]:
        low, high = bricks.bounds(bricks.part(number, (0, 0, 0)))
        size = " x ".join(f"{b - a:g}" for a, b in zip(low, high))
        rows.append((number, name, size, ", ".join(f"{a:g} to {b:g}" for a, b in zip(low, high))))
    widths = [max(map(len, column)) for column in zip(*rows)]
    for row in rows:
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths)).rstrip())
    if len(found) > args.limit:
        print(f"and {len(found) - args.limit} more: add words, or raise --limit")


def _photo_grid(args: argparse.Namespace) -> None:
    try:
        from . import photo
    except ImportError as exc:
        raise ConversionError(str(exc)) from exc
    if args.photo.resolve() == args.output.resolve():
        raise ConversionError("Input and output paths must be different")
    atomic_write(args.output, photo.grid(args.photo, args.crop))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Convert SVG and DXF drawings to and from raw HP-GL/2."
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("to-hpgl", "Convert SVG or DXF to raw HPGL"),
        ("to-dxf", "Convert raw HPGL to DXF (requires dxf extra)"),
        ("to-svg", "Convert raw HPGL to SVG"),
        ("to-img", "Convert SVG, DXF or HPGL to a PNG image of any size (requires preview extra)"),
        ("render", "Render SVG, DXF or HPGL to PNG at true size (requires preview extra)"),
    ):
        command = subcommands.add_parser(name, help=description)
        command.add_argument("input", type=Path)
        command.add_argument("-o", "--output", type=Path, required=True)
        _page_option(command)
        if name == "to-hpgl":
            _units_option(command)
            command.add_argument(
                "--hatch-spacing-mm",
                type=float,
                help="Draw solid fills with parallel pen strokes at this spacing in mm",
            )
        if name == "to-dxf":
            command.add_argument(
                "--scale",
                type=_scale,
                default=1,
                help="Scale of the drawing, such as 1:20, to write its real size instead",
            )
            command.add_argument(
                "--layers",
                choices=("pens", "sections"),
                default="pens",
                help="Give each pen a layer, or each section that a CO comment names",
            )
        if name == "to-img":
            _units_option(command, "unitless input with a page size, a scale or a DPI")
            _image_options(command)
        if name == "render":
            _units_option(command)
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
    _units_option(compare)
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
    draw.add_argument("--photo", help="write the check picture of this photo only")
    _crop_option(draw, "--photo-crop", "Zoom in on this box of the traced photo in NAME-photo.png")
    _sections_parser(subcommands)
    parts = subcommands.add_parser(
        "parts",
        help="Find LEGO parts in the LDraw library by the words in their names "
        "(requires bricks extra)",
    )
    parts.add_argument("query", nargs="+", help="Such as: technic beam 5")
    parts.add_argument("--limit", type=int, default=20)
    photo_grid = subcommands.add_parser(
        "photo-grid",
        help="Show a photo under a grid of its pixels, to point at the parts to trace "
        "(requires photo extra)",
    )
    photo_grid.add_argument("photo", type=Path)
    photo_grid.add_argument("-o", "--output", type=Path, required=True, help="PNG image")
    _crop_option(photo_grid, "--crop", "Enlarge this box of the photo")
    args = parser.parse_args(argv)
    # Run the script outside the error handler: its traceback locates the mistake.
    plot = _script_plot(args.script) if args.command == "draw" else None
    try:
        if args.command == "draw":
            _draw(plot, args)
            return
        if args.command == "sections":
            _sections(args)
            return
        if args.command == "parts":
            _parts(args)
            return
        if args.command == "photo-grid":
            _photo_grid(args)
            return
        if args.command == "compare":
            compare_files(
                args.before,
                args.after,
                output_dir=args.output_dir,
                dxf_units=args.dxf_units,
                dpi=args.dpi,
                page_size_mm=args.page_size_mm,
            )
            print(args.output_dir / "side-by-side.png")
            return
        if args.input.resolve() == args.output.resolve():
            raise ConversionError("Input and output paths must be different")
        if args.command == "to-hpgl" and args.input.suffix.lower() == ".dxf":
            result = dxf_to_hpgl(
                args.input.read_bytes(),
                dxf_units=args.dxf_units,
                page_size_mm=args.page_size_mm,
                hatch_spacing_mm=args.hatch_spacing_mm,
            )
        elif args.command == "to-hpgl":
            if args.dxf_units or args.page_size_mm:
                raise ConversionError("These page or unit overrides require DXF input for to-hpgl")
            result = svg_to_hpgl(
                args.input.read_text(encoding="utf-8"), hatch_spacing_mm=args.hatch_spacing_mm
            )
        elif args.command == "to-dxf":
            if file_format(args.input) != "hpgl":
                raise ConversionError("to-dxf requires HPGL input")
            result = hpgl_to_dxf(
                args.input.read_bytes(),
                page_size_mm=args.page_size_mm,
                scale=args.scale,
                layers=args.layers,
            )
        elif args.command == "to-svg":
            if args.input.suffix.lower() == ".dxf":
                raise ConversionError("to-svg requires HPGL input")
            result = hpgl_to_svg(args.input.read_bytes(), page_size_mm=args.page_size_mm).encode()
        else:
            result = _to_png(args)
        atomic_write(args.output, result)
    except (ConversionError, OSError, UnicodeError) as exc:
        print(f"x2cad: {exc}", file=sys.stderr)
        raise SystemExit(1) from None
