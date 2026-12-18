import sand3d as s3d

PART_META = {
    "id": "breacher-claw-l",
    "label": "Spined Breacher Heavy Crusher Pincer (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "hand_l",
    "attachTo": "wrist_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "heavy",
        "hpRatio": 0.10,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 4.2,
        "vfxTag": "chitin_shatter_small",
        "sfxTag": "chitin_crack_medium",
        "stumpCap": {
            "kind": "procedural",
            "style": "sealed-chitin-cup",
            "recessedDepthM": 0.012,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Massive thick armored crab-claw crusher base connecting cleanly into wrist_l
    hub = s3d.cylinder("claw_wrist_hub", 0.088, 0.045)
    s3d.at(hub, x=-0.010, ry=90)
    tag_zone(hub, "jointMembrane")

    palm = s3d.loft(
        "claw_palm_carapace",
        s3d.station(0.015, 0.115, 0.135, n=2.2),
        s3d.station(0.075, 0.145, 0.165, n=2.1),
        s3d.station(0.125, 0.115, 0.135, n=2.1),
    )
    s3d.at(palm, ry=90)
    tag_zone(palm, "dorsalChitin")

    # Huge sweeping upper curved sickle-pincer jaw (2-segment curving hook like bug_breacher-s202!)
    upper_a = s3d.cone("pincer_upper_a", 0.075, 0.135, d2=0.044)
    s3d.at(upper_a, x=0.105, y=0.035, z=0.020, ry=88, rz=-14)
    tag_zone(upper_a, "dorsalChitin")

    upper_b = s3d.cone("pincer_upper_b", 0.044, 0.125, d2=0.008)
    s3d.at(upper_b, x=0.228, y=0.005, z=0.012, ry=108, rz=-56)
    tag_zone(upper_b, "ventralPlates")

    # Opposing thick lower serrated crusher thumb claw
    lower_a = s3d.cone("pincer_lower_a", 0.064, 0.110, d2=0.036)
    s3d.at(lower_a, x=0.095, y=-0.045, z=-0.018, ry=98, rz=22)
    tag_zone(lower_a, "dorsalChitin")

    lower_b = s3d.cone("pincer_lower_b", 0.036, 0.095, d2=0.008)
    s3d.at(lower_b, x=0.195, y=-0.010, z=-0.025, ry=92, rz=52)
    tag_zone(lower_b, "ventralPlates")

    root = s3d.group("breacher_claw_l", hub, palm, upper_a, upper_b, lower_a, lower_b)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
