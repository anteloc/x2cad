# x2cad

**Technical drawings as code.** Describe a drawing in a few lines of Python, or ask your AI agent
for it. Then take it to CAD as DXF, to the web as SVG, to a document as PNG, or to a pen plotter.

<img src="artifacts/cad-bracket.png" width="720" alt="A bearing bracket in front, top, section and isometric views">

## Install

You need Python 3.13 or later and [uv](https://docs.astral.sh/uv/). In your project, run:

```sh
uv add "x2cad[preview] @ git+https://github.com/anteloc/x2cad"
```

Starting from an empty folder? Run `uv init --bare` first.

### Extras

Extras are optional parts of a Python package. You name them in square brackets, such as `[preview]`
in the command above. x2cad on its own is small: it draws, and converts between SVG and HP-GL/2. Some
jobs need much larger libraries, such as a 3D engine or an AI model that finds shapes in photos. They
come as extras, so that you only download what you use.

| Extra | When... | Dependencies | Size |
| --- | --- | --- | --- |
| `preview` | You want to see your drawings, so nearly always: previews, PNG images and comparing two drawings. Includes `dxf`. | CairoSVG, PyMuPDF, ezdxf, Pillow | 150 MB |
| `dxf` | You only convert DXF files, such as on a server, and need no images | ezdxf, Pillow | 100 MB |
| `bricks` | You create LEGO schematics | NumPy, Shapely | 50 MB |
| `cad` | You draw views and sections of 3D models | build123d, with the OpenCascade 3D engine | 600 MB |
| `photo` | You turn photos into schematics, or trace something in them | PyTorch, Transformers, SciPy, and the SAM 2.1 model, downloaded on first use | 1 GB to 6 GB, depending on the OS |

Sizes are approximate, on disk, and extras share some libraries. To install several, separate them
with commas, as in `x2cad[preview,bricks]`.

To show SVG files, `preview` also needs [Cairo](docs/previews.md#install-cairo), which you install
separately.

For example, to create LEGO schematics:

1. Repeat the install command with the `bricks` extra:

   ```sh
   uv add "x2cad[preview,bricks] @ git+https://github.com/anteloc/x2cad"
   ```

2. Get the LDraw parts library, which has the shapes of the bricks. BrickLink Studio includes it, so
   if you have Studio, skip this step. If not, download
   [complete.zip](https://library.ldraw.org/library/updates/complete.zip) (137 MB) and unzip it in
   your home folder.

3. Check that x2cad finds the parts:

   ```sh
   uv run x2cad parts brick 2 x 4
   ```

   The first one listed is `3001`, the classic 2 x 4 brick.

4. [Ask your agent](#design-a-lego-build) for a build, or write the script yourself with the
   [x2cad-bricks](skills/x2cad-bricks/SKILL.md) guide.

## Your first drawing

Save this as `plate.py`:

```python
from x2cad import Plot
from x2cad import drafting as d

plot = Plot(120, 80)  # The page in millimeters, with (0, 0) at the bottom left
d.pens(plot)  # Thick lines for the part, thin ones for its dimensions

plot.comment("Plate with a hole in each corner")
plot.rect((30, 25), (60, 40))
for x in (38, 82):
    for y in (33, 57):
        plot.circle((x, y), 3)

plot.comment("Dimensions")
view = d.View(plot, (0, 0), scale=1)
view.linear((30, 25), (90, 25), -10)  # 10 mm below the plate. It measures the 60 itself.
view.linear((30, 25), (30, 65), 10)
view.leader((82, 60), (95, 72), "4 X Ø6")
```

Now draw it:

```sh
uv run x2cad draw plate.py
```

![The plate with its dimensions, over a millimeter grid](artifacts/readme/first-drawing.png)

You get three files:

- **`plate.hgl`** is the drawing, in HP-GL/2, the language of pen plotters. It is plain text, so you
  can read it and diff it.
- **`plate.png`** is a preview.
- **`plate-grid.png`** is the preview above. Its grid tells you where everything is, so you know
  which numbers to change. Edit the script, draw again, and repeat until it is right.

`draw` also warns you about common mistakes, such as overlapping text or lines that run off the page.

## Convert

Turn the drawing into the format you need. It keeps its real size:

```sh
uv run x2cad to-dxf plate.hgl -o plate.dxf
uv run x2cad to-svg plate.hgl -o plate.svg
uv run x2cad to-img plate.hgl -o plate-large.png
```

It works the other way too. `to-hpgl` turns an SVG or DXF file into HP-GL/2:

```sh
uv run x2cad to-hpgl plate.svg -o plotter.hgl
```

## Let your agent draw

x2cad comes with skills that teach AI agents to draw, look at the result and fix it. Add them to
your project with Node.js 22.20 or later:

```sh
npx skills add anteloc/x2cad --skill 'x2cad-*'
```

| Skill | What it is for | [Extra](#extras) |
| --- | --- | --- |
| [x2cad-dsl](skills/x2cad-dsl/SKILL.md) | Drawing anything in 2D, checking the result and fixing it. The other skills build on this one. | |
| [x2cad-drafting](skills/x2cad-drafting/SKILL.md) | Technical drawings with sheets, dimensions, sections and parts lists, also from [build123d](https://build123d.readthedocs.io) 3D models | `cad`, only for 3D models |
| [x2cad-bricks](skills/x2cad-bricks/SKILL.md) | LEGO schematics from real [LDraw](https://www.ldraw.org) parts: floor plans, facades, building steps and parts lists | `bricks` |
| [x2cad-photo](skills/x2cad-photo/SKILL.md) | Turning photos into schematics, or tracing something in a photo | `photo` |
| [x2cad-survey](skills/x2cad-survey/SKILL.md) | Measuring a real thing from several photos, to draw it from every side | `photo` |

The skills also tell the agent which extras a drawing needs, so that it can ask you to add them. They
read well as guides for people too. Then just ask. Here are three things to try.

### Make a technical drawing

Machine parts, assemblies, floor plans, architectural designs: describe what you need, and what the
drawing must show.

> Draw a Ø40 shaft on two ball bearings, with a spring and a key. Add a section through the key,
> a detail of the threaded end, and a parts list.

<img src="artifacts/drafting.png" width="640" alt="The shaft assembly with a section, a detail, a parts list and a title block">

A floor plan works the same way:

> Draw the floor plan of a two-bedroom flat at 1:50, with the walls, doors and windows, the size of
> every room, and a title block.

### Turn photos into schematics

> Here are five photos of a Porsche 911 Dakar, and its data sheet. Draw its side, front, rear and
> top views, with dimensions.

One of the photos:

<img src="artifacts/readme/porsche-photo.jpg" width="480" alt="The right side of a Porsche 911 Dakar">

And the drawing. Sizes in parentheses were measured in the photos, and the rest are Porsche's:

<img src="artifacts/readme/porsche-schematics.png" width="640" alt="The Porsche in side, front, rear and top views, with dimensions">

<sub>[Photo](https://commons.wikimedia.org/wiki/File:Porsche_911_Dakar_(992)_(side_view)_at_14th_Ibaraki_Vintage_Car_Show.jpg)
by Aos.1905, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), made smaller. The drawing is
traced from it and four more by the same author. It is not an official Porsche drawing.</sub>

### Design a LEGO build

> Design a modern art museum in LEGO, with curved white sails, a glass atrium and a gallery raised
> on columns. Show it from every side, with its size in studs.

<img src="artifacts/readme/museum.png" width="49%" alt="The LEGO museum from the front left"> <img src="artifacts/readme/museum-views.png" width="49%" alt="The LEGO museum from the front, left, right, back and top">

## Learn more

- **Convert:** [SVG and HP-GL/2](docs/converting.md), [DXF](docs/dxf.md) and [PNG](docs/images.md)
- **Check a conversion:** [render and compare drawings](docs/previews.md)
- **Know the details:** [text](docs/text.md), [curves](docs/curves.md),
  [CSS and repeated shapes in SVG](docs/svg-reuse.md), and [scaling and clipping](docs/scaling.md)
- **Know the limits:** [what is supported, and how exact it is](docs/feasibility.md), and
  [files from other programs](docs/interoperability.md)
- **See complete drawings:** a LEGO [townhouse](examples/brick-townhouse/brick-townhouse.py) and
  [piston engine](examples/piston-engine/piston-engine.py), each with its script
- **Work on x2cad:** [contributing guide](CONTRIBUTING.md)

## License

The code is under the [GNU AGPL v3](LICENSE), and the documentation under
[CC BY-SA 4.0](CC-BY-SA-4.0). x2cad includes [ldraw2svg](https://github.com/anteloc/ldraw2svg)
under its [MIT license](src/x2cad/_vendor/ldraw2svg.LICENSE). The LEGO drawings show parts from the
LDraw Parts Library, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

LEGO® is a trademark of the LEGO Group, which does not sponsor, authorize or endorse this project.
