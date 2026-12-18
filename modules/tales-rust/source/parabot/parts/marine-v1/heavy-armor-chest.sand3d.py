import sand3d as s3d

PART_META = {
    "id": "heavy-armor-chest",
    "label": "Juggernaut Sloped Glacis Breastplate",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "armor_chest_front",
    "attachTo": "armor_chest_front",
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "heavy",
        "hpRatio": 0.22,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 11.5,
        "vfxTag": "armor_plate_blast",
        "sfxTag": "plate_shear_heavy",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Thick curved bulldozer-glacis frontal chest plate (bot_heavy-s102!)
    glacis = s3d.loft(
        "heavy_glacis",
        s3d.station(-0.130, 0.27, 0.068, y=-0.012, n=2.4, taper=-0.14),
        s3d.station(-0.035, 0.40, 0.095, y=-0.028, n=2.4, taper=-0.18),
        s3d.station(0.065, 0.42, 0.088, y=-0.022, n=2.4, taper=-0.16),
        s3d.station(0.118, 0.32, 0.060, y=-0.004, n=2.2),
    )
    tag_zone(glacis, "primaryArmor")

    # Central heavy bolt-on armored hatch badge
    hatch = s3d.chamfer(s3d.box("heavy_chest_hatch", 0.125, 0.042, 0.115), 0.010)
    s3d.at(hatch, y=-0.058, z=-0.035)
    tag_zone(hatch, "secondaryTrim")

    # Angled side louver vents along lower flanks
    louver_l = s3d.chamfer(s3d.box("heavy_louver_l", 0.095, 0.032, 0.055), 0.006)
    s3d.at(louver_l, x=0.132, y=-0.042, z=-0.062, rz=-20)
    tag_zone(louver_l, "frameJoints")

    louver_r = s3d.chamfer(s3d.box("heavy_louver_r", 0.095, 0.032, 0.055), 0.006)
    s3d.at(louver_r, x=-0.132, y=-0.042, z=-0.062, rz=20)
    tag_zone(louver_r, "frameJoints")

    # Upper collar tow-shackle lugs
    lug_l = s3d.cylinder("tow_lug_l", 0.042, 0.036)
    s3d.at(lug_l, x=0.125, y=-0.036, z=0.062, rx=90, rz=-18)
    tag_zone(lug_l, "frameJoints")

    lug_r = s3d.cylinder("tow_lug_r", 0.042, 0.036)
    s3d.at(lug_r, x=-0.125, y=-0.036, z=0.062, rx=90, rz=18)
    tag_zone(lug_r, "frameJoints")

    root = s3d.group("heavy_armor_chest", glacis, hatch, louver_l, louver_r, lug_l, lug_r)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
