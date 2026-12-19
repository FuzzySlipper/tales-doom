#!/usr/bin/env python3
"""Generate retro-VGA debris/rubble sprites and author 3 destruction FX workspaces
(fx_cover_chip_debris, fx_cover_shatter_heavy, fx_crate_splinter) via `studio fx`.
"""

from __future__ import annotations

import json
import math
import random
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
MOD_DIR = ROOT / "modules" / "tales-rust"
FX_IMG_DIR = MOD_DIR / "fx"
STUDIO = str((ROOT.parent / "asset-studio" / "bin" / "studio").resolve())


def make_debris_chunk(path: Path) -> None:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    poly = [(14, 18), (38, 10), (54, 24), (48, 48), (24, 54), (10, 38)]
    draw.polygon(poly, fill=(108, 104, 96, 255), outline=(28, 26, 24, 255))
    # Lit bevel facet
    draw.polygon([(16, 20), (37, 13), (44, 24), (24, 30)], fill=(154, 148, 136, 255))
    # Dark underside facet + rust fleck
    draw.polygon([(24, 30), (48, 46), (25, 52), (13, 37)], fill=(66, 64, 60, 255))
    draw.rectangle([28, 22, 36, 30], fill=(138, 72, 32, 255))
    img.save(path)


def make_crate_splinter(path: Path) -> None:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Jagged diagonal crate slat with orange cargo stripe
    poly = [(8, 42), (48, 10), (56, 20), (18, 54)]
    draw.polygon(poly, fill=(96, 106, 76, 255), outline=(24, 26, 22, 255))
    draw.polygon([(24, 29), (38, 18), (43, 25), (29, 36)], fill=(214, 122, 36, 255))
    draw.line([(12, 40), (47, 13)], fill=(156, 166, 128, 255), width=2)
    img.save(path)


