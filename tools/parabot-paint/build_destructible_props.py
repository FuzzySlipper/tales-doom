"""Build 4 chunky retro-VGA painted 3D breakaway prop GLBs for Tales of Rust (Task #21).

Outputs (rigged_glb with Idle / Pain / Death multi-chunk animation clips & NEAREST 256x256 pixel-art textures):
  - modules/tales-rust/meshes/props/prop_barricade.glb  (UAC Blast Barricade)
  - modules/tales-rust/meshes/props/prop_column.glb     (Cracked Tech-Support Column)
  - modules/tales-rust/meshes/props/prop_crate.glb      (UAC Supply Crate)
  - modules/tales-rust/meshes/props/prop_bulkhead.glb   (Weakened Blast Partition)

Run with:
  blender --background --python tools/parabot-paint/build_destructible_props.py
"""

from __future__ import annotations

import math
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "modules" / "tales-rust" / "meshes" / "props"
TEX_TMP_DIR = ROOT / "local" / "proofs" / "task21_props"

IS_BLENDER = "--glb-only" in sys.argv
if IS_BLENDER:
    import bpy
    import bmesh
    from mathutils import Euler, Matrix, Vector
else:
    from PIL import Image, ImageDraw

BAYER4 = [
    [0, 8, 2, 10],
    [12, 4, 14, 6],
    [3, 11, 1, 9],
    [15, 7, 13, 5],
]


def clamp(v: float, lo: float = 0.0, hi: float = 255.0) -> int:
    return int(max(lo, min(hi, round(v))))


def shade_rgb(base: tuple[int, int, int], mul: float, x: int, y: int, grain: float = 10.0) -> tuple[int, int, int, int]:
    b = (BAYER4[y & 3][x & 3] / 15.0 - 0.5) * grain
    return (
        clamp(base[0] * mul + b),
        clamp(base[1] * mul + b),
        clamp(base[2] * mul + b),
        255,
    )


def draw_panel_box(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    base: tuple[int, int, int],
    border: int = 3,
    rivets: bool = True,
    rng: random.Random | None = None,
) -> None:
    px = img.load()
    w, h = img.size
    for y in range(max(0, y0), min(h, y1)):
        for x in range(max(0, x0), min(w, x1)):
            top_edge = (y - y0) < border
            left_edge = (x - x0) < border
            bot_edge = (y1 - 1 - y) < border
            right_edge = (x1 - 1 - x) < border
            grad = 1.08 - 0.18 * ((y - y0) / max(1, y1 - y0))
            if top_edge or left_edge:
                mul = 1.28
            elif bot_edge or right_edge:
                mul = 0.58
            else:
                mul = grad
            if rng and rng.random() < 0.04:
                mul *= 0.78
            px[x, y] = shade_rgb(base, mul, x, y, grain=14.0)

    # Dark outer seam
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1 - 1, y1 - 1], outline=(24, 26, 28, 255), width=1)

    if rivets and (x1 - x0) >= 24 and (y1 - y0) >= 24:
        for rx in (x0 + 7, x1 - 8):
            for ry in (y0 + 7, y1 - 8):
                draw.ellipse([rx - 2, ry - 2, rx + 2, ry + 2], fill=(32, 34, 38, 255))
                draw.point((rx - 1, ry - 1), fill=(210, 215, 220, 255))


def add_rust_streaks(img: Image.Image, seed: int, count: int = 18, color=(122, 58, 26)) -> None:
    rng = random.Random(seed)
    px = img.load()
    w, h = img.size
    for _ in range(count):
        sx = rng.randint(4, w - 5)
        sy = rng.randint(4, h - 24)
        length = rng.randint(10, 44)
        width = rng.randint(1, 3)
        for dy in range(length):
            yy = sy + dy
            if yy >= h:
                break
            fade = 1.0 - dy / max(1, length)
            for dx in range(-width, width + 1):
                xx = sx + dx + int(math.sin(dy * 0.25) * 0.8)
                if 0 <= xx < w:
                    r0, g0, b0, _ = px[xx, yy]
                    alpha = 0.52 * fade * (1.0 - abs(dx) / (width + 1.2))
                    px[xx, yy] = (
                        clamp(r0 * (1 - alpha) + color[0] * alpha),
                        clamp(g0 * (1 - alpha) + color[1] * alpha),
                        clamp(b0 * (1 - alpha) + color[2] * alpha),
                        255,
                    )


