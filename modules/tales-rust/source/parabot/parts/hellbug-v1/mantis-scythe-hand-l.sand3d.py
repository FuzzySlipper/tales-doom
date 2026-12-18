import sand3d as s3d

PART_META = {
    "id": "mantis-scythe-hand-l",
    "label": "Acid-Mantis Colossal Venom Scythe Blade (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "hand_l",
    "attachTo": "wrist_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "medium",
        "hpRatio": 0.10,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 3.5,
        "vfxTag": "chitin_shatter_small",
        "sfxTag": "chitin_crack_medium",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.012,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Wrist scythe base socket
    hub = s3d.cylinder("scythe_wrist_hub", 0.072, 0.040)
    s3d.at(hub, x=-0.010, ry=90)
    tag_zone(hub, "jointMembrane")

    # Massive curved sweeping mantis sickle blade extending 0.36m past wrist (bug_mantis-s203!)
    blade_base = s3d.cone("mantis_scythe_base", 0.125, 0.22, d2=0.068)
    s3d.at(blade_base, x=0.015, z=0.005, ry=104, scale=(1.0, 0.36, 1.0))
    tag_zone(blade_base, "dorsalChitin")

    blade_tip = s3d.cone("mantis_scythe_tip", 0.068, 0.22, d2=0.008)
    s3d.at(blade_tip, x=0.222, z=-0.048, ry=128, scale=(1.0, 0.34, 1.0))
    tag_zone(blade_tip, "ventralPlates")

    # Blazing glowing acid-green venomous cutting edge running along the inner sickle curve!
    acid_edge_a = s3d.cone("mantis_acid_a", 0.036, 0.20, d2=0.022)
    s3d.at(acid_edge_a, x=0.035, z=-0.042, ry=104, scale=(1.0, 0.45, 1.0))
    tag_zone(acid_edge_a, "emissiveAccents")

    acid_edge_b = s3d.cone("mantis_acid_b", 0.022, 0.18, d2=0.005)
    s3d.at(acid_edge_b, x=0.225, z=-0.090, ry=128, scale=(1.0, 0.45, 1.0))
    tag_zone(acid_edge_b, "emissiveAccents")

    # Secondary wicked raptorial grasping talon alongside the main scythe
    sub_claw = s3d.cone("mantis_sub_claw", 0.042, 0.145, d2=0.007)
    s3d.at(sub_claw, x=0.045, y=-0.042, z=-0.025, ry=116, rz=14)
    tag_zone(sub_claw, "ventralPlates")

    root = s3d.group(
        "mantis_scythe_hand_l",
        hub, blade_base, blade_tip, acid_edge_a, acid_edge_b, sub_claw,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
