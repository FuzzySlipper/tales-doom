#!/usr/bin/env python3
"""
Tales of Rust — 6 Custom Space-Marine Held Weapons (sand3d 1.7.0)
=================================================================
Canonical held weapon frame (matches rusty-tales figure.sockets):
  - Origin (0, 0, 0) = right-hand palm grip center
  - Blender Z-up: -Y = forward muzzle/tip, +Z = top sight/rail, +X = right
  - glTF Y-up:    +Z = forward muzzle/tip, +Y = top sight/rail, +X = right

Exports raw zone-colored GLBs to --out-dir (default local/weapon-exp/) ready for
tools/parabot-paint/nb3_paint_weapon.py (clay -> Nano Banana 3 -> 256px NEAREST GLB).

Run via:
  PYTHONPATH=/home/agent/.local/lib/sand3d-py313 \
    /usr/local/bin/blender --background --python-use-system-env \
    --python modules/tales-rust/source/weapons/build_tales_rust_weapons.py -- \
    --out-dir local/weapon-exp
"""

import argparse
import os
import sys
import bpy
import sand3d as s3d


ZONE_LOOKS = {
    # Crisp neutral matte clay colors so NB3 sees exact zone boundaries
    "weapon_body":     (0.32, 0.36, 0.30, 1.0, 0.72, 0.18, None),      # olive-slate gun body
    "weapon_metal":    (0.22, 0.25, 0.29, 1.0, 0.60, 0.38, None),      # dark gunmetal barrel/receiver
    "weapon_grip":     (0.14, 0.14, 0.15, 1.0, 0.85, 0.08, None),      # rubberized dark grip/stock
    "weapon_accent":   (0.55, 0.42, 0.20, 1.0, 0.68, 0.25, None),      # hazard brass/ochre trim
    "weapon_emissive": (1.00, 0.58, 0.12, 1.0, 0.25, 0.05, (1.0, 0.58, 0.12)),  # glowing amber optics/edge
}


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", default="local/weapon-exp")
    return p.parse_args(argv)


def _srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def make_zone_materials():
    mats = {}
    for zname, (r, g, b, a, rough, metal, em) in ZONE_LOOKS.items():
        mat = bpy.data.materials.new(name=zname)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (_srgb_to_lin(r), _srgb_to_lin(g), _srgb_to_lin(b), a)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if em is not None:
            bsdf.inputs["Emission Color"].default_value = (_srgb_to_lin(em[0]), _srgb_to_lin(em[1]), _srgb_to_lin(em[2]), 1.0)
            bsdf.inputs["Emission Strength"].default_value = 1.6
        mats[zname] = mat
    return mats


def tag(obj, zone_name, mats):
    if isinstance(obj, s3d.Handle):
        obj = obj.root
    if isinstance(obj, (list, tuple)):
        for x in obj:
            tag(x, zone_name, mats)
        return obj
    if isinstance(obj, bpy.types.Object) and obj.type == "MESH":
        obj.data.materials.clear()
        obj.data.materials.append(mats[zone_name])
        obj["weapon_zone"] = zone_name
    return obj


def reset():
    s3d.empty_scene()
    s3d.units("m")
    s3d.facets(12)
    return make_zone_materials()


def export_weapon(name, parts, out_dir):
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    flat = []
    for p in parts:
        if isinstance(p, s3d.Handle):
            p = p.root
        if isinstance(p, (list, tuple)):
            flat.extend(p)
        else:
            flat.append(p)
    for o in flat:
        if isinstance(o, bpy.types.Object) and o.type == "MESH":
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
    os.makedirs(out_dir, exist_ok=True)
    out_glb = os.path.join(out_dir, f"{name}_raw.glb")
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(out_glb),
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
    )
    print(f"[weapon] Exported {name} -> {out_glb} ({os.path.getsize(out_glb):,} bytes)")


