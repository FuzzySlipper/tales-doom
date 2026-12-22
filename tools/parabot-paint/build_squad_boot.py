#!/usr/bin/env python3
"""
Build the squad's kicking boot: modules/tales-rust/meshes/bots/fps/squad_boot.glb.

First person draws this in place of the bot's own right shin and foot (see fps_arms.py), because a kick is over in a few
frames and has to read as a boot at once. The player sees it from above and behind, so its front is what matters: a steel
toe cap, brown leather with buckled straps, a narrow ankle, then a wide shin guard in the bot's colour.
Two meshes: boot_foot turns with the ankle and boot_shin with the knee. Sizes are for a leg with its ankle ANKLE and its
knee KNEE above the floor, standing at x = z = 0 with the toes toward +Z; fps_arms.py scales it to each bot. The plates
are painted light grey, for each bot's own colour to tint.

Usage:
  python3 tools/parabot-paint/build_squad_boot.py && python3 tools/parabot-paint/fps_arms.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_frag_grenade import Model, atlas, lit, matte, write_model  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "modules/tales-rust/meshes/bots/fps/squad_boot.glb"
ANKLE, KNEE = .085, .514
SHIN_THICK = 1.3
# The game's light is flat and its walls are dark: faces that turn away from the top have a darker paint of their own, and
# the tread is pale, or the sole is lost and the boot with it.
PAINT = {
    "rubber": ((70, 68, 70), 7), "tread": ((138, 132, 122), 9), "welt": ((150, 116, 70), 8), "shade": ((82, 86, 92), 6), "plate_shade": ((132, 132, 132), 10), "under": ((92, 90, 94), 9), "leather": ((124, 92, 64), 11), "leather_shade": ((88, 64, 46), 9), "steel": ((156, 160, 166), 7),
    "dark": ((30, 31, 34), 5), "plate": ((205, 205, 205), 12), "glow": ((255, 140, 36), 10),
}


def loft(m, rings, paint):
    """Join rings of corners, each going round the same way. paint(ring, side) names each face's paint."""
    for r, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], paint(r, i))


def cap(m, ring, paint):
    middle = ring.mean(0)
    for i in range(len(ring)):
        m.face([middle, ring[i], ring[(i + 1) % len(ring)]], paint)


def slab(z, half, low, high):
    """The outline of a sole across the foot at z."""
    return np.array([[half, low, z], [half, high, z], [-half, high, z], [-half, low, z]])


def upper(z, half, low, high):
    """The boot's upper across the foot at z, from the right of the sole over the top to the left."""
    tall = high - low
    right = [[half * .95, low], [half, low + .45 * tall], [half * .74, low + .82 * tall], [half * .34, high]]
    return np.array([[x, y, z] for x, y in right] + [[-x, y, z] for x, y in right[::-1]])


def round_leg(y, half, deep, back=0.0):
    turn = (np.arange(8) + .5) * np.pi / 4
    return np.stack([np.sin(turn) * half, np.full(8, y), np.cos(turn) * deep + back], 1)


