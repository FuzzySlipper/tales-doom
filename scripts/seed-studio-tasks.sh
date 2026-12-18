#!/usr/bin/env bash
set -euo pipefail

# Seeds the local Asset Studio Hub SQLite task board (.asset-studio/studio.sqlite3)
# with Tales Doom's milestones, initial tasks, dependencies, doc links, and handoff.
# Safe to run on any fresh clone; skips seeding if tasks already exist unless --force is passed.

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FORCE=0
if [[ "${1:-}" == "--force" ]]; then
  FORCE=1
fi

if ! command -v studio >/dev/null 2>&1; then
  echo "error: 'studio' CLI not found on PATH. Install Asset Studio first." >&2
  exit 1
fi

EXISTING=$(studio task list --dir "$ROOT_DIR" --all --json | python3 -c "import json,sys; print(json.load(sys.stdin)['counts']['total'])")
if [[ "$EXISTING" -gt 0 && "$FORCE" -eq 0 ]]; then
  echo "Asset Studio task board already has $EXISTING tasks. Pass --force to add anyway."
  exit 0
fi

id_of() {
  python3 -c "import json,sys; data=json.load(sys.stdin); print(data['id'] if 'id' in data else data['milestone']['id'] if 'milestone' in data else data['task']['id'])"
}

echo "Creating milestones in $ROOT_DIR..."
M1=$(studio task milestone create --dir "$ROOT_DIR" \
  --title "M1 — E1M1 Geometry & Headless RPG Foundation" \
  --description "Offline E1M1 PRMESH02 converter, full-RPG doom-rules scaffold, doom-e1m1 area/movers, and deterministic headless traversal." \
  --json | id_of)

M2=$(studio task milestone create --dir "$ROOT_DIR" \
  --title "M2 — Original 1993 VGA Pixel Art & Audio Cover" \
  --description "LoRA exploration and 100% original VGA textures, 8-angle animated sprites, weapon viewmodels, Phobos sky, Marine portraits, SFX, and synth-metal music." \
  --json | id_of)

M3=$(studio task milestone create --dir "$ROOT_DIR" \
  --title "M3 — Full-RPG Combat & Classic E1M1 Parity" \
  --description "Adopt upstream rusty-tales #11702-#11706 for full RPG attack/defense/armor combat, FPS mouse-look, nukage hazards, walk-over pickups, barrel chains, viewmodels, and golden transcripts." \
  --json | id_of)

M4=$(studio task milestone create --dir "$ROOT_DIR" \
  --title "M4 — Extemporization Modules (Squad Dungeon Crawler)" \
  --description "Follow-up extension modules layering a 4-Marine squad, RPG builds, and turn-based tactical combat onto the faithful E1M1 base." \
  --json | id_of)

M5=$(studio task milestone create --dir "$ROOT_DIR" \
  --title "M5 — Tales of Rust: Bots vs. Hell-Bugs" \
  --description "Signature original Doom-adjacent roguelike (modules/tales-rust/): 4 weathered modular combat bots with swappable/damageable parts fighting chitinous Mars hell-bugs in procedural levels with diet Brutal Doom kinetic destruction, crunchy parabot meshes, and mildly destructible level elements." \
  --doc "docs/tales-of-rust.md" \
  --json | id_of)

echo "Creating tasks..."

# M1 tasks
T1=$(studio task create --dir "$ROOT_DIR" --milestone "$M1" --priority 1 --status planned \
  --title "Build pure-.NET offline E1M1 PRMESH02 & catalog converter (tools/doom-import)" \
  --description "Convert pure E1M1 sector/linedef geometry (at 16 Doom units = 1 Tales unit) into modules/doom-e1m1/hangar.prmesh plus doors (4), lowering floor (linedef 308), cycling lift (linedef 195), triggers, and entity coordinates. Never copy id binary art/audio; bind logical doom-art IDs." \
  --tags "m1,tools,geometry,place-mesh" \
  --link "doc:docs/design.md,doc:PROVENANCE.md" \
  --json | id_of)

T2=$(studio task create --dir "$ROOT_DIR" --milestone "$M1" --priority 1 --status planned \
  --title "Scaffold modules/doom-rules with full RPG attributes, skills, tracks, items, and monsters" \
  --description "Author doom-rules/module.json, attributes (grit, reflex, tech, nerve), ranked skills, hp/armor tracks, damage_types, weapon/ammo/armor/supply items, monster definitions (zombieman, shotgun_guy, imp, explosive_barrel), tactical bodies/behaviors, and bounded TS hooks. Validate with tales module validate." \
  --tags "m1,rules,rpg" \
  --link "doc:docs/design.md" \
  --json | id_of)

