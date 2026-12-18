import sand3d as s3d

PART_META = {
    "id": "medic-chassis",
    "label": "Trauma-Response Medic Chassis & Cryo Pack",
    "domain": "robot",
    "families": ["biped-bot"],
    "slot": "chassis",
    "attachTo": "waist",
    "facets": 12,
    "owningBoneLocal": [0.0, 0.25, -0.01],
    "passThroughBones": {
        "mixamorig:Spine": [0.0, 0.06, 0.0],
        "mixamorig:Spine1": [0.0, 0.16, -0.005],
    },
    "damage": {
        "detachable": False,
        "roleTag": "chassis",
        "armorTier": "medium",
        "hpRatio": 0.42,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 44.0,
        "exposeWeakpoint": {
            "id": "core_chest",
            "protectedBySockets": ["armor_chest_front"],
            "damageMultiplier": 2.5,
            "style": "reactor-core",
            "localPosition": [0.0, 0.0, 0.14],
            "collider": {"shape": "sphere", "center": [0.0, 0.0, 0.14], "radius": 0.06},
            "vfxTag": "plasma_core_crit",
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Mechanical articulated waist core
    abdomen = s3d.loft(
        "medic_abdomen",
        s3d.station(-0.01, 0.20, 0.165, n=2.4),
        s3d.station(0.06, 0.22, 0.185, n=2.5),
        s3d.station(0.13, 0.26, 0.205, n=2.6),
    )
    tag_zone(abdomen, "frameJoints")

    # Front horizontal pressurized cryo/med stabilizer cylinder across lower chest (bot_medic_tech-s103!)
    chest_canister = s3d.cylinder("medic_chest_canister", 0.062, 0.20)
    s3d.at(chest_canister, x=-0.10, y=-0.115, z=0.145, ry=90)
    tag_zone(chest_canister, "secondaryTrim")

    # Rounded cobalt-blue search-and-rescue armored cuirass
    chest = s3d.loft(
        "medic_cuirass",
        s3d.station(0.11, 0.29, 0.23, y=-0.01, n=2.3, taper=-0.08),
        s3d.station(0.20, 0.37, 0.28, y=-0.015, n=2.3, taper=-0.10),
        s3d.station(0.31, 0.41, 0.30, y=-0.01, n=2.2, taper=-0.10),
        s3d.station(0.40, 0.37, 0.26, y=0.005, n=2.2),
        s3d.station(0.435, 0.29, 0.22, y=0.015, n=2.0),
    )
    tag_zone(chest, "primaryArmor")

    # Curved protective trauma collar rim
    collar_ring = s3d.tube("medic_collar", 0.242, 0.172, 0.058)
    s3d.at(collar_ring, y=0.006, z=0.410)
    tag_zone(collar_ring, "primaryArmor")

    # Shoulder actuator drums
    sh_drum_l = s3d.cylinder("medic_sh_drum_l", 0.128, 0.062)
    s3d.at(sh_drum_l, x=0.155, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_l, "frameJoints")

    sh_drum_r = s3d.cylinder("medic_sh_drum_r", 0.128, 0.062)
    s3d.at(sh_drum_r, x=-0.217, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_r, "frameJoints")

    # Signature oversized ceramic-white twin-bay Trauma / Cryo-Med Dorsal Pack (bot_medic_tech-s103!)
    med_base = s3d.loft(
        "med_pack_base",
        s3d.station(0.14, 0.26, 0.14, y=0.175, n=2.6),
        s3d.station(0.32, 0.31, 0.17, y=0.205, n=2.6),
        s3d.station(0.49, 0.30, 0.16, y=0.195, n=2.6),
    )
    tag_zone(med_base, "secondaryTrim")

    # Twin raised white cryo-canister pods towering visibly above the shoulders!
    bay_l = s3d.loft(
        "med_bay_l",
        s3d.station(0.32, 0.145, 0.165, x=0.115, y=0.205, n=2.5),
        s3d.station(0.50, 0.152, 0.175, x=0.122, y=0.208, n=2.5),
        s3d.station(0.585, 0.125, 0.145, x=0.115, y=0.195, n=2.4),
    )
    tag_zone(bay_l, "secondaryTrim")

    bay_r = s3d.loft(
        "med_bay_r",
        s3d.station(0.32, 0.145, 0.165, x=-0.115, y=0.205, n=2.5),
        s3d.station(0.50, 0.152, 0.175, x=-0.122, y=0.208, n=2.5),
        s3d.station(0.585, 0.125, 0.145, x=-0.115, y=0.195, n=2.4),
    )
    tag_zone(bay_r, "secondaryTrim")

    # Glowing cyan cryo-status beacon bar across top of med pack
    med_beacon = s3d.chamfer(s3d.box("med_pack_beacon", 0.18, 0.032, 0.030), 0.005)
    s3d.at(med_beacon, y=0.275, z=0.515)
    tag_zone(med_beacon, "emissiveOptics")

    # Side dark supply tubing connecting med pack to torso
    tube_l = s3d.cylinder("med_conduit_l", 0.026, 0.24)
    s3d.at(tube_l, x=0.182, y=0.165, z=0.22, rx=10)
    tag_zone(tube_l, "frameJoints")

    tube_r = s3d.cylinder("med_conduit_r", 0.026, 0.24)
    s3d.at(tube_r, x=-0.182, y=0.165, z=0.22, rx=10)
    tag_zone(tube_r, "frameJoints")

    # Recessed reactor core weakpoint
    core_housing = s3d.cylinder("medic_core_bezel", 0.105, 0.028)
    s3d.at(core_housing, y=-0.132, z=0.275, rx=90)
    tag_zone(core_housing, "frameJoints")

    core_cell = s3d.cylinder("medic_core_glow", 0.068, 0.022)
    s3d.at(core_cell, y=-0.140, z=0.275, rx=90)
    tag_zone(core_cell, "emissiveOptics")

    root = s3d.group(
        "medic_chassis",
        abdomen, chest_canister, chest, collar_ring,
        sh_drum_l, sh_drum_r,
        med_base, bay_l, bay_r, med_beacon, tube_l, tube_r,
        core_housing, core_cell,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, 0.002, 0.420)), "role": "structural", "jointStyle": "turret-ring", "jointRadiusM": 0.055},
            "shoulder_l": {"frame": s3d.Frame((0.205, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.058},
            "shoulder_r": {"frame": s3d.Frame((-0.205, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.058},
            "armor_chest_front": {"frame": s3d.Frame((0.0, -0.140, 0.275)), "role": "armor"},
            "armor_chest_back": {"frame": s3d.Frame((0.0, 0.28, 0.30)), "role": "armor"},
            "hardpoint_shoulder_l": {"frame": s3d.Frame((0.14, 0.02, 0.45)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.04},
            "hardpoint_shoulder_r": {"frame": s3d.Frame((-0.14, 0.02, 0.45)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.04},
        },
    }
