import sand3d as s3d

PART_META = {
    "id": "zbot-chitin-pauldron-l",
    "label": "Chitin-Infested Spiked Pauldron (L)",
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
        "hpRatio": 0.14,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 5.8,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_medium",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Bulky corrupted shoulder bell with heavy organic chitin thickening
    bell = s3d.loft(
        "zbot_pauldron_bell",
        s3d.station(-0.050, 0.230, 0.265, x=0.028, n=2.6),
        s3d.station(0.012, 0.245, 0.278, x=0.018, n=2.4),
        s3d.station(0.075, 0.210, 0.240, x=-0.004, n=2.3),
        s3d.station(0.122, 0.138, 0.165, x=-0.022, n=2.1),
    )
    s3d.at(bell, x=0.020, z=-0.018, ry=22)
    tag_zone(bell, "secondaryTrim")

    # Ruptured outer chitinous crest shell
    crust = s3d.loft(
        "zbot_pauldron_crust",
        s3d.station(-0.040, 0.200, 0.225, x=0.055, n=2.2),
        s3d.station(0.035, 0.215, 0.235, x=0.050, n=2.2),
        s3d.station(0.095, 0.145, 0.175, x=0.020, n=2.0),
    )
    s3d.at(crust, x=0.022, z=-0.012, ry=24)
    tag_zone(crust, "secondaryTrim")

    # 4 jagged curved demonic chitin horns erupting upward & outward from the shoulder
    horn1 = s3d.cone("zbot_horn_top", 0.038, 0.185)
    s3d.at(horn1, x=0.055, y=-0.010, z=0.145, rx=-10, ry=28)
    tag_zone(horn1, "secondaryTrim")

    horn2 = s3d.cone("zbot_horn_out", 0.034, 0.175)
    s3d.at(horn2, x=0.145, y=0.015, z=0.065, rx=14, ry=64)
    tag_zone(horn2, "secondaryTrim")

    horn3 = s3d.cone("zbot_horn_rear", 0.030, 0.155)
    s3d.at(horn3, x=0.095, y=0.088, z=0.110, rx=38, ry=42)
    tag_zone(horn3, "secondaryTrim")

    horn4 = s3d.cone("zbot_horn_front", 0.026, 0.130)
    s3d.at(horn4, x=0.115, y=-0.080, z=0.035, rx=-34, ry=54)
    tag_zone(horn4, "secondaryTrim")

    # Glowing toxic-green spore blisters bursting through the cracked pauldron seam
    spore1 = s3d.sphere("zbot_spore_front", 0.044)
    s3d.at(spore1, x=0.088, y=-0.095, z=0.028)
    tag_zone(spore1, "emissiveOptics")

    spore2 = s3d.sphere("zbot_spore_side", 0.038)
    s3d.at(spore2, x=0.132, y=0.010, z=-0.012)
    tag_zone(spore2, "emissiveOptics")

    mount_lug = s3d.cylinder("zbot_pauldron_mount", 0.075, 0.055)
    s3d.at(mount_lug, z=-0.035)
    tag_zone(mount_lug, "frameJoints")

    root = s3d.group(
        "zbot_chitin_pauldron_l",
        bell, crust, horn1, horn2, horn3, horn4, spore1, spore2, mount_lug,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