T3=$(studio task create --dir "$ROOT_DIR" --milestone "$M1" --priority 2 --status planned \
  --depends "$T1,$T2" \
  --title "Scaffold modules/doom-e1m1 campaign and prove headless E1M1 traversal" \
  --description "Wire Hangar area, sky, stationary lights, 4 auto-closing doors, lowering floor, cycling lift, 3 secrets, and exit switch event. Add scripts/smoke-test.sh and initial headless traversal golden transcript in tests/golden/." \
  --tags "m1,campaign,smoke-test" \
  --link "doc:docs/design.md" \
  --json | id_of)

# M2 tasks (original VGA art & audio — unblocked in parallel!)
T4=$(studio task create --dir "$ROOT_DIR" --milestone "$M2" --priority 1 --status planned \
  --title "Run VGA pixel-art LoRA & style calibration studies in studio imggen" \
  --description "Explore 1993 MS-DOS 256-color VGA pixel-art LoRAs on den-nimo using modules/doom-art/source/style.json (phobos-vga). Post contact sheets to Asset Studio Hub Feed for review and lock the winning recipe." \
  --tags "m2,art,lora,imggen" \
  --link "doc:docs/art-direction.md" \
  --json | id_of)

T5=$(studio task create --dir "$ROOT_DIR" --milestone "$M2" --priority 2 --status planned \
  --depends "$T4" \
  --title "Generate & ship original tileable VGA wall/flat textures and Phobos sky panorama" \
  --description "Produce seamless nearest-neighbor VGA textures covering all E1M1 architectural families (techbase bulkheads, cobalt entrance floor, computers, blast doors, nukage slime, exit sign/door) plus overcast Phobos mountain sky panorama. Commit final runtime PNGs under modules/doom-art/." \
  --tags "m2,art,textures,sky" \
  --link "doc:docs/art-direction.md,doc:PROVENANCE.md" \
  --json | id_of)

T6=$(studio task create --dir "$ROOT_DIR" --milestone "$M2" --priority 2 --status planned \
  --depends "$T4" \
  --title "Generate & ship original 8-angle sprites (Trooper, Breacher, Imp, Barrel, Pickups)" \
  --description "Produce crisp VGA 8-direction sprite sheets (idle/walk/attack/pain/death) for Former Trooper, Former Breacher, and Hellion Imp, plus Hazard Drum (idle + explosion) and all 11 pickup sprites." \
  --tags "m2,art,sprites" \
  --link "doc:docs/art-direction.md" \
  --json | id_of)

T7=$(studio task create --dir "$ROOT_DIR" --milestone "$M2" --priority 2 --status planned \
  --depends "$T4" \
  --title "Generate & ship original VGA weapon viewmodels and reactive Marine HUD portraits" \
  --description "Produce 320x168 nearest-neighbor viewmodel sheets (fist, pistol, shotgun + fullbright muzzle flashes) and damage-reactive Marine status face states via studio portrait." \
  --tags "m2,art,viewmodels,portraits" \
  --link "doc:docs/art-direction.md" \
  --json | id_of)

T8=$(studio task create --dir "$ROOT_DIR" --milestone "$M2" --priority 2 --status planned \
  --title "Create & ship original retro SFX pack and E1M1-inspired synth-metal music" \
  --description "Synthesize/generate 100% original retro WAV SFX (weapons, doors, lift, switches, pickups, barrel explosion, secrets, nukage, enemy/marine pain & death) and an original 1993 synth-metal hangar track under modules/doom-art/audio/." \
  --tags "m2,audio,sfx,music" \
  --link "doc:docs/art-direction.md,doc:PROVENANCE.md" \
  --json | id_of)

# M3 tasks (adopting upstream rusty-tales #11702-#11706)
T9=$(studio task create --dir "$ROOT_DIR" --milestone "$M3" --priority 1 --status planned \
  --depends "$T2,$T3" \
  --title "Wire full-RPG attack/defense checks, armor-track splitting & pain stagger (tracks rusty-tales #11702)" \
  --description "Once rusty-tales #11702 lands, connect fist/pistol/shotgun and enemy attacks through real ruleset actions/checks, green (33%) & blue (50%) armor-track damage splitting, and pain-chance interrupts. Verify with tales sim combat and deterministic transcripts." \
  --tags "m3,combat,rpg,upstream" \
  --link "doc:docs/design.md" \
  --json | id_of)

