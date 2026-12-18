import sand3d as s3d

PART_META = {
    "id": "marine-hand-l",
    "label": "Space-Marine Articulated 5-Finger Hand (L)",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "hand_l",
    "attachTo": "wrist_l",
    "mirrorable": True,
    "facets": 10,
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "medium",
        "hpRatio": 0.08,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 2.0,
        "vfxTag": "sparks_small",
        "sfxTag": "metal_snap_small",
        "stumpCap": {
            "kind": "procedural",
            "style": "sheared-conduit-servo",
            "recessedDepthM": 0.012,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(10)

    # Mechanical wrist gimbal collar connecting cleanly into wrist_l at (0,0,0)
    wrist_hub = s3d.cylinder("wrist_hub", 0.056, 0.030)
    s3d.at(wrist_hub, x=-0.008, ry=90)
    tag_zone(wrist_hub, "frameJoints")

    # Contoured armored metacarpal palm & dorsal gauntlet plate
    # Mixamo T-pose: +X toward fingertips, +Z back of hand, -Z palm, -Y thumb side
    palm_core = s3d.loft(
        "hand_palm",
        s3d.station(0.012, 0.044, 0.072, n=2.4),
        s3d.station(0.052, 0.050, 0.094, n=2.6),
        s3d.station(0.086, 0.044, 0.096, n=2.6),
    )
    s3d.at(palm_core, ry=90)
    tag_zone(palm_core, "frameJoints")

    # Armored dorsal hand plate + reinforced knuckle guard bar
    dorsal = s3d.loft(
        "hand_dorsal_plate",
        s3d.station(0.015, 0.024, 0.076, x=-0.020, n=2.6),
        s3d.station(0.056, 0.028, 0.098, x=-0.024, n=2.8),
        s3d.station(0.088, 0.024, 0.098, x=-0.020, n=2.8),
    )
    s3d.at(dorsal, ry=90)
    tag_zone(dorsal, "primaryArmor")

    knuckles = s3d.chamfer(s3d.box("knuckle_guard", 0.022, 0.100, 0.026), 0.005)
    s3d.at(knuckles, x=0.085, z=0.014)
    tag_zone(knuckles, "secondaryTrim")

    # Four articulated 2-segment armored fingers curled gently into a weapon-grip curve
    finger_specs = [
        # (name, y_offset, length_scale, radius)
        ("index",  -0.034, 1.00, 0.0105),
        ("middle", -0.011, 1.08, 0.0110),
        ("ring",    0.012, 1.00, 0.0105),
        ("pinky",   0.034, 0.84, 0.0092),
    ]
    finger_parts = []
    for fname, fy, flen, frad in finger_specs:
        l1 = 0.040 * flen
        l2 = 0.034 * flen
        # Knuckle joint sphere
        k_sph = s3d.sphere(f"{fname}_knuckle", frad * 2.15)
        s3d.at(k_sph, x=0.088, y=fy, z=0.002)
        tag_zone(k_sph, "frameJoints")
        finger_parts.append(k_sph)

        # Proximal phalanx angled slightly down (-Z)
        p1 = s3d.chamfer(s3d.box(f"{fname}_p1", l1, frad * 1.9, frad * 1.9), 0.003)
        s3d.at(p1, x=0.088 + l1 * 0.48, y=fy, z=-0.006, ry=18)
        tag_zone(p1, "secondaryTrim")
        finger_parts.append(p1)

        # Distal phalanx curled further down toward palm for natural grip silhouette
        p2 = s3d.chamfer(s3d.box(f"{fname}_p2", l2, frad * 1.75, frad * 1.75), 0.003)
        s3d.at(p2, x=0.088 + l1 * 0.92 + l2 * 0.34, y=fy, z=-0.024, ry=52)
        tag_zone(p2, "primaryArmor")
        finger_parts.append(p2)

    # Opposable 2-segment armored thumb on forward (-Y) side angled downward to oppose fingers
    thumb_base = s3d.sphere("thumb_joint", 0.026)
    s3d.at(thumb_base, x=0.036, y=-0.044, z=-0.012)
    tag_zone(thumb_base, "frameJoints")

    thumb_p1 = s3d.chamfer(s3d.box("thumb_p1", 0.038, 0.022, 0.022), 0.004)
    s3d.at(thumb_p1, x=0.056, y=-0.058, z=-0.020, rz=-34, ry=24)
    tag_zone(thumb_p1, "secondaryTrim")

    thumb_p2 = s3d.chamfer(s3d.box("thumb_p2", 0.032, 0.020, 0.020), 0.004)
    s3d.at(thumb_p2, x=0.082, y=-0.068, z=-0.032, rz=-16, ry=38)
    tag_zone(thumb_p2, "primaryArmor")

    root = s3d.group(
        "marine_hand_l",
        wrist_hub, palm_core, dorsal, knuckles,
        thumb_base, thumb_p1, thumb_p2,
        *finger_parts,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
