"""Optional independent raster previews. Importing this module needs no extras."""

import json
import math
import os
import sys
from dataclasses import asdict
from importlib.metadata import version
from io import BytesIO
from itertools import batched, pairwise
from pathlib import Path
from xml.etree import ElementTree as ET

from .coordinates import CONFIGURATION, Coordinates, extend_rays
from .curves import chord_count, three_point_kind
from .errors import ConversionError, PreviewError, install_hint
from .geometry import MITER_LIMIT, UNITS_PER_MM, Drawing, Fill, Frame, Pen, Trace, check_point
from .hpgl import commands
from .io import atomic_write
from .labels import LABEL_COMMANDS, Labels
from .linetypes import LINE_COMMANDS, LineTypes
from .pens import PEN_COMMANDS, Pens
from .polygons import POLYGON_COMMANDS, Polygons
from .svg import _numbers, prepare_svg

MAX_PIXELS = 64_000_000


def _image_modules():
    try:
        from PIL import Image, ImageChops, ImageDraw
    except ImportError as exc:
        raise PreviewError(install_hint("preview")) from exc
    return Image, ImageChops, ImageDraw


def _pixel_size(frame: Frame, dpi: float) -> tuple[int, int]:
    if not math.isfinite(dpi) or dpi <= 0:
        raise ConversionError("DPI must be a positive number")

    # Subtracting padded bounds can put a half-pixel just below the rounding threshold.
    def pixels(mm):
        return max(1, round(round(mm * dpi / 25.4, 9)))

    size = pixels(frame.width), pixels(frame.height)
    if size[0] * size[1] > MAX_PIXELS:
        raise PreviewError(
            "Image exceeds 64 million pixels. Lower its DPI, scale or size. "
            "to-img fits a drawing of any size to 3000 pixels by default"
        )
    return size


def _png(image, dpi, **options):
    stream = BytesIO()
    image.save(stream, format="PNG", dpi=(dpi, dpi), **options)
    return stream.getvalue()


def _cairosvg():
    # On Apple Silicon, Python's library search can miss Homebrew's Cairo.
    search_path = "DYLD_FALLBACK_LIBRARY_PATH"
    use_homebrew = (
        sys.platform == "darwin"
        and search_path not in os.environ
        and Path("/opt/homebrew/lib/libcairo.dylib").is_file()
    )
    if use_homebrew:
        os.environ[search_path] = "/opt/homebrew/lib"
    try:
        import cairosvg

        return cairosvg
    except (ImportError, OSError) as exc:
        raise PreviewError(
            "SVG previews require x2cad[preview] and the native Cairo library. "
            "To install it, see https://github.com/anteloc/x2cad/blob/master/docs/previews.md"
        ) from exc
    finally:
        if use_homebrew:
            os.environ.pop(search_path, None)


def _rounded_rectangles(root: ET.Element):
    # CairoSVG 2.9.1 draws two asymmetric corners. Use SVG's equivalent arc path.
    for rect in root.iterfind(".//{*}rect"):
        rx, ry = float(rect.get("rx", "0")), float(rect.get("ry", "0"))
        if not rx or not ry:
            continue
        x, y = float(rect.get("x", "0")), float(rect.get("y", "0"))
        right, bottom = x + float(rect.get("width")), y + float(rect.get("height"))
        arc = f"A{rx} {ry} 0 0 1"
        rect.tag = rect.tag.removesuffix("rect") + "path"
        for key in ("x", "y", "width", "height", "rx", "ry"):
            rect.attrib.pop(key, None)
        rect.set(
            "d",
            (
                f"M{x + rx} {y} H{right - rx} {arc} {right} {y + ry} "
                f"V{bottom - ry} {arc} {right - rx} {bottom} "
                f"H{x + rx} {arc} {x} {bottom - ry} V{y + ry} {arc} {x + rx} {y} Z"
            ),
        )


def _svg_image(svg: str, frame: Frame | None, dpi: float):
    prepared, source_frame = prepare_svg(svg)
    return _prepared_svg_image(prepared, source_frame, frame or source_frame, dpi), source_frame


