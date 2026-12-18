import sand3d as s3d

PART_META = {
    "id": "medic-head",
    "label": "Trauma-Medic Scanner Dome Helmet",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "head",
    "attachTo": "neck",
    "facets": 14,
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
        "massKg": 4.6,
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
    s3d.facets(14)

    neck_post = s3d.cylinder("medic_neck_post", 0.084, 0.062)
    s3d.at(neck_post, z=-0.008)
    tag_zone(neck_post, "frameJoints")

    # Smooth rounded rescue-bot cranium cowl extending slightly forward (bot_medic_tech-s103!)
    dome_head = s3d.loft(
        "medic_helmet_shell",
        s3d.station(0.032, 0.158, 0.195, y=-0.008, n=2.2),
        s3d.station(0.095, 0.198, 0.235, y=-0.018, n=2.2, taper=-0.12),
        s3d.station(0.160, 0.188, 0.225, y=-0.012, n=2.1, taper=-0.10),
        s3d.station(0.205, 0.145, 0.182, y=0.002, n=2.0),
        s3d.station(0.228, 0.085, 0.115, y=0.012, n=2.0),
    )
    tag_zone(dome_head, "primaryArmor")

    # Ceramic-white dorsal rescue stripe cap over top of helmet
    white_cap = s3d.loft(
        "medic_helmet_cap",
        s3d.station(0.185, 0.082, 0.175, y=0.006, n=2.4),
        s3d.station(0.236, 0.064, 0.132, y=0.012, n=2.2),
    )
    tag_zone(white_cap, "secondaryTrim")

    # Recessed dark face visor housing
    face_plate = s3d.chamfer(s3d.box("medic_face_plate", 0.125, 0.036, 0.068), 0.006)
    s3d.at(face_plate, y=-0.118, z=0.092)
    tag_zone(face_plate, "frameJoints")

    # Main diagnostic readout slit (glowing cyan)
    diag_screen = s3d.chamfer(s3d.box("medic_diag_screen", 0.072, 0.018, 0.034), 0.003)
    s3d.at(diag_screen, x=-0.016, y=-0.132, z=0.106)
    tag_zone(diag_screen, "emissiveOptics")

    # Iconic asymmetric circular glowing cyan optical scanner lens on left/right cheek (bot_medic_tech-s103!)
    scanner_bezel = s3d.cylinder("medic_scanner_bezel", 0.052, 0.030)
    s3d.at(scanner_bezel, x=0.048, y=-0.112, z=0.108, rx=90, rz=-16)
    tag_zone(scanner_bezel, "frameJoints")

    scanner_lens = s3d.cylinder("medic_scanner_lens", 0.032, 0.018)
    s3d.at(scanner_lens, x=0.052, y=-0.124, z=0.108, rx=90, rz=-16)
    tag_zone(scanner_lens, "emissiveOptics")

    # Rounded ear transducer drums
    ear_l = s3d.cylinder("medic_ear_l", 0.076, 0.030)
    s3d.at(ear_l, x=0.088, y=0.004, z=0.112, ry=90)
    tag_zone(ear_l, "secondaryTrim")

    ear_r = s3d.cylinder("medic_ear_r", 0.076, 0.030)
    s3d.at(ear_r, x=-0.118, y=0.004, z=0.112, ry=90)
    tag_zone(ear_r, "secondaryTrim")

    root = s3d.group(
        "medic_head",
        neck_post, dome_head, white_cap, face_plate,
        diag_screen, scanner_bezel, scanner_lens, ear_l, ear_r,
    )
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
