---
title: Tales of Rust — Bots vs. Hell-Bugs Design & Roadmap
type: design
status: active
tags: [tales-rust, m5, bots-vs-bugs, parabot, diet-brutal, destructible, rpg]
summary: Creative pivot and technical design for Tales of Rust (modules/tales-rust/), a 4-bot modular RPG roguelike fighting chitinous Mars hell-bugs with crunchy low-poly parabot meshes, part damage/repair, diet Brutal Doom kinetic FX, and future mildly destructible level R&D.
pinned: true
---

# Tales of Rust — Mars Bot Squad vs. Hell-Bugs

**`modules/tales-rust/`** (*Tales of Rust*) is our signature original Doom-adjacent tactical RPG roguelike, branched cleanly from `modules/doom-fireteam/` so both classic **`modules/doom-e1m1/`** and **`modules/doom-fireteam/`** remain intact for E1M1 parity and ongoing agent training sweeps.

> **Core pitch:** *4 weathered industrial Mars combat bots with swappable, damageable parts kicking chitinous hell-bug butt across procedural Martian complexes — full RPG under the hood, with diet Brutal Doom kinetic destruction and zero grim human gore.*

---

## 1. Visual & Tone Direction

- **Bots (Your 4-Unit Squad):** Classic 1990s space-marine silhouette re-imagined as old, scuffed, heavily bolted industrial Mars combat robots (`Vance-01` Pointman, `Kowalski-02` Heavy, `Chen-03` Repair/Medic, `Reyes-04` Tech). Glowing visors, riveted plates, stenciled serial numbers, exposed copper servos, and clearly bolted modular hardpoints.
- **Hell-Bugs (Your Martian Invaders):** Demonic insectoids pouring into the Mars base — horned chitinous carapaces, glowing hell-eyes, mandibles, segmented shells, and **neon-green bioluminescent ichor / acid sacs** instead of red human gore (*Acid Skitter*, *Carapace Breacher*, *Hell-Mantis*, *Brood-Stalker*, *Armored Goliath*, plus volatile *Acid Pods*).
- **Diet Brutal Doom Kinetic Feel:** Heavy punchy responsiveness — 35–60 ms hit-stop, camera kick, weapon recoil, metallic electrical sparks on bot armor hits, flying chitin shards, bright neon-green ichor bursts, and persistent glowing green floor splatter decals. All the joyful messiness and impact of *Brutal Doom*, none of the mean-spirited gore.
- **Crunchy Low-Poly 3D Meshes (`parabot`):** Authored as crunchy retro low-poly `.glb` rigs with crisp nearest-neighbor pixelated VGA textures (`sampling: "nearest"`). Modular weapons, armor plating, and aux equipment mount directly onto bot bone sockets (`hand_r`, `chest`, `back`, `head`) — eliminating the 8-angle × N-frame 2D sprite combinatorial explosion while letting you see your actual squad's gear in full 3D.

---

## 2. RPG Loadout, Part Damage & Field Repair

Built directly on Rusty Tales Core RPG primitives (`slot`, `item`, `item_state`, `condition`, `timed_action`, `hotbar_slots`, `act_slot`):

- **Shared, Panel-Filling Squad Inventory:** `shared: true`, `spaces: 48`, `fill_panel: true` — all salvaged weapons, armor plates, and modules flow straight into one shared bay.
- **5 Modular Bot Hardpoints:**
  - `1` **`main_gun`** (*Main Gun*), `2` **`sidearm`** (*Sidearm*), `3` **`melee`** (*Melee*) via `continuous.hotbar_slots`.
  - **`Q`** — **Quick Kick** (`doom-rules:quick_kick`), always usable alongside any gun or melee weapon to crack chitin and stagger rushers.
  - **`armor`** — Single swappable chassis armor plating (`Green Plate`, `MegaArmor`, `Hazmat Shroud`, `Recon Frame`).
  - **`G` (`equipment`)** — Dedicated `act_slot equipment` trigger for mounted tactical pods (*Frag Rack*, *Field Welder / Med-Injector*, *Armor Patch Cell*, *Overclock Rig*).
- **Part Damage & Repair (M5 Task `#19`):**
  - Heavy blows and crits can impair modular robot components (`Cracked Optic` `-3 Marksmanship`, `Sparking Leg Servo` `-2 Reflex`, `Jammed Actuator`, `Breached Plating` reduced `armor_ratio`) tracked through real RPG `condition`s and `item_state` integrity.
  - Repaired in the field via **Chen-03's Arc-Welder**, **Field Repair Kits**, **UAC Repair Bay Terminals**, or by **swapping in a fresh salvaged component** from the shared inventory.

---

## 3. Procedural Mars Complexes & Breakable Levels

