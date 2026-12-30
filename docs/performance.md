# Drawing performance

## Choose the shortest useful check

Start a new drawing with `uv run x2cad init NAME --template TEMPLATE`.
Use a lowercase name with digits and hyphens. The command creates a new
`out/NAME/` and refuses to merge into an existing directory. The table below
lists all starters. The three photo starters include synthetic wireframe
inputs so they can run without downloading SAM.

```sh
uv run x2cad init museum --template building
uv run x2cad draw out/museum/*.py --check --json
uv run x2cad draw out/museum/museum.py --draft --timings
uv run x2cad draw out/museum/*.py --final
```

All five sheets use the dimensions in `out/museum/building_set/__init__.py`.
Edit that file for common changes. Run only trusted scripts. Drawing scripts
execute as Python in the same process, with their own directory on the import path.

| Mode | Output and use |
| --- | --- |
| `--check` | Validate geometry, ink bounds, labels and annotations without writing drawing files. Requires only the dependencies of the script. |
| `--draft` | HPGL and a fast page PNG up to 1500 pixels. Reuses interpreted geometry. Uses Cairo when available, with a PyMuPDF fallback. Photo overlays use 900 pixels unless cropped. |
| Default | HPGL, independent preview at 150 DPI, millimeter grid and photo overlays. The two sheet PNGs share one rasterization. |
| `--final` | HPGL and a page PNG with a 3000 pixel long edge. Include overlays only on explicit request. |

Use `--photo side` for one survey overlay and `--photo-crop LEFT TOP RIGHT BOTTOM`
for a 1500 pixel close-up in original image coordinates. Keep the final PNG
last since previews share its name. Old grids and overlays remain untouched
when a mode omits them. Use `to-img` for other image sizes.

Batch drawing prepares every sheet before publishing. A failed script or
render leaves existing drawings alone. Each destination is replaced atomically.
A disk error during publication can leave a partly updated batch. Script side
effects, Python imports and local computation caches are independent of publication.

Use `--timings` for milliseconds spent in the script, validation including
comparison with existing HPGL, rendering and overlays. Total excludes CLI
startup and file publication. `--json` returns the same timings and cache
counters, input, outputs, page, ink bounds, command and section counts,
complete warning strings, notes and section changes. A single script returns
an object, multiple scripts an array. A failed drawing returns an error object
and nonzero exit status. Script prints go to stderr in JSON mode.

## Reproduce the tooling measurements

From the checkout after `uv sync --all-extras` run the following.

```sh
uv run --no-sync python tools/benchmark.py --repeat 3
uv run --no-sync python tools/benchmark.py --starters plan building survey
uv run --no-sync python tools/benchmark.py --starters --sam > timings.json
```

The last command needs an LDraw library and locally cached SAM weights.
Use `--script PATH` for another trusted drawing. Benchmark outputs use a
temporary directory. The runner reports the first sample, median of subsequent
samples, peak process RSS, system and Python version. It measures CLI startup
in a subprocess. Other cases share an interpreter and installed dependencies.
Warm runs include parsing arguments, executing the script, drawing and publishing.
A repeated summary reuses a compiled plot. The first call can already benefit
from imports or disk caches populated by previous cases. For an empty geometry
cache use a fresh `XDG_CACHE_HOME` and keep the model cache available separately.

These are local medians in milliseconds on an Apple M4 with 16 GB of memory.
The original checkout and updated implementation used the same generated
sections and drafting fixture. Use these results as local reference measurements.

| Operation | Before | After |
| --- | ---: | ---: |
| Read and attribute 50 sections | 17.68 | 0.62 |
| 100 sections | 67.32 | 1.19 |
| 200 sections | 281.36 | 2.34 |
| 500 sections | 2027.79 | 6.33 |
| Compare 200 sections after an early edit | 562.39 | 4.79 |
| Repeat a 500-section summary after HPGL generation | 2082 | 0.053 |
| Repeat the drafting fixture summary | 116.9 | 3.29 |
| Independent drafting preview, 150 DPI | 195 | 197 |

The same drafting fixture took 16.5 ms to execute and check again, 48.2 ms
to draft and 240.9 ms to write the default outputs. Independent rendering
alone stayed near its original time. Most savings come from doing less work
between edits. Cold CLI help took 66 ms. Peak process RSS for the combined
starter and SAM run was 919 MiB, including CAD and ML imports.

