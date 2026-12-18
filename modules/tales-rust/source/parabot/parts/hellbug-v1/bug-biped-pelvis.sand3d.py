import sand3d as s3d

PART_META = {
    "id": "bug-biped-pelvis",
    "label": "Chitinous Demon-Bug Segmented Pelvis",
    "domain": "bug",
    "families": ["biped-bug"],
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
        "massKg": 18.0,
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Organic tapered insectoid chitin pelvic carapace (narrow downward keel, ribbed belt)
    core = s3d.loft(
        "bug_pelvis_hull",
        s3d.station(-0.145, 0.068, 0.125, y=-0.015, n=2.2, taper=-0.22),
        s3d.station(-0.075, 0.185, 0.205, y=-0.012, n=2.2, taper=-0.16),
        s3d.station(0.015, 0.275, 0.235, y=-0.005, n=2.3, taper=-0.12),
        s3d.station(0.078, 0.235, 0.200, y=0.0, n=2.2),
    )
    tag_zone(core, "dorsalChitin")

    # Pointed ventral chitin codpiece keel curving downward
    keel = s3d.cone("bug_pelvis_keel", 0.095, 0.145, d2=0.014)
    s3d.at(keel, y=-0.068, z=-0.065, rx=165)
    tag_zone(keel, "ventralPlates")

    # Glowing toxic-green bio-sac nodule nestled in lower belly pelvis!
    belly_glow = s3d.sphere("bug_pelvis_glow", 0.088)
    s3d.at(belly_glow, y=-0.085, z=0.015, scale=(0.9, 0.65, 1.1))
    tag_zone(belly_glow, "emissiveAccents")

    # Organic dark chitin membrane hip condyles & waist bellows collar
    axle = s3d.cylinder("bug_hip_membrane", 0.078, 0.26)
    s3d.at(axle, x=-0.130, z=-0.04, ry=90)
    tag_zone(axle, "jointMembrane")

    waist_ring = s3d.cylinder("bug_waist_membrane", 0.155, 0.042)
    s3d.at(waist_ring, z=0.055)
    tag_zone(waist_ring, "jointMembrane")

    # Overlapping hip carapace crests flanking both hips
    crest_l = s3d.loft(
        "hip_chitin_l",
        s3d.station(-0.065, 0.052, 0.155, x=0.135, n=2.2),
        s3d.station(0.025, 0.062, 0.185, x=0.142, n=2.2),
        s3d.station(0.068, 0.036, 0.125, x=0.122, n=2.0),
    )
    tag_zone(crest_l, "ventralPlates")

    crest_r = s3d.loft(
        "hip_chitin_r",
        s3d.station(-0.065, 0.052, 0.155, x=-0.135, n=2.2),
        s3d.station(0.025, 0.062, 0.185, x=-0.142, n=2.2),
        s3d.station(0.068, 0.036, 0.125, x=-0.122, n=2.0),
    )
    tag_zone(crest_r, "ventralPlates")

    # Short pointed rear insectoid tailbone ridge
    tail_nub = s3d.cone("bug_tail_nub", 0.095, 0.135, d2=0.018)
    s3d.at(tail_nub, y=0.095, z=-0.045, rx=-120)
    tag_zone(tail_nub, "dorsalChitin")

    root = s3d.group(
        "bug_biped_pelvis",
        core, keel, belly_glow, axle, waist_ring, crest_l, crest_r, tail_nub,
    )
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "waist": {"frame": s3d.Frame((0.0, 0.0, 0.08)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.072},
            "hip_l": {"frame": s3d.Frame((0.125, 0.0, -0.04)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.060},
            "hip_r": {"frame": s3d.Frame((-0.125, 0.0, -0.04)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.060},
            "thorax_back": {"frame": s3d.Frame((0.0, 0.12, -0.02)), "role": "hardpoint", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.055},
        },
    }
