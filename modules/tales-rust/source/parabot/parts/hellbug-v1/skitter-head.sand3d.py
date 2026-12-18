import sand3d as s3d

PART_META = {
    "id": "skitter-head",
    "label": "Hell-Skitter Horned Demon Skull",
    "domain": "bug",
    "families": ["hexapod-bug"],
    "slot": "head",
    "attachTo": "neck",
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "sensor",
        "armorTier": "medium",
        "hpRatio": 0.15,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 3.8,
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

    # Thick ringed insectoid neck condyle extending forward (-Y in Blender)
    neck_ring = s3d.cylinder("skitter_neck", 0.095, 0.055)
    s3d.at(neck_ring, y=-0.005, rx=90)
    tag_zone(neck_ring, "jointMembrane")

    # Sculpted angular horned chitin demon-bug cranium (echoes bug_skitter-s201!)
    skull = s3d.loft(
        "skitter_skull",
        s3d.station(-0.068, 0.135, 0.155, y=-0.095, n=2.4, taper=-0.22),
        s3d.station(-0.010, 0.205, 0.210, y=-0.105, n=2.2, taper=-0.24),
        s3d.station(0.048, 0.178, 0.185, y=-0.092, n=2.1, taper=-0.22),
        s3d.station(0.088, 0.095, 0.115, y=-0.075, n=2.0),
    )
    tag_zone(skull, "dorsalChitin")

    # Prominent central brow horn ridge
    brow_ridge = s3d.loft(
        "skitter_brow",
        s3d.station(0.032, 0.145, 0.082, y=-0.165, n=2.4, taper=-0.25),
        s3d.station(0.065, 0.105, 0.068, y=-0.145, n=2.2, taper=-0.22),
    )
    tag_zone(brow_ridge, "dorsalChitin")

    # Sweeping curved lateral demon horns (iconic bug_skitter-s201 silhouette!)
    horn_l1 = s3d.cone("demon_horn_l1", 0.046, 0.115, d2=0.022)
    s3d.at(horn_l1, x=0.062, y=-0.085, z=0.045, rx=-12, ry=54)
    tag_zone(horn_l1, "ventralPlates")

    horn_l2 = s3d.cone("demon_horn_l2", 0.022, 0.095, d2=0.006)
    s3d.at(horn_l2, x=0.148, y=-0.065, z=0.105, rx=-20, ry=26)
    tag_zone(horn_l2, "ventralPlates")

    horn_r1 = s3d.cone("demon_horn_r1", 0.046, 0.115, d2=0.022)
    s3d.at(horn_r1, x=-0.062, y=-0.085, z=0.045, rx=-12, ry=-54)
    tag_zone(horn_r1, "ventralPlates")

    horn_r2 = s3d.cone("demon_horn_r2", 0.022, 0.095, d2=0.006)
    s3d.at(horn_r2, x=-0.148, y=-0.065, z=0.105, rx=-20, ry=-26)
    tag_zone(horn_r2, "ventralPlates")

    # Predatory glowing compound eyes recessed beneath brow
    eye_l = s3d.sphere("skitter_eye_l", 0.048)
    s3d.at(eye_l, x=0.064, y=-0.145, z=0.012, scale=(0.8, 1.2, 0.75))
    tag_zone(eye_l, "emissiveAccents")

    eye_r = s3d.sphere("skitter_eye_r", 0.048)
    s3d.at(eye_r, x=-0.064, y=-0.145, z=0.012, scale=(0.8, 1.2, 0.75))
    tag_zone(eye_r, "emissiveAccents")

    # Wicked curved twin raptorial mandibles (2-segment pincer jaws)
    mand_l1 = s3d.cone("mandible_l1", 0.044, 0.085, d2=0.022)
    s3d.at(mand_l1, x=0.056, y=-0.155, z=-0.032, rx=104, rz=-24)
    tag_zone(mand_l1, "ventralPlates")

    mand_l2 = s3d.cone("mandible_l2", 0.022, 0.075, d2=0.006)
    s3d.at(mand_l2, x=0.082, y=-0.228, z=-0.052, rx=108, rz=22)
    tag_zone(mand_l2, "ventralPlates")

    mand_r1 = s3d.cone("mandible_r1", 0.044, 0.085, d2=0.022)
    s3d.at(mand_r1, x=-0.056, y=-0.155, z=-0.032, rx=104, rz=24)
    tag_zone(mand_r1, "ventralPlates")

    mand_r2 = s3d.cone("mandible_r2", 0.022, 0.075, d2=0.006)
    s3d.at(mand_r2, x=-0.082, y=-0.228, z=-0.052, rx=108, rz=-22)
    tag_zone(mand_r2, "ventralPlates")

    root = s3d.group(
        "skitter_head",
        neck_ring, skull, brow_ridge,
        horn_l1, horn_l2, horn_r1, horn_r2,
        eye_l, eye_r,
        mand_l1, mand_l2, mand_r1, mand_r2,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
