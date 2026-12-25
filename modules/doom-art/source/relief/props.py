"""What stands about in tales-rust's sectors, made of cubes as its walls are: crates, barricades,
columns, bulkheads, the terminals of its command rooms, and what sector 1's generator bay and pump hall hold.

An area's `prop_shapes` are boxes laid over each other, measured in cells; here they are drawn in cubes, sixteen to a cell,
from the middle of the cell on its floor: x to the east, y to the south, z up. A box right through a prop shows on both of its
faces. Whatever is a detail is let in or painted on, never stood out, so that nobody who walks past catches on it.

    python3 modules/doom-art/source/relief/props.py modules/tales-rust/generators.json
writes them into every sector there, each in its own plates.
"""
import json
import sys
from pathlib import Path

CELL = 16
# What crates are made of where there is water, light enough to float: struts, sides, bands.
FLOATING = ("crate_strut", "crate_side", "crate_band")
#        its plates, what a weak bulkhead is patched with
SECTORS = {"phobos_sector_1": ("olive_plate", "rust"), "phobos_sector_2": ("ochre_plate", "rust"), "phobos_sector_3": ("tech_tan", "flesh")}


class Prop:
    def __init__(self):
        self.boxes = []

    def put(self, x, y, z, wide, deep, high, stuff, by=None, times=1):
        box = {"min": [x / CELL, y / CELL, z / CELL], "max": [(x + wide) / CELL, (y + deep) / CELL, (z + high) / CELL]}
        if stuff:
            box["surface"] = stuff
        if by:
            box["repeat"] = {"by": [step / CELL for step in by], "times": times}
        self.boxes.append(box)
        return self

    def cut(self, x, y, z, wide, deep, high, **more):
        return self.put(x, y, z, wide, deep, high, None, **more)

    def both(self, x, z, wide, high, face):
        """Lets a panel a cube into the southern and the northern face, which lie `face` cubes from the middle."""
        return self.cut(x, -face, z, wide, 1, high).cut(x, face - 1, z, wide, 1, high)


