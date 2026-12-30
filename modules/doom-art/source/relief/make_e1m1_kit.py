"""Generates E1M1's 6.25 cm micro-voxel kit (`resolution: 16`, 3.125 cm half-cube 3D reliefs),
PBR-calibrated LivingWorlds-Moss 1993 VGA textures, `studio voxel synth-relief` seamless reliefs,
surface_set (`e1m1_surfaces`), and high-detail architectural voxel_kit (`e1m1_relief`).

Zero id Software media — 100% original generated VGA textures & procedural reliefs inspired by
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
TEX_SRC = ART / "textures"
TEX_OUT = ART / "textures" / "relief"
SYNTH_PATH = Path(__file__).resolve().parent / "synth_reliefs.json"
KIT_OUT = ART / "e1m1_relief.json"
CELL = 16  # 6.25 cm micro-voxels at cell_size=1.0, resolution=4, detail=4 (half-cube relief = 3.125 cm)


# ---- PBR-calibrated VGA textures + helper procedural textures ----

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


def vga_tex(name, src_file, gamma=0.68, scale=1.0, tint=(1.0, 1.0, 1.0), floor_lift=6.0):
    """Calibrates one of doom-art's original LivingWorlds-Moss 1993 VGA textures for PBR
    micro-voxel lighting, preserving 100% of the crisp generated pixel art while lifting
    shadow-heavy VGA albedos into PBR's midtone range."""
    im = Image.open(TEX_SRC / src_file).convert("RGB")
    arr = np.asarray(im, dtype=np.float32) / 255.0
    arr = np.power(np.clip(arr, 0.0, 1.0), gamma) * 255.0 * scale + floor_lift
    arr *= np.array(tint, dtype=np.float32)[None, None, :]
    save_tex(name, arr)


def make_all_textures():
    vga_tex("startan", "tex_tech_tan.png", gamma=0.72, scale=1.10, tint=(1.06, 1.00, 0.90), floor_lift=10.0)
    vga_tex("browngrn", "tex_green_tech.png", gamma=0.62, scale=1.15, tint=(1.02, 1.04, 0.92), floor_lift=8.0)
    vga_tex("brown1", "tex_brown_wall.png", gamma=0.58, scale=1.15, tint=(1.10, 1.02, 0.94), floor_lift=8.0)
    vga_tex("compblue", "tex_comp_bank.png", gamma=0.60, scale=1.18, tint=(0.82, 0.96, 1.38), floor_lift=10.0)
    vga_tex("sladwall", "tex_green_tech.png", gamma=0.62, scale=1.12, tint=(0.90, 1.08, 0.92), floor_lift=8.0)
    vga_tex("brown144", "tex_brown_wall.png", gamma=0.62, scale=1.12, tint=(0.98, 1.04, 0.94), floor_lift=10.0)
    vga_tex("steel", "tex_steel_wall.png", gamma=0.68, scale=1.12, tint=(0.96, 1.00, 1.06), floor_lift=10.0)
    vga_tex("dark_steel", "tex_support_strut.png", gamma=0.64, scale=1.10, tint=(0.94, 0.98, 1.04), floor_lift=8.0)
    vga_tex("door", "tex_door_blast.png", gamma=0.72, scale=1.12, tint=(1.00, 1.00, 1.02), floor_lift=8.0)
    vga_tex("floor_hex", "tex_floor_steel.png", gamma=0.66, scale=1.10, tint=(0.96, 0.98, 1.04), floor_lift=8.0)
    vga_tex("blue_carpet", "tex_floor_cobalt.png", gamma=0.56, scale=1.22, tint=(0.76, 0.94, 1.48), floor_lift=8.0)
    vga_tex("floor_brown", "tex_floor_slate.png", gamma=0.72, scale=1.08, tint=(1.04, 0.98, 0.92), floor_lift=8.0)
    painted_tex("floor_yard", 212, (66, 78, 56), (48, 56, 42), (72, 70, 64), 0.85)
    vga_tex("ceil_dark", "tex_ceil_dark.png", gamma=0.62, scale=1.15, tint=(0.94, 0.98, 1.04), floor_lift=8.0)
    vga_tex("step_trim", "tex_step_trim.png", gamma=0.70, scale=1.12, tint=(1.02, 1.00, 0.96), floor_lift=8.0)

    vga_tex("nukage", "tex_nukage_slime.png", gamma=0.78, scale=1.20, tint=(0.92, 1.18, 0.88), floor_lift=4.0)
    vga_tex("screen", "tex_comp_bank.png", gamma=0.66, scale=1.28, tint=(0.96, 1.08, 1.02), floor_lift=4.0)
    vga_tex("lamp", "tex_ceil_light.png", gamma=0.85, scale=1.10, tint=(1.04, 1.00, 0.92), floor_lift=6.0)
    vga_tex("light_strip", "tex_light_strip.png", gamma=0.85, scale=1.10, tint=(0.94, 1.02, 1.08), floor_lift=6.0)

    rng, s = np.random.default_rng(218), 64
    cloud = smooth(rng, s, s, 4, 4, 4)
    save_tex("sky_panel", blend((114, 132, 152), (186, 200, 214), cloud))

    rng, s = np.random.default_rng(219), 32
    y, x = np.mgrid[0:s, 0:s]
    haz = np.where(((x + y) % 8 < 4)[..., None], (208, 146, 28), (30, 28, 28)).astype(float)
    save_tex("hazard", haz * (0.85 + 0.25 * smooth(rng, s, s, 4, 4))[..., None])


