import sand3d as s3d

PART_META = {
    "id": "goliath-carapace",
    "label": "Rhino-Goliath Overlapping Beetle Tank Shell",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "carapace_dorsal",
    "attachTo": "carapace_dorsal",
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "heavy",
        "hpRatio": 0.26,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 15.0,
        "vfxTag": "chitin_plate_shatter",
        "sfxTag": "chitin_crack_heavy",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Three massive tiered overlapping beetle elytra / tank carapace plates (bug_goliath-s204!)
    tier_top = s3d.loft(
        "goliath_plate_top",
        s3d.station(0.04, 0.44, 0.16, y=0.03, n=2.2),
        s3d.station(0.16, 0.42, 0.15, y=0.01, n=2.1),
        s3d.station(0.24, 0.28, 0.10, y=-0.03, n=2.0),
    )
    tag_zone(tier_top, "dorsalChitin")

    tier_mid = s3d.loft(
        "goliath_plate_mid",
        s3d.station(-0.08, 0.42, 0.17, y=0.045, n=2.2),
        s3d.station(0.06,  0.46, 0.18, y=0.040, n=2.1),
    )
    tag_zone(tier_mid, "ventralPlates")

    tier_low = s3d.loft(
        "goliath_plate_low",
        s3d.station(-0.20, 0.30, 0.12, y=0.025, n=2.2),
        s3d.station(-0.06, 0.38, 0.15, y=0.035, n=2.1),
    )
    tag_zone(tier_low, "dorsalChitin")

    # Center armored dorsal ridge seam
    ridge = s3d.loft(
        "goliath_shell_ridge",
        s3d.station(-0.18, 0.085, 0.065, y=0.115, n=2.4),
        s3d.station(0.02,  0.105, 0.075, y=0.132, n=2.4),
        s3d.station(0.19,  0.085, 0.055, y=0.095, n=2.2),
    )
    tag_zone(ridge, "ventralPlates")

    root = s3d.group("goliath_carapace", tier_top, tier_mid, tier_low, ridge)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
