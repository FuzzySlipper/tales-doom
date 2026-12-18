import sand3d as s3d

PART_META = {
    "id": "breacher-arm-upper-l",
    "label": "Spined Breacher Brute Upper Arm (L)",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "arm_upper_l",
    "attachTo": "shoulder_l",
    "mirrorable": True,
    "facets": 12,
    "passThroughBones": {
        "mixamorig:LeftShoulder": [-0.09, 0.005, 0.015],
    },
    "damage": {
        "detachable": True,
        "roleTag": "weapon",
        "armorTier": "heavy",
        "hpRatio": 0.16,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 8.0,
        "vfxTag": "chitin_shatter_large",
        "sfxTag": "chitin_crack_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.016,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Dark fibrous insectoid humerus core bridging shoulder_l -> elbow_l
    core = s3d.cylinder("breacher_arm_core", 0.088, 0.285)
    s3d.at(core, x=-0.010, ry=90)
    tag_zone(core, "jointMembrane")

    # Massive bulbous armored chitin shoulder & brute bicep carapace
    shell = s3d.loft(
        "breacher_bicep_shell",
        s3d.station(0.010, 0.195, 0.215, n=2.2),
        s3d.station(0.105, 0.215, 0.230, n=2.1),
        s3d.station(0.215, 0.165, 0.175, n=2.2),
        s3d.station(0.260, 0.125, 0.135, n=2.1),
    )
    s3d.at(shell, ry=90)
    tag_zone(shell, "dorsalChitin")

    # Bold outer conical chitin spikes jutting upward along the shoulder & bicep!
    sp1 = s3d.cone("bicep_spike_1", 0.056, 0.145, d2=0.008)
    s3d.at(sp1, x=0.065, z=0.085, ry=18)
    tag_zone(sp1, "ventralPlates")

    sp2 = s3d.cone("bicep_spike_2", 0.048, 0.125, d2=0.008)
    s3d.at(sp2, x=0.155, z=0.075, ry=28)
    tag_zone(sp2, "ventralPlates")

    # Glowing toxic-green shoulder bio-pustule (directly echoes bug_breacher-s202!)
    glow_nod = s3d.sphere("bicep_glow_node", 0.072)
    s3d.at(glow_nod, x=0.095, y=-0.085, z=0.010)
    tag_zone(glow_nod, "emissiveAccents")

    root = s3d.group("breacher_arm_upper_l", core, shell, sp1, sp2, glow_nod)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "elbow_l": {"frame": s3d.Frame((0.27, 0.0, 0.0)), "role": "structural", "jointStyle": "segmented-membrane-bellows", "jointRadiusM": 0.054},
        },
    }