def crate(strut, sides, band, p=None, x=-7, y=-7, z=0, wide=14, high=14):
    """Two runners, four sides let in between their edges with a warning band about them, and a lid held by four latches."""
    p, far, panel, lid = p or Prop(), wide - 1, wide - 4, z + high
    p.put(x, y, z, wide, wide, high, strut)
    p.put(x + 1, y + 1, z + 2, wide - 2, wide - 2, high - 6, sides).put(x + 1, y + 1, z + 4, wide - 2, wide - 2, 3, band)
    p.put(x + 1, y + 1, lid - 4, wide - 2, wide - 2, 1, "black")
    for side in (0, far):
        p.cut(x + 2, y + side, z + 2, panel, 1, high - 7).cut(x + side, y + 2, z + 2, 1, panel, high - 7)
        p.cut(x, y + side, lid - 4, wide, 1, 1).cut(x + side, y, lid - 4, 1, wide, 1)
        p.put(x + 2, y + side, lid - 5, 2, 1, 3, "ochre_plate", by=(wide - 6, 0, 0), times=2)
        p.put(x + side, y, z + 1, 1, wide, 1, "dark_steel", by=(0, 0, high - 7), times=2)
    p.put(x + 2, y + 2, lid - 2, panel, panel, 1, sides).cut(x + 2, y + 2, lid - 1, panel, panel, 1).put(x + wide // 2 - 1, y + 2, lid - 1, 2, panel, 1, strut)
    return p.cut(x, y + 3, z, wide, wide - 6, 1)


def crate_stack(strut, sides, band):
    """A crate with a smaller one on it."""
    return crate(strut, sides, band, crate(strut, sides, band, high=13), x=-5, y=-7, z=13, wide=12, high=11)


def barricade(plates):
    """Waist-high cover: two posts, a striped rail along the top and two plates let into either face."""
    p = Prop().put(-8, -3, 0, 16, 6, 3, "dark_steel").put(-8, -2, 3, 16, 4, 12, "steel_wall").put(-5, -1, 4, 10, 2, 10, plates)
    p.both(-5, 4, 10, 4, 2).both(-5, 9, 10, 5, 2)
    p.put(-4, -1, 4, 1, 2, 1, "black", by=(7, 0, 0), times=2).put(-4, -1, 13, 1, 2, 1, "black", by=(7, 0, 0), times=2)
    p.put(-8, -3, 15, 16, 6, 3, "hazard")
    for x in (-8, 6):
        p.put(x, -3, 0, 2, 6, 18, "steel_wall")
    p.put(-7, -3, 4, 1, 6, 1, "black", by=(0, 0, 4), times=3).put(6, -3, 4, 1, 6, 1, "black", by=(0, 0, 4), times=3)
    return p.put(-7, -3, 15, 1, 6, 1, "amber_glow").put(6, -3, 15, 1, 6, 1, "amber_glow")


def column(plates):
    """A shaft with a pipe let into every side, a striped collar with a lamp on each, and a foot and a head."""
    p = Prop().put(-4, -4, 0, 8, 8, 40, "steel_wall").put(-1, -4, 8, 2, 8, 24, "copper").put(-4, -1, 8, 8, 2, 24, "copper")
    p.both(-1, 8, 2, 24, 4).cut(-4, -1, 8, 1, 2, 24).cut(3, -1, 8, 1, 2, 24)
    p.put(-6, -6, 0, 12, 12, 4, "dark_steel").put(-5, -5, 4, 10, 10, 2, plates)
    p.put(-5, -5, 17, 10, 10, 5, "hazard").put(-1, -5, 18, 2, 10, 3, "amber_glow").put(-5, -1, 18, 10, 2, 3, "amber_glow")
    return p.put(-5, -5, 34, 10, 10, 2, plates).put(-6, -6, 36, 12, 12, 4, "dark_steel")


def bulkhead(plates, patch):
    """A wall's worth of door: ribs at its ends, slats above, a striped band, and below a patch that will not hold for long."""
    p = Prop().put(-8, -2, 0, 16, 4, 40, "comp_bank")
    p.put(-5, -1, 6, 10, 2, 9, patch).both(-5, 6, 10, 9, 2)
    p.put(-5, -1, 24, 10, 2, 11, "black").both(-5, 24, 10, 11, 2).put(-5, -2, 25, 10, 4, 1, "steel_wall", by=(0, 0, 3), times=4)
    p.put(-8, -2, 17, 16, 4, 5, "hazard")
    for x in (-8, 6):
        p.put(x, -3, 0, 2, 6, 40, "steel_wall")
    for x in (-7, 6):
        p.put(x, -3, 6, 1, 6, 1, "black", by=(0, 0, 6), times=5)
    return p.put(-8, -3, 0, 16, 6, 4, "dark_steel").put(-8, -3, 37, 16, 6, 3, plates)


def terminal(plates):
    """A stand to be read from all four sides: a screen let into each, a shelf of keys under it and a lit band over it."""
    p = Prop().put(-5, -5, 2, 10, 10, 19, "steel_wall").put(-6, -6, 0, 12, 12, 2, "dark_steel")
    p.put(-3, -5, 3, 6, 10, 4, plates).put(-5, -3, 3, 10, 6, 4, plates).put(-3, -4, 12, 6, 8, 5, "screen").put(-4, -3, 12, 8, 6, 5, "screen")
    p.both(-3, 3, 6, 4, 5).cut(-5, -3, 3, 1, 6, 4).cut(4, -3, 3, 1, 6, 4).both(-3, 12, 6, 5, 5).cut(-5, -3, 12, 1, 6, 5).cut(4, -3, 12, 1, 6, 5)
    p.put(-6, -6, 8, 12, 12, 2, "steel_wall").put(-4, -6, 9, 1, 12, 1, "white", by=(2, 0, 0), times=5).put(-6, -4, 9, 12, 1, 1, "white", by=(0, 2, 0), times=5)
    p.put(0, -6, 9, 1, 12, 1, "red").put(-5, -5, 10, 10, 10, 1, "steel_wall")
    return p.put(-5, -5, 19, 10, 10, 2, "light_strip").put(-6, -6, 21, 12, 12, 1, "dark_steel")


# ---- the generator bay ----


def generator(plates):
    """An engine with finned sides and a tank on it, an alternator behind bars beside it, an exhaust, and a panel to read."""
    p = Prop().put(-16, -10, 0, 32, 20, 4, "dark_steel").put(-16, -10, 1, 4, 20, 2, "hazard").put(12, -10, 1, 4, 20, 2, "hazard")
    p.put(-14, -8, 4, 20, 16, 14, "ochre_plate")
    for y in (-8, 7):
        p.put(-13, y, 6, 18, 1, 9, "black").put(-13, y, 6, 1, 1, 9, "ochre_plate", by=(2, 0, 0), times=9)
    p.put(-14, -8, 16, 20, 16, 1, "steel_wall")
    p.put(6, -7, 4, 9, 14, 11, "steel_wall").put(14, -5, 6, 1, 10, 7, "black").put(14, -5, 7, 1, 10, 1, "steel_wall", by=(0, 0, 2), times=3)
    p.put(-12, -5, 18, 14, 10, 4, plates).put(-8, -5, 18, 1, 10, 4, "dark_steel", by=(6, 0, 0), times=2)
    p.put(-9, -2, 22, 4, 4, 14, "rust").put(-10, -3, 22, 6, 6, 1, "dark_steel").put(-10, -3, 32, 6, 6, 1, "dark_steel").put(-8, -1, 34, 2, 2, 2, "black")
    p.put(7, -8, 7, 7, 1, 6, "black").put(8, -8, 9, 3, 1, 3, "screen").put(12, -8, 11, 1, 1, 1, "red_glow").put(12, -8, 9, 1, 1, 1, "amber_glow")
    return p.put(8, -8, 7, 1, 1, 1, "white", by=(2, 0, 0), times=3)


def bay_panel(plates):
    """A wall's worth of partition, thin and light enough for a blast to blow out: ribs at its ends, a striped rail, and a plate let into either face under and over it."""
    p = Prop().put(-8, -2, 0, 16, 4, 44, "panel_sheet")
    for z, high, plate in ((5, 13, plates), (24, 15, "panel_blue")):
        p.cut(-6, -2, z, 12, 4, high).put(-6, -1, z, 12, 2, high, plate)
    p.put(-1, -2, 24, 2, 4, 15, "panel_rail")
    for x in (-8, 7):
        p.put(x, -2, 7, 1, 4, 1, "panel_rail", by=(0, 0, 9), times=4)
    return p.put(-8, -2, 0, 16, 4, 4, "panel_rail").put(-8, -2, 20, 16, 4, 2, "panel_hazard").put(-8, -2, 41, 16, 4, 3, "panel_rail")


# ---- the pump hall ----


def deck(lamp=False, lip=False, post=False):
    """A metre of tread plate two metres up, coffered underneath; with a tube between its beams, a kerb to step over, a post under it."""
    p = Prop()
    if post:
        p.put(-2, -2, 0, 4, 4, 32, "steel_wall").put(-3, -3, 0, 6, 6, 3, "dark_steel").put(-2, -2, 14, 4, 4, 4, "hazard").put(-3, -3, 29, 6, 6, 3, "dark_steel")
    p.put(-8, -8, 32, 16, 16, 4, "dark_steel").put(-6, -6, 33, 12, 12, 1, "steel_floor").cut(-6, -6, 32, 12, 12, 1)
    p.put(-7, -7, 35, 14, 14, 1, "tread")
    if lamp:
        p.put(-6, -3, 32, 12, 6, 1, "white").put(-5, -1, 31, 10, 2, 1, "lamp").put(-6, -2, 31, 1, 4, 1, "dark_steel").put(5, -2, 31, 1, 4, 1, "dark_steel")
    if lip:
        p.put(-8, -8, 36, 16, 16, 4, "ochre_plate").put(-8, -8, 37, 16, 16, 2, "hazard").put(-7, -7, 39, 14, 14, 1, "tread")
    return p


def tank():
    """An open tank two and a half metres wide: a gauge and a striped band on every side. Its walls are two cubes thick and hold water."""
    p = Prop().put(-20, -20, 0, 40, 40, 2, "steel_wall")
    for side in (-20, 18):
        p.put(-20, side, 2, 40, 2, 26, "copper_plate").put(side, -20, 2, 2, 40, 26, "copper_plate")
    for face in (-20, 19):
        p.put(-20, face, 18, 40, 1, 4, "hazard").put(face, -20, 18, 1, 40, 4, "hazard")
        p.put(-2, face, 5, 4, 1, 8, "black").put(face, -2, 5, 1, 4, 8, "black").put(-1, face, 6, 2, 1, 6, "green_glow").put(face, -1, 6, 1, 2, 6, "green_glow")
    for side in (-22, 20):
        for z, high in ((0, 4), (14, 2), (26, 4)):
            p.put(-22, side, z, 44, 2, high, "dark_steel").put(side, -22, z, 2, 44, high, "dark_steel")
        p.put(-22, side, 4, 2, 2, 22, "steel_wall").put(20, side, 4, 2, 2, 22, "steel_wall")
        p.put(-10, side, 4, 2, 2, 22, "steel_wall", by=(18, 0, 0), times=2).put(side, -10, 4, 2, 2, 22, "steel_wall", by=(0, 18, 0), times=2)
    return p


def water_main():
    """A standpipe with a red valve body on it. It takes little to burst."""
    p = Prop().put(-4, -4, 0, 8, 8, 2, "dark_steel").put(-2, -2, 2, 4, 4, 13, "pipe").put(-3, -3, 5, 6, 6, 1, "steel_wall")
    p.put(-3, -3, 15, 6, 6, 8, "red").put(-4, -4, 15, 8, 8, 1, "dark_steel").put(-4, -4, 22, 8, 8, 1, "dark_steel")
    p.put(-4, -1, 18, 8, 2, 2, "steel_wall").put(-1, -4, 18, 2, 8, 2, "steel_wall")
    return p.put(-1, -1, 23, 2, 2, 2, "pipe").put(-3, 0, 25, 6, 1, 1, "yellow").put(0, -3, 25, 1, 6, 1, "yellow")


def main_valve():
    """A wheel lying on a post, for a hand to turn."""
    p = Prop().put(-4, -4, 0, 8, 8, 2, "dark_steel").put(-3, -3, 2, 6, 6, 10, "pipe").put(-3, -3, 5, 6, 6, 3, "hazard").put(-1, -1, 12, 2, 2, 4, "steel_wall")
    p.put(-5, -5, 15, 10, 10, 2, "red").cut(-3, -3, 15, 6, 6, 2).put(-3, -1, 15, 6, 2, 2, "red").put(-1, -3, 15, 2, 6, 2, "red")
    for x in (-5, 4):
        for y in (-5, 4):
            p.cut(x, y, 15, 1, 1, 2)
    return p.put(-1, -1, 15, 2, 2, 3, "yellow")


def shapes(sector):
    plates, patch = SECTORS[sector]
    made = {"crate": crate("steel_wall", plates, "hazard"), "barricade": barricade(plates), "column": column(plates), "bulkhead": bulkhead(plates, patch), "terminal": terminal(plates)}
    if sector == "phobos_sector_1":
        made |= {"crate": crate(*FLOATING), "crate_stack": crate_stack(*FLOATING), "generator_set": generator(plates), "bay_panel": bay_panel("panel_olive"),
                 "deck": deck(), "deck_lamp": deck(lamp=True), "deck_lip": deck(lip=True), "deck_post": deck(lip=True, post=True),
                 "coolant_tank": tank(), "water_main": water_main(), "main_valve": main_valve()}
    return {name: prop.boxes for name, prop in made.items()}


if __name__ == "__main__":
    path = Path(sys.argv[1])
    sectors = json.loads(path.read_text())
    for sector in sectors:
        sector["emit"]["area"]["voxels"]["prop_shapes"] = shapes(sector["id"])
    path.write_text(json.dumps(sectors, indent=2, ensure_ascii=False) + "\n")
    print(", ".join(f"{name} {len(boxes)} boxes" for name, boxes in shapes("phobos_sector_1").items()))