def _prepared_svg_image(prepared: ET.Element, source_frame: Frame, frame: Frame, dpi: float):
    Image, _, _ = _image_modules()
    _rounded_rectangles(prepared)
    if "transform" in prepared.attrib and "viewBox" in prepared.attrib:
        # CairoSVG otherwise applies root transforms inside the viewBox.
        from svgelements import Viewbox

        viewport = Viewbox.viewbox_transform(
            0,
            0,
            float(prepared.get("width")),
            float(prepared.get("height")),
            *_numbers(prepared.attrib.pop("viewBox")),
            prepared.attrib.pop("preserveAspectRatio", None),
        )
        prepared.set("transform", f"{prepared.get('transform')} {viewport}")
    _pixel_size(source_frame, dpi)
    size = _pixel_size(frame, dpi)
    cairosvg = _cairosvg()
    try:
        # CSS layout stays at 96 ppi. Target DPI changes raster scale, not CSS units.
        data = cairosvg.svg2png(
            bytestring=ET.tostring(prepared, encoding="utf-8"),
            dpi=96,
            output_width=max(1, source_frame.width * dpi / 25.4),
            output_height=max(1, source_frame.height * dpi / 25.4),
        )
        source = Image.open(BytesIO(data)).convert("RGBA")
        canvas = Image.new("RGB", size, "white")
        # Both coordinate systems are anchored at the lower left of the page.
        offset = (
            round(-frame.x * dpi / 25.4),
            round((frame.y + frame.height - source_frame.height) * dpi / 25.4),
        )
        canvas.paste(source, offset, source)
        return canvas
    except (ValueError, OSError) as exc:
        raise PreviewError(f"SVG renderer failed: {exc}") from exc