T10=$(studio task create --dir "$ROOT_DIR" --milestone "$M3" --priority 1 --status planned \
  --depends "$T9" \
  --title "Wire 3D crosshair free-fire & 7-pellet shotgun spread (tracks rusty-tales #11703)" \
  --description "Adopt target.aim=crosshair, require_target=false, vertical_assist_deg, and multi-pellet spread for Shotgun (7 pellets) and Former Breacher (3 pellets)." \
  --tags "m3,combat,continuous-3d,upstream" \
  --link "doc:docs/design.md" \
  --json | id_of)

T11=$(studio task create --dir "$ROOT_DIR" --milestone "$M3" --priority 2 --status planned \
  --depends "$T3,$T9" \
  --title "Wire nukage on_stay hazards, conditional auto-pickups & barrel chain blasts (tracks rusty-tales #11705)" \
  --description "Enable periodic nukage damage ticks (915 ms), all 53 placed pickups + 25 enemy drops with classic Doom overheal/cap guards, and LOS-occluded explosive barrel chain reactions with linear falloff." \
  --tags "m3,world,hazards,barrels,upstream" \
  --link "doc:docs/design.md" \
  --json | id_of)

T12=$(studio task create --dir "$ROOT_DIR" --milestone "$M3" --priority 1 --status planned \
  --depends "$T3,$T5,$T6,$T7,$T8" \
  --title "Wire FPS mouse-look controls, animated sprites, weapon viewmodels & UAC HUD (tracks #11704 & #11706)" \
  --description "Enable controls=fps (pointer-lock mouse-look, click-to-fire, E interact, 1-3 weapon hotkeys, Shift sprint, 90 deg FOV), 8-angle animated enemy clips, weapon viewmodels, and full-viewport UAC status bar HUD panel." \
  --tags "m3,fps,ui,presentation,upstream" \
  --link "doc:docs/design.md,doc:docs/art-direction.md" \
  --json | id_of)

T13=$(studio task create --dir "$ROOT_DIR" --milestone "$M3" --priority 1 --status planned \
  --depends "$T10,$T11,$T12" \
  --title "Full E1M1 parity verification: golden transcripts + live MP4 walkthrough proofs" \
  --description "Run full start-to-exit E1M1 headless golden transcript (combat, armor absorption, doors, lift, lowering floor, nukage, barrel chain, all 3 secrets, exit intermission, save/load round-trip) and publish live desktop stills + MP4 gameplay clips to Asset Studio Hub." \
  --tags "m3,verification,playtest" \
  --link "doc:docs/design.md" \
  --json | id_of)

# M4 follow-up task
T14=$(studio task create --dir "$ROOT_DIR" --milestone "$M4" --priority 3 --status done \
  --depends "$T13" \
  --title "Design follow-up extension module: 4-Marine Squad Dungeon Crawler (doom-squad)" \
  --description "Extemporize on top of the faithful E1M1 base as a separate extension module: 4-Marine squad roles (Pointman, Breacher, Tech, Medic), mid-run RPG leveling/perks, and tactical real-time/turn-based encounters." \
  --tags "m4,extension,squad-rpg" \
  --link "doc:docs/design.md" \
  --json | id_of)

# M5 — Tales of Rust: Bots vs. Hell-Bugs
T15=$(studio task create --dir "$ROOT_DIR" --milestone "$M5" --priority 1 --status done \
  --title "Clone doom-fireteam into standalone modules/tales-rust campaign" \
  --description "Keep doom-e1m1 and doom-fireteam intact (preserving agent training sessions), clone doom-fireteam into modules/tales-rust ('Tales of Rust — Mars Bot Squad'), wire into asset-studio.json, and validate cleanly." \
  --tags "m5,tales-rust,campaign,scaffold" \
  --link "doc:docs/tales-of-rust.md" \
  --json | id_of)

T16=$(studio task create --dir "$ROOT_DIR" --milestone "$M5" --priority 1 --status done \
  --title "Generate Bots vs. Hell-Bugs concept art studies (MOSS LivingWorlds VGA)" \
  --description "Explore weathered modular space-marine combat bots (Pointman, Heavy, Medic/Tech chassis) and chitinous Mars hell-bugs (Skitter-Spitter, Hell-Mantis, Brood-Goliath with neon-green bioluminescent ichor) using our locked phobos-vga-moss-lw2 LoRA recipe, and publish contact sheets + review batch to Asset Studio Hub Feed." \
  --tags "m5,tales-rust,art,concepts,imggen" \
  --link "doc:docs/tales-of-rust.md" \
  --json | id_of)

