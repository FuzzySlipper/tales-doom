import sand3d as s3d

PART_META = {
    "id": "bug-biped-leg-lower-l",
    "label": "Chitinous Spurred Predator Shin (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "leg_lower_l",
    "attachTo": "knee_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "mobility",
        "armorTier": "heavy",
        "hpRatio": 0.16,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 8.8,
        "vfxTag": "chitin_shatter_large",
        "sfxTag": "chitin_crack_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.016,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Dark arthropod membrane tibia shaft bridging knee_l -> ankle_l
    tibia = s3d.cylinder("bug_tibia_core", 0.074, 0.440)
    s3d.at(tibia, z=-0.435)
    tag_zone(tibia, "jointMembrane")

    # Tapered ribbed chitin shin carapace flaring slightly at calf & ankle
    shin = s3d.loft(
        "bug_shin_shell",
        s3d.station(-0.415, 0.155, 0.195, y=-0.012, n=2.2),
        s3d.station(-0.310, 0.145, 0.175, y=0.008, n=2.2),
        s3d.station(-0.165, 0.168, 0.205, y=-0.005, n=2.2, taper=-0.16),
        s3d.station(-0.045, 0.145, 0.175, y=-0.010, n=2.1),
    )
    tag_zone(shin, "dorsalChitin")

    # Swept sharp shin blade ridge along front of leg
    front_ridge = s3d.loft(
        "bug_shin_ridge",
        s3d.station(-0.375, 0.068, 0.048, y=-0.095, n=2.2, taper=-0.22),
        s3d.station(-0.185, 0.088, 0.068, y=-0.112, n=2.2, taper=-0.24),
        s3d.station(-0.055, 0.072, 0.052, y=-0.095, n=2.0),
    )
    tag_zone(front_ridge, "ventralPlates")

    # Curved backward calf/heel raptor spurs (adds fierce beast silhouette!)
    calf_spur = s3d.cone("calf_raptor_spur", 0.042, 0.115, d2=0.007)
    s3d.at(calf_spur, y=0.085, z=-0.155, rx=-52)
    tag_zone(calf_spur, "ventralPlates")

    outer_spur = s3d.cone("shin_outer_spur", 0.036, 0.095, d2=0.007)
    s3d.at(outer_spur, x=0.078, y=0.015, z=-0.245, ry=58)
    tag_zone(outer_spur, "ventralPlates")

    root = s3d.group("bug_biped_leg_lower_l", tibia, shin, front_ridge, calf_spur, outer_spur)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "ankle_l": {"frame": s3d.Frame((0.0, 0.01, -0.43)), "role": "structural", "jointStyle": "socket-condyle", "jointRadiusM": 0.048},
        },
    }
