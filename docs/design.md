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

| Den Task | Priority | Status | Summary |
| --- | :---: | :---: | --- |
| **`#11702`** | P1 | **Integrated (`44e30225`)** | Full RPG `combat_action`, armor-track absorption splitting (`absorbs`), and `pain` stagger windup interrupts in `TacticsDomain`. |
| **`#11703`** | P1 | **Integrated (`44e30225`)** | 3D crosshair aiming (`aim: "crosshair"`), free-fire (`require_target: false`), `vertical_assist_deg`, and multi-pellet spread (`pellets: 7`, `spread_deg: 11.2`). |
| **`#11704`** | P1 | **Integrated (`44e30225`)** | FPS input profile (`controls: "fps"`), configurable camera `fov: 90`, `sprint_scale`, `hotbar_items`, and Superhot active-time mode. |
| **`#11705`** | P2 | **Integrated (`44e30225`)** | Periodic `on_stay` nukage hazards (`stay_interval_ms: 915`), conditional `auto_collect` walk-over pickups, and 3D LOS-occluded `kind: "blast"` barrel explosions. |
| **`#11706`** | P2 | **Integrated (`44e30225`)** | Mirrored 8-angle `directional_stills` sheets + non-directional `pain`/`death` clips, first-person `viewmodel` sheets, and `full_viewport` FPS HUD skin. |
| **`#11717`** | P1 | **Integrated (`28506af9`)** | Fixed `AutomapDomain.cs:464,577` missing `self` creature when evaluating `interactables[].when`; `doom-e1m1` opens live in `RustyTales.Game` cleanly. |
| **`#11718`** | P2 | **Integrated (`28506af9`)** | Item `figure.viewmodel` binding in `doom-e1m1/figures.json` (`doom-rules` is now 100% art-free again!), dynamic equipped-weapon `primaryAction` (`hotbar 1/2/3`), and `superhot` verb in `panels.json`. |
| **`#11723`** | P2 | **Landed (`3c313361` / `66a23062`)** | Diagnosed 3D horizontal aspect-ratio pulsing (`sx=1.225`) caused by `rusty dev --headless` internal `800×600` Chromium fighting Playwright (`1280×720`) over the shared server-side camera viewport/surface anchor. Tales rounded continuous-3D coordinates in `status.js` (`3c313361`) and updated Engine pin (`66a23062` / `#11724`). |
| **`#11732`** | P1 | **Integrated (`c4b6579a`)** | Fixed FPS mouselook & pointer lock (`data-rusty-ui-interactive` on `viewSurface`, desktop `setCursorMode('locked')`, rAF delta batching, Esc/M/HUD toggle, unlocked hint pill). |
| **`#11733`** | P1 | **Integrated (`c4b6579a`)** | Fixed 180° flipped facing on continuous-3D `directional_stills` bodies (`TacticalFigures.WorldYaw`: enemies now face straight toward the player when advancing and firing). |
| **`#11734`** | P2 | **Integrated (`c4b6579a`)** | Adopted `"layout": { "preset": "fps_bar" }` retro Doom bottom status bar (centered reactive hurt Marine portrait, vital/armor/ammo counters, `hotbar_items` arms strip, and red viewport hit-damage flash). |
| **`#11773`** | P1 | **Integrated (`af37e74a`)** | Fixed `TacticalFigures.cs` missing `!drawn.Dead` guards in `StartPhase`/`CancelAction`/`FinishAction`/`BodyMotionFact`/`BodyCancelledFact`/`Drawn.Stand` (defeated bodies killed mid-action now stay on their `"death"` corpse frame instead of snapping back to `"idle"`), added `"corpse": false` on `barrel_body` so exploded barrels retire cleanly after their death clip finishes, and picked up `#11764` continuous-3D sprite motion refresh. |
| **`#11780`** | P1 | **Integrated (`e9f96c09`)** | Verified live on `den-win11` Windows 11 + Servo desktop (`--output window`): fixed `.gb-viewmodel-sprite` 0px Servo width collapse, fixed `setCursorMode('pointer-lock')` (`0` `BROWSER_PAGE_ERROR`), added `fps_bar` Game-Over overlay on `0% HEALTH`, and fixed `CSHARP_SPRITE_PLAYBACK_APPEARANCE_IN_USE` teardown order. |
| **`#11858`** | P1 | **Integrated (`69f64301`)** | Fixed FPS pointer-lock `<button>` focus trap blocking `WASD`/`E` in `src/ui/main.js`, added `[E]` reticle interaction prompt from `world_interaction.focused`, and added live mode-aware rebindable Controls menu (`src/ui/controlsRegistry.js`, `src/ui/panels/overlays.js`). |
| **`#11859`** | P1 | **Integrated (`c7d095f0`)** | Fixed duplicate `KeyE` `use` dispatch caused by `modulePanels.js` consuming `e1m1_hud` hotkeys without `stopImmediatePropagation()`; also removed redundant `E`/`P`/`1`–`3` hotkeys from `doom-e1m1/panels.json` so Options → Controls rebinds own them cleanly. |
| **`#11860`** | P2 | **Integrated (`5de96fd5`)** | Added 3D billboard `sprite`/`height`/`scale` support on continuous-3D `area.interactables` and suppressed `[E]` prompts on `auto_collect: true` pickups; wired VGA pickup sprites onto all 53 E1M1 floor pickups in `modules/doom-e1m1/areas.json`. |
| **`#11866`** | P2 | **Integrated (`970e66c0`)** | Added `follow_party` loose fireteam formation state (`slot_offset`, `separation`, `catchup_dist`, `max_leash`, `0.45u` hysteresis) and `dist_to_leader` / `squad_stance` guards in `TacticsBehaviors`. |
| **`#11867`** | P2 | **Integrated (`970e66c0`)** | Added party-member-backed 3D companion bodies (`tactics.companions`) and `lead <1..N>` pointman swap in continuous-3D areas. |
| **`#11868`** | P3 | **Integrated (`970e66c0`)** | Added compact `F1`–`F4` squad roster strip + `FLW/HLD/ENG/FOC` stance controls (`Z`/`X`/`C`/`V`) in `fps_bar` when `party.length > 1`. |
| **`#11878`** | P2 | **Integrated (`2800f848`)** | Clamped `follow_party` arrival step distance to remaining `distToGoal` and added `FollowSettled` stop/resume hysteresis in `TacticalWorld.Continuous.cs` to stop companion slot jitter (also picked up `#11872`–`#11876` continuous FPS polish, animated voxel doors, and 3D item drops). |
| **`#11895`** | P3 | **Integrated (`9e788c9c`)** | Added per-door `surface` & `jamb_surface` overrides on voxel map doors; wired `exit_door` leaf + `cobalt_floor` blue security jambs onto locked Blue Security Doors across all 3 Phobos procedural sectors. |
| **`#11896`** | P4 | **Integrated (`9e788c9c`)** | Added animated area point light modes (`steady`/`flicker`/`pulse`/`strobe`, `speed`, `min_intensity`); wired pulsing mainframe & nukage glows, flickering arena overheads, and red strobe reactor/exit beacons across all 3 Phobos sectors. |
| **`#11897`** | P1 | **Integrated (`13c1fdf8`)** | Added `area.continuous.hotbar_slots` (`["main_gun", "sidearm", "melee"]`) active weapon-slot switching without unequipping to shared pack, plus `act_slot <slot_id>` (`KeyG` → `act_slot equipment`) triggering each Marine's equipped gadget. |
| **`#11913`** | P1 | **Integrated (`df8ee1d4`)** | Fixed `Doors.cs:206` to name required key (`requires UAC Blue Security Keycard`), preserved party-side facing in `OpenEdge`, clarified `Locked (requires <Key>)` in `WorldInteraction`, and distinguished aim-cone vs reach refusals. |
| **`#11917`** | P2 | **Integrated (`df8ee1d4`)** | Persisted `FoesOnly` on continuous flying projectiles (`units_per_sec`) so thrown frag grenades honor `target.hits: "foes"` and skip allied squadmates cleanly. |
| **`#11949`** | P2 | **Landed (`e5874a39`)** | Support runtime zone-masked palette recoloring (`palette` + `value_map` + 4-channel RGBA `zone_mask`) on `rigged_glb` figures and socket attachments so modular robot squads and swappable parts can be tinted live at runtime. |
| **`#11952`** | P2 | **Integrated (`dffdb1fc`)** | Render companion `SocketAttachments` (`dress.MountedAttachments`, e.g., `hand_r` held weapon GLBs) on `TacticalFigures` bodies in continuous-3D areas, respecting active hotbar weapon slots. |
| **`#11954`** | P2 | **Integrated (`dffdb1fc`)** | Add declarative `quick_starts` direct mode launch buttons (`DEPLOY MARS PROCGEN`, `DEPLOY E1M1 HANGAR`) and full keyboard navigation (auto-focus, `W`/`S`/arrows/`Enter`/modal nav) to `campaign.title_screen`. |
| **`#11955`** | P2 | **Integrated (`dffdb1fc`)** | Prevent companion spawn stacking onto `leaderPos` in `TacticalWorld.SyncCompanions` / `FindPassableRegroupPoint` and enforce spaced diamond formation fallback with the player on the forward tip. |
| **`#11956`** | P2 | **Integrated (`dffdb1fc`)** | Implement `RiggedGlbFigure.SetHitFlash(bool active)` for 3D hit-flash feedback and wire optional `world_hit` wall-ricochet spark cues (`fx_cover_chip_debris`) onto all 15 offensive `timed_action` cues in `modules/tales-rust/cues.json`. |
| **`#11960`** | P2 | **Landed (`asset-studio`)** | Added headless FPS mode (`headless: true` + `eyeMidpoint` + head-slice strip) and FPS camera-staged weapon clip packs to `@asset-studio/parabot`. |
| **`#11961`** | P2 | **Integrated (`dffdb1fc`)** | Enabled unified 3D headless first-person character body and socket-held weapon viewmodel (`camera.fps_viewmodel: "rigged_body"`, `fps_hide_parts`, tuned `fps_offset: [0.0, -0.28, -0.24]`) on all 4 Mars Combat Bots. |
| **`#11962`** | P3 | **Integrated (`dffdb1fc`)** | Wired condition-driven locomotion clip overrides (`part_leg_actuator_damaged` / `part_chassis_breached` → `Limp`) and blown-limb hiding (`part_left_arm_blown` / `part_right_arm_blown` → `mixamorig:LeftForeArm`/`RightForeArm`) onto all 4 squad bots. |
| **`#11964`** | P3 | **Integrated (`dffdb1fc`)** | Wired runtime 12.5 cm sub-voxel wall & pillar carving (`carve_voxels` on `tactics.world_hit` and `explosive_barrel` blasts with `preserve_floor: true`, `preserve_perimeter: true`, `scorch_surface: "steel_floor"`) in `modules/tales-rust/scripts/tales_rust.ts`. |
| **`#11977`** | P2 | **Integrated (`620c2e3b`)** | Turned `fps_bar` right-side utility controls (`Live`/`Look`/`Sheet`/`Bag`/`Menu`) into a single compact horizontal row of icon-only buttons (`▶ | ◎ | 👤 | 🎒 | ≡`) with zero wrapping at 1280×720 in 4-bot squad mode. |
| **`#11978`** | P2 | **Integrated (`3de40c08`)** | Procgen: variable corridor width (`width: 2`, `loop_width: 1`, `wide_doors: "open"`) on `connect` & `shortcut` steps wired across Mars Sectors 1–3 so wide squad avenues coexist with 1-cell tight service vents. |
| **`#11979`** | P2 | **Integrated (`3de40c08`)** | Procgen: `assemble_blocks` (`mode: "snap"`) port-snapped modular room assembly wired across all 16 Mars Doom fragments (`ports[]` with 3-cell `avenue`, 2-cell `hall`, 1-cell `vent`; `role`; `safe_zone: true`; `block_depth`; `connect_loops: true`; full-span `locked_doors`). |
| **`#12001`** | P2 | **Integrated (`95409db7`)** | Camera-driven `fps_viewmodel: "rigged_body"`: `FigurePose.Orientation` + `RenderLayer.Viewmodel` rigidly lock the headless FPS rig, `hand_r` held weapon, and socket FX to the live camera across `±80°` pitch with zero mouselook lag and zero false `fps_walk` on pitch. |
| **`v0.2.0`** | P1 | **Integrated (`08484d7f`)** | Migrated all 5 modules to `rusty-tales` `tales-v0.2.0` unified `character` model (`convert-characters.mjs`), `party().members` + `ev.definition`/`ev.definitions` scripts, `view:hud_vitals` panel sources, and `ragdoll_on_death: true` physics ragdolls on all 7 rigged `tales-rust` enemy bodies. |

