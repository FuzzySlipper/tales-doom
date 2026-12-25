"""Draws the pictures of the foundry's surfaces: original art, tileable, the same on every run.

One pixel is one cube, so a picture's marks and the cubes that stand out of a wall are one size; the few that show
something finer have FINE pixels to a cube. They stay quiet over long stretches: the relief draws the detail, and the
surface shader gives each cube its own tone. Run it from anywhere:
    python3 modules/doom-art/source/relief/make_pictures.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

FINE = 4
OUT = Path(__file__).resolve().parents[2] / "textures" / "relief"


def smooth(rng, high, wide, down, across, layers=4, fade=0.5):
    """Tileable noise from 0 to 1, `down` by `across` swells a picture."""
    total, weight = np.zeros((high, wide)), 1.0
    for _ in range(layers):
        down, across = min(down, high), min(across, wide)
        grid = rng.random((down, across))
        y, x = np.arange(high) * down / high, np.arange(wide) * across / wide
        row, column = y.astype(int), x.astype(int)
        v, u = (y - row)[:, None], (x - column)[None, :]
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        below, right = (row + 1) % down, (column + 1) % across
        total += weight * ((grid[row][:, column] * (1 - u) + grid[row][:, right] * u) * (1 - v)
                           + (grid[below][:, column] * (1 - u) + grid[below][:, right] * u) * v)
        down, across, weight = down * 2, across * 2, weight * fade
    return (total - total.min()) / (total.max() - total.min())


def fine(picture):
    """Each cube of a picture drawn FINE pixels wide."""
    return np.repeat(np.repeat(picture, FINE, 0), FINE, 1)


def blend(low, high, share):
    return np.array(low, float) + (np.array(high, float) - np.array(low, float)) * share[..., None]


def save(name, picture):
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(picture.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA").save(OUT / f"{name}.png", optimize=True)


def streaks(rng, size, count, longest, straight=1.0):
    """Runs of water or grease, a cube wide, that fade as they go down."""
    lines = np.zeros((size, size))
    for _ in range(count):
        x, y, long = rng.integers(size), rng.integers(size), rng.integers(4, longest)
        strength = rng.uniform(0.3, 1)
        for step in range(long):
            at = (y + step) % size, x % size
            lines[at] = max(lines[at], strength * (1 - step / long))
            if rng.random() > straight:
                x += rng.choice((-1, 1))
    return lines


def chips(rng, size, count, largest):
    """Where paint has come off, in small ragged clumps."""
    bare = np.zeros((size, size), bool)
    for _ in range(count):
        x, y = rng.integers(size), rng.integers(size)
        for _ in range(rng.integers(1, largest)):
            bare[y % size, x % size] = True
            x, y = x + rng.integers(-1, 2), y + rng.integers(-1, 2)
    return bare


def painted(name, seed, paint, primer, metal, wear):
    """Painted plate: blotched, streaked, chipped to primer and here and there to metal."""
    rng, size = np.random.default_rng(seed), 128
    picture = blend(np.array(paint) * 0.84, np.array(paint) * 1.1, smooth(rng, size, size, 5, 7))
    picture *= 1 - 0.30 * streaks(rng, size, int(150 * wear), 34, 0.96)[..., None]
    worn = smooth(rng, size, size, 6, 6) > 0.52
    primed = chips(rng, size, int(260 * wear), 7) & worn
    bare = chips(rng, size, int(90 * wear), 4) & worn
    picture[primed] = np.array(primer) * (0.85 + 0.3 * rng.random((primed.sum(), 1)))
    picture[bare] = np.array(metal) * (0.8 + 0.4 * rng.random((bare.sum(), 1)))
    save(name, picture)


def metal(name, seed, low, high, rusty, share):
    """Bare plate: faint rolled lines, and rust that spreads in patches."""
    rng, size = np.random.default_rng(seed), 128
    rolled = 0.65 * smooth(rng, size, size, 4, 5) + 0.35 * smooth(rng, size, size, 96, 3, 2)
    picture = blend(low, high, rolled)
    spread = smooth(rng, size, size, 7, 7, 5) + 0.5 * streaks(rng, size, 60, 24, 0.95)
    eaten = np.clip((spread - (1 - share)) * 5, 0, 1)
    speckled = eaten * (0.55 + 0.45 * rng.random((size, size)))
    save(name, blend(picture, np.array(rusty) * (0.75 + 0.5 * rng.random((size, size, 1))), speckled))


def stone(name, seed, low, high, crack):
    """Concrete: beds, pits, and hair cracks a cube wide."""
    rng, size = np.random.default_rng(seed), 128
    beds = 0.5 * smooth(rng, size, size, 11, 4) + 0.3 * smooth(rng, size, size, 24, 24, 3) + 0.2 * rng.random((size, size))
    picture = blend(low, high, beds)
    line = np.abs(smooth(rng, size, size, 5, 6, 4) - 0.5) < 0.008
    picture[line | (rng.random((size, size)) < 0.02)] = np.array(crack)
    save(name, picture)


def tread(seed):
    """Chequer plate: lugs that lean one way and the other, dark where oil has run."""
    rng, size = np.random.default_rng(seed), 64
    plate = fine(blend((86, 88, 92), (124, 124, 122), smooth(rng, size, size, 4, 4)))
    lug = np.zeros((16, 16))
    for step in range(5):
        lug[2 + step, 1 + step] = lug[2 + step, 2 + step] = 1
        lug[13 - step, 9 + step] = lug[13 - step, 10 + step] = 1
        lug[10 + step, 1 + step] = lug[10 + step, 2 + step] = 1
        lug[5 - step, 9 + step] = lug[5 - step, 10 + step] = 1
    lugs = np.tile(lug, (size * FINE // 16, size * FINE // 16))
    under = np.roll(lugs, 1, 0) * (1 - lugs)
    oil = fine(np.clip((smooth(rng, size, size, 3, 3) - 0.6) * 3, 0, 1))
    save("tread", plate * ((1 + 0.42 * lugs - 0.38 * under) * (1 - 0.45 * oil))[..., None])


def hazard(seed):
    """Warning stripes, scuffed to the metal."""
    rng, size = np.random.default_rng(seed), 48
    y, x = np.mgrid[0:size, 0:size]
    picture = np.where(((x + y) % 8 < 4)[..., None], (206, 142, 26), (30, 28, 27)).astype(float)
    picture *= (0.8 + 0.3 * smooth(rng, size, size, 4, 4))[..., None]
    scuffed = chips(rng, size, 60, 7)
    picture[scuffed] = np.array((104, 100, 96)) * (0.7 + 0.5 * rng.random((scuffed.sum(), 1)))
    save("hazard", picture)


def lamp(seed):
    """A lamp's glass: ribs a cube apart, bright along the tube behind them."""
    rng, size = np.random.default_rng(seed), 16 * FINE
    y, _ = np.mgrid[0:size, 0:size]
    picture = np.array((255, 238, 205), float) * (1 - 0.16 * (y % FINE == 0))[..., None]
    save("lamp", picture * (0.94 + 0.06 * rng.random(picture.shape[:2]))[..., None])


