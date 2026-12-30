# Contributing

You need [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/anteloc/x2cad.git
cd x2cad
uv sync --all-extras
```

`--all-extras` includes the `photo` extra, a large download. To leave it out, name the ones you
need, such as `uv sync --extra preview --extra cad --extra bricks`.

## Before you push

```sh
uv run --no-sync pytest -m 'not preview'
uv run --no-sync ruff check src tests tools
uv run --no-sync ruff format --check src tests tools
```

## Preview tests

These render drawings and compare the images. They need [Cairo](docs/previews.md#install-cairo).

```sh
uv run --no-sync pytest -m preview --basetemp=artifacts/pytest
```

- **Images:** they stay in `artifacts/pytest`. CI saves them as `drawing-comparisons`.
- **Reference tests:** some compare with GNU `hp2xx` and librsvg's `rsvg-convert`. On Debian or
  Ubuntu, install both with `sudo apt-get install hp2xx librsvg2-bin`. Put them on `PATH`, or set
  `HP2XX` to where hp2xx is.
- **Skipped tests:** reference tests skip if their program is missing, and LEGO tests that need
  real parts skip without the LDraw library. CI has the programs, but not the library.

## Performance

Use the [drawing benchmarks and agent evaluation guide](docs/performance.md)
to compare execution time, completion rates and drawing quality across workflows.
