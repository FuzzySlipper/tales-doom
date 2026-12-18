import sand3d as s3d

PART_META = {
    "id": "bug-biped-leg-upper-l",
    "label": "Chitinous Spined Predator Thigh (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "leg_upper_l",
    "attachTo": "hip_l",
    "mirrorable": True,
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "mobility",
        "armorTier": "heavy",
        "hpRatio": 0.18,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 10.0,
        "vfxTag": "chitin_shatter_large",
        "sfxTag": "chitin_crack_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.018,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Dark fibrous arthropod membrane femur bridging hip_l -> knee_l cleanly
    femur = s3d.cylinder("bug_femur_core", 0.088, 0.440)
    s3d.at(femur, z=-0.435)
    tag_zone(femur, "jointMembrane")

    # Muscular organic curved insectoid thigh carapace (bulges forward & outward!)
    shell = s3d.loft(
        "bug_thigh_shell",
        s3d.station(-0.405, 0.135, 0.165, y=-0.012, n=2.2),
        s3d.station(-0.275, 0.195, 0.235, x=0.014, y=-0.022, n=2.1, taper=-0.16),
        s3d.station(-0.125, 0.215, 0.245, x=0.018, y=-0.012, n=2.1, taper=-0.14),
        s3d.station(-0.030, 0.175, 0.195, x=0.008, y=0.0, n=2.0),
    )
    tag_zone(shell, "dorsalChitin")

    # Sculpted curved chitin knee-crest & forward knee talon
    knee_crest = s3d.loft(
        "bug_knee_crest",
        s3d.station(-0.460, 0.085, 0.062, y=-0.098, n=2.2, taper=-0.22),
        s3d.station(-0.395, 0.138, 0.095, y=-0.118, n=2.2, taper=-0.22),
        s3d.station(-0.335, 0.105, 0.065, y=-0.098, n=2.0),
    )
    tag_zone(knee_crest, "ventralPlates")

    # Outer thigh chitin spurs (2 swept-up organic spikes)
    sp1 = s3d.cone("thigh_spur_hi", 0.044, 0.105, d2=0.007)
    s3d.at(sp1, x=0.095, y=-0.01, z=-0.145, ry=55)
    tag_zone(sp1, "ventralPlates")

    sp2 = s3d.cone("thigh_spur_lo", 0.038, 0.090, d2=0.007)
    s3d.at(sp2, x=0.088, y=-0.015, z=-0.265, ry=62)
    tag_zone(sp2, "ventralPlates")

    # Glowing toxic-green bioluminescent sac peeking along outer thigh seam
    glow_nod = s3d.sphere("thigh_glow_node", 0.056)
    s3d.at(glow_nod, x=0.072, y=-0.055, z=-0.205)
    tag_zone(glow_nod, "emissiveAccents")

    root = s3d.group("bug_biped_leg_upper_l", femur, shell, knee_crest, sp1, sp2, glow_nod)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "knee_l": {"frame": s3d.Frame((0.0, 0.0, -0.43)), "role": "structural", "jointStyle": "segmented-membrane-bellows", "jointRadiusM": 0.058},
        },
    }
