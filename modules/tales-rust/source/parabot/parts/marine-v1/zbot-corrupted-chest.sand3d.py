import sand3d as s3d

PART_META = {
    "id": "zbot-corrupted-chest",
    "label": "Chitin-Ruptured UAC Breastplate",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "armor_chest_front",
    "attachTo": "armor_chest_front",
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "heavy",
        "hpRatio": 0.18,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 8.0,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_heavy",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Cracked UAC breastplate shell
    plate_main = s3d.loft(
        "zbot_breastplate_shell",
        s3d.station(-0.125, 0.23, 0.058, y=-0.010, n=2.6, taper=-0.12),
        s3d.station(-0.040, 0.34, 0.082, y=-0.024, n=2.6, taper=-0.16),
        s3d.station(0.055, 0.36, 0.076, y=-0.020, n=2.6, taper=-0.14),
        s3d.station(0.108, 0.28, 0.054, y=-0.002, n=2.4),
    )
    tag_zone(plate_main, "primaryArmor")

    # Asymmetric demonic chitin overgrowth erupting across the left pectoral & sternum
    growth = s3d.loft(
        "zbot_chitin_mass",
        s3d.station(-0.085, 0.145, 0.068, x=0.055, y=-0.048, n=2.0),
        s3d.station(0.010, 0.175, 0.084, x=0.068, y=-0.062, n=2.0),
        s3d.station(0.095, 0.120, 0.055, x=0.078, y=-0.042, n=2.0),
    )
    tag_zone(growth, "secondaryTrim")

    # Protruding chitin rib spikes & collar horns
    spur1 = s3d.cone("zbot_chest_spur_1", 0.026, 0.115)
    s3d.at(spur1, x=0.095, y=-0.085, z=0.065, rx=-52, ry=28)
    tag_zone(spur1, "secondaryTrim")

    spur2 = s3d.cone("zbot_chest_spur_2", 0.024, 0.105)
    s3d.at(spur2, x=-0.088, y=-0.072, z=0.075, rx=-44, ry=-26)
    tag_zone(spur2, "secondaryTrim")

    spur3 = s3d.cone("zbot_chest_spur_3", 0.022, 0.095)
    s3d.at(spur3, x=0.035, y=-0.088, z=-0.025, rx=-68, ry=15)
    tag_zone(spur3, "secondaryTrim")

    # Glowing toxic-green spore vents pulsing inside the ruptured chest cavity
    spore_core = s3d.sphere("zbot_chest_spore_core", 0.052)
    s3d.at(spore_core, x=0.052, y=-0.062, z=0.015)
    tag_zone(spore_core, "emissiveOptics")

    spore_low = s3d.sphere("zbot_chest_spore_low", 0.036)
    s3d.at(spore_low, x=-0.018, y=-0.056, z=-0.048)
    tag_zone(spore_low, "emissiveOptics")

    root = s3d.group(
        "zbot_corrupted_chest",
        plate_main, growth, spur1, spur2, spur3, spore_core, spore_low,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