# ---------------------------------------------------------------------------
# 1. Mars M880 Combat Pump Scattergun (0.84 m, grip at origin)
# ---------------------------------------------------------------------------
def build_shotgun(out_dir):
    mats = reset()
    parts = []

    # Angled ergonomic pistol grip centered at origin (0, 0, 0)
    grip = s3d.loft(
        "sg_grip",
        s3d.station(-0.072, 0.036, 0.056, y=0.018, n=2.4),
        s3d.station(0.000,  0.038, 0.058, y=0.000, n=2.4),
        s3d.station(0.058,  0.042, 0.062, y=-0.014, n=2.4),
    )
    parts.append(tag(grip, "weapon_grip", mats))

    # Heavy chamfered receiver body (y = +0.04 -> -0.22)
    recv = s3d.loft(
        "sg_receiver",
        s3d.station(0.045,  0.058, 0.088, y=-0.085, n=2.8),
        s3d.station(0.088,  0.064, 0.095, y=-0.085, n=2.8),
        s3d.station(0.125,  0.052, 0.082, y=-0.085, n=2.6),
    )
    # Build receiver along Y by lofting Z then rotating rx=90
    bpy.data.objects.remove(recv, do_unlink=True)
    parts.pop()
    parts.append(tag(grip, "weapon_grip", mats))

    recv = s3d.loft(
        "sg_receiver",
        s3d.station(-0.055, 0.058, 0.084, n=2.8),
        s3d.station(0.025,  0.066, 0.098, n=2.8),
        s3d.station(0.210,  0.064, 0.094, n=2.8),
        s3d.station(0.245,  0.054, 0.078, n=2.6),
    )
    s3d.at(recv, y=-0.010, z=0.085, rx=90)
    parts.append(tag(recv, "weapon_body", mats))

    # Top picatinny tactical sight rail & glowing amber ghost-ring rear sight
    rail = s3d.chamfer(s3d.box("sg_rail", 0.030, 0.24, 0.018), 0.004)
    s3d.at(rail, y=-0.12, z=0.128)
    parts.append(tag(rail, "weapon_metal", mats))

    sight_rear = s3d.tube("sg_sight_rear", 0.030, 0.018, 0.022)
    s3d.at(sight_rear, y=0.005, z=0.152, rx=90)
    parts.append(tag(sight_rear, "weapon_metal", mats))

    sight_glow = s3d.chamfer(s3d.box("sg_sight_glow", 0.014, 0.016, 0.014), 0.002)
    s3d.at(sight_glow, y=-0.565, z=0.132)
    parts.append(tag(sight_glow, "weapon_emissive", mats))

    # Heavy upper main barrel + perforated heat-shield barrel shroud
    barrel = s3d.cylinder("sg_barrel", 0.038, 0.42)
    s3d.at(barrel, y=-0.21, z=0.104, rx=90)
    parts.append(tag(barrel, "weapon_metal", mats))

    shroud = s3d.loft(
        "sg_shroud",
        s3d.station(0.00, 0.054, 0.048, n=2.6),
        s3d.station(0.32, 0.052, 0.046, n=2.6),
    )
    s3d.at(shroud, y=-0.23, z=0.106, rx=90)
    parts.append(tag(shroud, "weapon_body", mats))

    # Heavy choked muzzle brake
    muzzle = s3d.cylinder("sg_muzzle", 0.046, 0.055)
    s3d.at(muzzle, y=-0.59, z=0.104, rx=90)
    parts.append(tag(muzzle, "weapon_metal", mats))

    # Under-barrel tubular shell magazine + front barrel clamp
    mag_tube = s3d.cylinder("sg_mag_tube", 0.034, 0.37)
    s3d.at(mag_tube, y=-0.21, z=0.064, rx=90)
    parts.append(tag(mag_tube, "weapon_metal", mats))

    clamp = s3d.chamfer(s3d.box("sg_clamp", 0.048, 0.032, 0.072), 0.006)
    s3d.at(clamp, y=-0.54, z=0.048)
    parts.append(tag(clamp, "weapon_accent", mats))

    # Chunky ribbed pump-action forend grip
    pump = s3d.loft(
        "sg_pump",
        s3d.station(0.00, 0.056, 0.058, n=2.6),
        s3d.station(0.04, 0.068, 0.066, n=2.6),
        s3d.station(0.16, 0.068, 0.066, n=2.6),
        s3d.station(0.20, 0.056, 0.058, n=2.6),
    )
    s3d.at(pump, y=-0.28, z=0.064, rx=90)
    parts.append(tag(pump, "weapon_grip", mats))

    # Sloped solid tactical shoulder stock + rubber buttpad (slopes gently downward to shoulder!)
    stock = s3d.loft(
        "sg_stock",
        s3d.station(0.00, 0.046, 0.074, y=0.000, n=2.6),
        s3d.station(0.15, 0.050, 0.112, y=0.020, n=2.6),
        s3d.station(0.22, 0.052, 0.128, y=0.026, n=2.6),
    )
    s3d.at(stock, y=0.035, z=0.080, rx=-90)
    parts.append(tag(stock, "weapon_body", mats))

    buttpad = s3d.chamfer(s3d.box("sg_buttpad", 0.054, 0.026, 0.132), 0.006)
    s3d.at(buttpad, y=0.258, z=-0.012)
    parts.append(tag(buttpad, "weapon_grip", mats))

    # Trigger guard
    tguard = s3d.chamfer(s3d.box("sg_tguard", 0.024, 0.072, 0.038), 0.004)
    s3d.at(tguard, y=-0.058, z=0.018)
    parts.append(tag(tguard, "weapon_metal", mats))

    export_weapon("weapon_shotgun", parts, out_dir)


