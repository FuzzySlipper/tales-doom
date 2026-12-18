import sand3d as s3d

PART_META = {
    "id": "skitter-thorax",
    "label": "Hell-Skitter Horned Chitin Thorax",
    "domain": "bug",
    "families": ["hexapod-bug"],
    "slot": "thorax",
    "attachTo": None,
    "facets": 12,
    "damage": {
        "detachable": False,
        "roleTag": "chassis",
        "armorTier": "medium",
        "hpRatio": 0.42,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 24.0,
        "exposeWeakpoint": {
            "id": "core_thorax_sac",
            "protectedBySockets": ["carapace_dorsal"],
            "damageMultiplier": 2.4,
            "style": "biolum-sac",
            "localPosition": [0.0, 0.11, 0.0],
            "collider": {"shape": "sphere", "center": [0.0, 0.11, 0.0], "radius": 0.075},
            "vfxTag": "ichor_biolum_burst",
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Sculpted arched predatory demon-bug sternum & ribbed carapace (zero box!)
    sternum = s3d.loft(
        "skitter_sternum",
        s3d.station(-0.075, 0.19, 0.28, n=2.4),
        s3d.station(-0.025, 0.28, 0.36, n=2.2),
        s3d.station(0.035, 0.30, 0.37, n=2.2),
        s3d.station(0.085, 0.24, 0.30, n=2.0),
    )
    tag_zone(sternum, "ventralPlates")

    # Overlapping arched dorsal chitin shoulder-plates hugging thorax flanks
    dorsal = s3d.loft(
        "skitter_dorsal_base",
        s3d.station(0.015, 0.31, 0.38, n=2.2),
        s3d.station(0.075, 0.28, 0.35, n=2.1),
        s3d.station(0.115, 0.19, 0.25, n=2.0),
    )
    tag_zone(dorsal, "dorsalChitin")

    # Glowing radioactive-green bioluminescent core sac nestled inside thorax!
    sac = s3d.dome("skitter_biolum_sac", 0.16, 0.075)
    s3d.at(sac, z=0.075, scale=(0.90, 1.28, 1.0))
    tag_zone(sac, "emissiveAccents")

    # Ventral glowing green ichor gland visible between front legs (echoes bug_skitter-s201!)
    belly_sac = s3d.sphere("skitter_belly_sac", 0.115)
    s3d.at(belly_sac, y=-0.02, z=-0.055, scale=(0.9, 1.2, 0.7))
    tag_zone(belly_sac, "emissiveAccents")

    # Swept demonic lateral chitin flank spikes & armored coxa socket collars
    extras = []
    for sx in (1.0, -1.0):
        for idx, yb in enumerate((-0.11, 0.0, 0.11)):
            c = s3d.cylinder(f"coxa_cup_{idx}_{'l' if sx > 0 else 'r'}", 0.074, 0.048)
            s3d.at(c, x=sx * 0.132, y=yb, z=-0.02, ry=sx * 90)
            tag_zone(c, "jointMembrane")
            extras.append(c)
        # Curved upward shoulder horns flanking neck
        sp = s3d.cone(f"thorax_spike_{'l' if sx > 0 else 'r'}", 0.044, 0.125, d2=0.008)
        s3d.at(sp, x=sx * 0.135, y=-0.08, z=0.065, rx=28, ry=sx * 36)
        tag_zone(sp, "ventralPlates")
        extras.append(sp)

    root = s3d.group("skitter_thorax", sternum, dorsal, sac, belly_sac, *extras)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, -0.18, 0.01)), "role": "structural", "jointStyle": "socket-condyle", "jointRadiusM": 0.052},
            "thorax_back": {"frame": s3d.Frame((0.0, 0.17, 0.01)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.068},
            "pedipalp_l": {"frame": s3d.Frame((0.10, -0.15, -0.02)), "role": "weapon", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.038},
            "pedipalp_r": {"frame": s3d.Frame((-0.10, -0.15, -0.02)), "role": "weapon", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.038},
            "leg_01_hip_l": {"frame": s3d.Frame((0.14, -0.11, -0.02)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.042},
            "leg_01_hip_r": {"frame": s3d.Frame((-0.14, -0.11, -0.02)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.042},
            "leg_02_hip_l": {"frame": s3d.Frame((0.15, 0.0, -0.02)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.042},
            "leg_02_hip_r": {"frame": s3d.Frame((-0.15, 0.0, -0.02)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.042},
            "leg_03_hip_l": {"frame": s3d.Frame((0.14, 0.11, -0.02)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.042},
            "leg_03_hip_r": {"frame": s3d.Frame((-0.14, 0.11, -0.02)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.042},
            "carapace_dorsal": {"frame": s3d.Frame((0.0, 0.0, 0.125)), "role": "armor"},
            "wing_mount_l": {"frame": s3d.Frame((0.08, 0.04, 0.10)), "role": "hardpoint", "jointStyle": "socket-condyle", "jointRadiusM": 0.03},
            "wing_mount_r": {"frame": s3d.Frame((-0.08, 0.04, 0.10)), "role": "hardpoint", "jointStyle": "socket-condyle", "jointRadiusM": 0.03},
        },
    }
