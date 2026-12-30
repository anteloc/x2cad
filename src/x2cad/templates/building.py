"""Shared dimensions for three plans, a section and two elevations."""

from x2cad import drafting as d
from x2cad.architecture import Building, Opening, Plan

model = Building(50000, 40000, (5500, 4500, 4500))
titles = ("Ground floor", "Level 2", "Level 3", "Section", "Elevations")
sheets = d.SheetSet("MUSEUM CONCEPT", titles, scale=1 / 200)
bays = [(x, 4000) for x in range(3000, model.width - 4000, 8000)]


def sheet(number):
    plot, area = sheets.new(number)
    w, h = model.width, model.depth

    def layout(box, width, height):
        return d.fit(plot, box, (0, 0, width, height), scale=sheets.scale)

    if number <= len(model.heights):
        place = layout(area, w, h)
        view = Plan(plot, place.origin, place.scale)
        plot.comment("Envelope", id="envelope")
        entry = [Opening(23000, 4000, "double")] if number == 1 else []
        model.perimeter(view, south=entry, north=[Opening(x, width, "window") for x, width in bays])
        plot.comment("Circulation", id="core")
        view.wall((0, 9000), (w, 9000), openings=[Opening(22000, 6000, "gap")])
        view.stairs((2000, 1000), (3000, 7000), 26, landing=1400)
        view.room("LOBBY" if number == 1 else "LANDING", (6000, 100), (16000, 8800), area=False)
        plot.comment("Gallery", id="gallery")
        view.columns((10000, 16000), 4, 3, (10000, 9000))
        view.room(f"GALLERY {number}", (100, 9100), (w - 200, h - 9200))
    elif number == 4:
        view = layout(area, w, model.levels[-1])
        plot.comment("Section", id="section")
        model.section(view)
        view.linear((0, 0), (0, model.levels[-1]), 14)
    else:
        for end, box in enumerate(d.cells(area, 1, 2)):
            plot.comment("East" if end else "North")
            view = layout(box, h if end else w, model.levels[-1])
            model.elevation(view, end=end, windows=[] if end else bays)
        return plot
    view.linear((0, 0), (w, 0), -9)
    return plot
