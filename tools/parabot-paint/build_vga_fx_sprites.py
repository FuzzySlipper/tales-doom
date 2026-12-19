#!/usr/bin/env python3
"""
Generate crisp 1993 VGA pixel-art FX textures and floor decals for Tales of Rust
(Diet Brutal Doom: Bots vs. Hell-Bugs).
All outputs are 8-bit RGBA PNGs sized for NEAREST crispness in Rusty Tales.
"""
import math
import os
import random
from PIL import Image

OUT_DIR = "modules/tales-rust/fx"
os.makedirs(OUT_DIR, exist_ok=True)


def bayer4(x, y):
    m = (
        (0, 8, 2, 10),
        (12, 4, 14, 6),
        (3, 11, 1, 9),
        (15, 7, 13, 5),
    )
    return (m[y & 3][x & 3] + 0.5) / 16.0 - 0.5


def make_ichor_splat_decal(path, size=64, seed=42):
    """Radioactive acid-green hell-bug ichor splatter + dark crimson chitin flecks."""
    rng = random.Random(seed)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = size * 0.5, size * 0.5
    # Generate dramatic explosive radial splatter arms + scattered satellite drops
    lobes = [(0.0, 0.0, size * 0.14)]
    for i in range(8):
        ang = (i / 8.0) * math.tau + rng.uniform(-0.28, 0.28)
        arm_len = rng.uniform(size * 0.24, size * 0.42)
        for step in range(1, 5):
            t = step / 4.0
            dist = arm_len * t
            rad = size * (0.095 * (1.0 - 0.58 * t)) * rng.uniform(0.85, 1.15)
            lobes.append((math.cos(ang) * dist, math.sin(ang) * dist, rad))
    for i in range(18):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(size * 0.28, size * 0.46)
        rad = rng.uniform(size * 0.022, size * 0.048)
        lobes.append((math.cos(ang) * dist, math.sin(ang) * dist, rad))

    # Small crimson/obsidian chitin chips embedded in the puddle
    chips = []
    for _ in range(8):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(size * 0.05, size * 0.34)
        chips.append((cx + math.cos(ang) * dist, cy + math.sin(ang) * dist, rng.uniform(1.6, 3.0)))

    # 5-tone retro VGA toxic green ramp
    ramp = [
        (24, 62, 18, 225),   # dark edge crust
        (48, 128, 28, 240),  # deep acid green
        (86, 198, 42, 248),  # bright bug ichor
        (152, 242, 68, 255), # glowing lime core
        (216, 255, 132, 255) # hot specular bubble
    ]
    for y in range(size):
        for x in range(size):
            # Metaball field
            field = 0.0
            for lx, ly, lr in lobes:
                dx = x - (cx + lx)
                dy = y - (cy + ly)
                d2 = dx * dx + dy * dy
                field += (lr * lr) / (d2 + 1.5)
            # Add crunchy dithered organic edge
            dith = bayer4(x, y) * 0.24
            if field + dith < 1.05:
                continue
            # Check chitin fleck
            hit_chip = False
            for chx, chy, chr_ in chips:
                if (x - chx) ** 2 + (y - chy) ** 2 <= chr_ * chr_:
                    hit_chip = True
                    break
            if hit_chip:
                px[x, y] = (128, 28, 24, 250) if (x + y) % 2 == 0 else (58, 18, 22, 250)
                continue
            t = max(0.0, min(1.0, (field - 1.05) / 2.2 + dith * 0.35))
            idx = min(len(ramp) - 1, int(t * len(ramp)))
            px[x, y] = ramp[idx]
    img.save(path, optimize=True)


def make_scorch_crater_decal(path, size=64, seed=7):
    """Charred blast scorch mark with glowing molten amber cracks in the core."""
    rng = random.Random(seed)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = size * 0.5, size * 0.5
    rays = [(rng.uniform(0, math.tau), rng.uniform(0.18, 0.44)) for _ in range(16)]
    for y in range(size):
        for x in range(size):
            dx, dy = (x - cx) / (size * 0.5), (y - cy) / (size * 0.5)
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Jagged blast ray modulation
            ray_boost = 0.0
            for ra, rl in rays:
                da = abs((ang - ra + math.pi) % math.tau - math.pi)
                if da < 0.22:
                    ray_boost = max(ray_boost, (1.0 - da / 0.22) * rl)
            eff = r - ray_boost * 0.42 + bayer4(x, y) * 0.09
            if eff > 0.92:
                continue
            # Molten cracks near center
            crack = abs(math.sin(ang * 5.0 + r * 7.0)) < 0.14 and r < 0.48
            if r < 0.20 + bayer4(x, y) * 0.05 or crack:
                if r < 0.12:
                    px[x, y] = (255, 188, 64, 245)
                else:
                    px[x, y] = (210, 74, 20, 235)
            elif eff < 0.48:
                px[x, y] = (18, 16, 18, 240)
            elif eff < 0.72:
                px[x, y] = (34, 30, 30, 195)
            else:
                px[x, y] = (46, 42, 40, 120)
    img.save(path, optimize=True)


