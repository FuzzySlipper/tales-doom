import sand3d as s3d

PART_META = {
    "id": "breacher-chassis",
    "label": "Spined Breacher Humpback Chitin Torso",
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
        "hpRatio": 0.45,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 54.0,
        "exposeWeakpoint": {
            "id": "core_thorax_sac",
            "protectedBySockets": ["carapace_dorsal"],
            "damageMultiplier": 2.4,
            "style": "biolum-sac",
            "localPosition": [0.0, 0.14, 0.34],
            "collider": {"shape": "sphere", "center": [0.0, 0.14, 0.34], "radius": 0.075},
            "vfxTag": "ichor_biolum_burst",
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Ribbed dark membrane abdomen waist expanding sharply into hulking brute chest
    waist = s3d.loft(
        "breacher_waist",
        s3d.station(-0.01, 0.22, 0.19, n=2.2),
        s3d.station(0.07, 0.26, 0.23, n=2.2),
        s3d.station(0.14, 0.33, 0.27, n=2.2),
    )
    tag_zone(waist, "jointMembrane")

    # Massive hunched domed chitin carapace torso (directly echoes bug_breacher-s202!)
    hull = s3d.loft(
        "breacher_hull",
        s3d.station(0.10, 0.33, 0.27, y=-0.01, n=2.2, taper=-0.12),
        s3d.station(0.21, 0.48, 0.38, y=-0.02, n=2.1, taper=-0.14),
        s3d.station(0.34, 0.54, 0.42, y=0.005, n=2.0, taper=-0.12),
        s3d.station(0.46, 0.46, 0.37, y=0.045, n=2.0),
        s3d.station(0.54, 0.30, 0.24, y=0.075, n=2.0),
    )
    tag_zone(hull, "dorsalChitin")

    # Ribbed skeletal sternum shield plate down front chest
    sternum = s3d.loft(
        "breacher_sternum",
        s3d.station(0.09, 0.14, 0.09, y=-0.125, n=2.4, taper=-0.22),
        s3d.station(0.22, 0.24, 0.11, y=-0.165, n=2.4, taper=-0.24),
        s3d.station(0.34, 0.22, 0.10, y=-0.165, n=2.2, taper=-0.20),
    )
    tag_zone(sternum, "ventralPlates")

    # Cluster of glowing radioactive-green bio-pustules embedded across chest & belly (bug_breacher-s202!)
    nodes = []
    glow_specs = [
        (0.0,   -0.195, 0.255, 0.082),
        (0.115, -0.175, 0.305, 0.076),
        (-0.115,-0.175, 0.305, 0.076),
        (0.068, -0.165, 0.165, 0.056),
        (-0.068,-0.165, 0.165, 0.056),
        (0.0,    0.205, 0.340, 0.110),
    ]
    for idx, (gx, gy, gz, gd) in enumerate(glow_specs):
        g = s3d.sphere(f"breacher_glow_{idx}", gd)
        s3d.at(g, x=gx, y=gy, z=gz)
        tag_zone(g, "emissiveAccents")
        nodes.append(g)

    # Crown of bold conical bone-chitin spikes ringing the hunched shoulders!
    spike_specs = [
        (0.22,  0.03, 0.43,  10,  46, 0.058, 0.155),
        (-0.22, 0.03, 0.43,  10, -46, 0.058, 0.155),
        (0.15,  0.08, 0.50, -15,  26, 0.052, 0.145),
        (-0.15, 0.08, 0.50, -15, -26, 0.052, 0.145),
        (0.0,   0.10, 0.53, -18,   0, 0.058, 0.165),
    ]
    for idx, (sx, sy, sz, rx, ry, sd, sh) in enumerate(spike_specs):
        sp = s3d.cone(f"breacher_sh_spike_{idx}", sd, sh, d2=0.008)
        s3d.at(sp, x=sx, y=sy, z=sz, rx=rx, ry=ry)
        tag_zone(sp, "ventralPlates")
        nodes.append(sp)

    # Shoulder condyle sockets
    sh_l = s3d.cylinder("breacher_sh_l", 0.145, 0.075)
    s3d.at(sh_l, x=0.195, y=0.01, z=0.335, ry=90)
    tag_zone(sh_l, "jointMembrane")

    sh_r = s3d.cylinder("breacher_sh_r", 0.145, 0.075)
    s3d.at(sh_r, x=-0.270, y=0.01, z=0.335, ry=90)
    tag_zone(sh_r, "jointMembrane")

    root = s3d.group("breacher_chassis", waist, hull, sternum, sh_l, sh_r, *nodes)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "neck": {"frame": s3d.Frame((0.0, -0.010, 0.415)), "role": "structural", "jointStyle": "socket-condyle", "jointRadiusM": 0.062},
            "shoulder_l": {"frame": s3d.Frame((0.245, 0.01, 0.335)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.068},
            "shoulder_r": {"frame": s3d.Frame((-0.245, 0.01, 0.335)), "role": "structural", "jointStyle": "chitin-overlap-collar", "jointRadiusM": 0.068},
            "carapace_dorsal": {"frame": s3d.Frame((0.0, 0.195, 0.355)), "role": "armor"},
        },
    }
