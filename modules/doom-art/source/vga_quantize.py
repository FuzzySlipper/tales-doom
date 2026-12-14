#!/usr/bin/env python3
"""Deterministic 1993 MS-DOS Mode 13h 256-color VGA palette, tiling, cutout & Bayer quantizer.

Converts high-res MOSS / Z-Image LivingWorlds v2 renders into crisp, authentic PC VGA pixel art
(zero cartoon outlines, cohesive industrial Phobos 256-color palette, subtle 4x4 Bayer ordered
dithering, horizontal/2D seamless tiling, and clean 1-bit sprite alpha extraction).
"""
from __future__ import annotations

import argparse
import math
from collections import deque
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image


def build_phobos_vga_palette() -> np.ndarray:
    """Build a 100% original 256-color 1993 MS-DOS Phobos VGA palette (256 x 3 uint8)."""
    colors: list[Tuple[int, int, int]] = []

    def add_ramp(stops: list[Tuple[int, int, int]], count: int) -> None:
        if count <= 1:
            colors.append(stops[0])
            return
        segs = len(stops) - 1
        for i in range(count):
            t = i / (count - 1)
            pos = t * segs
            idx = min(int(pos), segs - 1)
            frac = pos - idx
            c0, c1 = stops[idx], stops[idx + 1]
            r = int(round(c0[0] + (c1[0] - c0[0]) * frac))
            g = int(round(c0[1] + (c1[1] - c0[1]) * frac))
            b = int(round(c0[2] + (c1[2] - c0[2]) * frac))
            colors.append((max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))

    # 1. Neutral/cool gunmetal grays (32) — steel, concrete, sky, speculars
    add_ramp([(8, 9, 11), (36, 40, 46), (92, 99, 108), (168, 175, 182), (242, 244, 246)], 32)
    # 2. Warm stone / techbase olive-tan (28) — STARTAN-inspired paneling
    add_ramp([(20, 18, 13), (62, 56, 41), (118, 105, 76), (174, 155, 115), (224, 208, 172)], 28)
    # 3. Military olive drab & dark industrial olive (28) — weathered green-olive metal
    add_ramp([(14, 19, 11), (42, 52, 26), (76, 92, 46), (122, 138, 86), (178, 190, 146)], 28)
    # 4. Russet / Demon hide / oxidized rust brown (28) — Imps, rust streaks, grime
    add_ramp([(22, 11, 8), (64, 34, 22), (116, 65, 42), (166, 104, 70), (212, 154, 118)], 28)
    # 5. Deep umber / leather / mud / skin shadow (20)
    add_ramp([(16, 12, 10), (48, 36, 28), (88, 66, 50), (136, 106, 82)], 20)
    # 6. Caucasian / weathered Marine skin tones (12) — portraits & viewmodel hands
    add_ramp([(74, 46, 36), (132, 86, 66), (186, 132, 104), (228, 182, 152)], 12)
    # 7. Crimson / blood / alert lights / exit sign (22)
    add_ramp([(26, 6, 6), (88, 16, 14), (156, 28, 24), (214, 54, 42), (248, 128, 106)], 22)
    # 8. Amber / fire / hazard stripes / muzzle flash / ivory bone (22)
    add_ramp([(44, 24, 6), (124, 68, 14), (206, 128, 28), (246, 196, 72), (255, 246, 198)], 22)
    # 9. Toxic nukage green / CRT glow / green armor (20)
    add_ramp([(10, 26, 10), (24, 82, 24), (54, 158, 44), (108, 224, 72), (192, 252, 156)], 20)
    # 10. Cobalt / slate blue / UAC carpet & megaarmor (22)
    add_ramp([(10, 16, 30), (26, 44, 84), (48, 78, 134), (92, 126, 178), (158, 186, 218)], 22)
    # 11. Desaturated blue-gray slate (14) — Phobos overcast mountain clouds & steel
    add_ramp([(22, 26, 34), (56, 64, 78), (102, 112, 128), (158, 168, 182)], 14)
    # 12. Cyan / computer visor / blue visor sheen (8)
    add_ramp([(18, 52, 64), (42, 118, 140), (96, 186, 206), (178, 236, 248)], 8)

    assert len(colors) == 256, f"Expected 256 palette entries, got {len(colors)}"
    return np.array(colors, dtype=np.uint8)


BAYER_4X4 = (
    np.array(
        [
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ],
        dtype=np.float32,
    )
    / 16.0
    - 0.5
)


