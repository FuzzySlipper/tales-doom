"""The reactor core: coils, plasma behind thick glass, cooling fins, and the brood that has grown over it, for the foundry's kit."""
from math import cos, exp, pi, sin, sqrt

from draw import CUT

EMBER, ALARM = "#ff9a3c", "#ff4a30"


def draw(piece):
    coil = piece("coil", 22, 21)
    coil.sink(1, 0, 20, 21, 4, "black").rim(0, 0, 0, 22, 21, 1, 1, "trim")
    coil.pipe(9, 0, -4, 21, True, 4, "amber_glow")
    for v in range(1, 20, 3):
        for u in range(2, 20):
            out = round(sqrt(max(0, 9.2 ** 2 - (u - 10.5) ** 2)) - 6.2)
            coil.put(u, v, min(out, 3) - 3, 1, 2, 3, "copper")
    coil.put(2, 0, -2, 2, 21, 3, "frame").put(18, 0, -2, 2, 21, 3, "frame").shines(11, 10, EMBER, 2.4, 3.5, mode="pulse", speed=0.7, min_intensity=0.8)

    window = piece("core_window", 21, 21)
    for v in range(21):
        for u in range(21):
            x, y = u - 10, v - 10
            off = sqrt(x * x + y * y)
            if off < 7.6:
                swirl = sin(off * 1.1 + 2.3 * cos(x * 0.45) + 1.7 * sin(y * 0.6))
                window.put(u, v, -4, 1, 1, 4, CUT).set(u, v, -4, "amber_glow" if off < 2.4 or swirl > 0.55 else "red_glow" if swirl > -0.4 else "black")
                if x == 0 or y == 0:
                    window.set(u, v, -1, "trim")
            elif off < 10.4:
                window.put(u, v, 0, 1, 1, 3 if off < 9.2 else 2, "frame")
    for bolt in range(8):
        window.set(10 + round(8.4 * cos(bolt * pi / 4 + pi / 8)), 10 + round(8.4 * sin(bolt * pi / 4 + pi / 8)), 3, "trim")
    window.shines(10, 10, ALARM, 2.6, 4, mode="pulse", speed=0.9, min_intensity=0.8)

    for name, wide, high in (("radiator", 26, 18), ("low_radiator", 24, 7)):
        cap = 2 if high > 10 else 1
        fins = piece(name, wide, high)
        fins.put(0, 0, -1, wide, high, 1, "rust")
        for u in range(1, wide - 1, 3):
            fins.put(u, cap, 0, 1, high - 2 * cap, 3, "frame").put(u + 1, cap, 0, 1, high - 2 * cap, 1, "trim")
        fins.put(0, 0, 0, wide, cap, 4, "trim").put(0, high - cap, 0, wide, cap, 4, "trim")

    cables = piece("cables", 20, 21)
    cables.sink(1, 0, 18, 21, 3, "dark", "black").rim(0, 0, 0, 20, 21, 1, 1, "trim")
    for wire, stuff in enumerate(("pipe", "red", "trim", "yellow", "pipe")):
        for v in range(21):
            u = 2 + wire * 3 + round(1.2 * sin(v * 0.42 + wire * 1.9))
            cables.put(u, v, -3 + wire % 2, 2, 1, 2, stuff)
    for v in (3, 16):
        cables.put(1, v, -1, 18, 2, 2, "frame").put(4, v, 1, 1, 1, 1, "trim").put(15, v, 1, 1, 1, 1, "trim")

    beacon = piece("beacon", 10, 12)
    beacon.put(0, 0, 0, 10, 12, 1, "hazard").rim(0, 0, 0, 10, 12, 2, 1, "trim").put(3, 3, 1, 4, 6, 1, "black").put(3, 4, 1, 4, 4, 3, "red_glow")
    beacon.put(2, 5, 1, 1, 2, 3, "frame").put(7, 5, 1, 1, 2, 3, "frame").put(3, 5, 3, 4, 1, 1, "frame")
    beacon.shines(5, 6, ALARM, 3, 4.5, mode="pulse", speed=1.6, min_intensity=0.76)

    # What the brood leaves on a wall: swellings that run into each other, eggs in them, and roots that feel their way out.
    for name, wide, high, lumps, eggs, roots in (
            ("growth", 28, 21, ((9, 12, 5.5, 4.6), (17, 8, 4.5, 4.2), (21, 14, 3.4, 3.2), (6, 5, 3.0, 2.8), (13, 17, 3.0, 2.6)), ((10, 12, 2.4), (18, 8, 2.0), (6, 5, 1.4)), 11),
            ("low_growth", 26, 18, ((8, 3, 5.0, 4.4), (17, 2, 6.0, 4.8), (13, 8, 3.6, 3.0), (22, 7, 2.6, 2.4)), ((17, 3, 2.4), (8, 4, 1.9), (13, 8, 1.3)), 8)):
        mass = piece(name, wide, high)
        for root in range(roots):
            u, v, turn = lumps[root % len(lumps)][0], lumps[root % len(lumps)][1], root * 2 * pi / roots
            for step in range(9 + root * 5 % 7):
                turn += 0.5 * sin(step * 0.9 + root * 2.1)
                u, v = u + cos(turn), v + sin(turn)
                mass.set(round(u), round(v), 0, "flesh")
        for v in range(high):
            for u in range(wide):
                swell = sum(tall * exp(-((u - a) ** 2 + (v - b) ** 2) / (broad * broad)) for a, b, broad, tall in lumps)
                deep = min(3, int(swell - 0.5 + 0.35 * sin(u * 1.9 + v * 0.7)))
                if deep > 0:
                    mass.put(u, v, 0, 1, 1, deep, "flesh")
        for a, b, reach in eggs:
            for v in range(high):
                for u in range(wide):
                    off = sqrt((u - a) ** 2 + (v - b) ** 2)
                    if off < reach:
                        mass.put(u, v, 0, 1, 1, 4 if off < reach - 0.9 else 3, "egg")
        mass.shines(eggs[0][0], eggs[0][1], EMBER, 1.8, 3, mode="pulse", speed=0.35, min_intensity=0.8)