- **Multi-Wing Procedural Exploration:** Built on our 3-sector Phobos Procgen v2 pipeline (`34×26` → `38×30` → `42×34`), 6 stamped Doom setpiece fragments (Octagonal 45° Hub, Nukage Catwalk, Pillared Arena, Mainframe Core, Killbox Barracks, Reactor Vault), keycard/relay locked progression, one-way return shortcuts, secret maintenance bulkheads, and animated point lights.
- **Breakable level:** Sector 1 is built of 6.25 cm cubes. Walls, columns, crates, barricades, partitions and unlocked doors break where they're hit, and whatever nothing holds falls and stays where it lands. Floors, ceilings and the outer walls stay whole. `tactics.world_hit` in `modules/tales-rust/scripts/tales_rust.ts` sets how much each weapon cuts; `emit.area.voxels` in `generators.json` sets the cube size (`detail`), the props' shapes and what's inside a wall. A crate gives its loot through `feature_breaks`.
- **Walls of small cubes:** Every room wears riveted plates, ribs, vents, pipes and lamps made of the same 6.25 cm cubes. Light, shots and blasts meet them as they're seen, and a lamp that is shot goes out. Whoever walks meets the plain wall behind them and catches on nothing. The pieces, the styles that lay them on walls, floors and ceilings, and the surfaces they're made of are in `modules/doom-art/relief.json`. `kit` and `style` in `emit.area.voxels` in `generators.json` say what each room wears.
- **Smoke and floods:** Two rooms of sector 1 use Tales' `flows` (`modules/tales-rust/engine_rooms.json`). In the generator bay a wrecked generator burns and fills the room; the smoke goes through the blast door once it's open and through any hole shot in a panel. In the pump hall a tank and a water main burst when they're shot up. The water runs over the deck's kerb, down the stairs and through holes in the deck into the low room, until the valve is shut. Bugs and bots see less far in smoke, and deep water slows both. A current takes whoever stands in it along: open a door on the flooded hall and everybody near it is washed through, the player too. A bug whose head is under water for 25 seconds drowns (`wading.drowns`); bots, infested or not, and barrels need no air, which stands on their classes and characters as a `drowning` modifier. The rates and colours are in `emit.flows` and `emit.area.flows` in `generators.json`.
- **Fire and blasts:** A barrel in sector 1 goes off as a charge (`"charge"` on `on_barrel_exploded` in `modules/tales-rust/events.json`). Its front runs through the rooms, throws bugs and bots, blows out the generator bay's thin panels, shut doors and crates, and scatters burning fuel. Crates catch fire and burn down to char; water puts them out. What each surface does stands on it in `foundry_surfaces` in `modules/doom-art/relief.json`: `stands` (the pressure one 6.25 cm cube of it takes; twice as thick stands four times that), `density` and `burns`. Locked doors, floors and ceilings always stand. How much fire and pressure hurt is in `emit.area.flows` in `generators.json`.
- **What breaks is heard:** Walls, crates, panels and doors sound of what they are when they are shot, and when their pieces fall. The Engine makes these sounds, so no recordings are needed. `sounds` on each surface in `foundry_surfaces` says what it sounds like: stone, wood, metal or glass, with its pitch, its ring and how hollow it is. `scorch_crater` has none, so a scorched wall still sounds like the wall. A barrel bangs by itself as well, sharp in the same room and dull behind a wall, so its event has no clip; `blasts.volume` in `generators.json` makes it as loud from 5 m as the player's shotgun. The frag grenade is no charge and keeps its own.
- **Fire and water are heard:** The generator roars until its fire is out, the burst main hisses until the valve is shut, and whatever burns crackles, the louder the more of it burns. Water is heard where it falls through the deck or down the stairs, and steps splash where it is deep enough to slow a bot. The loops are named in `emit.flows` and `emit.area.flows` in `generators.json`; `modules/doom-art/source/audio/synth_fire_and_water.py` makes the clips.

---

## First-Person Arms, Holds & Clips

In first person the game draws a bot's `headless_model`: its arms sheet (`bot_<name>_arms` in `modules/tales-rust/assets.json`, models in `meshes/bots/fps/`). The arms are the bot's own arms, hands and right thigh on its whole skeleton, at their real length. Only widths change: arms a fifth slimmer, a larger left hand, a thicker thigh. The rest of the kicking leg is the squad boot (`tools/parabot-paint/build_squad_boot.py`), larger than life, with its plates in the bot's colour (`PLATES` in `fps_arms.py`). Shoulder pads are left out. `tools/parabot-paint/fps_arms.py` makes them.

