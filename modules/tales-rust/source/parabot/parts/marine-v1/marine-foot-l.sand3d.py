import sand3d as s3d

PART_META = {
    "id": "marine-foot-l",
    "label": "Space-Marine Armored Sabaton Boot (L)",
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
        "hpRatio": 0.08,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 4.2,
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Ankle is at z=0, sole rests flat at z=-0.085m, forward is -Y in Blender (+Z in glTF)
    ankle_collar = s3d.cylinder("boot_ankle_hub", 0.088, 0.045)
    s3d.at(ankle_collar, z=-0.032)
    tag_zone(ankle_collar, "frameJoints")

    # Heavy beveled armored tread sole (wide heel + flared fore-sole)
    sole = s3d.loft(
        "boot_sole",
        s3d.station(-0.085, 0.172, 0.295, y=-0.055, n=2.8, taper=-0.10),
        s3d.station(-0.052, 0.168, 0.285, y=-0.052, n=2.8, taper=-0.10),
    )
    tag_zone(sole, "secondaryTrim")

    # Sculpted curved armored sabaton instep & toe dome (zero flat shoebox!)
    vamp = s3d.loft(
        "boot_vamp",
        s3d.station(-0.055, 0.162, 0.270, y=-0.058, n=2.6, taper=-0.16),
        s3d.station(-0.022, 0.148, 0.215, y=-0.035, n=2.5, taper=-0.14),
        s3d.station(0.005, 0.125, 0.145, y=-0.008, n=2.4),
    )
    tag_zone(vamp, "primaryArmor")

    # Angled armored toe bumper prow + heel stabilizer spur
    toe_prow = s3d.loft(
        "boot_toe_prow",
        s3d.station(-0.075, 0.150, 0.105, y=-0.162, n=2.6, taper=-0.22),
        s3d.station(-0.038, 0.132, 0.085, y=-0.145, n=2.4, taper=-0.18),
    )
    tag_zone(toe_prow, "primaryArmor")

    heel_spur = s3d.chamfer(s3d.wedge("boot_heel_spur", 0.125, 0.075, 0.058, top=0.035), 0.008)
    s3d.at(heel_spur, y=0.082, z=-0.080)
    tag_zone(heel_spur, "secondaryTrim")

    root = s3d.group("marine_foot_l", ankle_collar, sole, vamp, toe_prow, heel_spur)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