def _hpgl_player(hpgl: bytes, frame: Frame | None = None):
    validated = commands(hpgl)  # Reject anything the renderer would silently ignore.
    try:
        import pymupdf  # noqa: F401
        from ezdxf.addons.hpgl2.interpreter import Interpreter
        from ezdxf.addons.hpgl2.plotter import Plotter
        from ezdxf.addons.hpgl2.tokenizer import Command
        from ezdxf.colors import RGB
        from ezdxf.math import Vec2
        from ezdxf.math.clipping import CohenSutherlandLineClipping2d
        from ezdxf.path import Path as PlotPath
    except ImportError as exc:
        raise PreviewError(install_hint("preview")) from exc

    class PlotPage(Coordinates):
        def page_point(self, x, y):
            return Vec2(self.physical((x, y)))

        def page_points(self, points):
            return [self.page_point(*p) for p in points]

    class StrokeRecorder:
        # ezdxf emits one polyline per command. A single pen stroke can span many.
        def __init__(self):
            self.points = []
            self.items = []
            self.lines = LineTypes()

        def set_bounds(self, bounds):
            self.clipper = None
            self.empty = False
            if bounds:
                x0, y0, x1, y1 = bounds
                self.empty = x0 > x1 or y0 > y1
                self.clipper = CohenSutherlandLineClipping2d(Vec2(x0, y0), Vec2(x1, y1))

        def draw_polyline(self, properties, points):
            if properties.pen_index == 0 or self.empty:
                return
            points = list(points)
            if (
                len(points) == 1
                and not self.points
                and (self.clipper is None or not self.clipper.encode(*points[0]))
            ):
                self.points.append(points[0])
            for a, b in pairwise(points):
                part = self.clipper.clip_line(a, b) if self.clipper else (a, b)
                if not part or (part[0] == part[1] and a != b):
                    self.finish_stroke(properties)
                    continue
                start, end = part
                if self.points and not self.points[-1].isclose(start, rel_tol=0, abs_tol=1e-8):
                    self.finish_stroke(properties)
                if not self.points:
                    self.points.append(start)
                if end != start:
                    self.points.append(end)
                if end != b:
                    self.finish_stroke(properties)

        def draw_paths(self, properties, paths, filled):
            # ezdxf independently subdivides native cubic Béziers in plotter units.
            for path in paths:
                self.draw_polyline(properties, (Vec2(p) for p in path.flattening(0.1, segments=16)))

        def finish_stroke(self, properties):
            if self.points:
                if self.points[-1].isclose(self.points[0], rel_tol=0, abs_tol=1e-8):
                    self.points[-1] = self.points[0]
                pen = Pen(tuple(properties.pen_color), properties.pen_width, properties.pen_index)
                points = tuple((p.x / UNITS_PER_MM, p.y / UNITS_PER_MM) for p in self.points)
                self.items.extend(self.lines.apply([Trace(points, pen)], self.page))
                self.points.clear()

    class ProfilePlotter(Plotter):
        def __init__(self, backend):
            super().__init__(backend)
            self.page = PlotPage(frame)
            self.pens = Pens()
            self.polygons = Polygons()
            self.ink = None
            backend.page = self.page
            backend.set_bounds(self.page.bounds)

        def prepare_pen(self):
            pen = self.pens.current(self.page)
            if self.ink != pen:
                self.backend.finish_stroke(self.properties)
                self.ink = pen
                self.set_current_pen(pen.index)
                self.properties.pen_color = RGB(*pen.rgb)
                self.properties.pen_width = pen.width

        def configure(self, name, values):
            location = self.page_location
            self.polygons.configure(self.page, name, values)
            self.move_to_abs(Vec2(self.page.user(location)))
            self.backend.set_bounds(self.page.bounds)

        def polygon_command(self, name, values):
            self.backend.finish_stroke(self.properties)
            location, down, items = self.polygons.command(
                name,
                values,
                tuple(self.page_location),
                self.is_pen_down,
                self.page,
                self.pens.current(self.page),
            )
            self.move_to_abs(Vec2(self.page.user(location)))
            self.is_pen_down = down
            with self.backend.lines.fresh():
                self.backend.items.extend(self.backend.lines.apply(items, self.page))

        def plot_abs_polyline(self, points):
            if not self.polygons.active:
                return super().plot_abs_polyline(points)
            for point in points:
                self.move_to_abs(point)
                self.polygons.move(tuple(self.page_location), self.is_pen_down)

        def plot_abs_cubic_bezier(self, ctrl1, ctrl2, end):
            if not self.polygons.active:
                return super().plot_abs_cubic_bezier(ctrl1, ctrl2, end)
            path = PlotPath(self.page_location)
            path.curve4_to(
                self.page.page_point(*end),
                self.page.page_point(*ctrl1),
                self.page.page_point(*ctrl2),
            )
            for p in list(path.flattening(0.1, segments=16))[1:]:
                self.polygons.move((p.x, p.y), self.is_pen_down)
            self.move_to_abs(end)

        # ezdxf's circle routine sends user coordinates straight to the backend.
        def plot_abs_circle(self, radius, chord_angle):
            if self.polygons.active:
                point = self.polygons.close(tuple(self.page_location), self.is_pen_down)
                self.move_to_abs(Vec2(self.page.user(point)))
            center = self.user_location
            self.move_to_abs(center + Vec2(radius, 0))
            if self.polygons.active:
                self.polygons.move(tuple(self.page_location), False)
            self.plot_abs_arc(center, 360, chord_angle)
            if self.polygons.active:
                self.polygons.close(tuple(self.page_location), True)
            self.move_to_abs(center)

        # ezdxf rounds chord counts down for some angles and can divide by zero
        # on short arcs. The supplied chord angle is a maximum.
        def plot_abs_arc(self, center, sweep_angle, chord_angle):
            radius = self.user_location - center
            n = chord_count(sweep_angle, chord_angle)
            self.plot_abs_polyline(
                [center + radius.rotate_deg(sweep_angle * i / n) for i in range(1, n + 1)]
            )

        def plot_abs_arc_three_points(self, inter, end, chord_angle):
            kind = three_point_kind(self.user_location, inter, end)
            if kind == "line":
                self.plot_abs_polyline([end])
            elif kind == "rays":
                if self.is_pen_down and self.properties.pen_index:
                    a, b = self.page_location, self.page.page_point(*end)
                    first, second = extend_rays(a, b, self.page.bounds)
                    self.backend.draw_polyline(self.properties, [a, Vec2(first)])
                    self.backend.finish_stroke(self.properties)
                    self.backend.draw_polyline(self.properties, [Vec2(second), b])
            elif kind == "circle":
                self.plot_abs_arc((self.user_location + inter) / 2, 360, chord_angle)
            else:
                super().plot_abs_arc_three_points(inter, end, chord_angle)
            self.move_to_abs(end)

    class ProfileInterpreter(Interpreter):
        # ezdxf 1.4 ignores IN, DF, empty SP and isolated PD dots.
        def cmd_in(self, args):
            recorder.finish_stroke(self.plotter.properties)
            pen = self.plotter.pens.selected
            self.plotter = ProfilePlotter(recorder)
            self.plotter.pens.selected = pen

        def cmd_ci(self, args):
            recorder.finish_stroke(self.plotter.properties)
            with recorder.lines.fresh():
                super().cmd_ci(args)
                recorder.finish_stroke(self.plotter.properties)

        def cmd_df(self, args):
            self.plotter.polygons = Polygons()
            self.plotter.configure("DF", ())
            self.plotter.set_absolute_mode()

        def cmd_pu(self, args):
            recorder.finish_stroke(self.plotter.properties)
            super().cmd_pu(args)

        def cmd_pd(self, args):
            # A bare PD may start a PA/PR path. Only draw a dot if no move follows.
            if not args and not self.plotter.polygons.active:
                recorder.draw_polyline(self.plotter.properties, [self.plotter.page_location])
            super().cmd_pd(args)

    recorder = StrokeRecorder()
    plotter = ProfilePlotter(recorder)
    plotter.set_current_pen(0)
    interpreter = ProfileInterpreter(plotter)
    labels = Labels()
    # Pass validated tokens directly. ezdxf's tokenizer misses sign separators.
    for command in validated:
        if command.name in {"CO", "DT"}:
            continue  # Comments do not draw, and the tokenizer applied DT.
        labels.observe(command.name, command.values)
        if recorder.lines.ends_stroke(command.name):
            recorder.finish_stroke(interpreter.plotter.properties)  # A new pattern from here on.
        recorder.lines.observe(
            command.name, command.values, tuple(interpreter.plotter.page_location)
        )
        if command.name in LINE_COMMANDS:
            continue
        if command.name in LABEL_COMMANDS:
            plotter = interpreter.plotter
            if command.name in {"LB", "CP"}:
                recorder.finish_stroke(plotter.properties)
            position, items = labels.command(
                command,
                tuple(plotter.page_location),
                plotter.page,
                plotter.pens.current(plotter.page),
            )
            plotter.move_to_abs(Vec2(plotter.page.user(position)))
            recorder.items.extend(items)
        elif command.name in POLYGON_COMMANDS:
            interpreter.plotter.polygon_command(command.name, command.values)
        elif command.name in PEN_COMMANDS:
            if command.name == "SP":
                recorder.finish_stroke(interpreter.plotter.properties)
            interpreter.plotter.pens.configure(command.name, command.values)
        elif command.name in CONFIGURATION:
            interpreter.plotter.configure(command.name, command.values)
        else:
            if command.name not in {"IN", "DF", "PU"}:
                interpreter.plotter.prepare_pen()
            args = [str(int(v) if v.is_integer() else v).encode("ascii") for v in command.values]
            interpreter.run([Command(command.name, args)])
    if interpreter.errors or interpreter.not_implemented_commands:
        raise PreviewError(
            f"HPGL renderer could not interpret input: {interpreter.errors or interpreter.not_implemented_commands}"
        )
    recorder.finish_stroke(interpreter.plotter.properties)
    drawing = Drawing(recorder.items).require_ink()
    return drawing, drawing.ink_frame()


