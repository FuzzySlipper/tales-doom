import sand3d as s3d

PART_META = {
    "id": "bug-biped-foot-l",
    "label": "Chitinous Three-Taloned Beast Foot (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "foot_l",
    "attachTo": "ankle_l",
    "mirrorable": True,
    "facets": 12,
    "passThroughBones": {
        "mixamorig:LeftToeBase": [0.0, -0.08, 0.105],
    },
    "damage": {
        "detachable": False,
        "roleTag": "mobility",
        "armorTier": "heavy",
        "hpRatio": 0.08,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 4.2,
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Ankle hub connecting cleanly to ankle_l at z=0, sole rests at z=-0.085m
    ankle_hub = s3d.cylinder("bug_ankle_hub", 0.096, 0.052)
    s3d.at(ankle_hub, z=-0.036)
    tag_zone(ankle_hub, "jointMembrane")

    # Thick armored clawed beast instep dome
    instep = s3d.loft(
        "bug_foot_instep",
        s3d.station(-0.085, 0.165, 0.215, y=-0.025, n=2.2),
        s3d.station(-0.032, 0.148, 0.185, y=-0.015, n=2.1),
        s3d.station(0.008, 0.115, 0.135, y=-0.005, n=2.0),
    )
    tag_zone(instep, "dorsalChitin")

    # Three splayed forward curved beast talons sitting flush on the z=-0.085 sole plane
    talon_c = s3d.cone("talon_center", 0.052, 0.165, d2=0.012)
    s3d.at(talon_c, y=-0.085, z=-0.058, rx=92)
    tag_zone(talon_c, "ventralPlates")

    talon_l = s3d.cone("talon_outer", 0.048, 0.145, d2=0.011)
    s3d.at(talon_l, x=0.055, y=-0.072, z=-0.060, rx=92, rz=-24)
    tag_zone(talon_l, "ventralPlates")

    talon_r = s3d.cone("talon_inner", 0.048, 0.145, d2=0.011)
    s3d.at(talon_r, x=-0.055, y=-0.072, z=-0.060, rx=92, rz=24)
    tag_zone(talon_r, "ventralPlates")

    # Heavy rear stabilizing dewclaw heel spur
    heel = s3d.cone("talon_heel", 0.052, 0.125, d2=0.014)
    s3d.at(heel, y=0.055, z=-0.060, rx=-92)
    tag_zone(heel, "ventralPlates")

    root = s3d.group("bug_biped_foot_l", ankle_hub, instep, talon_c, talon_l, talon_r, heel)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
