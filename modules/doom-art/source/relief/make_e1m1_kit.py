"""Generates original procedural E1M1 micro-voxel textures, half-cube 3D reliefs,
surface_set (`e1m1_surfaces`), and architectural voxel_kit (`e1m1_relief`, resolution 8)
for Tales Doom's Hangar micro-voxel pass.

Zero id Software media — 100% original procedural pixel-scale surfaces inspired by
classic Phobos techbase palettes (STARTAN, COMPBLUE, BROWNGRN, NUKAGE, FLAT14, TLITE).

Run from repo root:
    python3 modules/doom-art/source/relief/make_e1m1_kit.py
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

from draw import CUT, Piece

ROOT = Path(__file__).resolve().parents[4]
ART = ROOT / "modules" / "doom-art"
TEX_OUT = ART / "textures" / "relief"
KIT_OUT = ART / "e1m1_relief.json"
CELL = 8  # 12.5 cm micro-voxels at cell_size=1.0, resolution=4, detail=2 (half-cube relief = 6.25 cm)


# ---- Procedural 1-cube-per-pixel E1M1 textures ----

def smooth(rng, high, wide, down, across, layers=4, fade=0.5):
    total, weight = np.zeros((high, wide)), 1.0
    for _ in range(layers):
        down, across = min(down, high), min(across, wide)
        grid = rng.random((down, across))
        y, x = np.arange(high) * down / high, np.arange(wide) * across / wide
        row, col = y.astype(int), x.astype(int)
        v, u = (y - row)[:, None], (x - col)[None, :]
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        below, right = (row + 1) % down, (col + 1) % across
        total += weight * ((grid[row][:, col] * (1 - u) + grid[row][:, right] * u) * (1 - v)
                           + (grid[below][:, col] * (1 - u) + grid[below][:, right] * u) * v)
        down, across, weight = down * 2, across * 2, weight * fade
    return (total - total.min()) / (total.max() - total.min() + 1e-9)


def blend(low, high, share):
    return np.array(low, float) + (np.array(high, float) - np.array(low, float)) * share[..., None]


def save_tex(name, pic):
    TEX_OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(pic.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA").save(TEX_OUT / f"{name}.png", optimize=True)


def painted_tex(name, seed, base, primer, metal, wear=0.8):
    rng, s = np.random.default_rng(seed), 64
    pic = blend(np.array(base) * 0.84, np.array(base) * 1.12, smooth(rng, s, s, 4, 5))
    # Vertical grime streaks
    for _ in range(int(55 * wear)):
        x, y, ln = int(rng.integers(s)), int(rng.integers(s)), int(rng.integers(4, 20))
        st = rng.uniform(0.12, 0.28)
        for k in range(ln):
            pic[(y + k) % s, x] *= (1.0 - st * (1 - k / ln))
    worn = smooth(rng, s, s, 5, 5) > 0.56
    chip = (rng.random((s, s)) < 0.08 * wear) & worn
    bare = (rng.random((s, s)) < 0.03 * wear) & worn
    pic[chip] = np.array(primer) * (0.85 + 0.3 * rng.random((chip.sum(), 1)))
    pic[bare] = np.array(metal) * (0.85 + 0.3 * rng.random((bare.sum(), 1)))
    save_tex(name, pic)


def metal_tex(name, seed, low, high, rust, share=0.35):
    rng, s = np.random.default_rng(seed), 64
    rolled = 0.65 * smooth(rng, s, s, 4, 4) + 0.35 * smooth(rng, s, s, 32, 3, 2)
    pic = blend(low, high, rolled)
    sp = smooth(rng, s, s, 6, 6, 4)
    eaten = np.clip((sp - (1.0 - share)) * 4.0, 0, 1) * (0.55 + 0.45 * rng.random((s, s)))
    save_tex(name, blend(pic, np.array(rust) * (0.8 + 0.4 * rng.random((s, s, 1))), eaten))


def carpet_tex(name, seed, low, high, line):
    rng, s = np.random.default_rng(seed), 64
    y, x = np.mgrid[0:s, 0:s]
    weave = 0.65 * smooth(rng, s, s, 6, 6, 3) + 0.35 * (((x + y) % 2) * 0.5 + 0.25)
    pic = blend(low, high, weave)
    seam = (x % 16 == 0) | (y % 16 == 0)
    pic[seam] = np.array(line)
    save_tex(name, pic)


def make_all_textures():
    # Classic E1M1 Phobos wall/floor/ceiling palettes
    painted_tex("startan", 201, (158, 134, 96), (110, 82, 56), (104, 108, 110), 0.95)
    painted_tex("browngrn", 202, (110, 108, 76), (82, 66, 48), (94, 96, 94), 1.1)
    painted_tex("brown1", 203, (124, 92, 68), (80, 56, 40), (104, 100, 96), 1.15)
    painted_tex("compblue", 204, (54, 76, 136), (40, 52, 90), (106, 122, 152), 0.65)
    painted_tex("sladwall", 205, (84, 110, 82), (62, 76, 56), (96, 102, 98), 0.95)
    painted_tex("brown144", 206, (104, 98, 84), (72, 68, 56), (86, 86, 82), 1.0)
    metal_tex("steel", 207, (92, 98, 110), (138, 144, 154), (108, 76, 48), 0.25)
    metal_tex("dark_steel", 208, (44, 48, 56), (76, 82, 92), (82, 56, 38), 0.28)
    metal_tex("floor_hex", 209, (52, 56, 64), (82, 86, 94), (72, 62, 48), 0.24)
    carpet_tex("blue_carpet", 210, (34, 58, 144), (58, 92, 192), (22, 38, 102))
    metal_tex("floor_brown", 211, (64, 52, 42), (96, 78, 60), (76, 52, 34), 0.30)
    painted_tex("floor_yard", 212, (66, 78, 56), (48, 56, 42), (72, 70, 64), 0.85)
    metal_tex("ceil_dark", 213, (40, 44, 52), (66, 70, 80), (54, 44, 36), 0.20)
    metal_tex("step_trim", 214, (112, 108, 98), (150, 144, 132), (104, 80, 54), 0.30)

    # Animated toxic green nukage
    rng, s = np.random.default_rng(215), 64
    whorl = smooth(rng, s, s, 5, 5, 4)
    line = 1 - np.clip(np.abs(whorl - 0.5) * 9, 0, 1)
    save_tex("nukage", blend((12, 96, 18), (124, 255, 68), 0.35 * whorl + 0.65 * line))

    # UAC computer console screen
    rng, s = np.random.default_rng(216), 64
    pic = np.full((s, s, 3), (4, 18, 10), float)
    for y in range(2, s, 4):
        if rng.random() < 0.18:
            continue
        x = 2 + int(rng.integers(0, 3)) * 2
        while x < s * rng.uniform(0.4, 0.92):
            ln = int(rng.integers(2, 8))
            pic[y:y + 2, x:min(x + ln, s - 2)] = (66, 255, 118)
            x += ln + 2
    for b in range(6):
        h = int(rng.integers(4, 18))
        pic[s - 3 - h:s - 3, s - 26 + b * 4:s - 24 + b * 4] = (255, 176, 44)
    save_tex("screen", pic)

    # Overhead TLITE lamp & Phobos overcast skylight
    rng, s = np.random.default_rng(217), 32
    y, _ = np.mgrid[0:s, 0:s]
    pic = np.array((255, 240, 210), float) * (1 - 0.14 * (y % 4 == 0))[..., None]
    save_tex("lamp", pic * (0.95 + 0.05 * rng.random((s, s)))[..., None])

    rng, s = np.random.default_rng(218), 64
    cloud = smooth(rng, s, s, 4, 4, 4)
    save_tex("sky_panel", blend((114, 132, 152), (186, 200, 214), cloud))

    # Hazard warning stripe
    rng, s = np.random.default_rng(219), 32
    y, x = np.mgrid[0:s, 0:s]
    haz = np.where(((x + y) % 8 < 4)[..., None], (208, 146, 28), (30, 28, 28)).astype(float)
    save_tex("hazard", haz * (0.85 + 0.25 * smooth(rng, s, s, 4, 4))[..., None])


# ---- Surface Set + Half-Cube 3D Reliefs ----

def _rows(text):
    return [ln.strip() for ln in text.strip().splitlines() if ln.strip()]


RELIEFS = {
    "startan_rib": {
        "border": 4,
        "wear": 0.22,
        "picture": _rows("""
            ################
            ################
            ##............##
            ##..#......#..##
            ##............##
            ##............##
            ##............##
            ################
            ################
            ##............##
            ##............##
            ##............##
            ##..#......#..##
            ##............##
            ################
            ################
        """),
    },
    "bulkhead": {
        "border": 4,
        "wear": 0.20,
        "picture": _rows("""
            ################
            ################
            ##............##
            ##..########..##
            ##..#......#..##
            ##..#......#..##
            ##..########..##
            ##..########..##
            ##..########..##
            ##..########..##
            ##..#......#..##
            ##..#......#..##
            ##..########..##
            ##............##
            ################
            ################
        """),
    },
    "girder": {
        "border": 4,
        "wear": 0.26,
        "picture": _rows("""
            ################
            ################
            ##............##
            ##............##
            ##............##
            ################
            ################
            ##............##
            ##............##
            ##............##
            ##............##
            ##............##
            ##............##
            ##............##
            ################
            ################
        """),
    },
    "hex_slab": {
        "border": 2,
        "wear": 0.0,
        "picture": _rows("""
            ............
            .##########.
            .##########.
            .##########.
            .##########.
            .##########.
            .##########.
            .##########.
            .##########.
            .##########.
            .##########.
            ............
        """),
    },
    "carpet_tile": {
        "border": 2,
        "wear": 0.0,
        "picture": _rows("""
            ################
            #..............#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #.############.#
            #..............#
            ################
        """),
    },
    "comp_grid": {
        "border": 4,
        "wear": 0.14,
        "picture": _rows("""
            ################
            ################
            ##..##....##..##
            ##..##....##..##
            ################
            ##....####....##
            ##....####....##
            ##....####....##
            ##....####....##
            ################
            ##..##....##..##
            ##..##....##..##
            ##..##....##..##
            ##............##
            ################
            ################
        """),
    },
    "corrugated": {
        "border": 0,
        "wear": 0.30,
        "picture": _rows("""
            ##..##..##..##..
            ##..##..##..##..
            ##..##..##..##..
            ##..##..##..##..
            ##..##..##..##..
            ##..##..##..##..
            ##..##..##..##..
            ##..##..##..##..
        """),
    },
    "tread": {
        "border": 0,
        "wear": 0.0,
        "picture": _rows("""
            ........
            ####....
            ........
            ........
            ........
            ....####
            ........
            ........
        """),
    },
}


def surf(tex, size=4.0, relief=None, **kw):
    tones = {k[2:]: v for k, v in kw.items() if k.startswith("t_")}
    d = {"texture": f"e1_rel_{tex}", "size": [size, size], **{k: v for k, v in kw.items() if not k.startswith("t_")}, "tones": tones}
    if relief:
        d["relief"] = relief
    return d


def painted_surf(tex, relief, roughness, worn_to, metalness=0.0):
    plain = surf(tex, size=4.0, relief=relief, roughness=roughness, metalness=metalness, t_cube=0.10, t_patch=0.08, t_stretch=0.20)
    worn = surf(tex, size=4.0, relief=relief, color="#fffff2", roughness=max(0.2, round(roughness - 0.12, 2)), metalness=metalness,
                t_cube=0.24, t_patch=0.10, t_stretch=0.10, t_dark="#b8a088", t_light="#fffff4", t_odd=worn_to, t_odd_share=0.35, t_odd_clump=0)
    return plain, worn


def build_surfaces():
    s = {}
    for name, tex, rel, rough, worn_to, met in (
        ("e1_startan", "startan", "startan_rib", 0.60, "#7c786e", 0.08),
        ("e1_browngrn", "browngrn", "startan_rib", 0.66, "#6a6c62", 0.06),
        ("e1_brown1", "brown1", "corrugated", 0.68, "#746458", 0.08),
        ("e1_compblue", "compblue", "comp_grid", 0.48, "#6a7ca4", 0.18),
        ("e1_sladwall", "sladwall", "startan_rib", 0.62, "#627262", 0.10),
        ("e1_brown144", "brown144", "corrugated", 0.80, "#706e64", 0.0),
        ("e1_steel", "steel", "girder", 0.48, "#8c929e", 0.24),
        ("e1_dark_steel", "dark_steel", "girder", 0.54, "#545a66", 0.18),
        ("e1_door", "steel", "bulkhead", 0.46, "#8890a0", 0.28),
        ("e1_floor_hex", "floor_hex", "hex_slab", 0.54, "#848892", 0.12),
        ("e1_blue_carpet", "blue_carpet", "carpet_tile", 0.86, "#3a56a8", 0.0),
        ("e1_floor_brown", "floor_brown", "hex_slab", 0.62, "#7c6a58", 0.06),
        ("e1_floor_yard", "floor_yard", None, 0.86, "#5c6850", 0.0),
        ("e1_ceil", "ceil_dark", "girder", 0.62, "#585c66", 0.10),
        ("e1_step", "step_trim", "tread", 0.50, "#908a7e", 0.18),
    ):
        plain, worn = painted_surf(tex, rel, rough, worn_to, met)
        plain["worn"] = f"{name}_worn"
        s[name] = plain
        s[f"{name}_worn"] = worn

    s["e1_black"] = surf("dark_steel", size=4.0, color="#26282e", roughness=0.92, t_cube=0.14, t_patch=0.06, t_stretch=0.08)
    s["e1_copper"] = surf("steel", size=4.0, color="#eb9e64", roughness=0.36, metalness=0.72, t_cube=0.16, t_patch=0.08, t_stretch=0.14)
    s["e1_hazard"] = surf("hazard", size=2.0, relief="tread", roughness=0.58, t_cube=0.10, t_patch=0.05, t_stretch=0.15)
    s["e1_nukage"] = surf("nukage", size=4.0, roughness=0.20, glow_strength=2.3, glow_picture=True, t_cube=0.18, t_patch=0.10, t_stretch=0.18, t_grime_amount=0, t_flicker=0.32, t_flicker_speed=1.3)
    s["e1_screen"] = surf("screen", size=2.0, roughness=0.22, glow_strength=2.4, glow_picture=True, t_cube=0, t_patch=0, t_stretch=0, t_grain=0, t_grime_amount=0)
    s["e1_tlite"] = surf("lamp", size=1.0, roughness=0.35, color="#fff2d4", glow="#ffe8b8", glow_strength=2.6, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.04, t_grime_amount=0)
    s["e1_lite_cool"] = surf("lamp", size=1.0, roughness=0.30, color="#d6f0ff", glow="#a8e2ff", glow_strength=2.6, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.04, t_grime_amount=0)
    s["e1_sky_lamp"] = surf("sky_panel", size=4.0, roughness=0.45, color="#b8cadc", glow="#9cb4cc", glow_strength=1.9, glow_picture=True, t_cube=0.04, t_patch=0.04, t_stretch=0.04, t_grime_amount=0)
    s["e1_red_glow"] = surf("lamp", size=1.0, roughness=0.35, color="#ff3a22", glow="#ff2c14", glow_strength=2.8, t_cube=0.06, t_patch=0, t_stretch=0, t_grime_amount=0)
    s["e1_amber_glow"] = surf("lamp", size=1.0, roughness=0.35, color="#ffaa2c", glow="#ffa020", glow_strength=2.2, t_cube=0.06, t_patch=0, t_stretch=0, t_grime_amount=0)
    s["e1_green_glow"] = surf("lamp", size=1.0, roughness=0.35, color="#52ff5a", glow="#40ff48", glow_strength=1.8, t_cube=0.06, t_patch=0, t_stretch=0, t_grime_amount=0)
    s["e1_white"] = surf("lamp", size=2.0, color="#e0e2dc", roughness=0.58, t_cube=0.06, t_patch=0.04, t_stretch=0.08)
    return s


# ---- E1M1 Micro-Voxel Kit (resolution = 8: wall Proud <= 2, Cut <= 4, door leaf Proud <= 1, floor/ceil 8x8) ----

def build_kit():
    pieces = {}

    def piece(name, wide, high):
        pieces[name] = Piece(wide, high)
        return pieces[name]

    # Bands & Ribs (Proud <= 2!)
    kerb = piece("e1_kerb", 1, 2)
    kerb.put(0, 0, 0, 1, 2, 1, "trim").put(0, 0, 0, 1, 1, 2, "trim")

    belt = piece("e1_belt", 8, 3)
    belt.put(0, 0, 0, 8, 3, 1, "trim").put(0, 1, 0, 8, 1, 2, "frame")

    cornice = piece("e1_cornice", 1, 3)
    cornice.put(0, 0, 0, 1, 1, 1, "trim").put(0, 1, 0, 1, 2, 2, "frame")

    strut = piece("e1_strut", 4, 16)
    strut.put(1, 0, 0, 2, 16, 2, "frame")
    strut.put(0, 0, 0, 4, 3, 2, "trim").put(0, 13, 0, 4, 3, 2, "trim")
    strut.put(1, 6, 0, 2, 2, 2, "trim")
    strut.grows(rows=(5, 11))

    corner_post = piece("e1_corner_post", 1, 6)
    corner_post.put(0, 0, 0, 1, 6, 1, "frame").grows(rows=(2, 3))

    corner_iron = piece("e1_corner_iron", 1, 12)
    corner_iron.put(0, 2, 0, 1, 8, 1, "trim").grows(rows=(4, 7))

    # Wall Panels (shallow recessed grooves)
    plate = piece("e1_plate", 5, 5)
    plate.rim(0, 0, -1, 5, 5, 1, 1, CUT).rim(0, 0, -2, 5, 5, 1, 1, "trim")
    plate.grows(columns=(2, 2), rows=(2, 2))

    plate_split = piece("e1_plate_split", 5, 8)
    plate_split.rim(0, 0, -1, 5, 8, 1, 1, CUT).rim(0, 0, -2, 5, 8, 1, 1, "trim")
    plate_split.put(1, 4, -1, 3, 1, 1, CUT).put(1, 4, -2, 3, 1, 1, "trim")
    plate_split.grows(columns=(2, 2), rows=(5, 5))

    comp_panel = piece("e1_comp_panel", 5, 5)
    comp_panel.put(1, 1, -1, 3, 3, 1, "second")
    comp_panel.rim(0, 0, -1, 5, 5, 1, 1, CUT).rim(0, 0, -2, 5, 5, 1, 1, "trim")
    comp_panel.grows(columns=(2, 2), rows=(2, 2))

    # ---- Iconic E1M1 Recessed Wall Insets (sunk 2..3 voxels deep, Proud <= 2!) ----

    # UAC Mainframe Computer Bank (COMPSTA1 / COMPUTE2)
    comp = piece("e1_comp_bank", 12, 10)
    comp.sink(1, 1, 10, 8, 3, "e1_black", "trim").rim(0, 0, 0, 12, 10, 1, 1, "frame")
    comp.put(2, 4, -2, 8, 4, 1, "e1_screen")
    comp.put(2, 2, -2, 3, 1, 2, "e1_dark_steel").put(6, 2, -2, 4, 1, 2, "e1_steel")
    comp.set(3, 2, 0, "e1_green_glow")
    comp.set(8, 2, 0, "e1_amber_glow")
    comp.shines(6, 6, "#88f0b8", 2.0, 4.0)

    # Classic Doom LITE3 vertical illuminated strip recessed in steel bezel
    lite = piece("e1_lite_col", 4, 12)
    lite.sink(1, 1, 2, 10, 2, "e1_black", "trim").rim(0, 0, 0, 4, 12, 1, 1, "frame")
    lite.put(1, 1, -1, 2, 10, 1, "e1_lite_cool")
    lite.grows(rows=(4, 7))
    lite.shines(2, 6, "#c4ebff", 2.2, 4.8)

    # Recessed slatted Phobos techbase air vent
    vent = piece("e1_vent", 10, 8)
    vent.sink(1, 1, 8, 6, 3, "e1_black", "trim").rim(0, 0, 0, 10, 8, 1, 1, "frame")
    for v in (2, 4, 6):
        vent.put(1, v, -1, 8, 1, 1, "trim")

    # Recessed vertical industrial copper & steel pipe chase
    pipes = piece("e1_pipes", 10, 10)
    pipes.sink(1, 0, 8, 10, 3, "e1_black", "trim").rim(0, 0, 0, 10, 10, 1, 1, "frame")
    pipes.put(2, 0, -2, 2, 10, 2, "e1_copper").put(6, 0, -2, 2, 10, 2, "e1_steel")
    pipes.put(1, 3, -1, 8, 1, 2, "trim").put(1, 7, -1, 8, 1, 2, "trim")

    # Nukage drainage grate (NUKE24 homage) with glowing slime seepage
    drain = piece("e1_nukage_drain", 10, 6)
    drain.sink(1, 1, 8, 4, 3, "e1_black", "trim").rim(0, 0, 0, 10, 6, 1, 1, "frame")
    drain.put(2, 1, -2, 6, 2, 2, "e1_nukage")
    for u in (3, 5, 7):
        drain.put(u, 1, -1, 1, 4, 1, "trim")
    drain.shines(5, 2, "#58ff70", 1.8, 3.8)

    # Exterior armored bunker observation embrasure
    slit = piece("e1_bunker_slit", 12, 7)
    slit.sink(2, 2, 8, 3, 3, "e1_black", "trim").rim(0, 0, 0, 12, 7, 1, 1, "frame")
    slit.put(5, 2, -1, 2, 3, 1, "frame")

    # Iconic glowing red EXIT sign inset (over the E1M1 exit airlock!)
    ex = piece("e1_exit_sign", 8, 5)
    ex.put(0, 0, 0, 8, 5, 1, "e1_dark_steel").rim(0, 0, 0, 8, 5, 2, 1, "trim")
    ex.put(1, 1, 1, 6, 3, 1, "e1_black").put(2, 2, 1, 4, 1, 1, "e1_red_glow")
    ex.shines(4, 2, "#ff4028", 2.6, 4.5, mode="pulse", speed=1.4, min_intensity=0.75)

    # ---- Doorways (lift motion -> leaf Proud <= 1; no mid-span posts on multi-cell Doom doors!) ----
    dframe = piece("e1_door_frame", 8, 8)
    dframe.put(0, 6, 0, 8, 2, 2, "frame")
    dframe.put(0, 6, 1, 8, 1, 1, "e1_hazard")
    dframe.grows(columns=(1, 6), rows=(0, 5))

    lip = piece("e1_lip", 1, 2)
    lip.put(0, 0, 0, 1, 2, 1, "trim").put(0, 0, 1, 1, 1, 1, "frame")

    dleaf = piece("e1_door_leaf", 8, 8)
    dleaf.put(0, 0, 0, 8, 8, 1, "main")
    dleaf.put(0, 0, 0, 8, 1, 1, "frame").put(0, 7, 0, 8, 1, 1, "frame")
    dleaf.put(0, 3, 0, 8, 2, 1, "e1_hazard")
    dleaf.grows(columns=(2, 5), rows=(5, 6))

    doorway = {"frame": "e1_door_frame", "lip": "e1_lip", "leaf": "e1_door_leaf"}

    # ---- 8x8 Floors & Ceilings (exact kit.resolution x kit.resolution!) ----
    def floor_slab(name, stuff="main", studs=True):
        p = piece(name, CELL, CELL)
        p.put(0, 0, -1, CELL, CELL, 1, stuff)
        if studs:
            p.set(1, 1, -1, "trim")
            p.set(6, 6, -1, "trim")
        return p

    floor_slab("e1_floor_hex", "e1_floor_hex", False)
    floor_slab("e1_floor_carpet", "e1_blue_carpet", False)
    floor_slab("e1_floor_brown", "e1_floor_brown", False)
    floor_slab("e1_floor_yard", "e1_floor_yard", False)
    floor_slab("e1_floor_nukage", "e1_nukage", False)

    ceil_plate = piece("e1_ceil_plate", CELL, CELL)
    ceil_plate.put(0, 0, -1, CELL, CELL, 1, "e1_ceil")

    DOWN = {"kind": "spot", "angle": 155, "softness": 0.85, "shadows": True}

    def tlite_bay(name, lamp_surf):
        p = piece(name, CELL, CELL)
        p.sink(1, 1, 6, 6, 1, "e1_white")
        p.put(2, 2, -2, 4, 4, 1, lamp_surf)
        return p

    tlite_bay("e1_tlite_bay", "e1_tlite")
    tlite_bay("e1_tlite_lamp", "e1_tlite").shines(4, 4, "#ffe2b0", 14, 11, out=1.2, **DOWN, shadow_size=512)
    tlite_bay("e1_tlite_cool", "e1_lite_cool").shines(4, 4, "#c8ecff", 13, 10, out=1.2, **DOWN, shadow_size=512)

    yard_sky = piece("e1_yard_sky", CELL, CELL)
    yard_sky.put(0, 0, -1, CELL, CELL, 1, "e1_sky_lamp")
    yard_sky_lit = piece("e1_yard_sky_lit", CELL, CELL)
    yard_sky_lit.put(0, 0, -1, CELL, CELL, 1, "e1_sky_lamp")
    yard_sky_lit.shines(4, 4, "#c6d8ec", 18, 16, out=1.5, **DOWN, shadow_size=1024)

    # ---- E1M1 Zone Styles ----
    base_bands = [{"id": "kerb", "piece": "e1_kerb"}, {"id": "belt", "piece": "e1_belt", "at": 10}, {"id": "cornice", "piece": "e1_cornice", "at": -3}]
    base_panels = [{"piece": "e1_plate", "weight": 4}, {"piece": "e1_plate_split", "weight": 2}]
    ceil_warm = {
        "rows": ["cccc", "cLcc", "cccc", "ccbc"],
        "tiles": {
            "c": [{"piece": "e1_ceil_plate"}],
            "b": [{"piece": "e1_tlite_bay"}],
            "L": [{"piece": "e1_tlite_lamp"}],
        },
    }
    ceil_cool = {
        "rows": ["cccc", "cLcc", "cccc", "ccbc"],
        "tiles": {
            "c": [{"piece": "e1_ceil_plate"}],
            "b": [{"piece": "e1_tlite_bay"}],
            "L": [{"piece": "e1_tlite_cool"}],
        },
    }
    ceil_yard = {
        "rows": ["ssss", "sLss", "ssss", "ssss"],
        "tiles": {
            "s": [{"piece": "e1_yard_sky"}],
            "L": [{"piece": "e1_yard_sky_lit"}],
        },
    }

    styles = {
        "start_hall": {
            "materials": {"second": "e1_startan", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 3.0, "rib": "e1_strut", "post": "e1_corner_post", "edge": "e1_corner_iron",
            "panels": base_panels, "panel_width": 8,
            "inserts": [
                {"piece": "e1_comp_bank", "every": 7, "over": "belt"},
                {"piece": "e1_lite_col", "every": 6, "over": "belt"},
                {"piece": "e1_vent", "every": 6, "under": "belt"},
                {"piece": "e1_pipes", "every": 8, "over": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["h"], "tiles": {"h": [{"piece": "e1_floor_hex"}]}},
            "ceiling": ceil_warm,
        },
        "blue_carpet": {
            "materials": {"second": "e1_startan", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 3.0, "rib": "e1_strut", "post": "e1_corner_post", "edge": "e1_corner_iron",
            "panels": base_panels, "panel_width": 8,
            "inserts": [
                {"piece": "e1_comp_bank", "every": 6, "over": "belt"},
                {"piece": "e1_lite_col", "every": 5, "over": "belt"},
                {"piece": "e1_vent", "every": 7, "under": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["c"], "tiles": {"c": [{"piece": "e1_floor_carpet"}]}},
            "ceiling": ceil_warm,
        },
        "computer_room": {
            "materials": {"second": "e1_compblue", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 2.5, "rib": "e1_strut", "post": "e1_corner_post", "edge": "e1_corner_iron",
            "panels": [{"piece": "e1_comp_panel", "weight": 5}, {"piece": "e1_plate_split", "weight": 2}], "panel_width": 8,
            "inserts": [
                {"piece": "e1_comp_bank", "every": 4, "over": "belt"},
                {"piece": "e1_lite_col", "every": 5, "over": "belt"},
                {"piece": "e1_vent", "every": 7, "under": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["h"], "tiles": {"h": [{"piece": "e1_floor_hex"}]}},
            "ceiling": ceil_cool,
        },
        "nukage_refinery": {
            "materials": {"second": "e1_browngrn", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 3.0, "rib": "e1_strut", "post": "e1_corner_post", "edge": "e1_corner_iron",
            "panels": base_panels, "panel_width": 8,
            "inserts": [
                {"piece": "e1_nukage_drain", "every": 5, "under": "belt"},
                {"piece": "e1_pipes", "every": 5, "over": "belt"},
                {"piece": "e1_vent", "every": 6, "over": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["b"], "tiles": {"b": [{"piece": "e1_floor_brown"}]}},
            "ceiling": ceil_warm,
        },
        "nukage_pit": {
            "materials": {"second": "e1_sladwall", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -3}],
            "bay": 3.0, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 8,
            "inserts": [{"piece": "e1_nukage_drain", "every": 4}, {"piece": "e1_pipes", "every": 6}],
            "doorway": doorway,
            "floor": {"rows": ["n"], "tiles": {"n": [{"piece": "e1_floor_nukage"}]}},
            "ceiling": ceil_warm,
        },
        "courtyard_nukage": {
            "materials": {"second": "e1_brown144", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -3}],
            "bay": 4.0, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 8,
            "inserts": [{"piece": "e1_bunker_slit", "every": 5}],
            "doorway": doorway,
            "floor": {"rows": ["n"], "tiles": {"n": [{"piece": "e1_floor_nukage"}]}},
            "ceiling": ceil_yard,
        },
        "courtyard": {
            "materials": {"second": "e1_brown144", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -3}],
            "bay": 4.0, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 8,
            "inserts": [{"piece": "e1_bunker_slit", "every": 5}],
            "doorway": doorway,
            "floor": {"rows": ["y"], "tiles": {"y": [{"piece": "e1_floor_yard"}]}},
            "ceiling": ceil_yard,
        },
        "exit_room": {
            "materials": {"second": "e1_dark_steel", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 2.5, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 8,
            "inserts": [{"piece": "e1_exit_sign", "every": 3, "over": "belt"}, {"piece": "e1_comp_bank", "every": 5, "over": "belt"}],
            "doorway": doorway,
            "floor": {"rows": ["h"], "tiles": {"h": [{"piece": "e1_floor_hex"}]}},
            "ceiling": ceil_warm,
        },
        "pillar": {
            "materials": {"second": "e1_steel", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -3}],
            "panels": base_panels, "panel_width": 8,
            "inserts": [{"piece": "e1_lite_col", "every": 2}],
        },
    }

    kit = {
        "type": "voxel_kit",
        "id": "e1m1_relief",
        "name": "E1M1 Hangar Micro-Voxel Relief Kit",
        "surfaces": "e1m1_surfaces",
        "resolution": CELL,
        "materials": {"second": "e1_startan", "trim": "e1_dark_steel", "frame": "e1_steel"},
        "pieces": {name: drawn.json() for name, drawn in pieces.items()},
        "styles": styles,
        "themes": {
            "hangar": {
                "name": "Phobos Hangar",
                "tags": ["techbase"],
                "surfaces": {"walls": "e1_startan", "floors": "e1_floor_hex", "ceilings": "e1_ceil", "doors": "e1_door"},
                "roles": {"hall": "start_hall", "atrium": "blue_carpet", "pillar": "pillar"},
            },
            "computer": {
                "name": "Phobos Computer Station",
                "tags": ["computer", "techbase"],
                "surfaces": {"walls": "e1_compblue", "floors": "e1_floor_hex", "ceilings": "e1_ceil", "doors": "e1_door"},
                "roles": {"hall": "computer_room", "pillar": "pillar"},
            },
            "nukage": {
                "name": "Phobos Nukage Refinery",
                "tags": ["nukage"],
                "surfaces": {"walls": "e1_browngrn", "floors": "e1_floor_brown", "ceilings": "e1_ceil", "doors": "e1_door"},
                "roles": {"hall": "nukage_refinery", "trench": "nukage_pit", "pillar": "pillar"},
            },
            "courtyard": {
                "name": "Phobos Outdoor Courtyard",
                "tags": ["courtyard"],
                "surfaces": {"walls": "e1_brown144", "floors": "e1_floor_yard", "ceilings": "e1_sky_lamp", "doors": "e1_door"},
                "roles": {"hall": "courtyard", "pillar": "pillar"},
            },
        },
    }
    return kit


def main():
    make_all_textures()
    surfaces = build_surfaces()
    kit = build_kit()
    surface_set = {"type": "surface_set", "id": "e1m1_surfaces", "reliefs": RELIEFS, "surfaces": surfaces}
    tex_names = sorted({v["texture"] for v in surfaces.values()})
    assets = [
        {"type": "asset", "id": name, "media": "image", "file": f"textures/relief/{name.removeprefix('e1_rel_')}.png", "sampling": "nearest"}
        for name in tex_names
    ]
    KIT_OUT.write_text(json.dumps([kit, surface_set, *assets], indent=2) + "\n")
    print(f"Wrote {len(assets)} textures + {len(surfaces)} surfaces + {len(kit['pieces'])} pieces + {len(kit['styles'])} styles -> {KIT_OUT.relative_to(ROOT)} ({KIT_OUT.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    main()
