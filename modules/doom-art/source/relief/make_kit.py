"""Writes relief.json: Tales Doom's voxel kit, its pieces drawn here and its styles set down as rules.

Sixteen cubes are a metre. A tall hall is 56 cubes high and a common room 40. Run it from anywhere:
    python3 modules/doom-art/source/relief/make_kit.py
"""
import json
from math import atan2, floor, pi, sin, sqrt
from pathlib import Path

import reactor
import works
from draw import CUT, Piece
from surfaces import ALL, PICTURES

OUT = Path(__file__).resolve().parents[2] / "relief.json"
CELL = 16

pieces, styles = {}, {}


def piece(name, wide, high):
    pieces[name] = Piece(wide, high)
    return pieces[name]


# ---- what runs along a wall ----

kerb = piece("kerb", 1, 4)
kerb.put(0, 0, 0, 1, 4, 1, "trim").put(0, 0, 0, 1, 3, 2, "trim")

belt = piece("belt", 12, 5)
belt.put(0, 0, 0, 12, 5, 1, "trim").put(0, 1, 0, 12, 3, 1, "second").set(6, 2, 1, "trim")

cornice = piece("cornice", 1, 8)
cornice.put(0, 0, 0, 1, 3, 1, "trim").put(0, 3, 0, 1, 5, 2, "trim").put(0, 5, 0, 1, 3, 4, "frame")

rail = piece("rail", 12, 3)
rail.put(0, 0, 0, 12, 3, 1, "trim").put(0, 1, 0, 12, 1, 2, "frame").set(6, 1, 2, "trim")

eaves = piece("eaves", 1, 5)
eaves.put(0, 0, 0, 1, 2, 1, "trim").put(0, 2, 0, 1, 3, 3, "frame")

high_pipes = piece("high_pipes", 24, 8)
high_pipes.pipe(0, 0, 1, 24, False, 3, "pipe").pipe(0, 4, 1, 24, False, 3, "copper")
for u in (4, 16):
    high_pipes.put(u, 0, 0, 2, 8, 1, "frame").put(u, 3, 0, 2, 1, 3, "frame").put(u, 7, 0, 2, 1, 4, "frame")

# ---- what stands between two bays, and at corners ----

strut = piece("strut", 8, 33)
strut.put(1, 0, 0, 6, 33, 3, "frame")
strut.put(2, 6, 3, 4, 19, 1, "trim")
strut.put(0, 0, 0, 8, 6, 4, "trim")
strut.put(0, 23, 0, 8, 4, 4, "trim")
strut.put(3, 18, 3, 2, 1, 1, "frame")
strut.put(1, 8, 0, 6, 5, 4, "hazard")
strut.grows(rows=(14, 22))

corner_post = piece("corner_post", 2, 8)
corner_post.put(0, 4, 0, 2, 1, 2, "frame").grows(rows=(4, 4))

iron = piece("corner_iron", 2, 26)
iron.put(0, 6, 0, 2, 12, 1, "frame").put(0, 10, 1, 1, 1, 1, "frame").grows(rows=(7, 17))

# ---- plates ----


def plate(name, split=None, stuff=None):
    """A plate with a groove about it and a rivet let into each corner; `split` cubes from its lower edge a groove crosses it."""
    high = 7 if split is None else split + 6
    p = piece(name, 7, high)
    if stuff:
        p.put(1, 1, -1, 5, high - 2, 1, stuff)
    p.rim(0, 0, -1, 7, high, 1, 1, CUT).rim(0, 0, -2, 7, high, 1, 1, "trim")
    for u in (2, 4):
        for v in (2, high - 3):
            p.set(u, v, -1, "trim")
    if split is not None:
        p.put(1, split, -1, 5, 1, 1, CUT).put(1, split, -2, 5, 1, 1, "trim")
        # The part below the groove is as long as it is drawn, the part above it grows.
        p.grows(columns=(3, 3), rows=(split + 1, split + 1))
    else:
        p.grows(columns=(3, 3), rows=(3, 3))
    return p


plate("plate")
plate("plate_split", split=7)
plate("plate_split_high", split=11)
plate("second_plate", stuff="second")
plate("second_split", split=7, stuff="second")

