import sand3d as s3d

PART_META = {
    "id": "medic-pauldron-l",
    "label": "Trauma-Medic Rounded Rescue Pauldron (L)",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "pauldron_l",
    "attachTo": "pauldron_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "medium",
        "hpRatio": 0.12,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 4.2,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_medium",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Smooth rounded ergonomic rescue dome pauldron (bot_medic_tech-s103!)
    shell = s3d.loft(
        "medic_pauldron_shell",
        s3d.station(-0.040, 0.205, 0.235, x=0.022, n=2.1),
        s3d.station(0.018, 0.215, 0.245, x=0.012, n=2.0),
        s3d.station(0.075, 0.175, 0.205, x=-0.008, n=2.0),
        s3d.station(0.112, 0.105, 0.125, x=-0.022, n=2.0),
    )
    s3d.at(shell, x=0.016, z=-0.016, ry=20)
    tag_zone(shell, "primaryArmor")

    # Ceramic-white lower rescue trim stripe
    trim = s3d.loft(
        "medic_pauldron_trim",
        s3d.station(-0.050, 0.216, 0.246, x=0.026, n=2.2),
        s3d.station(-0.018, 0.212, 0.242, x=0.020, n=2.2),
    )
    s3d.at(trim, x=0.016, z=-0.016, ry=20)
    tag_zone(trim, "secondaryTrim")

    # Twin circular front sensor/floodlight blisters (echoes bot_medic_tech-s103!)
    lamp_a = s3d.cylinder("medic_lamp_a", 0.036, 0.024)
    s3d.at(lamp_a, x=0.042, y=-0.105, z=0.012, rx=90, ry=15)
    tag_zone(lamp_a, "secondaryTrim")

    lamp_b = s3d.cylinder("medic_lamp_b", 0.028, 0.024)
    s3d.at(lamp_b, x=0.078, y=-0.095, z=0.002, rx=90, ry=20)
    tag_zone(lamp_b, "secondaryTrim")

    mount_lug = s3d.cylinder("medic_pauldron_mount", 0.072, 0.055)
    s3d.at(mount_lug, z=-0.035)
    tag_zone(mount_lug, "frameJoints")

    root = s3d.group("medic_pauldron_l", shell, trim, lamp_a, lamp_b, mount_lug)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