# ---- High-Detail 3.125 cm Half-Cube 3D SurfaceReliefs (32x32 seamless, 0 warnings!) ----

def _make_grid(w, h, fill="#"):
    return [[fill] * w for _ in range(h)]


def _rect(g, x0, y0, x1, y1, ch="."):
    h, w = len(g), len(g[0])
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            g[y][x] = ch


def _hline(g, y, x0=0, x1=None, ch="."):
    if x1 is None:
        x1 = len(g[0])
    _rect(g, x0, y, x1, y + 1, ch)


def _vline(g, x, y0=0, y1=None, ch="."):
    if y1 is None:
        y1 = len(g)
    _rect(g, x, y0, x + 1, y1, ch)


def _finish(g, wear=0.16, border=0):
    d = {"picture": ["".join(r) for r in g], "wear": wear}
    if border > 0:
        d["border"] = border
    return d


def build_reliefs():
    r = {}
    # Load Asset Studio synth-relief generated seamless 32x32 reliefs (#13189)
    if SYNTH_PATH.exists():
        r.update(json.loads(SYNTH_PATH.read_text()))

    # 1. STARTAN3 techbase armor plates (32x32 seamless, ~18% cut, staggered weld seams + bolt dimples + vents)
    g = _make_grid(32, 32)
    _hline(g, 0)
    _hline(g, 15)
    _hline(g, 16)
    _vline(g, 0, 0, 16)
    _vline(g, 16, 0, 16)
    _vline(g, 8, 16, 32)
    _vline(g, 24, 16, 32)
    # Recessed horizontal reinforcement grooves & bolt pockets inside plates
    for bx in (0, 16):
        _rect(g, bx + 3, 3, bx + 4, 4)
        _rect(g, bx + 13, 3, bx + 14, 4)
        _rect(g, bx + 3, 12, bx + 4, 13)
        _rect(g, bx + 13, 12, bx + 14, 13)
        _hline(g, 7, bx + 4, bx + 12)
        _hline(g, 9, bx + 4, bx + 12)
    for bx in (8, 24):
        for off in (3, 13):
            x = (bx + off) % 32
            g[19][x] = "."
            g[28][x] = "."
        for u in range(4, 12):
            g[23][(bx + u) % 32] = "."
            g[25][(bx + u) % 32] = "."
    r["startan_rib"] = _finish(g, wear=0.18)

    # 2. COMPBLUE UAC mainframe rack (32x32 seamless, ~25% cut, server blades + CRT frames + bus tracks)
    g = _make_grid(32, 32)
    _vline(g, 0)
    _vline(g, 16)
    for y in (0, 8, 16, 24):
        _hline(g, y)
    for bx in (0, 16):
        # Upper server louver slots
        _hline(g, 3, bx + 3, bx + 13)
        _hline(g, 5, bx + 3, bx + 13)
        # Mid CRT screen recessed border (open bevels, not full 1-box ring on border)
        _rect(g, bx + 3, 10, bx + 13, 14)
        _rect(g, bx + 5, 11, bx + 11, 13, "#")
        # Lower indicator LEDs + tape drive slots
        for dx in (3, 6, 9, 12):
            _rect(g, bx + dx, 19, bx + dx + 2, 21)
        _hline(g, 27, bx + 3, bx + 13)
        _hline(g, 29, bx + 3, bx + 13)
    r["comp_grid"] = _finish(g, wear=0.10)

    # 3. Structural steel girder plating (32x32 seamless, ~18% cut, bolted flange seams + recessed channels)
    g = _make_grid(32, 32)
    _hline(g, 0)
    _hline(g, 16)
    _vline(g, 0)
    _vline(g, 16)
    for by in (0, 16):
        for bx in (0, 16):
            _rect(g, bx + 4, by + 4, bx + 12, by + 5)
            _rect(g, bx + 4, by + 12, bx + 12, by + 13)
            g[by + 3][bx + 3] = "."
            g[by + 3][bx + 13] = "."
            g[by + 13][bx + 3] = "."
            g[by + 13][bx + 13] = "."
    r["girder"] = _finish(g, wear=0.14)

    # 4. Armored blast door bulkhead (32x32 seamless, ~22% cut, interlocking heavy ribs + hydraulic lock slots)
    g = _make_grid(32, 32)
    for y in (0, 15, 16, 31):
        _hline(g, y)
    _vline(g, 0)
    _vline(g, 15)
    _vline(g, 16)
    for by in (0, 16):
        for bx in (0, 16):
            _hline(g, by + 4, bx + 3, bx + 13)
            _hline(g, by + 11, bx + 3, bx + 13)
            _rect(g, bx + 6, by + 6, bx + 10, by + 10)
            _rect(g, bx + 7, by + 7, bx + 9, by + 9, "#")
    r["bulkhead"] = _finish(g, wear=0.18)

    # 5. Classic Doom FLOOR4_8 interlocking octagonal/hex steel deck plates (32x32 seamless, ~21% cut)
    g = _make_grid(32, 32)
    for by in (0, 16):
        for bx in (0, 16):
            # Octagonal/hexagonal beveled deck plate seams
            _hline(g, by + 0, bx + 4, bx + 12)
            _hline(g, by + 15, bx + 4, bx + 12)
            _vline(g, bx + 0, by + 4, by + 12)
            _vline(g, bx + 15, by + 4, by + 12)
            for k in range(4):
                g[by + k][bx + 3 - k] = "."
                g[by + k][bx + 12 + k] = "."
                g[by + 15 - k][bx + 3 - k] = "."
                g[by + 15 - k][bx + 12 + k] = "."
            # Recessed deck drain / bolt dimples
            g[by + 7][bx + 7] = "."
            g[by + 8][bx + 8] = "."
            g[by + 7][bx + 8] = "."
            g[by + 8][bx + 7] = "."
    r["hex_slab"] = _finish(g, wear=0.12)

    # 6. Woven cobalt carpet tiles (32x32 seamless, ~13% cut)
    g = _make_grid(32, 32)
    for k in (0, 16):
        _hline(g, k)
        _vline(g, k)
    for by in (0, 16):
        for bx in (0, 16):
            for d in (4, 8, 12):
                g[by + d][bx + d] = "."
                g[by + d][bx + 16 - d] = "."
    r["carpet_tile"] = _finish(g, wear=0.04)

    # 7. Ribbed industrial ceiling panels (32x32 seamless, ~20% cut)
    g = _make_grid(32, 32)
    for y in (0, 8, 16, 24):
        _hline(g, y)
    for x in (0, 16):
        _vline(g, x)
    for by in (0, 8, 16, 24):
        for bx in (0, 16):
            _hline(g, by + 4, bx + 3, bx + 13)
    r["ceil_rib"] = _finish(g, wear=0.10)

    # 8. Diamond-plate anti-slip stair tread (16x16 seamless, ~25% cut — replaces overly porous 87.5% tread!)
    g = _make_grid(16, 16)
    for y in (0, 8):
        _hline(g, y)
    for by in (0, 8):
        for bx in (0, 8):
            _rect(g, bx + 2, by + 3, bx + 6, by + 4)
            _rect(g, bx + 4, by + 5, bx + 8, by + 6)
    r["tread"] = _finish(g, wear=0.06)

    return r