# ---------------------------------------------------------------------------
# 2. UAC M41 Heavy Pulse Carbine (0.82 m, grip at origin)
# ---------------------------------------------------------------------------
def build_carbine(out_dir):
    mats = reset()
    parts = []

    # Pistol grip at origin
    grip = s3d.loft(
        "cb_grip",
        s3d.station(-0.072, 0.036, 0.054, y=0.016, n=2.4),
        s3d.station(0.000,  0.038, 0.056, y=0.000, n=2.4),
        s3d.station(0.058,  0.042, 0.060, y=-0.012, n=2.4),
    )
    parts.append(tag(grip, "weapon_grip", mats))

    # Chunky sculpted pulse-rifle upper/lower armored chassis shroud (Aliens/Doom industrial look!)
    body = s3d.loft(
        "cb_body",
        s3d.station(-0.18, 0.058, 0.118, n=2.6),
        s3d.station(-0.02, 0.076, 0.135, n=2.6),
        s3d.station(0.24,  0.078, 0.128, n=2.6),
        s3d.station(0.42,  0.068, 0.105, n=2.6),
        s3d.station(0.47,  0.054, 0.082, n=2.4),
    )
    s3d.at(body, y=0.020, z=0.098, rx=90)
    parts.append(tag(body, "weapon_body", mats))

    # Side hazard-stripe ammo counter panel & glowing amber digital ammo readout
    counter = s3d.chamfer(s3d.box("cb_counter", 0.084, 0.082, 0.046), 0.006)
    s3d.at(counter, y=-0.08, z=0.095)
    parts.append(tag(counter, "weapon_accent", mats))

    # Top carry-handle & armored reflex holosight hood
    handle = s3d.loft(
        "cb_handle",
        s3d.station(0.00, 0.048, 0.046, n=2.6),
        s3d.station(0.24, 0.048, 0.046, n=2.6),
    )
    s3d.at(handle, y=-0.01, z=0.172, rx=90)
    parts.append(tag(handle, "weapon_metal", mats))

    optic_lens = s3d.chamfer(s3d.box("cb_optic", 0.032, 0.032, 0.028), 0.004)
    s3d.at(optic_lens, y=-0.19, z=0.174)
    parts.append(tag(optic_lens, "weapon_emissive", mats))

    # Heavy fluted main barrel + underslung pulse stabilizer barrel
    bar_hi = s3d.cylinder("cb_barrel_hi", 0.042, 0.18)
    s3d.at(bar_hi, y=-0.43, z=0.118, rx=90)
    parts.append(tag(bar_hi, "weapon_metal", mats))

    bar_lo = s3d.cylinder("cb_barrel_lo", 0.034, 0.14)
    s3d.at(bar_lo, y=-0.43, z=0.074, rx=90)
    parts.append(tag(bar_lo, "weapon_metal", mats))

    muzzle = s3d.chamfer(s3d.box("cb_muzzle", 0.052, 0.068, 0.082), 0.008)
    s3d.at(muzzle, y=-0.56, z=0.060)
    parts.append(tag(muzzle, "weapon_metal", mats))

    # Chunky angled heavy box magazine forward of trigger
    mag = s3d.chamfer(s3d.box("cb_mag", 0.046, 0.092, 0.165), 0.007)
    s3d.at(mag, y=-0.165, z=-0.095, rx=-12)
    parts.append(tag(mag, "weapon_metal", mats))

    # Heavy armored buttstock extension
    stock = s3d.loft(
        "cb_stock",
        s3d.station(0.00, 0.058, 0.118, n=2.6),
        s3d.station(0.11, 0.056, 0.132, n=2.6),
    )
    s3d.at(stock, y=0.18, z=0.088, rx=-90)
    parts.append(tag(stock, "weapon_grip", mats))

    # Glowing side plasma-coil vent slits
    coil_l = s3d.chamfer(s3d.box("cb_coil_l", 0.084, 0.11, 0.016), 0.003)
    s3d.at(coil_l, y=-0.32, z=0.105)
    parts.append(tag(coil_l, "weapon_emissive", mats))

    export_weapon("weapon_carbine", parts, out_dir)


