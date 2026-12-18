import sand3d as s3d

PART_META = {
    "id": "marine-leg-lower-l",
    "label": "Space-Marine Flared Mech Greave (L)",
    "domain": "robot",
    "families": ["biped-bot"],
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
        "massKg": 9.8,
        "vfxTag": "sparks_medium",
        "sfxTag": "limb_shear_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "sparking-hydraulic-port",
            "recessedDepthM": 0.016,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Dark mechanical shin strut bridging knee_l (z=0) -> ankle_l (z=-0.43)
    strut = s3d.cylinder("shin_strut", 0.076, 0.440)
    s3d.at(strut, z=-0.435)
    tag_zone(strut, "frameJoints")

    # Sculpted heavy Space-Marine greave (strong forward/outer flare, clean stance gap between ankles)
    greave = s3d.loft(
        "shin_greave_bell",
        s3d.station(-0.405, 0.168, 0.215, x=0.008, y=-0.020, n=2.6, taper=-0.12),
        s3d.station(-0.295, 0.172, 0.212, x=0.006, y=-0.014, n=2.6, taper=-0.12),
        s3d.station(-0.150, 0.160, 0.190, x=0.004, y=-0.008, n=2.5, taper=-0.10),
        s3d.station(-0.048, 0.145, 0.165, y=-0.005, n=2.4),
    )
    tag_zone(greave, "primaryArmor")

    # Contoured central front shin crest ridge
    shin_crest = s3d.loft(
        "shin_front_crest",
        s3d.station(-0.385, 0.092, 0.055, y=-0.118, n=2.6, taper=-0.15),
        s3d.station(-0.210, 0.082, 0.052, y=-0.102, n=2.6, taper=-0.15),
        s3d.station(-0.065, 0.074, 0.044, y=-0.088, n=2.4),
    )
    tag_zone(shin_crest, "secondaryTrim")

    # Sculpted rear calf armor cowl + twin hydraulic stabilizer pistons
    calf_cowl = s3d.loft(
        "calf_cowl",
        s3d.station(-0.340, 0.125, 0.080, y=0.095, n=2.6),
        s3d.station(-0.180, 0.148, 0.095, y=0.092, n=2.6),
        s3d.station(-0.080, 0.112, 0.068, y=0.078, n=2.4),
    )
    tag_zone(calf_cowl, "secondaryTrim")

    piston_l = s3d.cylinder("calf_piston_l", 0.028, 0.32)
    s3d.at(piston_l, x=0.042, y=0.095, z=-0.39, rx=5)
    tag_zone(piston_l, "frameJoints")

    piston_r = s3d.cylinder("calf_piston_r", 0.028, 0.32)
    s3d.at(piston_r, x=-0.042, y=0.095, z=-0.39, rx=5)
    tag_zone(piston_r, "frameJoints")

    # Heavy flared lower ankle cuff guard & side ankle bolts
    ankle_cuff = s3d.loft(
        "ankle_cuff",
        s3d.station(-0.418, 0.176, 0.224, x=0.008, y=-0.020, n=2.8),
        s3d.station(-0.382, 0.172, 0.218, x=0.008, y=-0.018, n=2.8),
    )
    tag_zone(ankle_cuff, "secondaryTrim")

    ankle_axle = s3d.cylinder("ankle_bolt", 0.062, 0.186)
    s3d.at(ankle_axle, x=-0.088, y=0.005, z=-0.415, ry=90)
    tag_zone(ankle_axle, "frameJoints")

    root = s3d.group(
        "marine_leg_lower_l",
        strut, greave, shin_crest, calf_cowl, piston_l, piston_r, ankle_cuff, ankle_axle,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "ankle_l": {"frame": s3d.Frame((0.0, 0.01, -0.43)), "role": "structural", "jointStyle": "clevis-hinge", "jointRadiusM": 0.046},
        },
    }
