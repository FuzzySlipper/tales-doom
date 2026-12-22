#!/usr/bin/env python3
"""
Held Weapon + Nano Banana 3 4-View Pixel-Art-in-3D Texture Baker
================================================================
Renders 2x2 orthographic clay sheets (left, right, top, bottom — ideal for long
horizontal guns & melee weapons!), aligns the Nano Banana 3 4-view painted sheet,
unwraps cleanly, back-projects a crisp NEAREST 256x256 pixel-art atlas WITH 3D
world-space scripted pixel-art growth (zone-partitioned so blind muzzle/butt faces
never have flat bald spots!), exports a clean 2-draw-call GLB (opaque + emissive),
and renders a 4-angle turntable proof PNG.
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

# Import shared alignment, dilation, 3D scripted growth, and lighting helpers from nb3_paint_parabot
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)
import nb3_paint_parabot as pbp


# 2x2 ortho layout tuned for horizontal held weapons (-Y forward muzzle, +Z top rail)
WEAPON_VIEWS = [
    ("left",   0, 0, Vector((-1.0,  0.0,  0.0)), Vector((0.0,  0.0, 1.0))),
    ("right",  1, 0, Vector(( 1.0,  0.0,  0.0)), Vector((0.0,  0.0, 1.0))),
    ("top",    0, 1, Vector(( 0.0,  0.0,  1.0)), Vector((0.0, -1.0, 0.0))),
    ("bottom", 1, 1, Vector(( 0.0,  0.0, -1.0)), Vector((0.0,  1.0, 0.0))),
]


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=["render-clay", "bake-paint"])
    p.add_argument("--glb", required=True)
    p.add_argument("--out-dir", default=".")
    p.add_argument("--work-dir", default=".")
    p.add_argument("--name", default="weapon")
    p.add_argument("--tile", type=int, default=512)
    p.add_argument("--painted", default="")
    p.add_argument("--out-glb", default="")
    p.add_argument("--proof", default="")
    p.add_argument("--res", type=int, default=256)
    return p.parse_args(argv)


def import_weapon_meshes(glb_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(glb_path))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    # Apply transforms so all vertex coords are in canonical held world space
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
    if meshes:
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.view_layer.update()
    return meshes


def add_weapon_lights(center, span):
    """Distance-compensated studio lighting so 0.30m pistols and 0.90m rifles expose identically."""
    scale_e = max(0.02, (span / 1.8) ** 2)
    def add_area(name, offset, energy, size, color=(1.0, 1.0, 1.0)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy * scale_e
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = center + Vector(offset) * span
        lo.rotation_euler = (center - lo.location).normalized().to_track_quat("-Z", "Y").to_euler()
    add_area("KeyL", (-1.4, -2.0, 1.3), 175.0, span * 1.4, (1.0, 0.98, 0.95))
    add_area("FillR", (1.6, -1.6, 0.7), 120.0, span * 1.6, (0.94, 0.97, 1.0))
    add_area("BackKey", (1.2, 2.0, 1.2), 155.0, span * 1.5, (1.0, 0.99, 0.97))
    add_area("BackFill", (-1.4, 1.8, 0.6), 110.0, span * 1.6, (0.95, 0.97, 1.0))
    add_area("TopFill", (0.0, 0.0, 2.5), 95.0, span * 1.8, (1.0, 1.0, 1.0))
    add_area("BotFill", (0.0, 0.0, -2.5), 85.0, span * 1.8, (0.96, 0.97, 1.0))


def mode_render_clay(args):
    os.makedirs(args.out_dir, exist_ok=True)
    meshes = import_weapon_meshes(args.glb)
    if not meshes:
        raise RuntimeError(f"No meshes in {args.glb}")

    _, _, center, extent = pbp.compute_world_bounds(meshes)
    span = max(extent.x, extent.y, extent.z)
    ortho_scale = span * 1.16
    dist = span * 3.0

    scene = bpy.context.scene
    pbp.setup_render_engine(scene, samples=24, bg_rgb=(0.847, 0.847, 0.847), transparent=True)
    add_weapon_lights(center, span)

    tile = args.tile
    scene.render.resolution_x = tile
    scene.render.resolution_y = tile
    scene.render.resolution_percentage = 100

    sheet_rgb = np.full((tile * 2, tile * 2, 4), [0.847, 0.847, 0.847, 1.0], dtype=np.float32)
    sheet_alpha = np.zeros((tile * 2, tile * 2, 4), dtype=np.float32)
    sheet_alpha[..., 3] = 1.0

    views_meta = {}
    tmp_tile = os.path.join(args.out_dir, f"_{args.name}_tile_tmp.png")
    for vname, col, row, cam_dir, up_hint in WEAPON_VIEWS:
        cam_obj, vinfo = pbp.make_ortho_camera(f"Cam_{vname}", center, cam_dir, ortho_scale, dist, up_hint=up_hint)
        scene.camera = cam_obj
        scene.render.filepath = os.path.abspath(tmp_tile)
        bpy.ops.render.render(write_still=True)

        rgba = pbp.load_image_rgba(tmp_tile)
        a = rgba[..., 3:4]
        bg = np.array([0.847, 0.847, 0.847], dtype=np.float32)
        comp = rgba[..., :3] * a + bg * (1.0 - a)

        y0, y1 = row * tile, (row + 1) * tile
        x0, x1 = col * tile, (col + 1) * tile
        sheet_rgb[y0:y1, x0:x1, :3] = comp
        sheet_rgb[y0:y1, x0:x1, 3] = 1.0
        sheet_alpha[y0:y1, x0:x1, :3] = a
        sheet_alpha[y0:y1, x0:x1, 3] = 1.0

        vinfo["col"] = col
        vinfo["row"] = row
        views_meta[vname] = vinfo
        bpy.data.objects.remove(cam_obj, do_unlink=True)

    if os.path.exists(tmp_tile):
        os.remove(tmp_tile)

    clay_path = os.path.join(args.out_dir, f"{args.name}_clay_4view.png")
    alpha_path = os.path.join(args.out_dir, f"{args.name}_clay_alpha.png")
    meta_path = os.path.join(args.out_dir, f"{args.name}_ortho.json")
    pbp.save_image_rgba(clay_path, sheet_rgb)
    pbp.save_image_rgba(alpha_path, sheet_alpha)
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
    print(f"[weapon-clay] Wrote {clay_path}")


def patch_nearest_sampler_in_glb(glb_path):
    """Force NEAREST (9728) magFilter/minFilter on all samplers inside exported weapon GLB."""
    gltf, bin_data = pbp.read_glb(glb_path)
    for s in gltf.get("samplers", []):
        s["magFilter"] = 9728
        s["minFilter"] = 9728
    pbp.write_glb(glb_path, gltf, bin_data)


def render_weapon_proof(glb_path, proof_path, tile_px=512):
    meshes = import_weapon_meshes(glb_path)
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type == "TEX_IMAGE":
                node.interpolation = "Closest"

    _, _, center, extent = pbp.compute_world_bounds(meshes)
    span = max(extent.x, extent.y, extent.z)
    dist = span * 1.48

    scene = bpy.context.scene
    pbp.setup_render_engine(scene, samples=32, bg_rgb=(0.22, 0.22, 0.22), transparent=False)
    add_weapon_lights(center, span)
    scene.render.resolution_x = tile_px
    scene.render.resolution_y = tile_px
    scene.render.resolution_percentage = 100

    # 4 crisp hero angles for held weapon inspection
    proof_views = [
        ("hero_l",  0, 0, Vector((-0.86, -0.42,  0.28)), 48.0),
        ("hero_r",  1, 0, Vector(( 0.86, -0.42,  0.28)), 48.0),
        ("top_34",  0, 1, Vector((-0.45, -0.35,  0.88)), 48.0),
        ("rear_34", 1, 1, Vector(( 0.72,  0.65,  0.24)), 48.0),
    ]
    sheet = np.zeros((tile_px * 2, tile_px * 2, 4), dtype=np.float32)
    tmp_path = proof_path + ".tile.png"

    for vname, col, row, dvec, lens in proof_views:
        cam_data = bpy.data.cameras.new(f"WProof_{vname}")
        cam_data.type = "PERSP"
        cam_data.lens = lens
        cam_obj = bpy.data.objects.new(f"WProof_{vname}", cam_data)
        bpy.context.collection.objects.link(cam_obj)
        cam_obj.location = center + dvec.normalized() * dist
        cam_obj.rotation_euler = (center - cam_obj.location).normalized().to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_obj
        scene.render.filepath = os.path.abspath(tmp_path)
        bpy.ops.render.render(write_still=True)

        rgba = pbp.load_image_rgba(tmp_path)
        sheet[row * tile_px:(row + 1) * tile_px, col * tile_px:(col + 1) * tile_px] = rgba
        bpy.data.objects.remove(cam_obj, do_unlink=True)

    if os.path.exists(tmp_path):
        os.remove(tmp_path)
    pbp.save_image_rgba(proof_path, sheet)
    print(f"[weapon-proof] Wrote {proof_path}")


def mode_bake_paint(args):
    meta_path = os.path.join(args.work_dir, f"{args.name}_ortho.json")
    alpha_path = os.path.join(args.work_dir, f"{args.name}_clay_alpha.png")
    with open(meta_path) as f:
        meta = json.load(f)

    tile_px = int(meta["tile_px"])
    alpha_sheet = pbp.load_image_rgba(alpha_path)[..., 0]
    paint_sheet = pbp.load_image_rgba(args.painted)
    ph, pw, _ = paint_sheet.shape
    ptile_h, ptile_w = ph // 2, pw // 2

    views_data = {}
    for vname, vinfo in meta["views"].items():
        col, row = int(vinfo["col"]), int(vinfo["row"])
        clay_a = alpha_sheet[row * tile_px:(row + 1) * tile_px, col * tile_px:(col + 1) * tile_px]
        p_tile = paint_sheet[row * ptile_h:(row + 1) * ptile_h, col * ptile_w:(col + 1) * ptile_w]
        aligned_rgb, _, aligned_fg = pbp.align_painted_quadrant(p_tile, clay_a)
        # Erode silhouette foreground mask by 2px so neutral-gray backdrop anti-aliasing
        # at the outer silhouette rim never bleeds onto grazing rear/muzzle caps!
        eroded_fg = aligned_fg.copy()
        for _ in range(2):
            p = np.pad(eroded_fg, ((1, 1), (1, 1)), mode="constant", constant_values=False)
            eroded_fg = (
                p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
                & p[:-2, :-2] & p[:-2, 2:] & p[2:, :-2] & p[2:, 2:]
            )
        # Keep tiny thin parts (like knife edge or wire stock) from disappearing completely
        if int(eroded_fg.sum()) < max(16, int(aligned_fg.sum() * 0.25)):
            p = np.pad(aligned_fg, ((1, 1), (1, 1)), mode="constant", constant_values=False)
            eroded_fg = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
        vd = dict(vinfo)
        vd["aligned_rgb"] = aligned_rgb
        vd["aligned_fg"] = eroded_fg
        views_data[vname] = vd

    # Import all raw sub-meshes, merge into 2 clean buckets (opaque + emissive) while recording per-face zone ID!
    raw_meshes = import_weapon_meshes(args.glb)
    zone_ids_map = {}
    opaque_tris = []
    emissive_tris = []

    def get_zone_id(mat_name):
        if mat_name not in zone_ids_map:
            zone_ids_map[mat_name] = len(zone_ids_map)
        return zone_ids_map[mat_name]

    for o in raw_meshes:
        me = o.data
        me.calc_loop_triangles()
        mat_names = [m.name if m else "weapon_body" for m in me.materials] or ["weapon_body"]
        for lt in me.loop_triangles:
            mname = mat_names[lt.material_index] if lt.material_index < len(mat_names) else mat_names[0]
            zid = get_zone_id(mname)
            verts = [me.vertices[vi].co.copy() for vi in lt.vertices]
            nrm = lt.normal.copy()
            target = emissive_tris if "emissive" in mname.lower() else opaque_tris
            target.append((verts, nrm, zid))

    # Build combined mesh with 2 material slots (0=opaque, 1=emissive), weld within same zone for clean UVs!
    bm = bmesh.new()
    zone_layer = bm.faces.layers.int.new("zone_id")
    bucket_layer = bm.faces.layers.int.new("bucket_id")
    vcache = {}

    def get_v(bucket, zid, co):
        key = (bucket, zid, int(round(co.x * 10000)), int(round(co.y * 10000)), int(round(co.z * 10000)))
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new(co)
            vcache[key] = v
        return v

    for bucket, tlist in [(0, opaque_tris), (1, emissive_tris)]:
        for (v0, v1, v2), _, zid in tlist:
            bv0, bv1, bv2 = get_v(bucket, zid, v0), get_v(bucket, zid, v1), get_v(bucket, zid, v2)
            if bv0 == bv1 or bv1 == bv2 or bv2 == bv0:
                continue
            try:
                f = bm.faces.new((bv0, bv1, bv2))
            except ValueError:
                f = bm.faces.new((bm.verts.new(v0), bm.verts.new(v1), bm.verts.new(v2)))
            f[zone_layer] = zid
            f[bucket_layer] = bucket
            f.material_index = bucket

    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new(args.name)
    bm.to_mesh(me)
    bm.free()

    obj = bpy.data.objects.new(args.name, me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    # Smart UV project with tight pixel-art packing
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(66.0),
        island_margin=0.003,
        area_weight=0.0,
        correct_aspect=True,
        scale_to_bounds=True,
    )
    bpy.ops.object.mode_set(mode="OBJECT")

    # Read back triangles + UVs + zone IDs into pbp-compatible mesh_records for our 3D growth baker!
    bm2 = bmesh.new()
    bm2.from_mesh(me)
    bm2.faces.ensure_lookup_table()
    uv_layer = bm2.loops.layers.uv.active
    zl2 = bm2.faces.layers.int.get("zone_id")
    bl2 = bm2.faces.layers.int.get("bucket_id")

    pos_list, nrm_list, uv_list, pid_list, orig_uv_list, fb_list = [], [], [], [], [], []
    all_v, all_p = [], []
    face_buckets = []
    for f in bm2.faces:
        if len(f.loops) != 3:
            face_buckets.append(0)
            continue
        zid = int(f[zl2])
        bid = int(f[bl2])
        face_buckets.append(bid)
        fn = f.normal
        base_i = len(pos_list)
        all_p.append((base_i, base_i + 1, base_i + 2))
        for lp in f.loops:
            co = lp.vert.co
            uv = lp[uv_layer].uv
            pos_list.append([co.x, co.y, co.z])
            nrm_list.append([fn.x, fn.y, fn.z])
            uv_list.append([uv.x, uv.y])
            pid_list.append(float(bid * 16 + zid))
            # Encode zone into orig_uv U coord (0..15) so bake_pixel_art_atlas partitions zones cleanly!
            orig_uv_list.append([(zid + 0.5) / 16.0, 0.5])
            fb_list.append([0.28, 0.30, 0.30] if bid == 0 else [1.0, 0.62, 0.14])
            all_v.append((co.x, co.y, co.z))
    bm2.free()

    mesh_records = [{
        "gltf_mesh_idx": 0,
        "name": args.name,
        "pos_b": np.array(pos_list, dtype=np.float32),
        "nrm_b": np.array(nrm_list, dtype=np.float32),
        "uv_blender": np.array(uv_list, dtype=np.float32),
        "part_ids": np.array(pid_list, dtype=np.float32),
        "orig_uv": np.array(orig_uv_list, dtype=np.float32),
        "indices": np.arange(len(pos_list), dtype=np.int32),
    }]
    fallback_colors = [np.array(fb_list, dtype=np.float32)]
    bvh = BVHTree.FromPolygons(all_v, all_p)

    atlas_rgb, _, _ = pbp.bake_pixel_art_atlas(mesh_records, views_data, bvh, args.res, fallback_colors)
    atlas_rgba = np.ones((args.res, args.res, 4), dtype=np.float32)
    atlas_rgba[..., :3] = atlas_rgb
    atlas_path = os.path.join(args.work_dir, f"{args.name}_atlas_{args.res}.png")
    pbp.save_image_rgba(atlas_path, atlas_rgba)

    # Wire matte-retro NEAREST opaque material (slot 0) and glowing emissive material (slot 1)
    img = bpy.data.images.load(os.path.abspath(atlas_path), check_existing=False)
    img.pack()

    mat_op = bpy.data.materials.new(name=f"{args.name}_opaque")
    mat_op.use_nodes = True
    nt = mat_op.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.76
    bsdf.inputs["Metallic"].default_value = 0.22

    mat_em = bpy.data.materials.new(name=f"{args.name}_emissive")
    mat_em.use_nodes = True
    nt2 = mat_em.node_tree
    bsdf2 = nt2.nodes.get("Principled BSDF")
    tex2 = nt2.nodes.new("ShaderNodeTexImage")
    tex2.image = img
    tex2.interpolation = "Closest"
    nt2.links.new(tex2.outputs["Color"], bsdf2.inputs["Base Color"])
    nt2.links.new(tex2.outputs["Color"], bsdf2.inputs["Emission Color"])
    bsdf2.inputs["Emission Strength"].default_value = 1.6
    bsdf2.inputs["Roughness"].default_value = 0.25
    bsdf2.inputs["Metallic"].default_value = 0.05

    me.materials.clear()
    me.materials.append(mat_op)
    has_emissive = any(b == 1 for b in face_buckets)
    if has_emissive:
        me.materials.append(mat_em)
        for poly, bid in zip(me.polygons, face_buckets):
            poly.material_index = bid

    out_glb = args.out_glb or os.path.join(args.work_dir, f"{args.name}.glb")
    os.makedirs(os.path.dirname(os.path.abspath(out_glb)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(out_glb),
        export_format="GLB",
        use_selection=True,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
    )
    patch_nearest_sampler_in_glb(out_glb)
    tint_glow_in_glb(out_glb)
    print(f"[weapon-bake] Exported NEAREST pixel-art GLB -> {out_glb} ({os.path.getsize(out_glb):,} bytes)")

    if args.proof:
        render_weapon_proof(out_glb, args.proof, tile_px=512)


def tint_glow_in_glb(path, factor=(1.0, 0.58, 0.12)):
    """Give the glow material an amber factor. With the exporter's white one the game lights the whole part white."""
    with open(path, "rb") as fh:
        data = fh.read()
    size = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + size])
    for mat in doc.get("materials", []):
        if "emissiveFactor" in mat:
            mat["emissiveFactor"] = list(factor)
            mat.get("extensions", {}).pop("KHR_materials_emissive_strength", None)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    rest = data[20 + size:]
    with open(path, "wb") as fh:
        fh.write(struct.pack("<4sII", b"glTF", 2, 20 + len(text) + len(rest)))
        fh.write(struct.pack("<I4s", len(text), b"JSON") + text + rest)


def main():
    args = parse_args()
    if args.mode == "render-clay":
        mode_render_clay(args)
    elif args.mode == "bake-paint":
        mode_bake_paint(args)


if __name__ == "__main__":
    main()
