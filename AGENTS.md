---
title: Tales Doom — Agent Guidance
type: guide
status: active
tags: [agents, workflow, rusty-tales, asset-studio, ip-hygiene]
summary: Ownership boundaries, full-RPG-under-the-hood invariant, public-repo IP hygiene, upstream rusty-tales task policy, and Asset Studio Hub workflow.
pinned: true
---

# Tales Doom — Agent Guidance

`tales-doom` is a public, standalone **[Rusty Tales](../rusty-tales)** workspace recreating classic **Doom E1M1 (*Hangar*)** as a faithful, respectful cover — expressing classic Doom on the surface while executing **full RPG mechanisms under the hood**.

> Data declares, bounded TypeScript decides, Rusty Tales C# supplies generic engine/RPG mechanisms, and Asset Studio Hub organizes our docs, tasks, and original art.

## Non-Negotiable Principles

1. **No abbreviated shooter shortcuts — full RPG under the hood.**
   - Weapons (`fist`, `pistol`, `shotgun`), ammo (`bullets`, `shells`), armor (`green`, `blue`, `bonus`), health supplies, enemies (`zombieman`, `shotgun_guy`, `imp`), and explosive barrels MUST be modeled as real Rusty Tales RPG definitions (`attribute`, `skill`, `track`, `slot`, `item`, `monster`, `action`, `check`, `damage_type`, `condition`, `loot_table`, `timed_action`, `tactical_behavior`).
   - Do not bypass Core RPG checks, armor absorption, equipment slots, or inventory accounting with ad-hoc TypeScript variables when an upstream Tales RPG primitive belongs in Core.
2. **Faithful E1M1 parity first; extemporizations come as follow-up modules.**
   - Base modules (`doom-rules`, `doom-art`, `doom-e1m1`) aim for classic solo-Marine E1M1 feel and feature parity.
   - Follow-up fun additions (multi-Marine dungeon-crawler squad, class archetypes, roguelite modifiers, turn-based tactical showcase) will be authored as clean extension modules requiring `doom-rules` / `doom-e1m1`.
3. **Clean public-repo IP hygiene — zero id Software media in git.**
   - **Pure game data** (RPG rules JSONs, E1M1 sector geometry `PRMESH02`, placements, tuning values, scripts, docs) is committed directly with clear attribution in `PROVENANCE.md` and `README.md`.
   - **NEVER commit id Software textures, sprites, sounds, music, or WAD binaries.** All recognizable visual and audio assets in `modules/doom-art/` MUST be newly created original VGA pixel art / original audio (generated via our image/video/audio tools, LoRAs, and Asset Studio pipelines) and committed directly so external users can clone and play with zero regeneration.
   - Any transitory local reference material (e.g., measurements or temporary reads from `../rusty-doom` or a local shareware WAD) MUST stay inside git-ignored `local/` and MUST NEVER be required to build, validate, or run the repo.
4. **No external C# native baking — file upstream `rusty-tales` tasks instead.**
   - External C# module domains (`native/` in `module.json`) are shelved in `rusty-tales`.
   - Whenever a generic RPG, continuous-3D, FPS-input, or presentation mechanism is missing in `rusty-tales`, file a narrow, ruleset-agnostic task in the **`rusty-goldbox`** Den project (never hardcoding Doom names into Tales Core). Tracked upstream tasks live in [docs/design.md](docs/design.md).
   - Do not modify `../rusty-tales` directly unless Patch explicitly asks for cross-repo work in the same session.
5. **No mouse-only play actions.**
   - Even with FPS mouse-look and click-to-fire, every gameplay action (`move`, `turn`, `pitch`, `jump`, `act`, `use`, `equip`) MUST remain reachable via CLI/console commands so `tales play`, `tales live`, and golden transcripts remain 100% deterministic.
6. **Strict Ruleset vs. Campaign boundary (`doom-rules` MUST stay campaign-agnostic).**
   - `modules/doom-rules/` owns ONLY reusable Doom-style RPG mechanics (`attribute`, `skill`, `track`, `slot`, `race`, `class`, `condition`, `combat`, `item`, `monster`, `timed_action`, `body`, `tactical_behavior`).
   - NEVER place campaign-specific state keys, area names (`E1M1: Hangar`), party member names, secret IDs (`secret_1`), pickup event IDs, or mission tally panels inside `modules/doom-rules/`. All mission-specific state, scripts (`scripts/e1m1_hangar.ts`), and mission HUD panels (`panels.json`) live strictly in the campaign module (`modules/doom-e1m1/`).

## Project Management & Asset Studio Hub

This repo uses **Asset Studio Hub's built-in Project Management** (`asset-studio.json` -> `projectManagement`) as both our live workspace organizer and a public demo of Studio PM features:

- **Docs (`docs/` + root `.md`):** Keep YAML frontmatter (`title`, `type`, `status`, `tags`, `summary`, `pinned`) up to date so `studio doc list` and the Studio Docs tab index everything cleanly.
- **Tasks & Milestones (`.asset-studio/studio.sqlite3`):** Track work locally with `studio task` and `studio handoff`:
  ```bash
  studio task list --dir .
  studio task next --dir .
  studio handoff get --dir .
  ```
  Because `.asset-studio/` is git-ignored (preventing SQLite churn), keep `scripts/seed-studio-tasks.sh` updated at major milestones so fresh clones can seed the demo board cleanly.
- **Visual & Audio Proofs:** Visual work (concepts, LoRA studies, textures, 8-angle sprites, weapon viewmodels, HUD panels, live gameplay clips) is not done until reviewed and posted to the Asset Studio Hub feed via the `art-proof-viewer` MCP tools (`open_proofs`, `send_media`, `create_review`), with clickable sidecar pills included in replies.

## Validation & Verification Commands

```bash
# Validate modules (checks JSON definitions + compiles bounded TypeScript)
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/doom-rules
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/doom-art
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module validate modules/doom-e1m1

# Check the squad's first-person arms, holds and clips (docs/tales-of-rust.md, "First-Person Arms, Holds & Clips")
python3 tools/parabot-paint/check_fps.py

# Check campaign reachability & graph diagnostics
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- module graph modules/doom-e1m1 --json

# Run deterministic headless playtest
dotnet run --project ../rusty-tales/src/RustyTales.Cli -- play \
  --campaign modules/doom-e1m1 --seed 1 --script tests/smoke.txt --fail-on-refusal

# Run live in Rusty Tales desktop client
TALES_WORKSPACES=$PWD rusty dev --project ../rusty-tales/src/RustyTales.Game/RustyTales.Game.csproj
```

## Git & Work Hygiene

- This is Patch's solo public repository (`FuzzySlipper/tales-doom`). Work directly on `main`, and commit and push completed work once relevant checks pass.
- Double-check `git status` before committing to ensure zero files from `local/` or id Software WAD assets are ever staged.
- Keep `modules/*/scripts/out/`, `.tales/`, `.runtime/`, `.asset-studio/`, `exports/`, `*.rpak`, and heavy authoring scratch directories git-ignored, while committing final shipped original assets under `modules/doom-art/` and `modules/doom-e1m1/`.
