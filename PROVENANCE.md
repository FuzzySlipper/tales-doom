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
| Style Profile | — | `modules/doom-art/source/style.json` | Phobos Industrial VGA 256-color palette & prompt spec | Authored |
| Wall & Flat Textures | `modules/doom-art/textures/` | `modules/doom-art/source/textures/` | 19 original procedural 64×64 VGA starter textures (M1); M2 upgrades via ComfyUI / VGA LoRA | Starter Shipped |
| Enemy, Barrel & Pickup Sprites | `modules/doom-art/sprites/` | `modules/doom-art/source/sprites/` | 9 original procedural VGA starter sheets/icons (M1); M2 upgrades to 8-angle animated sheets | Starter Shipped |
| First-Person Weapon Viewmodels | `modules/doom-art/viewmodels/` | `modules/doom-art/source/viewmodels/` | Original fist/pistol/shotgun VGA viewmodel frames + muzzle flashes | Planned |
| Phobos Sky Panorama | `modules/doom-art/skies/` | `modules/doom-art/source/skies/` | Original procedural 512×256 seamless Phobos mountain sky (M1); M2 upgrades via VGA LoRA | Starter Shipped |
| HUD Marine Portraits | `modules/doom-art/portraits/` | `modules/doom-art/source/portraits/` | Original procedural VGA Marine starter portrait (M1); M2 upgrades via `studio portrait` | Starter Shipped |
| SFX & Synth Metal Music | `modules/doom-art/audio/` | `modules/doom-art/source/audio/` | Original retro weapon/door/lift/explosion/pain SFX & E1M1-inspired rock track | Planned |
