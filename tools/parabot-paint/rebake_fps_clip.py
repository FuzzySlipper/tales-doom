#!/usr/bin/env python3
"""
Rebake first-person clips for every squad bot and swap them into the shipped bot GLBs.

Each clip is baked on each bot's own skeleton, with the camera offset and hand socket its figure uses in
modules/tales-rust/assets.json and the weapon's hold and size from attachments.json, so a clip is always solved for
what the game draws. Meshes, masks and all other clips keep their exact data. Several clips serve more than one
weapon; CLIP_WEAPONS names the one each is solved for.

Usage:
  python3 tools/parabot-paint/rebake_fps_clip.py all
  python3 tools/parabot-paint/rebake_fps_clip.py fps_melee_slash fps_throw --out-dir /tmp/try   # leaves the bots alone
"""
import argparse
import copy
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from merge_clip_pack import extract_accessor_bytes, read_glb, write_glb  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "modules" / "tales-rust"
FPS_DIR = MODULE / "source" / "motion" / "fps"
STUDIO = ROOT.parent / "asset-studio" / "bin" / "studio"
BOTS = ["bot_vance_pointman", "bot_kowalski_heavy", "bot_chen_medic", "bot_reyes_tech"]
CLIP_WEAPONS = {
    "fps_idle": "weapon_shotgun", "fps_walk": "weapon_shotgun", "fps_kick": "weapon_shotgun",
    "fps_shotgun_fire": "weapon_shotgun", "fps_rifle_fire": "weapon_carbine", "fps_pistol_fire": "weapon_pistol",
    "fps_melee_slash": "weapon_crowbar", "fps_throw": "weapon_bayonet",
}
WORKERS = 4


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]


def quat_of(rotation):
    """A socket's or attachment's [pitch, yaw, roll] in degrees, as the game turns it (yaw, then pitch, then roll)."""
    p, y, r = (math.radians(a) / 2 for a in rotation)
    turn = quat_mul([0, math.sin(y), 0, math.cos(y)], [math.sin(p), 0, 0, math.cos(p)])
    return quat_mul(turn, [0, 0, math.sin(r), math.cos(r)])


def rotate(q, v):
    return quat_mul(quat_mul(q, [*v, 0]), [-q[0], -q[1], -q[2], q[3]])[:3]


def held_rig(weapon, figure):
    """The weapon's rig with the socket this bot holds it by: hand socket, then the attachment's offset, turn and size."""
    rig = json.loads((MODULE / "source" / "motion" / "rigs" / f"{weapon}.weapon-rig.json").read_text())
    att = next(a for a in json.loads((MODULE / "attachments.json").read_text()) if a["id"] == f"{weapon}_att")
    hand = figure["sockets"][att["socket"]]
    hand_turn = quat_of(hand["rotation"])
    rig["socket"] = {
        **rig["socket"],
        "position": [a + b for a, b in zip(hand["offset"], rotate(hand_turn, att["offset"]))],
        "quaternion": quat_mul(hand_turn, quat_of(att["rotation"])),
        "scale": att["scale"],
    }
    return rig


def figure_for(assets, bot):
    for entry in assets:
        if bot in json.dumps(entry) and "fps_offset" in entry.get("figure", {}):
            return entry["figure"]
    raise SystemExit(f"assets.json has no FPS figure for {bot}")


def write_rig_sockets(figure):
    """Keep the rig files' sockets at the hold the game uses, for Asset Studio's previews and hub plugin."""
    for path in sorted((MODULE / "source" / "motion" / "rigs").glob("weapon_*.weapon-rig.json")):
        rig = held_rig(path.name.removesuffix(".weapon-rig.json"), figure)
        rig["socket"]["position"] = [round(v, 5) for v in rig["socket"]["position"]]
        rig["socket"]["quaternion"] = [round(v, 5) for v in rig["socket"]["quaternion"]]
        path.write_text(json.dumps(rig, indent=2) + "\n")


def context_for(tag, bot_glb, weapon, figure, work):
    """An FPS context that shows this bot holding this weapon as the game does."""
    ctx = json.loads((FPS_DIR / "fps-context.json").read_text())
    ctx["camera"]["fpsOffset"] = figure["fps_offset"]
    for key in ("roster", "socket"):
        ctx.pop(key, None)
    rig_path = work / f"{tag}.weapon-rig.json"
    rig_path.write_text(json.dumps(held_rig(weapon, figure)))
    ctx.update(characterGlb=str(Path(bot_glb).resolve()), weaponRig=str(rig_path),
               weaponGlb=str(MODULE / "meshes" / "weapons" / f"{weapon}.glb"))
    ctx_path = work / f"{tag}-context.json"
    ctx_path.write_text(json.dumps(ctx))
    return ctx_path, ctx


def bake(spec, bot, bot_glb, weapon, figure, out, work):
    ctx_path, ctx = context_for(out.stem, bot_glb, weapon, figure, work)
    res = subprocess.run(
        [str(STUDIO), "motion", "bake", str(spec), "--rig", "mixamo-22", "--fps-context", str(ctx_path),
         "--reference-rig", ctx["characterGlb"], "--prop", ctx["weaponGlb"], "--weapon-rig", ctx["weaponRig"],
         "--no-diagnostics", "--out", str(out), "--json"],
        capture_output=True, text=True)
    if res.returncode:
        raise SystemExit(f"bake failed for {bot} {spec.stem}: {(res.stderr or res.stdout)[:800]}")
    return json.loads(res.stdout)


