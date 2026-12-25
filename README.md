---
title: Tales Doom — Classic E1M1 Cover on Rusty Tales
type: overview
status: active
tags: [rusty-tales, doom-cover, fps-rpg, asset-studio]
summary: Public standalone Rusty Tales module stack recreating classic Doom E1M1 (Hangar) through full RPG mechanics under the hood, with 100% original VGA pixel art & audio and Asset Studio Hub project management.
pinned: true
---

# Tales Doom

A faithful, **full-RPG-under-the-hood** recreation of classic **Doom E1M1 (*Hangar*)** built as a modular **[Rusty Tales](https://github.com/FuzzySlipper/rusty-tales)** game — with **100% original VGA pixel art and audio**, zero external regeneration steps required to play, and full **[Asset Studio Hub](https://github.com/FuzzySlipper/asset-studio)** project management (docs, tasks, milestones, style guides, and image/audio generation workflows).

## Concept & Goals

1. **Pure Doom on the surface, full RPG under the hood:**
   - Every shot, punch, fireball, armor absorption, pain stagger, ammo spend, pickup, barrel blast, and enemy drop runs through Rusty Tales' real RPG ruleset engine (`attribute`, `skill`, `track`, `slot`, `item`, `action`, `check`, `damage_type`, `condition`, `loot_table`, `timed_action`, and `tactical_behavior`) — never an abbreviated shooter bypass.
   - Baseline Marine stats and dice expressions are tuned to establish authentic E1M1 feel and feature parity first.
2. **Modular foundation & graduated spin-off:**
   - The base stack (`doom-rules`, `doom-art`, `doom-e1m1`) stays focused on faithful solo-Marine E1M1 parity and serves as a clean public example of Rusty Tales + Asset Studio Hub workflows.
   - The 4-bot fireteam roguelike with 6.25 cm breakable small-cube voxels (`tales-rust`) grew out of this workspace and has graduated into its own standalone repository (`tales-rust`).
3. **Self-contained public demo (clone & play):**
   - Anyone cloning this repository gets all game definitions, level geometry, scripts, and original generated artwork/audio directly in git — no local WAD or regeneration step required to validate or play.
   - Includes a complete **Asset Studio Hub** setup (`asset-studio.json`, YAML-frontmattered `docs/`, doc templates, style profile, data collections, and a seedable task board) so it also serves as a public reference project for Asset Studio + Rusty Tales workflows.

## Attribution & Respectful Cover Notice

> *Tales Doom* is an unofficial, non-commercial, open-source tribute and technical demonstration inspired by id Software's classic shareware episode **Doom (1993)**, specifically **E1M1: Hangar**.
>
> **id Software / ZeniMax Media** own all original Doom designs, trademarks, and intellectual property. We make no claim of ownership over id Software's creative work — think of this repository as a respectful musical cover of a classic tune, clearly attributing the original composers.
>
> - **Pure game data** (level layouts, entity placements, weapon/monster tuning JSONs, and RPG rules) is authored as clean, fair-use data with clear attribution.
> - **All recognizable media** (wall/flat textures, 8-angle enemy sprites, weapon viewmodels, sky panorama, HUD portraits, sound effects, and synth-metal music) is newly created original art and audio inspired by the 1993 VGA aesthetic — **no original id Software textures, sprites, sounds, music, or WAD binaries are shipped in this repo.**
> - See [PROVENANCE.md](PROVENANCE.md) and [LICENSE](LICENSE) for full details.

## Repository Layout

```text
tales-doom/
  tales.json                      Rusty Tales workspace manifest (expects sibling ../rusty-tales)
  asset-studio.json               Asset Studio Hub project, PM, imggen, catalog & Workbench config
  AGENTS.md                       Agent workflow, full-RPG rules, IP hygiene & upstream task rules
  PROVENANCE.md                   Attribution, license boundary & original asset provenance ledger
  docs/
    design.md                     Full architecture, RPG mechanics mapping, upstream tasks & roadmap
    art-direction.md              Original 1993 VGA pixel-art & audio cover manifest + LoRA plan
    _templates/                   Asset Studio Hub Markdown doc templates
  modules/
    doom-rules/                   (Phase 1) Full-RPG ruleset, weapons, monsters, panels, scripts/*.ts
    doom-art/                     (Phase 1+) Original VGA textures, sprites, viewmodels, SFX, music
    doom-e1m1/                    (Phase 1) E1M1 Hangar PRMESH02, movers, hazards, secrets & exit
  tools/doom-import/              (Phase 1) Pure-.NET offline geometry/catalog converter
  scripts/
    seed-studio-tasks.sh          Seeds the demo Asset Studio Hub milestones, tasks & handoff
    smoke-test.sh                 (Phase 1) Validation & deterministic headless playtest runner
  tests/golden/                   (Phase 1) Deterministic headless transcripts
  local/                          Git-ignored: optional local reference scratch (never required)
```

## Quick Start

Requires the **.NET 10 SDK**, **Node.js >= 20** (for TypeScript checking/compilation during `tales module validate`), and a sibling checkout of **`../rusty-tales`**.

```bash
# 1. Seed the local Asset Studio Hub task board & handoff (for external clones / demo)
./scripts/seed-studio-tasks.sh

# 2. Open the project in Asset Studio Hub (docs, tasks, style guide, imggen, Workbench)
studio serve --dir .

# 3. Inspect live Rusty Tales schemas
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- schema
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- schema tactics
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- schema scripts

# 4. Validate modules & run in Rusty Tales (once Phase 1 populates modules/)
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/doom-rules
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/doom-art
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/doom-e1m1
TALES_WORKSPACES=$PWD rusty dev --project ../rusty-tales/src/RustyTales.Game/RustyTales.Game.csproj
```

## Documentation

- [Architecture & Design](docs/design.md) — Full-RPG mechanics mapping, E1M1 world conversion, upstream `rusty-tales` tasks (`#11702`–`#11706`), and phased roadmap.
- [VGA Art & Audio Direction](docs/art-direction.md) — Original cover asset checklist, 256-color VGA palette, LoRA experimentation plan, and SFX/music list.
- [Provenance & Attribution](PROVENANCE.md) — Licensing boundary, id Software attribution, and original asset generation records.
- [Agent Guidance](AGENTS.md) — Rules for working in this workspace, upstream task discipline, and Asset Studio Hub workflows.