def _dxf_player(data: bytes, dxf_units: str | None, default_units: str | None = None):
    """Render native DXF entities via ezdxf's frontend independently of read_dxf."""
    try:
        import pymupdf  # noqa: F401
        from ezdxf.addons.drawing import Frontend, recorder
    except ImportError as exc:
        raise PreviewError(install_hint("preview")) from exc
    from .dxf import dxf_errors, load_dxf, plot_context, visible_entities

    doc, scale = load_dxf(data, dxf_units, default_units)
    with dxf_errors():
        ctx = plot_context(doc)
        backend = recorder.Recorder()
        frontend = Frontend(ctx, backend)
        for entity, props in visible_entities(doc.modelspace().entities_in_redraw_order(), ctx):
            frontend.draw_entity(entity, props)
        backend.finalize()

    def mm(vertices):
        points = tuple((v.x * scale, v.y * scale) for v in vertices)
        for point in points:
            check_point(point)
        return points

    player = backend.player()
    extent = max(player.bbox().size, default=0) if player.bbox().has_data else 0
    # Small drawings need finer curves, as an image can enlarge them to thousands of pixels.
    tolerance = min(0.005 / scale, extent / 20_000) or 0.005 / scale

    def flatten(path):
        return mm(path.flattening(tolerance))

    items = []
    for record, style in player.recordings():
        pen = Pen(tuple(bytes.fromhex(style.color[1:7])), style.lineweight)
        if isinstance(record, recorder.PointsRecord):
            points = mm(record.points.vertices())
            items.append(Trace(points, pen) if len(points) <= 2 else Fill((points,), pen))
        elif isinstance(record, recorder.PathRecord):
            items.extend(Trace(flatten(path), pen) for path in record.path.sub_paths())
        elif isinstance(record, recorder.FilledPathsRecord):
            items.append(Fill(tuple(flatten(path) for path in record.paths), pen, "evenodd"))
        elif isinstance(record, recorder.SolidLinesRecord):
            items.extend(Trace(line, pen) for line in batched(mm(record.lines.vertices()), 2))
        else:
            raise PreviewError("Unsupported DXF drawing operation")
    return Drawing(items).require_ink(), scale


