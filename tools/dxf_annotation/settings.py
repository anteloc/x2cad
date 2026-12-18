"""Read and write the TOML file of per-drawing corrections, keyed by file stem.

[drawings."qcad__flange"]
units = "mm"                          # mm, cm, m, in or ft, whatever the header says
kind = "part"                         # auto, part or plan
split = { "0" = "shape" }             # layer -> none, shape, type, block or linetype
blocks = { B1 = "Desk with chair" }   # block name -> what it is

[drawings."qcad__flange".text]        # section id -> description
"layer-0" = "Visible outlines of the flange in four views"
"""

import json
import tomllib
from pathlib import Path

from x2cad import ConversionError

from .prepare import MM_PER_UNIT
from .sections import SPLITS, Settings

KINDS = {"auto", "part", "plan"}


def check(stem: str, settings: Settings) -> Settings:
    problems = []
    if settings.units not in (None, *MM_PER_UNIT):
        problems.append(f"units {settings.units!r}")
    if settings.kind not in KINDS:
        problems.append(f"kind {settings.kind!r}")
    problems += [f"split {mode!r}" for mode in settings.split.values() if mode not in SPLITS]
    if problems:
        raise ConversionError(f"Settings for {stem}: unknown {', '.join(problems)}")
    return settings


def load(path: Path | None) -> dict[str, Settings]:
    if path is None:
        return {}
    drawings = tomllib.loads(path.read_text(encoding="utf-8")).get("drawings", {})
    try:
        return {stem: check(stem, Settings(**values)) for stem, values in drawings.items()}
    except TypeError as exc:  # An unknown key
        raise ConversionError(f"Settings file {path}: {exc}") from None


def dump(drawings: dict[str, Settings]) -> str:
    """TOML for the drawings. JSON strings are valid TOML strings."""

    def inline(table):
        return (
            "{ " + ", ".join(f"{json.dumps(k)} = {json.dumps(v)}" for k, v in table.items()) + " }"
        )

    lines = ["# Corrections for annotate_dxf.py. Edit, then run again with --settings.", ""]
    for stem, s in drawings.items():
        lines.append(f"[drawings.{json.dumps(stem)}]")
        lines += [f"units = {json.dumps(s.units)}"] if s.units else []
        lines.append(f"kind = {json.dumps(s.kind)}")
        lines += [
            f"{name} = {inline(t)}" for name, t in (("split", s.split), ("blocks", s.blocks)) if t
        ]
        lines += ["", f"[drawings.{json.dumps(stem)}.text]"]
        lines += [f"{json.dumps(key)} = {json.dumps(text)}" for key, text in s.text.items()]
        lines.append("")
    return "\n".join(lines)
