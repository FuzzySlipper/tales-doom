#!/usr/bin/env python3
"""
Build the squad's M-84 frag grenade: modules/tales-rust/meshes/weapons/weapon_frag.glb.

A chunky eight-sided body cut into segments, a hazard band, a steel fuse with its safety lever and pin ring, and a small
lit charge window. Pixel-art texture, drawn NEAREST like the squad's guns. Y is up, the origin is the middle of the body,
and the size is real (about 11 cm tall). fps_arms.py puts it in the throwing hand; see there for how it shows and hides.

Usage:
  python3 tools/parabot-paint/build_frag_grenade.py
"""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from merge_clip_pack import write_glb  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "modules/tales-rust/meshes/weapons/weapon_frag.glb"
SIDES = 8
TILE = 16  # Pixels to a side of each patch of the atlas.
PAINT = {  # Atlas patches: base colour, and how far its pixels stray from it.
    "olive": ((88, 98, 62), 13), "groove": ((42, 47, 33), 6), "steel": ((112, 116, 120), 14), "dark": ((50, 53, 57), 8),
    "hazard": ((214, 160, 34), 12), "glow": ((255, 140, 36), 10),
}
# The body from the bottom up: height, radius, and the paint of the ring of faces that ends there.
BODY = [
    (-.046, .017, "dark"), (-.040, .028, "olive"), (-.024, .035, "olive"), (-.021, .031, "groove"), (-.018, .036, "olive"),
    (-.004, .038, "olive"), (-.001, .033, "groove"), (.002, .038, "hazard"), (.013, .036, "hazard"), (.016, .032, "groove"),
    (.019, .034, "olive"), (.032, .025, "olive"), (.036, .015, "dark"), (.045, .015, "steel"), (.047, .019, "steel"),
    (.056, .019, "steel"), (.060, .012, "dark"),
]