# ---------------------------------------------------------------------------
# 3. UAC-9 Compact Tactical SMG (0.54 m, grip at origin)
# ---------------------------------------------------------------------------
def build_smg(out_dir):
    mats = reset()
    parts = []

    grip = s3d.loft(
        "smg_grip",
        s3d.station(-0.070, 0.034, 0.050, y=0.014, n=2.4),
        s3d.station(0.000,  0.036, 0.052, y=0.000, n=2.4),
        s3d.station(0.054,  0.040, 0.056, y=-0.010, n=2.4),
    )
    parts.append(tag(grip, "weapon_grip", mats))

    # Compact chamfered tactical SMG receiver
    recv = s3d.loft(
        "smg_recv",
        s3d.station(-0.04, 0.052, 0.082, n=2.8),
        s3d.station(0.24,  0.056, 0.086, n=2.8),
        s3d.station(0.30,  0.048, 0.072, n=2.6),
    )
    s3d.at(recv, y=0.015, z=0.082, rx=90)
    parts.append(tag(recv, "weapon_body", mats))

    # Perforated compensator barrel
    barrel = s3d.cylinder("smg_barrel", 0.034, 0.12)
    s3d.at(barrel, y=-0.27, z=0.088, rx=90)
    parts.append(tag(barrel, "weapon_metal", mats))

    comp = s3d.chamfer(s3d.box("smg_comp", 0.040, 0.058, 0.044), 0.006)
    s3d.at(comp, y=-0.38, z=0.068)
    parts.append(tag(comp, "weapon_metal", mats))

    # Extended angled stick magazine
    mag = s3d.chamfer(s3d.box("smg_mag", 0.032, 0.048, 0.185), 0.005)
    s3d.at(mag, y=-0.145, z=-0.115, rx=-14)
    parts.append(tag(mag, "weapon_metal", mats))

    # Forward angled vertical foregrip
    fgrip = s3d.cylinder("smg_fgrip", 0.032, 0.088)
    s3d.at(fgrip, y=-0.24, z=-0.025, rx=-12)
    parts.append(tag(fgrip, "weapon_grip", mats))

    # Top micro reflex sight + glowing optic
    sight = s3d.chamfer(s3d.box("smg_sight", 0.036, 0.068, 0.042), 0.005)
    s3d.at(sight, y=-0.08, z=0.122)
    parts.append(tag(sight, "weapon_metal", mats))

    sight_glow = s3d.chamfer(s3d.box("smg_sight_glow", 0.024, 0.074, 0.022), 0.003)
    s3d.at(sight_glow, y=-0.08, z=0.132)
    parts.append(tag(sight_glow, "weapon_emissive", mats))

    # Dual-rod skeleton stock, folded: extended, the rods point into the camera in first person
    rod_hi = s3d.cylinder("smg_stock_hi", 0.016, 0.035)
    s3d.at(rod_hi, y=0.045, z=0.105, rx=-90)
    parts.append(tag(rod_hi, "weapon_metal", mats))

    rod_lo = s3d.cylinder("smg_stock_lo", 0.016, 0.035)
    s3d.at(rod_lo, y=0.045, z=0.055, rx=-90)
    parts.append(tag(rod_lo, "weapon_metal", mats))

    pad = s3d.chamfer(s3d.box("smg_pad", 0.042, 0.024, 0.095), 0.005)
    s3d.at(pad, y=0.080, z=0.032)
    parts.append(tag(pad, "weapon_grip", mats))

    export_weapon("weapon_smg", parts, out_dir)


