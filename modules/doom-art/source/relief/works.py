"""The acid works: pipes, valves, gauges and tanks, and the acid that runs in them, for the foundry's kit."""
from math import sqrt

from draw import CUT

ACID = "#58ff70"


def wheel(p, u, v, n, stuff, reach=3):
    """A handwheel with four spokes, seen from the front."""
    for b in range(-reach - 1, reach + 2):
        for a in range(-reach - 1, reach + 2):
            off = sqrt(a * a + b * b)
            if reach - 0.7 < off < reach + 0.6 or off < reach and (a == 0 or b == 0):
                p.set(u + a, v + b, n, stuff)
    p.set(u, v, n, "frame")


def flange(p, u, v, n, wide, thick, stuff="frame"):
    """The collar where two lengths of an upright pipe meet."""
    p.put(u - 1, v, n, wide + 2, 2, thick + 1, stuff)


def draw(piece):
    glass = piece("sight_glass", 12, 21)
    glass.sink(1, 1, 10, 19, 3, "black").rim(0, 0, 0, 12, 21, 1, 1, "trim")
    glass.pipe(4, 1, -2, 19, True, 4, "nukage")
    for v, high in ((1, 3), (9, 2), (17, 3)):
        glass.put(3, v, -3, 6, high, 5, "frame").put(4, v, 2, 4, high, 1, "frame")
    glass.put(2, 5, 0, 1, 12, 1, "white").shines(6, 7, ACID, 2, 3)

    gauges = piece("gauges", 21, 21)
    gauges.put(0, 9, 0, 21, 10, 1, "frame").rim(0, 9, 0, 21, 10, 2, 1, "trim")
    for dial, (a, b) in enumerate(((0, 1), (1, 1), (1, 0))):
        u = 2 + dial * 6
        gauges.put(u, 11, 1, 5, 6, 1, "white")
        for corner in ((u, 11), (u + 4, 11), (u, 16), (u + 4, 16)):
            gauges.clear(*corner, 1, 1).put(*corner, 0, 1, 1, 1, "frame")
        gauges.set(u + 2, 13, 2, "black")
        gauges.set(u + 2 + a, 13 + b, 2, "red")
        gauges.set(u + 2 + a * 2, 13 + b * 2, 1, "red")
        gauges.pipe(u + 1, 0, 0, 9, True, 3, ("copper", "pipe", "copper")[dial])
    gauges.grows(rows=(2, 6))

    manifold = piece("manifold", 30, 21)
    manifold.sink(0, 0, 30, 21, 2, "trim")
    for drop, (u, stuff) in enumerate(((2, "copper"), (9, "pipe"), (18, "rust"), (25, "copper"))):
        manifold.pipe(u, 0, -1, 15, True, 3, stuff)
        flange(manifold, u, 10, -1, 3, 3)
        flange(manifold, u, 1, -1, 3, 3)
    manifold.pipe(0, 14, -1, 30, False, 5, "pipe")
    for u in (6, 14, 22):
        manifold.put(u, 13, -1, 2, 7, 5, "frame")
    wheel(manifold, 10, 6, 3, "red")
    wheel(manifold, 19, 6, 3, "yellow")
    manifold.put(10, 6, 2, 1, 1, 1, "frame").put(19, 6, 2, 1, 1, 1, "frame")

    tank = piece("tank", 22, 21)
    for u in range(22):
        bulge = round(sqrt(max(0, 11.2 ** 2 - (u - 10.5) ** 2)) - 7.4)
        for v in range(21):
            deep = bulge - (2 if v in (0, 20) else 1 if v in (1, 19) else 0)
            if deep > 0:
                tank.put(u, v, 0, 1, 1, deep, "trim" if v in (4, 16) else "second")
            if v in (4, 16) and bulge >= 0:
                tank.set(u, v, min(3, max(0, bulge)), "trim")
    tank.put(9, 7, 3, 4, 7, 1, "frame").put(10, 8, 3, 2, 5, 1, "nukage").put(3, 9, 0, 4, 3, 3, "hazard").shines(11, 10, ACID, 1.4, 2.5)

    drain = piece("drain", 24, 7)
    drain.sink(2, 1, 20, 5, 4, "black").rim(0, 0, 0, 24, 7, 1, 1, "frame").rim(1, 0, 0, 22, 7, 2, 1, "trim")
    for u in range(3, 22, 3):
        drain.put(u, 1, -1, 1, 5, 1, "frame")
    for u, long in ((7, 5), (8, 6), (9, 6), (10, 4), (15, 4), (16, 5)):
        drain.put(u, 0, 1, 1, long - 2, 1, "nukage").put(u, 1, 0, 1, 2, 1, "nukage")
    drain.shines(9, 2, ACID, 1.2, 2)

    vat = piece("vat", 26, 18)
    vat.sink(2, 2, 22, 14, 5, "black", "rust").put(2, 2, -5, 22, 7, 4, "nukage")
    vat.rim(0, 0, 0, 26, 18, 1, 2, "trim").rim(1, 1, 0, 24, 16, 2, 1, "frame")
    for u in (8, 17):
        vat.put(u, 2, -1, 1, 14, 1, "frame")
    for u, long in ((5, 2), (6, 3), (12, 1), (13, 3), (14, 2), (20, 2)):
        vat.put(u, 2, 1, 1, long, 1, "nukage").put(u, 0, 2, 1, long, 1, "nukage")
    vat.shines(13, 8, ACID, 2.2, 3)

    feed = piece("feed_pipe", 16, 4)
    feed.pipe(0, 0, 0, 16, False, 4, "copper").put(6, 0, 0, 2, 4, 4, "frame")

    process = piece("process_pipes", 24, 12)
    process.pipe(0, 0, 0, 24, False, 4, "pipe").pipe(0, 5, 0, 24, False, 3, "copper").pipe(0, 9, 0, 24, False, 3, "rust")
    for u in (3, 15):
        process.put(u, 0, 0, 2, 12, 1, "frame").put(u, 4, 0, 2, 1, 4, "frame").put(u, 8, 0, 2, 1, 4, "frame").put(u, 0, 3, 2, 1, 1, "frame")

    # Rust runs down from the rivets, as far as the plate grows.
    stained = piece("stained_plate", 7, 7)
    stained.rim(0, 0, -1, 7, 7, 1, 1, CUT).rim(0, 0, -2, 7, 7, 1, 1, "trim")
    for u in (2, 4):
        stained.put(u, 1, -1, 1, 3, 1, "rust").set(u, 4, -1, "trim")
    stained.grows(columns=(3, 3), rows=(3, 3))


