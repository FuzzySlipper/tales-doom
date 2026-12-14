---
title: Original 1993 VGA Pixel Art & Audio Direction
type: guide
status: active
tags: [art-direction, vga-pixel-art, lora, audio, asset-studio]
summary: Complete original-asset checklist, 1993 VGA palette & LoRA exploration plan, and retro SFX/music direction for our respectful Doom E1M1 cover.
pinned: true
---

# Original 1993 VGA Pixel Art & Audio Direction

Every recognizable visual and audio asset in `modules/doom-art/` is a **newly created original rendition** inspired by the gritty 1993 MS-DOS 256-color VGA sci-fi techbase aesthetic — close enough in mood, silhouette, and color grammar to feel immediately at home in an E1M1 cover, while remaining 100% original work.

Our style contract lives in [modules/doom-art/source/style.json](../modules/doom-art/source/style.json) (`id: "phobos-vga"`, `sampling: "nearest"`).

---

## 1. Visual Craft & LoRA Exploration (`studio imggen`)

- **Target look:** Crisp, richly detailed 1993 VGA pixel art (ordered dithering, strong readable silhouettes, weathered riveted metal, industrial warning stripes, glowing radioactive green slime, warm overhead fluorescent panels, stark value contrast).
- **Pipeline:**
  1. Experiment with VGA pixel-art LoRAs and prompt workflows in `modules/doom-art/source/imggen/` on `den-nimo` (`studio imggen`).
  2. Lock a cohesive palette and pixel density across all texture, sprite, and viewmodel sets (`studio style`).
  3. Post drafts and contact sheets to the Asset Studio Hub feed (`art-proof-viewer`) for Patch's Good/Maybe/Bad review before exporting final nearest-neighbor runtime PNGs into `modules/doom-art/`.
  4. Commit final runtime PNGs and audio files in git so anyone cloning `tales-doom` can play immediately.

---

## 2. Asset Cover Checklist

### A. Seamless Wall & Flat Textures (`modules/doom-art/textures/`)
Original tileable 64×64 / 128×128 VGA textures grouped by E1M1 architectural family:
- **Techbase Bulkheads:** Olive-tan riveted panels (`tech_tan_a/b`), brushed steel wall (`steel_ribbed`, `steel_grid`), ribbed concrete/metal trim (`brown_pillar`, `brown_wall`, `brown_grime`), support struts (`support_strut`).
- **Computers & Signage:** Blinking CRT computer banks (`comp_tall`, `comp_tile`, `comp_panel`, `comp_monitor`), glowing wall light strips (`light_strip`), red/grey `EXIT` sign & exit bulkhead door (`exit_sign`, `exit_door`), wall switch (`switch_off`, `switch_on`).
- **Doors & Tracks:** Heavy sliding steel blast doors (`door_large_a/b`, `door_small`), vertical door jamb & track (`door_stop`, `door_track`).
- **Floors & Ceilings:** Riveted hex/plate steel (`floor_hex`, `floor_plate`), cobalt blue carpet/vinyl (`floor_cobalt` — iconic Hangar entrance floor!), dark industrial ceiling tiles (`ceil_dark`, `ceil_grid`), recessed ceiling light fixtures (`ceil_light_a/b`), stair risers (`step_metal`, `step_dark`), and bubbling toxic green slime (`nukage_slime`, `nukage_trim`).

### B. Sky Panorama (`modules/doom-art/skies/`)
- `phobos_sky.png`: Original seamless equirectangular overcast misty mountain skyline in cool desaturated slate/grey-blue tones visible through E1M1's open courtyards.

### C. 8-Angle Animated Sprites (`modules/doom-art/sprites/`)
All characters/props authored in `modules/doom-art/source/sprites/` with tight cutouts and crisp pixel silhouettes:
- **Former Trooper (`zombieman`):** Khaki/olive armor, rifle, 8 angles × (`idle`, `walk`, `attack`, `pain`) + `death`.
- **Former Breacher (`shotgun_guy`):** Charcoal/crimson tactical vest, pump scattergun, 8 angles × (`idle`, `walk`, `attack`, `pain`) + `death`.
- **Hellion Imp (`imp`):** Spined russet-brown horned demon throwing glowing amber-orange fireballs, 8 angles × (`idle`, `walk`, `attack`, `pain`) + `death`, plus `fireball` projectile & burst frames.
- **Explosive Hazard Drum (`explosive_barrel`):** Industrial grey drum with glowing bubbling green slime top (`idle` loop + multi-frame `explode` sequence).
- **World Pickups (single-view crisp VGA sprites):** `health_bonus` (blue vial), `armor_bonus` (steel helm), `stimpack`, `medikit`, `green_armor` (security vest), `blue_armor` (heavy combat vest), `bullet_clip`, `bullet_box`, `shell_pack`, `shell_box`, `shotgun_pickup`.

### D. First-Person Weapon Viewmodels (`modules/doom-art/viewmodels/`)
Bottom-anchored 320×168 nearest-neighbor VGA viewmodel frames (idle, fire + fullbright muzzle flash, recoil/pump):
- `viewmodel_fist` (armored gloved knuckle punch)
- `viewmodel_pistol` (chunky industrial 9mm sidearm)
- `viewmodel_shotgun` (heavy dark-steel pump scattergun with pump-cycle frames)

### E. HUD Portraits & UI Skin (`modules/doom-art/portraits/`, `skin.json`)
- **Marine Status Face:** Reactive VGA pixel mugshot (`healthy`, `scuffed`, `bloodied`, `critical`, `dead`, plus glancing left/right/grinning states via `studio portrait`).
- **UI Skin (`uac_steel`):** Beveled steel bottom status bar (Ammo, Health, Marine Face, Arms 1–3, Armor, Kills/Items/Secrets) with crisp pixel numerals.

### F. Original Retro Audio (`modules/doom-art/audio/`)
100% original synthesized/generated retro PCM WAV / Ogg Vorbis audio:
- **Weapon SFX:** `sfx_fist_hit`, `sfx_pistol_fire`, `sfx_shotgun_fire`, `sfx_dry_click`.
- **World SFX:** `sfx_door_open`, `sfx_door_close`, `sfx_lift_start`, `sfx_lift_stop`, `sfx_switch`, `sfx_pickup_item`, `sfx_pickup_weapon`, `sfx_barrel_explode`, `sfx_secret_found`, `sfx_nukage_burn`.
- **Combat SFX:** `sfx_enemy_alert`, `sfx_enemy_pain`, `sfx_enemy_death`, `sfx_imp_fireball`, `sfx_marine_pain`, `sfx_marine_death`.
- **Music:** `music_e1m1_cover.ogg` — original energetic 1993-style FM/General-MIDI synth-metal tribute track inspired by classic thrash-metal hangar energy.
