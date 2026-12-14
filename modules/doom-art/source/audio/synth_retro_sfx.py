#!/usr/bin/env python3
"""Synthesize 100% original 1993 MS-DOS Sound Blaster 16 retro SFX for Tales Doom (E1M1)."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 22050
OUT_DIR = Path("/home/agent/dev/tales-doom/modules/doom-art/audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def env_exp(n: int, decay: float, attack_ms: float = 2.0) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / SR
    att = max(1, int(SR * attack_ms / 1000.0))
    e = np.exp(-t * decay)
    e[:att] *= np.linspace(0.0, 1.0, att)
    return e


def bp(x: np.ndarray, lo: float, hi: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = signal.butter(order, [max(20.0, lo) / nyq, min(nyq * 0.95, hi) / nyq], btype="band", output="sos")
    return signal.sosfilt(sos, x)


def lp(x: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = signal.butter(order, min(nyq * 0.95, cutoff) / nyq, btype="low", output="sos")
    return signal.sosfilt(sos, x)


def hp(x: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    nyq = SR * 0.5
    sos = signal.butter(order, max(20.0, cutoff) / nyq, btype="high", output="sos")
    return signal.sosfilt(sos, x)


def sb16_crunch(x: np.ndarray, drive: float = 1.6, bits: int = 10) -> np.ndarray:
    """Authentic 1993 Sound Blaster 16 grit: soft saturation + light DAC quantization."""
    y = np.tanh(x * drive) / np.tanh(drive)
    levels = float(2 ** (bits - 1))
    y = np.round(y * levels) / levels
    peak = np.max(np.abs(y)) + 1e-9
    return (y / peak) * 0.92


def write_ogg(name: str, samples: np.ndarray, gain: float = 0.92) -> Path:
    y = np.asarray(samples, dtype=np.float64)
    # Apply short tail fade to guarantee click-free edges
    fade = min(len(y) // 10, int(SR * 0.012))
    if fade > 1:
        y[-fade:] *= np.linspace(1.0, 0.0, fade)
    peak = np.max(np.abs(y)) + 1e-9
    y = np.clip((y / peak) * gain, -1.0, 1.0)
    pcm = (y * 32767.0).astype(np.int16)

    out_ogg = OUT_DIR / f"{name}.ogg"
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp:
        wavfile.write(tmp.name, SR, pcm)
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-c:a", "libvorbis", "-q:a", "5", str(out_ogg)],
            check=True,
        )
    print(f"  wrote {out_ogg.name} ({len(pcm)/SR:.2f}s, {out_ogg.stat().st_size} bytes)")
    return out_ogg


def sfx_fist_punch() -> np.ndarray:
    r = rng(101)
    n = int(SR * 0.28)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (160 * np.exp(-t * 18) + 45) * t) * env_exp(n, 16, 1.5)
    slap = bp(r.standard_normal(n), 350, 2400) * env_exp(n, 28, 1.0)
    return sb16_crunch(thump * 1.1 + slap * 0.7, drive=1.8)


def sfx_pistol_fire() -> np.ndarray:
    r = rng(102)
    n = int(SR * 0.36)
    t = np.arange(n) / SR
    # Sharp 9mm snap + resonant metallic slide bark + room tail
    crack = bp(r.standard_normal(n), 800, 6800) * env_exp(n, 32, 0.5)
    body = bp(r.standard_normal(n), 180, 1100) * env_exp(n, 14, 1.0)
    punch = np.sin(2 * np.pi * (280 * np.exp(-t * 25) + 68) * t) * env_exp(n, 18, 0.5)
    tail = lp(r.standard_normal(n), 900) * env_exp(n, 9, 4.0) * 0.35
    return sb16_crunch(crack * 1.3 + body * 1.1 + punch * 1.0 + tail, drive=2.4)


def sfx_shotgun_fire() -> np.ndarray:
    r = rng(103)
    n = int(SR * 0.92)
    t = np.arange(n) / SR
    # 0.00-0.45s: Massive 12-gauge boom + crack
    boom = np.sin(2 * np.pi * (220 * np.exp(-t * 14) + 38) * t) * env_exp(n, 7.5, 0.5)
    blast_hi = bp(r.standard_normal(n), 600, 6500) * env_exp(n, 14, 0.5)
    blast_lo = lp(r.standard_normal(n), 750) * env_exp(n, 6.0, 1.0)
    y = boom * 1.4 + blast_hi * 1.2 + blast_lo * 1.3
    # 0.42s & 0.58s: Signature mechanical pump-action CHK-CHK!
    for offset_s, f_lo, f_hi in [(0.42, 1200, 4200), (0.58, 1600, 5200)]:
        i0 = int(offset_s * SR)
        m = int(0.11 * SR)
        chk = bp(r.standard_normal(m), f_lo, f_hi) * env_exp(m, 34, 2.0)
        clack = np.sin(2 * np.pi * 680 * np.arange(m) / SR) * env_exp(m, 55, 1.0) * 0.35
        y[i0 : i0 + m] += (chk * 0.85 + clack)
    return sb16_crunch(y, drive=2.5)


def sfx_imp_fireball() -> np.ndarray:
    r = rng(104)
    n = int(SR * 0.48)
    t = np.arange(n) / SR
    whoosh = bp(r.standard_normal(n), 450, 3200) * env_exp(n, 7.0, 18.0)
    sweep = np.sin(2 * np.pi * (520 * np.exp(-t * 3.5) + 120) * t) * env_exp(n, 8.0, 8.0)
    sizzle = hp(r.standard_normal(n), 3200) * env_exp(n, 10.0, 10.0) * 0.45
    return sb16_crunch(whoosh * 1.2 + sweep * 0.55 + sizzle, drive=2.0)


def sfx_imp_hit() -> np.ndarray:
    r = rng(105)
    n = int(SR * 0.44)
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * (140 * np.exp(-t * 10) + 42) * t) * env_exp(n, 9.0, 1.0)
    crackle = bp(r.standard_normal(n), 350, 4200) * env_exp(n, 11.0, 2.0)
    return sb16_crunch(thud * 1.2 + crackle * 1.1, drive=2.3)


def sfx_barrel_explode() -> np.ndarray:
    r = rng(106)
    n = int(SR * 1.25)
    t = np.arange(n) / SR
    sub = np.sin(2 * np.pi * (135 * np.exp(-t * 6.0) + 28) * t) * env_exp(n, 3.2, 1.5)
    roar = lp(r.standard_normal(n), 950) * env_exp(n, 3.0, 2.0)
    shrapnel = bp(r.standard_normal(n), 1100, 5800) * env_exp(n, 7.5, 1.0)
    return sb16_crunch(sub * 1.5 + roar * 1.6 + shrapnel * 0.9, drive=2.8)


def sfx_door_open() -> np.ndarray:
    r = rng(107)
    n = int(SR * 0.85)
    t = np.arange(n) / SR
    # Pneumatic hiss + rising hydraulic grind
    hiss = hp(r.standard_normal(n), 2200) * env_exp(n, 5.5, 10.0) * 0.5
    freq = 92 + 58 * (t / 0.85)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    grind = (signal.sawtooth(phase) * 0.4 + np.sin(phase * 2.0) * 0.3) * np.sin(np.pi * t / 0.85)
    clunk = bp(r.standard_normal(n), 180, 900) * env_exp(n, 24, 1.0)
    return sb16_crunch(lp(grind, 1100) * 0.9 + hiss + clunk * 0.9, drive=1.9)


def sfx_door_close() -> np.ndarray:
    r = rng(108)
    n = int(SR * 0.82)
    t = np.arange(n) / SR
    freq = 148 - 64 * (t / 0.82)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    grind = (signal.sawtooth(phase) * 0.4 + np.sin(phase * 1.5) * 0.3) * np.sin(np.pi * t / 0.82)
    y = lp(grind, 950) * 0.85
    # Heavy latch slam at 0.62s
    i0 = int(0.62 * SR)
    m = n - i0
    ts = np.arange(m) / SR
    slam = np.sin(2 * np.pi * (120 * np.exp(-ts * 18) + 36) * ts) * env_exp(m, 14, 1.0)
    metal = bp(r.standard_normal(m), 300, 2600) * env_exp(m, 22, 1.0)
    y[i0:] += slam * 1.4 + metal * 0.9
    return sb16_crunch(y, drive=2.1)


def sfx_lift_move() -> np.ndarray:
    r = rng(109)
    n = int(SR * 0.78)
    t = np.arange(n) / SR
    hum = (np.sin(2 * np.pi * 64 * t) + 0.5 * signal.sawtooth(2 * np.pi * 128 * t)) * np.sin(np.pi * t / 0.78)
    rumble = bp(r.standard_normal(n), 80, 420) * np.sin(np.pi * t / 0.78)
    clunk = bp(r.standard_normal(n), 250, 1400) * env_exp(n, 26, 1.0)
    return sb16_crunch(lp(hum, 600) * 0.7 + rumble * 0.9 + clunk * 0.8, drive=1.8)


def sfx_switch_use() -> np.ndarray:
    r = rng(110)
    n = int(SR * 0.32)
    t = np.arange(n) / SR
    clack = bp(r.standard_normal(n), 700, 4200) * env_exp(n, 45, 0.5)
    relay = np.sin(2 * np.pi * 540 * t) * env_exp(n, 24, 1.0) * 0.5
    i0 = int(0.08 * SR)
    m = n - i0
    tm = np.arange(m) / SR
    chime = (np.sin(2 * np.pi * 880 * tm) + 0.4 * np.sin(2 * np.pi * 1320 * tm)) * env_exp(m, 16, 1.5)
    y = clack * 1.1 + relay
    y[i0:] += chime * 0.65
    return sb16_crunch(y, drive=1.5)


def sfx_item_pickup() -> np.ndarray:
    n = int(SR * 0.24)
    t = np.arange(n) / SR
    # Crisp 1993 two-step metallic retro pickup chime
    f = np.where(t < 0.08, 660.0, 990.0)
    phase = 2 * np.pi * np.cumsum(f) / SR
    tone = (np.sin(phase) + 0.35 * signal.square(phase) * 0.5) * env_exp(n, 14, 1.5)
    return sb16_crunch(lp(tone, 3600), drive=1.4)


def sfx_weapon_pickup() -> np.ndarray:
    r = rng(111)
    n = int(SR * 0.45)
    t = np.arange(n) / SR
    y = np.zeros(n)
    # Double metallic bolt rack + triumphant power fifth
    for off, fl, fh in [(0.02, 1300, 4600), (0.14, 1800, 5800)]:
        i0 = int(off * SR)
        m = int(0.11 * SR)
        y[i0 : i0 + m] += bp(r.standard_normal(m), fl, fh) * env_exp(m, 30, 1.0)
    chord = (np.sin(2 * np.pi * 330 * t) + 0.7 * np.sin(2 * np.pi * 495 * t) + 0.5 * np.sin(2 * np.pi * 660 * t)) * env_exp(n, 8, 12.0)
    return sb16_crunch(y * 1.2 + lp(chord, 2400) * 0.55, drive=1.8)


def sfx_enemy_alert() -> np.ndarray:
    r = rng(112)
    n = int(SR * 0.56)
    t = np.arange(n) / SR
    # Formant-filtered guttural monster snarl
    f0 = 135 + 45 * np.sin(2 * np.pi * 5.0 * t) - 40 * (t / 0.56)
    phase = 2 * np.pi * np.cumsum(f0) / SR
    glottal = signal.sawtooth(phase) + 0.45 * r.standard_normal(n)
    formant = bp(glottal, 320, 980) * 1.1 + bp(glottal, 1200, 2100) * 0.6
    return sb16_crunch(formant * env_exp(n, 3.8, 18.0), drive=2.6)


def sfx_enemy_pain() -> np.ndarray:
    r = rng(113)
    n = int(SR * 0.34)
    t = np.arange(n) / SR
    f0 = 195 * np.exp(-t * 2.8) + 75
    phase = 2 * np.pi * np.cumsum(f0) / SR
    raw = signal.sawtooth(phase) + 0.5 * r.standard_normal(n)
    formant = bp(raw, 400, 1500)
    return sb16_crunch(formant * env_exp(n, 8.5, 4.0), drive=2.4)


def sfx_enemy_death() -> np.ndarray:
    r = rng(114)
    n = int(SR * 0.72)
    t = np.arange(n) / SR
    f0 = 165 * np.exp(-t * 2.4) + 46
    phase = 2 * np.pi * np.cumsum(f0) / SR
    groan = bp(signal.sawtooth(phase) + 0.4 * r.standard_normal(n), 240, 1250) * env_exp(n, 3.6, 12.0)
    # Body collapse thud at 0.45s
    i0 = int(0.45 * SR)
    m = n - i0
    tm = np.arange(m) / SR
    thud = np.sin(2 * np.pi * (95 * np.exp(-tm * 16) + 32) * tm) * env_exp(m, 14, 2.0)
    y = groan
    y[i0:] += thud * 1.1
    return sb16_crunch(y, drive=2.3)


def sfx_player_pain() -> np.ndarray:
    r = rng(115)
    n = int(SR * 0.36)
    t = np.arange(n) / SR
    f0 = 148 * np.exp(-t * 3.0) + 68
    phase = 2 * np.pi * np.cumsum(f0) / SR
    grunt = bp(signal.sawtooth(phase) + 0.35 * r.standard_normal(n), 280, 1150) * env_exp(n, 7.5, 5.0)
    hit = np.sin(2 * np.pi * (150 * np.exp(-t * 20) + 48) * t) * env_exp(n, 18, 1.0)
    return sb16_crunch(grunt * 0.9 + hit * 1.1, drive=2.2)


def sfx_nukage_sizzle() -> np.ndarray:
    r = rng(116)
    n = int(SR * 0.52)
    t = np.arange(n) / SR
    fizz = hp(r.standard_normal(n), 2600) * (0.65 + 0.35 * np.sin(2 * np.pi * 17 * t)) * env_exp(n, 4.2, 15.0)
    bubbles = bp(r.standard_normal(n), 420, 1400) * (np.sin(2 * np.pi * 23 * t) > 0.65) * env_exp(n, 4.5, 10.0)
    return sb16_crunch(fizz * 0.9 + bubbles * 0.8, drive=1.7)


def sfx_footstep_metal() -> np.ndarray:
    r = rng(117)
    n = int(SR * 0.16)
    t = np.arange(n) / SR
    clank = bp(r.standard_normal(n), 400, 3200) * env_exp(n, 38, 1.0)
    thump = np.sin(2 * np.pi * (130 * np.exp(-t * 24) + 52) * t) * env_exp(n, 28, 1.0)
    return sb16_crunch(clank * 0.8 + thump * 1.0, drive=1.6)


def main() -> None:
    print("Synthesizing 18 original 1993 Sound Blaster 16 retro SFX...")
    clips = [
        ("sfx_fist_punch", sfx_fist_punch),
        ("sfx_pistol_fire", sfx_pistol_fire),
        ("sfx_shotgun_fire", sfx_shotgun_fire),
        ("sfx_imp_fireball", sfx_imp_fireball),
        ("sfx_imp_hit", sfx_imp_hit),
        ("sfx_barrel_explode", sfx_barrel_explode),
        ("sfx_door_open", sfx_door_open),
        ("sfx_door_close", sfx_door_close),
        ("sfx_lift_move", sfx_lift_move),
        ("sfx_switch_use", sfx_switch_use),
        ("sfx_item_pickup", sfx_item_pickup),
        ("sfx_weapon_pickup", sfx_weapon_pickup),
        ("sfx_enemy_alert", sfx_enemy_alert),
        ("sfx_enemy_pain", sfx_enemy_pain),
        ("sfx_enemy_death", sfx_enemy_death),
        ("sfx_player_pain", sfx_player_pain),
        ("sfx_nukage_sizzle", sfx_nukage_sizzle),
        ("sfx_footstep_metal", sfx_footstep_metal),
    ]
    for name, fn in clips:
        write_ogg(name, fn())
    print("All 18 retro SFX synthesized cleanly!")


if __name__ == "__main__":
    main()