def foot():
    m = Model(PAINT)
    soles = [(-.132, .050), (-.112, .064), (-.050, .066), (.020, .056), (.080, .074), (.150, .092), (.205, .088), (.250, .068), (.272, .040)]
    for low, high, grow, paint in ((.022, .046, 1, "rubber"), (.046, .056, 1.05, "welt")):
        rings = [slab(z, half * grow, low + max(0, z - .2) * .25, high + max(0, z - .2) * .25) for z, half in soles]
        loft(m, rings, lambda r, i: paint)
        cap(m, rings[0][::-1], paint)
        cap(m, rings[-1], paint)
    # Tread: a heel block's worth, a gap under the arch, then the ball and toe.
    for z, half in ((-.110, .060), (-.074, .064), (-.038, .064), (.060, .068), (.098, .078), (.136, .090), (.174, .090), (.212, .080), (.246, .060)):
        rise = max(0, z - .2) * .25
        for side in (-1, 1):
            m.box([side * (half - .014), .015 + rise, z], [.036, .022, .032], "tread")
        m.box([0, .015 + rise, z + .012], [.044, .020, .018], "tread")
    tops = [(-.120, .046, .115), (-.095, .054, .170), (-.030, .048, .190), (.035, .048, .168), (.090, .064, .138), (.140, .084, .126),
            (.190, .084, .120), (.232, .068, .102), (.258, .040, .076)]
    rings = [upper(z, half, .054 + max(0, z - .2) * .2, high) for z, half, high in tops]
    loft(m, rings, lambda r, i: ("steel" if i in (2, 3, 4) else "shade") if r >= 6 else "plate" if r < 2 and i in (0, 1, 5, 6) else "leather" if i in (2, 3, 4) else "leather_shade")
    cap(m, rings[0][::-1], "plate")
    cap(m, rings[-1], "shade")
    m.box([0, .124, .190], [.112, .010, .012], "dark", tilt=.2)  # the cap's rolled edge
    # Three straps over the instep, buckled on top, where a kick shows them.
    for z, y, wide, tilt in ((.138, .130, .128, .25), (.084, .150, .116, .50), (.030, .177, .098, .50)):
        m.box([0, y, z], [wide * .62, .014, .024], "dark", tilt=tilt)
        for side in (-1, 1):
            m.box([side * wide * .40, y - .024, z], [wide * .20, .044, .024], "dark", tilt=tilt)
        m.box([.018, y + .007, z], [.034, .012, .032], "steel", tilt=tilt)
    return m


def shin():
    m = Model(PAINT)
    rings = [round_leg(y, half, deep, back) for y, half, deep, back in (
        (.130, .046, .062, -.022), (.200, .046, .060, -.016), (.235, .060, .070, -.014), (.290, .078, .086, -.014), (.390, .084, .092, -.012), (.440, .080, .088, -.008))]
    loft(m, rings, lambda r, i: "leather" if r < 2 else "under")
    cuff = [round_leg(y, half, deep, -.008) for y, half, deep in ((.425, .084, .092), (.432, .098, .106), (.475, .100, .108), (.482, .086, .094))]
    loft(m, cuff, lambda r, i: "plate" if r == 1 else "dark")
    cap(m, cuff[-1], "dark")
    # The greave down the front, with a ridge, and a plate on the calf.
    front = [np.array([[.050, y, z - .020], [.018, y, z], [-.018, y, z], [-.050, y, z - .020], [-.040, y, z - .042], [.040, y, z - .042]])
             for y, z in ((.262, .076), (.276, .090), (.310, .094), (.400, .100), (.418, .092))]
    front = [ring[::-1] for ring in front]
    loft(m, front, lambda r, i: "plate" if i == 3 else "plate_shade")
    cap(m, front[0][::-1], "plate")
    cap(m, front[-1], "plate")
    for y, half, deep in ((.200, .054, .070), (.345, .088, .096)):  # straps, buckled on both sides
        band = [round_leg(y + dy, half, deep, -.014) for dy in (-.012, .012)]
        loft(m, band, lambda r, i: "dark")
        for side in (-1, 1):
            m.box([side * half * .96, y, -.004], [.012, .034, .038], "steel")
    m.box([.012, .200, .054], [.034, .036, .012], "steel")  # the ankle strap's buckle, in front
    for side in (-1, 1):  # the ankle's pivots, lit
        m.box([side * .062, .142, -.020], [.018, .052, .052], "steel")
        m.box([side * .072, .142, -.020], [.006, .022, .022], "glow")
    # As thick as the foot is large, or the boot looks like something held up on a stick.
    points = np.array(m.points) * [SHIN_THICK, 1, SHIN_THICK]
    normals = np.array(m.normals) / [SHIN_THICK, 1, SHIN_THICK]
    m.points, m.normals = points, normals / np.linalg.norm(normals, axis=1, keepdims=True)
    return m


def main():
    write_model(OUT, {"boot_foot": foot(), "boot_shin": shin()}, atlas(PAINT), {
        "squad_boot_opaque": ([n for n in PAINT if not n.startswith("plate") and n != "glow"], matte()),
        "squad_boot_plate": (["plate", "plate_shade"], matte()), "squad_boot_emissive": (["glow"], lit([1, .55, .12]))})


if __name__ == "__main__":
    main()
