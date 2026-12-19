import sand3d as s3d

PART_META = {
    "id": "zbot-rifleman-head",
    "label": "Corrupted UAC Security Helmet",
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
        "massKg": 4.2,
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

    neck_post = s3d.cylinder("zbot_r_neck", 0.088, 0.058)
    s3d.at(neck_post, z=-0.008)
    tag_zone(neck_post, "frameJoints")

    # Rounded security dome with slightly hunched brow
    dome = s3d.loft(
        "zbot_r_dome",
        s3d.station(0.022, 0.168, 0.198, y=-0.008, n=2.6),
        s3d.station(0.092, 0.195, 0.222, y=-0.014, n=2.6),
        s3d.station(0.162, 0.175, 0.205, y=-0.006, n=2.4),
        s3d.station(0.202, 0.125, 0.150, y=0.004, n=2.2),
    )
    tag_zone(dome, "primaryArmor")

    # Shattered dark visor plate
    visor_dark = s3d.chamfer(s3d.box("zbot_r_visor_dark", 0.132, 0.032, 0.058), 0.006)
    s3d.at(visor_dark, y=-0.106, z=0.102)
    tag_zone(visor_dark, "frameJoints")

    # Single flickering toxic-green corrupted optic on left side of visor (echoes s301!)
    optic = s3d.sphere("zbot_r_optic_glow", 0.028)
    s3d.at(optic, x=0.036, y=-0.118, z=0.104)
    tag_zone(optic, "emissiveOptics")

    # Small erupting dorsal chitin horns breaking out of the helmet crown
    horn_l = s3d.cone("zbot_r_horn_l", 0.022, 0.095)
    s3d.at(horn_l, x=0.055, y=0.018, z=0.205, rx=22, ry=24)
    tag_zone(horn_l, "secondaryTrim")

    horn_r = s3d.cone("zbot_r_horn_r", 0.018, 0.078)
    s3d.at(horn_r, x=-0.048, y=0.025, z=0.198, rx=26, ry=-20)
    tag_zone(horn_r, "secondaryTrim")

    root = s3d.group("zbot_rifleman_head", neck_post, dome, visor_dark, optic, horn_l, horn_r)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
