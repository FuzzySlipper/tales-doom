#!/usr/bin/env python3
"""
Merge animations from multiple retargeted GLB files sharing the same skeleton
into a single multi-clip .clips.glb pack consumable by `studio parabot export-glb --clips`.

Usage:
  python3 tools/parabot-paint/merge_clip_pack.py \
    --base <base_skeleton.glb> \
    --out <out.clips.glb> \
    --clip <src.glb>:<src_anim_name>=<dst_anim_name> [...]
"""
import argparse
import json
import os
import struct
import sys


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, total_len = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:
        raise ValueError(f"{path}: not a GLB")
    pos = 12
    gltf = None
    bin_blob = b""
    while pos < total_len:
        clen, ctype = struct.unpack_from("<II", data, pos)
        payload = data[pos + 8:pos + 8 + clen]
        pos += 8 + clen
        if ctype == 0x4E4F534A:
            gltf = json.loads(payload.decode("utf-8"))
        elif ctype == 0x004E4942:
            bin_blob = payload
    return gltf, bin_blob


def write_glb(path, gltf, bin_blob):
    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    while len(json_bytes) % 4:
        json_bytes += b" "
    bin_padded = bytearray(bin_blob)
    while len(bin_padded) % 4:
        bin_padded.append(0)
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_padded)
    out = bytearray()
    out += struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(json_bytes), 0x4E4F534A)
    out += json_bytes
    out += struct.pack("<II", len(bin_padded), 0x004E4942)
    out += bin_padded
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(out)


def extract_accessor_bytes(gltf, bin_blob, acc_idx):
    acc = gltf["accessors"][acc_idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    comp_sizes = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
    type_counts = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
    elem_size = comp_sizes[acc["componentType"]] * type_counts[acc["type"]]
    count = acc["count"]
    bv_off = bv.get("byteOffset", 0)
    acc_off = acc.get("byteOffset", 0)
    stride = bv.get("byteStride", elem_size)
    if stride == elem_size:
        raw = bin_blob[bv_off + acc_off:bv_off + acc_off + count * elem_size]
    else:
        raw = bytearray()
        base = bv_off + acc_off
        for i in range(count):
            s = base + i * stride
            raw += bin_blob[s:s + elem_size]
        raw = bytes(raw)
    acc_copy = {k: v for k, v in acc.items() if k not in ("bufferView", "byteOffset")}
    return acc_copy, raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="Base GLB supplying the target skeleton")
    ap.add_argument("--out", required=True, help="Output merged .clips.glb path")
    ap.add_argument("--clip", action="append", default=[], help="Spec: path.glb:SrcName=DstName (SrcName can be * for first clip)")
    args = ap.parse_args()

    base_gltf, base_bin = read_glb(args.base)
    out_bin = bytearray(base_bin)
    while len(out_bin) % 4:
        out_bin.append(0)

    # Clear existing animations in base; we populate exactly the requested clips in order
    base_gltf["animations"] = []
    base_gltf.setdefault("accessors", [])
    base_gltf.setdefault("bufferViews", [])

    # Build base node lookup by exact name & stripped prefix
    base_nodes_exact = {}
    base_nodes_ci = {}
    for idx, node in enumerate(base_gltf.get("nodes", [])):
        name = node.get("name", "")
        if name:
            base_nodes_exact[name] = idx
            base_nodes_ci[name.lower()] = idx

    def append_accessor(acc_meta, raw_bytes):
        while len(out_bin) % 4:
            out_bin.append(0)
        offset = len(out_bin)
        out_bin.extend(raw_bytes)
        bv_idx = len(base_gltf["bufferViews"])
        base_gltf["bufferViews"].append({
            "buffer": 0,
            "byteOffset": offset,
            "byteLength": len(raw_bytes),
        })
        acc = dict(acc_meta)
        acc["bufferView"] = bv_idx
        acc_idx = len(base_gltf["accessors"])
        base_gltf["accessors"].append(acc)
        return acc_idx

    loaded_cache = {}
    for spec in args.clip:
        if ":" not in spec:
            raise ValueError(f"Invalid --clip spec (expected path:Src=Dst): {spec}")
        src_path, mapping = spec.rsplit(":", 1)
        if "=" in mapping:
            src_name, dst_name = mapping.split("=", 1)
        else:
            src_name = dst_name = mapping

        if src_path not in loaded_cache:
            loaded_cache[src_path] = read_glb(src_path)
        s_gltf, s_bin = loaded_cache[src_path]

        s_anims = s_gltf.get("animations", [])
        chosen = None
        if src_name == "*" and s_anims:
            chosen = s_anims[0]
        else:
            for a in s_anims:
                if a.get("name") == src_name:
                    chosen = a
                    break
        if chosen is None:
            avail = [a.get("name") for a in s_anims]
            raise ValueError(f"{src_path}: clip '{src_name}' not found (available: {avail})")

        s_nodes = s_gltf.get("nodes", [])
        acc_remap = {}
        new_samplers = []
        new_channels = []
        sampler_remap = {}

        for ch in chosen.get("channels", []):
            tgt = ch.get("target", {})
            s_node_idx = tgt.get("node")
            if s_node_idx is None:
                continue
            s_node_name = s_nodes[s_node_idx].get("name", "")
            b_node_idx = base_nodes_exact.get(s_node_name)
            if b_node_idx is None:
                b_node_idx = base_nodes_ci.get(s_node_name.lower())
            if b_node_idx is None:
                continue

            s_samp_idx = ch["sampler"]
            if s_samp_idx not in sampler_remap:
                s_samp = chosen["samplers"][s_samp_idx]
                in_acc = s_samp["input"]
                out_acc = s_samp["output"]
                if in_acc not in acc_remap:
                    meta, raw = extract_accessor_bytes(s_gltf, s_bin, in_acc)
                    acc_remap[in_acc] = append_accessor(meta, raw)
                if out_acc not in acc_remap:
                    meta, raw = extract_accessor_bytes(s_gltf, s_bin, out_acc)
                    acc_remap[out_acc] = append_accessor(meta, raw)
                sampler_remap[s_samp_idx] = len(new_samplers)
                new_samplers.append({
                    "input": acc_remap[in_acc],
                    "output": acc_remap[out_acc],
                    "interpolation": s_samp.get("interpolation", "LINEAR"),
                })

            new_channels.append({
                "sampler": sampler_remap[s_samp_idx],
                "target": {
                    "node": b_node_idx,
                    "path": tgt["path"],
                },
            })

        base_gltf["animations"].append({
            "name": dst_name,
            "samplers": new_samplers,
            "channels": new_channels,
        })
        print(f"  + {dst_name} <- {os.path.basename(src_path)}:{chosen.get('name')} ({len(new_channels)} channels)")

    base_gltf["buffers"][0]["byteLength"] = len(out_bin)
    write_glb(args.out, base_gltf, bytes(out_bin))
    print(f"[merge-clips] Wrote {args.out} ({len(base_gltf['animations'])} clips, {os.path.getsize(args.out):,} bytes)")


if __name__ == "__main__":
    main()