def make_barricade_tex(path: Path) -> Path:
    rng = random.Random(101)
    img = Image.new("RGBA", (256, 256), (52, 58, 62, 255))
    # Upper armor shield (y: 0..140)
    draw_panel_box(img, 0, 0, 128, 136, (94, 102, 108), border=4, rivets=True, rng=rng)
    draw_panel_box(img, 128, 0, 256, 136, (86, 94, 100), border=4, rivets=True, rng=rng)
    # Yellow/black hazard chevron stripe (y: 136..184)
    px = img.load()
    for y in range(136, 184):
        for x in range(256):
            stripe = ((x + y) // 18) % 2 == 0
            base = (218, 166, 30) if stripe else (34, 34, 36)
            wear = 0.85 if rng.random() < 0.08 else 1.0
            px[x, y] = shade_rgb(base, wear, x, y, grain=16.0)
    # Concrete / ballast base (y: 184..256)
    draw_panel_box(img, 0, 184, 256, 256, (108, 102, 94), border=3, rivets=False, rng=rng)
    add_rust_streaks(img, seed=102, count=24)
    # Battle-scarred bullet pockmarks
    draw = ImageDraw.Draw(img)
    for bx, by in [(42, 48), (94, 82), (176, 54), (212, 92), (140, 158)]:
        draw.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(28, 28, 30, 255), outline=(170, 174, 176, 255))
    img.save(path)
    return path


def make_column_tex(path: Path) -> Path:
    rng = random.Random(202)
    img = Image.new("RGBA", (256, 256), (98, 96, 88, 255))
    # Cracked Martian concrete shafts with steel reinforcement bands
    draw_panel_box(img, 0, 0, 256, 40, (74, 82, 88), border=4, rivets=True, rng=rng)
    draw_panel_box(img, 0, 40, 256, 124, (118, 112, 102), border=3, rivets=False, rng=rng)
    draw_panel_box(img, 0, 124, 256, 152, (74, 82, 88), border=3, rivets=True, rng=rng)
    draw_panel_box(img, 0, 152, 256, 224, (112, 106, 96), border=3, rivets=False, rng=rng)
    draw_panel_box(img, 0, 224, 256, 256, (68, 74, 80), border=4, rivets=True, rng=rng)

    # Deep structural fracture cracks + exposed rebar orange/dark steel
    draw = ImageDraw.Draw(img)
    crack_paths = [
        [(36, 44), (52, 68), (46, 92), (68, 118)],
        [(138, 48), (154, 78), (142, 106), (160, 122)],
        [(84, 156), (96, 184), (78, 206), (94, 222)],
        [(196, 158), (182, 188), (202, 214)],
    ]
    for pts in crack_paths:
        draw.line(pts, fill=(24, 22, 20, 255), width=4)
        shifted = [(x + 2, y + 1) for x, y in pts]
        draw.line(shifted, fill=(148, 86, 42, 255), width=1)
    add_rust_streaks(img, seed=203, count=22)
    img.save(path)
    return path