def surf(tex, size=2.0, relief=None, **kw):
    tones = {k[2:]: v for k, v in kw.items() if k.startswith("t_")}
    d = {"texture": f"e1_rel_{tex}", "size": [size, size], **{k: v for k, v in kw.items() if not k.startswith("t_")}, "tones": tones}
    if relief:
        d["relief"] = relief
    return d


def painted_surf(tex, relief, roughness, worn_to, metalness=0.0, size=2.0):
    plain = surf(tex, size=size, relief=relief, roughness=roughness, metalness=metalness, t_cube=0.06, t_patch=0.05, t_stretch=0.08)
    worn = surf(tex, size=size, relief=relief, color="#fffff2", roughness=max(0.2, round(roughness - 0.12, 2)), metalness=metalness,
                t_cube=0.15, t_patch=0.07, t_stretch=0.08, t_dark="#b8a088", t_light="#fffff4", t_odd=worn_to, t_odd_share=0.22, t_odd_clump=0)
    return plain, worn


def build_surfaces():
    s = {}
    for name, tex, rel, rough, worn_to, met, sz in (
        ("e1_startan", "startan", "startan_rib", 0.58, "#7c786e", 0.10, 2.0),
        ("e1_browngrn", "browngrn", "startan_rib", 0.64, "#6a6c62", 0.08, 2.0),
        ("e1_brown1", "brown1", "industrial_planks", 0.66, "#746458", 0.08, 2.0),
        ("e1_compblue", "compblue", "comp_grid", 0.46, "#6a7ca4", 0.20, 2.0),
        ("e1_sladwall", "sladwall", "startan_rib", 0.60, "#627262", 0.10, 2.0),
        ("e1_brown144", "brown144", "bunker_ashlar", 0.78, "#706e64", 0.02, 2.0),
        ("e1_steel", "steel", "girder", 0.46, "#8c929e", 0.26, 2.0),
        ("e1_dark_steel", "dark_steel", "girder", 0.52, "#545a66", 0.20, 2.0),
        ("e1_door", "door", "bulkhead", 0.44, "#8890a0", 0.30, 2.0),
        ("e1_floor_hex", "floor_hex", "hex_slab", 0.52, "#848892", 0.14, 2.0),
        ("e1_blue_carpet", "blue_carpet", "carpet_tile", 0.86, "#3a56a8", 0.0, 2.0),
        ("e1_floor_brown", "floor_brown", "floor_chisel", 0.62, "#7c6a58", 0.06, 2.5),
        ("e1_floor_yard", "floor_yard", "yard_stone", 0.86, "#5c6850", 0.0, 3.0),
        ("e1_ceil", "ceil_dark", "ceil_rib", 0.60, "#585c66", 0.12, 2.0),
        ("e1_step", "step_trim", "tread", 0.48, "#908a7e", 0.20, 1.5),
    ):
        plain, worn = painted_surf(tex, rel, rough, worn_to, met, size=sz)
        plain["worn"] = f"{name}_worn"
        s[name] = plain
        s[f"{name}_worn"] = worn

    s["e1_black"] = surf("dark_steel", size=2.0, color="#26282e", roughness=0.92, t_cube=0.10, t_patch=0.05, t_stretch=0.06)
    s["e1_copper"] = surf("steel", size=2.0, color="#eb9e64", roughness=0.34, metalness=0.74, t_cube=0.12, t_patch=0.06, t_stretch=0.10)
    s["e1_hazard"] = surf("hazard", size=2.0, relief="tread", roughness=0.56, t_cube=0.08, t_patch=0.04, t_stretch=0.10)
    s["e1_nukage"] = surf("nukage", size=2.0, roughness=0.20, glow_strength=2.2, glow_picture=True, t_cube=0.10, t_patch=0.06, t_stretch=0.10, t_grime_amount=0, t_flicker=0.28, t_flicker_speed=1.3)
    s["e1_screen"] = surf("screen", size=1.5, roughness=0.22, glow_strength=2.2, glow_picture=True, t_cube=0, t_patch=0, t_stretch=0, t_grain=0, t_grime_amount=0)
    s["e1_tlite"] = surf("lamp", size=1.0, roughness=0.35, color="#fff2d4", glow="#ffe8b8", glow_strength=2.4, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.04, t_grime_amount=0)
    s["e1_lite_cool"] = surf("light_strip", size=1.0, roughness=0.30, color="#d6f0ff", glow="#a8e2ff", glow_strength=2.5, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.04, t_grime_amount=0)
    s["e1_sky_lamp"] = surf("sky_panel", size=4.0, roughness=0.45, color="#b8cadc", glow="#9cb4cc", glow_strength=1.9, glow_picture=True, t_cube=0.04, t_patch=0.04, t_stretch=0.04, t_grime_amount=0)
    s["e1_red_glow"] = surf("lamp", size=1.0, roughness=0.35, color="#ff3a22", glow="#ff2c14", glow_strength=2.8, t_cube=0.06, t_patch=0, t_stretch=0, t_grime_amount=0)
    s["e1_amber_glow"] = surf("lamp", size=1.0, roughness=0.35, color="#ffaa2c", glow="#ffa020", glow_strength=2.2, t_cube=0.06, t_patch=0, t_stretch=0, t_grime_amount=0)
    s["e1_green_glow"] = surf("lamp", size=1.0, roughness=0.35, color="#52ff5a", glow="#40ff48", glow_strength=1.8, t_cube=0.06, t_patch=0, t_stretch=0, t_grime_amount=0)
    s["e1_white"] = surf("lamp", size=2.0, color="#e0e2dc", roughness=0.58, t_cube=0.06, t_patch=0.04, t_stretch=0.08)
    return s