def make_muzzle_blast(path, size=64, seed=11):
    """Crunchy 1993 VGA 8-point star muzzle flash with hot white-yellow core."""
    rng = random.Random(seed)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = size * 0.5, size * 0.5
    spikes = [(i * math.tau / 7.0 + rng.uniform(-0.15, 0.15), rng.uniform(0.75, 0.98)) for i in range(7)]
    for y in range(size):
        for x in range(size):
            dx, dy = (x - cx) / (size * 0.5), (y - cy) / (size * 0.5)
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            reach = 0.36
            for sa, sl in spikes:
                da = abs((ang - sa + math.pi) % math.tau - math.pi)
                if da < 0.34:
                    reach = max(reach, 0.36 + (1.0 - da / 0.34) ** 1.6 * (sl - 0.36))
            v = 1.0 - r / max(0.01, reach) + bayer4(x, y) * 0.10
            if v <= 0.02:
                continue
            if v > 0.68:
                px[x, y] = (255, 255, 224, 255)
            elif v > 0.42:
                px[x, y] = (255, 214, 92, 248)
            elif v > 0.20:
                px[x, y] = (242, 118, 28, 225)
            else:
                px[x, y] = (176, 42, 12, 175)
    img.save(path, optimize=True)


def make_chitin_shard(path, size=32):
    """Jagged faceted dark-crimson/obsidian hell-bug chitin armor shard."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    # Asymmetric angular carapace shard polygon
    poly = [(6, 14), (13, 4), (25, 7), (28, 17), (19, 27), (9, 24)]

    def inside(x, y):
        c = False
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1):
                c = not c
        return c

    for y in range(size):
        for x in range(size):
            if not inside(x + 0.5, y + 0.5):
                continue
            # Rim outline vs beveled facet
            edge = not (inside(x - 1.0, y) and inside(x + 1.0, y) and inside(x, y - 1.0) and inside(x, y + 1.0))
            if edge:
                px[x, y] = (38, 12, 16, 255)
            elif x + y < size * 0.85:
                px[x, y] = (188, 52, 40, 255) if (x ^ y) & 1 else (152, 34, 28, 255)
            elif y > size * 0.65:
                # Underside acid-green ooze smear!
                px[x, y] = (104, 216, 48, 255)
            else:
                px[x, y] = (92, 24, 26, 255)
    img.save(path, optimize=True)


def make_acid_glob(path, size=32):
    """Chunky glowing radioactive acid-green droplet."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = size * 0.5, size * 0.5
    for y in range(size):
        for x in range(size):
            dx = (x - cx) / (size * 0.36)
            dy = (y - cy) / (size * 0.42)
            r = math.hypot(dx, dy) + bayer4(x, y) * 0.14
            if r > 1.0:
                continue
            if r < 0.36 and x < cx + 2 and y < cy + 2:
                px[x, y] = (224, 255, 148, 255)
            elif r < 0.68:
                px[x, y] = (128, 240, 52, 255)
            elif r < 0.88:
                px[x, y] = (54, 158, 30, 245)
            else:
                px[x, y] = (22, 72, 18, 220)
    img.save(path, optimize=True)


def make_spark_streak(path, size=32):
    """Crisp bright diamond-hot metal welding spark."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = size * 0.5, size * 0.5
    for y in range(size):
        for x in range(size):
            dx = abs(x - cx) / (size * 0.44)
            dy = abs(y - cy) / (size * 0.44)
            d = (dx ** 0.7 + dy ** 0.7) + bayer4(x, y) * 0.08
            if d > 1.0:
                continue
            if d < 0.35:
                px[x, y] = (255, 255, 242, 255)
            elif d < 0.65:
                px[x, y] = (255, 206, 86, 245)
            else:
                px[x, y] = (242, 110, 24, 190)
    img.save(path, optimize=True)


def make_gunsmoke_puff(path, size=48, seed=99):
    """Dithered chunky retro-VGA gunsmoke / dust puff."""
    rng = random.Random(seed)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = size * 0.5, size * 0.5
    blobs = [(0, 0, size * 0.25)]
    for i in range(6):
        a = i * math.tau / 6.0 + rng.uniform(-0.2, 0.2)
        blobs.append((math.cos(a) * size * 0.16, math.sin(a) * size * 0.16, size * rng.uniform(0.14, 0.20)))
    for y in range(size):
        for x in range(size):
            f = 0.0
            for bx, by, br in blobs:
                d2 = (x - (cx + bx)) ** 2 + (y - (cy + by)) ** 2
                f += (br * br) / (d2 + 2.0)
            v = f + bayer4(x, y) * 0.30
            if v < 1.15:
                continue
            if v > 2.35:
                px[x, y] = (182, 176, 168, 210)
            elif v > 1.70:
                px[x, y] = (132, 128, 124, 165)
            else:
                px[x, y] = (86, 84, 84, 110)
    img.save(path, optimize=True)


if __name__ == "__main__":
    make_ichor_splat_decal(os.path.join(OUT_DIR, "ichor_splat_decal.png"))
    make_scorch_crater_decal(os.path.join(OUT_DIR, "scorch_crater_decal.png"))
    make_muzzle_blast(os.path.join(OUT_DIR, "muzzle_blast_tex.png"))
    make_chitin_shard(os.path.join(OUT_DIR, "chitin_shard_tex.png"))
    make_acid_glob(os.path.join(OUT_DIR, "acid_glob_tex.png"))
    make_spark_streak(os.path.join(OUT_DIR, "spark_streak_tex.png"))
    make_gunsmoke_puff(os.path.join(OUT_DIR, "gunsmoke_puff_tex.png"))
    print("Generated 7 crisp VGA FX sprites & decals in", OUT_DIR)
