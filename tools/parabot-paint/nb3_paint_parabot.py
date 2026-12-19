#!/usr/bin/env python3
"""
Parabot + Nano Banana 3 4-View Pixel-Art-in-3D Texture Baker
============================================================
Adapts the sand3d + Nano Banana 3 4-view orthographic clay -> paint -> back-project
pipeline (inspired by rusty-wandering's nb3_bake_held.py) specifically for rigged
Parabot GLBs (`parabot_opaque` + `parabot_emissive`), while patching the original
GLB binary IN PLACE so 100% of:
  - Armature / skin weights (`JOINTS_0`, `WEIGHTS_0`, `maxWeights=1`)
  - Part IDs (`_PARABOT_PART_ID`) & manifest `slices[]`
  - Embedded animations (`Idle_Breathing`, `Walk_Cycle`, `Combat_Strike`)
  - Socket sealing & `studio parabot validate` checks
remain bit-for-bit intact.

Usage (inside Blender):
  1. Render 2x2 ortho clay sheet + alpha + camera metadata:
     blender --background --python tools/parabot-paint/nb3_paint_parabot.py -- \
       --mode render-clay --glb local/parabot-exp/bot_vance_raw.glb \
       --out-dir local/parabot-exp --name bot_vance

  2. Run Nano Banana 3 (`gemini-api image -m gemini-nano-banana-3`) on the clay sheet
     with your concept art & pixel-art-in-3D style reference.

  3. Align painted 4-view sheet, unwrap cleanly (preserving exact vertex order),
     back-project crisp nearest-neighbor pixel-art atlas, patch GLB in place, and
     render a 4-angle turntable proof PNG:
     blender --background --python tools/parabot-paint/nb3_paint_parabot.py -- \
       --mode bake-paint --glb local/parabot-exp/bot_vance_raw.glb \
       --painted local/parabot-exp/bot_vance_painted_4view.png \
       --work-dir local/parabot-exp --name bot_vance \
       --out-glb local/parabot-exp/bot_vance_pixel3d.glb \
       --proof local/parabot-exp/bot_vance_turntable.png \
       --res 384
"""

import argparse
import json
import math
import os
import struct
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


# 2x2 orthographic layouts in Blender Z-up (character faces -Y after glTF import)
ORTHO_PRESETS = {
    "biped": [
        # (name, grid_col, grid_row, cam_dir_from_center, up_hint)
        ("front", 0, 0, Vector((0.0, -1.0, 0.0)), Vector((0.0, 0.0, 1.0))),
        ("back",  1, 0, Vector((0.0,  1.0, 0.0)), Vector((0.0, 0.0, 1.0))),
        ("left",  0, 1, Vector((-1.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0))),
        ("right", 1, 1, Vector((1.0,  0.0, 0.0)), Vector((0.0, 0.0, 1.0))),
    ],
    "hexapod": [
        # Horizontal insectoid: top-down dorsal view replaces back so carapace & legs get 100% coverage!
        ("front", 0, 0, Vector((0.0, -1.0, 0.15)), Vector((0.0, 0.0, 1.0))),
        ("top",   1, 0, Vector((0.0,  0.0, 1.0)),  Vector((0.0, -1.0, 0.0))),
        ("left",  0, 1, Vector((-1.0, 0.0, 0.12)), Vector((0.0, 0.0, 1.0))),
        ("right", 1, 1, Vector((1.0,  0.0, 0.12)), Vector((0.0, 0.0, 1.0))),
    ],
}


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=["render-clay", "bake-paint", "render-proof", "palette-demo"])
    p.add_argument("--preset", default="biped", choices=["biped", "hexapod"])
    p.add_argument("--glb", required=True)
    p.add_argument("--out-dir", default=".")
    p.add_argument("--work-dir", default=".")
    p.add_argument("--name", default="bot")
    p.add_argument("--tile", type=int, default=512)
    p.add_argument("--painted", default="")
    p.add_argument("--out-glb", default="")
    p.add_argument("--proof", default="")
    p.add_argument("--export-recolor-dir", default="",
                   help="Optional dir to write <name>_value.png + <name>_mask.png for runtime palette recoloring")
    p.add_argument("--res", type=int, default=384)
    p.add_argument("--roughness", type=float, default=0.80)
    p.add_argument("--metallic", type=float, default=0.14)
    p.add_argument("--emissive-strength", type=float, default=1.35)
    p.add_argument("--quantize-colors", type=int, default=0,
                   help="Optional palette color quantization count (0 = off)")
    return p.parse_args(argv)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_parabot_glb(glb_path):
    bpy.ops.import_scene.gltf(filepath=glb_path)
    armatures = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    for arm in armatures:
        arm.data.pose_position = "REST"
    # Keep only meshes belonging to the parabot (skip glTF importer's unparented Icosphere bone widget)
    meshes = []
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            if o.parent in armatures or o.name.startswith("parabot_"):
                meshes.append(o)
            else:
                bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    return armatures, meshes


def compute_world_bounds(meshes):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mins.x = min(mins.x, w.x)
            mins.y = min(mins.y, w.y)
            mins.z = min(mins.z, w.z)
            maxs.x = max(maxs.x, w.x)
            maxs.y = max(maxs.y, w.y)
            maxs.z = max(maxs.z, w.z)
    center = (mins + maxs) * 0.5
    extent = maxs - mins
    return mins, maxs, center, extent


