import sand3d as s3d

PART_META = {
    "id": "marine-head",
    "label": "Space-Marine Domed Combat Helmet",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "head",
    "attachTo": "neck",
    "facets": 14,
    "owningBoneLocal": [0.0, 0.06, 0.005],
    "passThroughBones": {
        "mixamorig:Neck": [0.0, 0.0, 0.0],
    },
    "damage": {
        "detachable": True,
        "roleTag": "sensor",
        "armorTier": "heavy",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 5.0,
        "vfxTag": "sparks_small",
        "sfxTag": "metal_snap_small",
        "stumpCap": {
            "kind": "procedural",
            "style": "sheared-conduit-servo",
            "recessedDepthM": 0.015,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(14)

    # Mechanical ribbed neck servo column (sits cleanly inside chest gorget collar)
    neck_post = s3d.cylinder("neck_post", 0.086, 0.065)
    s3d.at(neck_post, z=-0.008)
    tag_zone(neck_post, "frameJoints")

    # Domed swept armored combat helmet cranium (rounded Space-Marine dome, NOT a cube!)
    helmet_shell = s3d.loft(
        "helmet_shell",
        s3d.station(0.032, 0.150, 0.175, y=0.005, n=2.2),
        s3d.station(0.085, 0.188, 0.215, y=-0.005, n=2.3, taper=-0.10),
        s3d.station(0.145, 0.184, 0.210, y=0.002, n=2.2, taper=-0.12),
        s3d.station(0.195, 0.148, 0.175, y=0.010, n=2.0),
        s3d.station(0.222, 0.088, 0.112, y=0.014, n=2.0),
    )
    tag_zone(helmet_shell, "primaryArmor")

    # Central dorsal helmet crest fin running front-to-back over the dome
    crest = s3d.loft(
        "helmet_crest",
        s3d.station(0.185, 0.056, 0.175, y=0.012, n=2.6),
        s3d.station(0.232, 0.042, 0.135, y=0.016, n=2.4),
    )
    tag_zone(crest, "primaryArmor")

    # Forward brow visor hood / armored overhang
    brow = s3d.loft(
        "helmet_brow",
        s3d.station(0.140, 0.172, 0.095, y=-0.072, n=2.4, taper=-0.18),
        s3d.station(0.175, 0.158, 0.088, y=-0.065, n=2.2, taper=-0.15),
    )
    tag_zone(brow, "primaryArmor")

    # Curved wraparound glowing amber combat visor (recessed beneath brow!)
    visor = s3d.loft(
        "helmet_visor",
        s3d.station(0.095, 0.144, 0.085, y=-0.080, n=2.2, taper=-0.22),
        s3d.station(0.144, 0.154, 0.088, y=-0.078, n=2.2, taper=-0.22),
    )
    tag_zone(visor, "emissiveOptics")

    # Forehead amber tactical optic lens (echoes bot_pointman-s101 concept!)
    forehead_lens = s3d.chamfer(s3d.box("forehead_optic", 0.028, 0.020, 0.024), 0.004)
    s3d.at(forehead_lens, y=-0.098, z=0.168, rx=-14)
    tag_zone(forehead_lens, "emissiveOptics")

    # Armored chin respirator snout / mandible jaw guard
    jaw = s3d.loft(
        "helmet_jaw",
        s3d.station(0.042, 0.118, 0.085, y=-0.078, n=2.6, taper=-0.18),
        s3d.station(0.092, 0.145, 0.092, y=-0.074, n=2.6, taper=-0.16),
    )
    tag_zone(jaw, "secondaryTrim")

    # Side armored ear-comm circular pods
    ear_l = s3d.cylinder("ear_pod_l", 0.068, 0.032)
    s3d.at(ear_l, x=0.082, y=0.008, z=0.112, ry=90)
    tag_zone(ear_l, "secondaryTrim")

    ear_r = s3d.cylinder("ear_pod_r", 0.068, 0.032)
    s3d.at(ear_r, x=-0.114, y=0.008, z=0.112, ry=90)
    tag_zone(ear_r, "secondaryTrim")

    # Short stubby tactical comm antenna on left ear pod
    ant = s3d.cone("comm_antenna", 0.014, 0.095, d2=0.007)
    s3d.at(ant, x=0.098, y=0.028, z=0.145, rx=10)
    tag_zone(ant, "frameJoints")

    root = s3d.group(
        "marine_head",
        neck_post, helmet_shell, crest, brow, visor, forehead_lens,
        jaw, ear_l, ear_r, ant,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
