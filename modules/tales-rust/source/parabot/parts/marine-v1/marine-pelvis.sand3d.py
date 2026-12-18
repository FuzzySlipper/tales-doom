import sand3d as s3d

PART_META = {
    "id": "marine-pelvis",
    "label": "Space-Marine Armored Pelvis",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "pelvis",
    "attachTo": None,
    "facets": 12,
    "damage": {
        "detachable": False,
        "roleTag": "chassis",
        "armorTier": "heavy",
        "hpRatio": 0.25,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 20.0,
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Sculpted V-tapered armored codpiece / pelvic hull (zero box silhouette)
    pelvis_hull = s3d.loft(
        "pelvis_hull",
        s3d.station(-0.125, 0.085, 0.14, y=-0.01, n=2.4),
        s3d.station(-0.075, 0.165, 0.20, y=-0.015, n=2.8, taper=-0.12),
        s3d.station(0.015, 0.27, 0.22, y=-0.005, n=3.0, taper=-0.08),
        s3d.station(0.070, 0.25, 0.20, y=0.0, n=2.8),
    )
    tag_zone(pelvis_hull, "primaryArmor")

    # Contoured front codpiece shield ridge
    codpiece = s3d.loft(
        "pelvis_codpiece",
        s3d.station(-0.130, 0.068, 0.06, y=-0.075, n=2.4),
        s3d.station(-0.055, 0.115, 0.075, y=-0.095, n=3.0),
        s3d.station(0.035, 0.130, 0.065, y=-0.092, n=3.2),
    )
    tag_zone(codpiece, "secondaryTrim")

    # Small recessed amber pelvic telemetry indicator (concept art detail)
    belt_led = s3d.chamfer(s3d.box("pelvis_led", 0.044, 0.016, 0.018), 0.003)
    s3d.at(belt_led, y=-0.128, z=-0.028)
    tag_zone(belt_led, "emissiveOptics")

    # Segmented armored waist belt ring
    belt = s3d.loft(
        "pelvis_belt",
        s3d.station(0.025, 0.285, 0.228, n=3.2),
        s3d.station(0.062, 0.275, 0.218, n=3.0),
    )
    tag_zone(belt, "secondaryTrim")

    # Rear lower-back armored bustle plate
    rear_skirt = s3d.loft(
        "pelvis_rear_skirt",
        s3d.station(-0.085, 0.19, 0.055, y=0.095, n=2.8),
        s3d.station(0.030, 0.24, 0.065, y=0.092, n=3.0),
    )
    tag_zone(rear_skirt, "primaryArmor")

    # Mechanical hip axle + recessed circular hip actuator drums (clear chunk separation)
    axle = s3d.cylinder("hip_axle", 0.072, 0.25)
    s3d.at(axle, x=-0.125, z=-0.04, ry=90)
    tag_zone(axle, "frameJoints")

    hip_drum_l = s3d.cylinder("hip_drum_l", 0.115, 0.042)
    s3d.at(hip_drum_l, x=0.088, z=-0.04, ry=90)
    tag_zone(hip_drum_l, "frameJoints")

    hip_drum_r = s3d.cylinder("hip_drum_r", 0.115, 0.042)
    s3d.at(hip_drum_r, x=-0.130, z=-0.04, ry=90)
    tag_zone(hip_drum_r, "frameJoints")

    # Sleek angled side hip-flank armor plates hugging the hip drums cleanly
    tasset_l = s3d.loft(
        "hip_tasset_l",
        s3d.station(-0.075, 0.038, 0.145, x=0.132, n=2.6),
        s3d.station(0.015, 0.044, 0.165, x=0.136, n=2.8),
        s3d.station(0.048, 0.032, 0.135, x=0.124, n=2.6),
    )
    tag_zone(tasset_l, "primaryArmor")

    tasset_r = s3d.loft(
        "hip_tasset_r",
        s3d.station(-0.075, 0.038, 0.145, x=-0.132, n=2.6),
        s3d.station(0.015, 0.044, 0.165, x=-0.136, n=2.8),
        s3d.station(0.048, 0.032, 0.135, x=-0.124, n=2.6),
    )
    tag_zone(tasset_r, "primaryArmor")

    # Waist turret gimbal collar connecting cleanly into torso abdomen
    waist_ring = s3d.cylinder("waist_collar", 0.165, 0.038)
    s3d.at(waist_ring, z=0.055)
    tag_zone(waist_ring, "frameJoints")

    root = s3d.group(
        "marine_pelvis",
        pelvis_hull, codpiece, belt_led, belt, rear_skirt,
        axle, hip_drum_l, hip_drum_r, tasset_l, tasset_r, waist_ring,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "waist": {"frame": s3d.Frame((0.0, 0.0, 0.08)), "role": "structural", "jointStyle": "corrugated-sleeve", "jointRadiusM": 0.072},
            "hip_l": {"frame": s3d.Frame((0.125, 0.0, -0.04)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.058},
            "hip_r": {"frame": s3d.Frame((-0.125, 0.0, -0.04)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.058},
        },
    }
