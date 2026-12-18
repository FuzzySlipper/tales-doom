import sand3d as s3d

PART_META = {
    "id": "marine-arm-lower-l",
    "label": "Space-Marine Armored Vambrace (L)",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "arm_lower_l",
    "attachTo": "elbow_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "heavy",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 5.4,
        "vfxTag": "sparks_medium",
        "sfxTag": "limb_shear_medium",
        "stumpCap": {
            "kind": "procedural",
            "style": "sheared-conduit-servo",
            "recessedDepthM": 0.014,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Dark mechanical inner forearm core bridging elbow -> wrist cleanly
    core = s3d.cylinder("forearm_core", 0.068, 0.268)
    s3d.at(core, x=-0.005, ry=90)
    tag_zone(core, "frameJoints")

    # Flared sculpted Space-Marine gauntlet / vambrace (wider & chunkier toward wrist!)
    vambrace = s3d.loft(
        "forearm_vambrace",
        s3d.station(0.025, 0.115, 0.120, n=2.4),
        s3d.station(0.095, 0.142, 0.148, n=2.6),
        s3d.station(0.195, 0.152, 0.156, n=2.8),
        s3d.station(0.242, 0.132, 0.138, n=2.6),
    )
    s3d.at(vambrace, ry=90)
    tag_zone(vambrace, "primaryArmor")

    # Sleek beveled outer forearm buckler plate hugging the vambrace dorsal-rear edge
    shield = s3d.loft(
        "forearm_buckler",
        s3d.station(0.048, 0.034, 0.105, x=-0.064, y=0.020, n=2.8),
        s3d.station(0.145, 0.042, 0.122, x=-0.072, y=0.022, n=2.8),
        s3d.station(0.228, 0.032, 0.102, x=-0.064, y=0.018, n=2.6),
    )
    s3d.at(shield, ry=90)
    tag_zone(shield, "secondaryTrim")

    # Flared wrist cuff trim ring + side hydraulic conduit
    cuff = s3d.loft(
        "wrist_cuff",
        s3d.station(0.215, 0.148, 0.152, n=2.8),
        s3d.station(0.248, 0.138, 0.142, n=2.8),
    )
    s3d.at(cuff, ry=90)
    tag_zone(cuff, "secondaryTrim")

    conduit = s3d.cylinder("forearm_conduit", 0.024, 0.21)
    s3d.at(conduit, x=0.03, y=0.068, z=0.022, ry=90)
    tag_zone(conduit, "frameJoints")

    # Armored elbow cop guard flaring slightly back over elbow joint
    elbow_cop = s3d.dome("elbow_cop", 0.105, 0.048)
    s3d.at(elbow_cop, x=0.015, y=0.045, rx=-90)
    tag_zone(elbow_cop, "secondaryTrim")

    root = s3d.group("marine_arm_lower_l", core, vambrace, shield, cuff, conduit, elbow_cop)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "wrist_l": {"frame": s3d.Frame((0.26, 0.0, 0.0)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.038},
        },
    }