def styles(foundry, ceilings):
    """The foundry's rooms in dark steel, lit by embers, with the brood in every other bay."""
    materials = {"second": "steel_wall", "trim": "black", "frame": "copper_plate"}
    panels = [{"piece": "plate", "weight": 5}, {"piece": "plate_split_high", "weight": 3}, {"piece": "second_split", "weight": 1}, {"piece": "second_plate", "weight": 1}]
    upper = [{"piece": "core_window", "every": 8}, {"piece": "coil", "every": 7}, {"piece": "growth", "every": 9}, {"piece": "cables", "every": 9},
             {"piece": "beacon", "every": 12}, {"piece": "terminal", "every": 14, "stand": "bottom"}, {"piece": "fan", "every": 13}]
    core = foundry["atrium"] | {
        "materials": materials, "panels": panels,
        "inserts": [{"piece": "radiator", "every": 7, "under": "belt"}, {"piece": "low_growth", "every": 9, "under": "belt", "stand": "bottom"}, {"piece": "conduits", "every": 11, "under": "belt"}]
        + [dict(rule, over="belt") for rule in upper],
        "ceiling": ceilings["atrium"],
    }
    hall = foundry["hall"] | {
        "materials": materials, "panels": panels,
        "inserts": [{"piece": "low_radiator", "every": 6, "under": "rail"}] + [dict(rule, over="rail") for rule in upper],
        "ceiling": ceilings["hall"],
    }
    return {
        "core_atrium": core,
        "core_hall": hall,
        "core_trench": {key: value for key, value in hall.items() if key != "floor"},
        "core_passage": foundry["passage"] | {"materials": materials, "ceiling": ceilings["passage"]},
        "core_pillar": foundry["pillar"] | {"materials": {"second": "steel_wall", "trim": "black", "frame": "copper_plate"}, "panels": panels},
    }