def make_rubble_decal(path: Path) -> None:
    rng = random.Random(777)
    img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
    px = img.load()
    # Irregular blast soot & dust ring
    for y in range(128):
        for x in range(128):
            dx = (x - 64) / 56.0
            dy = (y - 64) / 56.0
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            jitter = 0.14 * math.sin(ang * 5.0) + 0.08 * math.cos(ang * 9.0)
            rr = r + jitter
            if rr < 0.95:
                alpha = int(max(0, min(210, (1.0 - rr / 0.95) ** 1.4 * 205)))
                if ((x + y) & 1) == 0 and rr > 0.55:
                    alpha = int(alpha * 0.6)
                v = 34 if rr < 0.45 else 54
                px[x, y] = (v + 6, v + 3, v, alpha)

    draw = ImageDraw.Draw(img)
    # Scattered angular concrete/steel chunks & bent rebar
    for _ in range(24):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(6, 48)
        cx = int(64 + math.cos(ang) * dist)
        cy = int(64 + math.sin(ang) * dist)
        sz = rng.randint(4, 10)
        pts = [
            (cx - sz, cy - sz // 2),
            (cx + sz // 3, cy - sz),
            (cx + sz, cy + sz // 4),
            (cx - sz // 3, cy + sz),
        ]
        tone = rng.choice([(112, 106, 98, 245), (84, 88, 92, 245), (144, 138, 124, 245), (132, 78, 38, 240)])
        draw.polygon(pts, fill=tone, outline=(22, 20, 18, 255))
    # Bent rebar bars
    for x0, y0, x1, y1 in [(38, 52, 74, 46), (52, 82, 92, 68), (44, 70, 62, 94)]:
        draw.line([(x0, y0), (x1, y1)], fill=(64, 52, 44, 245), width=2)
    img.save(path)


FX_DEFS = [
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_cover_chip_debris",
            "name": "Cover Impact Sparks & Concrete Chips",
            "duration": 0.55,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 14,
                    "max_particles": 20,
                    "sprite": "debris_chunk_tex",
                    "blend": "alpha",
                    "lifetime": [0.22, 0.52],
                    "offset": [0, 0.45, 0],
                    "velocity_min": [-2.6, 0.6, -2.6],
                    "velocity_max": [2.6, 3.1, 2.6],
                    "acceleration": [0, -10.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.14},
                        {"age": 0.7, "value": 0.12},
                        {"age": 1.0, "value": 0.04},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#f4eee4ff"},
                        {"age": 0.7, "color": "#b4aca0ee"},
                        {"age": 1.0, "color": "#58524a00"},
                    ],
                },
                {
                    "mode": "burst",
                    "burst": 16,
                    "max_particles": 24,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.10, 0.26],
                    "offset": [0, 0.5, 0],
                    "velocity_min": [-3.4, 0.6, -3.4],
                    "velocity_max": [3.4, 3.6, 3.4],
                    "acceleration": [0, -8.0, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.13},
                        {"age": 1.0, "value": 0.02},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#fff8d4ff"},
                        {"age": 0.5, "color": "#ffaa28ee"},
                        {"age": 1.0, "color": "#c8440800"},
                    ],
                },
                {
                    "mode": "burst",
                    "burst": 6,
                    "max_particles": 10,
                    "sprite": "gunsmoke_puff_tex",
                    "blend": "alpha",
                    "lifetime": [0.24, 0.50],
                    "offset": [0, 0.45, 0],
                    "velocity_min": [-0.9, 0.3, -0.9],
                    "velocity_max": [0.9, 1.4, 0.9],
                    "acceleration": [0, 0.4, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.22},
                        {"age": 1.0, "value": 0.52},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#d8d0c4aa"},
                        {"age": 1.0, "color": "#80787000"},
                    ],
                },
            ],
            "lights": [
                {"color": "#ffaa38", "intensity": 2.4, "range": 3.5, "offset": [0, 0.55, 0]}
            ],
        },
    },
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_cover_shatter_heavy",
            "name": "Heavy Cover & Column Shatter Collapse",
            "duration": 1.05,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 36,
                    "max_particles": 48,
                    "sprite": "debris_chunk_tex",
                    "blend": "alpha",
                    "lifetime": [0.38, 0.98],
                    "offset": [0, 0.65, 0],
                    "velocity_min": [-4.2, 1.2, -4.2],
                    "velocity_max": [4.2, 5.4, 4.2],
                    "acceleration": [0, -11.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.24},
                        {"age": 0.65, "value": 0.20},
                        {"age": 1.0, "value": 0.08},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#fff8eeff"},
                        {"age": 0.75, "color": "#b8b0a4ee"},
                        {"age": 1.0, "color": "#4e484200"},
                    ],
                },
                {
                    "mode": "burst",
                    "burst": 32,
                    "max_particles": 40,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.16, 0.45],
                    "offset": [0, 0.65, 0],
                    "velocity_min": [-5.2, 1.0, -5.2],
                    "velocity_max": [5.2, 5.2, 5.2],
                    "acceleration": [0, -8.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.19},
                        {"age": 1.0, "value": 0.02},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#fffce0ff"},
                        {"age": 0.45, "color": "#ff9e24ee"},
                        {"age": 1.0, "color": "#aa320400"},
                    ],
                },
                {
                    "mode": "burst",
                    "burst": 16,
                    "max_particles": 24,
                    "sprite": "gunsmoke_puff_tex",
                    "blend": "alpha",
                    "lifetime": [0.45, 1.02],
                    "offset": [0, 0.55, 0],
                    "velocity_min": [-1.8, 0.4, -1.8],
                    "velocity_max": [1.8, 2.2, 1.8],
                    "acceleration": [0, 0.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.42},
                        {"age": 0.5, "value": 0.85},
                        {"age": 1.0, "value": 1.15},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#d8cfc2cc"},
                        {"age": 0.55, "color": "#8e867c99"},
                        {"age": 1.0, "color": "#4a464200"},
                    ],
                },
            ],
            "lights": [
                {"color": "#ff9828", "intensity": 4.8, "range": 5.8, "offset": [0, 0.75, 0]}
            ],
            "decals": [
                {
                    "asset": "rubble_decal",
                    "size": [1.75, 0.5, 1.75],
                    "color": "#e8e2d8f0",
                }
            ],
        },
    },
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_crate_splinter",
            "name": "UAC Supply Crate Splinter Burst",
            "duration": 0.85,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 28,
                    "max_particles": 36,
                    "sprite": "crate_splinter_tex",
                    "blend": "alpha",
                    "lifetime": [0.30, 0.80],
                    "offset": [0, 0.40, 0],
                    "velocity_min": [-3.6, 1.0, -3.6],
                    "velocity_max": [3.6, 4.6, 3.6],
                    "acceleration": [0, -10.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.22},
                        {"age": 0.7, "value": 0.18},
                        {"age": 1.0, "value": 0.06},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffffff"},
                        {"age": 0.75, "color": "#dcd8ccee"},
                        {"age": 1.0, "color": "#605e5000"},
                    ],
                },
                {
                    "mode": "burst",
                    "burst": 10,
                    "max_particles": 14,
                    "sprite": "gunsmoke_puff_tex",
                    "blend": "alpha",
                    "lifetime": [0.30, 0.72],
                    "offset": [0, 0.35, 0],
                    "velocity_min": [-1.2, 0.3, -1.2],
                    "velocity_max": [1.2, 1.5, 1.2],
                    "acceleration": [0, 0.3, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.30},
                        {"age": 1.0, "value": 0.72},
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#e0d8c8aa"},
                        {"age": 1.0, "color": "#746e6200"},
                    ],
                },
            ],
            "lights": [
                {"color": "#ffb84c", "intensity": 2.6, "range": 3.8, "offset": [0, 0.45, 0]}
            ],
            "decals": [
                {
                    "asset": "rubble_decal",
                    "size": [1.25, 0.4, 1.25],
                    "color": "#dad4c8dc",
                }
            ],
        },
    },
]


def main() -> None:
    FX_IMG_DIR.mkdir(parents=True, exist_ok=True)
    make_debris_chunk(FX_IMG_DIR / "debris_chunk_tex.png")
    make_crate_splinter(FX_IMG_DIR / "crate_splinter_tex.png")
    make_rubble_decal(FX_IMG_DIR / "rubble_decal.png")
    print("Generated 3 retro-VGA debris/rubble FX textures.")

    for entry in FX_DEFS:
        fx = entry["fx"]
        fx_id = fx["id"]
        subprocess.run(
            [
                STUDIO,
                "fx",
                "new",
                str(MOD_DIR),
                fx_id,
                "--template",
                entry["template"],
                "--target",
                "fx.json",
                "--name",
                fx["name"],
                "--overwrite",
            ],
            check=True,
        )
        ws_dir = MOD_DIR / "source" / "fx" / fx_id
        (ws_dir / "fx.json").write_text(json.dumps(fx, indent=2) + "\n", encoding="utf-8")
        print(f"Authored workspace {ws_dir}")

    subprocess.run([STUDIO, "fx", "validate", str(MOD_DIR)], check=True)
    subprocess.run([STUDIO, "fx", "rebuild", str(MOD_DIR)], check=True)
    print("Validated and rebuilt modules/tales-rust/fx.json cleanly.")


if __name__ == "__main__":
    main()
