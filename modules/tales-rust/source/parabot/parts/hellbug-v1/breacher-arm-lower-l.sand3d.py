import sand3d as s3d

PART_META = {
    "id": "breacher-arm-lower-l",
    "label": "Spined Breacher Heavy Forearm (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "arm_lower_l",
    "attachTo": "elbow_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "heavy",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 6.8,
        "vfxTag": "chitin_shatter_large",
        "sfxTag": "chitin_crack_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.015,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    core = s3d.cylinder("breacher_forearm_core", 0.078, 0.270)
    s3d.at(core, x=-0.008, ry=90)
    tag_zone(core, "jointMembrane")

    # Massive flaring crab-shell armored forearm (swells bulky toward the pincer wrist!)
    shell = s3d.loft(
        "breacher_forearm_shell",
        s3d.station(0.018, 0.135, 0.145, n=2.2),
        s3d.station(0.115, 0.175, 0.185, n=2.2),
        s3d.station(0.215, 0.188, 0.195, n=2.2),
        s3d.station(0.255, 0.155, 0.165, n=2.1),
    )
    s3d.at(shell, ry=90)
    tag_zone(shell, "dorsalChitin")

    # Twin conical forearm spikes along outer ridge
    sp1 = s3d.cone("forearm_spike_1", 0.048, 0.125, d2=0.008)
    s3d.at(sp1, x=0.085, z=0.078, ry=14)
    tag_zone(sp1, "ventralPlates")

    sp2 = s3d.cone("forearm_spike_2", 0.046, 0.115, d2=0.008)
    s3d.at(sp2, x=0.185, z=0.082, ry=22)
    tag_zone(sp2, "ventralPlates")

    # Armored circular elbow boss dome
    elbow_boss = s3d.sphere("forearm_elbow_boss", 0.105)
    s3d.at(elbow_boss, x=0.045, y=-0.065, z=0.005)
    tag_zone(elbow_boss, "ventralPlates")

    root = s3d.group("breacher_arm_lower_l", core, shell, sp1, sp2, elbow_boss)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "wrist_l": {"frame": s3d.Frame((0.26, 0.0, 0.0)), "role": "structural", "jointStyle": "socket-condyle", "jointRadiusM": 0.048},
        },
    }
