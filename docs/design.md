---
title: Architecture & Implementation Design
type: spec
status: active
tags: [architecture, rpg-design, e1m1, upstream-tasks, roadmap]
summary: Complete technical design for recreating classic Doom E1M1 as a full-RPG-under-the-hood Rusty Tales module stack, including upstream rusty-tales tasks (#11702-#11706) and phased milestones.
pinned: true
---

# Tales Doom — Architecture & Implementation Design

This document defines how `tales-doom` adapts the E1M1 design pioneered in `../rusty-doom` into a clean, idiomatic **[Rusty Tales](../rusty-tales)** module stack — running **full RPG mechanics under the hood** while expressing **authentic classic Doom E1M1** on the surface, shipped with **100% original VGA pixel art and audio**.

---

## 1. Architectural Pillars

1. **Reuse `rusty-tales`'s built-in continuous 3D & RPG stack:**
   - `ContinuousWorldDomain` (Engine `ISpatialService` physics, step-up, slopes, gravity, jump, wall sliding, yaw/pitch pose).
   - `PlaceMeshDomain` + `PlaceMeshAreaRenderer` (`PRMESH02` textured indoor geometry, sliding `doors` with `auto_close_ms` and Engine `SpatialMovingMesh` carry for doors, lowering floors, and cycling lifts, stationary lights, and 3D triggers).
   - `TacticsDomain` (real-time game clock, `timed_action` phases, `noise` alerting, continuous 3D projectiles with `CastSegment` collision, Engine `EvaluateNavigationStep` AI, and live real-time ↔ turn-based toggle).
   - `WorldInteractionDomain` & `AutomapDomain` (3D forward-cone reticle `use`/`open` and explored automap).
   - Full RPG Core (`attribute`, `skill`, `track`, `derived`, `slot`, `item`, `monster`, `action`, `check`, `condition`, `damage_type`, `loot_table`, `panel`, `sky`, and bounded TypeScript).
2. **Full RPG under the hood — zero abbreviated combat shortcuts:**
   - Every shot, punch, fireball, armor hit, pain stagger, ammo spend, pickup, barrel detonation, and monster drop routes through the real RPG Core pipeline.
   - Baseline Marine stats/skills and dice expressions produce authentic E1M1 feel first; follow-up extension modules can layer on squad dungeon-crawling, builds, or tactical turn-based twists cleanly.
3. **Self-contained public cover repo:**
   - Pure game data (`doom-rules`, `doom-e1m1`, `PRMESH02` level geometry, tuning JSONs) and **100% original generated VGA art & audio** (`doom-art`) are committed directly in git so anyone cloning the repo can play out of the box without regenerating.
   - Any transitory reference material stays in git-ignored `local/`.

---

## 2. Full-RPG Ruleset Mapping (`modules/doom-rules/`)

### Character, Attributes & Ranked Skills
- **Party:** Solo UAC Marine (party of 1 in the base E1M1 cover; compatible with multi-Marine co-op/squad extension modules).
- **Attributes:**
  - `grit` — Vitality, melee punch power, pain tolerance.
  - `reflex` — Marksmanship accuracy, evasion, weapon handling.
  - `tech` — Armor efficiency, explosives handling, console/switch aptitude.
  - `nerve` — Critical composure, secret perception (`WorldInteractionDomain` passive secrets).
- **Ranked Skills (`SkillsDomain`):** `unarmed`, `sidearms`, `scatterguns`, `demolitions`, `fieldcraft`.
- **Tracks:**
  - `hp`: `0..200` (base max `100`, overheal cap `200` from Health Bonuses; defeated at `<= 0`).
  - `armor`: `0..200` (absorbs incoming damage via RPG track-backed damage splitting governed by active armor class: Green Security Armor = `33%`, Blue MegaArmor = `50%`; Armor Bonuses add `+1` up to `200` while preserving existing class).
- **Damage Types:** `bludgeoning`, `ballistic`, `fire`, `explosive`, `nukage`.

### Weapons, Ammo & Pickups (Real Equipped RPG Items)
- **Equipment Slots:** `weapon` (active held weapon; hotkeys `1`/`2`/`3` run `equip`), `armor` (active armor tier).
- **Ammo:** `ammo_bullets` (max `200`) and `ammo_shells` (max `50`) tracked in real RPG inventory/resource state and spent on `timed_action.commit`.
- **Weapons (classic Doom dice via Tales' deterministic `DiceRoller`):**
  - `weapon_fist`: `1d10 * 2` (`bludgeoning`), range `4.0`, `633 ms` cycle, silent (`noise: 0`).
  - `weapon_pistol`: `1d3 * 5` (`ballistic`), crosshair hitscan range `128`, `400 ms` cycle, `1` bullet, emits `noise`.
  - `weapon_shotgun`: `7` pellets × `1d3 * 5` (`ballistic`), `5.625°` horizontal spread, range `128`, `1050 ms` cycle, `1` shell, emits `noise`.
- **Pickups (conditional walk-over auto-collect via `when` guards):**
  - `health_bonus` (`+1` HP up to `200`, always consumed)
  - `stimpack` (`+10` HP up to `100`, skipped if `hp >= 100`)
  - `medikit` (`+25` HP up to `100`, skipped if `hp >= 100`)
  - `armor_bonus` (`+1` Armor up to `200`, preserves current class, defaults to `33%` if none)
  - `green_armor` (sets Armor to min `100`, `33%` absorption, skipped if `armor >= 100`)
  - `blue_armor` (sets Armor to min `200`, `50%` absorption, skipped if `armor >= 200`)
  - `bullet_clip` (`+10` / drop `+5` bullets), `bullet_box` (`+50`), `shell_pack` (`+4`), `shell_box` (`+20`), `shotgun_pickup` (grants `weapon_shotgun` + `8` shells; enemy drop `+4`).

### Monsters & Destructible Props
| ID | Name | HP | Attack | Pain / Stagger | RPG Loot Drop |
| --- | --- | ---: | --- | --- | --- |
| `zombieman` | Former Trooper | 20 | Ballistic hitscan (`3d5` band), `750 ms` cd | Pain check -> `pained` (`165 ms` interrupt) | 5 Bullets |
| `shotgun_guy` | Former Breacher | 30 | 3-pellet ballistic spread, `850 ms` cd | Pain check -> `pained` (`165 ms` interrupt) | Shotgun + 4 Shells |
| `imp` | Hellion Imp | 60 | Melee claw + `fire` 3D fireball projectile (`units_per_sec`) | Pain check -> `pained` (`115 ms` interrupt) | None |
| `explosive_barrel` | Hazard Drum | 20 | Stationary prop (`blocks: ["shots"]`) | — | `on_defeat`: LOS-occluded `explosive` blast (`radius: 8`, `damage: 128`, linear falloff, chain reaction) |

---

## 3. E1M1 World Conversion (`modules/doom-e1m1/` + `tools/doom-import/`)

An offline pure-.NET tool (`tools/doom-import/`) converts pure geometric & entity layout data (seeded from `../rusty-doom`'s intermediate sector layout at 16 Doom units = 1 Tales unit, keeping exact 1:1 coordinate parity) into committed Tales files:

- **`hangar.prmesh` (`PRMESH02`):** Crisp angled walls, stairs (`step_height: 1.5`), recessed computer bay, zigzag nukage bridge, outdoor courtyard with open sky ceilings revealing `doom-art:phobos_sky`.
- **Movers (`place_mesh.doors` + `SpatialMovingMesh` carry):**
  - 4 auto-closing vertical doors (sectors 4, 68, 76, 81; `auto_close_ms: 4280`).
  - 1 one-way lowering floor (walk-over trigger at linedef 308 -> lowers eastern overlook platform).
  - 1 repeatable cycling lift (trigger at linedef 195 -> lowers, waits `3000 ms`, raises while carrying the Marine).
- **World Features:** 4 nukage hazard zones (`on_stay` `nukage` ticks every `915 ms`), 3 secret discovery zones, 29 enemies in 4 encounter clusters, 6 explosive barrels, 53 placed pickups + 25 enemy drop points, and the exit switch triggering the E1M1 completion intermission (Kills / Items / Secrets / Time / XP).

---

## 4. Upstream `rusty-tales` Tasks (Den Project `rusty-goldbox`)

All five generic, ruleset-agnostic upstream tasks have been filed in `rusty-goldbox`:

| Den Task | Priority | Summary | Unblocks |
| --- | :---: | --- | --- |
| **`#11702`** | P1 | **Full RPG attack/defense pipeline, armor-track absorption, and pain-stagger hooks in `TacticsDomain` hits.** Passes attacker (`self`), defender (`target`), and weapon (`item`/`use`) into `timed_action` hit resolution (or invokes a ruleset `action`), adds track-backed armor damage splitting, and adds damage-triggered pain/stagger interrupts. | Authentic RPG weapons, armor tiers, enemy pain states |
| **`#11703`** | P1 | **3D crosshair aiming, free-fire (`require_target: false`), and multi-pellet spread shots in continuous `TacticsDomain`.** True 3D `(yaw, pitch)` raycast with optional `vertical_assist_deg`, firing without a pre-locked hostile target, and deterministic multi-pellet spread. | Pistol/shotgun aiming, shooting barrels/walls, elevated ledges |
| **`#11704`** | P1 | **FPS input mode & configurable camera FOV.** Declarative `fps` input profile (pointer-lock mouse-look, click-to-fire, `E` interact, `Shift` sprint, `1`–`9` quick-equip, gamepad twin-stick) + authored `fov` (90°). | Real FPS playfeel in `RustyTales.Game` |
| **`#11705`** | P2 | **Periodic `on_stay` hazards, conditional walk-over auto-pickups, and 3D LOS-occluded blast AoE.** Repeating surface/trigger damage ticks, `when`-guarded proximity collection + enemy drop spawns, and cycle-safe chain-reaction blasts with linear falloff & `CastSegment` LOS. | Nukage pools, all 53+25 pickups, explosive barrel chains |
| **`#11706`** | P2 | **Animated directional sprites, first-person weapon viewmodel layer, and full-viewport FPS HUD layout.** Multi-frame state clips per viewing angle (`idle`/`walk`/`attack`/`pain`/`death`), held weapon viewmodel synced to `timed_action` phases, and compact bottom-bar FPS layout. | Original VGA enemy animations, weapon viewmodels, UAC status bar |

---

## 5. Phased Roadmap

- **Milestone M0 — Repo Bootstrap, Upstream Tasks & Asset Studio Hub (Complete):** Public repo `FuzzySlipper/tales-doom`, `tales.json`, `asset-studio.json` (with Mini-Den PM docs/tasks/handoff), `style.json`, `PROVENANCE.md`, and Den tasks `#11702`–`#11706`.
- **Milestone M1 — E1M1 Geometry Converter & Headless RPG Foundation (Complete):** Built `tools/doom-import/` emitting `hangar.prmesh` (278 KB, 53 materials, 6 movable doors/floor/lift) + `areas.json` + `tactics.json` + 30 procedural VGA starter assets; authored full-RPG `modules/doom-rules/` (attributes, ranked skills, tracks, items, monsters, timed actions, AI behaviors, HUD panel, bounded TS) and `modules/doom-e1m1/`; validated all 3 modules (`0 errors`) and locked deterministic start-to-exit E1M1 golden transcript + save/load round-trip in `scripts/smoke-test.sh` (`tests/golden/e1m1-foundation.golden.txt`).
- **Milestone M2 — Original 1993 VGA Pixel Art & Audio Cover (Unblocked now, parallel with upstream):** Develop our VGA pixel-art style & LoRA recipes via `studio imggen`; produce and commit original wall/flat textures, Phobos sky, 8-angle enemy/barrel/pickup sprites, fist/pistol/shotgun viewmodels, Marine HUD portraits, retro SFX, and synth-metal soundtrack in `modules/doom-art/`. See [docs/art-direction.md](art-direction.md).
- **Milestone M3 — Full-RPG Combat & E1M1 Feature Parity (Tracks `#11702`–`#11706`):** Adopt each upstream capability as it lands — full RPG attack/defense checks, armor-track splitting, crosshair/spread firing, nukage `on_stay`, walk-over pickups, barrel chain blasts, FPS mouse-look, animated sprites, weapon viewmodels, and UAC status bar HUD. Lock deterministic golden transcripts and publish live MP4 gameplay proofs to Asset Studio Hub.
- **Milestone M4 — Follow-Up Extemporization Modules (Post-Parity):** Build modular extensions on top of `doom-rules` + `doom-e1m1`, starting with a **4-Marine Squad Dungeon Crawler** module (party roles, skills/leveling, turn-based tactical toggle, and custom encounters).