def screen(seed):
    """A terminal: lines of what might be words, and a bar chart."""
    rng, size = np.random.default_rng(seed), 128
    picture = np.full((size, size, 3), (3, 16, 7), float)
    for y in range(3, size, 4):
        if rng.random() < 0.2:
            continue
        x = 3 + int(rng.integers(0, 3)) * 4
        while x < size * rng.uniform(0.35, 0.95):
            long = int(rng.integers(2, 9))
            picture[y:y + 2, x:min(x + long, size - 2)] = (70, 255, 110)
            x += long + 2
    for bar in range(8):
        tall = int(rng.integers(4, 26))
        picture[size - 4 - tall:size - 4, size - 44 + bar * 5:size - 41 + bar * 5] = (255, 176, 40)
    save("screen", picture)


def slime(seed):
    """Something that glows, in slow whorls."""
    rng, size = np.random.default_rng(seed), 64
    whorl = smooth(rng, size, size, 5, 5, 4)
    line = 1 - np.clip(np.abs(whorl - 0.5) * 9, 0, 1)
    save("slime", blend((14, 92, 16), (120, 255, 70), 0.35 * whorl + 0.65 * line))


def flesh(seed):
    """Something grown: dark and wet, with veins just under it."""
    rng, size = np.random.default_rng(seed), 64
    swell = smooth(rng, size, size, 6, 6, 4)
    vein = 1 - np.clip(np.abs(smooth(rng, size, size, 4, 5, 3) - 0.5) * 22, 0, 1)
    save("flesh", blend((62, 22, 26), (128, 46, 40), swell) * (1 - 0.45 * vein[..., None]) + vein[..., None] * np.array((66, 18, 44)) * 0.5)


if __name__ == "__main__":
    painted("tan", 101, (152, 132, 96), (106, 78, 56), (104, 104, 102), 1.0)
    painted("green", 102, (112, 134, 92), (104, 82, 60), (100, 104, 104), 1.0)
    painted("olive", 103, (72, 82, 48), (92, 62, 42), (78, 82, 84), 1.1)
    painted("ochre", 104, (142, 112, 66), (94, 68, 50), (108, 106, 102), 1.3)
    painted("brown", 105, (112, 82, 62), (74, 50, 38), (102, 96, 90), 1.2)
    painted("blue", 106, (78, 92, 116), (70, 62, 60), (120, 126, 134), 0.8)
    painted("steel", 107, (96, 102, 116), (72, 62, 58), (138, 142, 148), 0.8)
    painted("dark", 108, (46, 49, 58), (70, 52, 42), (92, 96, 102), 0.7)
    painted("white", 109, (214, 216, 212), (164, 158, 146), (130, 134, 138), 0.5)
    metal("pipe", 110, (96, 92, 88), (142, 136, 126), (128, 70, 34), 0.42)
    metal("rust", 111, (80, 56, 44), (116, 78, 54), (134, 84, 46), 0.5)
    metal("floor", 112, (82, 85, 92), (120, 121, 126), (116, 98, 68), 0.42)
    metal("slate", 113, (66, 70, 78), (98, 102, 110), (92, 80, 64), 0.36)
    metal("cobalt", 114, (54, 66, 96), (82, 98, 132), (88, 84, 84), 0.32)
    stone("concrete", 115, (84, 79, 73), (124, 118, 110), (62, 58, 54))
    tread(116)
    hazard(117)
    lamp(118)
    screen(119)
    slime(120)
    flesh(121)
    print(f"{len(list(OUT.glob('*.png')))} pictures in {OUT}")
