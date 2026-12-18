import sand3d as s3d

PART_META = {
    "id": "marine-pauldron-l",
    "label": "Space-Marine Heavy Curved Pauldron (L)",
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
        "massKg": 5.2,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_medium",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Massive curved multi-faceted Space-Marine shoulder bell (wraps shoulder & upper bicep!)
    bell = s3d.loft(
        "pauldron_bell",
        s3d.station(-0.045, 0.215, 0.245, x=0.025, n=2.8),
        s3d.station(0.010, 0.225, 0.255, x=0.015, n=2.6),
        s3d.station(0.070, 0.195, 0.225, x=-0.005, n=2.4),
        s3d.station(0.112, 0.130, 0.155, x=-0.022, n=2.2),
    )
    s3d.at(bell, x=0.018, z=-0.018, ry=22)
    tag_zone(bell, "primaryArmor")

    # Thick flared lower rim collar trim
    rim = s3d.loft(
        "pauldron_rim",
        s3d.station(-0.056, 0.228, 0.260, x=0.028, n=2.8),
        s3d.station(-0.022, 0.222, 0.252, x=0.022, n=2.8),
    )
    s3d.at(rim, x=0.018, z=-0.018, ry=22)
    tag_zone(rim, "secondaryTrim")

    # Layered upper crest armor plate
    crown = s3d.loft(
        "pauldron_crown",
        s3d.station(0.068, 0.155, 0.185, x=-0.008, n=2.6),
        s3d.station(0.125, 0.105, 0.135, x=-0.024, n=2.4),
    )
    s3d.at(crown, x=0.018, z=-0.018, ry=22)
    tag_zone(crown, "secondaryTrim")

    # Front vent scoop detail (matches bot_pointman-s101 concept!)
    vent = s3d.chamfer(s3d.box("pauldron_vent", 0.080, 0.032, 0.052), 0.006)
    s3d.at(vent, x=0.048, y=-0.108, z=0.015, ry=22)
    tag_zone(vent, "frameJoints")

    # Inner dark mounting bracket connecting into upper arm socket
    mount_lug = s3d.cylinder("pauldron_mount", 0.075, 0.055)
    s3d.at(mount_lug, z=-0.035)
    tag_zone(mount_lug, "frameJoints")

    root = s3d.group("marine_pauldron_l", bell, rim, crown, vent, mount_lug)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