def make_crate_tex(path: Path) -> Path:
    rng = random.Random(303)
    img = Image.new("RGBA", (256, 256), (88, 92, 68, 255))
    # Outer olive steel frame + recessed center panel
    draw_panel_box(img, 0, 0, 256, 256, (82, 92, 68), border=16, rivets=True, rng=rng)
    draw_panel_box(img, 24, 24, 232, 232, (108, 114, 84), border=6, rivets=True, rng=rng)
    # Cross ribs & orange supply stencil band
    draw = ImageDraw.Draw(img)
    for y in range(108, 148):
        for x in range(28, 228):
            img.putpixel((x, y), shade_rgb((204, 116, 36), 1.0, x, y, grain=14.0))
    # Dark stenciled cargo stripes inside orange band
    draw.rectangle([42, 118, 84, 138], fill=(32, 34, 28, 255))
    draw.rectangle([96, 118, 160, 138], fill=(32, 34, 28, 255))
    draw.rectangle([172, 118, 214, 138], fill=(32, 34, 28, 255))
    # Corner hazard bumpers
    for cx, cy in [(0, 0), (224, 0), (0, 224), (224, 224)]:
        draw_panel_box(img, cx, cy, cx + 32, cy + 32, (58, 62, 66), border=3, rivets=False, rng=rng)
    add_rust_streaks(img, seed=304, count=14)
    img.save(path)
    return path


