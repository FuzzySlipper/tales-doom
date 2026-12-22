"""Where a bot's joints and held weapon are in each frame of a clip, as the game's first-person camera sees them."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from merge_clip_pack import extract_accessor_bytes, read_glb  # noqa: E402

WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
DTYPE = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def turn(q):
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def place(move=(0, 0, 0), quat=(0, 0, 0, 1), size=(1, 1, 1)):
    out = np.eye(4)
    out[:3, :3], out[:3, 3] = turn(quat) * np.asarray(size), move
    return out


def at(matrix, points):
    return np.asarray(points, float) @ matrix[:3, :3].T + matrix[:3, 3]


class Bot:
    def __init__(self, path):
        self.gltf, self.blob = read_glb(path)
        self.nodes = self.gltf["nodes"]
        self.by_name = {n.get("name"): i for i, n in enumerate(self.nodes)}
        self.parent = {c: i for i, n in enumerate(self.nodes) for c in n.get("children", [])}
        self.clips = {}
        for a in self.gltf["animations"]:
            self.clips[a["name"]] = {
                (c["target"]["node"], c["target"]["path"]): (self.read(a["samplers"][c["sampler"]]["input"])[:, 0],
                                                             self.read(a["samplers"][c["sampler"]]["output"]))
                for c in a["channels"]}

    def read(self, index):
        acc, raw = extract_accessor_bytes(self.gltf, self.blob, index)
        return np.frombuffer(raw, DTYPE[acc["componentType"]]).reshape(acc["count"], WIDTH[acc["type"]])

    def times(self, clip):
        return max((t for t, _ in self.clips[clip].values()), key=len)

    def value(self, clip, time, node, path, rest):
        track = self.clips[clip].get((node, path))
        if track is None:
            return self.nodes[node].get(path, rest)
        times, values = track
        i = int(np.clip(np.searchsorted(times, time) - 1, 0, max(len(times) - 2, 0)))
        if len(times) == 1:
            return values[0]
        u = float(np.clip((time - times[i]) / (times[i + 1] - times[i]), 0, 1))
        a, b = values[i], values[i + 1]
        if path == "rotation" and np.dot(a, b) < 0:
            b = -b
        return a + (b - a) * u

    def joint(self, clip, time, name):
        node, out = self.by_name[name], np.eye(4)
        while node is not None:
            n = self.nodes[node]
            out = place(self.value(clip, time, node, "translation", (0, 0, 0)),
                        self.value(clip, time, node, "rotation", (0, 0, 0, 1)), n.get("scale", (1, 1, 1))) @ out
            node = self.parent.get(node)
        return out


def triangles(path):
    """Every triangle of an unrigged model, as [n, 3 corners, xyz]."""
    gltf, blob = read_glb(path)
    found = []
    for mesh in gltf["meshes"]:
        for prim in mesh["primitives"]:
            def read(index):
                acc, raw = extract_accessor_bytes(gltf, blob, index)
                return np.frombuffer(raw, DTYPE[acc["componentType"]]).reshape(acc["count"], WIDTH[acc["type"]])
            found.append(read(prim["attributes"]["POSITION"])[read(prim["indices"])[:, 0]].reshape(-1, 3, 3))
    return np.concatenate(found).astype(float)


class View:
    """The camera of an fps-context, with the offset the bot's figure uses."""

    def __init__(self, context, fps_offset):
        camera = context["camera"]
        self.eye = np.asarray(camera["eyeAnchorM"], float) - np.asarray(fps_offset, float)
        self.half, self.aspect, self.near = np.tan(np.radians(camera["fovDeg"] / 2)), camera["aspect"], camera["nearM"]

    def see(self, points):
        """Model points as metres right, up and ahead of the camera."""
        return (np.asarray(points, float) - self.eye) * [-1, 1, 1]

    def screen(self, points):
        """Where they land: right and up, with 1 at the edge of the view."""
        p = self.see(points)
        return p[..., :2] / p[..., 2:] / [self.half * self.aspect, self.half]