strip = piece("strip", 3, 3)
strip.rim(0, 0, -1, 3, 3, 1, 1, CUT).rim(0, 0, -2, 3, 3, 1, 1, "trim").grows(columns=(1, 1), rows=(1, 1))

throat = piece("throat", 7, 16)
throat.put(0, 0, 0, 3, 16, 2, "frame").put(3, 6, -1, 4, 4, 1, CUT).put(3, 6, -2, 4, 4, 1, "trim").grows(columns=(0, 6), rows=(7, 8))

# ---- what is set into the lower half, 18 cubes high ----


def louvres(p, u, v, wide, high, mullion):
    """Slats set back in a frame that stands out, dark behind."""
    p.put(u, v, 0, wide, high, 1, CUT).sink(u, v, wide, high, 5, "black")
    p.rim(u - 1, v - 1, 0, wide + 2, high + 2, 2, 1, "frame")
    for b in range(v + 2, v + high - 1, 3):
        p.put(u + 1, b, -2, wide - 2, 1, 2, "trim").put(u + 1, b + 1, -3, wide - 2, 1, 1, "trim")
    if mullion:
        p.put(u + wide // 2 - 1, v, -2, 2, high, 1, "frame")
    for a, b in ((u - 1, v - 1), (u + wide, v - 1), (u - 1, v + high), (u + wide, v + high)):
        p.set(a, b, 1, "trim")
    return p


for name, wide, high in (("vent", 26, 18), ("narrow_vent", 16, 18)):
    louvres(piece(name, wide, high).put(0, 0, 0, wide, high, 1, "trim"), 2, 2, wide - 4, 14, wide > 16)
louvres(piece("low_vent", 24, 7), 1, 1, 22, 5, True)

conduits = piece("conduits", 37, 18)
conduits.sink(2, 1, 33, 16, 4, "black")
conduits.pipe(2, 3, -4, 33, False, 3, "pipe").pipe(2, 8, -4, 33, False, 3, "copper")
for wire, stuff in enumerate(("red", "yellow", "blue", "black")):
    for u in range(33):
        sag = round(1.4 * sin(u * 2 * pi / 33 + wire * 1.9))
        conduits.set(2 + u, 14 + wire // 2 + sag, -3 + wire % 2, stuff)
for u in (6, 17, 28):
    conduits.put(u, 2, -2, 2, 14, 1, "trim").put(u, 2, -1, 2, 2, 1, "trim")
torn = (0, 1, 2, 2, 1, 1, 0, 0, 2, 1, 0, 1, 2, 1, 0, 0, 1)
for u in range(33):
    conduits.put(2 + u, 17 - torn[u // 2 % 17], -1, 1, torn[u // 2 % 17], 1, "main")
    conduits.put(2 + u, 1, -1, 1, torn[(u // 2 + 5) % 17], 1, "main")
conduits.rim(0, 0, 0, 37, 18, 1, 1, "trim").rim(1, 0, -4, 35, 18, 4, 1, "black").grows(columns=(2, 34))

lockers = piece("lockers", 25, 16)
for door in range(2):
    u = door * 13
    lockers.put(u, 0, 0, 12, 16, 2, "second").rim(u, 0, 2, 12, 16, 1, 1, "trim").put(u + 2, 2, 2, 8, 12, 1, "second")
    for slot in range(3):
        lockers.put(u + 4, 11 - slot * 2, 2, 4, 1, 1, "black")
    lockers.put(u + 9, 6, 3, 1, 4, 1, "frame").set(u + 3, 4, 3, "green_glow" if door == 0 else "red_glow")
    lockers.put(u + 4, 3, 3, 3, 2, 1, "hazard")

# ---- what is set into the upper half, 21 cubes high ----

terminal = piece("terminal", 24, 21)
terminal.sink(1, 5, 22, 15, 4, "trim", "black").rim(0, 4, 0, 24, 17, 2, 2, "frame")
terminal.put(3, 8, -4, 13, 10, 1, "screen").rim(2, 7, -3, 15, 12, 1, 1, "black")
for row, column, lamp in ((0, 0, "red_glow"), (0, 1, "trim"), (1, 0, "frame"), (1, 1, "amber_glow"), (2, 0, "frame"),
                          (2, 1, "green_glow"), (3, 0, "amber_glow"), (3, 1, "frame"), (4, 0, "frame"), (4, 1, "red_glow")):
    terminal.set(19 + column * 2, 8 + row * 2, -4, lamp)
for step, deep in enumerate((4, 4, 3, 2)):
    terminal.put(1, 3 - step, 0, 22, 1, deep, "frame")
for key in range(9):
    terminal.set(3 + key * 2, 4, 2, ("red", "black", "black", "yellow", "black", "white", "black", "red", "black")[key])
    terminal.set(3 + key * 2, 4, 3, "white" if key % 3 == 0 else "black")

grille = piece("grille", 24, 21)
grille.sink(1, 1, 22, 19, 5, "black")
for v in range(19):
    for u in range(22):
        a, b = u % 5, (v + u // 5 % 2 * 2) % 5
        if not (1 <= a <= 3 and b == 2 or a == 2 and 1 <= b <= 3):
            grille.set(1 + u, 1 + v, -1, "frame")
grille.rim(0, 0, 0, 24, 21, 1, 2, "trim")

pipes = piece("pipes", 22, 21)
pipes.sink(0, 0, 22, 21, 2, "trim")
for u, thick, stuff in ((1, 5, "pipe"), (8, 4, "copper"), (14, 5, "pipe")):
    pipes.pipe(u, 0, -1, 21, True, thick, stuff)
    for v in (4, 14):
        pipes.put(u - 1, v, -1, thick + 2, 2, thick, "copper" if stuff == "copper" else "frame")
pipes.put(0, 9, -2, 21, 2, 2, "trim")
for v in range(-3, 4):
    for u in range(-3, 4):
        off = sqrt(u * u + v * v)
        if 2.3 < off < 3.6 or off < 3 and (u == 0 or v == 0):
            pipes.set(9 + u, 10 + v, 3, "red")
pipes.set(9, 10, 3, "frame")

fan = piece("fan", 20, 20)
for v in range(20):
    for u in range(20):
        x, y = u - 9.5, v - 9.5
        off = sqrt(x * x + y * y)
        if off < 8.3:
            fan.put(u, v, -7, 1, 1, 7, CUT).set(u, v, -7, "black")
            turn = (atan2(y, x) + off * 0.10) / (pi / 2)
            share = turn - floor(turn)
            if off < 2.2:
                fan.put(u, v, -6, 1, 1, 3, "frame")
            elif share < 0.5 and off < 7.4:
                fan.set(u, v, -5 if share < 0.25 else -6, "trim")
            if u in (4, 10, 15) or v == 9:
                fan.set(u, v, -1, "frame")
        elif off < 10.3:
            fan.put(u, v, 0, 1, 1, 2, "frame")

junction = piece("junction", 10, 19)
junction.put(0, 4, 0, 10, 10, 3, "frame").rim(0, 4, 3, 10, 10, 1, 1, "trim").put(3, 7, 3, 4, 4, 1, "hazard").set(8, 12, 3, "amber_glow")
for wire, stuff in enumerate(("black", "red", "black", "yellow")):
    junction.put(1 + wire * 2, 14, 1, 1, 5, 1, stuff)
junction.put(0, 17, 0, 9, 1, 3, "trim").grows(rows=(15, 15))

lamp_niche = piece("lamp_niche", 16, 19)
lamp_niche.sink(1, 1, 14, 17, 4, "white").rim(0, 0, 0, 16, 19, 1, 2, "frame")
for u in (4, 9):
    lamp_niche.put(u, 3, -4, 3, 13, 2, "lamp")
for v in (5, 9, 13):
    lamp_niche.put(1, v, -1, 14, 1, 1, "trim")
lamp_niche.shines(8, 9, "#ffd49e", 3.5, 4.5, kind="spot", angle=140, softness=0.9)

# A lock's keypad: which of the two hangs by a door says whether whoever comes may pass.
for name, glow, color in (("keypad_locked", "red_glow", "#ff5038"), ("keypad_open", "green_glow", "#58ff70")):
    keypad = piece(name, 10, 13)
    keypad.put(1, 0, 0, 8, 12, 2, "frame").rim(0, 0, 0, 10, 13, 3, 1, "trim").put(2, 8, 2, 6, 3, 1, glow)
    for key in range(9):
        keypad.set(2 + key % 3 * 2, 2 + key // 3 * 2, 2, "white")
    keypad.shines(5, 9, color, 1.6, 2.2)

# ---- pillars, 20 cubes wide ----

foot = piece("pillar_foot", 1, 6)
foot.put(0, 0, 0, 1, 6, 1, "trim").put(0, 0, 0, 1, 3, 2, "frame")

collar = piece("pillar_collar", 20, 5)
collar.put(0, 0, 0, 20, 5, 1, "trim").put(0, 1, 0, 20, 3, 1, "second").set(4, 2, 1, "trim")
collar.set(15, 2, 1, "trim")

head = piece("pillar_head", 1, 8)
head.put(0, 0, 0, 1, 8, 1, "trim").put(0, 1, 0, 1, 2, 1, "trim").put(0, 3, 0, 1, 2, 2, "frame").put(0, 5, 0, 1, 2, 3, "trim").put(0, 7, 0, 1, 1, 4, "frame")

pillar_lamp = piece("pillar_lamp", 14, 19)
pillar_lamp.sink(1, 1, 12, 17, 3, "white").put(2, 2, -3, 10, 15, 1, "lamp").rim(0, 0, 0, 14, 19, 1, 1, "trim")
for v in (4, 9, 14):
    pillar_lamp.put(1, v, -1, 12, 1, 1, "trim")
pillar_lamp.shines(7, 9, "#ffd49e", 3.5, 4.5, kind="spot", angle=140, softness=0.9)

pillar_sign = piece("pillar_sign", 14, 9)
pillar_sign.put(0, 0, 0, 14, 9, 1, "hazard").rim(0, 0, 0, 14, 9, 2, 1, "trim")

# What a hand has to throw: which of the two hangs there says whether someone did.
for name, glow, color, handle in (("relay_off", "red_glow", "#ff5038", 3), ("relay_on", "green_glow", "#58ff70", 10)):
    relay = piece(name, 14, 19)
    relay.put(0, 0, 0, 14, 19, 2, "frame").rim(0, 0, 0, 14, 19, 3, 1, "trim").put(1, 1, 2, 12, 2, 1, "hazard").put(1, 16, 2, 12, 2, 1, "hazard")
    relay.put(6, 4, 2, 2, 10, 1, "black").put(6, min(handle, 8), 2, 2, 3, 1, "trim").put(4, handle, 3, 6, 2, 1, "red")
    relay.put(2, 13, 2, 2, 2, 1, glow).put(10, 13, 2, 2, 2, 1, glow)
    relay.shines(7, 14, color, 2, 2.8)

# A terminal to be read: its letters say whose it is, and once it was read its screen is green.
for name, glow, color in (("console", "light_strip", "#a8e0ff"), ("console_read", "green_glow", "#58ff70")):
    console = piece(name, 15, 21)
    console.put(0, 0, 0, 15, 21, 2, "frame").rim(0, 0, 0, 15, 21, 3, 1, "trim").put(1, 13, 2, 13, 7, 1, "black").write("UAC", 2, 14, 2, glow)
    console.put(1, 5, 2, 13, 8, 1, "trim").put(2, 6, 2, 11, 6, 1, CUT).put(2, 6, 1, 11, 6, 1, "screen" if name == "console" else "black")
    if name == "console_read":
        console.write("OK", 4, 7, 1, glow)
    for step, deep in enumerate((4, 3, 2)):
        console.put(1, 3 - step, 0, 13, 1, deep, "frame")
    for key in range(6):
        console.put(2 + key * 2, 4, 2, 1, 1, 2, ("red", "white", "white", "yellow", "white", "blue")[key])
    console.shines(7, 16, color, 1.8, 2.6)

# The way out of a sector: a hatch in the wall under its sign.
airlock = piece("airlock", 15, 35)
airlock.sink(2, 1, 11, 25, 5, "black").put(2, 1, -4, 11, 25, 2, "comp_bank").put(7, 1, -3, 1, 25, 1, CUT).put(2, 1, -3, 11, 4, 1, "hazard")
for u in (3, 11):
    for v in (6, 23):
        airlock.put(u, v, -3, 1, 2, 1, "trim")
works.wheel(airlock, 7, 13, -2, "red")
airlock.put(7, 13, -3, 1, 1, 1, "frame").rim(0, 0, 0, 15, 35, 3, 1, "trim").rim(1, 1, 0, 13, 26, 2, 1, "hazard")
airlock.put(1, 27, 0, 13, 7, 2, "black").write("EXIT", 1, 28, 1, "red_glow").shines(7, 30, "#ff5038", 3, 5, out=1.5, mode="pulse", speed=2.2, min_intensity=0.76)

works.draw(piece)
reactor.draw(piece)

# ---- about a way out ----

frame = piece("door_frame", 18, 14)
frame.put(1, 0, 0, 4, 14, 2, "frame").put(13, 0, 0, 4, 14, 2, "frame").put(5, 8, 0, 8, 6, 2, "frame")
frame.put(0, 0, 0, 1, 14, 4, "trim").put(17, 0, 0, 1, 14, 4, "trim").put(0, 13, 0, 18, 1, 4, "trim")
frame.put(0, 0, 0, 5, 5, 4, "trim").put(13, 0, 0, 5, 5, 4, "trim")
frame.put(5, 8, 2, 8, 4, 1, "hazard")
frame.put(2, 6, 2, 2, 2, 1, "hazard").put(14, 6, 2, 2, 2, 1, "hazard")
frame.grows(columns=(5, 12), rows=(0, 7))

lip = piece("lip", 1, 4)
lip.put(0, 0, 0, 1, 4, 1, "trim").put(0, 0, 1, 1, 2, 1, "frame")

# The door itself: two cubes thick where it is bare, and one more on both sides where this draws.
leaf = piece("door_leaf", 12, 22)
leaf.rim(0, 0, 0, 12, 22, 1, 1, "frame").put(1, 1, 0, 10, 2, 1, "trim")
for u in (2, 7):
    leaf.put(u, 4, 0, 3, 5, 1, "main").put(u, 15, 0, 3, 5, 1, "main")
leaf.put(1, 10, 0, 10, 4, 1, "hazard").put(5, 15, 0, 2, 5, 1, "trim").put(5, 16, 0, 2, 1, 1, "amber_glow")
leaf.grows(columns=(3, 3), rows=(18, 18))
DOORWAY = {"frame": "door_frame", "lip": "lip", "leaf": "door_leaf"}

# ---- floors, seen from above ----


def slab(name, stuff="main", studs=True):
    """A plate a metre across. Where a floor steps down its edge shows the plate, and trim under it."""
    p = piece(name, CELL, CELL)
    p.put(0, 0, -1, CELL, CELL, 1, stuff).rim(0, 0, -2, CELL, CELL, 1, 1, "trim")
    if studs:
        for u in (3, 13):
            for v in (2, 12):
                p.set(u, v, -1, "trim")
    p.put(0, 0, -1, 1, CELL, 1, CUT).put(0, CELL - 1, -1, CELL, 1, 1, CUT)
    return p


slab("floor_plate")
slab("tread_plate", "tread")
slab("rusty_plate", "rust")

# ---- ceilings ----

DOWN = {"kind": "spot", "angle": 155, "softness": 0.8, "shadows": True}


def lamp_bay(name, stuff):
    """Two tubes set back in the ceiling behind bars, in a tray that hangs a cube down."""
    p = piece(name, CELL, CELL)
    p.sink(1, 1, 14, 14, 4, "white")
    for v in (3, 10):
        p.put(1, v, -4, 14, 3, 2, stuff)
    for u in (4, 8, 12):
        p.put(u, 1, -1, 1, 14, 1, "dark")
    p.rim(0, 0, 0, CELL, CELL, 1, 1, "frame")
    return p


lamp_bay("lamp_bay", "lamp")
lamp_bay("dead_lamp_bay", "white")
# One bay in so many shines for the ones about it: over a high room and a low one.
lamp_bay("high_lamp", "lamp").shines(8, 8, "#ffd49e", 11, 7.5, out=1.4, **DOWN, shadow_size=1024)
lamp_bay("low_lamp", "lamp").shines(8, 8, "#ffd49e", 6, 6, out=1.4, **DOWN)
# The reactor's burn low and red, and few of them.
lamp_bay("ember_bay", "ember")
lamp_bay("high_ember", "ember").shines(8, 8, "#ff9a5c", 12, 8, out=1.4, **DOWN, shadow_size=1024)
lamp_bay("low_ember", "ember").shines(8, 8, "#ff9a5c", 7, 6.5, out=1.4, **DOWN)

beam = piece("beam", CELL, CELL)
beam.put(0, 0, -1, CELL, CELL, 1, "dark")
beam.put(0, 3, 0, CELL, 10, 2, "frame").put(0, 6, 2, CELL, 4, 4, "dark").put(0, 3, 6, CELL, 10, 2, "frame")
beam.put(8, 4, 2, 1, 8, 4, "frame")

low_beam = piece("low_beam", CELL, CELL)
low_beam.put(0, 0, -1, CELL, CELL, 1, "dark").put(0, 4, 0, CELL, 8, 1, "frame").put(0, 6, 1, CELL, 4, 2, "dark").put(0, 4, 3, CELL, 8, 1, "frame")
low_beam.put(8, 5, 1, 1, 6, 2, "frame")

ceiling_plate = piece("ceiling_plate", CELL, CELL)
ceiling_plate.put(0, 0, -1, CELL, CELL, 1, "dark").rim(0, 0, -1, CELL, CELL, 1, 1, CUT).rim(0, 0, -2, CELL, CELL, 1, 1, "black")
ceiling_plate.put(3, 3, 0, 10, 10, 1, "frame")
for u in (4, 11):
    for v in (4, 11):
        ceiling_plate.set(u, v, 1, "trim")

# ---- styles ----

PLATES = [{"piece": "plate", "weight": 5}, {"piece": "plate_split", "weight": 2}, {"piece": "plate_split_high", "weight": 2},
          {"piece": "second_plate", "weight": 2}, {"piece": "second_split", "weight": 1}]
FLOOR = {"rows": ["p"], "tiles": {"p": [{"piece": "floor_plate", "weight": 6}, {"piece": "tread_plate", "weight": 3}, {"piece": "rusty_plate", "weight": 1}]}}
UPPER = [{"piece": "terminal", "every": 9, "stand": "bottom"}, {"piece": "grille", "every": 11}, {"piece": "pipes", "every": 10},
         {"piece": "fan", "every": 10}, {"piece": "junction", "every": 10}, {"piece": "lamp_niche", "every": 12}]

styles["atrium"] = {
    "bands": [{"id": "kerb", "piece": "kerb"}, {"id": "belt", "piece": "belt", "at": 22}, {"id": "cornice", "piece": "cornice", "at": -8}],
    "bay": 2.25, "rib": "strut", "post": "corner_post", "edge": "corner_iron",
    "panels": PLATES, "panel_width": 15,
    "inserts": [{"piece": "vent", "every": 7, "under": "belt"}, {"piece": "conduits", "every": 9, "under": "belt"},
                {"piece": "lockers", "every": 9, "under": "belt", "stand": "bottom"}] + [dict(rule, over="belt") for rule in UPPER],
    "doorway": DOORWAY,
    "floor": FLOOR,
    "ceiling": {"rows": ["lll", "lLl", "bbb"], "tiles": {"L": [{"piece": "high_lamp"}], "l": [{"piece": "lamp_bay", "weight": 5}, {"piece": "dead_lamp_bay"}], "b": [{"piece": "beam"}]}},
}

styles["hall"] = {
    "bands": [{"id": "kerb", "piece": "kerb"}, {"id": "rail", "piece": "rail", "at": 11}, {"id": "eaves", "piece": "eaves", "at": -5}],
    "bay": 2.25, "rib": "strut", "post": "corner_post", "edge": "corner_iron",
    "panels": PLATES + [{"piece": "strip", "weight": 0.01}], "panel_width": 15,
    "inserts": [{"piece": "low_vent", "every": 6, "under": "rail"}] + [dict(rule, over="rail") for rule in UPPER],
    "doorway": DOORWAY,
    "floor": FLOOR,
    "ceiling": {"rows": ["bcclcc", "bccLcc", "bcclcc"], "tiles": {"b": [{"piece": "low_beam"}], "c": [{"piece": "ceiling_plate"}], "l": [{"piece": "lamp_bay"}], "L": [{"piece": "low_lamp"}]}},
}

# Where slime lies the floor stays bare.
styles["trench"] = {key: value for key, value in styles["hall"].items() if key != "floor"}

styles["duct"] = {
    "bands": [{"id": "kerb", "piece": "kerb"}, {"id": "eaves", "piece": "eaves", "at": -5}],
    "panels": [{"piece": "throat"}], "panel_width": 21,
    "doorway": {"lip": "lip"},
    "floor": {"rows": ["t"], "tiles": {"t": [{"piece": "tread_plate"}]}},
}

styles["passage"] = {
    "bands": [{"id": "kerb", "piece": "kerb"}, {"id": "pipes", "piece": "high_pipes", "at": -12}],
    "panels": [{"piece": "throat"}], "panel_width": 21,
    "doorway": DOORWAY,
    "floor": {"rows": ["t"], "tiles": {"t": [{"piece": "tread_plate"}]}},
    "ceiling": {"rows": ["cccc", "ccLc", "cccc"], "tiles": {"c": [{"piece": "ceiling_plate"}], "L": [{"piece": "low_lamp"}]}},
}

styles["pillar"] = {
    "materials": {"second": "ochre_plate"},
    "bands": [{"id": "foot", "piece": "pillar_foot"}, {"id": "belt", "piece": "pillar_collar", "at": 22}, {"id": "head", "piece": "pillar_head", "at": -8}],
    "edge": "corner_iron",
    "panels": PLATES, "panel_width": 20,
    "inserts": [{"piece": "pillar_lamp", "every": 3, "over": "belt"}, {"piece": "pillar_sign", "every": 5, "over": "belt"}, {"piece": "narrow_vent", "every": 4, "under": "belt"}],
}

# Five metres high: its lamps shine farther, and stairs and deck go on under one ceiling.
lamp_bay("tall_lamp", "lamp").shines(8, 8, "#ffd49e", 20, 10.5, out=1.4, **DOWN, shadow_size=1024)
styles["pump"] = styles["atrium"] | {"ceiling": {"rows": styles["atrium"]["ceiling"]["rows"], "tiles": styles["atrium"]["ceiling"]["tiles"] | {"L": [{"piece": "tall_lamp"}]}}}

styles |= works.styles(styles)
styles |= reactor.styles(styles, {
    "atrium": {"rows": ["ddd", "dLd", "bbb"], "tiles": {"L": [{"piece": "high_ember"}], "d": [{"piece": "dead_lamp_bay", "weight": 2}, {"piece": "ember_bay"}], "b": [{"piece": "beam"}]}},
    "hall": {"rows": ["bcclcc", "bccLcc", "bcclcc"], "tiles": {"b": [{"piece": "low_beam"}], "c": [{"piece": "ceiling_plate"}], "l": [{"piece": "ember_bay"}], "L": [{"piece": "low_ember"}]}},
    "passage": {"rows": ["cccc", "ccLc", "cccc"], "tiles": {"c": [{"piece": "ceiling_plate"}], "L": [{"piece": "low_ember"}]}},
})

kit = {
    "type": "voxel_kit", "id": "foundry_relief", "name": "Foundry relief", "surfaces": "foundry_surfaces", "resolution": CELL,
    "materials": {"second": "olive_plate", "trim": "dark_steel", "frame": "steel_wall", "dark": "dark_steel"},
    "pieces": {name: drawn.json() for name, drawn in pieces.items()},
    "styles": styles,
}


def written(value, depth=0):
    """JSON with a piece's rows under each other and every small thing on one line."""
    flat = json.dumps(value)
    if len(flat) < 150 and not (isinstance(value, dict) and "rows" in value and "legend" in value):
        return flat
    pad, end = "  " * (depth + 1), "  " * depth
    if isinstance(value, dict):
        return "{\n" + ",\n".join(f"{pad}{json.dumps(k)}: {written(v, depth + 1)}" for k, v in value.items()) + f"\n{end}}}"
    return "[\n" + ",\n".join(pad + written(v, depth + 1) for v in value) + f"\n{end}]"


surface_set = {"type": "surface_set", "id": "foundry_surfaces", "surfaces": ALL}
pictures = [{"type": "asset", "id": name, "media": "image", "file": f"textures/relief/{name.removeprefix('relief_')}.png", "sampling": "nearest"} for name in PICTURES]


if __name__ == "__main__":
    OUT.write_text(written([kit, surface_set, *pictures]) + "\n")
    print(f"{OUT.name}: {len(pieces)} pieces, {len(styles)} styles, {OUT.stat().st_size // 1024} KiB")
