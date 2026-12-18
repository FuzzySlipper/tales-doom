import sand3d as s3d

PART_META = {
    "id": "heavy-chassis",
    "label": "Juggernaut Siege Mech Chassis",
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
        "hpRatio": 0.48,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 62.0,
        "exposeWeakpoint": {
            "id": "core_chest",
            "protectedBySockets": ["armor_chest_front"],
            "damageMultiplier": 2.5,
            "style": "reactor-core",
            "localPosition": [0.0, 0.0, 0.14],
            "collider": {"shape": "sphere", "center": [0.0, 0.0, 0.14], "radius": 0.07},
            "vfxTag": "plasma_core_crit",
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Heavy dark industrial abdomen column with armored ribbed hydraulic cage
    abdomen = s3d.loft(
        "heavy_abdomen",
        s3d.station(-0.01, 0.23, 0.19, n=2.4),
        s3d.station(0.06, 0.26, 0.22, n=2.6),
        s3d.station(0.13, 0.32, 0.25, n=2.8),
    )
    tag_zone(abdomen, "frameJoints")

    # Twin heavy front waist hydraulic rams
    ram_l = s3d.cylinder("waist_ram_l", 0.036, 0.16)
    s3d.at(ram_l, x=0.105, y=-0.088, z=0.005, ry=-12)
    tag_zone(ram_l, "frameJoints")

    ram_r = s3d.cylinder("waist_ram_r", 0.036, 0.16)
    s3d.at(ram_r, x=-0.105, y=-0.088, z=0.005, ry=12)
    tag_zone(ram_r, "frameJoints")

    # Massive barrel-chested juggernaut siege hull (much broader & deeper than Pointman!)
    chest = s3d.loft(
        "heavy_hull",
        s3d.station(0.10, 0.34, 0.26, y=-0.01, n=2.4, taper=-0.10),
        s3d.station(0.19, 0.46, 0.35, y=-0.018, n=2.4, taper=-0.12),
        s3d.station(0.31, 0.52, 0.38, y=-0.012, n=2.3, taper=-0.10),
        s3d.station(0.41, 0.48, 0.34, y=0.004, n=2.2),
        s3d.station(0.47, 0.38, 0.28, y=0.015, n=2.2),
    )
    tag_zone(chest, "primaryArmor")

    # Iconic massive hunched horseshoe roll-cage collar swallowing the head (bot_heavy-s102!)
    roll_collar = s3d.tube("siege_roll_collar", 0.335, 0.215, 0.095)
    s3d.at(roll_collar, y=0.012, z=0.415)
    tag_zone(roll_collar, "primaryArmor")

    collar_trim = s3d.torus("siege_collar_bevel", 0.278, 0.038)
    s3d.at(collar_trim, y=0.012, z=0.502)
    tag_zone(collar_trim, "secondaryTrim")

    # Twin heavy top-shoulder armored intake bunkers (signature bot_heavy-s102 silhouette!)
    bunker_l = s3d.loft(
        "shoulder_bunker_l",
        s3d.station(0.425, 0.135, 0.165, x=0.175, y=0.045, n=2.6),
        s3d.station(0.515, 0.125, 0.145, x=0.172, y=0.052, n=2.6),
        s3d.station(0.545, 0.095, 0.115, x=0.168, y=0.055, n=2.4),
    )
    tag_zone(bunker_l, "secondaryTrim")

    bunker_r = s3d.loft(
        "shoulder_bunker_r",
        s3d.station(0.425, 0.135, 0.165, x=-0.175, y=0.045, n=2.6),
        s3d.station(0.515, 0.125, 0.145, x=-0.172, y=0.052, n=2.6),
        s3d.station(0.545, 0.095, 0.115, x=-0.168, y=0.055, n=2.4),
    )
    tag_zone(bunker_r, "secondaryTrim")

    # Massive industrial dorsal generator drum pack
    gen_pack = s3d.loft(
        "heavy_generator_pack",
        s3d.station(0.14, 0.30, 0.14, y=0.185, n=2.6),
        s3d.station(0.30, 0.34, 0.17, y=0.205, n=2.6),
        s3d.station(0.44, 0.29, 0.14, y=0.185, n=2.4),
    )
    tag_zone(gen_pack, "secondaryTrim")

    exhaust_l = s3d.cylinder("heavy_exhaust_l", 0.072, 0.18)
    s3d.at(exhaust_l, x=0.115, y=0.245, z=0.25, rx=-10)
    tag_zone(exhaust_l, "frameJoints")

    exhaust_r = s3d.cylinder("heavy_exhaust_r", 0.072, 0.18)
    s3d.at(exhaust_r, x=-0.115, y=0.245, z=0.25, rx=-10)
    tag_zone(exhaust_r, "frameJoints")

    # Wide shoulder actuator drums
    sh_drum_l = s3d.cylinder("heavy_sh_drum_l", 0.155, 0.075)
    s3d.at(sh_drum_l, x=0.195, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_l, "frameJoints")

    sh_drum_r = s3d.cylinder("heavy_sh_drum_r", 0.155, 0.075)
    s3d.at(sh_drum_r, x=-0.270, y=0.01, z=0.335, ry=90)
    tag_zone(sh_drum_r, "frameJoints")

    # Recessed reactor core weakpoint behind glacis plate
    core_housing = s3d.cylinder("heavy_core_bezel", 0.125, 0.032)
    s3d.at(core_housing, y=-0.165, z=0.275, rx=90)
    tag_zone(core_housing, "frameJoints")

    core_cell = s3d.cylinder("heavy_core_glow", 0.080, 0.025)
    s3d.at(core_cell, y=-0.175, z=0.275, rx=90)
    tag_zone(core_cell, "emissiveOptics")

    root = s3d.group(
        "heavy_chassis",
        abdomen, ram_l, ram_r, chest, roll_collar, collar_trim,
        bunker_l, bunker_r, gen_pack, exhaust_l, exhaust_r,
        sh_drum_l, sh_drum_r, core_housing, core_cell,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, -0.012, 0.420)), "role": "structural", "jointStyle": "turret-ring", "jointRadiusM": 0.062},
            "shoulder_l": {"frame": s3d.Frame((0.255, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.068},
            "shoulder_r": {"frame": s3d.Frame((-0.255, 0.01, 0.335)), "role": "structural", "jointStyle": "ball-gimbal", "jointRadiusM": 0.068},
            "armor_chest_front": {"frame": s3d.Frame((0.0, -0.178, 0.275)), "role": "armor"},
            "armor_chest_back": {"frame": s3d.Frame((0.0, 0.27, 0.30)), "role": "armor"},
            "hardpoint_shoulder_l": {"frame": s3d.Frame((0.175, 0.04, 0.54)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.045},
            "hardpoint_shoulder_r": {"frame": s3d.Frame((-0.175, 0.04, 0.54)), "role": "hardpoint", "jointStyle": "turret-ring", "jointRadiusM": 0.045},
        },
    }
