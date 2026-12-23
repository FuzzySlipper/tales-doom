#!/usr/bin/env python3
"""
Check the squad's first-person arms, holds and clips against the game's own data. Exits 1 with a line per fault.

What it holds to, for every bot:
  - the arms model is up to date with the bot, and exactly as tall as assets.json says, so the game draws it unscaled;
  - every clip the figure names is in the model, every action has one, and every stance has its idle, walk, kick and throw;
  - an action's clip, played over the whole action as the game does, strikes at the end of the windup;
  - a clip starts and ends in its stance's idle, so nothing jumps when it begins or hands back;
  - the off hand stays on a long gun's fore-end, and the elbow never flips from one frame to the next;
  - a long gun is held close: the support arm is bent, and its elbow is below the view;
  - no shoulder shows in any idle;
  - a kick goes straight out with no twist in the foot, shows the leg from the knee, and stays out for a beat;
  - a slash or punch cocks, snaps across in a frame or two, and holds its finish in view;
  - a melee hit jolts the view, flashes the enemy only for a blink, and throws sparks (`cues.json`);
  - a held gun points roughly where its ready pose says, so the clips aren't stale, and that is loosely ahead, not at the crosshair;
  - muzzle sockets, which the shot effects use, sit at the muzzle of the weapon as it's held.

How a pose looks is for eyes: play it in the game, and show the frames to someone who hasn't been told what changed.

Usage:
  python3 tools/parabot-paint/check_fps.py
"""
import json
import re
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bot_pose import Bot, View, at, place  # noqa: E402
from fps_arms import HEIGHT, arms_path, figure_for, write_arms  # noqa: E402
from merge_clip_pack import read_glb  # noqa: E402
from rebake_fps_clip import BOTS, CLIPS, FPS_DIR, LONG_GUNS, MODULE, STANCES, held_rig  # noqa: E402

RULES = MODULE.parent / "doom-rules"
FRAME = 1 / 60
STRIKE_SLACK = 0.025  # Seconds a clip's strike may be from the end of its action's windup.
HANDOVER = 0.03  # Metres a hand may be from where the idle has it when a clip starts or ends.
SUPPORT_SLACK = 0.035  # Metres the off hand may drift along a long gun from where the hold puts it.
ELBOW_JUMP = 0.15  # Metres an elbow may move in a 60th of a second. A thrown arm comes near it; a flipped elbow is well past it.
MUZZLE_SLACK = 0.03
SHOULDER = 0.055  # Radius of the ball at the top of an upper arm.
STRAIGHT_ARM = 0.93  # How much of its full length a support arm may span. Past this, bring the gun or the off hand closer.
AIM_SLACK = 18  # Degrees a held gun may point from where its ready pose says. A wrist often stops some way short.
CROSSHAIR = 7  # A barrel this close to the view direction, in degrees, points at the crosshair. The shot is a raycast: nothing needs it to.
KICK_OUT = (0.1, 0.24)  # Seconds into a kick between which the boot is out: it hits at once, then stays out there to sell the hit.
BOOT_TALL = 0.2  # The least of the view's height it fills then.
BOOT_TURN = 20  # Degrees the boot may turn or lean from straight ahead then.
KNEE_BELOW = -1.2  # The knee is no lower than this then (-1 is the bottom of the view), or only a stub of the leg shows.
KICK_REACH = 0.93  # How much of the foot's furthest reach it keeps then.
SLASHES = {"FPS_Melee_Slash": "weapon_crowbar", "FPS_Knife_Slash": "weapon_bayonet"}  # And the weapon each is seen with.
COCKED = 35  # Degrees a slash's wind-up turns the weapon from where it idles. Less, and nobody sees it coming.
CUT = 0.05  # The longest a slash may take from cocked to finished, in seconds: it snaps, with a frame or two between.
STILL = 15  # Degrees a weapon may drift while it's cocked, or held at the finish.
PUNCHES = ("FPS_Punch",)
FIST_COCKED = 12  # The same two for a punch: degrees the fist moves across the view, since it has no blade to turn.
FIST_STILL = 6
FINISH = 0.3  # The least of the whole action a slash holds its finish for, with the weapon in view. The hold sells the hit.
MELEE = ("punch", "slash_bayonet", "swing_crowbar", "quick_kick")
HIT_KICK = 0.6  # The least camera kick and shake a melee hit has. The game turns a kick of 1 into 2.8 degrees, and a shake of 1 into 5.5 cm.
HIT_FLASH = 40  # The longest it paints the enemy white, in milliseconds. Longer hides the flinch, just when the finish is held to show it.
WALL_SHAKE = 0.2  # The least shake when it hits a wall instead.
STANCE_MOVES = ("fps_idle", "fps_walk", "fps_quick_kick", "fps_throw_frag")


