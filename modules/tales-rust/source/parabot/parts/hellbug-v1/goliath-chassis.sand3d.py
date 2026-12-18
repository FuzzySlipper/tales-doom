import sand3d as s3d

PART_META = {
    "id": "goliath-chassis",
    "label": "Rhino-Goliath Layered Beetle Tank Torso",
    "domain": "bug",
    "families": ["biped-bug"],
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
        "massKg": 74.0,
        "exposeWeakpoint": {
            "id": "core_thorax_sac",
            "protectedBySockets": ["carapace_dorsal"],
            "damageMultiplier": 2.4,
            "style": "biolum-sac",
            "localPosition": [0.0, 0.15, 0.36],
            "collider": {"shape": "sphere", "center": [0.0, 0.15, 0.36], "radius": 0.08},
            "vfxTag": "ichor_biolum_burst",
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Glowing radioactive-green inner bio-core torso peeking through the layered plate seams (bug_goliath-s204!)
    glow_core = s3d.loft(
        "goliath_bio_core",
        s3d.station(-0.01, 0.24, 0.21, n=2.2),
        s3d.station(0.14,  0.35, 0.29, y=-0.01, n=2.2),
        s3d.station(0.30,  0.47, 0.36, y=-0.01, n=2.1),
        s3d.station(0.44,  0.39, 0.31, y=0.01, n=2.1),
    )
    tag_zone(glow_core, "emissiveAccents")

    # Dark armored segmented abdomen plates wrapping waist with glowing cracks
    waist_band = s3d.loft(
        "goliath_waist_armor",
        s3d.station(0.01, 0.265, 0.235, n=2.3),
        s3d.station(0.08, 0.295, 0.255, n=2.3),
    )
    tag_zone(waist_band, "ventralPlates")

    # Split left & right armored pectoral beetle-breastplates leaving a glowing green sternum seam!
    pec_l = s3d.loft(
        "goliath_pec_l",
        s3d.station(0.13, 0.175, 0.22, x=0.115, y=-0.075, n=2.3),
        s3d.station(0.26, 0.225, 0.25, x=0.140, y=-0.085, n=2.2),
        s3d.station(0.39, 0.195, 0.22, x=0.125, y=-0.065, n=2.2),
    )
    tag_zone(pec_l, "dorsalChitin")

    pec_r = s3d.loft(
        "goliath_pec_r",
        s3d.station(0.13, 0.175, 0.22, x=-0.115, y=-0.075, n=2.3),
        s3d.station(0.26, 0.225, 0.25, x=-0.140, y=-0.085, n=2.2),
        s3d.station(0.39, 0.195, 0.22, x=-0.125, y=-0.065, n=2.2),
    )
    tag_zone(pec_r, "dorsalChitin")

    # Massive arching hunched beetle pronotum / shoulder mantle dome (directly echoes bug_goliath-s204!)
    mantle = s3d.loft(
        "goliath_pronotum",
        s3d.station(0.28, 0.56, 0.42, y=0.03, n=2.1),
        s3d.station(0.41, 0.54, 0.43, y=0.04, n=2.0),
        s3d.station(0.52, 0.40, 0.36, y=0.05, n=2.0),
        s3d.station(0.57, 0.24, 0.24, y=0.06, n=2.0),
    )
    tag_zone(mantle, "dorsalChitin")

    # Sweeping curved lateral beetle shoulder-mandible fangs flaring off the mantle!
    fang_l = s3d.cone("goliath_mantle_fang_l", 0.065, 0.195, d2=0.010)
    s3d.at(fang_l, x=0.235, y=-0.065, z=0.410, rx=118, ry=32)
    tag_zone(fang_l, "ventralPlates")

    fang_r = s3d.cone("goliath_mantle_fang_r", 0.065, 0.195, d2=0.010)
    s3d.at(fang_r, x=-0.235, y=-0.065, z=0.410, rx=118, ry=-32)
    tag_zone(fang_r, "ventralPlates")

    # Armored slate back hull below dorsal carapace
    back_hull = s3d.loft(
        "goliath_back_hull",
        s3d.station(0.11, 0.36, 0.22, y=0.095, n=2.2),
        s3d.station(0.32, 0.48, 0.28, y=0.115, n=2.1),
    )
    tag_zone(back_hull, "ventralPlates")

    # Heavy shoulder membrane sockets
    sh_l = s3d.cylinder("goliath_sh_l", 0.155, 0.080)
    s3d.at(sh_l, x=0.205, y=0.01, z=0.335, ry=90)
    tag_zone(sh_l, "jointMembrane")

    sh_r = s3d.cylinder("goliath_sh_r", 0.155, 0.080)
    s3d.at(sh_r, x=-0.285, y=0.01, z=0.335, ry=90)
    tag_zone(sh_r, "jointMembrane")

    root = s3d.group(
        "goliath_chassis",
        glow_core, waist_band, pec_l, pec_r, mantle,
        fang_l, fang_r, back_hull, sh_l, sh_r,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, -0.010, 0.420)), "role": "structural", "jointStyle": "socket-condyle", "jointRadiusM": 0.068},
            "shoulder_l": {"frame": s3d.Frame((0.260, 0.01, 0.335)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.072},
            "shoulder_r": {"frame": s3d.Frame((-0.260, 0.01, 0.335)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.072},
            "carapace_dorsal": {"frame": s3d.Frame((0.0, 0.215, 0.385)), "role": "armor"},
        },
    }
