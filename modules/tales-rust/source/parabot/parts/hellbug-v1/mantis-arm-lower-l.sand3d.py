import sand3d as s3d

PART_META = {
    "id": "mantis-arm-lower-l",
    "label": "Acid-Mantis Serrated Scythe Forearm (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "arm_lower_l",
    "attachTo": "elbow_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "medium",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 5.0,
        "vfxTag": "chitin_shatter_small",
        "sfxTag": "chitin_crack_medium",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.014,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    core = s3d.cylinder("mantis_forearm_core", 0.056, 0.280)
    s3d.at(core, x=-0.008, ry=90)
    tag_zone(core, "jointMembrane")

    # Sweeping flattened wicked armored mantis-blade forearm housing (bug_mantis-s203!)
    housing = s3d.loft(
        "mantis_blade_housing",
        s3d.station(0.015, 0.105, 0.088, n=2.4),
        s3d.station(0.115, 0.165, 0.115, x=-0.018, n=2.4),
        s3d.station(0.225, 0.185, 0.110, x=-0.025, n=2.4),
        s3d.station(0.268, 0.135, 0.085, x=-0.015, n=2.2),
    )
    s3d.at(housing, ry=90)
    tag_zone(housing, "dorsalChitin")

    # Serrated under-forearm acid-dripping venom edge ridge (glowing acid-green!)
    venom_edge = s3d.loft(
        "mantis_forearm_venom",
        s3d.station(0.055, 0.048, 0.030, x=0.068, n=2.6),
        s3d.station(0.175, 0.068, 0.032, x=0.078, n=2.6),
        s3d.station(0.255, 0.048, 0.028, x=0.065, n=2.4),
    )
    s3d.at(venom_edge, ry=90)
    tag_zone(venom_edge, "emissiveAccents")

    # Swept backward forearm dorsal hooks
    hook_a = s3d.cone("mantis_arm_hook_a", 0.038, 0.115, d2=0.006)
    s3d.at(hook_a, x=0.075, z=0.075, ry=-28)
    tag_zone(hook_a, "ventralPlates")

    hook_b = s3d.cone("mantis_arm_hook_b", 0.036, 0.105, d2=0.006)
    s3d.at(hook_b, x=0.175, z=0.082, ry=-20)
    tag_zone(hook_b, "ventralPlates")

    root = s3d.group("mantis_arm_lower_l", core, housing, venom_edge, hook_a, hook_b)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "wrist_l": {"frame": s3d.Frame((0.27, 0.0, 0.0)), "role": "structural", "jointStyle": "socket-condyle", "jointRadiusM": 0.040},
        },
    }