def _hpgl_image(hpgl: bytes, frame: Frame | None, dpi: float):
    drawing, ink_frame = _hpgl_player(hpgl, frame)
    return _drawing_image(drawing, frame or ink_frame, dpi), ink_frame


def _drawing_image(drawing: Drawing, frame: Frame, dpi: float):
    Image, _, _ = _image_modules()
    size = _pixel_size(frame, dpi)
    import pymupdf

    # ezdxf's PDF layout rounds page sizes to whole points. Draw its recordings
    # through PyMuPDF directly to preserve the physical frame and sub-point offsets.
    mm_to_pt = 72 / 25.4
    try:
        with pymupdf.open() as document:
            # MuPDF resets BOTH page dimensions if either side is below one point.
            # Keep the requested origin and crop the extra pixels after rasterization.
            page = document.new_page(
                width=max(1, frame.width * mm_to_pt), height=max(1, frame.height * mm_to_pt)
            )
            shape = page.new_shape()

            def on_page(points):
                return [
                    pymupdf.Point((x - frame.x) * mm_to_pt, (frame.y + frame.height - y) * mm_to_pt)
                    for x, y in points
                ]

            for item in drawing.items:
                color = tuple(v / 255 for v in item.pen.rgb)
                if isinstance(item, Fill):
                    for ring in item.contours:
                        shape.draw_polyline(on_page(ring))
                    shape.finish(color=None, fill=color, even_odd=item.rule == "evenodd")
                    continue
                points = on_page(item.points)
                width = item.pen.width * mm_to_pt
                if len(points) == 1:
                    shape.draw_circle(points[0], width / 2)
                    shape.finish(color=None, fill=color)
                else:
                    closed = points[0] == points[-1]
                    shape.draw_polyline(points[:-1] if closed else points)
                    shape.finish(color=color, width=width, closePath=closed)
            shape.commit()
            # PyMuPDF exposes joins but no miter limit. Set it in the PDF graphics state.
            stream = page.get_contents()[0]
            document.update_stream(
                stream, f"{MITER_LIMIT} M\n".encode() + document.xref_stream(stream)
            )
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(dpi / 72, dpi / 72), alpha=False)
            image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
        # PDF pixels use ceil; fix the shared pixel-grid boundary without rescaling ink.
        canvas = Image.new("RGB", size, "white")
        canvas.paste(image, (0, 0))
        return canvas
    except (ValueError, OSError, RuntimeError) as exc:
        raise PreviewError(f"Plot renderer failed: {exc}") from exc


