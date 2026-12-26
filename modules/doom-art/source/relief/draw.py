"""Draws the pieces of a voxel_kit: a wall seen from the front, u to the right, v up and n out of it.

n = 0 is the first cube in front of the wall and -1 the wall's own first cube. A piece keeps only what was
drawn on it; everything else of the wall stays as it is. `Piece.json` turns the drawing into rows of
characters and a legend of layers, which is what `tales schema voxel_kit` describes.
"""
from math import sqrt

try:
    from surfaces import SPENT
except ImportError:
    SPENT = {}

CUT = "~cut"
MARKS = "#=-+:.oOxX*%&@$abcdefghijklmnpqrstuvwyzABCDEFGHIJKLMNPQRSTUVWYZ0123456789!?;,<>()[]{}|/^_"

# Five cubes high, from the top.
LETTERS = {"A": ".#. #.# ### #.# #.#", "C": "### #.. #.. #.. ###", "E": "### #.. ##. #.. ###", "I": "# # # # #", "K": "#.# #.# ##. #.# #.#",
           "O": "### #.# #.# #.# ###", "T": "### .#. .#. .#. .#.", "U": "#.# #.# #.# #.# ###", "X": "#.# #.# .#. #.# #.#"}


class Piece:
    def __init__(self, wide, high):
        self.wide, self.high = wide, high
        self.cubes = {}
        self.columns = self.rows = self.size = self.light = None

    def set(self, u, v, n, stuff):
        if 0 <= u < self.wide and 0 <= v < self.high:
            self.cubes[u, v, n] = stuff

    def put(self, u, v, n, wide, high, deep, stuff):
        """Fills a box that starts at u, v, n; deep counts out of the wall."""
        for a in range(u, u + wide):
            for b in range(v, v + high):
                for c in range(n, n + deep):
                    self.set(a, b, c, stuff)
        return self

    def sink(self, u, v, wide, high, deep, back, sides=None):
        """Opens a hole from the wall's face inward, its back and its sides made of something."""
        self.put(u, v, -deep, wide, high, deep, CUT)
        self.rim(u - 1, v - 1, -deep, wide + 2, high + 2, deep, 1, sides or back)
        return self.put(u, v, -deep - 1, wide, high, 1, back)

    def rim(self, u, v, n, wide, high, deep, thick, stuff):
        self.put(u, v, n, wide, thick, deep, stuff)
        self.put(u, v + high - thick, n, wide, thick, deep, stuff)
        self.put(u, v + thick, n, thick, high - 2 * thick, deep, stuff)
        return self.put(u + wide - thick, v + thick, n, thick, high - 2 * thick, deep, stuff)

    def pipe(self, u, v, n, long, up, thick, stuff):
        """A pipe along the wall or up it, as round as cubes can be."""
        middle, reach = (thick - 1) / 2, thick / 2 + (0.12 if thick > 3 else -0.25)
        for along in range(long):
            for b in range(thick):
                for a in range(thick):
                    if sqrt((a - middle) ** 2 + (b - middle) ** 2) <= reach:
                        self.set(*((u + a, v + along) if up else (u + along, v + a)), n + b, stuff)
        return self

    def write(self, text, u, v, n, stuff):
        """Letters of cubes, their lower left corner at u, v and one cube between them."""
        for letter in text:
            rows = LETTERS[letter].split()
            for down, row in enumerate(rows):
                for along, mark in enumerate(row):
                    if mark == "#":
                        self.set(u + along, v + 4 - down, n, stuff)
            u += len(rows[0]) + 1
        return self

    def clear(self, u, v, wide, high):
        """Takes back what was drawn on these places."""
        for place in [p for p in self.cubes if u <= p[0] < u + wide and v <= p[1] < v + high]:
            del self.cubes[place]
        return self

    def grows(self, columns=None, rows=None, size=None):
        """Which columns and which rows (from the bottom) repeat, each (first, last), and how large it grows."""
        self.columns, self.rows, self.size = columns, rows, size
        return self

    def shines(self, u, v, color, intensity, reach, **more):
        """The light it gives, from right in front of the cube at u, v unless `out` says otherwise."""
        self.light = {"at": [u, self.high - 1 - v], "color": color, "intensity": intensity, "range": reach} | more
        return self

    def layers(self, u, v):
        found = []
        for n, stuff in sorted((n, stuff) for (a, b, n), stuff in self.cubes.items() if (a, b) == (u, v)):
            if found and found[-1][1] == n and found[-1][2] == stuff:
                found[-1][1] = n + 1
            else:
                found.append([n, n + 1, stuff])
        return tuple(tuple(layer) for layer in found)

    def json(self):
        by_place = {}
        for (u, v, n), stuff in self.cubes.items():
            by_place.setdefault((u, v), []).append((n, stuff))
        looks, rows = {}, []
        for v in reversed(range(self.high)):
            row = ""
            for u in range(self.wide):
                if (u, v) not in by_place:
                    row += " "
                    continue
                found = []
                for n, stuff in sorted(by_place[u, v]):
                    if found and found[-1][1] == n and found[-1][2] == stuff:
                        found[-1][1] = n + 1
                    else:
                        found.append([n, n + 1, stuff])
                look = tuple(tuple(layer) for layer in found)
                row += looks.setdefault(look, MARKS[len(looks)])
            rows.append(row)
        legend = {mark: [{"from": low, "to": high} if stuff == CUT else {"from": low, "to": high, "surface": stuff} for low, high, stuff in look]
                  for look, mark in looks.items()}
        piece = {"rows": rows, "legend": legend}
        repeat = {}
        if self.columns:
            repeat["columns"] = list(self.columns)
        if self.rows:
            repeat["rows"] = [self.high - 1 - self.rows[1], self.high - 1 - self.rows[0]]
        if repeat:
            piece["repeat"] = repeat
        if self.size:
            piece["size"] = list(self.size)
        if self.light:
            piece["light"] = self.light
            if spent := {stuff: SPENT[stuff] for stuff in sorted(set(self.cubes.values())) if stuff in SPENT}:
                piece["light"] = self.light | {"spent": spent}
        return piece