- **Holds.** A gun points loosely ahead with its muzzle 10-13° low, never at the crosshair: every shot is a raycast, and a level barrel hides the gun's side. DOOM (2016) holds its rifle about 12° below the crosshair. Long guns are held close, with the stock behind the camera. The support hand rests just ahead of the trigger guard (`offHandGrip` in the weapon's rig), tucked under the gun so only fingers show. Further forward, perspective puts it at the muzzle and the arm looks stretched. If it can't reach, bring the gun or the hand closer; never lengthen the arm.
- **Body.** `fps_offset` seats the body low enough that shoulders and support elbows stay below the view. An elbow on screen in a hold means the hand is too far out.
- **Clips.** Specs are in `modules/tales-rust/source/motion/fps/`. `rebake_fps_clip.py` solves each for every bot and writes the bots and their arms.
- **Kicks.** Modelled on Dark Messiah's: straight ahead with no twist in the foot, out by 0.1 s, then held out there until 0.27 s to sell the hit. The leg hangs from `KICK_HIP` in `fps_arms.py`, not the bot's own hip, so the view shows all of it from the knee up. `check_fps.py` fails a kick that is turned, small, cut off below the knee or pulled back too soon.
- **Strikes.** The crowbar, knife and punch are two held poses with a snap between, as in sprite animation: cocked well away from the idle, across in a frame or two, then the finish held big in view for a third of the action or more. The hold sells the hit; a longer cut only looks slow. Keep the fist at the edge of the view in the finish, or the weapon floats. `check_fps.py` fails a strike that is barely cocked, slow across, let go too soon or out of view. The knife has its own clip (`fps_knife_slash`), since its action is much shorter.
- **Hits.** What a strike does to the enemy is in its `fx_cue` in `cues.json`. `camera_kick` 1 is only 2.8° and `shake` 1 only 5.5 cm, both gone in under 0.2 s, so melee needs 0.7 to 1. Keep `hit_flash_ms` at 35: the flash paints the whole enemy white, longer hides the flinch while the finish is held, and shorter can fall between two frames. `hit_stop_ms` does nothing for these arms yet, since the game freezes only flat sprite weapons. `check_fps.py` fails a melee hit with a weak jolt, a long flash or no effect.
- **Stances.** Guns and fists have their own idle, walk, kick and throw (`fps_idle_shotgun`, `fps_throw_frag_pistol` …). `readyWeapons` in `tales_rust.ts` points the plain names at them when a member readies a weapon. Blades use the plain ones. A new weapon joins `STANCES` in the script and `STANCES` in the bake tool, with a `fps_<stance>_ready` pose.
- **Timing.** The game plays an action's clip over the whole action, so the strike must sit where the windup ends.
- **Fists.** Keep the wrist roll in `fps_fist_ready` near -50°. At -90° no bot could reach the pose, and Vance held his forearm up across the view. When `rebake_fps_clip.py` reports a reach miss of 50 mm or more, look at every bot: each arm fails differently. `weapon_fist` has an attachment that shows nothing. Without one the game would go on showing the main gun in the hand.
- **Muzzles.** Shot effects play at the figure's `muzzle_<gun>` sockets. An effect's `sprites` stay on for at least 0.6 s, so the flash is a burst particle.

After changing a pose, clip, rig, attachment or bot:

```bash
python3 tools/parabot-paint/rebake_fps_clip.py all   # or only the clips that changed
python3 tools/parabot-paint/check_fps.py             # seconds: arms up to date, timing, jumps, off hand, shoulders, muzzles
```

Then look at it in the game. If a module doesn't validate, the running game keeps its last good copy without saying so, so validate before trusting a screenshot. Show the frames to someone who hasn't been told what changed.

## 4. Milestone M5 Task Breakdown

Tracked locally in Asset Studio Hub (Milestone `#5`) and mirrored in [scripts/seed-studio-tasks.sh](../scripts/seed-studio-tasks.sh):

| Studio Task | Priority | Focus |
| :---: | :---: | --- |
| **`#15`** | P1 | Clone `doom-fireteam` into standalone `modules/tales-rust/` campaign *(Done)* |
| **`#16`** | P1 | Generate Bots vs. Hell-Bugs concept art studies in MOSS LivingWorlds VGA *(In Progress)* |
| **`#17`** | P1 | Author crunchy low-poly Bot & Hell-Bug `.glb` rigs + swappable socket attachments via `parabot` |
| **`#18`** | P1 | Diet Brutal Doom kinetic FX pass (green ichor, chitin shards, sparks, decals & hit-stop) |
| **`#19`** | P1 | Modular Bot Part Damage & Field Repair RPG system |
| **`#20`** | P2 | Re-theme `tales-rust` roster, hell-bug bestiary, salvage loot & Mars sectors |
| **`#21`** | P3 | R&D: Mildly destructible level elements (shredding walls, columns, cover & doors) |
