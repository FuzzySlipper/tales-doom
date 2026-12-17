---
title: Tales Doom — M4 Fireteam Extension Design (doom-fireteam)
type: design
status: active
tags: [m4, fireteam, squad, rpg, extension, doom-fireteam, upstream]
summary: Extension module design for a 4-Marine physical 3D RPG fireteam moving organically behind the pointman on top of doom-rules + doom-e1m1.
pinned: false
---

# M4 Extension Design: `modules/doom-fireteam/` — UAC Fireteam RPG

## 1. Vision: Tight 3D Fireteam, Not a Lockstep Blobber

Base `doom-e1m1` stays a faithful solo-Marine E1M1 cover. **`modules/doom-fireteam/`** is an opt-in extension module (`requires: ["doom-rules", "doom-art", "doom-e1m1"]`) that transforms E1M1 into a **party-based first-person tactical RPG** without losing Doom's kinetic 3D feel:

- **Physical 3D squadmates:** Instead of a 4-headed blobber camera, you play first-person as the **Pointman**, while your 3 squadmates physically move behind you in a loose fireteam wedge/column (`follow_party` with wall-sliding, doorway clearance, and personal separation).
- **Turn around and see your squad:** Hysteresis on formation slots means turning around lets you actually look at your teammates covering the rear, check their status, revive a downed marine, or press `F1`–`F4` (`lead <1..4>`) to jump straight into another squadmate's visor while your old marine seamlessly joins the fireteam.
- **Full RPG under the hood:** Every squadmate is a real `state.Party` `Character` backed by their own class, attributes, skills, armor absorption, ammo pool, equipped weapon, XP/leveling, and active tactical skills — never fake NPC followers.

---

## 2. The 4-Marine UAC Fireteam Roster

| Slot | Callsign | Class Archetype | Role & Formation Slot | Signature Weapon & Loadout | Active RPG Skills |
| :---: | --- | --- | --- | --- | --- |
| **1** | **Vance** | **Pointman** (`uac_pointman`) | Front / Player Camera (`[0, 0]`) | Pump Shotgun + 9mm Pistol, Green Armor | **Breach Surge** (brief sprint + evasion boost), **Snap Shot** (fast-windup precision burst) |
| **2** | **Kowalski** | **Heavy Gunner** (`uac_heavy`) | Left-Rear Flank (`[-1.15, 1.45]`) | Rapid-Fire Assault Carbine / Chaingun-style burst, heavy armor | **Suppressive Fire** (cone pin / pain-stagger interrupt), **Brace** (+armor absorption) |
| **3** | **Chen** | **Combat Medic** (`uac_medic`) | Right-Rear Flank (`[1.15, 1.45]`) | Tactical Pistol + Med-Injector | **Field Triage** (targeted ally heal + stabilize downed marine), **Stim Aura** (squad-wide speed/morale buff) |
| **4** | **Reyes** | **Field Tech** (`uac_tech`) | Tail-Gunner (`[0.0, 2.35]`) | Precision Slug Carbine + Scanner | **Target Designator** (marks enemy for +hit/+crit squad focus fire), **Armor Patch** (restores ally armor track) |

### Progression & RPG Loop
- **Shared XP + Individual Class Growth:** Clearing E1M1 rooms, finding secrets, and neutralizing threats awards XP to all 4 marines; leveling unlocks class perks, higher `marksmanship` / `tactics` / `tech` / `medicine` checks, and improved weapon handling.
- **Real Equipment & Ammo Management:** Floor pickups (`doom-e1m1`) and enemy drops feed the squad's real inventories — you can open `Bag` or swap pointman (`F1`–`F4`) to hand shells to the Pointman, armor to the Heavy, or medkits to the Medic.
- **Downed & Revive:** If a flanking Imp or Breacher drops a squadmate behind you, they drop to their downed frame instead of vanishing; the Medic (or any marine pressing `[E]` next to them) can stabilize and revive them mid-mission.

---

## 3. Fireteam Behavior & Orders

Powered by upstream **`#11866`** (`follow_party` + `dist_to_leader`), **`#11867`** (party-backed companion bodies + `lead <1..N>`), and **`#11868`** (`fps_bar` squad strip + `squad` orders):

- **`squad follow` (default):** Teammates trail in soft wedge/column slots (`follow_min: 0.6`, `catchup_dist: 3.5`, `separation: 0.75`, `max_leash: 14.0`), firing opportunistically at spotted hostiles and stepping slightly aside in corridors/doorways without blocking the player.
- **`squad hold`:** Teammates anchor at their current coordinates and cover sightlines (ideal for setting up a crossfire before opening a blast door!).
- **`squad engage`:** Teammates aggressively advance and flank visible enemies within `dist_to_leader <= 8.0`.
- **`squad focus`:** Concentrates fireteam target priority on the hostile nearest the pointman's crosshair.
- **Superhot (`P`) & Real-Time/Turn-Based Pacing (`Enter`):** Works seamlessly with both live FPS firefights and slow-motion/tactical RPG command moments when issuing squad skills or swapping pointman.

---

## 4. Visual & Audio Assets (Original VGA Cover)

All new art will live inside `modules/doom-fireteam/` (keeping base `doom-art` untouched) using our locked **MOSS Base (`wy-livingworlds-v2-moss`) + Nano Banana 3 turnaround + `vga_quantize.py` Mode 13h** pipeline:
- **3 Distinct Squadmate 8-Angle `directional_stills` Sheets:** Visually readable silhouettes & helmet/trim accents (Heavy: bulky olive/amber shoulder pads; Medic: white/red cross visor & pack; Tech: cobalt/cyan visor & scanner rig) with `idle`, `move`, `attack`, `pain`, and `death`/`downed` clips.
- **3 Reactive Squad Portraits:** Clean 3-state (`normal`, `bruised`, `critical`) VGA portraits for the compact `fps_bar` squad strip.
- **Optional Audio:** Brief synthesized radio barks / confirmation clicks on squad orders (`squad follow` / `hold` / `engage`) via Sound Blaster 16 DSP.

---

## 5. Upstream Dependencies (`rusty-goldbox`)

| Den Task | Priority | Purpose |
| --- | :---: | --- |
| **`#11866`** | P2 | `follow_party` loose fireteam formation state (`slot_offset`, `separation`, `catchup_dist`, `max_leash`, hysteresis) + `dist_to_leader` guard in `TacticsBehaviors`. |
| **`#11867`** | P2 | Party-member-backed 3D companion bodies (`party[1..N]` bound to real `Character` state) + `lead <1..N>` pointman swap in continuous-3D areas. |
| **`#11868`** | P3 | Compact squad roster strip in `fps_bar` (`party.length > 1`) + ruleset-agnostic `squad follow \| hold \| engage \| focus` commands and `controlsRegistry.js` bindings. |
