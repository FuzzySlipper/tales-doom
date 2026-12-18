import sand3d as s3d

PART_META = {
    "id": "tech-pauldron-l",
    "label": "Recon-Engineer Chamfered Rail Pauldron (L)",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "pauldron_l",
    "attachTo": "pauldron_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "light",
        "hpRatio": 0.10,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 3.4,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_medium",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Low-profile angular chamfered recon shoulder guard (sleeker agile silhouette!)
    plate = s3d.loft(
        "tech_pauldron_plate",
        s3d.station(-0.028, 0.175, 0.205, x=0.018, n=3.0),
        s3d.station(0.018, 0.185, 0.215, x=0.008, n=3.0),
        s3d.station(0.062, 0.152, 0.182, x=-0.010, n=2.8),
        s3d.station(0.088, 0.105, 0.130, x=-0.020, n=2.6),
    )
    s3d.at(plate, x=0.014, z=-0.012, ry=18)
    tag_zone(plate, "primaryArmor")

    # Tactical equipment accessory rail bar along outer edge
    rail = s3d.chamfer(s3d.box("tech_pauldron_rail", 0.032, 0.165, 0.030), 0.005)
    s3d.at(rail, x=0.082, z=0.015, ry=18)
    tag_zone(rail, "secondaryTrim")

    # Small recessed telemetry light strip on front shoulder edge
    strip = s3d.chamfer(s3d.box("tech_shoulder_led", 0.052, 0.016, 0.014), 0.003)
    s3d.at(strip, x=0.032, y=-0.095, z=0.028, ry=18)
    tag_zone(strip, "emissiveOptics")

    mount_lug = s3d.cylinder("tech_pauldron_mount", 0.068, 0.052)
    s3d.at(mount_lug, z=-0.032)
    tag_zone(mount_lug, "frameJoints")

    root = s3d.group("tech_pauldron_l", plate, rail, strip, mount_lug)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