def make_bulkhead_tex(path: Path) -> Path:
    rng = random.Random(404)
    img = Image.new("RGBA", (256, 256), (78, 84, 72, 255))
    # Ribbed olive-steel bulkhead panels with cracked weld seam & amber warning strip
    draw_panel_box(img, 0, 0, 128, 128, (88, 96, 82), border=6, rivets=True, rng=rng)
    draw_panel_box(img, 128, 0, 256, 128, (82, 90, 76), border=6, rivets=True, rng=rng)
    draw_panel_box(img, 0, 128, 128, 256, (76, 84, 72), border=6, rivets=True, rng=rng)
    draw_panel_box(img, 128, 128, 256, 256, (84, 90, 78), border=6, rivets=True, rng=rng)
    # Amber caution stripe across middle
    px = img.load()
    for y in range(114, 142):
        for x in range(256):
            stripe = ((x - y) // 14) % 2 == 0
            base = (224, 132, 28) if stripe else (36, 36, 34)
            px[x, y] = shade_rgb(base, 1.0, x, y, grain=14.0)
    # Jagged breach fracture right down the middle
    draw = ImageDraw.Draw(img)
    fracture = [(128, 10), (114, 48), (138, 88), (118, 132), (140, 176), (122, 218), (130, 250)]
    draw.line(fracture, fill=(18, 18, 18, 255), width=6)
    draw.line([(x + 3, y) for x, y in fracture], fill=(235, 145, 48, 255), width=2)
    add_rust_streaks(img, seed=405, count=26)
    img.save(path)
    return path


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def create_vga_material(name: str, tex_path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(str(tex_path))
    img.pack()
    tex.image = img
    tex.interpolation = "Closest"  # Crisp NEAREST retro-VGA sampling
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_box_chunk(
    name: str,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    mat: bpy.types.Material,
    bevel: float = 0.03,
    rot_deg: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    # Box-projected UVs (0..1 per face)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x / max(0.2, size[0]) + 0.5, co.y / max(0.2, size[1]) + 0.5
            elif ax >= ay:
                u, v = co.y / max(0.2, size[1]) + 0.5, co.z / max(0.2, size[2]) + 0.5
            else:
                u, v = co.x / max(0.2, size[0]) + 0.5, co.z / max(0.2, size[2]) + 0.5
            loop[uv_layer].uv = (max(0.01, min(0.99, u)), max(0.01, min(0.99, v)))
    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector(center)
    obj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
    obj.data.materials.append(mat)
    return obj


def add_octa_cylinder_chunk(
    name: str,
    center: tuple[float, float, float],
    radius: float,
    height: float,
    mat: bpy.types.Material,
    segments: int = 8,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius * 0.96,
        depth=height,
    )
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for face in bm.faces:
        for loop in face.loops:
            co = loop.vert.co
            angle = (math.atan2(co.y, co.x) + math.pi) / (2.0 * math.pi)
            v = (co.z / max(0.2, height)) + 0.5
            loop[uv_layer].uv = (max(0.01, min(0.99, angle)), max(0.01, min(0.99, v)))
    bm.to_mesh(mesh)
    bm.free()
    obj.location = Vector(center)
    obj.data.materials.append(mat)
    return obj


def rig_and_export(
    out_glb: Path,
    chunks: list[tuple[str, list[bpy.types.Object], tuple[float, float, float], tuple[float, float, float], tuple[float, float, float]]],
) -> None:
    """Bind chunk groups to bones, author Idle/Pain/Death NLA tracks, and export rigged GLB.

    chunks: list of (bone_name, [mesh_objs], bone_head, pain_offset_rot_deg, death_offset_pos_and_rot)
    """
    arm_data = bpy.data.armatures.new("PropRig")
    arm_obj = bpy.data.objects.new("PropRig", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    root_b = arm_data.edit_bones.new("root")
    root_b.head = Vector((0.0, 0.0, 0.0))
    root_b.tail = Vector((0.0, 0.0, 0.25))

    for bone_name, _objs, head, _pain, _death in chunks:
        b = arm_data.edit_bones.new(bone_name)
        b.parent = root_b
        b.head = Vector(head)
        b.tail = Vector((head[0], head[1], head[2] + 0.28))

    bpy.ops.object.mode_set(mode="OBJECT")

    # Join all chunk meshes into one skinned mesh with crisp per-chunk 1.0 vertex weights
    all_meshes: list[bpy.types.Object] = []
    for bone_name, objs, _head, _pain, _death in chunks:
        for o in objs:
            vg = o.vertex_groups.new(name=bone_name)
            vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
            all_meshes.append(o)

    bpy.ops.object.select_all(action="DESELECT")
    for o in all_meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = all_meshes[0]
    if len(all_meshes) > 1:
        bpy.ops.object.join()
    merged = bpy.context.view_layer.objects.active
    merged.name = out_glb.stem + "_mesh"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    merged.parent = arm_obj
    mod = merged.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj

    # Author 3 crisp NLA actions: Idle, Pain, Death
    arm_obj.animation_data_create()
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    def make_clip(clip_name: str, keyframes: list[tuple[int, dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]]]]) -> None:
        act = bpy.data.actions.new(name=clip_name)
        arm_obj.animation_data.action = act
        for frame, poses in keyframes:
            for pb in arm_obj.pose.bones:
                loc, rot_deg = poses.get(pb.name, ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0)))
                pb.location = Vector(loc)
                pb.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
                pb.keyframe_insert(data_path="location", frame=frame)
                pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = clip_name
        strip = track.strips.new(clip_name, 1, act)
        strip.name = clip_name
        arm_obj.animation_data.action = None

    # Idle: steady pose (frames 1..10)
    make_clip("Idle", [(1, {}), (10, {})])

    # Pain: sharp violent recoil jolt (frames 1 -> 3 -> 6 -> 10)
    pain_peak: dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]] = {}
    pain_rebound: dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]] = {}
    for bone_name, _objs, _head, (px, py, pz), _death in chunks:
        pain_peak[bone_name] = ((px * 0.04, py * 0.05, 0.03), (px * 9.0, py * 7.0, pz * 8.0))
        pain_rebound[bone_name] = ((-px * 0.02, -py * 0.02, 0.0), (-px * 4.0, -py * 3.0, -pz * 3.0))
    make_clip("Pain", [(1, {}), (3, pain_peak), (6, pain_rebound), (10, {})])

    # Death: dramatic outward chunk collapse (frames 1 -> 5 -> 12)
    death_mid: dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]] = {}
    death_end: dict[str, tuple[tuple[float, float, float], tuple[float, float, float]]] = {}
    for bone_name, _objs, head, _pain, (dx, dy, dz) in chunks:
        death_mid[bone_name] = ((dx * 0.55, dy * 0.55, max(0.15, dz * 0.5 + 0.25)), (dx * 35.0, dy * 45.0, (dx - dy) * 30.0))
        death_end[bone_name] = ((dx, dy, -head[2] * 0.72), (dx * 75.0, dy * 85.0, (dx - dy) * 60.0))
    make_clip("Death", [(1, {}), (5, death_mid), (12, death_end)])

    out_glb.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(out_glb),
        export_format="GLB",
        export_animations=True,
        export_nla_strips=True,
        export_skins=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print(f"Exported {out_glb} ({out_glb.stat().st_size:,} bytes)")


