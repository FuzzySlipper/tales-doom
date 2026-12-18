import sand3d as s3d

PART_META = {
    "id": "marine-arm-upper-l",
    "label": "Space-Marine Armored Bicep (L)",
    "domain": "robot",
    "families": ["biped-bot"],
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
        "armorTier": "heavy",
        "hpRatio": 0.16,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 6.8,
        "vfxTag": "sparks_medium",
        "sfxTag": "limb_shear_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "sheared-conduit-servo",
            "recessedDepthM": 0.016,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Dark mechanical inner humerus strut + ball-socket base (clear mechanical separation at joints)
    strut = s3d.cylinder("bicep_strut", 0.078, 0.275)
    s3d.at(strut, x=-0.005, ry=90)
    tag_zone(strut, "frameJoints")

    # Sculpted contoured armored bicep cuff (built along Z then rotated ry=90 along +X)
    bicep_shell = s3d.loft(
        "bicep_armor",
        s3d.station(0.035, 0.132, 0.138, n=2.4),
        s3d.station(0.115, 0.152, 0.158, n=2.5),
        s3d.station(0.205, 0.138, 0.144, n=2.4),
        s3d.station(0.240, 0.112, 0.118, n=2.2),
    )
    s3d.at(bicep_shell, ry=90)
    tag_zone(bicep_shell, "primaryArmor")

    # Outer tricep ridge plate + dark accent strap
    ridge = s3d.loft(
        "bicep_ridge",
        s3d.station(0.055, 0.072, 0.055, x=-0.068, n=2.6),
        s3d.station(0.195, 0.064, 0.050, x=-0.064, n=2.6),
    )
    s3d.at(ridge, ry=90)
    tag_zone(ridge, "secondaryTrim")

    # Circular elbow actuator drum at x=0.265 (flush with bicep/forearm width)
    elbow_drum = s3d.cylinder("elbow_drum", 0.088, 0.092)
    s3d.at(elbow_drum, x=0.265, y=-0.046, rx=90)
    tag_zone(elbow_drum, "frameJoints")

    # Inner hydraulic bicep piston rod
    piston = s3d.cylinder("bicep_piston", 0.026, 0.20)
    s3d.at(piston, x=0.04, y=-0.055, z=-0.045, ry=90)
    tag_zone(piston, "frameJoints")

    root = s3d.group("marine_arm_upper_l", strut, bicep_shell, ridge, elbow_drum, piston)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "elbow_l": {"frame": s3d.Frame((0.27, 0.0, 0.0)), "role": "structural", "jointStyle": "clevis-hinge", "jointRadiusM": 0.048},
            "pauldron_l": {"frame": s3d.Frame((0.055, 0.0, 0.068)), "role": "armor"},
        },
    }