# ---- High-Detail 6.25 cm E1M1 Micro-Voxel Kit (resolution = 16: Proud <= 5, Cut <= 11 solid / 3 thin, floor/ceil 16x16) ----

def build_kit():
    pieces = {}

    def piece(name, wide, high):
        pieces[name] = Piece(wide, high)
        return pieces[name]

    # ---- Stepped Beveled Bands & Structural Ribs (6.25 cm cubes!) ----
    kerb = piece("e1_kerb", 1, 4)
    kerb.put(0, 0, 0, 1, 4, 1, "trim").put(0, 0, 0, 1, 2, 2, "trim").put(0, 0, 0, 1, 1, 3, "frame")

    belt = piece("e1_belt", 16, 5)
    belt.put(0, 0, 0, 16, 5, 1, "trim").put(0, 1, 0, 16, 3, 2, "frame")
    belt.put(0, 2, 1, 16, 1, 1, "trim")  # recessed dark-steel mid groove
    for u in (2, 7, 13):
        belt.put(u, 1, 2, 2, 3, 1, "frame")  # bolted girder cleats

    cornice = piece("e1_cornice", 1, 5)
    cornice.put(0, 0, 0, 1, 2, 1, "trim").put(0, 2, 0, 1, 3, 2, "frame").put(0, 4, 0, 1, 1, 3, "trim")

    strut = piece("e1_strut", 6, 24)
    strut.put(1, 0, 0, 4, 24, 2, "frame")
    strut.put(2, 3, 1, 2, 18, 1, "trim")  # recessed I-beam center web
    strut.put(0, 0, 0, 6, 4, 3, "trim").put(0, 20, 0, 6, 4, 3, "trim")  # bolted base & cap shoes
    strut.put(1, 10, 0, 4, 4, 3, "trim")  # central bolted clamp
    strut.grows(rows=(6, 18))

    corner_post = piece("e1_corner_post", 2, 12)
    corner_post.put(0, 0, 0, 2, 12, 2, "frame").put(0, 0, 0, 2, 2, 3, "trim").put(0, 10, 0, 2, 2, 3, "trim")
    corner_post.grows(rows=(3, 8))

    corner_iron = piece("e1_corner_iron", 2, 20)
    corner_iron.put(0, 2, 0, 2, 16, 1, "trim").put(0, 5, 1, 2, 2, 1, "frame").put(0, 13, 1, 2, 2, 1, "frame")
    corner_iron.grows(rows=(7, 12))

    # ---- High-Detail 16x16 Wall Panels ----
    plate = piece("e1_plate", 16, 16)
    plate.put(0, 0, -1, 16, 16, 1, "main")
    plate.rim(1, 1, -1, 14, 14, 1, 1, "trim")
    plate.put(2, 2, 0, 12, 12, 1, "main")
    for u, v in ((3, 3), (12, 3), (3, 12), (12, 12)):
        plate.set(u, v, 0, "trim")
    plate.grows(columns=(5, 10), rows=(5, 10))

    plate_split = piece("e1_plate_split", 16, 16)
    plate_split.put(0, 0, -1, 16, 16, 1, "main")
    plate_split.put(1, 1, 0, 6, 14, 1, "main").put(9, 1, 0, 6, 14, 1, "main")
    plate_split.put(7, 0, -1, 2, 16, 1, "trim")  # central conduit groove
    plate_split.put(7, 6, 0, 2, 4, 1, "frame")  # mid bridge strap
    plate_split.grows(columns=(3, 12), rows=(4, 11))

    plate_ribbed = piece("e1_plate_ribbed", 16, 16)
    plate_ribbed.put(0, 0, -1, 16, 16, 1, "main")
    for v in (1, 5, 9, 13):
        plate_ribbed.put(1, v, 0, 14, 3, 1, "main")
        plate_ribbed.put(0, v + 3 if v + 3 < 16 else 0, -1, 16, 1, 1, "trim")
    plate_ribbed.grows(columns=(4, 11), rows=(5, 11))

    comp_panel = piece("e1_comp_panel", 16, 16)
    comp_panel.put(0, 0, -1, 16, 16, 1, "e1_compblue")
    comp_panel.rim(0, 0, 0, 16, 16, 1, 1, "frame")
    comp_panel.put(2, 9, 0, 12, 5, 1, "e1_compblue").put(2, 2, 0, 12, 5, 1, "e1_compblue")
    comp_panel.put(3, 7, -1, 10, 2, 1, "e1_black")
    comp_panel.put(3, 7, 0, 2, 1, 1, "e1_green_glow").put(6, 7, 0, 2, 1, 1, "e1_amber_glow").put(11, 7, 0, 2, 1, 1, "e1_red_glow")
    comp_panel.grows(columns=(4, 11), rows=(3, 12))

    # ---- Deep Sculpted 6.25 cm E1M1 Architectural Wall Inserts ----

    # 1. Deeply recessed glowing UAC computer terminal alcove with sloped keyboard deck!
    comp = piece("e1_comp_bank", 18, 14)
    comp.sink(1, 1, 16, 12, 4, "e1_black", "trim")
    comp.rim(0, 0, 0, 18, 14, 2, 1, "frame")
    comp.put(2, 5, -3, 14, 7, 1, "e1_screen")  # recessed VGA CRT display
    comp.put(1, 1, -3, 16, 3, 4, "trim")       # recessed -> proud console desk
    comp.put(2, 2, 0, 14, 2, 2, "frame")       # beveled control keyboard deck
    comp.put(3, 3, 1, 3, 1, 1, "e1_green_glow").put(7, 3, 1, 3, 1, 1, "e1_amber_glow").put(12, 3, 1, 2, 1, 1, "e1_red_glow")
    comp.shines(9, 8, "#72ffaa", 2.0, 4.8)

    # 2. Iconic vertical LITE3 fluorescent column with louvered steel grille!
    lite = piece("e1_lite_col", 6, 24)
    lite.put(0, 0, 0, 6, 24, 1, "trim")
    lite.put(0, 0, 0, 6, 2, 2, "frame").put(0, 22, 0, 6, 2, 2, "frame")
    lite.put(1, 2, 0, 4, 20, 2, "e1_lite_cool")
    for v in (6, 12, 18):
        lite.put(0, v, 1, 6, 1, 2, "trim")  # horizontal louver straps across glowing tube
    lite.grows(rows=(8, 16))
    lite.shines(3, 12, "#c4ebff", 2.2, 5.0)

    # 3. Deep 5-cube recessed slatted Phobos air return duct!
    vent = piece("e1_vent", 16, 12)
    vent.sink(1, 1, 14, 10, 5, "e1_black", "trim")
    vent.rim(0, 0, 0, 16, 12, 2, 1, "frame")
    for v in (2, 5, 8):
        vent.put(1, v, -2, 14, 1, 2, "trim")
        vent.put(1, v + 1, -1, 14, 1, 1, "frame")  # angled louver lip

    # 4. Deep 5-cube industrial triple-pipe coolant chase with bolted clamps & pressure gauge!
    pipes = piece("e1_pipes", 16, 18)
    pipes.sink(1, 0, 14, 18, 5, "e1_black", "trim")
    pipes.rim(0, 0, 0, 16, 18, 2, 1, "frame")
    pipes.put(2, 0, -4, 3, 18, 3, "e1_copper")
    pipes.put(7, 0, -4, 3, 18, 3, "e1_steel")
    pipes.put(12, 0, -3, 2, 18, 2, "e1_dark_steel")
    for v in (4, 12):
        pipes.put(1, v, -2, 14, 2, 3, "trim")  # heavy bolted pipe clamp bars
    pipes.put(7, 8, -1, 3, 3, 2, "frame").put(8, 9, 0, 1, 1, 1, "e1_amber_glow")  # glowing pressure dial

    # 5. Deep 5-cube NUKE24 radioactive drainage sluice!
    drain = piece("e1_nukage_drain", 16, 10)
    drain.sink(1, 1, 14, 8, 5, "e1_black", "trim")
    drain.rim(0, 0, 0, 16, 10, 2, 1, "frame")
    drain.put(2, 1, -4, 12, 4, 3, "e1_nukage")  # bubbling radioactive spillway
    for u in (3, 6, 9, 12):
        drain.put(u, 1, -1, 1, 8, 2, "trim")  # heavy iron grate bars
    drain.shines(8, 3, "#58ff70", 2.0, 4.2)

    # 6. Thick splayed armored courtyard bunker observation embrasure!
    slit = piece("e1_bunker_slit", 24, 12)
    slit.sink(2, 2, 20, 8, 5, "e1_black", "trim")
    slit.rim(0, 0, 0, 24, 12, 2, 2, "frame")
    slit.put(2, 2, -2, 20, 2, 2, "trim").put(2, 8, -2, 20, 2, 2, "trim")  # splayed armored top/bottom cheeks
    slit.put(11, 2, -3, 2, 8, 3, "frame")  # central armored mullion

    # 7. Thin-wall UAC breaker junction box (cuts only -2 -> works even on thin interior partition walls!)
    jbox = piece("e1_junction_box", 10, 10)
    jbox.sink(1, 1, 8, 8, 2, "e1_black", "trim")
    jbox.rim(0, 0, 0, 10, 10, 2, 1, "frame")
    jbox.put(2, 2, -1, 6, 6, 2, "trim")
    jbox.put(2, 2, 1, 6, 1, 1, "e1_hazard")
    jbox.put(3, 6, 1, 1, 1, 1, "e1_green_glow").put(6, 6, 1, 1, 1, 1, "e1_amber_glow")

    # 8. Classic sculpted red EXIT sign fallback piece
    ex = piece("e1_exit_sign", 16, 8)
    ex.put(0, 0, 0, 16, 8, 1, "e1_dark_steel").rim(0, 0, 0, 16, 8, 2, 1, "trim")
    ex.put(2, 2, 1, 12, 4, 1, "e1_black").put(3, 3, 1, 10, 2, 1, "e1_red_glow")
    ex.shines(8, 4, "#ff4028", 2.6, 4.5, mode="pulse", speed=1.4, min_intensity=0.75)

    # ---- Doorways (16x16 lift motion -> 2-cube-thick door leaf with Proud=1 & FULL 3.125 cm bulkhead relief!) ----
    dframe = piece("e1_door_frame", 16, 16)
    dframe.put(0, 12, 0, 16, 4, 2, "frame")
    dframe.put(0, 12, 1, 16, 2, 2, "e1_hazard")
    dframe.grows(columns=(2, 13), rows=(0, 11))

    lip = piece("e1_lip", 1, 4)
    lip.put(0, 0, 0, 1, 4, 1, "trim").put(0, 0, 1, 1, 2, 1, "frame")

    # 2-cube-thick door leaf (from -1 to 1 -> Proud=1, thickness=2 -> zero svc_mesh::relief warnings!)
    dleaf = piece("e1_door_leaf", 16, 16)
    dleaf.put(0, 0, -1, 16, 16, 2, "main")
    dleaf.put(0, 0, -1, 16, 2, 2, "frame").put(0, 14, -1, 16, 2, 2, "frame")
    dleaf.put(0, 6, -1, 16, 3, 2, "e1_hazard")
    dleaf.grows(columns=(3, 12), rows=(10, 12))

    doorway = {"frame": "e1_door_frame", "lip": "e1_lip", "leaf": "e1_door_leaf"}

    # ---- 16x16 Floors & Stepped Recessed Ceiling Light Bays ----
    def floor_slab(name, stuff="main"):
        p = piece(name, CELL, CELL)
        p.put(0, 0, -1, CELL, CELL, 1, stuff)
        return p

    floor_slab("e1_floor_hex", "e1_floor_hex")
    floor_slab("e1_floor_carpet", "e1_blue_carpet")
    floor_slab("e1_floor_brown", "e1_floor_brown")
    floor_slab("e1_floor_yard", "e1_floor_yard")
    floor_slab("e1_floor_nukage", "e1_nukage")

    ceil_plate = piece("e1_ceil_plate", CELL, CELL)
    ceil_plate.put(0, 0, -1, CELL, CELL, 1, "e1_ceil")

    DOWN = {"kind": "spot", "angle": 155, "softness": 0.85, "shadows": True}

    def tlite_bay(name, lamp_surf):
        p = piece(name, CELL, CELL)
        p.put(0, 0, -1, CELL, CELL, 1, "e1_ceil")
        p.sink(2, 2, 12, 12, 2, "e1_white", "frame")
        p.put(3, 3, -3, 10, 10, 1, lamp_surf)
        return p

    tlite_bay("e1_tlite_bay", "e1_tlite")
    tlite_bay("e1_tlite_lamp", "e1_tlite").shines(8, 8, "#ffe2b0", 14, 11, out=1.2, **DOWN, shadow_size=512)
    tlite_bay("e1_tlite_cool", "e1_lite_cool").shines(8, 8, "#c8ecff", 13, 10, out=1.2, **DOWN, shadow_size=512)

    yard_sky = piece("e1_yard_sky", CELL, CELL)
    yard_sky.put(0, 0, -1, CELL, CELL, 1, "e1_sky_lamp")
    yard_sky_lit = piece("e1_yard_sky_lit", CELL, CELL)
    yard_sky_lit.put(0, 0, -1, CELL, CELL, 1, "e1_sky_lamp")
    yard_sky_lit.shines(8, 8, "#c6d8ec", 18, 16, out=1.5, **DOWN, shadow_size=1024)

    # ---- E1M1 Zone Styles (16-cube/m scale -> bands at 20 / -5, panel_width 16) ----
    base_bands = [{"id": "kerb", "piece": "e1_kerb"}, {"id": "belt", "piece": "e1_belt", "at": 20}, {"id": "cornice", "piece": "e1_cornice", "at": -5}]
    base_panels = [
        {"piece": "e1_plate", "weight": 4},
        {"piece": "e1_plate_split", "weight": 3},
        {"piece": "e1_plate_ribbed", "weight": 2},
    ]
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
            "panels": base_panels, "panel_width": 16,
            "inserts": [
                {"piece": "e1_comp_bank", "every": 6, "over": "belt"},
                {"piece": "e1_lite_col", "every": 5, "over": "belt"},
                {"piece": "e1_vent", "every": 5, "under": "belt"},
                {"piece": "e1_pipes", "every": 7, "over": "belt"},
                {"piece": "e1_junction_box", "every": 6, "under": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["h"], "tiles": {"h": [{"piece": "e1_floor_hex"}]}},
            "ceiling": ceil_warm,
        },
        "blue_carpet": {
            "materials": {"second": "e1_startan", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 3.0, "rib": "e1_strut", "post": "e1_corner_post", "edge": "e1_corner_iron",
            "panels": base_panels, "panel_width": 16,
            "inserts": [
                {"piece": "e1_comp_bank", "every": 5, "over": "belt"},
                {"piece": "e1_lite_col", "every": 5, "over": "belt"},
                {"piece": "e1_vent", "every": 6, "under": "belt"},
                {"piece": "e1_junction_box", "every": 7, "under": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["c"], "tiles": {"c": [{"piece": "e1_floor_carpet"}]}},
            "ceiling": ceil_warm,
        },
        "computer_room": {
            "materials": {"second": "e1_compblue", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 2.5, "rib": "e1_strut", "post": "e1_corner_post", "edge": "e1_corner_iron",
            "panels": [{"piece": "e1_comp_panel", "weight": 5}, {"piece": "e1_plate_split", "weight": 2}], "panel_width": 16,
            "inserts": [
                {"piece": "e1_comp_bank", "every": 4, "over": "belt"},
                {"piece": "e1_lite_col", "every": 5, "over": "belt"},
                {"piece": "e1_vent", "every": 6, "under": "belt"},
                {"piece": "e1_junction_box", "every": 6, "under": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["h"], "tiles": {"h": [{"piece": "e1_floor_hex"}]}},
            "ceiling": ceil_cool,
        },
        "nukage_refinery": {
            "materials": {"second": "e1_browngrn", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 3.0, "rib": "e1_strut", "post": "e1_corner_post", "edge": "e1_corner_iron",
            "panels": base_panels, "panel_width": 16,
            "inserts": [
                {"piece": "e1_nukage_drain", "every": 4, "under": "belt"},
                {"piece": "e1_pipes", "every": 5, "over": "belt"},
                {"piece": "e1_vent", "every": 5, "over": "belt"},
                {"piece": "e1_junction_box", "every": 7, "under": "belt"},
            ],
            "doorway": doorway,
            "floor": {"rows": ["b"], "tiles": {"b": [{"piece": "e1_floor_brown"}]}},
            "ceiling": ceil_warm,
        },
        "nukage_pit": {
            "materials": {"second": "e1_sladwall", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -5}],
            "bay": 3.0, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 16,
            "inserts": [{"piece": "e1_nukage_drain", "every": 4}, {"piece": "e1_pipes", "every": 5}],
            "doorway": doorway,
            "floor": {"rows": ["n"], "tiles": {"n": [{"piece": "e1_floor_nukage"}]}},
            "ceiling": ceil_warm,
        },
        "courtyard_nukage": {
            "materials": {"second": "e1_brown144", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -5}],
            "bay": 4.0, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 16,
            "inserts": [{"piece": "e1_bunker_slit", "every": 5}],
            "doorway": doorway,
            "floor": {"rows": ["n"], "tiles": {"n": [{"piece": "e1_floor_nukage"}]}},
            "ceiling": ceil_yard,
        },
        "courtyard": {
            "materials": {"second": "e1_brown144", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -5}],
            "bay": 4.0, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 16,
            "inserts": [{"piece": "e1_bunker_slit", "every": 5}],
            "doorway": doorway,
            "floor": {"rows": ["y"], "tiles": {"y": [{"piece": "e1_floor_yard"}]}},
            "ceiling": ceil_yard,
        },
        "exit_room": {
            "materials": {"second": "e1_dark_steel", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": base_bands,
            "bay": 2.5, "rib": "e1_strut",
            "panels": base_panels, "panel_width": 16,
            "inserts": [{"piece": "e1_exit_sign", "every": 3, "over": "belt"}, {"piece": "e1_comp_bank", "every": 5, "over": "belt"}],
            "doorway": doorway,
            "floor": {"rows": ["h"], "tiles": {"h": [{"piece": "e1_floor_hex"}]}},
            "ceiling": ceil_warm,
        },
        "pillar": {
            "materials": {"second": "e1_steel", "trim": "e1_dark_steel", "frame": "e1_steel"},
            "bands": [{"id": "kerb", "piece": "e1_kerb"}, {"id": "cornice", "piece": "e1_cornice", "at": -5}],
            "panels": base_panels, "panel_width": 16,
            "inserts": [{"piece": "e1_lite_col", "every": 2}],
        },
    }

    kit = {
        "type": "voxel_kit",
        "id": "e1m1_relief",
        "name": "E1M1 Hangar 6.25 cm Micro-Voxel Relief Kit",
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
    reliefs = build_reliefs()
    surfaces = build_surfaces()
    kit = build_kit()
    surface_set = {"type": "surface_set", "id": "e1m1_surfaces", "reliefs": reliefs, "surfaces": surfaces}
    tex_names = sorted({v["texture"] for v in surfaces.values()})
    assets = [
        {"type": "asset", "id": name, "media": "image", "file": f"textures/relief/{name.removeprefix('e1_rel_')}.png", "sampling": "nearest"}
        for name in tex_names
    ]
    KIT_OUT.write_text(json.dumps([kit, surface_set, *assets], indent=2) + "\n")
    print(f"Wrote {len(assets)} textures + {len(surfaces)} surfaces + {len(reliefs)} reliefs + {len(kit['pieces'])} pieces + {len(kit['styles'])} styles -> {KIT_OUT.relative_to(ROOT)} ({KIT_OUT.stat().st_size // 1024} KiB)")


if __name__ == "__main__":
    main()
