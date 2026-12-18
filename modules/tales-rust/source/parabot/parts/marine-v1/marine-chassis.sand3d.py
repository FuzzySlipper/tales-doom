import sand3d as s3d

PART_META = {
    "id": "marine-chassis",
    "label": "Space-Marine Heavy Mech Cuirass",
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
        "armorTier": "heavy",
        "hpRatio": 0.45,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 46.0,
        "exposeWeakpoint": {
            "id": "core_chest",
            "protectedBySockets": ["armor_chest_front"],
            "damageMultiplier": 2.5,
            "style": "reactor-core",
            "localPosition": [0.0, 0.0, 0.14],
            "collider": {"shape": "sphere", "center": [0.0, 0.0, 0.14], "radius": 0.065},
            "vfxTag": "plasma_core_crit",
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # 1. Segmented dark mechanical waist/abdomen column (clear separation from chest cuirass)
    abdomen = s3d.loft(
        "abdomen_core",
        s3d.station(-0.01, 0.21, 0.17, n=2.4),
        s3d.station(0.06, 0.23, 0.19, n=2.6),
        s3d.station(0.13, 0.27, 0.21, n=2.8),
    )
    tag_zone(abdomen, "frameJoints")

    # Ribbed abdominal flex-plates + twin front hydraulic pistons
    ab_rib1 = s3d.loft(
        "ab_rib_low",
        s3d.station(0.025, 0.235, 0.195, y=-0.01, n=2.8),
        s3d.station(0.062, 0.250, 0.205, y=-0.012, n=2.8),
    )
    tag_zone(ab_rib1, "secondaryTrim")

    ab_rib2 = s3d.loft(
        "ab_rib_high",
        s3d.station(0.078, 0.265, 0.215, y=-0.012, n=2.8),
        s3d.station(0.118, 0.290, 0.228, y=-0.015, n=3.0),
    )
    tag_zone(ab_rib2, "secondaryTrim")

    piston_l = s3d.cylinder("ab_piston_l", 0.028, 0.15)
    s3d.at(piston_l, x=0.095, y=-0.075, z=0.005, ry=-10)
    tag_zone(piston_l, "frameJoints")

    piston_r = s3d.cylinder("ab_piston_r", 0.028, 0.15)
    s3d.at(piston_r, x=-0.095, y=-0.075, z=0.005, ry=10)
    tag_zone(piston_r, "frameJoints")

    # 2. Broad, contoured V-tapered Space-Marine mech chest cuirass (rounded octagonal barrel)
    chest = s3d.loft(
        "chest_cuirass",
        s3d.station(0.11, 0.30, 0.23, y=-0.01, n=2.6, taper=-0.10),
        s3d.station(0.19, 0.39, 0.29, y=-0.015, n=2.8, taper=-0.14),
        s3d.station(0.30, 0.44, 0.31, y=-0.01, n=2.6, taper=-0.12),
        s3d.station(0.39, 0.40, 0.27, y=0.005, n=2.4, taper=-0.08),
        s3d.station(0.43, 0.32, 0.23, y=0.015, n=2.2),
    )
    tag_zone(chest, "primaryArmor")

    # Sculpted upper pectoral shoulder-yoke shell wrapping collarbone
    yoke = s3d.loft(
        "chest_yoke",
        s3d.station(0.34, 0.415, 0.285, y=0.005, n=2.6),
        s3d.station(0.415, 0.355, 0.255, y=0.012, n=2.4),
        s3d.station(0.445, 0.285, 0.215, y=0.018, n=2.2),
    )
    tag_zone(yoke, "primaryArmor")

    # Iconic heavy raised Space-Marine horseshoe gorget / armored helmet collar!
    collar_ring = s3d.tube("gorget_ring", 0.258, 0.175, 0.072)
    s3d.at(collar_ring, y=0.008, z=0.412)
    tag_zone(collar_ring, "primaryArmor")

    collar_trim = s3d.torus("gorget_lip", 0.222, 0.028)
    s3d.at(collar_trim, y=0.008, z=0.478)
    tag_zone(collar_trim, "secondaryTrim")

    # Heavy shoulder socket actuator drums protruding cleanly for arm mount
    sh_drum_l = s3d.cylinder("shoulder_drum_l", 0.135, 0.065)
    s3d.at(sh_drum_l, x=0.165, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_l, "frameJoints")

    sh_drum_r = s3d.cylinder("shoulder_drum_r", 0.135, 0.065)
    s3d.at(sh_drum_r, x=-0.230, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_r, "frameJoints")

    # 3. Sculpted dual-pod dorsal power pack (matches concept art silhouette above shoulders!)
    pack_center = s3d.loft(
        "pack_core",
        s3d.station(0.15, 0.22, 0.11, y=0.155, n=2.8),
        s3d.station(0.28, 0.25, 0.13, y=0.175, n=2.8),
        s3d.station(0.42, 0.23, 0.115, y=0.165, n=2.6),
    )
    tag_zone(pack_center, "secondaryTrim")

    # Left & right raised dorsal intake pods peeking slightly behind collar
    pod_l = s3d.loft(
        "pack_pod_l",
        s3d.station(0.22, 0.105, 0.115, x=0.115, y=0.165, n=2.8),
        s3d.station(0.39, 0.115, 0.125, x=0.125, y=0.168, n=2.8),
        s3d.station(0.485, 0.100, 0.105, x=0.118, y=0.158, n=2.6),
    )
    tag_zone(pod_l, "primaryArmor")

    pod_r = s3d.loft(
        "pack_pod_r",
        s3d.station(0.22, 0.105, 0.115, x=-0.115, y=0.165, n=2.8),
        s3d.station(0.39, 0.115, 0.125, x=-0.125, y=0.168, n=2.8),
        s3d.station(0.485, 0.100, 0.105, x=-0.118, y=0.158, n=2.6),
    )
    tag_zone(pod_r, "primaryArmor")

    # Twin angled dorsal thruster nozzles underneath pods
    nozzle_l = s3d.cone("pack_nozzle_l", 0.068, 0.055, d2=0.045)
    s3d.at(nozzle_l, x=0.115, y=0.185, z=0.175, rx=-15)
    tag_zone(nozzle_l, "frameJoints")

    nozzle_r = s3d.cone("pack_nozzle_r", 0.068, 0.055, d2=0.045)
    s3d.at(nozzle_r, x=-0.115, y=0.185, z=0.175, rx=-15)
    tag_zone(nozzle_r, "frameJoints")

    # Dorsal vent louver ridge
    pack_vent = s3d.chamfer(s3d.box("pack_vent", 0.15, 0.032, 0.12), 0.006)
    s3d.at(pack_vent, y=0.228, z=0.23)
    tag_zone(pack_vent, "frameJoints")

    # Recessed reactor core glowing bezel on front (exposed if chest armor is blown off!)
    core_housing = s3d.cylinder("core_bezel", 0.115, 0.028)
    s3d.at(core_housing, y=-0.135, z=0.275, rx=90)
    tag_zone(core_housing, "frameJoints")

    core_cell = s3d.cylinder("core_glow", 0.072, 0.022)
    s3d.at(core_cell, y=-0.143, z=0.275, rx=90)
    tag_zone(core_cell, "emissiveOptics")

    root = s3d.group(
        "marine_chassis",
        abdomen, ab_rib1, ab_rib2, piston_l, piston_r,
        chest, yoke, collar_ring, collar_trim,
        sh_drum_l, sh_drum_r,
        pack_center, pod_l, pod_r, nozzle_l, nozzle_r, pack_vent,
        core_housing, core_cell,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, 0.002, 0.418)), "role": "structural", "jointStyle": "turret-ring", "jointRadiusM": 0.056},
            "shoulder_l": {"frame": s3d.Frame((0.215, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.062},
            "shoulder_r": {"frame": s3d.Frame((-0.215, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.062},
            "armor_chest_front": {"frame": s3d.Frame((0.0, -0.145, 0.275)), "role": "armor"},
            "armor_chest_back": {"frame": s3d.Frame((0.0, 0.23, 0.29)), "role": "armor"},
            "hardpoint_shoulder_l": {"frame": s3d.Frame((0.15, 0.02, 0.45)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.04},
            "hardpoint_shoulder_r": {"frame": s3d.Frame((-0.15, 0.02, 0.45)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.04},
        },
    }