| Starter | Check | Draft | Default | Final |
| --- | ---: | ---: | ---: | ---: |
| illustration | 3.1 | 11.8 | 45.3 | 82.6 |
| pattern | 3.2 | 14.5 | 42.0 | 74.7 |
| schematic | 1.9 | 5.5 | 17.1 | 23.1 |
| component | 5.3 | 17.4 | 97.8 | 70.5 |
| assembly | 10.1 | 21.8 | 98.1 | 70.8 |
| plan | 5.3 | 17.6 | 100.0 | 75.1 |
| building, all five sheets | 26.6 | 94.2 | 498.9 | 365.5 |
| bricks | 26.9 | 37.1 | 94.4 | 74.7 |
| mechanism | 20.6 | 35.9 | 74.2 | 103.5 |
| steps | 24.5 | 31.9 | 77.0 | 58.0 |
| photo | 4.0 | 24.1 | 61.7 | 38.9 |
| measured | 4.4 | 23.8 | 61.3 | 35.3 |
| survey | 15.4 | 57.5 | 145.8 | 44.1 |

The photo cases use measured pixels and manual lines. For a separate SAM
test, a first crop including model loading took 3.82 s. Warm medians were
299 ms for a new crop, 14.4 ms for a changed prompt on the same crop and
2.0 ms for an identical mask lookup. The benchmark measures mask inference
and cache access on a synthetic 1024 pixel crop. Real traces also include
resizing, smoothing, geometry checks and overlays.

### What gets reused

- One HPGL pass records geometry at comment boundaries, including inherited
  pen position, line pattern and polygon state. Extracting a section fails if
  removing earlier geometry changes its ink. Include the missing dependencies.
- Each plot reuses its last compiled bytes and geometry. LEGO views on the same
  plot share up to four projected scenes keyed by placement, orientation, studs
  and cut options. Mutable CAD solids are projected afresh.
- SAM retains eight recent crop embeddings in memory. An identical prompt can
  skip loading the model entirely. Change include/exclude points on the same
  crop to reuse its embedding. `refine=True` uses the box prediction as a prior
  for corrective points. `candidates=True` selects the best predicted score.
  Verify the overlay even when the score is high.
- Camera calibration, survey adjustment and individual line matches use their
  numeric inputs. Changing a mark invalidates dependent geometry. Moving a title
  on the sheet leaves the camera solution reusable.
- The local joblib cache lives in `$XDG_CACHE_HOME/x2cad` or `~/.cache/x2cad`.
  It contains derived photo data. Use a private, trusted directory. Approximate
  disk budgets are 64 MB for geometry, 160 MB for features and 200 MB for masks.
  Cache entries depend on helper source and package versions. The model weights
  use a separate Hugging Face cache.

## Evaluate agents separately

The museum session identified by the user ran Qwen4-Max in Qwen Code 0.32.0
in VS Code. It finished in 28 min 4 s. Model requests accounted for about
25 min 11 s and shell work about 117 s. There were 72 model requests,
151,998 generated tokens, a peak prompt of 207,439 tokens, 90 tool calls
and 32 edits. The first drawing attempt came roughly ten minutes in.
These are aggregate observations from one historical session. A new run
is needed to establish an agent speedup.

Run `uv run --no-sync python tools/agent_eval.py` to print the
[13 tasks](../tools/agent-evals.json). Give each task equal priority.
Use a fresh session per trial, with the same model, client, approval settings,
dependencies and time budget across revisions. Repeat each task at least three
times. Request the editable Python, HPGL and final PNG for every task. For
photo tasks supply the matching starter's inputs separately, including the
1200 × 700 × 600 mm wireframe dimensions for calibration. Provide identical
sources to both revisions. Include a second run with real project photos when
available. Avoid showing agents the expected template or routing hints.

Record completion and independent review separately. Inspect all sheets for
the requested features, scale and dimensions, visual clarity, clipped ink,
unexplained warnings and agreement between views. Check photo descriptions,
source coverage, overlays and uncertainty. Require the saved script to run.
Keep failed and timed-out trials in the denominator. Record a JSON line per
trial in a separate file for each model and revision. An illustrative record
looks like this.

```json
{"case":"plan","completed":true,"accepted":true,"seconds":180,"first_draft_s":48,"requests":9,"generated_tokens":7300,"max_prompt_tokens":14000,"tools":12,"edits":4,"model_s":150,"shell_s":8}
```

Compare with `uv run --no-sync python tools/agent_eval.py before.jsonl after.jsonl`.
Report completion and acceptance per workflow before comparing successful-run
medians. Record first usable preview time, model requests, generated tokens,
peak context, tool calls, edits and time in model and shell separately. Omit
unknown metrics. Include trial notes for routing mistakes, repeated failed
edits and stalls. Keep prompts and private session contents out of the metrics.

For the museum replay aim for a first draft within 3 minutes, completion within
14 minutes, at most 35 requests, 75,000 generated tokens and 45 tool calls,
with equal or better review results. Measure each other task against its own
baseline. Reject improvements that reduce completion or drawing quality.