GRID_MARGINS = (48, 12, 16, 28)  # Left, top, right and bottom pixels around the page.


def _grid(image, frame: Frame, dpi: int, spacing: float):
    """Lay the drawing over a millimeter grid labeled in page coordinates (Y up)."""
    if not math.isfinite(spacing) or spacing <= 0:
        raise ConversionError("Grid spacing must be a positive number of millimeters")
    Image, ImageChops, ImageDraw = _image_modules()
    scale = dpi / 25.4
    left, top, right, bottom = GRID_MARGINS
    width, height = image.size
    sheet = Image.new("RGB", (left + width + right, top + height + bottom), "white")
    sheet.paste(image, (left, top))
    grid = Image.new("RGB", sheet.size, "white")
    draw = ImageDraw.Draw(grid)
    every = max(1, math.ceil(40 / (spacing * scale)))  # Keep labels at least 40 px apart.
    for axis, start, extent in ((0, frame.x, frame.width), (1, frame.y, frame.height)):
        first, last = math.ceil(start / spacing), math.floor((start + extent) / spacing)
        if last - first > 2000:
            raise ConversionError("Too many grid lines. Increase the grid spacing")
        for i in range(first, last + 1):
            color = "#8fa6c8" if i % 5 == 0 else "#d3dcea"
            offset = round((i * spacing - start) * scale)
            if axis == 0:
                x = left + max(0, min(offset, width - 1))
                draw.line([(x, top), (x, top + height - 1)], fill=color)
                position, anchor = (x, top + height + 6), "mt"
            else:
                y = top + max(0, min(height - offset, height - 1))
                draw.line([(left, y), (left + width - 1, y)], fill=color)
                position, anchor = (left - 6, y), "rm"
            if i % every == 0:
                draw.text(position, f"{i * spacing:g}", anchor=anchor, fill="#43596b", font_size=13)
    draw.text((4, top + height + 6), "mm", fill="#43596b", font_size=13)
    # Multiplying keeps the ink on top while the grid shows through white paper.
    return ImageChops.multiply(sheet, grid)


def render_svg(
    svg: str,
    *,
    dpi: int = 300,
    page_size_mm: tuple[float, float] | None = None,
    grid_mm: float | None = None,
) -> bytes:
    """Render supported SVG to a white-background PNG, preserving physical scale."""
    frame = Frame.page(page_size_mm) if page_size_mm is not None else None
    image, source = _svg_image(svg, frame, dpi)
    if grid_mm is not None:
        image = _grid(image, frame or source, dpi, grid_mm)
    return _png(image, dpi)


def section_image(program, selected, page, isolated, dpi, grid):
    """Render a selection using the same geometry as section listing and DXF layers."""
    ids = {s.id for s in selected}
    drawing = Drawing([item for key, item in program.drawn(page) if key in ids])
    if not drawing.items:
        raise ConversionError("The selected sections draw nothing")
    whole = program.drawing(page)
    frame = page or (drawing if isolated else whole).ink_frame()
    image = _drawing_image(drawing, frame, dpi)
    if not isolated:
        Image, ImageChops, _ = _image_modules()
        behind = _drawing_image(whole, frame, dpi)
        faded = Image.blend(behind, Image.new("RGB", behind.size, "white"), 0.8)
        image = ImageChops.darker(faded, image)
    return _png(_grid(image, frame, dpi, grid), dpi)


