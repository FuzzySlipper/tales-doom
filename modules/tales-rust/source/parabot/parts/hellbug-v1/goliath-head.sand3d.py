import sand3d as s3d

PART_META = {
    "id": "goliath-head",
    "label": "Rhino-Goliath Horned Beetle Warhead",
    "domain": "bug",
    "families": ["biped-bug"],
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
        "hpRatio": 0.16,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 8.5,
        "vfxTag": "chitin_shatter_large",
        "sfxTag": "chitin_crack_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.016,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(14)

    # Thick muscular armored beetle neck condyle reaching forward from upright neck bone
    neck_post = s3d.cylinder("goliath_neck", 0.112, 0.125)
    s3d.at(neck_post, y=-0.015, z=-0.018, rx=48)
    tag_zone(neck_post, "jointMembrane")

    # Heavy forward-battering rhinoceros beetle cranium & armored head shield (bug_goliath-s204!)
    skull = s3d.loft(
        "goliath_skull",
        s3d.station(-0.040, 0.155, 0.215, y=-0.135, n=2.3, taper=-0.24),
        s3d.station(0.035,  0.225, 0.275, y=-0.155, n=2.2, taper=-0.26),
        s3d.station(0.115,  0.205, 0.245, y=-0.125, n=2.1, taper=-0.22),
        s3d.station(0.163,  0.135, 0.175, y=-0.095, n=2.0),
    )
    tag_zone(skull, "dorsalChitin")

    # Layered crest hood flaring behind crown
    hood = s3d.loft(
        "goliath_hood",
        s3d.station(0.100, 0.265, 0.165, y=-0.070, n=2.2),
        s3d.station(0.180, 0.215, 0.125, y=-0.055, n=2.1),
    )
    tag_zone(hood, "dorsalChitin")

    # COLOSSAL upturned curved rhinoceros-beetle front horn (2 segments sweeping forward & skyward!)
    horn_base = s3d.cone("rhino_horn_base", 0.088, 0.165, d2=0.048)
    s3d.at(horn_base, y=-0.245, z=0.040, rx=56)
    tag_zone(horn_base, "ventralPlates")

    horn_tip = s3d.cone("rhino_horn_tip", 0.048, 0.165, d2=0.008)
    s3d.at(horn_tip, y=-0.375, z=0.125, rx=16)
    tag_zone(horn_tip, "ventralPlates")

    # Twin short stout brow horns behind the main rhino horn (directly echoes bug_goliath-s204!)
    brow_l = s3d.cone("goliath_brow_horn_l", 0.042, 0.088, d2=0.009)
    s3d.at(brow_l, x=0.052, y=-0.175, z=0.130, rx=14, ry=14)
    tag_zone(brow_l, "ventralPlates")

    brow_r = s3d.cone("goliath_brow_horn_r", 0.042, 0.088, d2=0.009)
    s3d.at(brow_r, x=-0.052, y=-0.175, z=0.130, rx=14, ry=-14)
    tag_zone(brow_r, "ventralPlates")

    # Deep recessed glowing toxic-green predator eyes flanking the horn base
    eye_l = s3d.sphere("goliath_eye_l", 0.042)
    s3d.at(eye_l, x=0.088, y=-0.222, z=0.057)
    tag_zone(eye_l, "emissiveAccents")

    eye_r = s3d.sphere("goliath_eye_r", 0.042)
    s3d.at(eye_r, x=-0.088, y=-0.222, z=0.057)
    tag_zone(eye_r, "emissiveAccents")

    # Heavy downward crushing beetle mandibles
    mand_l = s3d.cone("goliath_mand_l", 0.050, 0.115, d2=0.010)
    s3d.at(mand_l, x=0.058, y=-0.245, z=0.000, rx=156, rz=-14)
    tag_zone(mand_l, "ventralPlates")

    mand_r = s3d.cone("goliath_mand_r", 0.050, 0.115, d2=0.010)
    s3d.at(mand_r, x=-0.058, y=-0.245, z=0.000, rx=156, rz=14)
    tag_zone(mand_r, "ventralPlates")

    root = s3d.group(
        "goliath_head",
        neck_post, skull, hood, horn_base, horn_tip,
        brow_l, brow_r, eye_l, eye_r, mand_l, mand_r,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