def load(path):
    return json.loads(path.read_text())


def spec_of(clip):
    return load(FPS_DIR / f"{clip.spec}.motion.json")


def by_clip_name():
    return {clip.name or spec_of(clip)["name"]: (key, clip) for key, clip in CLIPS.items()}


def stance_of(key, clip):
    """The idle a clip starts from: its own stance's, or its ready pose's for the shots and swings."""
    ready = clip.ready or Path(spec_of(clip)["anchor"]).name.removesuffix(".pose.json")
    gun = ready.removeprefix("fps_").removesuffix("_ready")
    return f"FPS_Idle_{STANCES[gun]}" if gun in STANCES else "FPS_Idle"


def check_actions(figure):
    """Strikes against the rules' timed actions, and nothing missing from the clip map."""
    faults, names = [], by_clip_name()
    actions = {a["id"]: a for a in load(RULES / "tactics.json") if a["type"] == "timed_action"}
    clips = figure["clips"]
    for key in [m + s for m in STANCE_MOVES for s in ("", *(f"_{g}" for g in STANCES))]:
        if key not in clips:
            faults.append(f"no {key} in the clip map")
    squad = next(b for b in load(RULES / "tactics.json") if b["type"] == "body" and b["id"] == "marine_body")
    for action in squad["actions"]:
        if f"fps_{action}" not in clips:
            faults.append(f"the squad can {action}, but the figure has no fps_{action}")
    for key, entry in clips.items():
        action = next((a for a in sorted(actions, key=len, reverse=True) if re.fullmatch(rf"fps_{a}(_({'|'.join(STANCES)}))?", key)), None)
        if entry["clip"] not in names:
            faults.append(f"{key} plays {entry['clip']}, which rebake_fps_clip.py doesn't bake")
        elif action and not action.startswith("use_"):
            spec = spec_of(names[entry["clip"]][1])
            a = actions[action]
            total = sum(float(a[f"{p}_ms"]) for p in ("windup", "commit", "effect", "recovery")) / 1000
            strike, windup = spec["marks"]["strike"] * total / spec["duration"], float(a["windup_ms"]) / 1000
            if abs(strike - windup) > STRIKE_SLACK:
                faults.append(f"{key}: {spec['name']} strikes {strike:.3f} s into {action}, whose windup ends at {windup} s")
    return faults


def check_loads(gltf):
    """The counts the game insists on. It keeps drawing the last model it could load, so a bad file is easy to miss."""
    count = lambda i: gltf["accessors"][i]["count"]
    faults = [f"skin {i} has {len(s['joints'])} joints but {count(s['inverseBindMatrices'])} bind poses: the game can't load it"
              for i, s in enumerate(gltf["skins"]) if count(s["inverseBindMatrices"]) != len(s["joints"])]
    for m in gltf["meshes"]:
        if any(len({count(a) for a in p["attributes"].values()}) > 1 for p in m["primitives"]):
            faults.append(f"mesh {m['name']} has vertex data of different lengths: the game can't load it")
    for a in gltf["animations"]:
        if any(count(s["input"]) != count(s["output"]) for s in a["samplers"]):
            faults.append(f"{a['name']} has a track with more times than values, or fewer: the game can't load it")
    return faults


