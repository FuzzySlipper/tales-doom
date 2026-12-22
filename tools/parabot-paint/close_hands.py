#!/usr/bin/env python3
"""
Close the squad bots' hands around a handle.

The generated bot hands are open: their fingers are rigid pieces of the hand part with no finger bones, so a held
item floats in front of a flat palm. This bends the finger and thumb pieces at their knuckles, in the mesh. Only
the positions and normals of those pieces change; skeleton, clips, textures and masks keep their exact bytes.

Run it on a freshly exported and painted bot; a bot whose hands are already closed is skipped.

Usage:
  python3 tools/parabot-paint/close_hands.py modules/tales-rust/meshes/bots/bot_*.glb [--out-dir DIR]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from merge_clip_pack import read_glb, write_glb  # noqa: E402

MARK = "handsClosed"
# Bend at the knuckle and at the middle joint, in degrees (index finger first).
FINGER_BEND = [(64, 104), (67, 106), (68, 106), (70, 104)]
# Fingers are only two pieces long; this lets them reach round an enlarged handle.
FINGER_STRETCH = 1.45
# Directions of the two thumb pieces in the right hand's frame (+X thumb side, +Y fingers, +Z out of the palm).
THUMB_DIRECTIONS = [(-0.05, 0.2, 0.98), (-0.65, 0.75, 0.12)]
KNUCKLE_VERTICES, SEGMENT_VERTICES = 240, 132
END_SLICE_M = 0.006


def view(gltf, blob, index):
    acc = gltf["accessors"][index]
    bv = gltf["bufferViews"][acc["bufferView"]]
    width = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[acc["type"]]
    dtype = np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[acc["componentType"]])
    start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return np.ndarray((acc["count"], width), dtype, blob, start, (bv.get("byteStride", width * dtype.itemsize), dtype.itemsize))


def pieces(positions, triangles, members):
    """Connected pieces of the hand, as lists of vertex indices."""
    parent = {int(i): int(i) for i in members}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seen = {}
    for i in parent:
        key = tuple(np.round(positions[i], 5))
        parent[root(i)] = root(seen.setdefault(key, i))
    for a, b, c in triangles:
        if int(a) in parent:
            parent[root(int(b))] = root(int(a))
            parent[root(int(c))] = root(int(a))
    out = {}
    for i in parent:
        out.setdefault(root(i), []).append(i)
    return [np.array(v) for v in out.values()]


def turn_between(a, b):
    a, b = a / np.linalg.norm(a), np.asarray(b) / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def bend(degrees):
    """Turn about the hand's X axis that carries the fingers (+Y) towards the palm side (+Z)."""
    c, s = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def close_hand(P, N, parts, mirror):
    """Bend one hand's pieces; P and N are in the hand's frame, mirrored so the thumb is on +X."""
    flip = np.array([mirror, 1, 1])
    p, n = P * flip, N * flip
    centre = lambda v: (p[v].min(0) + p[v].max(0)) / 2
    knuckles = sorted((v for v in parts if len(v) == KNUCKLE_VERTICES), key=lambda v: centre(v)[1])
    segments = sorted((v for v in parts if len(v) == SEGMENT_VERTICES), key=lambda v: -np.ptp(p[v], 0)[0])
    segments = segments[1:]  # the widest is the knuckle guard
    if len(knuckles) != 5 or len(segments) != 10:
        raise SystemExit(f"unexpected hand: {len(knuckles)} knuckles, {len(segments)} finger pieces")
    thumb_knuckle, knuckles = knuckles[0], sorted(knuckles[1:], key=lambda v: -centre(v)[0])
    thumb = sorted(segments, key=lambda v: -centre(v)[0])[:2]
    fingers = [v for v in segments if not any(v is t for t in thumb)]

    def place(piece, rotation, pivot, target, stretch):
        axis = centre(piece) - pivot
        axis /= np.linalg.norm(axis)
        q = p[piece] - pivot
        q = q + np.outer(q @ axis, axis) * (stretch - 1)
        p[piece] = q @ rotation.T + target
        n[piece] = n[piece] @ rotation.T

    def far_end(piece, pivot):
        axis = centre(piece) - pivot
        d = (p[piece] - pivot) @ (axis / np.linalg.norm(axis))
        return p[piece][d > d.max() - END_SLICE_M].mean(0)

    for knuckle, (first, second) in zip(knuckles, FINGER_BEND):
        near, tip = sorted(sorted(fingers, key=lambda v: abs(centre(v)[0] - centre(knuckle)[0]))[:2], key=lambda v: centre(v)[1])
        pivot = centre(knuckle)
        joint = far_end(near, pivot)
        moved = bend(first) @ (joint - pivot) * FINGER_STRETCH + pivot
        place(tip, bend(first + second), joint, moved, FINGER_STRETCH)
        place(near, bend(first), pivot, pivot, FINGER_STRETCH)

    near, tip = sorted(thumb, key=lambda v: centre(v)[1])
    pivot = centre(thumb_knuckle)
    joint = far_end(near, pivot)
    first = turn_between(joint - pivot, THUMB_DIRECTIONS[0])
    second = turn_between(centre(tip) - joint, THUMB_DIRECTIONS[1])
    place(tip, second, joint, first @ (joint - pivot) + pivot, 1.0)
    place(near, first, pivot, pivot, 1.0)
    return p * flip, n * flip


def close_bot(path, out):
    gltf, blob = read_glb(str(path))
    if gltf["asset"].get("extras", {}).get(MARK):
        print(f"{path.name}: hands already closed, skipped")
        return
    blob = bytearray(blob)
    skin = gltf["skins"][0]
    joints = [gltf["nodes"][j].get("name") for j in skin["joints"]]
    inverse = view(gltf, blob, skin["inverseBindMatrices"])
    prim = gltf["meshes"][0]["primitives"][0]
    at = prim["attributes"]
    pos, nor = view(gltf, blob, at["POSITION"]), view(gltf, blob, at["NORMAL"])
    main_joint = view(gltf, blob, at["JOINTS_0"])[np.arange(len(pos)), view(gltf, blob, at["WEIGHTS_0"]).argmax(1)]
    triangles = view(gltf, blob, prim["indices"]).reshape(-1, 3)
    for side, mirror in (("Right", 1), ("Left", -1)):
        j = joints.index(f"mixamorig:{side}Hand")
        members = np.where(main_joint == j)[0]
        local = {int(v): i for i, v in enumerate(members)}
        parts = [np.array([local[int(v)] for v in part]) for part in pieces(pos, triangles, members)]
        m = inverse[j].reshape(4, 4).astype(float)
        P = pos[members] @ m[:3, :3] + m[3, :3]
        N = nor[members] @ m[:3, :3]
        P, N = close_hand(P, N, parts, mirror)
        back = np.linalg.inv(m)
        pos[members] = P @ back[:3, :3] + back[3, :3]
        world_n = N @ back[:3, :3]
        nor[members] = world_n / np.linalg.norm(world_n, axis=1, keepdims=True)
    acc = gltf["accessors"][at["POSITION"]]
    acc["min"], acc["max"] = pos.min(0).tolist(), pos.max(0).tolist()
    gltf["asset"].setdefault("extras", {})[MARK] = True
    write_glb(str(out), gltf, bytes(blob))
    print(f"{path.name}: hands closed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bots", nargs="+", type=Path)
    ap.add_argument("--out-dir", type=Path, help="write here instead of replacing the files")
    args = ap.parse_args()
    for path in args.bots:
        close_bot(path, args.out_dir / path.name if args.out_dir else path)


if __name__ == "__main__":
    main()
