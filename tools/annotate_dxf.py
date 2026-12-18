"""Turn DXF drawings into HP-GL/2 programs with named CO sections, ready to review and refine.

usage: uv run --extra preview python -I tools/annotate_dxf.py DXF_OR_DIR... [-o OUT_DIR]
           [--settings FILE.toml] [--write-settings FILE.toml] [--units mm] [--kind auto]

OUT_DIR defaults to out/. For each drawing, OUT_DIR/<stem>/ gets:
  <stem>.hgl, <stem>-annotated.hgl   the plain plot, and the same ink grouped into CO sections
  <stem>.svg, <stem>-annotated.svg   both converted to SVG, at the drawing's real size
  <stem>.png, <stem>-annotated.png   previews of the SVGs, scaled to a 300 mm long side
  <stem>-review.png                  each section in its own colour over a legend: check this
  <stem>-hints.json                  what the DXF says about itself: layers, linetypes, blocks,
                                     text labels, units, what was left out, and warnings
OUT_DIR/summary.md lists the drawings and their warnings.

To refine: look at every review sheet, write corrections into a settings file (start from the
one --write-settings makes), and run again with --settings. See tools/dxf_annotation/settings.py.

Run with -I because DXF files are untrusted input. This script adds its own folder to the path.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dxf_annotation import settings as settings_file
from dxf_annotation.prepare import MM_PER_UNIT, dump, prepare
from dxf_annotation.preview import drawn, preview_png, review_png, same_picture
from dxf_annotation.sections import Settings, annotate, sections

from x2cad import ConversionError, dxf_to_hpgl, hpgl_to_svg, read_hpgl
from x2cad.sections import Program

# Paper sides in mm. A drawing that declares meters and spans one of these in thousands is
# almost always a sheet drawn in millimeters.
SHEETS = (1682, 1189, 841, 594, 420, 297, 210, 1117.6, 863.6, 558.8, 431.8, 279.4, 215.9)
WATERMARK = ("SOLIDWORKS", "EDUCATIONAL", "INSTRUCTIONAL", "AUTODESK")


def warnings(prepared, size) -> list[str]:
    found = []
    if prepared.declared_units is None:
        found.append(f"The DXF declares no units: read as {prepared.units}")
    longest = max(size)
    if prepared.units == "m" and any(abs(longest / 1000 - side) <= 0.01 * side for side in SHEETS):
        found.append(
            "Declared as meters, but the size is a paper sheet in millimeters: try --units mm"
        )
    elif longest > 200_000 or longest < 10:
        found.append(f"A {longest / 1000:,.3f} m drawing: check the units")
    return found


def title(prepared) -> str | None:
    """The tallest label that is no watermark: most often the drawing's title."""
    candidates = [lb for lb in prepared.labels if not any(w in lb.text.upper() for w in WATERMARK)]
    return max(candidates, key=lambda lb: lb.height).text if candidates else None


def hints(prepared, path, size, part, found, notes) -> dict:
    layers = {}
    for entity in prepared.doc.modelspace():
        layer = layers.setdefault(entity.dxf.layer, {"entities": {}, "linetypes": {}, "blocks": {}})
        handle = entity.dxf.handle
        for key, value in (
            ("entities", entity.dxftype()),
            ("linetypes", prepared.linetypes.get(handle, "CONTINUOUS")),
            ("blocks", prepared.blocks.get(handle)),
        ):
            if value and not value.startswith("*"):
                layer[key][value] = layer[key].get(value, 0) + 1
    for name, layer in layers.items():
        layer["description"] = prepared.descriptions.get(name)
        layer["labels"] = [lb.text for lb in prepared.labels if lb.layer == name]
    orphans = sorted({lb.layer for lb in prepared.labels} - set(layers))
    return {
        "source": str(path),
        "units": prepared.units,
        "declared_units": prepared.declared_units,
        "size_mm": [round(v, 3) for v in size],
        "kind": "part" if part else "plan",
        "title": title(prepared),
        "warnings": notes,
        "left_out": dict(prepared.dropped),
        "layers": layers,
        "labels_on_layers_without_ink": {
            name: [lb.text for lb in prepared.labels if lb.layer == name] for name in orphans
        },
        "sections": [{"id": s.id, "text": s.text, "strokes": len(s.items)} for s in found],
    }


