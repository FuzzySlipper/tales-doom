"""What stands about in tales-rust's sectors, made of cubes as its walls are: crates, barricades,
columns, bulkheads and the terminals of its command rooms.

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


def crate(plates):
    """Two runners, four sides let in between their edges with a warning band about them, and a lid held by four latches."""
    p = Prop().put(-7, -7, 0, 14, 14, 14, "steel_wall")
    p.put(-6, -6, 2, 12, 12, 8, plates).put(-6, -6, 4, 12, 12, 3, "hazard")
    p.both(-5, 2, 10, 7, 7).cut(-7, -5, 2, 1, 10, 7).cut(6, -5, 2, 1, 10, 7)
    p.put(-6, -6, 10, 12, 12, 1, "black").both(-7, 10, 14, 1, 7).cut(-7, -7, 10, 1, 14, 1).cut(6, -7, 10, 1, 14, 1)
    for x in (-5, 3):
        p.put(x, -7, 9, 2, 1, 3, "ochre_plate").put(x, 6, 9, 2, 1, 3, "ochre_plate")
    p.put(-5, -5, 12, 10, 10, 1, plates).cut(-5, -5, 13, 10, 10, 1).put(-1, -5, 13, 2, 10, 1, "steel_wall")
    for x in (-7, 6):
        p.put(x, -7, 1, 1, 14, 1, "dark_steel", by=(0, 0, 7), times=2)
    return p.cut(-7, -4, 0, 14, 8, 1)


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


def shapes(sector):
    plates, patch = SECTORS[sector]
    return {name: prop.boxes for name, prop in (("crate", crate(plates)), ("barricade", barricade(plates)), ("column", column(plates)), ("bulkhead", bulkhead(plates, patch)),
                                                ("terminal", terminal(plates)))}


if __name__ == "__main__":
    path = Path(sys.argv[1])
    sectors = json.loads(path.read_text())
    for sector in sectors:
        sector["emit"]["area"]["voxels"]["prop_shapes"] = shapes(sector["id"])
    path.write_text(json.dumps(sectors, indent=2, ensure_ascii=False) + "\n")
    print(", ".join(f"{name} {len(boxes)} boxes" for name, boxes in shapes("phobos_sector_1").items()))