def build_barricade() -> None:
    clear_scene()
    tex = TEX_TMP_DIR / "tex_barricade.png"
    mat = create_vga_material("MatBarricade", tex)

    base = [
        add_box_chunk("base_block", (0.0, 0.0, 0.16), (1.30, 0.52, 0.32), mat, bevel=0.04),
        add_box_chunk("buttress_l", (-0.54, 0.18, 0.38), (0.18, 0.36, 0.62), mat, bevel=0.02, rot_deg=(16, 0, 0)),
        add_box_chunk("buttress_r", (0.54, 0.18, 0.38), (0.18, 0.36, 0.62), mat, bevel=0.02, rot_deg=(16, 0, 0)),
    ]
    left_plate = [
        add_box_chunk("shield_l", (-0.31, -0.04, 0.62), (0.62, 0.18, 0.68), mat, bevel=0.025, rot_deg=(-12, 0, 0)),
    ]
    right_plate = [
        add_box_chunk("shield_r", (0.31, -0.04, 0.62), (0.62, 0.18, 0.68), mat, bevel=0.025, rot_deg=(-12, 0, 0)),
    ]
    top_rail = [
        add_box_chunk("top_lip", (0.0, -0.09, 0.99), (1.28, 0.22, 0.12), mat, bevel=0.02),
    ]

    rig_and_export(
        OUT_DIR / "prop_barricade.glb",
        [
            ("base_ballast", base, (0.0, 0.0, 0.16), (0.3, 0.4, 0.2), (0.0, 0.12, 0.0)),
            ("left_plate", left_plate, (-0.31, -0.04, 0.62), (-1.1, 1.2, -0.6), (-0.55, 0.38, 0.25)),
            ("right_plate", right_plate, (0.31, -0.04, 0.62), (1.1, 1.0, 0.7), (0.58, 0.34, 0.22)),
            ("top_rail", top_rail, (0.0, -0.09, 0.99), (0.4, 1.4, -0.8), (0.15, 0.55, 0.45)),
        ],
    )


def build_column() -> None:
    clear_scene()
    tex = TEX_TMP_DIR / "tex_column.png"
    mat = create_vga_material("MatColumn", tex)

    base = [
        add_box_chunk("col_plinth", (0.0, 0.0, 0.18), (0.76, 0.76, 0.36), mat, bevel=0.04),
        add_octa_cylinder_chunk("col_low", (0.0, 0.0, 0.60), 0.32, 0.56, mat, segments=8),
    ]
    mid = [
        add_octa_cylinder_chunk("col_mid", (0.0, 0.0, 1.24), 0.31, 0.74, mat, segments=8),
        add_box_chunk("col_collar", (0.0, 0.0, 1.18), (0.68, 0.68, 0.14), mat, bevel=0.02),
    ]
    upper = [
        add_octa_cylinder_chunk("col_top_shaft", (0.0, 0.0, 1.88), 0.30, 0.58, mat, segments=8),
        add_box_chunk("col_cap", (0.0, 0.0, 2.24), (0.76, 0.76, 0.22), mat, bevel=0.03),
    ]

    rig_and_export(
        OUT_DIR / "prop_column.glb",
        [
            ("base_stump", base, (0.0, 0.0, 0.35), (0.3, 0.3, 0.2), (0.05, 0.05, 0.0)),
            ("mid_drum", mid, (0.0, 0.0, 1.20), (-0.9, 1.0, 0.5), (-0.48, 0.35, 0.2)),
            ("upper_shaft", upper, (0.0, 0.0, 1.90), (1.2, -0.8, -0.7), (0.55, -0.42, 0.35)),
        ],
    )