def check_kick(bot, view, title):
    """A kick goes straight out, with no twist in the foot, shows the whole leg from the knee, and stays out for a beat."""
    points = np.concatenate([bot.read(p["attributes"]["POSITION"]) for m in bot.gltf["meshes"] if m["name"] == "boot_foot" for p in m["primitives"]])
    skin = bot.gltf["skins"][0]
    joint = [bot.nodes[j].get("name") for j in skin["joints"]].index("mixamorig:RightFoot")
    rest = bot.read(skin["inverseBindMatrices"])[joint].reshape(4, 4).T
    reach = {t: view.see(bot.joint(title, t, "mixamorig:RightFoot")[:3, 3])[2] for t in np.arange(0, bot.times(title)[-1], FRAME)}
    faults = []
    for t in KICK_OUT:
        pose = bot.joint(title, t, "mixamorig:RightFoot") @ rest
        seen = view.screen(at(pose, points))
        tall = (min(1, seen[:, 1].max()) - max(-1, seen[:, 1].min())) / 2
        side = pose[:3, 0] / np.linalg.norm(pose[:3, 0])  # Across the boot. Level and square to the view when the foot is straight.
        turn = np.degrees(np.arccos(min(1, abs(side[0]))))
        knee = view.screen(bot.joint(title, t, "mixamorig:RightLeg")[:3, 3])[1]
        kept = view.see(bot.joint(title, t, "mixamorig:RightFoot")[:3, 3])[2] / max(reach.values())
        if tall < BOOT_TALL:
            faults.append(f"{title}: the boot fills only {tall:.0%} of the view's height at {t} s: raise the leg")
        if turn > BOOT_TURN:
            faults.append(f"{title}: the boot is turned {turn:.0f} degrees at {t} s: a kick goes straight ahead")
        if knee < KNEE_BELOW:
            faults.append(f"{title}: the knee is far below the view at {t} s, so only a stub of the leg shows: see KICK_HIP in fps_arms.py")
        if kept < KICK_REACH:
            faults.append(f"{title}: the foot is only {kept:.0%} of the way out at {t} s: it should be out there for a beat")
    return faults


def check_strike(bot, view, title, strike, rig=None):
    """A strike is two poses with a snap between them: cocked, clearly not the idle, then a finish that is held in view.

    A weapon (`rig`) is followed by where its blade points, a bare fist by where it is in the view."""
    end = bot.times(title)[-1]
    times = np.arange(0, end + FRAME / 2, FRAME)
    hands = [bot.joint(title, t, "mixamorig:RightHand") for t in times]
    if rig:
        what, moves, cocked, still = "weapon", "turns", COCKED, STILL
        socket = rig["socket"]
        hold = place(socket["position"], socket["quaternion"], [socket["scale"]] * 3)
        grip, tip = (at(hold, rig["parts"][part]["point"]) for part in ("primaryGrip", "tip"))
        shown = np.array([at(h, tip) for h in hands])
        points = shown - [at(h, grip) for h in hands]
    else:
        what, moves, cocked, still = "fist", "moves", FIST_COCKED, FIST_STILL
        shown = np.array([h[:3, 3] for h in hands])
        points = view.see(shown)
    points /= np.linalg.norm(points, axis=1, keepdims=True)

    def turned(i):
        return np.degrees(np.arccos(np.clip(points @ points[i], -1, 1)))

    before = int(np.flatnonzero(times < strike - FRAME / 4)[-1])
    middle = int(np.argmin(abs(times - (strike + FINISH / 2 * end))))
    finish = turned(middle) < still
    first = last = middle
    while first > 0 and finish[first - 1]:
        first -= 1
    while last + 1 < len(times) and finish[last + 1]:
        last += 1
    faults = []
    if turned(0)[before] < cocked:
        faults.append(f"{title}: the wind-up {moves} the {what} only {turned(0)[before]:.0f} degrees from the idle: cock it further")
    if times[first] - times[before] > CUT + FRAME / 4:
        faults.append(f"{title}: the cut takes {times[first] - times[before]:.2f} s: snap from cocked to finished in a frame or two")
    if turned(before)[middle] < cocked:
        faults.append(f"{title}: the {what} {moves} only {turned(before)[middle]:.0f} degrees in the cut: finish further across")
    if times[last] - times[first] < FINISH * end:
        faults.append(f"{title}: the finish is held for {times[last] - times[first]:.2f} s of {end:.2f}: hold it longer and come back faster")
    seen = view.screen(shown[first:last + 1])
    if (view.see(shown[first:last + 1])[:, 2] < view.near).any() or (np.abs(seen) > 1.05).any():
        faults.append(f"{title}: the {what} leaves the view while its finish is held, so the screen is empty when the hit should show")
    return faults