def styles(foundry):
    """The foundry's rooms in rust and olive, their walls hung with pipework."""
    materials = {"second": "rust", "trim": "dark_steel", "frame": "ochre_plate"}
    panels = [{"piece": "plate", "weight": 4}, {"piece": "stained_plate", "weight": 4}, {"piece": "plate_split", "weight": 2}, {"piece": "second_plate", "weight": 2}]
    upper = [{"piece": "manifold", "every": 8}, {"piece": "tank", "every": 9}, {"piece": "sight_glass", "every": 7}, {"piece": "gauges", "every": 9},
             {"piece": "terminal", "every": 14, "stand": "bottom"}, {"piece": "grille", "every": 12}, {"piece": "lamp_niche", "every": 12}]
    tower = foundry["atrium"] | {
        "materials": materials, "panels": panels,
        "inserts": [{"piece": "vat", "every": 8, "under": "belt"}, {"piece": "conduits", "every": 10, "under": "belt"}, {"piece": "vent", "every": 11, "under": "belt"}]
        + [dict(rule, over="belt") for rule in upper],
    }
    hall = foundry["hall"] | {
        "materials": materials, "panels": panels,
        "bands": [{"id": "kerb", "piece": "kerb"}, {"id": "rail", "piece": "feed_pipe", "at": 11}, {"id": "eaves", "piece": "eaves", "at": -5}],
        "inserts": [{"piece": "drain", "every": 6, "under": "rail"}] + [dict(rule, over="rail") for rule in upper],
    }
    return {
        "works_atrium": tower,
        "works_hall": hall,
        "works_trench": {key: value for key, value in hall.items() if key != "floor"},
        "works_passage": foundry["passage"] | {"materials": materials, "bands": [{"id": "kerb", "piece": "kerb"}, {"id": "pipes", "piece": "process_pipes", "at": -13}]},
    }
