import sand3d as s3d

PART_META = {
    "id": "mantis-arm-upper-l",
    "label": "Acid-Mantis Serrated Upper Arm (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "arm_upper_l",
    "attachTo": "shoulder_l",
    "mirrorable": True,
    "facets": 12,
    "passThroughBones": {
        "mixamorig:LeftShoulder": [-0.09, 0.005, 0.015],
    },
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "medium",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 4.5,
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
    s3d.facets(12)

    core = s3d.cylinder("mantis_arm_core", 0.064, 0.295)
    s3d.at(core, x=-0.008, ry=90)
    tag_zone(core, "jointMembrane")

    # Sleek tapered serrated chitin humerus
    shell = s3d.loft(
        "mantis_bicep",
        s3d.station(0.015, 0.118, 0.135, n=2.2),
        s3d.station(0.135, 0.105, 0.118, n=2.2),
        s3d.station(0.255, 0.092, 0.105, n=2.2),
    )
    s3d.at(shell, ry=90)
    tag_zone(shell, "dorsalChitin")

    # Wicked backward elbow blade spur + shoulder crest spike
    sh_sp = s3d.cone("mantis_sh_spur", 0.040, 0.120, d2=0.006)
    s3d.at(sh_sp, x=0.055, z=0.055, ry=26)
    tag_zone(sh_sp, "ventralPlates")

    el_sp = s3d.cone("mantis_el_spur", 0.036, 0.110, d2=0.006)
    s3d.at(el_sp, x=0.255, y=0.045, z=0.025, rx=-42, ry=-20)
    tag_zone(el_sp, "ventralPlates")

    root = s3d.group("mantis_arm_upper_l", core, shell, sh_sp, el_sp)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "elbow_l": {"frame": s3d.Frame((0.28, 0.0, 0.0)), "role": "structural", "jointStyle": "segmented-membrane-bellows", "jointRadiusM": 0.042},
        },
    }
