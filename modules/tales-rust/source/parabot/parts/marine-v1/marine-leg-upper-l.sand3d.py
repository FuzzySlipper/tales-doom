import sand3d as s3d

PART_META = {
    "id": "marine-leg-upper-l",
    "label": "Space-Marine Armored Thigh & Knee Guard (L)",
    "domain": "robot",
    "families": ["biped-bot"],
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
        "massKg": 11.0,
        "vfxTag": "sparks_medium",
        "sfxTag": "limb_shear_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "sparking-hydraulic-port",
            "recessedDepthM": 0.018,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Mechanical inner femur shaft bridging hip_l (z=0) -> knee_l (z=-0.43)
    femur = s3d.cylinder("thigh_femur", 0.090, 0.440)
    s3d.at(femur, z=-0.435)
    tag_zone(femur, "frameJoints")

    # Iconic circular outer hip armor ring (signature silhouette detail from bot_pointman-s101!)
    hip_ring = s3d.cylinder("hip_armor_drum", 0.165, 0.052)
    s3d.at(hip_ring, x=0.058, z=-0.035, ry=90)
    tag_zone(hip_ring, "secondaryTrim")

    hip_cap = s3d.cylinder("hip_armor_cap", 0.110, 0.022)
    s3d.at(hip_cap, x=0.102, z=-0.035, ry=90)
    tag_zone(hip_cap, "frameJoints")

    # Muscular tapered sculpted thigh cuisse armor (wide at hip, tapering toward knee)
    cuisse = s3d.loft(
        "thigh_cuisse",
        s3d.station(-0.390, 0.145, 0.165, y=-0.008, n=2.4),
        s3d.station(-0.270, 0.182, 0.210, y=-0.012, n=2.6, taper=-0.10),
        s3d.station(-0.125, 0.198, 0.228, y=-0.006, n=2.6, taper=-0.10),
        s3d.station(-0.040, 0.175, 0.200, y=0.0, n=2.4),
    )
    tag_zone(cuisse, "primaryArmor")

    # Sculpted outer thigh lateral armor plate
    side_plate = s3d.loft(
        "thigh_outer_plate",
        s3d.station(-0.340, 0.048, 0.125, x=0.088, n=2.6),
        s3d.station(-0.180, 0.058, 0.155, x=0.098, n=2.8),
        s3d.station(-0.075, 0.046, 0.130, x=0.088, n=2.6),
    )
    tag_zone(side_plate, "primaryArmor")

    # Rear hamstring hydraulic piston & dark servo housing
    hamstring = s3d.cylinder("thigh_piston", 0.034, 0.30)
    s3d.at(hamstring, y=0.095, z=-0.37)
    tag_zone(hamstring, "frameJoints")

    # Sculpted angular Space-Marine knee poleyn / chevron kneecap guard!
    knee_guard = s3d.loft(
        "knee_poleyn",
        s3d.station(-0.465, 0.095, 0.055, y=-0.095, n=2.4, taper=-0.15),
        s3d.station(-0.410, 0.138, 0.082, y=-0.108, n=2.6, taper=-0.18),
        s3d.station(-0.345, 0.118, 0.064, y=-0.095, n=2.4),
    )
    tag_zone(knee_guard, "secondaryTrim")

    # Exposed circular knee actuator drums on sides for mechanical joint read
    knee_drum = s3d.cylinder("knee_drum", 0.105, 0.165)
    s3d.at(knee_drum, x=-0.0825, z=-0.43, ry=90)
    tag_zone(knee_drum, "frameJoints")

    root = s3d.group(
        "marine_leg_upper_l",
        femur, hip_ring, hip_cap, cuisse, side_plate, hamstring, knee_guard, knee_drum,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "knee_l": {"frame": s3d.Frame((0.0, 0.0, -0.43)), "role": "structural", "jointStyle": "clevis-hinge", "jointRadiusM": 0.058},
        },
    }
