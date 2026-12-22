#!/usr/bin/env python3
"""
Write each bot's first-person arms: its arms, hands and kicking leg on the whole skeleton,
with only its FPS clips. Arms keep their real length and width: a hold the arm can't reach is a hold to bring closer.

The game draws this model instead of the whole bot in first person (figure.headless_model in assets.json). With no
chest or shoulders to get in the way, the figure's fps_offset can bring the arms far enough forward to reach a long
gun's fore-end. The game sizes a figure by its mesh's height and stands it on the mesh's lowest corner, so every arms
model carries two specks behind the camera that make it exactly HEIGHT tall from the floor: with "height": 2.0 in
assets.json it's drawn at the size it was baked at.

The kicking leg's shin and foot are not the bot's: they are the squad boot (build_squad_boot.py), with its plates in the
bot's colour. The left hand also holds a frag grenade (build_frag_grenade.py), on a joint of its own that is shrunk to nothing except in
a throw, from when the hand has left the gun until it lets go.
 rebake_fps_clip.py runs this after every bake; run it by hand after repainting or re-exporting a bot.

Usage:
  python3 tools/parabot-paint/fps_arms.py [--bots-dir DIR]
"""
import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_squad_boot import ANKLE, KNEE  # noqa: E402
from bot_pose import DTYPE, WIDTH, at, place  # noqa: E402
from merge_clip_pack import extract_accessor_bytes, read_glb, write_glb  # noqa: E402

ARMS = [f"mixamorig:{side}{part}" for side in ("Left", "Right") for part in ("Arm", "ForeArm", "Hand")]
# Arms are drawn this much slimmer, never longer: a bot's gauntlet is wider than its hand and would hide it.
ARM_WIDTH = 0.8
# Shoulder pads are left out, or they'd fill the lower left of the view: pieces at the shoulder end of an upper arm that
# reach further from the bone than this, in upper arm lengths.
PAD_REACH = 0.42
# Hands are drawn this much larger, about the middle of the grip, to match the oversized weapons.
HAND_SIZE = {"mixamorig:LeftHand": 1.3, "mixamorig:RightHand": 1.15}
GRIP = (0, 0.06, 0.02)
# The kicking leg: the bot's own thigh, drawn this much thicker, and the squad boot from the knee down.
THIGH = {"mixamorig:RightUpLeg": 1.0}
BOOT_JOINTS = {"boot_shin": "mixamorig:RightLeg", "boot_foot": "mixamorig:RightFoot"}
# The kicking leg hangs from here, not from the bot's hip: right, up and ahead of the eye, in lengths of its own leg, so it
# looks the same on every bot. From the real hip the knee stays below the view and only a stub shows; a kick needs the whole
# leg, knee to toe, reaching away from the player.
KICK_HIP = (.20, -.505, -.02)
FOOT_SIZE = 1.55  # Larger than life, like the guns: grown from the floor up, so the sole still stands on it.
PLATES = {  # The boot's plates on each bot, sRGB.
    "bot_vance_pointman": (118, 128, 82), "bot_kowalski_heavy": (150, 92, 58),
    "bot_chen_medic": (62, 96, 178), "bot_reyes_tech": (172, 86, 66),
}

MODULE = Path(__file__).resolve().parents[2] / "modules/tales-rust"
BOOT = MODULE / "meshes/bots/fps/squad_boot.glb"
FRAG = MODULE / "meshes/weapons/weapon_frag.glb"
FRAG_HOLD = {"move": (0, .085, .045), "quat": (0, 0, .7071, .7071)}  # In the left hand's space: across the palm.
FRAG_SIZE = 1.5  # Larger than life, like the guns.
FRAG_SHOWS = .05  # Seconds into a throw. The hand is moving fast and low.
GONE = .001  # A joint's scale when what it carries is out of sight. Nothing divides by zero.
HEIGHT = 2.0


def figure_for(assets, bot):
    for entry in assets:
        if bot in json.dumps(entry) and "fps_offset" in entry.get("figure", {}):
            return entry["figure"]
    raise SystemExit(f"assets.json has no FPS figure for {bot}")


def arms_path(bot_glb):
    return bot_glb.parent / "fps" / f"{bot_glb.stem}_arms.glb"