def atlas(paint, seed=84):
    """A strip of pixel-art patches, one for each paint."""
    rng = np.random.default_rng(seed)
    out = np.zeros((TILE, TILE * len(paint), 3))
    for i, (name, (base, stray)) in enumerate(paint.items()):
        blocks = rng.normal(0, 1, (TILE // 2, TILE // 2)).repeat(2, 0).repeat(2, 1) * .7 + rng.normal(0, .5, (TILE, TILE))
        patch = np.array(base) + blocks[..., None] * stray
        patch[0], patch[-1] = patch[0] * 1.22, patch[-1] * .72  # A lit top edge and a dark lower one.
        if name == "hazard":
            y, x = np.mgrid[:TILE, :TILE]
            patch[(x + y) // 4 % 2 == 0] *= .2
        out[:, i * TILE:(i + 1) * TILE] = patch
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


class Model:
    """Flat faces, each covered by one patch of an atlas."""

    def __init__(self, paint):
        self.names = list(paint)
        self.points, self.normals, self.uvs, self.paints = [], [], [], []

    def face(self, corners, paint):
        """A flat face, its corners in order round it from the lower left, seen from outside."""
        corners = np.asarray(corners, float)
        normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        normal /= np.linalg.norm(normal)
        u = self.names.index(paint)
        spots = np.array([[0, 1], [1, 1], [1, 0], [0, 0]])[:len(corners)] * (TILE - 1) + .5
        uv = (spots + [u * TILE, 0]) / [TILE * len(self.names), TILE]
        for tri in [(0, k, k + 1) for k in range(1, len(corners) - 1)]:
            self.points += [corners[i] for i in tri]
            self.normals += [normal] * 3
            self.uvs += [uv[i] for i in tri]
            self.paints.append(paint)

    def box(self, middle, size, paint, tilt=0.0):
        """A box, tilted about X."""
        c, s = np.cos(tilt), np.sin(tilt)
        turn = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        for axis in range(3):
            for sign in (-1, 1):
                a, b = np.eye(3)[(axis + 1) % 3], np.eye(3)[(axis + 2) % 3]
                quad = [sign * np.eye(3)[axis] + p * a + q * b for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                quad = quad if sign > 0 else quad[::-1]
                self.face([np.asarray(middle) + turn @ (p * np.asarray(size) / 2) for p in quad], paint)


def ring(height, radius):
    turn = (np.arange(SIDES) + .5) * 2 * np.pi / SIDES
    return np.stack([np.sin(turn) * radius, np.full(SIDES, height), np.cos(turn) * radius], 1)


def build():
    m = Model(PAINT)
    rings = [ring(h, r) for h, r, _ in BODY]
    for low, high, (_, _, paint) in zip(rings, rings[1:], BODY[1:]):
        for i in range(SIDES):
            j = (i + 1) % SIDES
            m.face([low[i], low[j], high[j], high[i]], paint)
    for end, order in ((rings[0], slice(None, None, -1)), (rings[-1], slice(None))):
        middle, corners = end.mean(0), end[order]
        for i in range(SIDES):
            m.face([middle, corners[i], corners[(i + 1) % SIDES]], "dark")
    m.box([0, .058, .012], [.013, .007, .034], "steel")  # the lever, over the fuse and down one side
    m.box([0, .030, .036], [.013, .058, .005], "steel", tilt=-.16)
    m.box([.021, .051, 0], [.014, .005, .005], "dark")  # the pin, and its ring of six bars
    for k in range(6):
        turn = k * np.pi / 3
        m.box([.031, .051 + .010 * np.sin(turn), .010 * np.cos(turn)], [.004, .004, .012], "steel", tilt=-turn - np.pi / 2)
    for sign in (-1, 1):
        m.box([sign * .036, -.011, 0], [.005, .009, .014], "glow")  # the charge windows
    return m


def write_model(path, meshes, picture, materials):
    """Write unrigged meshes, {name: Model}, sharing one atlas. materials: {name: (the paints it covers, its glTF look)}."""
    data, views, accessors = bytearray(), [], []

    def view(raw):
        data.extend(b"\0" * (-len(data) % 4))
        views.append({"buffer": 0, "byteOffset": len(data), "byteLength": len(raw)})
        data.extend(raw)
        return len(views) - 1

    def add(rows, kind):
        rows = np.asarray(rows, "<f4")
        accessors.append({"bufferView": view(rows.tobytes()), "componentType": 5126, "count": len(rows), "type": kind,
                          "min": rows.min(0).tolist(), "max": rows.max(0).tolist()})
        return len(accessors) - 1

    out = []
    for name, m in meshes.items():
        prims = []
        for k, (paints, _) in enumerate(materials.values()):
            rows = np.repeat(np.isin(m.paints, paints), 3)
            if rows.any():
                prims.append({"attributes": {"POSITION": add(np.array(m.points)[rows], "VEC3"), "NORMAL": add(np.array(m.normals)[rows], "VEC3"),
                                             "TEXCOORD_0": add(np.array(m.uvs)[rows], "VEC2")}, "material": k})
        out.append({"name": name, "primitives": prims})
    png = io.BytesIO()
    picture.save(png, "PNG")
    gltf = {
        "asset": {"version": "2.0", "generator": f"tales-doom {Path(sys.argv[0]).name}"},
        "scene": 0, "scenes": [{"nodes": list(range(len(out)))}],
        "nodes": [{"name": mesh["name"], "mesh": i} for i, mesh in enumerate(out)], "meshes": out,
        "materials": [{"name": name, **look} for name, (_, look) in materials.items()],
        "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
        "textures": [{"sampler": 0, "source": 0}],
        "images": [{"name": f"{path.stem}_atlas", "mimeType": "image/png", "bufferView": view(png.getvalue())}],
        "accessors": accessors, "bufferViews": views}
    data.extend(b"\0" * (-len(data) % 4))
    gltf["buffers"] = [{"byteLength": len(data)}]
    write_glb(str(path), gltf, bytes(data))
    print(f"{path}: {sum(len(m.points) for m in meshes.values()) // 3} triangles, {path.stat().st_size / 1e3:.0f} KB")


def matte(metal=.2, rough=.75):
    return {"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": metal, "roughnessFactor": rough}}


def lit(colour):
    return {**matte(.05, .3), "emissiveFactor": colour, "emissiveTexture": {"index": 0}}


def main():
    write_model(OUT, {"weapon_frag": build()}, atlas(PAINT), {
        "weapon_frag_opaque": ([n for n in PAINT if n != "glow"], matte()), "weapon_frag_emissive": (["glow"], lit([1, .55, .12]))})


if __name__ == "__main__":
    main()
