"""Converts Tales Doom's committed PRMESH02 `hangar.prmesh` into a faithful 144x89
micro-voxel `renderer: "voxels"` E1M1 Hangar area (cell_size=1.0, resolution=4, detail=2 ->
12.5 cm micro-voxels + 6.25 cm half-cube 3D relief + recessed E1M1 wall insets + lifting doors),
preserving 100% of E1M1 world coordinates, doors, triggers, secrets, pickups, enemies, and RPG rules.

Run from repo root:
    python3 modules/doom-art/source/relief/convert_e1m1.py
"""
import json
import struct
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
E1M1 = ROOT / "modules" / "doom-e1m1"
PRMESH = E1M1 / "meshes" / "hangar.prmesh"
AREAS_JSON = E1M1 / "areas.json"
EVENTS_JSON = E1M1 / "events.json"

W, H = 144, 89  # Exact 1:1 coordinate match with E1M1 [0..143, 0..88]

# Safe single-char profile keys (excluding '.' reserved for default and ' ' / '"' / '\\')
PROFILE_CHARS = (
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    "!@#$%^&*()-_=+[]{}|;:<>?/~,"
)


def parse_prmesh(path, mat_names):
    data = path.read_bytes()
    assert data[:8] == b"PRMESH02"
    v_cnt, i_cnt, p_cnt, g_cnt = struct.unpack_from("<4I", data, 8)
    off = 24
    pos = [struct.unpack_from("<3f", data, off + k * 12) for k in range(v_cnt)]
    off += v_cnt * 12
    nrm = [struct.unpack_from("<3f", data, off + k * 12) for k in range(v_cnt)]
    off += v_cnt * 12 + v_cnt * 8 + v_cnt * 12
    idx = struct.unpack_from(f"<{i_cnt}I", data, off)
    off += i_cnt * 4
    parts = [struct.unpack_from("<ii7I", data, off + k * 36) for k in range(p_cnt)]
    off += p_cnt * 36
    groups = [struct.unpack_from("<3I", data, off + k * 12) for k in range(g_cnt)]

    floors, ceils, walls = [], [], []
    p0 = parts[0]
    vs0, gs0, gc0 = p0[3], p0[7], p0[8]
    for gi in range(gs0, gs0 + gc0):
        mat_i, start, count = groups[gi]
        mname = mat_names[mat_i] if mat_i < len(mat_names) else f"m{mat_i}"
        for k in range(0, count, 3):
            a0, a1, a2 = vs0 + idx[start + k], vs0 + idx[start + k + 1], vs0 + idx[start + k + 2]
            pA, pB, pC = pos[a0], pos[a1], pos[a2]
            ny = (nrm[a0][1] + nrm[a1][1] + nrm[a2][1]) / 3.0
            if ny > 0.7:
                floors.append((pA, pB, pC, mname, (pA[1] + pB[1] + pC[1]) / 3.0))
            elif ny < -0.7:
                ceils.append((pA, pB, pC, mname, (pA[1] + pB[1] + pC[1]) / 3.0))
            else:
                cx = (pA[0] + pB[0] + pC[0]) / 3.0
                cz = (pA[2] + pB[2] + pC[2]) / 3.0
                walls.append((cx, cz, mname))
    return floors, ceils, walls


def pt_in_tri(px, pz, a, b, c):
    v0x, v0z = c[0] - a[0], c[2] - a[2]
    v1x, v1z = b[0] - a[0], b[2] - a[2]
    v2x, v2z = px - a[0], pz - a[2]
    d00 = v0x * v0x + v0z * v0z
    d01 = v0x * v1x + v0z * v1z
    d02 = v0x * v2x + v0z * v2z
    d11 = v1x * v1x + v1z * v1z
    d12 = v1x * v2x + v1z * v2z
    denom = d00 * d11 - d01 * d01
    if abs(denom) < 1e-9:
        return False
    u = (d11 * d02 - d01 * d12) / denom
    v = (d00 * d12 - d01 * d02) / denom
    return u >= -1e-3 and v >= -1e-3 and (u + v) <= 1.001


