---
title: Provenance, Attribution & Licensing
type: policy
status: active
tags: [provenance, licensing, attribution, ip-hygiene]
summary: Explicit id Software tribute attribution, MIT license scope, zero-copied-media rule, and provenance ledger for all shipped original art, audio, and game data.
pinned: true
---

# Provenance, Attribution & Licensing

## 1. Attribution to id Software (Respectful Cover Notice)

**Tales Doom** is an unofficial, non-commercial, open-source tribute and technical demonstration inspired by **id Software's** 1993 shareware classic **Doom** — specifically **Episode 1, Mission 1 (*Hangar*)**.

- **id Software / ZeniMax Media** own all original Doom game designs, trademarks, visual designs, sounds, music, and intellectual property.
- This repository makes **no claim of ownership** over Doom or id Software's creative work, and is neither affiliated with nor endorsed by id Software or ZeniMax Media.
- In the spirit of a respectful musical cover that explicitly credits the original songwriters, we attribute the level flow, encounter cadence, and classic E1M1 concept directly to id Software while supplying our own engine implementation (via [Rusty Tales](https://github.com/FuzzySlipper/rusty-tales)) and **100% original visual and audio renditions**.

## 2. Licensing & Content Boundaries

| Content Category | Shipped in Git? | License & Provenance |
| --- | :---: | --- |
| Repository code, tools (`tools/doom-import/`), scripts, docs, bounded TypeScript | Yes | **MIT License** ([LICENSE](LICENSE)) |
| Pure game data (RPG rulesets in `modules/doom-rules/`, E1M1 layout/geometry `PRMESH02`, placements, tuning JSONs in `modules/doom-e1m1/`) | Yes | **MIT License** for our authored JSON/binary representation; game design inspiration explicitly attributed to id Software's Doom E1M1 (1993) |
| Original VGA pixel-art textures, 8-view sprites, weapon viewmodels, Phobos sky panorama, HUD portraits (`modules/doom-art/`) | Yes | **MIT License** — 100% newly generated original renditions created through our Asset Studio image/LoRA/pixel-art pipelines; zero copied id Software pixels |
| Original retro SFX & synth-metal soundtrack (`modules/doom-art/audio/`) | Yes | **MIT License** — 100% newly synthesized/generated original audio; zero copied id Software DMX/MUS lumps |
| Any third-party CC0 props (if adopted, e.g. Kenney Factory Kit CC0) | Optional | Retains original CC0 notice & hash ledger in this file |
| Any transitory id Software WAD / reference measurements used locally during authoring | **Never** (`local/`, git-ignored) | Strictly local offline reference only; never committed and never required to build, validate, or play |

## 3. Original Asset Provenance Ledger

Every shipped original asset family under `modules/doom-art/` records its authoring workflow, prompt/LoRA recipe, seed, and export steps in `modules/doom-art/source/` (excluded from `.rpak` containers via `.rusty-exclude`, while keeping final runtime files committed for zero-regeneration play).

| Asset Family | Runtime Path | Source Workspace | Generation Method / Provenance | Status |
| --- | --- | --- | --- | --- |
| Style Profile & Quantizer | — | `modules/doom-art/source/style.json`, `vga_quantize.py` | Locked MOSS Image Base bf16 + `wy-livingworlds-v2-moss` @ 1.0 + deterministic Mode 13h 256-color Bayer quantizer (calibrated in Task `#4`) | Shipped |
| Wall & Flat Textures | `modules/doom-art/textures/` | `modules/doom-art/source/imggen/workflows/phobos-moss-texture/` | 19 original 128×128 RGBA Mode 13h VGA textures generated on `den-nimo` via MOSS LivingWorlds v2 + seamless wrapping & Bayer quantization | Shipped |
| Voxel Relief: Kit, Surfaces & Pictures | `modules/doom-art/relief.json`, `modules/doom-art/textures/relief/` | `modules/doom-art/source/relief/` | Original wall pieces (panels, vents, pipes, lamps, doors, terminals, the reactor's windows and growths) and props (crates, barricades, columns, bulkheads, terminals) built cube by cube in `make_kit.py`, `works.py`, `reactor.py` and `props.py`, and 21 tileable pictures of one pixel to a cube computed by `make_pictures.py` (NumPy noise, seams and rivets from a fixed seed). No generated image, photograph or game asset went into them | Shipped |
| Phobos Sky Panorama | `modules/doom-art/skies/` | `modules/doom-art/source/imggen/workflows/phobos-moss-sky/` | Original 512×256 RGBA 360° seamlessly wrapped overcast Phobos skyline generated via MOSS LivingWorlds v2 | Shipped |
| Enemy, Barrel & Pickup Sprites | `modules/doom-art/sprites/` | `modules/doom-art/source/imggen/workflows/phobos-moss-sprite/` | MOSS LivingWorlds v2 hero concepts expanded into identity-locked 5-view mirrored-to-8-angle `directional_stills` turnarounds, walk strides, attacks, and pain/collapse/corpse frames via Nano Banana 3 (`gemini-nano-banana-3`), quantized to Mode 13h 256-color VGA (`96×96` RGBA) + MOSS Hazard Drum & 9 E1M1 pickups (`64×64` RGBA) | Shipped |
| First-Person Weapon Viewmodels | `modules/doom-art/viewmodels/` | `modules/doom-art/source/imggen/workflows/phobos-moss-viewmodel/` | MOSS LivingWorlds v2 idle hero viewmodels expanded into identity-locked 3-frame animation strips (`vm_fist`, `vm_pistol`, `vm_shotgun` @ `320×168` RGBA) via Nano Banana 3 + `vm_muzzle_flash`, quantized to Mode 13h VGA | Shipped |
| HUD Marine Portraits | `modules/doom-art/portraits/` | `modules/doom-art/source/imggen/workflows/phobos-moss-portrait/` | MOSS LivingWorlds v2 hero Marine portrait expanded into identity-locked 6-state damage/grin progression (`healthy`, `scuffed`, `bruised`, `bloodied`, `critical`, `grin` @ `64×64` RGBA) via Nano Banana 3, quantized to Mode 13h VGA | Shipped |
| SFX & Synth Metal Music | `modules/doom-art/audio/` | `modules/doom-art/source/audio/synth_retro_sfx.py` | 18 original Sound Blaster 16 DSP-synthesized retro SFX (`.ogg`) + original 2m52s synth-metal E1M1 cover (`music_e1m1_cover.ogg`, Lyria 3.5, -16 LUFS) | Shipped |
| Fire & Water Loops, Wading | `modules/doom-art/audio/` | `modules/doom-art/source/audio/synth_fire_and_water.py` | 4 original synthesized loops (`loop_fire`, `loop_burner`, `loop_water_jet`, `loop_water_fall`) and 3 wading steps (`sfx_wade_1` to `3`); no recordings used | Shipped |
