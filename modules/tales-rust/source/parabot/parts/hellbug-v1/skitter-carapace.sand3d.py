import sand3d as s3d

PART_META = {
    "id": "skitter-carapace",
    "label": "Hell-Skitter Spined Dorsal Shell",
    "domain": "bug",
    "families": ["hexapod-bug"],
    "slot": "carapace_dorsal",
    "attachTo": "carapace_dorsal",
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "armor",
        "armorTier": "heavy",
        "hpRatio": 0.18,
        "cascadeChildren": False,
        "debrisMode": "whole-subtree",
        "massKg": 5.8,
        "vfxTag": "chitin_plate_shatter",
        "sfxTag": "chitin_crack_heavy",
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Sculpted vaulted armored dorsal carapace plate with overlapping ridge fins
    shell = s3d.loft(
        "skitter_carapace_shell",
        s3d.station(-0.025, 0.295, 0.375, n=2.2),
        s3d.station(0.025, 0.275, 0.355, n=2.1),
        s3d.station(0.068, 0.185, 0.245, n=2.0),
    )
    tag_zone(shell, "dorsalChitin")

    # Row of 3 swept-back wicked dorsal bone-chitin crest spines
    spines = []
    for idx, (yb, h) in enumerate(((-0.095, 0.11), (0.005, 0.13), (0.100, 0.10))):
        sp = s3d.cone(f"carapace_spine_{idx}", 0.042, h, d2=0.007)
        s3d.at(sp, y=yb, z=0.048, rx=-38)
        tag_zone(sp, "ventralPlates")
        spines.append(sp)

    # Flanking lateral shoulder spines
    for sx in (1.0, -1.0):
        side_sp = s3d.cone(f"carapace_flank_{'l' if sx > 0 else 'r'}", 0.036, 0.095, d2=0.007)
        s3d.at(side_sp, x=sx * 0.115, y=0.01, z=0.022, rx=-30, ry=sx * 48)
        tag_zone(side_sp, "ventralPlates")
        spines.append(side_sp)

    root = s3d.group("skitter_carapace", shell, *spines)
    return {"root": root, "mount": s3d.Frame((0, 0, 0)), "sockets": {}}
