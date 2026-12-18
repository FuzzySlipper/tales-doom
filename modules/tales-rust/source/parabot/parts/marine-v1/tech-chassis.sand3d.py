import sand3d as s3d

PART_META = {
    "id": "tech-chassis",
    "label": "Recon-Engineer Chassis & Comms Radar Pack",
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
        "massKg": 40.0,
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

    # Nimble articulated engineer abdomen with dual side conduit pistons
    abdomen = s3d.loft(
        "tech_abdomen",
        s3d.station(-0.01, 0.195, 0.16, n=2.4),
        s3d.station(0.06, 0.215, 0.18, n=2.6),
        s3d.station(0.13, 0.255, 0.20, n=2.8),
    )
    tag_zone(abdomen, "frameJoints")

    piston_l = s3d.cylinder("tech_piston_l", 0.024, 0.15)
    s3d.at(piston_l, x=0.088, y=-0.070, z=0.005, ry=-10)
    tag_zone(piston_l, "frameJoints")

    piston_r = s3d.cylinder("tech_piston_r", 0.024, 0.15)
    s3d.at(piston_r, x=-0.088, y=-0.070, z=0.005, ry=10)
    tag_zone(piston_r, "frameJoints")

    # Angular faceted Mars recon-engineer cuirass (trimmer waist, crisp faceted upper chest)
    chest = s3d.loft(
        "tech_cuirass",
        s3d.station(0.11, 0.28, 0.22, y=-0.01, n=2.8, taper=-0.10),
        s3d.station(0.20, 0.36, 0.27, y=-0.014, n=3.0, taper=-0.14),
        s3d.station(0.31, 0.40, 0.28, y=-0.01, n=2.8, taper=-0.12),
        s3d.station(0.40, 0.36, 0.25, y=0.005, n=2.6),
        s3d.station(0.435, 0.28, 0.21, y=0.015, n=2.4),
    )
    tag_zone(chest, "primaryArmor")

    # Low tactical collar frame
    collar_ring = s3d.tube("tech_collar", 0.228, 0.168, 0.048)
    s3d.at(collar_ring, y=0.006, z=0.415)
    tag_zone(collar_ring, "secondaryTrim")

    sh_drum_l = s3d.cylinder("tech_sh_drum_l", 0.122, 0.060)
    s3d.at(sh_drum_l, x=0.155, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_l, "frameJoints")

    sh_drum_r = s3d.cylinder("tech_sh_drum_r", 0.122, 0.060)
    s3d.at(sh_drum_r, x=-0.215, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_r, "frameJoints")

    # Asymmetric Tactical Engineer Drone-Dock & Radar-Dish Backpack!
    pack_core = s3d.loft(
        "tech_pack_core",
        s3d.station(0.15, 0.24, 0.12, y=0.165, n=3.0),
        s3d.station(0.31, 0.26, 0.14, y=0.182, n=3.0),
        s3d.station(0.44, 0.23, 0.12, y=0.168, n=2.8),
    )
    tag_zone(pack_core, "secondaryTrim")

    # Left shoulder angled octagonal comms radar dish + emitter cone (unmistakable Tech silhouette!)
    dish_arm = s3d.cylinder("radar_boom", 0.028, 0.155)
    s3d.at(dish_arm, x=0.125, y=0.165, z=0.415, ry=16, rx=-10)
    tag_zone(dish_arm, "frameJoints")

    dish_plate = s3d.cone("radar_dish", 0.155, 0.036, d2=0.055)
    s3d.at(dish_plate, x=0.158, y=0.135, z=0.560, rx=72, rz=-18)
    tag_zone(dish_plate, "primaryArmor")

    dish_tip = s3d.cylinder("radar_emitter", 0.022, 0.048)
    s3d.at(dish_tip, x=0.154, y=0.105, z=0.568, rx=72, rz=-18)
    tag_zone(dish_tip, "emissiveOptics")

    # Right shoulder tall dual-telemetry repeater mast & power cell battery pod
    cell_pod = s3d.loft(
        "tech_battery_pod",
        s3d.station(0.24, 0.095, 0.115, x=-0.122, y=0.175, n=2.8),
        s3d.station(0.45, 0.092, 0.112, x=-0.122, y=0.172, n=2.8),
    )
    tag_zone(cell_pod, "primaryArmor")

    mast_a = s3d.cone("tech_mast_tall", 0.016, 0.24, d2=0.008)
    s3d.at(mast_a, x=-0.135, y=0.175, z=0.445)
    tag_zone(mast_a, "frameJoints")

    mast_b = s3d.cone("tech_mast_short", 0.014, 0.145, d2=0.008)
    s3d.at(mast_b, x=-0.100, y=0.185, z=0.445)
    tag_zone(mast_b, "frameJoints")

    # Recessed reactor core weakpoint
    core_housing = s3d.cylinder("tech_core_bezel", 0.105, 0.028)
    s3d.at(core_housing, y=-0.128, z=0.275, rx=90)
    tag_zone(core_housing, "frameJoints")

    core_cell = s3d.cylinder("tech_core_glow", 0.068, 0.022)
    s3d.at(core_cell, y=-0.136, z=0.275, rx=90)
    tag_zone(core_cell, "emissiveOptics")

    root = s3d.group(
        "tech_chassis",
        abdomen, piston_l, piston_r, chest, collar_ring,
        sh_drum_l, sh_drum_r,
        pack_core, dish_arm, dish_plate, dish_tip,
        cell_pod, mast_a, mast_b,
        core_housing, core_cell,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, 0.002, 0.422)), "role": "structural", "jointStyle": "turret-ring", "jointRadiusM": 0.054},
            "shoulder_l": {"frame": s3d.Frame((0.205, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.056},
            "shoulder_r": {"frame": s3d.Frame((-0.205, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.056},
            "armor_chest_front": {"frame": s3d.Frame((0.0, -0.136, 0.275)), "role": "armor"},
            "armor_chest_back": {"frame": s3d.Frame((0.0, 0.24, 0.30)), "role": "armor"},
            "hardpoint_shoulder_l": {"frame": s3d.Frame((0.14, 0.02, 0.45)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.04},
            "hardpoint_shoulder_r": {"frame": s3d.Frame((-0.14, 0.02, 0.45)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.04},
        },
    }