def setup_render_engine(scene, samples=24, bg_rgb=(0.847, 0.847, 0.847), transparent=False):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        # Convert sRGB bg_rgb -> linear for Cycles world
        lin = [((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in bg_rgb]
        bg.inputs["Color"].default_value = (lin[0], lin[1], lin[2], 1.0)
        bg.inputs["Strength"].default_value = 1.0


def add_studio_lights(center, span, bright=True):
    def add_area(name, offset, energy, size, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = center + Vector(offset) * span
        direction = (center - lo.location).normalized()
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return lo

    s = 1.0 if bright else 0.85
    add_area("KeyFrontL", (-1.4, -2.0, 1.3), 180.0 * s, span * 1.4, (1.0, 0.98, 0.95))
    add_area("FillFrontR", (1.6, -1.6, 0.7), 120.0 * s, span * 1.6, (0.94, 0.97, 1.0))
    add_area("BackKey", (1.2, 2.0, 1.2), 160.0 * s, span * 1.5, (1.0, 0.99, 0.97))
    add_area("BackFill", (-1.4, 1.8, 0.6), 110.0 * s, span * 1.6, (0.95, 0.97, 1.0))
    add_area("TopFill", (0.0, 0.0, 2.5), 90.0 * s, span * 1.8, (1.0, 1.0, 1.0))


def make_ortho_camera(name, center, cam_dir, ortho_scale, dist, up_hint=None):
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam_data.clip_start = 0.01
    cam_data.clip_end = dist * 4.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_pos = center + cam_dir.normalized() * dist
    cam_obj.location = cam_pos
    fwd = (center - cam_pos).normalized()
    world_up = (up_hint if up_hint is not None else Vector((0.0, 0.0, 1.0))).normalized()
    right = fwd.cross(world_up).normalized()
    up = right.cross(fwd).normalized()
    # Camera local axes: +X = right, +Y = up, -Z = fwd
    rot_mat = Matrix((
        (right.x, up.x, -fwd.x, 0.0),
        (right.y, up.y, -fwd.y, 0.0),
        (right.z, up.z, -fwd.z, 0.0),
        (0.0, 0.0, 0.0, 1.0),
    ))
    cam_obj.matrix_world = Matrix.Translation(cam_pos) @ rot_mat
    return cam_obj, {
        "cam_pos": [cam_pos.x, cam_pos.y, cam_pos.z],
        "right": [right.x, right.y, right.z],
        "up": [up.x, up.y, up.z],
        "fwd": [fwd.x, fwd.y, fwd.z],
        "ortho_scale": ortho_scale,
    }


def load_image_rgba(path):
    img = bpy.data.images.load(os.path.abspath(path), check_existing=False)
    w, h = img.size
    arr = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    # Blender stores bottom-to-top; flip to top-to-bottom (row 0 = top)
    arr = arr[::-1].copy()
    bpy.data.images.remove(img)
    return arr


def save_image_rgba(path, arr_top_down):
    h, w, _ = arr_top_down.shape
    img = bpy.data.images.new("out_tmp", width=w, height=h, alpha=True)
    # Flip top-to-bottom -> Blender bottom-to-top
    flat = np.clip(arr_top_down[::-1], 0.0, 1.0).astype(np.float32).ravel()
    img.pixels.foreach_set(flat)
    img.filepath_raw = os.path.abspath(path)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def tune_clay_materials_for_render():
    """Make clay renders matte and clear (toned-down emissive so visor doesn't blow out)."""
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                # Keep base color from parabot LUT, soften sheen/metallic for clean clay read
                if "Roughness" in node.inputs:
                    if not node.inputs["Roughness"].is_linked:
                        node.inputs["Roughness"].default_value = 0.72
                if "Metallic" in node.inputs:
                    if not node.inputs["Metallic"].is_linked:
                        node.inputs["Metallic"].default_value = 0.12
                if "Emission Strength" in node.inputs:
                    if node.inputs["Emission Strength"].default_value > 1.0:
                        node.inputs["Emission Strength"].default_value = 1.15
            elif node.type == "TEX_IMAGE":
                node.interpolation = "Closest"


def mode_render_clay(args):
    os.makedirs(args.out_dir, exist_ok=True)
    clear_scene()
    _, meshes = import_parabot_glb(args.glb)
    if not meshes:
        raise RuntimeError(f"No parabot meshes found in {args.glb}")

    tune_clay_materials_for_render()
    _, _, center, extent = compute_world_bounds(meshes)
    span = max(extent.x, extent.y, extent.z)
    ortho_scale = span * 1.14
    dist = span * 3.0

    scene = bpy.context.scene
    setup_render_engine(scene, samples=24, bg_rgb=(0.847, 0.847, 0.847), transparent=True)
    add_studio_lights(center, span, bright=True)

    tile = args.tile
    scene.render.resolution_x = tile
    scene.render.resolution_y = tile
    scene.render.resolution_percentage = 100

    sheet_rgb = np.full((tile * 2, tile * 2, 4), [0.847, 0.847, 0.847, 1.0], dtype=np.float32)
    sheet_alpha = np.zeros((tile * 2, tile * 2, 4), dtype=np.float32)
    sheet_alpha[..., 3] = 1.0

    views_meta = {}
    tmp_tile_path = os.path.join(args.out_dir, f"_{args.name}_tile_tmp.png")
    for vname, col, row, cam_dir, up_hint in ORTHO_PRESETS[args.preset]:
        cam_obj, vinfo = make_ortho_camera(f"Cam_{vname}", center, cam_dir, ortho_scale, dist, up_hint=up_hint)
        scene.camera = cam_obj
        scene.render.filepath = os.path.abspath(tmp_tile_path)
        bpy.ops.render.render(write_still=True)

        rgba = load_image_rgba(tmp_tile_path)
        a = rgba[..., 3:4]
        bg = np.array([0.847, 0.847, 0.847], dtype=np.float32)
        comp = rgba[..., :3] * a + bg * (1.0 - a)

        y0, y1 = row * tile, (row + 1) * tile
        x0, x1 = col * tile, (col + 1) * tile
        sheet_rgb[y0:y1, x0:x1, :3] = comp
        sheet_rgb[y0:y1, x0:x1, 3] = 1.0

        sheet_alpha[y0:y1, x0:x1, 0] = a[..., 0]
        sheet_alpha[y0:y1, x0:x1, 1] = a[..., 0]
        sheet_alpha[y0:y1, x0:x1, 2] = a[..., 0]
        sheet_alpha[y0:y1, x0:x1, 3] = 1.0

        vinfo["col"] = col
        vinfo["row"] = row
        views_meta[vname] = vinfo
        bpy.data.objects.remove(cam_obj, do_unlink=True)

    if os.path.exists(tmp_tile_path):
        os.remove(tmp_tile_path)

    clay_path = os.path.join(args.out_dir, f"{args.name}_clay_4view.png")
    alpha_path = os.path.join(args.out_dir, f"{args.name}_clay_alpha.png")
    meta_path = os.path.join(args.out_dir, f"{args.name}_ortho.json")

    save_image_rgba(clay_path, sheet_rgb)
    save_image_rgba(alpha_path, sheet_alpha)
    with open(meta_path, "w") as f:
        json.dump({
            "name": args.name,
            "glb": os.path.abspath(args.glb),
            "tile_px": tile,
            "sheet_px": tile * 2,
            "center": [center.x, center.y, center.z],
            "extent": [extent.x, extent.y, extent.z],
            "ortho_scale": ortho_scale,
            "views": views_meta,
        }, f, indent=2)

    print(f"[render-clay] Wrote:\n  {clay_path}\n  {alpha_path}\n  {meta_path}")


# ---------------------------------------------------------------------------
# GLB Binary Helpers (lossless in-place patching)
# ---------------------------------------------------------------------------

def read_glb(path):
    with open(path, "rb") as f:
        magic, version, total_len = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise ValueError(f"Not a GLB file: {path}")
        jlen, jtype = struct.unpack("<I4s", f.read(8))
        assert jtype == b"JSON"
        gltf = json.loads(f.read(jlen).decode("utf-8"))
        blen, btype = struct.unpack("<I4s", f.read(8))
        assert btype == b"BIN\x00"
        bin_data = bytearray(f.read(blen))
    return gltf, bin_data


def write_glb(path, gltf, bin_data):
    # Ensure 4-byte padding on both chunks
    bin_bytes = bytes(bin_data)
    bin_pad = (4 - (len(bin_bytes) % 4)) % 4
    bin_bytes += b"\x00" * bin_pad
    gltf["buffers"][0]["byteLength"] = len(bin_bytes)

    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    json_pad = (4 - (len(json_bytes) % 4)) % 4
    json_bytes += b" " * json_pad

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_bytes)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total_len))
        f.write(struct.pack("<I4s", len(json_bytes), b"JSON"))
        f.write(json_bytes)
        f.write(struct.pack("<I4s", len(bin_bytes), b"BIN\x00"))
        f.write(bin_bytes)


