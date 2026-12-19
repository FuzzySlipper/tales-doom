import sand3d as s3d

PART_META = {
    "id": "zbot-breacher-head",
    "label": "Horned Chitin-Fused Breacher Head",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "head",
    "attachTo": "neck",
    "facets": 12,
    "owningBoneLocal": [0.0, 0.06, 0.005],
    "passThroughBones": {
        "mixamorig:Neck": [0.0, 0.0, 0.0],
    },
    "damage": {
        "detachable": True,
        "roleTag": "sensor",
        "armorTier": "heavy",
        "hpRatio": 0.16,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 6.2,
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
    s3d.facets(12)

    neck_post = s3d.cylinder("zbot_b_neck", 0.102, 0.062)
    s3d.at(neck_post, z=-0.010)
    tag_zone(neck_post, "frameJoints")

    # Hunched heavy armored riot cowl fused with insectoid chitin crest (echoes s302!)
    cowl = s3d.loft(
        "zbot_b_cowl",
        s3d.station(0.020, 0.185, 0.225, y=-0.020, n=2.4),
        s3d.station(0.088, 0.215, 0.255, y=-0.026, n=2.4, taper=-0.10),
        s3d.station(0.158, 0.195, 0.238, y=-0.014, n=2.2, taper=-0.12),
        s3d.station(0.205, 0.145, 0.180, y=0.004, n=2.0),
    )
    tag_zone(cowl, "secondaryTrim")

    # Jagged dorsal demon horns sweeping backward
    horn_l = s3d.cone("zbot_b_horn_l", 0.034, 0.165)
    s3d.at(horn_l, x=0.072, y=0.032, z=0.208, rx=34, ry=26)
    tag_zone(horn_l, "secondaryTrim")

    horn_r = s3d.cone("zbot_b_horn_r", 0.034, 0.165)
    s3d.at(horn_r, x=-0.072, y=0.032, z=0.208, rx=34, ry=-26)
    tag_zone(horn_r, "secondaryTrim")

    # Twin glowing toxic-green recessed eye slits under the chitin brow
    eye_l = s3d.chamfer(s3d.box("zbot_b_eye_l", 0.044, 0.022, 0.022), 0.004)
    s3d.at(eye_l, x=0.044, y=-0.132, z=0.095, rz=-12)
    tag_zone(eye_l, "emissiveOptics")

    eye_r = s3d.chamfer(s3d.box("zbot_b_eye_r", 0.044, 0.022, 0.022), 0.004)
    s3d.at(eye_r, x=-0.044, y=-0.132, z=0.095, rz=12)
    tag_zone(eye_r, "emissiveOptics")

    # Lower mandible/grille jaw guard
    jaw = s3d.chamfer(s3d.box("zbot_b_jaw", 0.125, 0.065, 0.052), 0.008)
    s3d.at(jaw, y=-0.118, z=0.042)
    tag_zone(jaw, "frameJoints")

    root = s3d.group("zbot_breacher_head", neck_post, cowl, horn_l, horn_r, eye_l, eye_r, jaw)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