---

## 5. Phased Roadmap

- **Milestone M0 — Repo Bootstrap, Upstream Tasks & Asset Studio Hub (Complete):** Public repo `FuzzySlipper/tales-doom`, `tales.json`, `asset-studio.json` (with Mini-Den PM docs/tasks/handoff), `style.json`, `PROVENANCE.md`, and Den tasks `#11702`–`#11706`.
- **Milestone M1 — E1M1 Geometry Converter & Headless RPG Foundation (Complete):** Built `tools/doom-import/` emitting `hangar.prmesh` (278 KB, 53 materials, 6 movable doors/floor/lift) + `areas.json` + `tactics.json` + 30 procedural VGA starter assets; validated all 3 modules (`0 errors`) and locked deterministic start-to-exit golden transcript + save/load round-trip in `scripts/smoke-test.sh`.
- **Milestone M2 — Original 1993 VGA Pixel Art & Audio Cover (Complete):** Locked MOSS Base (`wy-livingworlds-v2-moss`) + Nano Banana 3 identity-locked turnaround/animation expansion + deterministic Mode 13h 256-color Bayer quantization (`vga_quantize.py`); shipped 19 textures, seamless 360° Phobos sky, identity-locked 8-angle monster sheets, animated barrel, 9 pickups, 3-frame weapon viewmodels, 6 face-locked Marine HUD portraits, 18 Sound Blaster 16 DSP SFX, and Lyria 3.5 E1M1 synth-metal cover (~5.1 MB runtime total, zero regeneration).
- **Milestone M3 — Full-RPG Combat & E1M1 Feature Parity (Complete):** Paired workspace against `rusty-tales` `28506af9`, restored 100% art-free & campaign-agnostic `doom-rules` via `figure.viewmodel`, wired `#11702`–`#11706` + `#11717`–`#11718` (Tasks `#9`–`#13` done), locked both deterministic E1M1 goldens in `scripts/smoke-test.sh`, and published live 3D `RustyTales.Game` gameplay screenshots (`e1m1_live_gameplay_proof.png`) & walkthrough MP4 to Asset Studio Hub.
- **Milestone M4 — Follow-Up Extemporization Modules (Complete):** Shipped **`modules/doom-fireteam/`** (*Tales Doom — E1M1: Fireteam*), a 4-Marine UAC physical 3D RPG fireteam (`Vance`, `Kowalski`, `Chen`, `Reyes`) with loose `follow_party` wedge formation, `F1`–`F4` pointman swap, `Z`/`X`/`C`/`V` squad stances, original 8-angle VGA squadmate sprites & portraits, **Phobos Procgen v2**, and the **Phobos Procgen Lab** Asset Studio Hub plugin.
- **Milestone M5 — *Tales of Rust* (Bots vs. Hell-Bugs & Corrupted Zombie-Bots, Active):** Shipped **`modules/tales-rust/`** with 4 modular `parabot` painted-VGA 3D Space-Marine Combat Bots (`Vance-01`–`Reyes-04`), 3 Hell-Bug meshes, 2 Chitin-Spore Infested Zombie-Bots (`zbot_rifleman.glb` with held 3D Pulse Carbine & `zbot_breacher.glb` with held 3D Pump Shotgun), 6 painted 3D held/pickup weapons, 4 breakaway cover props, 9 Diet-Brutal kinetic FX workspaces, modular Bot Part Damage & Field Repair RPG (`chassis`/`fieldrepair`), unified 3D headless FPS body viewmodel, condition-driven `Limp`/blown-limb hiding, 12.5 cm sub-voxel wall carving, title `quick_starts`, and icon-only `fps_bar`.
