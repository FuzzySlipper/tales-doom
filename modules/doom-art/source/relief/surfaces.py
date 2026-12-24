"""The foundry's surfaces: which picture each wears, how far its cubes differ in tone, and what its edges wear to.

`make_kit.py` writes them into relief.json with the kit. A picture without its own size has one pixel to a cube.
The names of tales-rust's older surfaces are all here, so an area can change to this set without other changes.
"""

CUBES_A_METRE = 16


def surface(picture, pixels=128, **fields):
    """`pixels` is how many cubes the picture covers. Fields of the tones are written with a leading t_."""
    size = pixels / CUBES_A_METRE
    tones = {name[2:]: value for name, value in fields.items() if name.startswith("t_")}
    return {"texture": f"relief_{picture}", "size": [size, size], **{name: value for name, value in fields.items() if not name.startswith("t_")}, "tones": tones}


def painted(picture, cube, patch, stretch, roughness, worn_to, **fields):
    """A painted plate and what its edges wear to: brighter, uneven, bare metal here and there."""
    plain = surface(picture, roughness=roughness, t_cube=cube, t_patch=patch, t_stretch=stretch, **fields)
    worn = surface(picture, color="#fffff0", roughness=round(roughness - 0.12, 2), t_cube=0.26, t_patch=0.12, t_stretch=0.1,
                   t_dark="#c8a890", t_light="#fffff4", t_odd=worn_to, t_odd_share=0.4, t_odd_clump=0, **fields)
    return plain, worn


def lamp(color, strength):
    return surface("lamp", 16, color=color, roughness=0.4, glow=color, glow_strength=strength, t_cube=0.1, t_patch=0, t_stretch=0, t_grime_amount=0)


ALL = {}
for name, look in {
    "tech_tan": painted("tan", 0.09, 0.07, 0.22, 0.62, "#7c8078"),
    "green_tech": painted("green", 0.09, 0.07, 0.22, 0.62, "#7c8078"),
    "olive_plate": painted("olive", 0.12, 0.10, 0.24, 0.66, "#5c6254"),
    "ochre_plate": painted("ochre", 0.11, 0.09, 0.24, 0.60, "#7e766a"),
    "brown_wall": painted("brown", 0.12, 0.10, 0.24, 0.68, "#7a7068"),
    "comp_bank": painted("blue", 0.10, 0.08, 0.20, 0.55, "#7a8290"),
    "steel_wall": painted("steel", 0.10, 0.08, 0.22, 0.52, "#7a8290", metalness=0.2),
    "dark_steel": painted("dark", 0.13, 0.10, 0.22, 0.55, "#50565f", metalness=0.15),
    "pipe": painted("pipe", 0.12, 0.08, 0.20, 0.42, "#9a5a2c", metalness=0.35),
    "steel_floor": painted("floor", 0.13, 0.12, 0.26, 0.55, "#82868c", metalness=0.12),
    "slate_floor": painted("slate", 0.13, 0.12, 0.26, 0.58, "#74787e", metalness=0.10),
    "cobalt_floor": painted("cobalt", 0.12, 0.10, 0.24, 0.55, "#7a86a0", metalness=0.12),
}.items():
    ALL[name], ALL[f"{name}_worn"] = look
    ALL[name]["worn"] = f"{name}_worn"

ALL |= {
    # What the older set called otherwise.
    "support_strut": ALL["steel_wall"], "step_trim": ALL["ochre_plate"], "ceil_dark": ALL["dark_steel"], "ceil_light": ALL["steel_wall"],
    "blast_door": ALL["comp_bank"], "exit_door": ALL["comp_bank"], "door_track": ALL["dark_steel"], "switch_wall": ALL["steel_wall"],

    "rust": surface("rust", roughness=0.9, t_cube=0.26, t_patch=0.14, t_stretch=0.2),
    "copper": surface("pipe", color="#ffa468", roughness=0.34, metalness=0.85, t_cube=0.2, t_patch=0.1, t_stretch=0.15, t_odd="#4e9a82", t_odd_share=0.06),
    "tread": surface("tread", 64, roughness=0.45, metalness=0.3, t_cube=0.08, t_patch=0.06, t_stretch=0.2, t_grain=0.05),
    "hazard": surface("hazard", 48, roughness=0.6, t_cube=0.12, t_patch=0.05, t_stretch=0.18),
    "black": surface("dark", color="#38383c", roughness=0.9, t_cube=0.2, t_patch=0.1, t_stretch=0.1),
    "white": surface("white", roughness=0.6, t_cube=0.08, t_patch=0.06, t_stretch=0.1),
    "red": surface("steel", color="#ff4a38", roughness=0.5, t_cube=0.16, t_patch=0.1, t_stretch=0.2),
    "blue": surface("steel", color="#4a92ff", roughness=0.5, t_cube=0.16, t_patch=0.1, t_stretch=0.2),
    "yellow": surface("ochre", color="#ffe070", roughness=0.5, t_cube=0.16, t_patch=0.1, t_stretch=0.2),
    "lamp": surface("lamp", 16, roughness=0.4, glow="#fff0d8", glow_strength=2.6, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.05, t_grime_amount=0),
    "screen": surface("screen", 32, roughness=0.25, glow_strength=2.6, glow_picture=True, t_cube=0, t_patch=0, t_stretch=0, t_grain=0, t_grime_amount=0),
    "nukage": surface("slime", 64, roughness=0.2, glow_strength=2.2, glow_picture=True, t_cube=0.2, t_patch=0.1, t_stretch=0.2, t_grime_amount=0, t_flicker=0.35, t_flicker_speed=1.3),
    "red_glow": lamp("#ff3018", 6), "amber_glow": lamp("#ffa020", 6), "green_glow": lamp("#50ff40", 5),
    "exit_sign": lamp("#ff3018", 3), "light_strip": surface("lamp", 16, roughness=0.4, color="#c8ecff", glow="#a8e0ff", glow_strength=1.6, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.05, t_grime_amount=0),
    "broken_inside": surface("concrete", roughness=0.96, t_cube=0.2, t_patch=0.14, t_stretch=0.18, t_patch_size=[2, 2]),
    "scorch_crater": surface("concrete", color="#7a7068", roughness=0.96, t_cube=0.3, t_patch=0.2, t_stretch=0.1, t_odd="#141210", t_odd_share=0.4),
}

PICTURES = sorted({entry["texture"] for entry in ALL.values()})