def draft_png(drawing, frame, dpi):
    """Rasterize validated sheet geometry directly, bypassing PDF construction."""
    Image, _, _ = _image_modules()
    size = _pixel_size(frame, dpi)
    try:
        _cairosvg()  # Configures the native library search path on macOS.
        import cairocffi as cairo
    except PreviewError:
        return _png(_drawing_image(drawing, frame, dpi), dpi, compress_level=1)
    surface = cairo.ImageSurface(cairo.FORMAT_RGB24, *size)
    context = cairo.Context(surface)
    context.set_source_rgb(1, 1, 1)
    context.paint()
    context.set_miter_limit(MITER_LIMIT)
    context.scale(dpi / 25.4, -dpi / 25.4)
    context.translate(-frame.x, -frame.y - frame.height)

    def path(points):
        context.move_to(*points[0])
        for point in points[1:]:
            context.line_to(*point)
        if points[0] == points[-1]:
            context.close_path()

    for item in drawing.items:
        context.set_source_rgb(*(v / 255 for v in item.pen.rgb))
        if isinstance(item, Fill):
            context.set_fill_rule(
                cairo.FILL_RULE_EVEN_ODD if item.rule == "evenodd" else cairo.FILL_RULE_WINDING
            )
            for ring in item.contours:
                path(ring)
            context.fill()
        elif len(item.points) == 1:
            context.arc(*item.points[0], item.pen.width / 2, 0, math.tau)
            context.fill()
        else:
            context.set_line_width(item.pen.width)
            path(item.points)
            context.stroke()
    surface.flush()
    mode = "BGRX" if sys.byteorder == "little" else "XRGB"
    image = Image.frombytes("RGB", size, bytes(surface.get_data()), "raw", mode)
    return _png(image, dpi, compress_level=1)


def sheet_previews(data, page, dpi, spacing):
    """Rasterize once. The grid only needs a copy of the plotted page."""
    image, _ = _hpgl_image(data, page, dpi)
    return _png(image, dpi), _png(_grid(image, page, dpi, spacing), dpi)


def render_hpgl(
    hpgl: bytes,
    *,
    dpi: int = 300,
    page_size_mm: tuple[float, float] | None = None,
    grid_mm: float | None = None,
    background: bytes | None = None,
) -> bytes:
    """Rasterize raw HPGL directly with ezdxf/PyMuPDF, independently of conversion.

    A `background` program is drawn faded behind, on its frame, to show where the drawing sits.
    """
    frame = Frame.page(page_size_mm) if page_size_mm is not None else None
    if background is None:
        image, ink = _hpgl_image(hpgl, frame, dpi)
    else:
        Image, ImageChops, _ = _image_modules()
        behind, ink = _hpgl_image(background, frame, dpi)
        image, _ = _hpgl_image(hpgl, frame or ink, dpi)
        faded = Image.blend(behind, Image.new("RGB", behind.size, "white"), 0.8)
        image = ImageChops.darker(faded, image)
    if grid_mm is not None:
        image = _grid(image, frame or ink, dpi, grid_mm)
    return _png(image, dpi)


def render_dxf(
    dxf: bytes,
    *,
    dpi: int = 300,
    page_size_mm: tuple[float, float] | None = None,
    dxf_units: str | None = None,
    grid_mm: float | None = None,
) -> bytes:
    """Render DXF model space to PNG on a fitted or explicit physical frame."""
    drawing, _ = _dxf_player(dxf, dxf_units)
    frame = Frame.page(page_size_mm) if page_size_mm is not None else drawing.ink_frame()
    image = _drawing_image(drawing, frame, dpi)
    if grid_mm is not None:
        image = _grid(image, frame, dpi, grid_mm)
    return _png(image, dpi)