def check_bot(name):
    faults = []
    assets = load(MODULE / "assets.json")
    whole = figure_for(assets, name)
    arms = next(a for a in assets if a["id"] == whole["headless_model"])
    figure, glb = arms["figure"], MODULE / arms["file"]
    if glb != arms_path(MODULE / "meshes" / "bots" / f"{name}.glb"):
        return [f"headless_model draws {arms['file']}"]
    with tempfile.TemporaryDirectory() as td:
        fresh = write_arms(MODULE / "meshes" / "bots" / f"{name}.glb", Path(td) / "arms.glb")
        if fresh.read_bytes() != glb.read_bytes():
            faults.append("arms model is out of date: run tools/parabot-paint/fps_arms.py")
    gltf, _ = read_glb(glb)
    unloadable = check_loads(gltf)
    if unloadable:
        return faults + unloadable
    spans = [gltf["accessors"][p["attributes"]["POSITION"]] for m in gltf["meshes"] for p in m["primitives"]]
    low, high = min(a["min"][1] for a in spans), max(a["max"][1] for a in spans)
    if abs(low) > 1e-3 or abs(high - low - figure["height"]) > 1e-3 or figure["height"] != HEIGHT:
        faults.append(f"arms model spans {low:.3f} to {high:.3f} m, but its height is {figure['height']}: the game would rescale it")

    bot = Bot(glb)
    for key, entry in figure["clips"].items():
        if entry["clip"] not in bot.clips:
            faults.append(f"{key} plays {entry['clip']}, which isn't in the arms model")
    faults += check_actions(figure)

    rigs = {w: held_rig(w, whole) for w in {c.weapon for c in CLIPS.values()}}
    spot = lambda clip, t, joint: bot.joint(clip, t, f"mixamorig:{joint}")
    for title, (key, clip) in by_clip_name().items():
        if title not in bot.clips:
            faults.append(f"no {title} in the model")
            continue
        rig, end = rigs[clip.weapon], bot.times(title)[-1]
        idle = stance_of(key, clip)
        if title != idle and "_walk" not in key:
            for t in (0, end):
                for hand in ("RightHand", "LeftHand"):
                    gap = np.linalg.norm(spot(title, t, hand)[:3, 3] - spot(idle, 0, hand)[:3, 3])
                    if gap > HANDOVER:
                        faults.append(f"{title}: {hand} is {gap * 100:.0f} cm from {idle} at {t:.2f} s")
        times = np.arange(0, end + FRAME / 2, FRAME)
        for side in ("Left", "Right"):
            elbow = np.array([spot(title, t, f"{side}ForeArm")[:3, 3] for t in times])
            jump = np.linalg.norm(np.diff(elbow, axis=0), axis=1)
            if (title in SLASHES or title in PUNCHES) and side == "Right":  # The snap itself: the arm goes from one pose to the next in two frames.
                strike = spec_of(clip)["marks"]["strike"]
                jump = jump[abs(times[1:] - FRAME / 2 - strike) > 1.5 * FRAME]
            if len(jump) and jump.max() > ELBOW_JUMP:
                faults.append(f"{title}: {side.lower()} elbow jumps {jump.max() * 100:.0f} cm at {times[jump.argmax() + 1]:.2f} s")
        if clip.weapon.removeprefix("weapon_") in LONG_GUNS and "_throw" not in key and "_kick" not in key and "pump" not in str(spec_of(clip)).lower():
            socket = rig["socket"]
            hold = place(socket["position"], socket["quaternion"], [socket["scale"]] * 3)
            reach = [np.linalg.norm(at(np.linalg.inv(spot(title, t, "RightHand") @ hold), spot(title, t, "LeftHand")[:3, 3])
                                    - rig["offHandGrip"]["surfacePoint"]) * socket["scale"] for t in times]
            if max(reach) - min(reach) > SUPPORT_SLACK:
                faults.append(f"{title}: the off hand slides {(max(reach) - min(reach)) * 100:.0f} cm on the gun")

    view = View(load(FPS_DIR / "fps-context.json"), whole["fps_offset"])
    for gun in LONG_GUNS:
        title = f"FPS_Idle_{STANCES[gun]}"
        shoulder, elbow, wrist = (spot(title, 0, f"Left{part}")[:3, 3] for part in ("Arm", "ForeArm", "Hand"))
        span = np.linalg.norm(wrist - shoulder) / (np.linalg.norm(elbow - shoulder) + np.linalg.norm(wrist - elbow))
        if span > STRAIGHT_ARM:
            faults.append(f"{title}: the support arm is {span:.0%} straight: bring the gun or its off hand closer")
        if view.see(elbow)[2] > view.near and view.screen(elbow)[1] > -1:
            faults.append(f"{title}: the support elbow is in view")
    for title in ["FPS_Idle", *(f"FPS_Idle_{label}" for label in STANCES.values())]:
        for side in ("Left", "Right"):
            joint = spot(title, 0, f"{side}Arm")[:3, 3]
            tops = [joint + SHOULDER * np.array([x, 1, z]) / np.sqrt(x * x + 1 + z * z) for x in (-1, 0, 1) for z in (0, 1, 2)]
            if any(view.see(p)[2] > view.near and (np.abs(view.screen(p)) < 1).all() for p in tops):
                faults.append(f"{title}: the {side.lower()} shoulder is in view")

    for title in bot.clips:
        if title.startswith("FPS_Kick"):
            faults += check_kick(bot, view, title)
    names = by_clip_name()
    for title in (*SLASHES, *PUNCHES):
        if title in bot.clips:
            rig = held_rig(SLASHES[title], whole) if title in SLASHES else None
            faults += check_strike(bot, view, title, spec_of(names[title][1])["marks"]["strike"], rig)

    for gun in STANCES:
        if gun == "fist":
            continue
        socket = rigs[f"weapon_{gun}"]["socket"]
        hold = place(socket["position"], socket["quaternion"], [socket["scale"]] * 3)
        muzzle = at(hold, rigs[f"weapon_{gun}"]["parts"]["muzzle"]["point"])
        title, bore = f"FPS_Idle_{STANCES[gun]}", hold[:3, :3] @ rigs[f"weapon_{gun}"]["parts"]["muzzle"]["dir"]
        held = spot(title, 0, "RightHand")
        ahead = view.see(at(held, muzzle + bore)) - view.see(at(held, muzzle))
        points = np.degrees([np.arctan2(ahead[0], ahead[2]), np.arctan2(ahead[1], np.hypot(ahead[0], ahead[2]))])
        wanted = load(FPS_DIR / f"fps_{gun}_ready.pose.json")["weaponIk"]["R"]["aim"]
        if np.linalg.norm(points - wanted[:2]) > AIM_SLACK:
            faults.append(f"{title}: the gun points {points.round().tolist()}, but its ready pose says {wanted}: rebake it, or the arm can't reach")
        if np.linalg.norm(points) < CROSSHAIR:
            faults.append(f"{title}: the gun points at the crosshair: drop the muzzle 10-15 degrees")
        for where, sockets in (("arms", figure["sockets"]), ("whole", whole["sockets"])):
            gap = np.linalg.norm(muzzle - sockets[f"muzzle_{gun}"]["offset"])
            if gap > MUZZLE_SLACK:
                faults.append(f"muzzle_{gun} on the {where} figure is {gap * 100:.0f} cm from the held gun's muzzle {muzzle.round(3).tolist()}")
    return faults


