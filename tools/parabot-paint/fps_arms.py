#!/usr/bin/env python3
"""
Write each bot's first-person arms: its forearms, hands and kicking leg on the whole skeleton,
with only its FPS clips.

The game draws this model instead of the whole bot in first person (figure.headless_model in assets.json). With no
chest or shoulders to get in the way, the figure's fps_offset can bring the arms far enough forward to reach a long
gun's fore-end. The game sizes a figure by its mesh's height and stands it on the mesh's lowest corner, so every arms
model carries two specks behind the camera that make it exactly HEIGHT tall from the floor: with "height": 2.0 in
assets.json it's drawn at the size it was baked at. rebake_fps_clip.py runs this after every bake; run it by hand after repainting or re-exporting a bot.

Usage:
  python3 tools/parabot-paint/fps_arms.py [--bots-dir DIR]
"""
import argparse
import copy
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bot_pose import DTYPE, WIDTH  # noqa: E402
from merge_clip_pack import extract_accessor_bytes, read_glb, write_glb  # noqa: E402

FOREARMS = {"mixamorig:LeftForeArm": "mixamorig:LeftHand", "mixamorig:RightForeArm": "mixamorig:RightHand"}
# Forearms are drawn this much longer, backwards from the wrist, so they leave the view instead of ending in it.
FOREARM_STRETCH = 3.2
# ... and this much slimmer: at full width a forearm beside the eye is a wide tube that hides its own hand.
FOREARM_WIDTH = 0.68
# Hands are drawn this much larger, about the middle of the grip, so they show round a fore-end and at a fist's distance.
HAND_SIZE = {"mixamorig:LeftHand": 1.4, "mixamorig:RightHand": 1.15}
GRIP = (0, 0.06, 0.02)
# The kicking leg is drawn this much thicker: at a leg's length from the eye a boot in proportion looks like a stick.
KICKING_LEG = {"mixamorig:RightUpLeg": 1.3, "mixamorig:RightLeg": 1.7, "mixamorig:RightFoot": 1.9, "mixamorig:RightToeBase": 1.9}

HEIGHT = 2.0
FEET = ("mixamorig:RightFoot", "mixamorig:RightToeBase")


def arms_path(bot_glb):
    return bot_glb.parent / "fps" / f"{bot_glb.stem}_arms.glb"