def quantize_vga(
    img: Image.Image,
    target_size: Tuple[int, int],
    palette: np.ndarray | None = None,
    dither_strength: float = 14.0,
    sharpen: float = 0.25,
    preserve_alpha: bool = False,
) -> Image.Image:
    """Downsample and quantize an image to authentic 1993 MS-DOS 256-color VGA."""
    if palette is None:
        palette = build_phobos_vga_palette()

    rgba = img.convert("RGBA")
    alpha_small = None
    if preserve_alpha:
        alpha_small = rgba.split()[3].resize(target_size, Image.Resampling.LANCZOS)
        a_arr = np.array(alpha_small, dtype=np.uint8)
        a_arr = np.where(a_arr >= 128, 255, 0).astype(np.uint8)
        alpha_small = Image.fromarray(a_arr, mode="L")

    rgb_small = rgba.convert("RGB").resize(target_size, Image.Resampling.LANCZOS)
    arr = np.array(rgb_small, dtype=np.float32)

    if sharpen > 0:
        padded = np.pad(arr, ((1, 1), (1, 1), (0, 0)), mode="edge")
        blur = (
            padded[:-2, :-2]
            + padded[:-2, 1:-1]
            + padded[:-2, 2:]
            + padded[1:-1, :-2]
            + padded[1:-1, 1:-1]
            + padded[1:-1, 2:]
            + padded[2:, :-2]
            + padded[2:, 1:-1]
            + padded[2:, 2:]
        ) / 9.0
        arr = np.clip(arr + (arr - blur) * sharpen, 0.0, 255.0)

    h, w, _ = arr.shape
    if dither_strength > 0:
        bayer = np.tile(BAYER_4X4, (math.ceil(h / 4), math.ceil(w / 4)))[:h, :w]
        arr = np.clip(arr + bayer[:, :, None] * dither_strength, 0.0, 255.0)

    pal = palette.astype(np.float32)
    flat = arr.reshape(-1, 3)
    out = np.empty_like(flat, dtype=np.uint8)
    chunk = 4096
    for start in range(0, flat.shape[0], chunk):
        px = flat[start : start + chunk]
        rmean = (px[:, None, 0] + pal[None, :, 0]) * 0.5
        dr = px[:, None, 0] - pal[None, :, 0]
        dg = px[:, None, 1] - pal[None, :, 1]
        db = px[:, None, 2] - pal[None, :, 2]
        dist = (2.0 + rmean / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rmean) / 256.0) * db * db
        idx = np.argmin(dist, axis=1)
        out[start : start + chunk] = palette[idx]

    quant_rgb = Image.fromarray(out.reshape(h, w, 3), mode="RGB")
    quant_rgba = quant_rgb.convert("RGBA")
    if preserve_alpha and alpha_small is not None:
        quant_rgba.putalpha(alpha_small)
    return quant_rgba