def pieces(points, corners):
    """Which connected piece each triangle is in. Corners at one spot are joined, whatever their normals."""
    _, spot = np.unique(points.round(4), axis=0, return_inverse=True)
    spots = spot.reshape(-1)[corners]
    piece = np.arange(spots.max() + 1)
    while True:
        lowest = piece.copy()
        np.minimum.at(lowest, spots, piece[spots].min(1, keepdims=True).repeat(3, 1))
        if (lowest == piece).all():
            return piece[spots[:, 0]]
        piece = lowest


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
        """Move the forearms', hands' and thigh's corners, each in its own joint's space, where +Y runs along the bone."""
        def wider(by):
            return lambda p: p * [by, 1, by]

        def bigger(hand):
            return lambda p: (p - GRIP) * HAND_SIZE[hand] + GRIP

        moves = {**{a: wider(ARM_WIDTH) for a in ARMS if a not in HAND_SIZE}, **{h: bigger(h) for h in HAND_SIZE},
                 **{p: wider(by) for p, by in THIGH.items() if p in joints}}

        def change(values):
            values = values.copy()
            for name, move in moves.items():
                j = joints.index(name)
                rows = owner == j
                back = np.linalg.inv(to_joint[j])
                if not rows.any():
                    continue
                values[rows] = move(values[rows] @ to_joint[j, :3, :3].T + to_joint[j, :3, 3]) @ back[:3, :3].T + back[:3, 3]
            return values
        return change

    def without_pads(points, owner, corners):
        keep_row = np.ones(len(corners), bool)
        for side in ("Left", "Right"):
            j = joints.index(f"mixamorig:{side}Arm")
            rows = np.flatnonzero((owner[corners] == j).all(1))
            if not len(rows):
                continue
            length = by_name[f"mixamorig:{side}ForeArm"]["translation"][1]
            p = points @ to_joint[j, :3, :3].T + to_joint[j, :3, 3]
            piece = pieces(points, corners[rows])
            for k in np.unique(piece):
                own = p[corners[rows[piece == k]].ravel()]
                low, high = own.min(0), own.max(0)
                if low[1] + high[1] < 1.2 * length and np.abs([low, high])[:, [0, 2]].max() > PAD_REACH * length:
                    keep_row[rows[piece == k]] = False
        return corners[keep_row]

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

    def add(rows, kind, component=5126, **more):
        out["accessors"].append({"bufferView": view(rows.tobytes()), "componentType": component, "count": len(rows), "type": kind, **more})
        return len(out["accessors"]) - 1

    def attach(path, pose_of, joint_of, tints=None):
        """Add an unrigged model, each of its meshes posed among the body at rest and fixed to one joint. tints: linear, by material."""
        model, model_blob = read_glb(path)

        def rows_of(index):
            acc, raw = extract_accessor_bytes(model, model_blob, index)
            return np.frombuffer(raw, DTYPE[acc["componentType"]]).reshape(acc["count"], WIDTH[acc["type"]])

        first = {k: len(out.setdefault(k, [])) for k in ("samplers", "images", "textures", "materials")}
        out["samplers"] += model["samplers"]
        for image in model["images"]:
            src = model["bufferViews"][image["bufferView"]]
            start = src["byteOffset"]
            out["images"].append({**image, "bufferView": view(model_blob[start:start + src["byteLength"]])})
        out["textures"] += [{"sampler": x["sampler"] + first["samplers"], "source": x["source"] + first["images"]} for x in model["textures"]]
        for material in copy.deepcopy(model["materials"]):
            for use in (material["pbrMetallicRoughness"].get("baseColorTexture"), material.get("emissiveTexture")):
                if use:
                    use["index"] += first["textures"]
            if material["name"] in (tints or {}):
                material["pbrMetallicRoughness"]["baseColorFactor"] = [*tints[material["name"]], 1.0]
            out["materials"].append(material)
        for mesh in model["meshes"]:
            pose = pose_of[mesh["name"]]
            turn = pose[:3, :3] / np.linalg.norm(pose[:3, :3], axis=0)
            prims = []
            for prim in mesh["primitives"]:
                points = at(pose, rows_of(prim["attributes"]["POSITION"])).astype("<f4")
                count = len(points)
                prims.append({"material": prim["material"] + first["materials"], "attributes": {
                    "POSITION": add(points, "VEC3", min=points.min(0).tolist(), max=points.max(0).tolist()),
                    "NORMAL": add((rows_of(prim["attributes"]["NORMAL"]) @ turn.T).astype("<f4"), "VEC3"),
                    "TEXCOORD_0": add(rows_of(prim["attributes"]["TEXCOORD_0"]), "VEC2"),
                    "JOINTS_0": add(np.tile(np.array([joint_of[mesh["name"]], 0, 0, 0], "<u2"), (count, 1)), "VEC4", 5123),
                    "WEIGHTS_0": add(np.tile(np.array([1, 0, 0, 0], "<f4"), (count, 1)), "VEC4"),
                }})
            out["meshes"].append({"name": mesh["name"], "primitives": prims})
            out["nodes"].append({"name": f"{mesh['name']}_mesh", "mesh": len(out["meshes"]) - 1, "skin": 0})
            out["scenes"][out.get("scene", 0)]["nodes"].append(len(out["nodes"]) - 1)

    def raise_leg():
        """Hang the kicking leg from KICK_HIP. The body has no hips here for it to come away from."""
        figure = figure_for(json.loads((MODULE / "assets.json").read_text()), bot_glb.stem)
        camera = json.loads((MODULE / "source/motion/fps/fps-context.json").read_text())["camera"]
        eye = np.array(camera["eyeAnchorM"]) - figure["fps_offset"]
        rest = {j: np.linalg.inv(to_joint[joints.index(f"mixamorig:{j}")])[:3, 3] for j in ("RightUpLeg", "RightLeg", "RightFoot")}
        leg = np.linalg.norm(rest["RightUpLeg"] - rest["RightLeg"]) + np.linalg.norm(rest["RightLeg"] - rest["RightFoot"])
        hip = eye + np.array(KICK_HIP) * [-leg, leg, leg]
        node = next(n for n in out["nodes"] if n.get("name") == "mixamorig:RightUpLeg")
        node["translation"] = at(to_joint[joints.index("mixamorig:Hips")], hip).tolist()

    def boot():
        """The squad boot, sized to this bot's shin and standing where its right leg does."""
        ankle, knee = (np.linalg.inv(to_joint[joints.index(BOOT_JOINTS[m])])[:3, 3] for m in ("boot_foot", "boot_shin"))
        size = (knee[1] - ankle[1]) / (KNEE - ANKLE)
        linear = [(c / 255 / 12.92 if c < 11 else ((c / 255 + .055) / 1.055) ** 2.4) for c in PLATES[bot_glb.stem]]
        floor = (ankle[0], ankle[1] - ANKLE * size, ankle[2])
        attach(BOOT, {"boot_foot": place(floor, size=[size * FOOT_SIZE] * 3), "boot_shin": place(floor, size=[size] * 3)},
               {mesh: joints.index(joint) for mesh, joint in BOOT_JOINTS.items()}, {"squad_boot_plate": linear})

    def frag():
        """The grenade, on a joint in the left hand, and the joint's scale through each throw."""
        hand = "mixamorig:LeftHand"
        joint = len(out["nodes"])
        out["nodes"].append({"name": "frag_grenade", "translation": list(FRAG_HOLD["move"]), "rotation": list(FRAG_HOLD["quat"]),
                             "scale": [GONE] * 3})
        by_name_out = {n.get("name"): n for n in out["nodes"]}
        by_name_out[hand].setdefault("children", []).append(joint)
        out["skins"][0]["joints"].append(joint)
        rest = np.linalg.inv(to_joint[joints.index(hand)]) @ place(FRAG_HOLD["move"], FRAG_HOLD["quat"])
        attach(FRAG, {"weapon_frag": rest @ place(size=[FRAG_SIZE] * 3)}, {"weapon_frag": len(joints)})
        # The joint's own inverse bind matrix, after the skeleton's.
        poses = np.concatenate([to_joint, np.linalg.inv(rest)[None]]).transpose(0, 2, 1).reshape(-1, 16).astype("<f4")
        out["skins"][0]["inverseBindMatrices"] = add(poses, "MAT4")

        spec = json.loads((MODULE / "source/motion/fps/fps_throw.motion.json").read_text())
        gone, held, go = [GONE] * 3, [1.0] * 3, spec["marks"]["strike"]
        times = np.array([[0], [FRAG_SHOWS], [FRAG_SHOWS + .01], [go - .01], [go], [spec["duration"]]], "<f4")
        scales = np.array([gone, gone, held, held, gone, gone], "<f4")
        for a in out["animations"]:
            if a["name"].startswith("FPS_Throw"):
                a["samplers"].append({"input": add(times, "SCALAR", min=[0.0], max=[float(times[-1, 0])]),
                                      "output": add(scales, "VEC3"), "interpolation": "LINEAR"})
                a["channels"].append({"sampler": len(a["samplers"]) - 1, "target": {"node": joint, "path": "scale"}})

    kept = {}
    for m, mesh in enumerate(g["meshes"]):
        prims = []
        for prim in mesh["primitives"]:
            owner = read(prim["attributes"]["JOINTS_0"])
            owner = owner[np.arange(len(owner)), read(prim["attributes"]["WEIGHTS_0"]).argmax(1)]
            arm = np.isin(owner, [i for i, n in enumerate(joints) if n in {*ARMS, *THIGH}])
            corners = read(prim["indices"])[:, 0].reshape(-1, 3) if "indices" in prim else np.arange(len(owner)).reshape(-1, 3)
            corners = without_pads(read(prim["attributes"]["POSITION"]), owner, corners[arm[corners].all(1)])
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
    for image in out.get("images", []):
        src = g["bufferViews"][image["bufferView"]]
        start = src.get("byteOffset", 0)
        image["bufferView"] = view(blob[start:start + src["byteLength"]])
    out["animations"] = [a for a in out["animations"] if a["name"].startswith("FPS_")]
    for a in out["animations"]:
        for s in a["samplers"]:
            s["input"], s["output"] = keep(s["input"]), keep(s["output"])
    for skin in out["skins"]:
        skin["inverseBindMatrices"] = keep(skin["inverseBindMatrices"])
    raise_leg()
    boot()
    frag()
    data.extend(b"\0" * (-len(data) % 4))
    out["buffers"][0]["byteLength"] = len(data)
    out_glb = out_glb or arms_path(bot_glb)
    out_glb.parent.mkdir(parents=True, exist_ok=True)
    write_glb(str(out_glb), out, bytes(data))
    return out_glb


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bots-dir", type=Path, default=MODULE / "meshes/bots")
    for bot in sorted(ap.parse_args().bots_dir.glob("bot_*.glb")):
        out = write_arms(bot)
        print(f"{out}: {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