def check_hits():
    """A melee hit must be felt: the view jolts, the enemy flashes only for a blink, and something flies off it."""
    cues = {cue["timed_action"].split(":")[-1]: cue for cue in load(MODULE / "cues.json") if cue.get("type") == "fx_cue"}
    faults = []
    for action in MELEE:
        cue = cues.get(action)
        if not cue:
            faults.append(f"{action}: has no fx_cue, so a hit shows nothing")
            continue
        hit, wall = cue.get("hit", {}), cue.get("world_hit", {})
        if "fx" not in hit:
            faults.append(f"{action}: a hit has no fx")
        for part in ("camera_kick", "shake"):
            if hit.get(part, 0) < HIT_KICK:
                faults.append(f"{action}: a hit's {part} is {hit.get(part, 0)}, too small to see: at least {HIT_KICK}")
        if hit.get("hit_flash_ms", 85) > HIT_FLASH:  # 85 is what the game uses when a cue doesn't say.
            faults.append(f"{action}: the enemy is white for {hit.get('hit_flash_ms', 85)} ms, which hides its flinch: at most {HIT_FLASH}")
        if wall.get("shake", 0) < WALL_SHAKE:
            faults.append(f"{action}: hitting a wall shakes the view {wall.get('shake', 0)}: at least {WALL_SHAKE}")
    return faults


def main():
    with ProcessPoolExecutor(4) as pool:
        found = dict(zip(BOTS, pool.map(check_bot, BOTS)))
    found["hits"] = check_hits()
    for bot, faults in found.items():
        print(f"{bot}: " + ("ok" if not faults else f"{len(faults)} faults"))
        for fault in faults:
            print(f"  {fault}")
    sys.exit(any(found.values()))


if __name__ == "__main__":
    main()