def make_seamless_tile(img: Image.Image, blend_fraction: float = 0.14, axis: str = "both") -> Image.Image:
    """Wrap-around half-shift blending along 'both', 'x' (horizontal only), or 'y'."""
    arr = np.array(img.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape

    def axis_mask(n: int) -> np.ndarray:
        m = np.ones(n, dtype=np.float32)
        bw = max(2, int(n * blend_fraction))
        ramp = 0.5 - 0.5 * np.cos(np.linspace(0, math.pi, bw, dtype=np.float32))
        m[:bw] = ramp
        m[-bw:] = ramp[::-1]
        return m

    if axis == "x":
        rolled = np.roll(arr, w // 2, axis=1)
        mask = axis_mask(w)[None, :, None]
        blended = arr * mask + rolled * (1.0 - mask)
    elif axis == "y":
        rolled = np.roll(arr, h // 2, axis=0)
        mask = axis_mask(h)[:, None, None]
        blended = arr * mask + rolled * (1.0 - mask)
    else:
        rolled = np.roll(np.roll(arr, h // 2, axis=0), w // 2, axis=1)
        mask = np.outer(axis_mask(h), axis_mask(w))[:, :, None]
        blended = arr * mask + rolled * (1.0 - mask)

    return Image.fromarray(np.clip(blended, 0, 255).astype(np.uint8), mode="RGB")


def extract_sprite_alpha(
    img: Image.Image,
    tolerance: float = 34.0,
    key_rgb: Tuple[int, int, int] | None = None,
    despill: bool = True,
) -> Image.Image:
    """Border flood-fill background removal for sprites rendered on a uniform backdrop.

    Samples corner/border median color if key_rgb is None, flood-fills connected border
    pixels within color distance tolerance, cleans 1px fringe halos, and returns RGBA.
    """
    rgb = np.array(img.convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape

    if key_rgb is None:
        # Median of top, left, right border strips (avoiding bottom shadow if any)
        samples = np.concatenate(
            [
                rgb[0:6, :, :].reshape(-1, 3),
                rgb[:, 0:6, :].reshape(-1, 3),
                rgb[:, w - 6 : w, :].reshape(-1, 3),
            ],
            axis=0,
        )
        bg = np.median(samples, axis=0)
    else:
        bg = np.array(key_rgb, dtype=np.float32)

    dist = np.sqrt(np.sum((rgb - bg[None, None, :]) ** 2, axis=2))
    is_bg = np.zeros((h, w), dtype=bool)
    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()

    # Seed from all 4 borders where close to bg color
    seed_tol = tolerance * 1.15
    for x in range(w):
        for y in (0, h - 1):
            if dist[y, x] <= seed_tol and not visited[y, x]:
                visited[y, x] = True
                is_bg[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if dist[y, x] <= seed_tol and not visited[y, x]:
                visited[y, x] = True
                is_bg[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx]:
                if dist[ny, nx] <= tolerance:
                    visited[ny, nx] = True
                    is_bg[ny, nx] = True
                    q.append((ny, nx))

    alpha = np.where(is_bg, 0, 255).astype(np.uint8)
    # Remove tiny isolated bg fringe specks or magenta spill on 1px outer ring
    if despill and key_rgb is not None:
        # If magenta key (e.g. 255, 0, 255), clamp excess magenta on border pixels
        r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        if key_rgb[0] > 180 and key_rgb[2] > 180 and key_rgb[1] < 80:
            edge = (alpha > 0) & (dist < tolerance * 1.9)
            avg_rb = np.minimum(r, b)
            spill = np.maximum(0.0, avg_rb - g)
            rgb[:, :, 0] = np.where(edge, np.clip(r - spill * 0.7, 0, 255), r)
            rgb[:, :, 2] = np.where(edge, np.clip(b - spill * 0.7, 0, 255), b)

    rgba = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), alpha])
    return Image.fromarray(rgba, mode="RGBA")


def crop_and_fit_sprite(
    rgba: Image.Image,
    target_size: Tuple[int, int],
    bottom_margin: int = 2,
    side_margin: int = 3,
    top_margin: int = 2,
    anchor: str = "bottom",
) -> Image.Image:
    """Tight-crop an RGBA sprite to its non-transparent bbox and fit into target_size."""
    bbox = rgba.getbbox()
    if bbox is None:
        return rgba.resize(target_size, Image.Resampling.LANCZOS)
    cropped = rgba.crop(bbox)
    tw, th = target_size
    avail_w = max(1, tw - 2 * side_margin)
    avail_h = max(1, th - top_margin - bottom_margin)
    scale = min(avail_w / cropped.width, avail_h / cropped.height)
    nw = max(1, int(round(cropped.width * scale)))
    nh = max(1, int(round(cropped.height * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ox = (tw - nw) // 2
    if anchor == "bottom":
        oy = th - bottom_margin - nh
    else:
        oy = (th - nh) // 2
    canvas.paste(resized, (ox, oy), resized)
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description="Quantize image(s) to Phobos 1993 256-color VGA.")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=int, default=128)
    parser.add_argument("--height", type=int, default=128)
    parser.add_argument("--dither", type=float, default=14.0)
    parser.add_argument("--sharpen", type=float, default=0.25)
    parser.add_argument("--seamless", choices=["none", "both", "x", "y"], default="none")
    parser.add_argument("--alpha", action="store_true")
    parser.add_argument("--cutout", action="store_true", help="Run border flood-fill alpha cutout")
    parser.add_argument("--upscale", type=int, default=1)
    args = parser.parse_args()

    img = Image.open(args.input)
    if args.cutout:
        img = extract_sprite_alpha(img)
        args.alpha = True
    if args.seamless != "none":
        img = make_seamless_tile(img, axis=args.seamless)
    out = quantize_vga(
        img,
        (args.width, args.height),
        dither_strength=args.dither,
        sharpen=args.sharpen,
        preserve_alpha=args.alpha,
    )
    if args.upscale > 1:
        out = out.resize((out.width * args.upscale, out.height * args.upscale), Image.Resampling.NEAREST)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    out.save(args.output)
    print(f"Saved {args.output} ({out.width}x{out.height})")


if __name__ == "__main__":
    main()