def build_crate() -> None:
    clear_scene()
    tex = TEX_TMP_DIR / "tex_crate.png"
    mat = create_vga_material("MatCrate", tex)

    core = [
        add_box_chunk("crate_body", (0.0, 0.0, 0.38), (0.76, 0.76, 0.72), mat, bevel=0.03),
    ]
    lid = [
        add_box_chunk("crate_lid", (0.0, 0.0, 0.79), (0.84, 0.84, 0.12), mat, bevel=0.02),
    ]
    side_l = [
        add_box_chunk("crate_rib_l", (-0.40, 0.0, 0.40), (0.10, 0.82, 0.74), mat, bevel=0.02),
    ]
    side_r = [
        add_box_chunk("crate_rib_r", (0.40, 0.0, 0.40), (0.10, 0.82, 0.74), mat, bevel=0.02),
    ]

    rig_and_export(
        OUT_DIR / "prop_crate.glb",
        [
            ("crate_core", core, (0.0, 0.0, 0.38), (0.5, 0.7, 0.4), (0.0, 0.12, 0.0)),
            ("crate_lid", lid, (0.0, 0.0, 0.79), (0.6, 1.3, 1.1), (0.28, -0.35, 0.55)),
            ("crate_side_l", side_l, (-0.40, 0.0, 0.40), (-1.2, 0.6, -0.8), (-0.52, 0.24, 0.25)),
            ("crate_side_r", side_r, (0.40, 0.0, 0.40), (1.2, -0.6, 0.8), (0.52, -0.22, 0.25)),
        ],
    )


def build_bulkhead() -> None:
    clear_scene()
    tex = TEX_TMP_DIR / "tex_bulkhead.png"
    mat = create_vga_material("MatBulkhead", tex)

    frame = [
        add_box_chunk("post_l", (-0.68, 0.0, 1.10), (0.18, 0.36, 2.20), mat, bevel=0.02),
        add_box_chunk("post_r", (0.68, 0.0, 1.10), (0.18, 0.36, 2.20), mat, bevel=0.02),
    ]
    panel_l = [
        add_box_chunk("plate_l", (-0.31, 0.0, 0.84), (0.58, 0.24, 1.56), mat, bevel=0.025),
    ]
    panel_r = [
        add_box_chunk("plate_r", (0.31, 0.0, 0.84), (0.58, 0.24, 1.56), mat, bevel=0.025),
    ]
    header = [
        add_box_chunk("plate_top", (0.0, 0.0, 1.92), (1.22, 0.30, 0.52), mat, bevel=0.025),
    ]

    rig_and_export(
        OUT_DIR / "prop_bulkhead.glb",
        [
            ("frame_posts", frame, (0.0, 0.0, 1.10), (0.2, 0.4, 0.1), (0.0, 0.1, 0.0)),
            ("panel_l", panel_l, (-0.31, 0.0, 0.84), (-1.0, 1.3, -0.6), (-0.65, 0.48, 0.22)),
            ("panel_r", panel_r, (0.31, 0.0, 0.84), (1.0, 1.2, 0.7), (0.65, -0.45, 0.22)),
            ("panel_top", header, (0.0, 0.0, 1.92), (0.5, 1.4, -0.8), (0.12, 0.55, 0.35)),
        ],
    )


def main() -> None:
    TEX_TMP_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if not IS_BLENDER:
        make_barricade_tex(TEX_TMP_DIR / "tex_barricade.png")
        make_column_tex(TEX_TMP_DIR / "tex_column.png")
        make_crate_tex(TEX_TMP_DIR / "tex_crate.png")
        make_bulkhead_tex(TEX_TMP_DIR / "tex_bulkhead.png")
        print("All 4 VGA prop textures painted cleanly.")
        return
    build_barricade()
    build_column()
    build_crate()
    build_bulkhead()
    print("All 4 breakaway VGA prop GLBs built cleanly.")


if __name__ == "__main__":
    main()