def file_format(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".dxf":
        return "dxf"
    if suffix == ".svg":
        return "svg"
    if suffix in {".hgl", ".hpgl", ".plt"}:
        return "hpgl"
    raise ConversionError(f"Unknown drawing extension {suffix!r}. Use .svg, .dxf or .hgl")


def _side_by_side(left, right, kinds):
    Image, _, ImageDraw = _image_modules()
    width, height = left.size
    panel_width = max(width, 180)
    sheet = Image.new("RGB", (panel_width * 2 + 48, height + 62), "#eef1f4")
    draw = ImageDraw.Draw(sheet)
    formats = {"svg": "SVG", "hpgl": "HP-GL/2", "dxf": "DXF"}
    for i, (caption, image) in enumerate([("Before", left), ("After", right)]):
        x = 16 + i * (panel_width + 16)
        draw.text((x, 13), caption, fill="#192d3e", font_size=18)
        draw.text(
            (x + panel_width, 16), formats[kinds[i]], anchor="rt", fill="#43596b", font_size=15
        )
        draw.rectangle((x, 46, x + panel_width - 1, 45 + height), fill="white")
        sheet.paste(image, (x + (panel_width - width) // 2, 46))
    return sheet


def compare_files(
    before: str | Path,
    after: str | Path,
    *,
    output_dir: str | Path,
    dpi: int = 300,
    page_size_mm: tuple[float, float] | None = None,
    dxf_units: str | None = None,
) -> dict:
    """Save paired renders and diagnostic overlays; return the JSON-compatible report."""
    Image, ImageChops, _ = _image_modules()
    before, after, output_dir = Path(before), Path(after), Path(output_dir)
    kinds = [file_format(before), file_format(after)]
    if kinds.count("hpgl") != 1:
        raise ConversionError("Comparison requires one HPGL file and one SVG or DXF file")
    if dxf_units is not None and "dxf" not in kinds:
        raise ConversionError("--dxf-units requires a DXF file")
    page = Frame.page(page_size_mm) if page_size_mm is not None else None
    if "dxf" in kinds:
        # A fitted window may start anywhere. Only an explicit page clips the HPGL at zero.
        paths = {kind: path for kind, path in zip(kinds, (before, after))}
        cad, scale = _dxf_player(paths["dxf"].read_bytes(), dxf_units)
        plot, _ = _hpgl_player(paths["hpgl"].read_bytes(), page)
        drawings = {"dxf": cad, "hpgl": plot}
        first, second = (drawings[kind] for kind in kinds)
        original, converted = first.ink_frame(), second.ink_frame()
        frame = page or original
        left, right = (_drawing_image(d, frame, dpi) for d in (first, second))
    elif kinds[0] == "svg":
        left, original = _svg_image(before.read_text(encoding="utf-8"), page, dpi)
        frame = page or original
        right, converted = _hpgl_image(after.read_bytes(), frame, dpi)
    else:
        left, original = _hpgl_image(before.read_bytes(), page, dpi)
        frame = page or original
        # A fitted SVG has its own local origin at the lower left of the ink frame.
        local = Frame.page((frame.width, frame.height))
        right, converted = _svg_image(after.read_text(encoding="utf-8"), local, dpi)
    width, height = left.size
    overlay = Image.merge(
        "RGB",
        (right.convert("L"), left.convert("L"), Image.new("L", left.size, 255)),
    )
    difference = ImageChops.difference(left, right)
    histogram = difference.convert("L").histogram()
    report = {
        "before": str(before),
        "after": str(after),
        "dpi": dpi,
        "frame_mm": asdict(frame),
        "pixel_size": list(left.size),
        "source_frames_mm": [asdict(original), asdict(converted)],
        "fit_translation_mm": [-frame.x, -frame.y],
        "different_pixel_fraction": sum(histogram[17:]) / (width * height),
        "pixel_difference_threshold": 16,
        "renderers": {name: version(name) for name in ("ezdxf", "PyMuPDF", "CairoSVG", "Pillow")},
        "interpretation": "Antialiasing and stroke appearance may differ. The images share a physical scale and were not aligned to match ink.",
    }
    if "dxf" in kinds:
        report["dxf_mm_per_unit"] = scale
    artifacts = {
        "before.png": left,
        "after.png": right,
        "side-by-side.png": _side_by_side(left, right, kinds),
        "overlay.png": overlay,
        "difference.png": difference,
    }
    # Complete rendering before touching output files.
    encoded = {name: _png(image, dpi) for name, image in artifacts.items()}
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, data in encoded.items():
        atomic_write(output_dir / name, data)
    atomic_write(output_dir / "report.json", (json.dumps(report, indent=2) + "\n").encode())
    return report
