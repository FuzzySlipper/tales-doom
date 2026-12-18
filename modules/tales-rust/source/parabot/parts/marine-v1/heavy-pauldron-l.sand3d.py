import sand3d as s3d

PART_META = {
    "id": "heavy-pauldron-l",
    "label": "Juggernaut Vented Dome Pauldron (L)",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "pauldron_l",
    "attachTo": "pauldron_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "heavy",
        "hpRatio": 0.16,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 7.5,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_heavy",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Massive rounded industrial siege dome pauldron (bot_heavy-s102!)
    dome_shell = s3d.loft(
        "heavy_pauldron_dome",
        s3d.station(-0.060, 0.255, 0.285, x=0.030, n=2.4),
        s3d.station(0.015, 0.268, 0.298, x=0.018, n=2.3),
        s3d.station(0.088, 0.228, 0.258, x=-0.008, n=2.2),
        s3d.station(0.135, 0.145, 0.170, x=-0.028, n=2.0),
    )
    s3d.at(dome_shell, x=0.022, z=-0.020, ry=24)
    tag_zone(dome_shell, "primaryArmor")

    # Thick dark steel bumper rim
    rim = s3d.loft(
        "heavy_pauldron_rim",
        s3d.station(-0.072, 0.270, 0.302, x=0.034, n=2.4),
        s3d.station(-0.032, 0.262, 0.294, x=0.026, n=2.4),
    )
    s3d.at(rim, x=0.022, z=-0.020, ry=24)
    tag_zone(rim, "secondaryTrim")

    # Signature circular top intake radiator vent drum (directly echoes bot_heavy-s102!)
    vent_drum = s3d.cylinder("heavy_pauldron_vent", 0.135, 0.036)
    s3d.at(vent_drum, x=0.035, z=0.095, ry=24)
    tag_zone(vent_drum, "frameJoints")

    mount_lug = s3d.cylinder("heavy_pauldron_mount", 0.085, 0.065)
    s3d.at(mount_lug, z=-0.042)
    tag_zone(mount_lug, "frameJoints")

    root = s3d.group("heavy_pauldron_l", dome_shell, rim, vent_drum, mount_lug)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
