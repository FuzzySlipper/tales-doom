import sand3d as s3d

PART_META = {
    "id": "breacher-carapace",
    "label": "Spined Breacher Back Carapace & Spike Crown",
    "domain": "bug",
    "families": ["biped-bug"],
    "slot": "carapace_dorsal",
    "attachTo": "carapace_dorsal",
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "heavy",
        "hpRatio": 0.22,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 9.5,
        "vfxTag": "chitin_plate_shatter",
        "sfxTag": "chitin_crack_heavy",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Thick domed rear chitin carapace shell shielding the glowing back weakpoint sac
    shell = s3d.loft(
        "breacher_back_shell",
        s3d.station(-0.16, 0.26, 0.11, y=0.02, n=2.2),
        s3d.station(0.0,   0.38, 0.15, y=0.04, n=2.1),
        s3d.station(0.16,  0.34, 0.13, y=0.02, n=2.0),
        s3d.station(0.24,  0.22, 0.08, y=-0.02, n=2.0),
    )
    tag_zone(shell, "dorsalChitin")

    # Array of radial bone-chitin dorsal spikes jutting from the back shell!
    spikes = []
    spike_specs = [
        (0.0,    0.095,  0.14, -45,   0, 0.056, 0.155),
        (0.0,    0.115,  0.00, -72,   0, 0.056, 0.155),
        (0.0,    0.085, -0.11, -98,   0, 0.048, 0.135),
        (0.135,  0.080,  0.08, -50,  34, 0.048, 0.140),
        (-0.135, 0.080,  0.08, -50, -34, 0.048, 0.140),
        (0.145,  0.085, -0.05, -75,  38, 0.044, 0.130),
        (-0.145, 0.085, -0.05, -75, -38, 0.044, 0.130),
    ]
    for idx, (sx, sy, sz, rx, ry, sd, sh) in enumerate(spike_specs):
        sp = s3d.cone(f"back_spike_{idx}", sd, sh, d2=0.008)
        s3d.at(sp, x=sx, y=sy, z=sz, rx=rx, ry=ry)
        tag_zone(sp, "ventralPlates")
        spikes.append(sp)

    root = s3d.group("breacher_carapace", shell, *spikes)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