T17=$(studio task create --dir "$ROOT_DIR" --milestone "$M5" --priority 1 --status planned \
  --depends "$T15,$T16" \
  --title "Author crunchy low-poly Bot & Hell-Bug rigs + swappable socket gear via parabot" \
  --description "Once Asset Studio's parabot tool lands, author modular low-poly nearest-neighbor-textured .glb rigs for the 4 combat bot chassis (with hand_r, chest, back, head sockets) + swappable weapon/armor/equipment .glb attachments, plus chitinous Mars hell-bug rigs (Skitter, Breacher, Hell-Mantis, Brood-Goliath)." \
  --tags "m5,tales-rust,art,parabot,meshes" \
  --link "doc:docs/tales-of-rust.md" \
  --json | id_of)

T18=$(studio task create --dir "$ROOT_DIR" --milestone "$M5" --priority 1 --status planned \
  --depends "$T15" \
  --title "Diet Brutal Doom kinetic FX pass (green ichor, chitin shards, sparks, decals & hit-stop)" \
  --description "Build full fx + fx_cue suite for tales-rust: snappy 35-60ms hit-stop, camera kick, weapon recoil, metallic electrical sparks on bot armor hits, bright chitin-fragment bursts + neon-green ichor splashes + persistent glowing green floor splatter decals on bug hits/kills, and chunky Quick Kick / Frag impact feedback — zero grim human gore." \
  --tags "m5,tales-rust,fx,combat-feel,diet-brutal" \
  --link "doc:docs/tales-of-rust.md" \
  --json | id_of)

T19=$(studio task create --dir "$ROOT_DIR" --milestone "$M5" --priority 1 --status planned \
  --depends "$T15" \
  --title "Modular Bot Part Damage & Field Repair RPG system" \
  --description "Model swappable robot components and battle damage through full Rusty Tales RPG mechanics (item_state integrity + component impairment conditions): Cracked Optic (-3 Marksmanship), Sparking Leg Servo (-2 Reflex), Jammed Actuator, and Breached Plating (reduced armor_ratio). Add Field Repair Kits, Chen-03's Arc-Welder repair action, UAC Repair Bay Terminals, and salvage part swaps from shared squad inventory." \
  --tags "m5,tales-rust,rpg,part-damage,repair" \
  --link "doc:docs/tales-of-rust.md" \
  --json | id_of)

T20=$(studio task create --dir "$ROOT_DIR" --milestone "$M5" --priority 2 --status planned \
  --depends "$T15,$T18,$T19" \
  --title "Re-theme tales-rust roster, hell-bug bestiary, salvage loot & Mars sectors" \
  --description "Re-skin modules/tales-rust/ entities, dialogue, codex, loot tables, and procedural sectors from human Marines/zombies to 4 weathered Mars combat bots (Vance-01, Kowalski-02, Chen-03, Reyes-04) vs. chitinous Mars hell-bugs (Acid Skitter, Carapace Breacher, Hell-Mantis, Brood-Stalker, Armored Goliath) and volatile Acid Pods." \
  --tags "m5,tales-rust,content,procgen,rpg" \
  --link "doc:docs/tales-of-rust.md" \
  --json | id_of)

T21=$(studio task create --dir "$ROOT_DIR" --milestone "$M5" --priority 3 --status backlog \
  --depends "$T18" \
  --title "R&D: Mildly destructible level elements (shredding walls, columns, cover & doors)" \
  --description "Explore kinetic firefight destructibility without breaking floor navigation: chipping/shredding upper wall cladding, support columns, cover crates, and blast doors during heavy weapon / frag / kick exchanges. Prototype and evaluate two approaches (1: sub-cell subdivided voxels / iso-volume DC voxels on walls/pillars; 2: multi-stage breakaway damage meshes attached to walls/columns/doors) and file focused upstream rusty-tales R&D tasks once a clean pattern emerges." \
  --tags "m5,tales-rust,r-and-d,destructible,voxels" \
  --link "doc:docs/tales-of-rust.md" \
  --json | id_of)

echo "Setting pinned project handoff..."
studio handoff set --dir "$ROOT_DIR" --by "tales-doom.lead" \
  "M5 (Tales of Rust — Bots vs. Hell-Bugs) kicked off: cloned doom-fireteam -> modules/tales-rust/ (leaving doom-e1m1 & doom-fireteam untouched for agent training), generated MOSS LivingWorlds concept art for modular combat bots & Mars hell-bugs, and queued M5 tasks (#17 parabot meshes, #18 diet Brutal Doom FX, #19 part-damage/repair RPG, #20 re-theme, #21 destructible level R&D)."

echo "Seeded 5 milestones, 21 tasks, and project handoff."