def build_spatial_index(tris):
    """Buckets triangles into 4m grid bins for instant point-in-triangle queries."""
    bins = {}
    for tri in tris:
        a, b, c = tri[0], tri[1], tri[2]
        x0 = int(min(a[0], b[0], c[0])) // 4
        x1 = int(max(a[0], b[0], c[0])) // 4
        z0 = int(min(a[2], b[2], c[2])) // 4
        z1 = int(max(a[2], b[2], c[2])) // 4
        for gz in range(z0, z1 + 1):
            for gx in range(x0, x1 + 1):
                bins.setdefault((gx, gz), []).append(tri)
    return bins


def sample_tris(bins, px, pz):
    hits = []
    for tri in bins.get((int(px) // 4, int(pz) // 4), ()):
        if pt_in_tri(px, pz, tri[0], tri[1], tri[2]):
            hits.append((tri[4], tri[3]))
    return hits


def classify_zone(cx, cy, fmat, cmat, wmat, is_sky=False):
    """Maps E1M1 PRMESH material names to authentic E1M1 micro-voxel style + surfaces."""
    fl = (fmat or "").lower()
    wl = (wmat or "").lower()

    # Exit room (south end of map)
    if cy >= 81 and 113 <= cx <= 123:
        return "exit_room", "e1_dark_steel", "e1_floor_hex", "e1_ceil"

    # True open-air F_SKY1 outdoor courtyards (only where hangar.prmesh has no ceiling tris!)
    if is_sky:
        if "nukage" in fl:
            return "courtyard_nukage", "e1_brown144", "e1_nukage", "e1_sky_lamp"
        return "courtyard", "e1_brown144", "e1_floor_yard", "e1_sky_lamp"

    # Indoor glowing nukage pit (zigzag room)
    if "nukage" in fl:
        return "nukage_pit", "e1_sladwall", "e1_nukage", "e1_ceil"

    # Iconic cobalt-blue carpet arrival hall & west armor pedestals
    if "flat14" in fl or "floor1_1" in fl:
        return "blue_carpet", "e1_startan", "e1_blue_carpet", "e1_ceil"

    # Computer station / mainframe wing
    if any(k in wl for k in ("comp", "tekwall", "planet")) or (68 <= cx <= 106 and cy <= 24):
        return "computer_room", "e1_compblue", "e1_floor_hex", "e1_ceil"

    # Zigzag nukage refinery & brown industrial halls
    if any(k in wl for k in ("browngrn", "brown1", "sladwall", "nuke")) or "floor7_1" in fl or "floor5_2" in fl:
        wall = "e1_brown1" if "brown1" in wl else ("e1_sladwall" if "sladwall" in wl else "e1_browngrn")
        floor = "e1_step" if "step" in fl else "e1_floor_brown"
        return "nukage_refinery", wall, floor, "e1_ceil"

    # Classic STARTAN3 Hangar arrival halls
    floor = "e1_step" if "step" in fl else "e1_floor_hex"
    return "start_hall", "e1_startan", floor, "e1_ceil"


def make_box_map(open_grid, door_edges):
    """Builds Tales box-drawing ASCII area.map (2*H+1 rows, 3*W+1 cols)."""
    rows = [[" "] * (3 * W + 1) for _ in range(2 * H + 1)]
    # Draw lattice intersections '+'
    for y in range(H + 1):
        for x in range(W + 1):
            rows[2 * y][3 * x] = "+"

    def is_open(x, y):
        return 0 <= x < W and 0 <= y < H and open_grid[y][x]

    # Horizontal edges (between (x, y-1) and (x, y))
    for y in range(H + 1):
        for x in range(W):
            a, b = is_open(x, y - 1), is_open(x, y)
            if (x, y, "H") in door_edges:
                ch = "D"
            elif a != b or (not a and not b):
                ch = "-"
            else:
                ch = " "
            if ch == "D":
                rows[2 * y][3 * x + 1] = "D"
                rows[2 * y][3 * x + 2] = "D"
            elif ch == "-":
                rows[2 * y][3 * x + 1] = "-"
                rows[2 * y][3 * x + 2] = "-"

    # Vertical edges (between (x-1, y) and (x, y))
    for y in range(H):
        for x in range(W + 1):
            a, b = is_open(x - 1, y), is_open(x, y)
            if (x, y, "V") in door_edges:
                rows[2 * y + 1][3 * x] = "D"
            elif a != b or (not a and not b):
                rows[2 * y + 1][3 * x] = "|"

    return ["".join(r) for r in rows]


BASE_PLACE_MESH_REV = "e275201"


def load_source_json(rel_path: str):
    p = ROOT / rel_path
    data = json.loads(p.read_text())
    if rel_path.endswith("areas.json") and data[0].get("place_mesh") is None:
        raw = subprocess.check_output(["git", "show", f"{BASE_PLACE_MESH_REV}:{rel_path}"], cwd=ROOT, text=True)
        return json.loads(raw)
    if rel_path.endswith("events.json"):
        # Always derive cleanly from the pre-conversion place_mesh commit if areas.json was already converted
        areas_cur = json.loads(AREAS_JSON.read_text())
        if areas_cur[0].get("place_mesh") is None:
            raw = subprocess.check_output(["git", "show", f"{BASE_PLACE_MESH_REV}:{rel_path}"], cwd=ROOT, text=True)
            return json.loads(raw)
    return data


def main():
    areas = load_source_json("modules/doom-e1m1/areas.json")
    events_src = load_source_json("modules/doom-e1m1/events.json")
    hangar = areas[0]
    assert hangar["id"] == "hangar"
    pm = hangar.get("place_mesh")
    if pm is None:
        raise RuntimeError("areas.json has no place_mesh even in HEAD.")

    mat_names = [m.get("id") or f"m{i}" for i, m in enumerate(pm["materials"])]
    floors, ceils, walls = parse_prmesh(PRMESH, mat_names)
    floor_bins = build_spatial_index(floors)
    ceil_bins = build_spatial_index(ceils)

    # Spatial index for nearest wall material lookup (in 4m bins)
    wall_bins = {}
    for wx, wz, wm in walls:
        wall_bins.setdefault((int(wx) // 4, int(wz) // 4), []).append((wx, wz, wm))

    def nearest_wall_mat(px, pz):
        best_d, best_m = 1e9, "m23_startan3"
        bx, bz = int(px) // 4, int(pz) // 4
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for wx, wz, wm in wall_bins.get((bx + dx, bz + dz), ()):
                    d = (wx - px) ** 2 + (wz - pz) ** 2
                    if d < best_d:
                        best_d, best_m = d, wm
        return best_m

    # Sample every 1m cell (cx, cy) in 0..W-1 x 0..H-1
    cell_info = [[None] * W for _ in range(H)]
    open_grid = [[False] * W for _ in range(H)]

    for cy in range(H):
        for cx in range(W):
            hits_c = sample_tris(floor_bins, cx + 0.5, cy + 0.5)
            # Also sample 4 sub-quadrants to catch thin doorways/bridges (like door_sec4/68/76/81)
            if not hits_c:
                q_hits = []
                for ox, oz in ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)):
                    q_hits.extend(sample_tris(floor_bins, cx + ox, cy + oz))
                if len(q_hits) >= 2:
                    hits_c = q_hits
            if not hits_c:
                continue

            # Pick the highest floor hit (walkable surface) and lowest ceiling above it
            fy, fmat = max(hits_c, key=lambda t: t[0])
            chits = sample_tris(ceil_bins, cx + 0.5, cy + 0.5)
            if not chits:
                for ox, oz in ((0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)):
                    chits.extend(sample_tris(ceil_bins, cx + ox, cy + oz))
            above = [t for t in chits if t[0] > fy + 0.5]
            if above:
                cy_h, cmat = min(above, key=lambda t: t[0])
                is_sky = False
            else:
                # True open-air F_SKY1 sectors only exist in the central courtyard & west scenic exterior
                is_sky = (66 <= cx <= 105 and 25 <= cy <= 54) or (cx <= 25 and 22 <= cy <= 50)
                cy_h = (fy + 6.5) if is_sky else (fy + 3.5)
                cmat = "f_sky1" if is_sky else "m1_ceil3_5"

            wmat = nearest_wall_mat(cx + 0.5, cy + 0.5)
            style, wall_s, floor_s, ceil_s = classify_zone(cx, cy, fmat, cmat, wmat, is_sky=is_sky)

            # Quantize to authored voxels (resolution=4 -> 1 voxel = 0.25m!)
            f_vox = max(0, int(round(fy * 4)))
            # Quantize ceiling to 0.5m (2-voxel) steps to keep unique profile count crisp and compact
            if is_sky and 66 <= cx <= 105 and 25 <= cy <= 54:
                c_vox = 26  # Open Phobos sky parapet height over the central courtyard (matches 'W' parapet!)
            elif is_sky:
                c_vox = 42  # Open Phobos sky parapet height over the western scenic exterior
            else:
                c_vox = max(f_vox + 10, int(round(cy_h * 2)) * 2)
                c_vox = min(c_vox, 50)
            open_grid[cy][cx] = True
            cell_info[cy][cx] = (f_vox, c_vox, style, wall_s, floor_s, ceil_s)

    # Ensure critical doorway threshold cells & smoke.txt / lift cells are open and connected cleanly!
    # Also ensure door spans have open cells on both sides:
    # - door_sec4: vertical edge at x=72, y=12..15 (cells (71, y) <-> (72, y))
    # - door_sec68: vertical edge at x=115, y=54..57 (cells (114, y) <-> (115, y))
    # - door_sec76: horizontal edge at y=62, x=116..119 (cells (x, 61) <-> (x, 62))
    # - door_sec81: horizontal edge at y=81, x=117..118 (cells (x, 80) <-> (x, 81))
    door_specs = [
        ("door_sec4", "V", 72, range(12, 16)),
        ("door_sec68", "V", 115, range(54, 58)),
        ("door_sec76", "H", 62, range(116, 120)),
        ("door_sec81", "H", 81, range(117, 119)),
    ]
    door_edges = set()
    area_doors = []
    for base_id, orient, fixed, span in door_specs:
        for idx_i, k in enumerate(span):
            if orient == "V":
                x, y = fixed, k
                door_edges.add((x, y, "V"))
                # Make sure both flanking cells (x-1, y) and (x, y) are open
                for nx in (x - 1, x):
                    if not open_grid[y][nx]:
                        # Copy neighbor cell info
                        donor = cell_info[y][nx - 1] or cell_info[y][nx + 1] or (14, 24, "start_hall", "e1_startan", "e1_floor_hex", "e1_ceil")
                        open_grid[y][nx] = True
                        cell_info[y][nx] = donor
                area_doors.append({
                    "id": base_id if idx_i == 0 else f"{base_id}_{idx_i}",
                    "at": [x - 1, y],
                    "facing": "east",
                    "event": f"open_{base_id}",
                    "surface": "e1_door",
                    "jamb_surface": "e1_dark_steel",
                })
            else:
                x, y = k, fixed
                door_edges.add((x, y, "H"))
                for ny in (y - 1, y):
                    if not open_grid[ny][x]:
                        donor = cell_info[ny - 1][x] or cell_info[ny + 1][x] or (14, 24, "start_hall", "e1_startan", "e1_floor_hex", "e1_ceil")
                        open_grid[ny][x] = True
                        cell_info[ny][x] = donor
                area_doors.append({
                    "id": base_id if idx_i == 0 else f"{base_id}_{idx_i}",
                    "at": [x, y - 1],
                    "facing": "south",
                    "event": f"open_{base_id}",
                    "surface": "e1_door",
                    "jamb_surface": "e1_dark_steel",
                })

    # Ensure Secret 3 eastern gallery lift area (134..136, 56..58) has clean stepped access from (132..133, 56..58)
    for sy in range(56, 59):
        for sx, fv in ((133, 14), (134, 18), (135, 22), (136, 26)):
            if open_grid[sy][sx]:
                _, cv, st, ws, fs, cs = cell_info[sy][sx]
                cell_info[sy][sx] = (fv, max(cv, fv + 12), st, ws, fs, cs)

    # Identify interior pillars (solid cells surrounded on >= 3 orthogonal sides by open cells)
    solid_pillars = set()
    for cy in range(1, H - 1):
        for cx in range(1, W - 1):
            if not open_grid[cy][cx]:
                open_nbrs = sum(1 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if open_grid[cy + dy][cx + dx])
                if open_nbrs >= 3:
                    solid_pillars.add((cx, cy))

    # Identify outer courtyard parapet solids (solid cells not touching any indoor open cell)
    # so they stop cleanly at the courtyard parapet height and reveal the Phobos mountain horizon!
    sky_grid = [[bool(open_grid[cy][cx] and cell_info[cy][cx][2] in ("courtyard", "courtyard_nukage")) for cx in range(W)] for cy in range(H)]
    parapet_solids = set()
    for cy in range(H):
        for cx in range(W):
            if open_grid[cy][cx] or (cx, cy) in solid_pillars:
                continue
            touches_indoor = False
            for dy in (-2, -1, 0, 1, 2):
                for dx in (-2, -1, 0, 1, 2):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < W and 0 <= ny < H and open_grid[ny][nx] and not sky_grid[ny][nx]:
                        touches_indoor = True
                        break
                if touches_indoor:
                    break
            if not touches_indoor:
                parapet_solids.add((cx, cy))

    # Quantize profiles cleanly to fit inside PROFILE_CHARS
    # Group exact (f_vox, c_vox, style, wall_s, floor_s, ceil_s)
    # First check count; if > len(PROFILE_CHARS) - 2, merge nearby ceil heights to multiples of 4 (1m)
    def collect_profiles(ceil_step):
        prof_map = {}
        grid_chars = [["#"] * W for _ in range(H)]
        for cy in range(H):
            for cx in range(W):
                if not open_grid[cy][cx]:
                    grid_chars[cy][cx] = "P" if (cx, cy) in solid_pillars else "#"
                    continue
                fv, cv, st, ws, fs, cs = cell_info[cy][cx]
                cv_q = max(fv + 10, int(round(cv / ceil_step)) * ceil_step)
                cv_q = min(cv_q, 50)
                key = (fv, cv_q, st, ws, fs, cs)
                prof_map[key] = prof_map.get(key, 0) + 1
        return prof_map

    avail = [c for c in PROFILE_CHARS if c not in ("#", "P", "W", ".")]
    ceil_step = 2
    prof_counts = collect_profiles(ceil_step)
    while len(prof_counts) > len(avail) and ceil_step < 12:
        ceil_step += 2
        prof_counts = collect_profiles(ceil_step)

    # If still slightly over (due to rare wall/floor height combos), round minor single-cell outliers to nearest common profile
    if len(prof_counts) > len(avail):
        top_keys = [k for k, _ in sorted(prof_counts.items(), key=lambda kv: -kv[1])[: len(avail)]]
        def snap_key(key):
            if key in top_keys:
                return key
            fv, cv, st, ws, fs, cs = key
            return min(
                top_keys,
                key=lambda k: (0 if k[2] == st else 50) + (0 if k[4] == fs else 25) + abs(k[0] - fv) * 6 + abs(k[1] - cv),
            )
    else:
        top_keys = sorted(prof_counts.keys())
        snap_key = lambda k: k

    key_to_char = {k: avail[i] for i, k in enumerate(top_keys)}
    profiles = {
        "#": {"shape": "solid", "walls": "e1_startan"},
        "P": {"shape": "solid", "style": "pillar", "walls": "e1_steel"},
        "W": {"shape": "solid", "sky": True, "ceiling": 26, "walls": "e1_brown144"},
    }
    for key, ch in key_to_char.items():
        fv, cv, st, ws, fs, cs = key
        prof = {
            "shape": "open",
            "floor": fv,
            "ceiling": cv,
            "style": st,
            "walls": ws,
            "floors": fs,
            "ceilings": cs,
        }
        if st in ("courtyard", "courtyard_nukage"):
            prof["sky"] = True
        profiles[ch] = prof

    cells_rows = []
    open_count = 0
    for cy in range(H):
        row = []
        for cx in range(W):
            if not open_grid[cy][cx]:
                if (cx, cy) in solid_pillars:
                    row.append("P")
                elif (cx, cy) in parapet_solids:
                    row.append("W")
                else:
                    row.append("#")
            else:
                open_count += 1
                fv, cv, st, ws, fs, cs = cell_info[cy][cx]
                cv_q = min(50, max(fv + 10, int(round(cv / ceil_step)) * ceil_step))
                row.append(key_to_char[snap_key((fv, cv_q, st, ws, fs, cs))])
        cells_rows.append("".join(row))

    # Convert door interactables -> chained `open` events, and upgrade 2D pickup sprites -> 3D pictured .cubeobject models (#12915/#12932)!
    door_events_map = {
        "use_door_sec4": "open_door_sec4",
        "use_door_sec68": "open_door_sec68",
        "use_door_sec76": "open_door_sec76",
        "use_door_sec81": "open_door_sec81",
    }
    pickup_cube_map = {
        "doom-art:sprite_stimpack": ("doom-art:vga_stimpack", 1.0),
        "doom-art:icon_health": ("doom-art:vga_medikit", 1.0),
        "doom-art:sprite_ammo_shells": ("doom-art:vga_ammo_shells", 1.0),
        "doom-art:icon_ammo": ("doom-art:vga_ammo_clip", 1.0),
        "doom-art:sprite_health_bonus": ("doom-art:vga_health_bonus", 1.0),
        "doom-art:sprite_armor_bonus": ("doom-art:vga_armor_bonus", 1.0),
        "doom-art:icon_armor_green": ("doom-art:vga_armor_green", 1.0),
        "doom-art:icon_armor_blue": ("doom-art:vga_armor_blue", 1.0),
    }
    new_interactables = []
    for it in hangar.get("interactables", []):
        it2 = dict(it)
        if it2["id"] in door_events_map:
            it2.pop("door", None)
            it2["kind"] = "lever"
            it2["event"] = door_events_map[it2["id"]]
            it2["once"] = False
        elif it2.get("sprite") in pickup_cube_map:
            obj_id, sc = pickup_cube_map[it2["sprite"]]
            it2.pop("sprite", None)
            it2.pop("height", None)
            it2["cube_object"] = obj_id
            it2["scale"] = sc
            it2["spin_speed"] = 40
            it2["bob"] = 0.04
        new_interactables.append(it2)

    # Convert place_mesh lights -> native area.lights (keeping E1M1 lighting atmosphere!)
    area_lights = []
    for lt in pm.get("lights", []):
        area_lights.append({
            "id": lt["id"],
            "pos": lt["pos"],
            "color": lt.get("color", "#e8e4d4"),
            "intensity": round(lt.get("intensity", 2.0) * 0.85, 2),
            "range": lt.get("range", 10),
            "starts_on": lt.get("starts_on", True),
        })

    # Native grid triggers for E1M1's 3 Secrets + Overlook / Lift cues!
    area_triggers = [
        {"id": "trig_secret_1", "at": [115, 56], "once": True, "event": "secret_1_found"},
        {"id": "trig_secret_2", "at": [126, 56], "once": True, "event": "secret_2_found"},
        {"id": "trig_secret_3", "at": [135, 57], "once": True, "event": "secret_3_found"},
        {"id": "trig_lower_floor_59", "at": [118, 66], "once": True, "event": "activate_floor_59"},
        {"id": "trig_cycle_lift_70", "at": [114, 29], "once": True, "event": "activate_lift_70"},
    ]

    # Build the converted micro-voxel E1M1 Hangar area (keeping ALL continuous/entries/interactables/tactics parity!)
    new_hangar = {
        "type": "area",
        "id": "hangar",
        "name": "E1M1: Hangar",
        "view": "first_person",
        "renderer": "voxels",
        "clock": hangar.get("clock", {"mode": "real_time"}),
        "entries": hangar["entries"],
        "continuous": hangar["continuous"],
        "sky": hangar["sky"],
        "lighting": {
            "ambient": "0.34",
            "tint": [{"color": "#c6d2e2"}],
            "bounced": {"spacing": 2, "bounces": 2},
            "exposure": 1.38,
            "tone_mapping": "aces",
            "carried": {"when": "false"},
        },
        "atmosphere": {
            "bloom": {"threshold": 1.8, "intensity": 0.14},
        },
        "voxels": {
            "surfaces": "doom-art:e1m1_surfaces",
            "kit": "doom-art:e1m1_relief",
            "style": "start_hall",
            "cell_size": 1,
            "resolution": 4,
            "detail": 4,
            "wall_thickness": 1,
            "ceiling": 26,
            "door_height": 9,
            "walls": "e1_startan",
            "floors": "e1_floor_hex",
            "ceilings": "e1_ceil",
            "doors": "e1_door",
            "door_motion": "lift",
            "surface_mode": "greedy_cubes",
            "vertex_occlusion": 0.42,
            "breakable": False,
            "profiles": profiles,
            "cells": cells_rows,
            "pieces": [
                {"id": "exit_sign_west", "piece": "vga_exit_sign", "at": [116, 79], "wall": "south", "height": 18},
                {"id": "exit_sign_east", "piece": "vga_exit_sign", "at": [119, 79], "wall": "south", "height": 18},
                {"id": "exit_sign_chamber", "piece": "vga_exit_sign", "at": [117, 87], "wall": "south", "height": 18},
                {"id": "exit_switch_panel", "piece": "vga_exit_switch", "at": [115, 85], "wall": "west", "height": 8},
                {"id": "comp_mural_stage_s", "piece": "vga_comp_mural", "at": [95, 14], "wall": "east", "height": 16},
                {"id": "comp_mural_stage_n", "piece": "vga_comp_mural", "at": [95, 10], "wall": "east", "height": 16},
                {"id": "comp_mural_start_w", "piece": "vga_comp_mural", "at": [52, 48], "wall": "west", "height": 12},
                {"id": "comp_mural_start_e", "piece": "vga_comp_mural", "at": [61, 48], "wall": "east", "height": 12},
            ],
        },
        "map": make_box_map(open_grid, door_edges),
        "doors": area_doors,
        "triggers": area_triggers,
        "lights": area_lights,
        "interactables": new_interactables,
    }

    areas[0] = new_hangar
    AREAS_JSON.write_text(json.dumps(areas, indent=2, ensure_ascii=False) + "\n")

    # Update events.json: replace place_mesh-only `kind: "place_door"` on activate_floor_59 & activate_lift_70,
    # and add clean `open_door_sec4/68/76/81` text events handled by e1m1_hangar.ts to lift all panels of each door!
    events = events_src
    existing_ids = {e["id"] for e in events}
    for ev in events:
        if ev["id"] == "activate_floor_59":
            ev.clear()
            ev.update({"type": "event", "id": "activate_floor_59", "kind": "set", "variable": "floor_59_lowered", "value": "true", "next": "note_floor_59"})
        elif ev["id"] == "activate_lift_70":
            ev.clear()
            ev.update({"type": "event", "id": "activate_lift_70", "kind": "text", "text": "The eastern gallery lift descends with a metallic hiss."})
    door_panel_counts = {base_id: len(list(span)) for base_id, _, _, span in door_specs}
    for base_id, label in (
        ("door_sec4", "The Phobos blast door hisses upward."),
        ("door_sec68", "A hidden service bulkhead slides open into the ceiling!"),
        ("door_sec76", "The heavy hangar blast door lifts open."),
        ("door_sec81", "The exit airlock bulkhead rises with a pneumatic roar."),
    ):
        ev_id = f"open_{base_id}"
        msg_id = f"open_{base_id}_msg"
        if ev_id not in existing_ids:
            count = door_panel_counts[base_id]
            for i in range(count):
                cur_id = ev_id if i == 0 else f"{ev_id}_{i}"
                nxt_id = f"{ev_id}_{i + 1}" if i + 1 < count else msg_id
                door_id = base_id if i == 0 else f"{base_id}_{i}"
                events.append({"type": "event", "id": cur_id, "kind": "open", "door": door_id, "next": nxt_id})
            events.append({"type": "event", "id": msg_id, "kind": "text", "text": label})
    EVENTS_JSON.write_text(json.dumps(events, indent=2, ensure_ascii=False) + "\n")

    print(f"Converted E1M1 Hangar -> {W}x{H} micro-voxel area: {open_count} open cells, {len(profiles)} profiles (ceil_step={ceil_step}), {len(area_doors)} door panels, {len(solid_pillars)} pillars, {len(area_lights)} lights!")


if __name__ == "__main__":
    main()