def read_accessor_np(gltf, bin_data, acc_idx):
    acc = gltf["accessors"][acc_idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    comp_map = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    type_cnt = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    dt = comp_map[acc["componentType"]]
    k = type_cnt[acc["type"]]
    arr = np.frombuffer(bin_data, dtype=dt, count=acc["count"] * k, offset=off).copy()
    return arr.reshape(acc["count"], k) if k > 1 else arr


def write_accessor_np(gltf, bin_data, acc_idx, arr):
    acc = gltf["accessors"][acc_idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    raw = np.ascontiguousarray(arr).tobytes()
    if len(raw) != bv["byteLength"] - acc.get("byteOffset", 0):
        # Allow overwriting exact accessor slice even if bufferView is larger
        end = off + len(raw)
        if end > len(bin_data):
            raise ValueError("Accessor write exceeds binary chunk")
    bin_data[off:off + len(raw)] = raw
    if "min" in acc:
        if arr.ndim == 1:
            acc["min"] = [float(arr.min())]
            acc["max"] = [float(arr.max())]
        else:
            acc["min"] = [float(x) for x in arr.min(axis=0)]
            acc["max"] = [float(x) for x in arr.max(axis=0)]


def gltf_to_blender_coords(v_gltf):
    """glTF Y-up (+X right, +Y up, +Z front) -> Blender Z-up (+X, -Z, +Y)."""
    out = np.empty_like(v_gltf)
    out[..., 0] = v_gltf[..., 0]
    out[..., 1] = -v_gltf[..., 2]
    out[..., 2] = v_gltf[..., 1]
    return out


# ---------------------------------------------------------------------------
# Quadrant Alignment (per-tile bbox match from NB3 painted sheet -> clay alpha)
# ---------------------------------------------------------------------------

def align_painted_quadrant(paint_tile, clay_alpha_tile):
    """Align a painted quadrant onto the clay silhouette bounding box."""
    ph, pw, _ = paint_tile.shape
    ch, cw = clay_alpha_tile.shape

    # Sample border background color of painted tile (median of 4 strips)
    border = np.concatenate([
        paint_tile[:max(4, ph // 40), :, :3].reshape(-1, 3),
        paint_tile[-max(4, ph // 40):, :, :3].reshape(-1, 3),
        paint_tile[:, :max(4, pw // 40), :3].reshape(-1, 3),
        paint_tile[:, -max(4, pw // 40):, :3].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(border, axis=0)

    # Foreground mask in painted tile: distance from backdrop
    dist = np.linalg.norm(paint_tile[..., :3] - bg_rgb[None, None, :], axis=-1)
    fg_paint = dist > 0.08

    # Trim outer 2% border noise (grid lines / frame artifacts)
    pad_y = max(2, int(ph * 0.02))
    pad_x = max(2, int(pw * 0.02))
    fg_paint[:pad_y, :] = False
    fg_paint[-pad_y:, :] = False
    fg_paint[:, :pad_x] = False
    fg_paint[:, -pad_x:] = False

    py_idx, px_idx = np.where(fg_paint)
    cy_idx, cx_idx = np.where(clay_alpha_tile > 0.35)

    if len(py_idx) < 64 or len(cy_idx) < 64:
        # Fallback: direct resize
        ys = np.clip(np.round(np.linspace(0, ph - 1, ch)).astype(np.int32), 0, ph - 1)
        xs = np.clip(np.round(np.linspace(0, pw - 1, cw)).astype(np.int32), 0, pw - 1)
        return paint_tile[ys[:, None], xs[None, :], :3].copy(), bg_rgb, fg_paint

    p_y0, p_y1 = float(py_idx.min()), float(py_idx.max())
    p_x0, p_x1 = float(px_idx.min()), float(px_idx.max())
    c_y0, c_y1 = float(cy_idx.min()), float(cy_idx.max())
    c_x0, c_x1 = float(cx_idx.min()), float(cx_idx.max())

    # Remap every clay tile coordinate (cx, cy) -> painted tile coordinate (px, py)
    # Use nearest-neighbor sampling to keep crisp pixel-art blocks!
    cy_grid = np.arange(ch, dtype=np.float32)
    cx_grid = np.arange(cw, dtype=np.float32)
    py_map = p_y0 + (cy_grid - c_y0) * (p_y1 - p_y0) / max(1.0, (c_y1 - c_y0))
    px_map = p_x0 + (cx_grid - c_x0) * (p_x1 - p_x0) / max(1.0, (c_x1 - c_x0))

    py_i = np.clip(np.round(py_map).astype(np.int32), 0, ph - 1)
    px_i = np.clip(np.round(px_map).astype(np.int32), 0, pw - 1)
    aligned = paint_tile[py_i[:, None], px_i[None, :], :3].copy()
    aligned_fg = fg_paint[py_i[:, None], px_i[None, :]]
    return aligned, bg_rgb, aligned_fg


# ---------------------------------------------------------------------------
# Contiguous Planar UV Unwrap Preserving Exact GLB Vertex Order
# ---------------------------------------------------------------------------

def unwrap_combined_meshes_preserving_order(mesh_records):
    """
    Build one temporary welded Blender mesh across all target parabot meshes
    (welding ONLY vertices that share exact (mesh_idx, part_id, quantized_pos)),
    run smart_project so coplanar armor plates become clean contiguous pixel-art
    UV islands with zero wasted gutter, then read back exact (u, v) for every
    original unshared GLB triangle vertex.
    """
    bm = bmesh.new()
    orig_idx_layer = bm.faces.layers.int.new("orig_tri_idx")
    # Map (mesh_idx, part_id, qx, qy, qz) -> BMVert
    vert_cache = {}
    face_meta = []  # list of (mesh_idx, tri_idx, (i0, i1, i2))

    def get_vert(mi, pid, pos):
        key = (mi, int(round(float(pid))), int(round(pos[0] * 10000)), int(round(pos[1] * 10000)), int(round(pos[2] * 10000)))
        v = vert_cache.get(key)
        if v is None:
            v = bm.verts.new((float(pos[0]), float(pos[1]), float(pos[2])))
            vert_cache[key] = v
        return v

    for mi, rec in enumerate(mesh_records):
        pos_b = rec["pos_b"]
        pids = rec["part_ids"]
        idx = rec["indices"]
        n_tris = len(idx) // 3
        for t in range(n_tris):
            i0, i1, i2 = int(idx[3 * t]), int(idx[3 * t + 1]), int(idx[3 * t + 2])
            k = len(face_meta)
            face_meta.append((mi, t, (i0, i1, i2)))
            pid = pids[i0]
            v0 = get_vert(mi, pid, pos_b[i0])
            v1 = get_vert(mi, pid, pos_b[i1])
            v2 = get_vert(mi, pid, pos_b[i2])
            if v0 == v1 or v1 == v2 or v2 == v0:
                continue
            try:
                f = bm.faces.new((v0, v1, v2))
            except ValueError:
                # Duplicate face on identical welded verts: create separate verts so no face is dropped
                v0u = bm.verts.new(v0.co)
                v1u = bm.verts.new(v1.co)
                v2u = bm.verts.new(v2.co)
                f = bm.faces.new((v0u, v1u, v2u))
            f[orig_idx_layer] = k

    bm.faces.ensure_lookup_table()

    me = bpy.data.meshes.new("TempUnwrapMesh")
    bm.to_mesh(me)
    bm.free()

    obj = bpy.data.objects.new("TempUnwrapObj", me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    # Smart UV project with tight pixel-art packing so beveled plates stay contiguous
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(66.0),
        island_margin=0.0025,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=True,
    )
    bpy.ops.object.mode_set(mode="OBJECT")

    # Read back loop UVs per original triangle
    bm2 = bmesh.new()
    bm2.from_mesh(me)
    uv_layer = bm2.loops.layers.uv.active
    orig_layer2 = bm2.faces.layers.int.get("orig_tri_idx")

    for rec in mesh_records:
        rec["uv_blender"] = np.zeros((len(rec["pos_b"]), 2), dtype=np.float32)

    for f in bm2.faces:
        k = f[orig_layer2]
        mi, t, (i0, i1, i2) = face_meta[k]
        loops = list(f.loops)
        uv0 = loops[0][uv_layer].uv
        uv1 = loops[1][uv_layer].uv
        uv2 = loops[2][uv_layer].uv
        uv_arr = mesh_records[mi]["uv_blender"]
        uv_arr[i0] = (uv0.x, uv0.y)
        uv_arr[i1] = (uv1.x, uv1.y)
        uv_arr[i2] = (uv2.x, uv2.y)

    bm2.free()
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(me)


# ---------------------------------------------------------------------------
# Crisp Pixel-Art Back-Projection + Gutter Dilation
# ---------------------------------------------------------------------------

def dilate_atlas(atlas_rgb, valid_mask, passes=8):
    out = atlas_rgb.copy()
    mask = valid_mask.copy()
    for _ in range(passes):
        if mask.all():
            break
        # 4-connected + diagonal neighbor dilation
        acc = np.zeros_like(out)
        cnt = np.zeros(mask.shape, dtype=np.float32)
        for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
            shifted_m = np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
            shifted_c = np.roll(np.roll(out, dy, axis=0), dx, axis=1)
            # Zero wrap-around edges
            if dy == -1: shifted_m[-1, :] = False
            if dy == 1:  shifted_m[0, :] = False
            if dx == -1: shifted_m[:, -1] = False
            if dx == 1:  shifted_m[:, 0] = False
            w = 1.0 if (dy == 0 or dx == 0) else 0.5
            acc += shifted_c * (shifted_m[..., None] * w)
            cnt += shifted_m * w
        fill = (~mask) & (cnt > 0)
        if not fill.any():
            break
        out[fill] = acc[fill] / cnt[fill, None]
        mask[fill] = True
    return out, mask


def _hash_3d_cells(coords_xyz, cell_size, seed_offset=0):
    """Deterministic coherent 3D integer-grid hash in [0, 1) for crisp pixel-art clustering."""
    q = np.floor(coords_xyz / cell_size).astype(np.int64)
    # Fast avalanche integer bit-mix (pure NumPy, zero external deps)
    h = (q[:, 0] * 73856093) ^ (q[:, 1] * 19349663) ^ (q[:, 2] * 83492791) ^ np.int64(seed_offset * 2654435761)
    h = (h ^ (h >> 16)) * np.int64(0x45d9f3b)
    h = (h ^ (h >> 16)) * np.int64(0x45d9f3b)
    h = h ^ (h >> 16)
    return ((h & np.int64(0xFFFF)).astype(np.float32)) / 65536.0


def synthesize_unpainted_texels(atlas, valid, painted, wp_map, wn_map, part_zone_map, zone_map):
    """
    3D world-space scripted pixel-art texture growth from painted regions into unpainted
    blind-angle surfaces (e.g. top of head/shoulders/carapace, undersides, armpits).

    Partitions strictly by (mesh_idx, part_id, lut_zone) — falling back to (mesh_idx, lut_zone)
    only if a part+zone has too few painted seeds — so zones never bleed across seams.
    Samples REAL NB3 painted exemplar colors from the K nearest 3D rim neighbors, sorted by
    luminance and indexed by 2-octave coherent 3D pixel-art cluster blocks + normal shading,
    eliminating flat solid patches while preserving razor-sharp pixel-art texels.
    """
    unpainted = valid & (~painted)
    n_unp = int(unpainted.sum())
    n_pnt = int(painted.sum())
    if n_unp == 0 or n_pnt == 0:
        return atlas, 0

    uy, ux = np.where(unpainted)
    u_wp = wp_map[uy, ux]           # (U, 3)
    u_wn = wn_map[uy, ux]           # (U, 3)
    u_pz = part_zone_map[uy, ux]    # (U,)
    u_zn = zone_map[uy, ux]         # (U,)

    py, px = np.where(painted)
    p_wp = wp_map[py, px]           # (P, 3)
    p_col = atlas[py, px]           # (P, 3)
    p_pz = part_zone_map[py, px]    # (P,)
    p_zn = zone_map[py, px]         # (P,)

    # Pre-index painted seeds by part+zone and by global zone
    pz_seeds = {}
    for key in np.unique(p_pz):
        m = (p_pz == key)
        pz_seeds[int(key)] = (p_wp[m], p_col[m])

    zn_seeds = {}
    for key in np.unique(p_zn):
        m = (p_zn == key)
        zn_seeds[int(key)] = (p_wp[m], p_col[m])

    out = atlas.copy()
    filled = 0

    # Process each unique unpainted (part_zone) group cleanly
    for pz_key in np.unique(u_pz):
        pz_i = int(pz_key)
        um = (u_pz == pz_key)
        g_uy = uy[um]
        g_ux = ux[um]
        g_wp = u_wp[um]
        g_wn = u_wn[um]
        zn_i = int(u_zn[um][0])

        # Choose painted seed pool: same (part, zone) if >= 16 seeds, else same global zone
        if pz_i in pz_seeds and len(pz_seeds[pz_i][0]) >= 16:
            s_wp, s_col = pz_seeds[pz_i]
        elif zn_i in zn_seeds and len(zn_seeds[zn_i][0]) >= 4:
            s_wp, s_col = zn_seeds[zn_i]
        else:
            continue

        # Subsample huge seed pools deterministically to keep 3D NN super fast (< 0.2s)
        if len(s_wp) > 2500:
            step = max(1, len(s_wp) // 2500)
            s_wp = s_wp[::step]
            s_col = s_col[::step]

        n_seeds = len(s_wp)
        K = min(48, n_seeds)

        # Coherent 3-octave 3D pixel-art cluster field (macro weathering patches + mid plates + crisp texels)
        h_macro = _hash_3d_cells(g_wp, 0.056, seed_offset=11)
        h_mid   = _hash_3d_cells(g_wp, 0.025, seed_offset=37)
        h_fine  = _hash_3d_cells(g_wp, 0.013, seed_offset=73)
        # Mild S-curve stretch so top caps retain the full light-to-dark pixel-art contrast of painted rims
        raw_u = 0.44 * h_macro + 0.34 * h_mid + 0.22 * h_fine
        cluster_u = np.clip((raw_u - 0.5) * 1.45 + 0.5, 0.0, 0.999)

        # Normal-guided luminance bias: crown caps read slightly brighter, undersides/crevices darker
        nz = np.clip(g_wn[:, 2], -1.0, 1.0)
        shade_bias = np.where(nz > 0.5, (nz - 0.5) * 0.22, np.where(nz < -0.35, (nz + 0.35) * 0.45, 0.0))

        # Chunked vectorized 3D nearest-neighbor search
        n_q = len(g_wp)
        chunk = 512
        synth_cols = np.empty((n_q, 3), dtype=np.float32)

        for start in range(0, n_q, chunk):
            end = min(n_q, start + chunk)
            q_wp = g_wp[start:end]  # (C, 3)
            # Squared Euclidean distance (C, S)
            diff = q_wp[:, None, :] - s_wp[None, :, :]
            d2 = np.sum(diff * diff, axis=-1)

            if n_seeds > K:
                part_idx = np.argpartition(d2, K - 1, axis=1)[:, :K]
                part_d2 = np.take_along_axis(d2, part_idx, axis=1)
                order = np.argsort(part_d2, axis=1)
                nn_idx = np.take_along_axis(part_idx, order, axis=1)
                nn_d = np.sqrt(np.maximum(0.0, np.take_along_axis(part_d2, order, axis=1)))
            else:
                order = np.argsort(d2, axis=1)
                nn_idx = order
                nn_d = np.sqrt(np.maximum(0.0, np.take_along_axis(d2, order, axis=1)))

            # Gather K candidate real NB3 colors (C, K, 3)
            cand_cols = s_col[nn_idx]
            d_min = nn_d[:, 0]

            # Near the painted boundary (< 0.025m), tighten pool to closest 4..K rim neighbors
            # so painted panel seams & rust edges grow smoothly off the rim; farther inward,
            # use full K exemplars sorted by luminance so macro clusters look like hand-painted mottling!
            t_in = np.clip((d_min - 0.010) / 0.045, 0.0, 1.0)  # 0 at rim -> 1 deep inside cap
            k_eff = np.maximum(3, np.round(3.0 + t_in * (K - 3.0)).astype(np.int32))  # (C,)

            # Compute luminance of each candidate (C, K)
            lum = cand_cols[..., 0] * 0.299 + cand_cols[..., 1] * 0.587 + cand_cols[..., 2] * 0.114

            cu = cluster_u[start:end]
            sb = shade_bias[start:end]
            for i in range(end - start):
                ke = int(k_eff[i])
                c_sub = cand_cols[i, :ke]
                l_sub = lum[i, :ke]
                l_ord = np.argsort(l_sub)
                # Map coherent cluster value + normal shading bias to an EXACT painted exemplar!
                u_val = float(np.clip(cu[i] + sb[i], 0.0, 0.999))
                pick = int(l_ord[min(ke - 1, max(0, int(u_val * ke)))])
                synth_cols[start + i] = c_sub[pick]

        out[g_uy, g_ux] = synth_cols
        filled += n_q

    return out, filled


def bake_pixel_art_atlas(mesh_records, views_data, bvh, atlas_res, fallback_colors):
    """
    Rasterize every triangle into an (atlas_res x atlas_res) crisp pixel-art atlas.
    Uses dominant-view unoccluded nearest-neighbor projection from the aligned 4-view
    painted sheet, followed by 3D world-space scripted pixel-art texture growth into
    unpainted blind angles (top caps, undersides, crevices) before UV gutter dilation.
    """
    atlas = np.zeros((atlas_res, atlas_res, 3), dtype=np.float32)
    valid = np.zeros((atlas_res, atlas_res), dtype=bool)
    painted = np.zeros((atlas_res, atlas_res), dtype=bool)
    best_score = np.full((atlas_res, atlas_res), -1e9, dtype=np.float32)
    wp_map = np.zeros((atlas_res, atlas_res, 3), dtype=np.float32)
    wn_map = np.zeros((atlas_res, atlas_res, 3), dtype=np.float32)
    part_zone_map = np.full((atlas_res, atlas_res), -1, dtype=np.int32)
    zone_map = np.full((atlas_res, atlas_res), -1, dtype=np.int32)

    # Pre-unpack view structs for tight inner loop
    vlist = []
    for vname, vd in views_data.items():
        vlist.append((
            vname,
            np.array(vd["cam_pos"], dtype=np.float32),
            np.array(vd["right"], dtype=np.float32),
            np.array(vd["up"], dtype=np.float32),
            np.array(vd["fwd"], dtype=np.float32),
            float(vd["ortho_scale"]),
            vd["aligned_rgb"],   # (th, tw, 3) top-down
            vd["aligned_fg"],    # (th, tw) bool
        ))

    def sample_world_point(wp, wn, fallback_rgb):
        best_c = None
        best_w = -1.0
        best_facing = 0.0
        best_occ_c = None
        best_occ_w = -1.0

        wn_len = float(np.linalg.norm(wn))
        if wn_len > 1e-6:
            wn_u = wn / wn_len
        else:
            wn_u = np.array([0.0, -1.0, 0.0], dtype=np.float32)

        wp_v = Vector((float(wp[0]), float(wp[1]), float(wp[2])))
        wn_v = Vector((float(wn_u[0]), float(wn_u[1]), float(wn_u[2])))

        for _, cam_pos, v_right, v_up, v_fwd, oscale, rgb_img, fg_mask in vlist:
            # Camera looks along v_fwd; surface faces camera when dot(wn, -v_fwd) > 0
            facing = float(np.dot(wn_u, -v_fwd))
            if facing <= 0.14:
                continue

            rel = wp - cam_pos
            u_cam = float(np.dot(rel, v_right)) / oscale + 0.5
            v_cam = 0.5 - float(np.dot(rel, v_up)) / oscale  # top-down image row
            if u_cam < 0.0 or u_cam >= 1.0 or v_cam < 0.0 or v_cam >= 1.0:
                continue

            th, tw, _ = rgb_img.shape
            ix = min(tw - 1, max(0, int(round(u_cam * (tw - 1)))))
            iy = min(th - 1, max(0, int(round(v_cam * (th - 1)))))
            col = rgb_img[iy, ix]
            is_fg = bool(fg_mask[iy, ix])

            # Raycast toward camera (-v_fwd) to check self-occlusion
            ray_dir = Vector((float(-v_fwd[0]), float(-v_fwd[1]), float(-v_fwd[2])))
            ray_orig = wp_v + wn_v * 0.004 + ray_dir * 0.002
            hit_loc, _, _, hit_dist = bvh.ray_cast(ray_orig, ray_dir, 10.0)
            unoccluded = (hit_loc is None) or (hit_dist > 10.0)

            w = (facing ** 3) * (1.0 if is_fg else 0.15)
            if unoccluded and is_fg:
                if w > best_w:
                    best_w = w
                    best_c = col
                    best_facing = facing
            else:
                if is_fg and w > best_occ_w:
                    best_occ_w = w
                    best_occ_c = col

        if best_c is not None:
            return best_c, best_w + 10.0, True, wn_u
        if best_occ_c is not None:
            # Occluded crevice: mark unpainted so 3D scripted growth fills cleanly with zone-locked shade
            return best_occ_c * 0.65 + fallback_rgb * 0.15, best_occ_w, False, wn_u
        # Blind angle (e.g. top of head/shoulders/carapace) or hidden stump: mark unpainted for 3D growth
        return fallback_rgb * 0.85, 0.0, False, wn_u

    # Rasterize every triangle in UV space (top-down image coordinates: y = (1 - v_blender) * (res - 1))
    total_tris = sum(len(r["indices"]) // 3 for r in mesh_records)
    print(f"[bake-paint] Rasterizing {total_tris} tris into {atlas_res}x{atlas_res} pixel-art atlas...")

    for mi, rec in enumerate(mesh_records):
        pos_b = rec["pos_b"]
        nrm_b = rec["nrm_b"]
        uvs = rec["uv_blender"]
        pids = rec["part_ids"]
        orig_uv = rec["orig_uv"]
        idx = rec["indices"]
        fb_arr = fallback_colors[mi]
        n_tris = len(idx) // 3

        # Derive integer LUT zone index (0..15) per vertex from original 16x1 LUT U coord
        if orig_uv is not None:
            z_ids = np.clip(np.floor(orig_uv[:, 0] * 16.0).astype(np.int32), 0, 15)
        else:
            z_ids = np.zeros(len(pos_b), dtype=np.int32)

        for t in range(n_tris):
            i0, i1, i2 = int(idx[3 * t]), int(idx[3 * t + 1]), int(idx[3 * t + 2])
            p0, p1, p2 = pos_b[i0], pos_b[i1], pos_b[i2]
            n0, n1, n2 = nrm_b[i0], nrm_b[i1], nrm_b[i2]
            pid = int(round(float(pids[i0])))
            zid = int(z_ids[i0])
            pz_key = mi * 100000 + pid * 32 + zid
            zn_key = mi * 32 + zid

            # UV -> pixel coords (row 0 = top -> v_blender = 1.0)
            x0, y0 = uvs[i0, 0] * (atlas_res - 1), (1.0 - uvs[i0, 1]) * (atlas_res - 1)
            x1, y1 = uvs[i1, 0] * (atlas_res - 1), (1.0 - uvs[i1, 1]) * (atlas_res - 1)
            x2, y2 = uvs[i2, 0] * (atlas_res - 1), (1.0 - uvs[i2, 1]) * (atlas_res - 1)

            min_x = max(0, int(math.floor(min(x0, x1, x2))))
            max_x = min(atlas_res - 1, int(math.ceil(max(x0, x1, x2))))
            min_y = max(0, int(math.floor(min(y0, y1, y2))))
            max_y = min(atlas_res - 1, int(math.ceil(max(y0, y1, y2))))

            denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            fb_tri = (fb_arr[i0] + fb_arr[i1] + fb_arr[i2]) / 3.0

            def write_texel(py_i, px_i, wp_i, wn_i):
                col, sc, is_p, wn_u = sample_world_point(wp_i, wn_i, fb_tri)
                if sc >= best_score[py_i, px_i]:
                    atlas[py_i, px_i] = col
                    valid[py_i, px_i] = True
                    painted[py_i, px_i] = is_p
                    best_score[py_i, px_i] = sc
                    wp_map[py_i, px_i] = wp_i
                    wn_map[py_i, px_i] = wn_u
                    part_zone_map[py_i, px_i] = pz_key
                    zone_map[py_i, px_i] = zn_key

            if abs(denom) < 1e-8:
                cx = min(atlas_res - 1, max(0, int(round((x0 + x1 + x2) / 3.0))))
                cy = min(atlas_res - 1, max(0, int(round((y0 + y1 + y2) / 3.0))))
                write_texel(cy, cx, (p0 + p1 + p2) / 3.0, (n0 + n1 + n2) / 3.0)
                continue

            inv_denom = 1.0 / denom
            wrote_any = False
            for py in range(min_y, max_y + 1):
                for px in range(min_x, max_x + 1):
                    w0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) * inv_denom
                    w1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) * inv_denom
                    w2 = 1.0 - w0 - w1
                    if w0 >= -0.05 and w1 >= -0.05 and w2 >= -0.05:
                        c0, c1, c2 = max(0.0, w0), max(0.0, w1), max(0.0, w2)
                        cs = c0 + c1 + c2
                        c0, c1, c2 = c0 / cs, c1 / cs, c2 / cs
                        wp = p0 * c0 + p1 * c1 + p2 * c2
                        wn = n0 * c0 + n1 * c1 + n2 * c2
                        write_texel(py, px, wp, wn)
                        wrote_any = True

            if not wrote_any:
                cx = min(atlas_res - 1, max(0, int(round((x0 + x1 + x2) / 3.0))))
                cy = min(atlas_res - 1, max(0, int(round((y0 + y1 + y2) / 3.0))))
                write_texel(cy, cx, (p0 + p1 + p2) / 3.0, (n0 + n1 + n2) / 3.0)

    coverage = 100.0 * float(valid.sum()) / float(atlas_res * atlas_res)
    painted_pct = 100.0 * float(painted.sum()) / max(1.0, float(valid.sum()))
    atlas, n_grown = synthesize_unpainted_texels(atlas, valid, painted, wp_map, wn_map, part_zone_map, zone_map)
    print(f"[bake-paint] UV coverage: {coverage:.1f}% | direct NB3 paint: {painted_pct:.1f}% | 3D scripted growth filled: {n_grown} texels -> dilating gutters...")

    # Build crisp per-zone RGBA mask (R=primaryArmor/zone0, G=secondaryTrim/zone1, B=frameJoints/zone2-3, A=emissive/mesh1)
    # and normalized neutral grayscale value/detail map for runtime squad recoloring!
    mask_rgba = np.zeros((atlas_res, atlas_res, 4), dtype=np.float32)
    val_map = np.full((atlas_res, atlas_res), 0.72, dtype=np.float32)

    lum = atlas[..., 0] * 0.299 + atlas[..., 1] * 0.587 + atlas[..., 2] * 0.114
    z_only = np.where(zone_map >= 0, zone_map % 32, -1)
    m_only = np.where(zone_map >= 0, zone_map // 32, -1)

    # Assign zone channels strictly on valid mesh texels
    is_emissive = valid & ((m_only == 1) | (z_only >= 8))
    is_primary  = valid & (~is_emissive) & (z_only == 0)
    is_second   = valid & (~is_emissive) & (z_only == 1)
    is_joints   = valid & (~is_emissive) & (~is_primary) & (~is_second)

    mask_rgba[is_primary, 0] = 1.0
    mask_rgba[is_second, 1] = 1.0
    mask_rgba[is_joints, 2] = 1.0
    mask_rgba[is_emissive, 3] = 1.0

    # Normalize each zone's luminance cleanly around 0.72 (0.82 for emissive) so painted panel seams,
    # rivets, scuffs, and highlight bevels transfer identically onto ANY player-chosen color!
    for zmask, target_mid in [(is_primary, 0.72), (is_second, 0.72), (is_joints, 0.72), (is_emissive, 0.82)]:
        if int(zmask.sum()) > 16:
            z_lums = lum[zmask]
            med = float(np.median(z_lums))
            if med > 1e-4:
                # Preserve pixel-art contrast ratio while centering zone median at target_mid
                norm = np.clip((z_lums / med) * target_mid, 0.08, 1.0)
                val_map[zmask] = norm

    # Dilate color atlas, grayscale value map, and zone mask identically so UV gutters match 100%
    atlas, _ = dilate_atlas(atlas, valid, passes=10)
    val_rgb = np.repeat(val_map[..., None], 3, axis=-1)
    val_rgb, _ = dilate_atlas(val_rgb, valid, passes=10)
    # Dilate mask with nearest-neighbor (argmax after dilation keeps crisp binary zone channels)
    m_rgb, _ = dilate_atlas(mask_rgba[..., :3], valid, passes=10)
    m_a, _ = dilate_atlas(np.repeat(mask_rgba[..., 3:4], 3, axis=-1), valid, passes=10)
    m_full = np.concatenate([m_rgb, m_a[..., :1]], axis=-1)
    # Snap each dilated pixel cleanly to its dominant zone so gutters never mix zones
    dom = np.argmax(m_full, axis=-1)
    mask_clean = np.zeros_like(mask_rgba)
    for ch in range(4):
        mask_clean[..., ch] = (dom == ch).astype(np.float32)

    return atlas, val_rgb[..., 0], mask_clean


def extract_lut_fallback_colors(gltf, bin_data, mesh_records, tmp_dir):
    """Sample each vertex's original parabot LUT base color as fallback for hidden stumps."""
    fallback = []
    lut_rgb = None
    try:
        img0 = gltf["images"][0]
        bv = gltf["bufferViews"][img0["bufferView"]]
        off = bv.get("byteOffset", 0)
        png_bytes = bytes(bin_data[off:off + bv["byteLength"]])
        tmp_lut = os.path.join(tmp_dir, "_tmp_lut.png")
        with open(tmp_lut, "wb") as f:
            f.write(png_bytes)
        lut_rgba = load_image_rgba(tmp_lut)
        lut_rgb = lut_rgba[0, :, :3]  # (W, 3)
        os.remove(tmp_lut)
    except Exception:
        lut_rgb = None

    for mi, rec in enumerate(mesh_records):
        n = len(rec["pos_b"])
        cols = np.full((n, 3), [0.22, 0.25, 0.27], dtype=np.float32)
        if rec["name"] == "parabot_emissive":
            cols[:] = np.array([1.0, 0.65, 0.14], dtype=np.float32)
        elif lut_rgb is not None and rec["orig_uv"] is not None:
            w = lut_rgb.shape[0]
            ix = np.clip(np.round(rec["orig_uv"][:, 0] * (w - 1)).astype(np.int32), 0, w - 1)
            cols = lut_rgb[ix].copy()
        fallback.append(cols)
    return fallback


def patch_glb_in_place(raw_glb_path, out_glb_path, mesh_records, atlas_png_path, roughness, metallic, emissive_strength):
    """
    Patch raw parabot GLB in place:
      - Update TEXCOORD_0 on parabot_opaque and parabot_emissive (v_gltf = 1 - v_blender)
      - Embed our crisp nearest-neighbor pixel-art PNG atlas
      - Configure parabot_opaque_lut with NEAREST sampler, matte-retro roughness/metallic
      - Configure parabot_emissive_mat with the same NEAREST pixel-art atlas as baseColor + emissiveTexture
      - Preserve 100% of positions, normals, JOINTS_0, WEIGHTS_0, _PARABOT_PART_ID, animations, skins!
    """
    gltf, bin_data = read_glb(raw_glb_path)

    # 1. Patch TEXCOORD_0 for each target mesh
    for rec in mesh_records:
        mi = rec["gltf_mesh_idx"]
        prim = gltf["meshes"][mi]["primitives"][0]
        uv_acc = prim["attributes"]["TEXCOORD_0"]
        uv_gltf = rec["uv_blender"].copy()
        uv_gltf[:, 1] = 1.0 - uv_gltf[:, 1]  # Blender bottom-up -> glTF top-down
        write_accessor_np(gltf, bin_data, uv_acc, uv_gltf.astype(np.float32))

    # 2. Append new PNG atlas bytes to BIN chunk (4-byte aligned) and create bufferView
    with open(atlas_png_path, "rb") as f:
        png_bytes = f.read()

    while len(bin_data) % 4 != 0:
        bin_data.append(0)
    new_bv_offset = len(bin_data)
    bin_data.extend(png_bytes)

    new_bv_idx = len(gltf["bufferViews"])
    gltf["bufferViews"].append({
        "buffer": 0,
        "byteOffset": new_bv_offset,
        "byteLength": len(png_bytes),
    })

    # Ensure NEAREST sampler exists (index 0 in parabot GLBs is already NEAREST)
    samplers = gltf.setdefault("samplers", [])
    nearest_sampler_idx = None
    for si, s in enumerate(samplers):
        if s.get("magFilter") == 9728 and s.get("minFilter") == 9728:
            nearest_sampler_idx = si
            break
    if nearest_sampler_idx is None:
        nearest_sampler_idx = len(samplers)
        samplers.append({"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071})

    # Replace image 0 (or append new image) and wire textures
    images = gltf.setdefault("images", [])
    atlas_img_idx = len(images)
    images.append({
        "name": "parabot_pixel3d_atlas",
        "mimeType": "image/png",
        "bufferView": new_bv_idx,
    })

    textures = gltf.setdefault("textures", [])
    atlas_tex_idx = len(textures)
    textures.append({
        "name": "parabot_pixel3d_atlas_tex",
        "sampler": nearest_sampler_idx,
        "source": atlas_img_idx,
    })

    # 3. Update materials
    for mat in gltf.get("materials", []):
        mname = mat.get("name", "")
        pbr = mat.setdefault("pbrMetallicRoughness", {})
        if "opaque" in mname:
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
            pbr["baseColorTexture"] = {"index": atlas_tex_idx}
            pbr.pop("metallicRoughnessTexture", None)
            pbr["roughnessFactor"] = float(roughness)
            pbr["metallicFactor"] = float(metallic)
        elif "emissive" in mname:
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
            pbr["baseColorTexture"] = {"index": atlas_tex_idx}
            pbr["roughnessFactor"] = 0.28
            pbr["metallicFactor"] = 0.05
            mat["emissiveFactor"] = [1.0, 1.0, 1.0]
            mat["emissiveTexture"] = {"index": atlas_tex_idx}
            mat.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {
                "emissiveStrength": float(emissive_strength)
            }

    write_glb(out_glb_path, gltf, bin_data)
    print(f"[bake-paint] Patched GLB written -> {out_glb_path} ({os.path.getsize(out_glb_path):,} bytes)")


# ---------------------------------------------------------------------------
# Turntable Proof Renderer (re-imports the FINAL patched GLB to prove it!)
# ---------------------------------------------------------------------------

def render_turntable_proof(glb_path, proof_path, tile_px=512):
    clear_scene()
    _, meshes = import_parabot_glb(glb_path)
    if not meshes:
        raise RuntimeError(f"No meshes in proof GLB {glb_path}")

    # Enforce Closest interpolation in Blender Cycles preview so proof matches runtime NEAREST
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                node.interpolation = "Closest"

    _, _, center, extent = compute_world_bounds(meshes)
    span = max(extent.x, extent.y, extent.z)
    dist = span * 1.65

    scene = bpy.context.scene
    # Dark neutral studio backdrop like Patch's astronaut reference (#383838)
    setup_render_engine(scene, samples=32, bg_rgb=(0.22, 0.22, 0.22), transparent=False)
    add_studio_lights(center, span, bright=True)

    scene.render.resolution_x = tile_px
    scene.render.resolution_y = tile_px
    scene.render.resolution_percentage = 100

    # 4 angles: Front 3/4 Left, High Overhead Top-Down, Back 3/4 Right, Close-Up Hero Bust
    proof_views = [
        ("front_34_l",   0, 0, Vector((-0.62, -0.82, 0.24)), 44.0, center, dist),
        ("top_overhead", 1, 0, Vector(( 0.08, -0.45, 0.92)), 48.0, center + Vector((0.0, 0.0, extent.z * 0.22)), span * 1.15),
        ("back_34",      0, 1, Vector(( 0.65,  0.80, 0.26)), 44.0, center, dist),
        ("hero_bust",    1, 1, Vector((-0.48, -0.88, 0.14)), 55.0, center + Vector((0.0, 0.0, extent.z * 0.20)), span * 1.05),
    ]

    sheet = np.zeros((tile_px * 2, tile_px * 2, 4), dtype=np.float32)
    tmp_path = proof_path + ".tile.png"

    for vname, col, row, dir_vec, lens_mm, target, vdist in proof_views:
        cam_data = bpy.data.cameras.new(f"ProofCam_{vname}")
        cam_data.type = "PERSP"
        cam_data.lens = lens_mm
        cam_obj = bpy.data.objects.new(f"ProofCam_{vname}", cam_data)
        bpy.context.collection.objects.link(cam_obj)
        cam_obj.location = target + dir_vec.normalized() * vdist
        look = (target - cam_obj.location).normalized()
        cam_obj.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_obj
        scene.render.filepath = os.path.abspath(tmp_path)
        bpy.ops.render.render(write_still=True)

        rgba = load_image_rgba(tmp_path)
        y0, y1 = row * tile_px, (row + 1) * tile_px
        x0, x1 = col * tile_px, (col + 1) * tile_px
        sheet[y0:y1, x0:x1] = rgba
        bpy.data.objects.remove(cam_obj, do_unlink=True)

    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    save_image_rgba(proof_path, sheet)
    print(f"[proof] Wrote 4-angle turntable proof -> {proof_path}")


def mode_bake_paint(args):
    meta_path = os.path.join(args.work_dir, f"{args.name}_ortho.json")
    alpha_path = os.path.join(args.work_dir, f"{args.name}_clay_alpha.png")
    with open(meta_path) as f:
        meta = json.load(f)

    tile_px = int(meta["tile_px"])
    alpha_sheet = load_image_rgba(alpha_path)[..., 0]
    paint_sheet = load_image_rgba(args.painted)
    ph, pw, _ = paint_sheet.shape
    ptile_h, ptile_w = ph // 2, pw // 2

    # 1. Per-quadrant silhouette bbox alignment
    aligned_sheet = np.zeros((tile_px * 2, tile_px * 2, 4), dtype=np.float32)
    aligned_sheet[..., 3] = 1.0
    views_data = {}

    for vname, vinfo in meta["views"].items():
        col, row = int(vinfo["col"]), int(vinfo["row"])
        ay0, ay1 = row * tile_px, (row + 1) * tile_px
        ax0, ax1 = col * tile_px, (col + 1) * tile_px
        py0, py1 = row * ptile_h, (row + 1) * ptile_h
        px0, px1 = col * ptile_w, (col + 1) * ptile_w

        clay_a = alpha_sheet[ay0:ay1, ax0:ax1]
        p_tile = paint_sheet[py0:py1, px0:px1]
        aligned_rgb, _, aligned_fg = align_painted_quadrant(p_tile, clay_a)
        aligned_sheet[ay0:ay1, ax0:ax1, :3] = aligned_rgb

        vd = dict(vinfo)
        vd["aligned_rgb"] = aligned_rgb
        vd["aligned_fg"] = aligned_fg
        views_data[vname] = vd

    aligned_path = os.path.join(args.work_dir, f"{args.name}_painted_aligned.png")
    save_image_rgba(aligned_path, aligned_sheet)
    print(f"[bake-paint] Saved aligned 4-view sheet -> {aligned_path}")

    # 2. Read raw GLB vertex data for parabot_opaque + parabot_emissive
    gltf, bin_data = read_glb(args.glb)
    mesh_records = []
    for mi, m in enumerate(gltf["meshes"]):
        mname = m.get("name", "")
        if not mname.startswith("parabot_"):
            continue
        prim = m["primitives"][0]
        attrs = prim["attributes"]
        pos_g = read_accessor_np(gltf, bin_data, attrs["POSITION"])
        nrm_g = read_accessor_np(gltf, bin_data, attrs["NORMAL"])
        pids = read_accessor_np(gltf, bin_data, attrs["_PARABOT_PART_ID"])
        orig_uv = read_accessor_np(gltf, bin_data, attrs["TEXCOORD_0"]) if "TEXCOORD_0" in attrs else None
        idx = read_accessor_np(gltf, bin_data, prim["indices"])
        mesh_records.append({
            "gltf_mesh_idx": mi,
            "name": mname,
            "pos_b": gltf_to_blender_coords(pos_g),
            "nrm_b": gltf_to_blender_coords(nrm_g),
            "part_ids": pids,
            "orig_uv": orig_uv,
            "indices": idx,
        })

    fallback_colors = extract_lut_fallback_colors(gltf, bin_data, mesh_records, args.work_dir)

    # 3. Clean contiguous UV unwrap in Blender preserving exact vertex order
    clear_scene()
    unwrap_combined_meshes_preserving_order(mesh_records)

    # 4. Build world-space BVHTree across all robot triangles for occlusion raycasting
    all_verts = []
    all_polys = []
    v_off = 0
    for rec in mesh_records:
        pos_b = rec["pos_b"]
        idx = rec["indices"]
        all_verts.extend([(float(p[0]), float(p[1]), float(p[2])) for p in pos_b])
        n_tris = len(idx) // 3
        for t in range(n_tris):
            all_polys.append((v_off + int(idx[3 * t]), v_off + int(idx[3 * t + 1]), v_off + int(idx[3 * t + 2])))
        v_off += len(pos_b)
    bvh = BVHTree.FromPolygons(all_verts, all_polys)

    # 5. Back-project crisp nearest-neighbor pixel-art atlas (+ neutral grayscale value & RGBA zone mask)
    atlas_rgb, value_gray, mask_rgba = bake_pixel_art_atlas(mesh_records, views_data, bvh, args.res, fallback_colors)
    atlas_rgba = np.ones((args.res, args.res, 4), dtype=np.float32)
    atlas_rgba[..., :3] = atlas_rgb
    atlas_path = os.path.join(args.work_dir, f"{args.name}_atlas_{args.res}.png")
    save_image_rgba(atlas_path, atlas_rgba)
    print(f"[bake-paint] Saved pixel-art atlas -> {atlas_path}")

    if args.export_recolor_dir:
        os.makedirs(args.export_recolor_dir, exist_ok=True)
        out_base = os.path.splitext(os.path.basename(args.out_glb or args.name))[0]
        val_rgba = np.ones((args.res, args.res, 4), dtype=np.float32)
        val_rgba[..., 0] = value_gray
        val_rgba[..., 1] = value_gray
        val_rgba[..., 2] = value_gray
        val_path = os.path.join(args.export_recolor_dir, f"{out_base}_value.png")
        mask_path = os.path.join(args.export_recolor_dir, f"{out_base}_mask.png")
        save_image_rgba(val_path, val_rgba)
        save_image_rgba(mask_path, mask_rgba)
        print(f"[bake-paint] Saved recolorable pack -> {val_path} + {mask_path}")

    # 6. Patch raw GLB in place
    out_glb = args.out_glb or os.path.join(args.work_dir, f"{args.name}_pixel3d.glb")
    patch_glb_in_place(
        args.glb, out_glb, mesh_records, atlas_path,
        roughness=args.roughness,
        metallic=args.metallic,
        emissive_strength=args.emissive_strength,
    )

    # 7. Render 4-angle turntable proof from the freshly patched GLB
    if args.proof:
        render_turntable_proof(out_glb, args.proof, tile_px=512)


def _hex_to_srgb_vec(hex_str):
    h = hex_str.lstrip("#")
    return np.array([int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0], dtype=np.float32)


def compose_recolored_atlas(value_gray, mask_rgba, palette_hex):
    """
    Runtime-equivalent zone-masked pixel-art palette compositor:
      tint = R*primary + G*secondary + B*joints + A*emissive
      V <= 0.72: tint * (V / 0.72)  (rich shadow seams, rivets, and battle scuffs)
      V >  0.72: lift toward bright highlight so dark armors still have crisp pixel bevels!
    """
    c_pri = _hex_to_srgb_vec(palette_hex["primary"])
    c_sec = _hex_to_srgb_vec(palette_hex["secondary"])
    c_jnt = _hex_to_srgb_vec(palette_hex["joints"])
    c_emi = _hex_to_srgb_vec(palette_hex["emissive"])

    tint = (
        mask_rgba[..., 0:1] * c_pri[None, None, :]
        + mask_rgba[..., 1:2] * c_sec[None, None, :]
        + mask_rgba[..., 2:3] * c_jnt[None, None, :]
        + mask_rgba[..., 3:4] * c_emi[None, None, :]
    )
    v = value_gray[..., None]
    is_em = mask_rgba[..., 3:4] > 0.5
    mid = np.where(is_em, 0.82, 0.72)
    out = np.where(
        v <= mid,
        tint * (v / np.maximum(1e-4, mid)),
        tint + (1.0 - tint) * ((v - mid) / np.maximum(1e-4, 1.0 - mid)) * 0.62,
    )
    return np.clip(out, 0.0, 1.0)


def mode_palette_demo(args):
    """Render a 2x2 live palette-swap proof from ONE grayscale value + zone mask pack."""
    out_base = os.path.splitext(os.path.basename(args.glb))[0]
    val_path = os.path.join(args.work_dir, f"{out_base}_value.png")
    mask_path = os.path.join(args.work_dir, f"{out_base}_mask.png")
    val_gray = load_image_rgba(val_path)[..., 0]
    mask_rgba = load_image_rgba(mask_path)

    palettes = [
        ("olive_marine",   {"primary": "#5f6e44", "secondary": "#384034", "joints": "#454b52", "emissive": "#ffaa22"}),
        ("hazard_siege",   {"primary": "#d69422", "secondary": "#2c3138", "joints": "#424852", "emissive": "#44ff99"}),
        ("cobalt_medic",   {"primary": "#2f62ab", "secondary": "#dce2e8", "joints": "#404852", "emissive": "#3ee8ff"}),
        ("crimson_recon",  {"primary": "#9c302c", "secondary": "#2a3038", "joints": "#4a5058", "emissive": "#ff8c24"}),
    ]

    tile_px = 512
    sheet = np.zeros((tile_px * 2, tile_px * 2, 4), dtype=np.float32)

    for idx, (pname, pal) in enumerate(palettes):
        col, row = idx % 2, idx // 2
        recol_rgb = compose_recolored_atlas(val_gray, mask_rgba, pal)
        recol_rgba = np.ones((val_gray.shape[0], val_gray.shape[1], 4), dtype=np.float32)
        recol_rgba[..., :3] = recol_rgb
        tmp_atlas = os.path.join(args.out_dir, f"_pal_{pname}_atlas.png")
        save_image_rgba(tmp_atlas, recol_rgba)

        # Load the ALREADY-UV-mapped GLB and swap ONLY its embedded image to prove runtime tinting!
        clear_scene()
        _, meshes = import_parabot_glb(args.glb)
        img = bpy.data.images.load(os.path.abspath(tmp_atlas), check_existing=False)
        for mat in bpy.data.materials:
            if not mat.use_nodes:
                continue
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.image = img
                    node.interpolation = "Closest"

        _, _, center, extent = compute_world_bounds(meshes)
        span = max(extent.x, extent.y, extent.z)
        scene = bpy.context.scene
        setup_render_engine(scene, samples=28, bg_rgb=(0.22, 0.22, 0.22), transparent=False)
        add_studio_lights(center, span, bright=True)
        scene.render.resolution_x = tile_px
        scene.render.resolution_y = tile_px
        scene.render.resolution_percentage = 100

        cam_data = bpy.data.cameras.new(f"PalCam_{pname}")
        cam_data.type = "PERSP"
        cam_data.lens = 46.0
        cam_obj = bpy.data.objects.new(f"PalCam_{pname}", cam_data)
        bpy.context.collection.objects.link(cam_obj)
        cam_obj.location = center + Vector((-0.55, -0.84, 0.22)).normalized() * (span * 1.48)
        cam_obj.rotation_euler = (center - cam_obj.location).normalized().to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_obj

        tmp_tile = os.path.join(args.out_dir, f"_pal_{pname}_tile.png")
        scene.render.filepath = os.path.abspath(tmp_tile)
        bpy.ops.render.render(write_still=True)
        rgba = load_image_rgba(tmp_tile)
        sheet[row * tile_px:(row + 1) * tile_px, col * tile_px:(col + 1) * tile_px] = rgba
        os.remove(tmp_tile)
        os.remove(tmp_atlas)

    proof_out = args.proof or os.path.join(args.out_dir, f"{out_base}_palette_demo.png")
    save_image_rgba(proof_out, sheet)
    print(f"[palette-demo] Wrote 4-scheme runtime recolor proof -> {proof_out}")


def main():
    args = parse_args()
    if args.mode == "render-clay":
        mode_render_clay(args)
    elif args.mode == "bake-paint":
        mode_bake_paint(args)
    elif args.mode == "render-proof":
        render_turntable_proof(args.glb, args.proof, tile_px=512)
    elif args.mode == "palette-demo":
        mode_palette_demo(args)


if __name__ == "__main__":
    main()
