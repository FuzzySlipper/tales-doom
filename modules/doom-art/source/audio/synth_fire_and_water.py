#!/usr/bin/env python3
"""Synthesize the loops of fire and water and the steps in it for Tales Doom. The loops have no seam: all in them goes round."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile

SR = 22050
OUT_DIR = Path(__file__).resolve().parents[2] / "audio"


def noise(r: np.random.Generator, n: int, lo: float, hi: float, tilt: float = 0.0) -> np.ndarray:
    """Noise from lo to hi Hz that ends where it begins; tilt is its slope, -1 for 6 dB less an octave."""
    f = np.fft.rfftfreq(n, 1 / SR)
    at = np.maximum(f, 1.0)
    shape = (at / np.sqrt(lo * hi)) ** tilt / np.sqrt(1 + (lo / at) ** 6) / np.sqrt(1 + (at / hi) ** 6)
    shape[0] = 0
    x = np.fft.irfft(shape * np.exp(2j * np.pi * r.random(len(f))), n)
    return x / np.std(x)


def swell(r: np.random.Generator, n: int, rate: float, depth: float) -> np.ndarray:
    """A level that wanders round 1 about `rate` times a second."""
    return np.maximum(0.05, 1 + depth * noise(r, n, rate / 4, rate))


def add(into: np.ndarray, at: int, what: np.ndarray) -> None:
    into[(at + np.arange(len(what))) % len(into)] += what


def crackles(r: np.random.Generator, n: int, a_second: float) -> np.ndarray:
    """Pops of resin: many faint ones and a few loud."""
    out = np.zeros(n)
    for _ in range(int(a_second * n / SR)):
        length = int(SR * r.uniform(0.004, 0.03))
        t = np.arange(length) / SR
        pop = (r.standard_normal(length) + 1.5 * np.sin(2 * np.pi * r.uniform(900, 4200) * t)) * np.exp(-t * r.uniform(150, 700))
        add(out, r.integers(n), pop * r.pareto(1.8) * 0.12)
    return np.clip(out, -2.2, 2.2)


def bubbles(r: np.random.Generator, n: int, a_second: float, lo: float, hi: float) -> np.ndarray:
    """Drops that close over: short tones that rise."""
    out = np.zeros(n)
    for _ in range(int(a_second * n / SR)):
        length = int(SR * r.uniform(0.012, 0.06))
        t = np.arange(length) / SR
        pitch = np.exp(r.uniform(np.log(lo), np.log(hi)))
        add(out, r.integers(n), np.sin(2 * np.pi * pitch * (t + 4 * t * t)) * np.exp(-t * 90) * r.uniform(0.1, 1))
    return out


def loop_fire() -> np.ndarray:
    r, n = np.random.default_rng(201), SR * 7
    roar = noise(r, n, 45, 260, -0.8) * swell(r, n, 5, 0.35)
    breath = noise(r, n, 260, 1500, -0.7) * swell(r, n, 7, 0.45)
    return 0.55 * roar + 0.22 * breath + 0.05 * noise(r, n, 1500, 6000) + 0.9 * crackles(r, n, 38)


def loop_burner() -> np.ndarray:
    r, n = np.random.default_rng(202), SR * 5
    roar = noise(r, n, 60, 420, -0.6) * swell(r, n, 11, 0.3)
    return 0.7 * roar + 0.3 * noise(r, n, 400, 2600, -0.5) * swell(r, n, 9, 0.25) + 0.4 * crackles(r, n, 9)


def loop_water_jet() -> np.ndarray:
    r, n = np.random.default_rng(203), SR * 5
    hiss = noise(r, n, 700, 7000, -0.4) * swell(r, n, 6, 0.12)
    return 0.55 * hiss + 0.5 * noise(r, n, 70, 420, -0.5) * swell(r, n, 8, 0.3) + 0.12 * bubbles(r, n, 160, 300, 1200)


def loop_water_fall() -> np.ndarray:
    r, n = np.random.default_rng(204), SR * 6
    splash = noise(r, n, 350, 4200, -0.6) * swell(r, n, 9, 0.3)
    return 0.45 * splash + 0.25 * noise(r, n, 90, 350, -0.4) * swell(r, n, 6, 0.4) + 0.3 * bubbles(r, n, 240, 350, 1700)


def sfx_wade(seed: int) -> np.ndarray:
    r, n = np.random.default_rng(seed), int(SR * r_len(seed))
    t = np.arange(n) / SR
    rise = r.uniform(0.05, 0.09)
    push = noise(r, n, 160, 900, -0.6) * np.minimum(t / rise, 1) * np.exp(-np.maximum(t - rise, 0) * 11)
    spray = noise(r, n, 900, 5000, -0.6) * np.minimum(t / (2 * rise), 1) ** 2 * np.exp(-np.maximum(t - 2 * rise, 0) * 9)
    wet = bubbles(r, n, 60, 300, 1100) * np.minimum(t / rise, 1) * np.exp(-t * 4)
    return (0.6 * push + 0.35 * spray + 0.5 * wet) * np.minimum(1, (n - np.arange(n)) / (SR * 0.05))


def r_len(seed: int) -> float:
    return 0.5 + 0.05 * (seed % 3)


def write(name: str, x: np.ndarray, peak: float) -> None:
    y = np.tanh(1.3 * x / np.percentile(np.abs(x), 99.5))
    pcm = np.round(y / np.max(np.abs(y)) * peak * 32767).astype(np.int16)
    out = OUT_DIR / f"{name}.ogg"
    with tempfile.NamedTemporaryFile(suffix=".wav") as wav:
        wavfile.write(wav.name, SR, pcm)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav.name, "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", "5", str(out)], check=True)
    print(f"  {out.name}: {len(pcm) / SR:.2f} s, {out.stat().st_size} bytes, {20 * np.log10(np.std(pcm / 32767)):.1f} dB RMS")


def main() -> None:
    write("loop_fire", loop_fire(), 0.9)
    write("loop_burner", loop_burner(), 0.9)
    write("loop_water_jet", loop_water_jet(), 0.9)
    write("loop_water_fall", loop_water_fall(), 0.9)
    for i in (1, 2, 3):
        write(f"sfx_wade_{i}", sfx_wade(210 + i), 0.9)


if __name__ == "__main__":
    main()
