import sand3d as s3d

PART_META = {
    "id": "skitter-abdomen",
    "label": "Hell-Skitter Bioluminescent Ichor Abdomen",
    "domain": "bug",
    "families": ["hexapod-bug"],
    "slot": "abdomen",
    "attachTo": "thorax_back",
    "facets": 12,
    "damage": {
        "detachable": True,
        "roleTag": "appendage",
        "armorTier": "medium",
        "hpRatio": 0.22,
        "cascadeChildren": True,
        "debrisMode": "whole-subtree",
        "massKg": 12.5,
        "vfxTag": "ichor_biolum_burst",
        "sfxTag": "chitin_crack_heavy",
        "stumpCap": {
            "kind": "procedural",
            "style": "luminescent-chitin-vent",
            "recessedDepthM": 0.018,
        },
    },
}


def BUILD():
    s3d.units("m")
    s3d.facets(12)

    # Glowing radioactive-green swollen bio-sac core (caged inside arched chitin ribs!)
    glow_sac = s3d.loft(
        "skitter_ichor_sac",
        s3d.station(0.02, 0.14, 0.13, n=2.0),
        s3d.station(0.14, 0.25, 0.23, n=2.0),
        s3d.station(0.28, 0.28, 0.25, n=2.0),
        s3d.station(0.41, 0.20, 0.18, n=2.0),
        s3d.station(0.48, 0.08, 0.08, n=2.0),
    )
    s3d.at(glow_sac, y=-0.01, z=0.015, rx=-90)
    tag_zone(glow_sac, "emissiveAccents")

    # Overlapping armored crimson chitin tergite rib-plates arching over top of glowing sac
    ribs = []
    rib_specs = [
        (0.08, 0.235, 0.155, 0.065),
        (0.19, 0.295, 0.185, 0.075),
        (0.31, 0.305, 0.185, 0.070),
        (0.41, 0.235, 0.145, 0.055),
    ]
    for idx, (ry_pos, rw, rh, z_off) in enumerate(rib_specs):
        plate = s3d.dome(f"abd_tergite_{idx}", rw, rh)
        s3d.at(plate, y=ry_pos, z=z_off - 0.03, scale=(1.04, 0.52, 0.85))
        tag_zone(plate, "dorsalChitin")
        ribs.append(plate)
        # Dorsal spine tooth along centerline
        sp = s3d.cone(f"abd_spine_{idx}", 0.032, 0.075, d2=0.006)
        s3d.at(sp, y=ry_pos, z=z_off + rh * 0.65, rx=-35)
        tag_zone(sp, "ventralPlates")
        ribs.append(sp)

    # Curved upward venomous tail stinger horn at rear tip
    stinger = s3d.cone("skitter_stinger", 0.095, 0.20, d2=0.010)
    s3d.at(stinger, y=0.45, z=0.03, rx=-62)
    tag_zone(stinger, "ventralPlates")

    root = s3d.group("skitter_abdomen", glow_sac, *ribs, stinger)
    return {
        "root": root,
        "mount": s3d.Frame((0, 0, 0)),
        "sockets": {
            "carapace_abdomen": {"frame": s3d.Frame((0.0, 0.24, 0.16)), "role": "armor"},
        },
    }
