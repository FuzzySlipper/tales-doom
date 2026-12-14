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
T14=$(studio task create --dir "$ROOT_DIR" --milestone "$M4" --priority 3 --status backlog \
  --depends "$T13" \
  --title "Design follow-up extension module: 4-Marine Squad Dungeon Crawler (doom-squad)" \
  --description "Extemporize on top of the faithful E1M1 base as a separate extension module: 4-Marine squad roles (Pointman, Breacher, Tech, Medic), mid-run RPG leveling/perks, and tactical real-time/turn-based encounters." \
  --tags "m4,extension,squad-rpg" \
  --link "doc:docs/design.md" \
  --json | id_of)

echo "Setting pinned project handoff..."
studio handoff set --dir "$ROOT_DIR" --by "tales-doom.bootstrap" \
  "M0 complete: public repo bootstrapped, Asset Studio Hub PM initialized, and 5 upstream rusty-tales tasks filed in Den (rusty-goldbox #11702-#11706). Next up in parallel: (1) M1 offline E1M1 PRMESH02 converter + full-RPG doom-rules scaffold, and (2) M2 VGA pixel-art LoRA calibration studies in studio imggen."

echo "Seeded 4 milestones, 14 tasks, and project handoff."