# ---------------------------------------------------------------------------
# 4. Mars Mk-IV Heavy Service Pistol (0.30 m, grip at origin)
# ---------------------------------------------------------------------------
def build_pistol(out_dir):
    mats = reset()
    parts = []

    grip = s3d.loft(
        "ps_grip",
        s3d.station(-0.072, 0.034, 0.052, y=0.020, n=2.4),
        s3d.station(0.000,  0.036, 0.054, y=0.000, n=2.4),
        s3d.station(0.056,  0.038, 0.058, y=-0.014, n=2.4),
    )
    parts.append(tag(grip, "weapon_grip", mats))

    # Heavy beveled upper slide
    slide = s3d.loft(
        "ps_slide",
        s3d.station(-0.035, 0.040, 0.048, n=2.8),
        s3d.station(0.185,  0.040, 0.048, n=2.8),
        s3d.station(0.225,  0.034, 0.042, n=2.6),
    )
    s3d.at(slide, y=0.005, z=0.090, rx=90)
    parts.append(tag(slide, "weapon_metal", mats))

    # Heavy under-barrel weighted rail / laser compensator frame
    frame = s3d.loft(
        "ps_frame",
        s3d.station(-0.010, 0.042, 0.040, n=2.8),
        s3d.station(0.215,  0.042, 0.042, n=2.8),
    )
    s3d.at(frame, y=0.005, z=0.058, rx=90)
    parts.append(tag(frame, "weapon_body", mats))

    # Trigger guard
    tguard = s3d.chamfer(s3d.box("ps_tguard", 0.020, 0.068, 0.038), 0.004)
    s3d.at(tguard, y=-0.058, z=0.012)
    parts.append(tag(tguard, "weapon_metal", mats))

    # Muzzle barrel bore + glowing tritium iron sights
    bore = s3d.cylinder("ps_bore", 0.022, 0.028)
    s3d.at(bore, y=-0.215, z=0.092, rx=90)
    parts.append(tag(bore, "weapon_metal", mats))

    sight_r = s3d.chamfer(s3d.box("ps_sight_r", 0.028, 0.018, 0.016), 0.002)
    s3d.at(sight_r, y=0.022, z=0.112)
    parts.append(tag(sight_r, "weapon_emissive", mats))

    sight_f = s3d.chamfer(s3d.box("ps_sight_f", 0.012, 0.018, 0.016), 0.002)
    s3d.at(sight_f, y=-0.205, z=0.112)
    parts.append(tag(sight_f, "weapon_emissive", mats))

    export_weapon("weapon_pistol", parts, out_dir)


# ---------------------------------------------------------------------------
# 5. Vibro-Trench Combat Bayonet (0.42 m, grip at origin)
# ---------------------------------------------------------------------------
def build_bayonet(out_dir):
    mats = reset()
    parts = []

    # Ribbed armored handle centered at origin (extends along -Y forward!)
    handle = s3d.loft(
        "bn_handle",
        s3d.station(-0.075, 0.034, 0.044, n=2.4),
        s3d.station(0.000,  0.038, 0.048, n=2.4),
        s3d.station(0.072,  0.036, 0.046, n=2.4),
    )
    s3d.at(handle, rx=90)
    parts.append(tag(handle, "weapon_grip", mats))

    # Armored battery pommel cap
    pommel = s3d.chamfer(s3d.box("bn_pommel", 0.042, 0.038, 0.056), 0.007)
    s3d.at(pommel, y=0.092, z=-0.028)
    parts.append(tag(pommel, "weapon_accent", mats))

    # Heavy crossguard & trench knuckle-bow connecting cleanly into pommel
    guard = s3d.chamfer(s3d.box("bn_guard", 0.048, 0.024, 0.115), 0.005)
    s3d.at(guard, y=-0.082, z=-0.056)
    parts.append(tag(guard, "weapon_metal", mats))

    kbow = s3d.chamfer(s3d.box("bn_kbow", 0.024, 0.185, 0.018), 0.004)
    s3d.at(kbow, y=0.010, z=-0.056)
    parts.append(tag(kbow, "weapon_metal", mats))

    kbow_back = s3d.chamfer(s3d.box("bn_kbow_back", 0.024, 0.022, 0.045), 0.004)
    s3d.at(kbow_back, y=0.092, z=-0.056)
    parts.append(tag(kbow_back, "weapon_metal", mats))

    # Sculpted tactical clip-point blade extending forward (-Y = -0.09 -> -0.34)
    blade = s3d.loft(
        "bn_blade",
        s3d.station(0.00, 0.018, 0.056, n=2.6),
        s3d.station(0.16, 0.016, 0.054, n=2.6),
        s3d.station(0.22, 0.012, 0.036, y=0.008, n=2.4),
        s3d.station(0.26, 0.005, 0.008, y=0.016, n=2.0),
    )
    s3d.at(blade, y=-0.088, z=0.004, rx=90)
    parts.append(tag(blade, "weapon_metal", mats))

    # Heated glowing amber vibro-cutting edge flush along lower belly of blade
    edge = s3d.loft(
        "bn_vibro_edge",
        s3d.station(0.01, 0.009, 0.016, y=-0.020, n=2.2),
        s3d.station(0.16, 0.008, 0.014, y=-0.018, n=2.2),
        s3d.station(0.23, 0.005, 0.008, y=0.002, n=2.0),
    )
    s3d.at(edge, y=-0.088, z=0.004, rx=90)
    parts.append(tag(edge, "weapon_emissive", mats))

    export_weapon("weapon_bayonet", parts, out_dir)


