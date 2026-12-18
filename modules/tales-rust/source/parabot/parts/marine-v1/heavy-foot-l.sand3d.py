import sand3d as s3d

PART_META = {
    "id": "heavy-foot-l",
    "label": "Juggernaut Splayed Siege Claw Foot (L)",
    "domain": "robot",
    "families": ["biped-bot"],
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
        "hpRatio": 0.10,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 6.5,
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Heavy circular ankle turret hub connecting cleanly to ankle_l at z=0
    ankle_hub = s3d.cylinder("heavy_ankle_hub", 0.108, 0.055)
    s3d.at(ankle_hub, z=-0.035)
    tag_zone(ankle_hub, "frameJoints")

    # Wide industrial armored foot chassis block
    chassis = s3d.loft(
        "heavy_foot_chassis",
        s3d.station(-0.085, 0.195, 0.255, y=-0.025, n=2.6),
        s3d.station(-0.035, 0.175, 0.220, y=-0.015, n=2.4),
        s3d.station(0.008, 0.135, 0.155, y=-0.005, n=2.2),
    )
    tag_zone(chassis, "secondaryTrim")

    # Twin splayed heavy front stabilizer toe claws (signature bot_heavy-s102 silhouette!)
    toe_l = s3d.loft(
        "heavy_toe_l",
        s3d.station(-0.085, 0.090, 0.135, x=0.058, y=-0.135, n=2.6, taper=-0.18),
        s3d.station(-0.042, 0.072, 0.105, x=0.050, y=-0.115, n=2.4, taper=-0.16),
    )
    tag_zone(toe_l, "primaryArmor")

    toe_r = s3d.loft(
        "heavy_toe_r",
        s3d.station(-0.085, 0.090, 0.135, x=-0.058, y=-0.135, n=2.6, taper=-0.18),
        s3d.station(-0.042, 0.072, 0.105, x=-0.050, y=-0.115, n=2.4, taper=-0.16),
    )
    tag_zone(toe_r, "primaryArmor")

    # Heavy rear stabilizer heel claw
    heel_claw = s3d.loft(
        "heavy_heel_claw",
        s3d.station(-0.085, 0.145, 0.105, y=0.115, n=2.6),
        s3d.station(-0.040, 0.118, 0.082, y=0.095, n=2.4),
    )
    tag_zone(heel_claw, "secondaryTrim")

    root = s3d.group("heavy_foot_l", ankle_hub, chassis, toe_l, toe_r, heel_claw)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
