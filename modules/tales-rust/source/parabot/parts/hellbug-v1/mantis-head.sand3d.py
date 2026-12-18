import sand3d as s3d

PART_META = {
    "id": "mantis-head",
    "label": "Acid-Mantis Crowned Predator Skull",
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
        "armorTier": "medium",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 3.8,
        "vfxTag": "chitin_shatter_small",
        "sfxTag": "chitin_crack_small",
        "stumpCap": {
            "kind": "procedural",
            "style": "sealed-chitin-cup",
            "recessedDepthM": 0.014,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    neck_post = s3d.cylinder("mantis_neck", 0.074, 0.068)
    s3d.at(neck_post, z=-0.012)
    tag_zone(neck_post, "jointMembrane")

    # Sharp triangular inverted-wedge predatory mantis-demon head (bug_mantis-s203!)
    skull = s3d.loft(
        "mantis_skull",
        s3d.station(0.010, 0.065, 0.115, y=-0.068, n=2.4, taper=-0.32),
        s3d.station(0.075, 0.145, 0.195, y=-0.048, n=2.2, taper=-0.30),
        s3d.station(0.145, 0.215, 0.225, y=-0.025, n=2.2, taper=-0.28),
        s3d.station(0.195, 0.145, 0.165, y=0.005, n=2.0),
    )
    tag_zone(skull, "dorsalChitin")

    # Iconic sweeping multi-horned demon-mantis crown (4 upward swept horns!)
    horns = []
    horn_specs = [
        (0.055,  0.01, 0.175, -14,  18, 0.038, 0.165),
        (-0.055, 0.01, 0.175, -14, -18, 0.038, 0.165),
        (0.105, -0.01, 0.155, -10,  48, 0.034, 0.145),
        (-0.105,-0.01, 0.155, -10, -48, 0.034, 0.145),
    ]
    for idx, (hx, hy, hz, rx, ry, hd, hh) in enumerate(horn_specs):
        h = s3d.cone(f"mantis_crown_horn_{idx}", hd, hh, d2=0.006)
        s3d.at(h, x=hx, y=hy, z=hz, rx=rx, ry=ry)
        tag_zone(h, "ventralPlates")
        horns.append(h)

    # Slanted predatory glowing compound eyes (amber-orange!)
    eye_l = s3d.sphere("mantis_eye_l", 0.052)
    s3d.at(eye_l, x=0.058, y=-0.125, z=0.112, ry=-24, scale=(1.1, 0.65, 0.58))
    tag_zone(eye_l, "emissiveAccents")

    eye_r = s3d.sphere("mantis_eye_r", 0.052)
    s3d.at(eye_r, x=-0.058, y=-0.125, z=0.112, ry=24, scale=(1.1, 0.65, 0.58))
    tag_zone(eye_r, "emissiveAccents")

    # Secondary lower ocelli eyes
    oc_l = s3d.sphere("mantis_oc_l", 0.024)
    s3d.at(oc_l, x=0.026, y=-0.135, z=0.088)
    tag_zone(oc_l, "emissiveAccents")

    oc_r = s3d.sphere("mantis_oc_r", 0.024)
    s3d.at(oc_r, x=-0.026, y=-0.135, z=0.088)
    tag_zone(oc_r, "emissiveAccents")

    # Wicked downward fangs framing triangular jaw
    fang_l = s3d.cone("mantis_fang_l", 0.032, 0.085, d2=0.006)
    s3d.at(fang_l, x=0.036, y=-0.115, z=0.045, rx=158, rz=-14)
    tag_zone(fang_l, "ventralPlates")

    fang_r = s3d.cone("mantis_fang_r", 0.032, 0.085, d2=0.006)
    s3d.at(fang_r, x=-0.036, y=-0.115, z=0.045, rx=158, rz=14)
    tag_zone(fang_r, "ventralPlates")

    root = s3d.group(
        "mantis_head",
        neck_post, skull, eye_l, eye_r, oc_l, oc_r, fang_l, fang_r, *horns,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
