"""Measure the shared drawing pipeline and optional installed starters."""

import argparse
import json
import platform
import resource
import statistics
import subprocess
import sys
import time
from contextlib import chdir, redirect_stdout
from functools import partial
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from x2cad import Plot, render_hpgl
from x2cad.cli import TEMPLATES, _script_plot
from x2cad.cli import main as cli
from x2cad.hpgl import interpret
from x2cad.sections import Program, diff

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument(
        "--script", type=Path, action="append", help="Additional trusted drawing script"
    )
    parser.add_argument(
        "--starters",
        nargs="*",
        choices=sorted(p.stem for p in TEMPLATES.glob("*.py")),
        help="Named templates or all if empty. Needs their dependencies.",
    )
    parser.add_argument(
        "--sam", action="store_true", help="Benchmark the locally installed SAM weights offline"
    )
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be positive")
    results = {}

    def time_case(name, run):
        samples = []
        for _ in range(1 + args.repeat):
            start = time.perf_counter()
            run()
            samples.append(round(1000 * (time.perf_counter() - start), 3))
        results[name] = {"first_ms": samples[0], "median_ms": statistics.median(samples[1:])}

    time_case(
        "cold_cli",
        lambda: subprocess.run(
            [sys.executable, "-m", "x2cad", "--help"], stdout=subprocess.DEVNULL, check=True
        ),
    )
    for n in (50, 100, 200, 500):
        p = Plot(420, 297)
        for i in range(n):
            p.comment(f"element {i}")
            p.pen(1)
            p.line((i / 2, 10), (i / 2, 90))
        raw = p.hpgl()
        time_case(f"interpret_{n}", partial(interpret, raw))
        time_case(f"sections_{n}", lambda raw=raw: Program.read(raw).drawn())
        time_case(f"summary_{n}", p.summary)
        if n == 200:
            changed = raw.replace(b"PD0,3600;", b"PD0,3700;", 1)
            assert raw != changed
            time_case(
                "diff_200",
                lambda raw=raw, changed=changed: diff(Program.read(raw), Program.read(changed)),
            )

    def measure(name, scripts, directory):
        if len(scripts) == 1:
            build = partial(_script_plot, scripts[0])
            time_case(f"{name}.build", build)
            plot = build()
            time_case(f"{name}.summary", plot.summary)
            time_case(
                f"{name}.preview",
                partial(render_hpgl, plot.hpgl(), dpi=150, page_size_mm=plot.page),
            )
        for mode in ("check", "draft", "default", "final"):
            flags = [] if mode == "default" else [f"--{mode}"]
            if len(scripts) == 1:
                flags += ["-o", str(directory / f"{name}.hgl")]
            time_case(f"{name}.{mode}", partial(cli, ["draw", *map(str, scripts), *flags]))

    with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
        directory = Path(tmp).resolve()
        for path in [ROOT / "tests/fixtures/drawings/drafting.py", *(args.script or [])]:
            measure(path.stem, [path.resolve()], directory)
        if args.starters is not None:
            with chdir(directory):
                for name in args.starters or sorted(p.stem for p in TEMPLATES.glob("*.py")):
                    cli(["init", name, "--template", name])
                    measure(name, sorted(Path("out", name).glob("*.py")), directory)
        if args.sam:
            measure_sam(directory, time_case)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(
        json.dumps(
            {
                "system": platform.platform(),
                "python": platform.python_version(),
                "peak_mib": round(rss / (1024**2 if sys.platform == "darwin" else 1024), 1),
                "cases": results,
            },
            indent=2,
        )
    )


def measure_sam(directory, time_case):
    """Compare new crops, new prompts on one crop, and identical mask lookups."""
    import os
    from itertools import count

    os.environ["HF_HUB_OFFLINE"] = "1"
    from PIL import Image, ImageDraw

    from x2cad import photo

    photo.CACHE = directory / "sam"
    segment = photo._sam()
    image = Image.new("RGB", (1024, 1024), "white")
    ImageDraw.Draw(image).rectangle((256, 256, 768, 768), fill="black")
    box = [248, 248, 776, 776]
    trial = count()

    def crop():
        image.putpixel((0, 0), next(trial))
        segment(image, box, [], [])

    time_case("sam.crop", crop)
    time_case("sam.prompt", lambda: segment(image, box, [[500 + next(trial) % 100, 512]], [1]))
    time_case("sam.repeat", lambda: segment(image, box, [], []))


if __name__ == "__main__":
    main()
