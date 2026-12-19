#!/usr/bin/env python3
"""Render crisp retro-VGA HUD portraits directly from the 4 painted-VGA 3D Bot GLBs.

Two-stage run:
  1) blender --background --python tools/parabot-paint/render_bot_portraits.py -- --render
  2) python3 tools/parabot-paint/render_bot_portraits.py --post
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOTS_DIR = ROOT / "modules" / "tales-rust" / "meshes" / "bots"
RAW_DIR = ROOT / "local" / "proofs" / "task20_portraits"
OUT_DIR = ROOT / "modules" / "tales-rust" / "portraits"

BOTS = [
    ("portrait_pointman", "bot_vance_pointman.glb", (28, 42, 32), (105, 195, 120)),
    ("portrait_heavy", "bot_kowalski_heavy.glb", (46, 36, 22), (235, 175, 58)),
    ("portrait_medic", "bot_chen_medic.glb", (24, 34, 48), (85, 168, 240)),
    ("portrait_tech", "bot_reyes_tech.glb", (48, 30, 22), (235, 122, 54)),
]


def render_blender() -> None:
    import bpy
    from mathutils import Vector

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for out_name, glb_name, _bg, _rim in BOTS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        # Use Workbench / EEVEE (Cycles CPU is always available headless without GPU/EGL issues)
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 16
        scene.cycles.use_denoising = False
        scene.render.resolution_x = 256
        scene.render.resolution_y = 256
        scene.render.film_transparent = True
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.view_settings.view_transform = "Standard"

        glb_path = BOTS_DIR / glb_name
        bpy.ops.import_scene.gltf(filepath=str(glb_path))

        # Force NEAREST sampling on imported textures so pixel-art stays razor sharp
        for img in bpy.data.images:
            pass
        for mat in bpy.data.materials:
            if mat.use_nodes and mat.node_tree:
                for node in mat.node_tree.nodes:
                    if node.type == "TEX_IMAGE":
                        node.interpolation = "Closest"

        # Compute bounding box of all meshes to frame head & upper torso accurately
        min_v = Vector((1e9, 1e9, 1e9))
        max_v = Vector((-1e9, -1e9, -1e9))
        for obj in bpy.context.scene.objects:
            if obj.type == "MESH":
                for corner in obj.bound_box:
                    wc = obj.matrix_world @ Vector(corner)
                    min_v.x = min(min_v.x, wc.x)
                    min_v.y = min(min_v.y, wc.y)
                    min_v.z = min(min_v.z, wc.z)
                    max_v.x = max(max_v.x, wc.x)
                    max_v.y = max(max_v.y, wc.y)
                    max_v.z = max(max_v.z, wc.z)

        h = max(0.5, max_v.z - min_v.z)
        cx = (min_v.x + max_v.x) * 0.5
        cy = (min_v.y + max_v.y) * 0.5
        # Focus squarely on helmet/visor + upper armored pauldrons (like classic Doom HUD mugshots)
        target = Vector((cx, cy, min_v.z + h * 0.89))

        # Camera at slight heroic 3/4 angle in front (-Y is forward in glTF->Blender import)
        cam_data = bpy.data.cameras.new("Cam")
        cam_data.lens = 74.0
        cam_obj = bpy.data.objects.new("Cam", cam_data)
        bpy.context.collection.objects.link(cam_obj)
        scene.camera = cam_obj

        dist = h * 0.54
        cam_pos = Vector((cx + dist * 0.22, cy - dist * 0.97, target.z + h * 0.015))
        cam_obj.location = cam_pos
        direction = (target - cam_pos).normalized()
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

        # Balanced 3-point portrait rig so yellow/white armor stays rich & never blows out
        def add_light(name: str, loc: tuple[float, float, float], energy: float, color: tuple[float, float, float], size: float = 0.6) -> None:
            ld = bpy.data.lights.new(name, type="AREA")
            ld.energy = energy
            ld.color = color
            ld.size = size
            lo = bpy.data.objects.new(name, ld)
            bpy.context.collection.objects.link(lo)
            lo.location = Vector(loc)
            lo.rotation_euler = (target - lo.location).normalized().to_track_quat("-Z", "Y").to_euler()

        add_light("Key", (cx + 1.1, cy - 1.4, target.z + 0.6), 34.0, (1.0, 0.96, 0.90), 0.8)
        add_light("Fill", (cx - 1.3, cy - 1.1, target.z + 0.1), 16.0, (0.74, 0.85, 1.0), 1.0)
        add_light("Rim", (cx - 0.8, cy + 1.0, target.z + 0.8), 42.0, (1.0, 0.84, 0.60), 0.5)

        # Ambient world lift
        world = bpy.data.worlds.new("World")
        scene.world = world
        world.use_nodes = True
        bg_node = world.node_tree.nodes.get("Background")
        if bg_node:
            bg_node.inputs[0].default_value = (0.14, 0.16, 0.18, 1.0)
            bg_node.inputs[1].default_value = 0.75

        out_path = RAW_DIR / f"{out_name}_raw.png"
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {out_path}")


def postprocess_portraits() -> None:
    from PIL import Image, ImageDraw, ImageEnhance

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for out_name, _glb, bg_rgb, rim_rgb in BOTS:
        raw = Image.open(RAW_DIR / f"{out_name}_raw.png").convert("RGBA")
        # Build dark industrial UAC bunker backdrop with subtle scanline/rivet vignette
        bg = Image.new("RGBA", (128, 128), (bg_rgb[0], bg_rgb[1], bg_rgb[2], 255))
        px = bg.load()
        for y in range(128):
            for x in range(128):
                dx = (x - 64) / 64.0
                dy = (y - 54) / 64.0
                r = math.hypot(dx, dy)
                v = max(0.35, 1.15 - r * 0.75)
                scan = 0.92 if (y % 2 == 0) else 1.0
                mix = max(0.0, 0.22 * (1.0 - r))
                rr = int(min(255, (bg_rgb[0] * v + rim_rgb[0] * mix) * scan))
                gg = int(min(255, (bg_rgb[1] * v + rim_rgb[1] * mix) * scan))
                bb = int(min(255, (bg_rgb[2] * v + rim_rgb[2] * mix) * scan))
                px[x, y] = (rr, gg, bb, 255)

        # Downsample raw bot render to crisp 64x64 pixel-art then upscale nearest to 128x128!
        bot_64 = raw.resize((64, 64), Image.Resampling.BILINEAR)
        # Boost contrast/saturation slightly so VGA palette pops at small HUD size
        rgb = ImageEnhance.Contrast(bot_64.convert("RGB")).enhance(1.18)
        rgb = ImageEnhance.Color(rgb).enhance(1.15)
        alpha = bot_64.getchannel("A").point(lambda a: 255 if a > 90 else 0)
        bot_crisp = Image.merge("RGBA", (*rgb.split(), alpha)).resize((128, 128), Image.Resampling.NEAREST)

        bg.alpha_composite(bot_crisp)

        # Metallic bezel border + subtle class accent corner pips
        draw = ImageDraw.Draw(bg)
        draw.rectangle([0, 0, 127, 127], outline=(24, 26, 28, 255), width=2)
        draw.rectangle([2, 2, 125, 125], outline=(78, 84, 88, 255), width=1)
        draw.rectangle([4, 4, 14, 7], fill=(rim_rgb[0], rim_rgb[1], rim_rgb[2], 255))
        draw.rectangle([113, 4, 123, 7], fill=(rim_rgb[0], rim_rgb[1], rim_rgb[2], 255))

        out_path = OUT_DIR / f"{out_name}.png"
        bg.save(out_path)
        print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    if "--render" in sys.argv:
        render_blender()
    else:
        postprocess_portraits()
