import sand3d as s3d

PART_META = {
    "id": "breacher-head",
    "label": "Spined Breacher Horned Brute Skull",
    "domain": "bug",
    "families": ["biped-bug"],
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
        "massKg": 5.8,
        "vfxTag": "chitin_shatter_small",
        "sfxTag": "chitin_crack_small",
        "stumpCap": {
            "kind": "procedural",
            "style": "sealed-chitin-cup",
            "recessedDepthM": 0.015,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Thick crouched brute neck condyle reaching forward from upright neck bone
    neck_post = s3d.cylinder("breacher_neck", 0.098, 0.115)
    s3d.at(neck_post, y=-0.015, z=-0.015, rx=48)
    tag_zone(neck_post, "jointMembrane")

    # Armored forward-jutting skull cowl with sweeping brow crest (bug_breacher-s202!)
    skull = s3d.loft(
        "breacher_skull",
        s3d.station(-0.045, 0.145, 0.175, y=-0.115, n=2.4, taper=-0.26),
        s3d.station(0.025,  0.215, 0.235, y=-0.125, n=2.2, taper=-0.26),
        s3d.station(0.105,  0.195, 0.215, y=-0.105, n=2.1, taper=-0.22),
        s3d.station(0.155,  0.115, 0.145, y=-0.075, n=2.0),
    )
    tag_zone(skull, "dorsalChitin")

    # Sweeping curved bull-demon horns curling outward & downward from brow!
    horn_l1 = s3d.cone("breacher_horn_l1", 0.054, 0.115, d2=0.028)
    s3d.at(horn_l1, x=0.068, y=-0.155, z=0.075, rx=30, ry=65)
    tag_zone(horn_l1, "ventralPlates")

    horn_l2 = s3d.cone("breacher_horn_l2", 0.028, 0.095, d2=0.008)
    s3d.at(horn_l2, x=0.165, y=-0.195, z=0.072, rx=75, ry=105)
    tag_zone(horn_l2, "ventralPlates")

    horn_r1 = s3d.cone("breacher_horn_r1", 0.054, 0.115, d2=0.028)
    s3d.at(horn_r1, x=-0.068, y=-0.155, z=0.075, rx=30, ry=-65)
    tag_zone(horn_r1, "ventralPlates")

    horn_r2 = s3d.cone("breacher_horn_r2", 0.028, 0.095, d2=0.008)
    s3d.at(horn_r2, x=-0.165, y=-0.195, z=0.072, rx=75, ry=-105)
    tag_zone(horn_r2, "ventralPlates")

    # Sunken glowing toxic-green predator eyes & jagged lower mandible fangs
    eye_l = s3d.sphere("breacher_eye_l", 0.044)
    s3d.at(eye_l, x=0.058, y=-0.218, z=0.042)
    tag_zone(eye_l, "emissiveAccents")

    eye_r = s3d.sphere("breacher_eye_r", 0.044)
    s3d.at(eye_r, x=-0.058, y=-0.218, z=0.042)
    tag_zone(eye_r, "emissiveAccents")

    fang_l = s3d.cone("breacher_fang_l", 0.042, 0.095, d2=0.009)
    s3d.at(fang_l, x=0.052, y=-0.215, z=-0.005, rx=148, rz=-16)
    tag_zone(fang_l, "ventralPlates")

    fang_r = s3d.cone("breacher_fang_r", 0.042, 0.095, d2=0.009)
    s3d.at(fang_r, x=-0.052, y=-0.215, z=-0.005, rx=148, rz=16)
    tag_zone(fang_r, "ventralPlates")

    root = s3d.group(
        "breacher_head",
        neck_post, skull, horn_l1, horn_l2, horn_r1, horn_r2,
        eye_l, eye_r, fang_l, fang_r,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
