import sand3d as s3d

PART_META = {
    "id": "skitter-scythe-l",
    "label": "Hell-Skitter Serrated Venom Scythe (L)",
    "domain": "bug",
    "families": ["hexapod-bug"],
    "slot": "forelimb_l",
    "attachTo": "pedipalp_l",
    "mirrorable": True,
    "facets": 10,
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "medium",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 3.5,
        "vfxTag": "chitin_shatter_small",
        "sfxTag": "chitin_crack_medium",
        "stumpCap": {
            "kind": "procedural",
            "style": "sealed-chitin-cup",
            "recessedDepthM": 0.014,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(10)

    # Tapered armored raptorial upper pedipalp extending forward (-Y) and outward (+X)
    arm = s3d.cone("skitter_arm", 0.064, 0.20, d2=0.044)
    s3d.at(arm, x=0.0, y=0.0, z=-0.01, rx=78, rz=18)
    tag_zone(arm, "dorsalChitin")

    # Elbow chitin membrane knuckle & outer spur
    knuckle = s3d.sphere("skitter_knuckle", 0.068)
    s3d.at(knuckle, x=0.058, y=-0.180, z=-0.002)
    tag_zone(knuckle, "jointMembrane")

    elbow_spur = s3d.cone("skitter_elbow_spur", 0.030, 0.072, d2=0.006)
    s3d.at(elbow_spur, x=0.068, y=-0.175, z=0.035, rx=-18, ry=25)
    tag_zone(elbow_spur, "ventralPlates")

    # Curved sweeping serrated raptor blade
    blade = s3d.cone("skitter_blade", 0.072, 0.265, d2=0.008)
    s3d.at(blade, x=0.058, y=-0.168, z=0.036, rx=126, rz=-10, scale=(0.45, 1.0, 1.0))
    tag_zone(blade, "ventralPlates")

    # Glowing venomous green inner cutting edge
    edge = s3d.cone("skitter_venom_edge", 0.022, 0.165, d2=0.006)
    s3d.at(edge, x=0.046, y=-0.222, z=-0.014, rx=126, rz=-10)
    tag_zone(edge, "emissiveAccents")

    root = s3d.group("skitter_scythe_l", arm, knuckle, elbow_spur, blade, edge)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