def replace_clip(bot_glb, pack_glb, out_glb):
    g, blob = read_glb(bot_glb)
    pack, pack_blob = read_glb(pack_glb)
    new = pack["animations"][0]
    names = [a["name"] for a in g["animations"]]
    at = names.index(new["name"])

    # Clips sit in order at the end of the file: cut at this clip, then write it and the later ones back.
    used = lambda a: [s[k] for s in a["samplers"] for k in ("input", "output")]
    first_acc = min(used(g["animations"][at]))
    first_bv = min(a["bufferView"] for a in g["accessors"][first_acc:])
    cut = g["bufferViews"][first_bv]["byteOffset"]
    earlier = [i for a in g["animations"][:at] for i in used(a)]
    if (max(earlier, default=-1) >= first_acc
            or any(v.get("byteOffset", 0) + v["byteLength"] > cut for v in g["bufferViews"][:first_bv])
            or any(i.get("bufferView", -1) >= first_bv for i in g.get("images", []))):
        raise SystemExit(f"{bot_glb.name}: clip data is not at the end of the file")
    out = copy.deepcopy(g)
    out["accessors"] = out["accessors"][:first_acc]
    out["bufferViews"] = out["bufferViews"][:first_bv]
    out["animations"] = out["animations"][:at]
    data = bytearray(blob[:cut])
    node_by_name = {n.get("name"): i for i, n in enumerate(g["nodes"])}

    def add(src, src_blob, idx):
        acc, raw = extract_accessor_bytes(src, src_blob, idx)
        while len(data) % 4:
            data.append(0)
        out["bufferViews"].append({"buffer": 0, "byteOffset": len(data), "byteLength": len(raw)})
        data.extend(raw)
        out["accessors"].append({**acc, "bufferView": len(out["bufferViews"]) - 1})
        return len(out["accessors"]) - 1

    for i, old in enumerate(g["animations"][at:]):
        anim, src, src_blob = (new, pack, pack_blob) if i == 0 else (old, g, blob)
        samplers, channels = [], []
        for ch in anim["channels"]:
            node, path = ch["target"]["node"], ch["target"]["path"]
            if i == 0:
                node = node_by_name.get(pack["nodes"][node].get("name"))
                if node is None or path == "scale":
                    continue
            s = anim["samplers"][ch["sampler"]]
            channels.append({"sampler": len(samplers), "target": {"node": node, "path": path}})
            samplers.append({**s, "input": add(src, src_blob, s["input"]), "output": add(src, src_blob, s["output"])})
        out["animations"].append({**old, "samplers": samplers, "channels": channels})
    out["buffers"][0]["byteLength"] = len(data) + (-len(data)) % 4
    tmp = out_glb.with_suffix(".tmp.glb")
    write_glb(str(tmp), out, bytes(data))
    os.replace(tmp, out_glb)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="+", choices=["all", *CLIP_WEAPONS], metavar="clip",
                    help="spec stems in source/motion/fps, or all: " + ", ".join(CLIP_WEAPONS))
    ap.add_argument("--bots-dir", type=Path, default=MODULE / "meshes" / "bots", help="bots to read")
    ap.add_argument("--out-dir", type=Path, help="write the bots here instead of over the ones read")
    ap.add_argument("--bots", nargs="+", default=BOTS, choices=BOTS, metavar="bot", help="only these bots")
    ap.add_argument("--specs-dir", type=Path, default=FPS_DIR, help="specs to bake, for trying a change")
    args = ap.parse_args()
    clips = list(CLIP_WEAPONS) if "all" in args.clips else args.clips
    out_dir = args.out_dir or args.bots_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    assets = json.loads((MODULE / "assets.json").read_text())
    with tempfile.TemporaryDirectory() as td, ThreadPoolExecutor(WORKERS) as pool:
        work = Path(td)

        def one(job):
            bot, clip = job
            out = work / f"{bot}-{clip}.glb"
            return bake(args.specs_dir / f"{clip}.motion.json", bot, args.bots_dir / f"{bot}.glb", CLIP_WEAPONS[clip],
                        figure_for(assets, bot), out, work)

        jobs = [(bot, clip) for bot in args.bots for clip in clips]
        for (bot, clip), report in zip(jobs, pool.map(one, jobs)):
            source = (out_dir if clip != clips[0] else args.bots_dir) / f"{bot}.glb"
            replace_clip(source, work / f"{bot}-{clip}.glb", out_dir / f"{bot}.glb")
            ik = report.get("report", report).get("weaponIk", {})
            print(f"{bot}: {clip} replaced, worst reach miss {ik.get('maxPosErrorMm')} mm")
    if args.out_dir is None:
        write_rig_sockets(figure_for(assets, BOTS[0]))


if __name__ == "__main__":
    main()
