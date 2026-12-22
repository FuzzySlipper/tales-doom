#!/usr/bin/env python3
"""
Rebake one FPS clip for every squad bot and swap it into the shipped bot GLBs.

Each bot is baked on its own skeleton, with the camera offset and hand socket its figure uses in
modules/tales-rust/assets.json. Meshes, masks and all other clips keep their exact data.
Only for clips without an off-hand lock (melee slash, throw).

Usage:
  python3 tools/parabot-paint/rebake_fps_clip.py fps_melee_slash --weapon weapon_crowbar
"""
import argparse
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from merge_clip_pack import extract_accessor_bytes, read_glb, write_glb  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "modules" / "tales-rust"
FPS_DIR = MODULE / "source" / "motion" / "fps"
STUDIO = ROOT.parent / "asset-studio" / "bin" / "studio"
BOTS = ["bot_vance_pointman", "bot_kowalski_heavy", "bot_chen_medic", "bot_reyes_tech"]


def figure_for(assets, bot):
    for entry in assets:
        if bot in json.dumps(entry) and "fps_offset" in entry.get("figure", {}):
            return entry["figure"]
    raise SystemExit(f"assets.json has no FPS figure for {bot}")


def bake(spec, bot, weapon, figure, out, work):
    ctx = json.loads((FPS_DIR / "fps-context.json").read_text())
    hand = figure["sockets"]["hand_r"]
    ctx["camera"]["fpsOffset"] = figure["fps_offset"]
    ctx["socket"].update(offset=hand["offset"], rotation=hand["rotation"])
    ctx.pop("roster", None)
    bot_glb = MODULE / "meshes" / "bots" / f"{bot}.glb"
    ctx["characterGlb"] = str(bot_glb)
    ctx["weaponGlb"] = str(MODULE / "meshes" / "weapons" / f"{weapon}.glb")
    ctx["weaponRig"] = str(MODULE / "source" / "motion" / "rigs" / f"{weapon}.weapon-rig.json")
    ctx_path = work / f"{bot}-context.json"
    ctx_path.write_text(json.dumps(ctx))
    res = subprocess.run(
        [str(STUDIO), "motion", "bake", str(spec), "--rig", "mixamo-22", "--fps-context", str(ctx_path),
         "--reference-rig", str(bot_glb), "--prop", ctx["weaponGlb"], "--weapon-rig", ctx["weaponRig"],
         "--no-diagnostics", "--out", str(out), "--json"],
        capture_output=True, text=True)
    if res.returncode:
        raise SystemExit(f"bake failed for {bot}: {(res.stderr or res.stdout)[:800]}")
    return json.loads(res.stdout)


def replace_clip(bot_glb, pack_glb):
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
    tmp = bot_glb.with_suffix(".tmp.glb")
    write_glb(str(tmp), out, bytes(data))
    os.replace(tmp, bot_glb)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip", help="spec stem in source/motion/fps, e.g. fps_melee_slash")
    ap.add_argument("--weapon", required=True, help="weapon mesh/rig stem, e.g. weapon_crowbar")
    args = ap.parse_args()
    spec = FPS_DIR / f"{args.clip}.motion.json"
    if '"lockOffHand": true' in spec.read_text():
        raise SystemExit(f"{args.clip} locks the off hand; it needs the two-hand polish pass as well")
    assets = json.loads((MODULE / "assets.json").read_text())
    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        baked = {b: (work / f"{b}.glb", figure_for(assets, b)) for b in BOTS}
        reports = {b: bake(spec, b, args.weapon, fig, out, work) for b, (out, fig) in baked.items()}
        for bot, (out, _) in baked.items():
            replace_clip(MODULE / "meshes" / "bots" / f"{bot}.glb", out)
            ik = reports[bot].get("report", reports[bot]).get("weaponIk", {})
            print(f"{bot}: {args.clip} replaced, worst reach miss {ik.get('maxPosErrorMm')} mm")


if __name__ == "__main__":
    main()