def build(path: Path, out: Path, settings: Settings, previews: bool) -> dict:
    prepared = prepare(path, settings.units)
    original = dxf_to_hpgl(dump(prepared.doc), dxf_units=prepared.units)
    found, part = sections(prepared, settings)
    annotated = annotate(found)
    if drawn(original) != drawn(annotated):
        raise ConversionError("The annotated program draws something else")
    if len(Program.read(annotated).sections) != len(found):
        raise ConversionError("Section ids are not unique")
    ink = read_hpgl(original).ink_frame()
    size = (ink.width, ink.height)
    notes = warnings(prepared, size)
    folder = out / path.stem
    folder.mkdir(parents=True, exist_ok=True)
    pngs = []
    for name, hpgl in ((path.stem, original), (f"{path.stem}-annotated", annotated)):
        (folder / f"{name}.hgl").write_bytes(hpgl)
        svg = hpgl_to_svg(hpgl)
        (folder / f"{name}.svg").write_text(svg, encoding="utf-8")
        if previews:
            pngs.append(preview_png(svg))
            (folder / f"{name}.png").write_bytes(pngs[-1])
    if previews:
        if not same_picture(*pngs):
            notes.append("Regrouping changed over 1% of the preview: overlapping fills and lines")
        heading = f"{path.stem}  units={prepared.units}  {'part' if part else 'plan'}  left out={dict(prepared.dropped)}"
        (folder / f"{path.stem}-review.png").write_bytes(review_png(found, heading))
    report = hints(prepared, path, size, part, found, notes)
    (folder / f"{path.stem}-hints.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    resolved = Settings(
        prepared.units, "part" if part else "plan", settings.split, {}, settings.blocks
    )
    resolved.text = {s.id: s.text for s in found}
    return report | {"settings": resolved}


def inputs(paths: list[Path]) -> list[Path]:
    found = []
    for path in paths:
        found += (
            sorted(p for p in path.rglob("*") if p.suffix.lower() == ".dxf")
            if path.is_dir()
            else [path]
        )
    stems = [p.stem for p in found]
    if repeated := sorted({s for s in stems if stems.count(s) > 1}):
        raise SystemExit(f"Two inputs share the stem {repeated[0]!r}: their outputs would collide")
    return found


def summary(reports: list[dict], failures: list[str]) -> str:
    lines = ["# Annotated DXF drawings", ""]
    lines += [
        "| Drawing | Size (mm) | Units | Kind | Sections | Left out | Warnings |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in reports:
        stem = Path(r["source"]).stem
        w, h = r["size_mm"]
        left = ", ".join(f"{n} {k.lower()}" for k, n in r["left_out"].items()) or "nothing"
        lines.append(
            f"| [{stem}]({stem}/{stem}-review.png) | {w:,.0f} × {h:,.0f} | {r['units']} | {r['kind']} "
            f"| {len(r['sections'])} | {left} | {'. '.join(r['warnings'])} |"
        )
    lines += ["", *(f"- Failed: {f}" for f in failures)] if failures else []
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("inputs", nargs="+", type=Path, help="DXF files, or folders to search")
    parser.add_argument("-o", "--output", type=Path, default=Path("out"), help="Default: out/")
    parser.add_argument("--settings", type=Path, help="TOML file of per-drawing corrections")
    parser.add_argument("--write-settings", type=Path, help="Write the settings used, to edit")
    parser.add_argument("--units", choices=sorted(MM_PER_UNIT), help="Units for every input")
    parser.add_argument("--kind", choices=sorted(settings_file.KINDS), help="Kind for every input")
    parser.add_argument("--no-preview", action="store_true", help="Skip the PNGs")
    args = parser.parse_args()
    known = settings_file.load(args.settings)
    reports, failures, used = [], [], {}
    for path in inputs(args.inputs):
        settings = known.get(path.stem, Settings())
        settings.units = args.units or settings.units
        settings.kind = args.kind or settings.kind
        try:
            report = build(path, args.output, settings, not args.no_preview)
        except (ConversionError, OSError, ValueError, LookupError, AssertionError) as exc:
            failures.append(f"{path}: {type(exc).__name__}: {exc}")
            print(f"FAIL  {path.stem}: {exc}")
            continue
        used[path.stem] = report.pop("settings")
        reports.append(report)
        flags = f"  ({'; '.join(report['warnings'])})" if report["warnings"] else ""
        print(f"ok    {path.stem}: {len(report['sections'])} sections, {report['kind']}{flags}")
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.md").write_text(summary(reports, failures), encoding="utf-8")
    if args.write_settings:
        args.write_settings.write_text(settings_file.dump(used), encoding="utf-8")
    print(f"{len(reports)} annotated, {len(failures)} failed. See {args.output / 'summary.md'}")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
