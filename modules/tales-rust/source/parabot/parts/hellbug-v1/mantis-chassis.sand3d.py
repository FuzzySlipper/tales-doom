import sand3d as s3d

PART_META = {
    "id": "mantis-chassis",
    "label": "Acid-Mantis Spined Predator Thorax",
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
        "armorTier": "medium",
        "hpRatio": 0.42,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 32.0,
        "exposeWeakpoint": {
            "id": "core_thorax_sac",
            "protectedBySockets": ["carapace_dorsal"],
            "damageMultiplier": 2.4,
            "style": "biolum-sac",
            "localPosition": [0.0, 0.10, 0.30],
            "collider": {"shape": "sphere", "center": [0.0, 0.10, 0.30], "radius": 0.065},
            "vfxTag": "ichor_biolum_burst",
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Lean wasp-waisted segmented predatory ribcage expanding into wicked V-spined shoulders!
    torso = s3d.loft(
        "mantis_ribcage",
        s3d.station(-0.01, 0.155, 0.145, n=2.2),
        s3d.station(0.10,  0.175, 0.165, y=-0.010, n=2.2),
        s3d.station(0.24,  0.295, 0.245, y=-0.015, n=2.2, taper=-0.16),
        s3d.station(0.36,  0.375, 0.275, y=-0.008, n=2.2, taper=-0.16),
        s3d.station(0.44,  0.265, 0.215, y=0.012, n=2.0),
    )
    tag_zone(torso, "dorsalChitin")

    # Stacked serrated ventral rib-plates down front torso (directly echoes bug_mantis-s203!)
    ribs = []
    for idx, (rz, rw) in enumerate(((0.08, 0.17), (0.14, 0.19), (0.20, 0.23), (0.27, 0.28), (0.34, 0.31))):
        rib = s3d.loft(
            f"mantis_rib_{idx}",
            s3d.station(rz, rw, 0.055, y=-0.085 - idx * 0.008, n=2.4, taper=-0.20),
            s3d.station(rz + 0.032, rw * 0.92, 0.048, y=-0.082 - idx * 0.008, n=2.4, taper=-0.20),
        )
        tag_zone(rib, "ventralPlates")
        ribs.append(rib)

    # Iconic flaring wicked shoulder/collar razor spikes (bug_mantis-s203 crown silhouette!)
    flare_specs = [
        (0.185,  0.02, 0.40,  -8,  52, 0.052, 0.195),
        (-0.185, 0.02, 0.40,  -8, -52, 0.052, 0.195),
        (0.125,  0.04, 0.44, -14,  34, 0.046, 0.185),
        (-0.125, 0.04, 0.44, -14, -34, 0.046, 0.185),
        (0.065,  0.08, 0.45, -24,  14, 0.040, 0.165),
        (-0.065, 0.08, 0.45, -24, -14, 0.040, 0.165),
    ]
    for idx, (sx, sy, sz, rx, ry, sd, sh) in enumerate(flare_specs):
        sp = s3d.cone(f"mantis_collar_spike_{idx}", sd, sh, d2=0.006)
        s3d.at(sp, x=sx, y=sy, z=sz, rx=rx, ry=ry)
        tag_zone(sp, "ventralPlates")
        ribs.append(sp)

    # Dorsal chitin spine fin running down back
    back_fin = s3d.cone("mantis_back_fin", 0.085, 0.24, d2=0.010)
    s3d.at(back_fin, y=0.125, z=0.33, rx=-62, scale=(0.45, 1.0, 1.0))
    tag_zone(back_fin, "dorsalChitin")

    # Shoulder condyle joints
    sh_l = s3d.cylinder("mantis_sh_l", 0.105, 0.065)
    s3d.at(sh_l, x=0.145, y=0.0, z=0.335, ry=90)
    tag_zone(sh_l, "jointMembrane")

    sh_r = s3d.cylinder("mantis_sh_r", 0.105, 0.065)
    s3d.at(sh_r, x=-0.210, y=0.0, z=0.335, ry=90)
    tag_zone(sh_r, "jointMembrane")

    root = s3d.group("mantis_chassis", torso, back_fin, sh_l, sh_r, *ribs)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, -0.025, 0.425)), "role": "structural", "jointStyle": "socket-condyle", "jointRadiusM": 0.048},
            "shoulder_l": {"frame": s3d.Frame((0.195, 0.0, 0.335)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.052},
            "shoulder_r": {"frame": s3d.Frame((-0.195, 0.0, 0.335)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.052},
            "carapace_dorsal": {"frame": s3d.Frame((0.0, 0.14, 0.30)), "role": "armor"},
        },
    }