# ---------------------------------------------------------------------------
# 6. Mars Industrial Arc-Crowbar (0.72 m, grip at origin)
# ---------------------------------------------------------------------------
def build_crowbar(out_dir):
    mats = reset()
    parts = []

    # Forged hexagonal steel shaft extending forward (-Y) and back (+Y)
    shaft = s3d.loft(
        "cb_shaft",
        s3d.station(-0.14, 0.028, 0.034, n=2.6),
        s3d.station(0.42,  0.030, 0.036, n=2.6),
    )
    s3d.at(shaft, rx=90)
    parts.append(tag(shaft, "weapon_body", mats))

    # Taped insulated grip wrap around origin
    grip = s3d.loft(
        "cb_grip_wrap",
        s3d.station(-0.095, 0.038, 0.042, n=2.4),
        s3d.station(0.095,  0.038, 0.042, n=2.4),
    )
    s3d.at(grip, rx=90)
    parts.append(tag(grip, "weapon_grip", mats))

    # Sweeping curved J-hook gooseneck pry claw curving cleanly downward (-Z) into twin forked prongs!
    neck = s3d.loft(
        "cb_gooseneck",
        s3d.station(0.00, 0.030, 0.036, y=0.000, n=2.6),
        s3d.station(0.07, 0.036, 0.036, y=-0.022, n=2.6),
        s3d.station(0.13, 0.048, 0.030, y=-0.068, n=2.6),
        s3d.station(0.15, 0.054, 0.024, y=-0.105, n=2.6),
    )
    s3d.at(neck, y=-0.40, rx=90)
    parts.append(tag(neck, "weapon_metal", mats))

    # Twin forked pry prongs curving back-downward out of the gooseneck tip
    prong_l = s3d.cone("cb_prong_l", 0.024, 0.078, d2=0.008)
    s3d.at(prong_l, x=0.016, y=-0.545, z=-0.098, rx=-142)
    parts.append(tag(prong_l, "weapon_metal", mats))

    prong_r = s3d.cone("cb_prong_r", 0.024, 0.078, d2=0.008)
    s3d.at(prong_r, x=-0.016, y=-0.545, z=-0.098, rx=-142)
    parts.append(tag(prong_r, "weapon_metal", mats))

    # Glowing amber industrial plasma-arc cutter emitter tucked right inside the J-hook inner bend
    arc_core = s3d.chamfer(s3d.box("cb_arc_core", 0.026, 0.042, 0.022), 0.004)
    s3d.at(arc_core, y=-0.495, z=-0.068)
    parts.append(tag(arc_core, "weapon_emissive", mats))

    # Flared flat chisel tail on rear (+Y = +0.14 -> +0.24)
    tail = s3d.loft(
        "cb_tail",
        s3d.station(0.00, 0.032, 0.034, n=2.6),
        s3d.station(0.10, 0.054, 0.014, y=-0.018, n=2.6),
    )
    s3d.at(tail, y=0.14, rx=-90)
    parts.append(tag(tail, "weapon_metal", mats))

    export_weapon("weapon_crowbar", parts, out_dir)


def main():
    args = parse_args()
    build_shotgun(args.out_dir)
    build_carbine(args.out_dir)
    build_smg(args.out_dir)
    build_pistol(args.out_dir)
    build_bayonet(args.out_dir)
    build_crowbar(args.out_dir)


if __name__ == "__main__":
    main()