def write_arms(bot_glb, out_glb=None):
    g, blob = read_glb(bot_glb)
    out = copy.deepcopy(g)
    out["accessors"], out["bufferViews"], data = [], [], bytearray()
    joints = [g["nodes"][i]["name"] for i in g["skins"][0]["joints"]]
    by_name = {n.get("name"): n for n in g["nodes"]}

    def view(raw, **more):
        data.extend(b"\0" * (-len(data) % 4))
        out["bufferViews"].append({"buffer": 0, "byteOffset": len(data), "byteLength": len(raw), **more})
        data.extend(raw)
        return len(out["bufferViews"]) - 1

    def keep(index, rows=None, change=None):
        acc, raw = extract_accessor_bytes(g, blob, index)
        acc = {**acc}
        if rows is not None:
            values = np.frombuffer(raw, DTYPE[acc["componentType"]]).reshape(acc["count"], WIDTH[acc["type"]])[rows]
            values = values if change is None else change(values)
            raw, acc["count"] = values.tobytes(), len(values)
            if "min" in acc:
                acc["min"], acc["max"] = values.min(0).tolist(), values.max(0).tolist()
        out["accessors"].append({**acc, "bufferView": view(raw)})
        return len(out["accessors"]) - 1

    def read(index):
        acc, raw = extract_accessor_bytes(g, blob, index)
        return np.frombuffer(raw, DTYPE[acc["componentType"]]).reshape(acc["count"], WIDTH[acc["type"]])

    to_joint = read(g["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)

    def reshape(owner):
        """Move the forearms', hands' and leg's corners, each in its own joint's space, where +Y runs along the bone."""
        def longer(forearm):
            wrist = by_name[FOREARMS[forearm]]["translation"][1]
            return lambda p: np.stack([p[:, 0] * FOREARM_WIDTH, wrist - (wrist - p[:, 1]) * FOREARM_STRETCH, p[:, 2] * FOREARM_WIDTH], 1)

        def thicker(part):
            return lambda p: p * [KICKING_LEG[part], 1, KICKING_LEG[part]]

        def bigger(hand):
            return lambda p: (p - GRIP) * HAND_SIZE[hand] + GRIP

        moves = {**{f: longer(f) for f in FOREARMS}, **{h: bigger(h) for h in HAND_SIZE}, **{p: thicker(p) for p in KICKING_LEG if p in joints}}

        def change(values):
            values = values.copy()
            for name, move in moves.items():
                j = joints.index(name)
                rows = owner == j
                back = np.linalg.inv(to_joint[j])
                if not rows.any():
                    continue
                values[rows] = move(values[rows] @ to_joint[j, :3, :3].T + to_joint[j, :3, 3]) @ back[:3, :3].T + back[:3, 3]
            foot = np.isin(owner, [joints.index(n) for n in FEET if n in joints])
            if foot.any():
                values[foot, 1] -= min(0, values[foot, 1].min())  # the thicker sole still stands on the floor
            return values
        return change

    def specks():
        """Two 1 mm triangles, on the floor and at HEIGHT, half a metre behind the body and tied to its hips."""
        corner = np.array([[0, 0, 0], [.001, 0, 0], [0, .001, 0]])
        points = np.concatenate([corner + [0, 0, -.5], [0, HEIGHT, -.5] - corner]).astype("<f4")

        def add(values, kind, component):
            raw = np.asarray(values)
            out["accessors"].append({"bufferView": view(raw.tobytes()), "componentType": component, "count": len(raw), "type": kind,
                                     **({"min": raw.min(0).tolist(), "max": raw.max(0).tolist()} if raw is points else {})})
            return len(out["accessors"]) - 1

        return {"attributes": {
            "POSITION": add(points, "VEC3", 5126),
            "NORMAL": add(np.tile(np.array([0, 0, 1], "<f4"), (6, 1)), "VEC3", 5126),
            "TEXCOORD_0": add(np.zeros((6, 2), "<f4"), "VEC2", 5126),
            "JOINTS_0": add(np.tile(np.array([joints.index("mixamorig:Hips"), 0, 0, 0], "<u2"), (6, 1)), "VEC4", 5123),
            "WEIGHTS_0": add(np.tile(np.array([1, 0, 0, 0], "<f4"), (6, 1)), "VEC4", 5126),
        }}

    kept = {}
    for m, mesh in enumerate(g["meshes"]):
        prims = []
        for prim in mesh["primitives"]:
            owner = read(prim["attributes"]["JOINTS_0"])
            owner = owner[np.arange(len(owner)), read(prim["attributes"]["WEIGHTS_0"]).argmax(1)]
            arm = np.isin(owner, [i for i, n in enumerate(joints) if n in {*FOREARMS, *FOREARMS.values(), *KICKING_LEG}])
            corners = read(prim["indices"])[:, 0].reshape(-1, 3) if "indices" in prim else np.arange(len(owner)).reshape(-1, 3)
            corners = corners[arm[corners].all(1)]
            if len(corners):
                rows, order = np.unique(corners, return_inverse=True)
                new = {**prim, "attributes": {
                    k: keep(i, rows, reshape(owner[rows]) if k == "POSITION" else None) for k, i in prim["attributes"].items()}}
                out["accessors"].append({"bufferView": view(order.astype("<u4").tobytes()), "componentType": 5125,
                                         "count": int(order.size), "type": "SCALAR"})
                prims.append({**new, "indices": len(out["accessors"]) - 1})
        if prims:
            if not kept:
                prims.append({**{k: v for k, v in prims[0].items() if k == "material"}, **specks()})
            kept[m] = len(kept)
            out["meshes"][m]["primitives"] = prims
    out["meshes"] = [mesh for m, mesh in enumerate(out["meshes"]) if m in kept]
    for node in out["nodes"]:
        if "mesh" in node:
            if node["mesh"] in kept:
                node["mesh"] = kept[node["mesh"]]
            else:
                del node["mesh"]
                node.pop("skin", None)
    for skin in out["skins"]:
        skin["inverseBindMatrices"] = keep(skin["inverseBindMatrices"])
    for image in out.get("images", []):
        src = g["bufferViews"][image["bufferView"]]
        start = src.get("byteOffset", 0)
        image["bufferView"] = view(blob[start:start + src["byteLength"]])
    out["animations"] = [a for a in out["animations"] if a["name"].startswith("FPS_")]
    for a in out["animations"]:
        for s in a["samplers"]:
            s["input"], s["output"] = keep(s["input"]), keep(s["output"])
    data.extend(b"\0" * (-len(data) % 4))
    out["buffers"][0]["byteLength"] = len(data)
    out_glb = out_glb or arms_path(bot_glb)
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    write_glb(str(out_glb), out, bytes(data))
    return out_glb


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bots-dir", type=Path, default=Path(__file__).resolve().parents[2] / "modules/tales-rust/meshes/bots")
    for bot in sorted(ap.parse_args().bots_dir.glob("bot_*.glb")):
        out = write_arms(bot)
        print(f"{out}: {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
