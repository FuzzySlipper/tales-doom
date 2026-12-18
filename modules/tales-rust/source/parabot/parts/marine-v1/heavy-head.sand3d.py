import sand3d as s3d

PART_META = {
    "id": "heavy-head",
    "label": "Juggernaut Matrix-Screen Siege Head",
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
        "massKg": 6.4,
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

    # Thick armored gimbal neck turret
    neck_post = s3d.cylinder("heavy_neck_post", 0.102, 0.062)
    s3d.at(neck_post, z=-0.010)
    tag_zone(neck_post, "frameJoints")

    # Low-slung turtle-bunker armored head cowl (echoes bot_heavy-s102 concept!)
    cowl = s3d.loft(
        "heavy_head_cowl",
        s3d.station(0.025, 0.175, 0.215, y=-0.012, n=2.8),
        s3d.station(0.085, 0.205, 0.245, y=-0.018, n=3.0, taper=-0.08),
        s3d.station(0.155, 0.195, 0.235, y=-0.012, n=2.8, taper=-0.08),
        s3d.station(0.192, 0.155, 0.195, y=-0.002, n=2.6),
    )
    tag_zone(cowl, "primaryArmor")

    # Recessed dark steel face bezel framing the mint-green LED matrix display
    bezel = s3d.loft(
        "heavy_face_bezel",
        s3d.station(0.052, 0.152, 0.052, y=-0.125, n=3.2),
        s3d.station(0.145, 0.158, 0.056, y=-0.128, n=3.2),
    )
    tag_zone(bezel, "secondaryTrim")

    # Glowing rectangular LED matrix sensor screen (emissiveOptics -> mint green!)
    screen = s3d.chamfer(s3d.box("heavy_matrix_screen", 0.118, 0.024, 0.068), 0.005)
    s3d.at(screen, y=-0.145, z=0.068)
    tag_zone(screen, "emissiveOptics")

    # Heavy overhanging armored brow visor lip
    brow = s3d.loft(
        "heavy_brow",
        s3d.station(0.145, 0.185, 0.085, y=-0.105, n=3.0),
        s3d.station(0.180, 0.168, 0.078, y=-0.095, n=2.8),
    )
    tag_zone(brow, "primaryArmor")

    # Side armored sensor blisters
    ear_l = s3d.chamfer(s3d.box("heavy_ear_l", 0.032, 0.105, 0.075), 0.008)
    s3d.at(ear_l, x=0.105, y=-0.005, z=0.072)
    tag_zone(ear_l, "secondaryTrim")

    ear_r = s3d.chamfer(s3d.box("heavy_ear_r", 0.032, 0.105, 0.075), 0.008)
    s3d.at(ear_r, x=-0.105, y=-0.005, z=0.072)
    tag_zone(ear_r, "secondaryTrim")

    root = s3d.group("heavy_head", neck_post, cowl, bezel, screen, brow, ear_l, ear_r)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
