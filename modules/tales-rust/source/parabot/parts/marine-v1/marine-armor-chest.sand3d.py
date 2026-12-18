import sand3d as s3d

PART_META = {
    "id": "marine-armor-chest",
    "label": "Space-Marine Sculpted Breastplate",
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
        "massKg": 7.5,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_heavy",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Contoured wrap-around outer pectoral breastplate (angled chevron silhouette)
    plate_main = s3d.loft(
        "breastplate_shell",
        s3d.station(-0.125, 0.22, 0.055, y=-0.010, n=2.6, taper=-0.12),
        s3d.station(-0.040, 0.33, 0.078, y=-0.022, n=2.6, taper=-0.16),
        s3d.station(0.055, 0.35, 0.072, y=-0.018, n=2.6, taper=-0.14),
        s3d.station(0.105, 0.27, 0.050, y=-0.002, n=2.4),
    )
    tag_zone(plate_main, "primaryArmor")

    # Raised trapezoidal sternum ridge down the center
    sternum = s3d.loft(
        "sternum_crest",
        s3d.station(-0.095, 0.095, 0.042, y=-0.036, n=3.0),
        s3d.station(-0.010, 0.115, 0.052, y=-0.046, n=3.0),
        s3d.station(0.068, 0.088, 0.038, y=-0.038, n=2.8),
    )
    tag_zone(sternum, "secondaryTrim")

    # Twin circular lower-chest intake / armor bosses (directly echoes bot_pointman-s101 concept!)
    boss_l = s3d.cylinder("chest_boss_l", 0.058, 0.032)
    s3d.at(boss_l, x=0.095, y=-0.035, z=-0.058, rx=90, rz=-16)
    tag_zone(boss_l, "frameJoints")

    boss_r = s3d.cylinder("chest_boss_r", 0.058, 0.032)
    s3d.at(boss_r, x=-0.095, y=-0.035, z=-0.058, rx=90, rz=16)
    tag_zone(boss_r, "frameJoints")

    # Angled upper collarbone vent flanges
    vent_l = s3d.chamfer(s3d.wedge("chest_vent_l", 0.085, 0.038, 0.042, top=0.018), 0.005)
    s3d.at(vent_l, x=0.098, y=-0.032, z=0.045, rz=-14)
    tag_zone(vent_l, "secondaryTrim")

    vent_r = s3d.chamfer(s3d.wedge("chest_vent_r", 0.085, 0.038, 0.042, top=0.018), 0.005)
    s3d.at(vent_r, x=-0.098, y=-0.032, z=0.045, rz=14)
    tag_zone(vent_r, "secondaryTrim")

    root = s3d.group(
        "marine_armor_chest",
        plate_main, sternum, boss_l, boss_r, vent_l, vent_r,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
