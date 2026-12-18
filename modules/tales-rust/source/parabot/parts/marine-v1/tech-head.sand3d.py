import sand3d as s3d

PART_META = {
    "id": "tech-head",
    "label": "Recon-Engineer Rangefinder Sensor Helmet",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "head",
    "attachTo": "neck",
    "facets": 12,
    "owningBoneLocal": [0.0, 0.06, 0.005],
    "passThroughBones": {
        "mixamorig:Neck": [0.0, 0.0, 0.0],
    },
    "damage": {
        "detachable": True,
        "roleTag": "sensor",
        "armorTier": "medium",
        "hpRatio": 0.14,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 4.4,
        "vfxTag": "sparks_small",
        "sfxTag": "metal_snap_small",
        "stumpCap": {
            "kind": "procedural",
            "style": "sheared-conduit-servo",
            "recessedDepthM": 0.015,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    neck_post = s3d.cylinder("tech_neck_post", 0.080, 0.062)
    s3d.at(neck_post, z=-0.008)
    tag_zone(neck_post, "frameJoints")

    # Angular faceted recon-engineer helmet (sleek aerodynamic forward beak)
    helm = s3d.loft(
        "tech_helmet_shell",
        s3d.station(0.032, 0.142, 0.180, y=-0.006, n=2.6),
        s3d.station(0.095, 0.175, 0.220, y=-0.015, n=2.8, taper=-0.16),
        s3d.station(0.155, 0.172, 0.212, y=-0.008, n=2.6, taper=-0.16),
        s3d.station(0.202, 0.135, 0.168, y=0.008, n=2.4),
        s3d.station(0.222, 0.075, 0.105, y=0.018, n=2.2),
    )
    tag_zone(helm, "primaryArmor")

    # Swept forward visor sun-shield peak
    peak = s3d.loft(
        "tech_visor_peak",
        s3d.station(0.142, 0.165, 0.092, y=-0.085, n=2.8, taper=-0.24),
        s3d.station(0.172, 0.148, 0.082, y=-0.075, n=2.6, taper=-0.22),
    )
    tag_zone(peak, "secondaryTrim")

    # Narrow glowing tactical recon slit visor
    visor = s3d.loft(
        "tech_visor_slit",
        s3d.station(0.105, 0.138, 0.082, y=-0.088, n=2.6, taper=-0.22),
        s3d.station(0.138, 0.145, 0.085, y=-0.086, n=2.6, taper=-0.22),
    )
    tag_zone(visor, "emissiveOptics")

    # Asymmetric protruding monocular laser targeting rangefinder pod on right eye!
    rf_housing = s3d.cylinder("tech_rangefinder_tube", 0.048, 0.085)
    s3d.at(rf_housing, x=-0.058, y=-0.078, z=0.120, rx=90)
    tag_zone(rf_housing, "secondaryTrim")

    rf_lens = s3d.cylinder("tech_rangefinder_lens", 0.032, 0.018)
    s3d.at(rf_lens, x=-0.058, y=-0.156, z=0.120, rx=90)
    tag_zone(rf_lens, "emissiveOptics")

    # Angular respirator chin vent
    chin = s3d.loft(
        "tech_chin_vent",
        s3d.station(0.045, 0.105, 0.078, y=-0.082, n=2.8, taper=-0.20),
        s3d.station(0.098, 0.130, 0.085, y=-0.078, n=2.8, taper=-0.18),
    )
    tag_zone(chin, "secondaryTrim")

    # Side headset comms modules + dual whip antennas
    ear_l = s3d.chamfer(s3d.box("tech_ear_l", 0.030, 0.082, 0.068), 0.006)
    s3d.at(ear_l, x=0.092, y=0.005, z=0.112)
    tag_zone(ear_l, "frameJoints")

    ear_r = s3d.chamfer(s3d.box("tech_ear_r", 0.030, 0.082, 0.068), 0.006)
    s3d.at(ear_r, x=-0.092, y=0.005, z=0.112)
    tag_zone(ear_r, "frameJoints")

    ant_l = s3d.cone("tech_ant_l", 0.012, 0.125, d2=0.006)
    s3d.at(ant_l, x=0.096, y=0.025, z=0.145, rx=12)
    tag_zone(ant_l, "frameJoints")

    root = s3d.group(
        "tech_head",
        neck_post, helm, peak, visor, rf_housing, rf_lens,
        chin, ear_l, ear_r, ant_l,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
