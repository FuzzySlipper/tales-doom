"""The foundry's surfaces: which picture each wears, how far its cubes differ in tone, and what its edges wear to.

`make_kit.py` writes them into relief.json with the kit. A picture without its own size has one pixel to a cube.
The names of doom-fireteam's flat surfaces are all here, so an area can change to this set without other changes.
What each is of stands under MATTER: what it sounds like, what a blast does to it, and what burns.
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


def spent(picture, color, pixels=16):
    """What gave light and was shot out: the same picture, dull and dark."""
    return surface(picture, pixels, color=color, roughness=0.55, t_cube=0.12, t_patch=0, t_stretch=0.05, t_grime_amount=0)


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
    "copper_plate": surface("steel", color="#e8a47c", roughness=0.42, metalness=0.55, t_cube=0.14, t_patch=0.1, t_stretch=0.2, t_odd="#4e8a78", t_odd_share=0.04),
    "flesh": surface("flesh", 64, roughness=0.32, t_cube=0.16, t_patch=0.14, t_stretch=0.1, t_grime_amount=0.1),
    "egg": surface("lamp", 16, roughness=0.3, color="#ffb050", glow="#ff9020", glow_strength=1.7, t_cube=0.2, t_patch=0.1, t_stretch=0, t_grime_amount=0),
    "ember": surface("lamp", 16, roughness=0.4, color="#ffb890", glow="#ff9a60", glow_strength=2.2, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.05, t_grime_amount=0),
    "lamp": surface("lamp", 16, roughness=0.4, glow="#fff0d8", glow_strength=2.6, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.05, t_grime_amount=0),
    "screen": surface("screen", 32, roughness=0.25, glow_strength=2.6, glow_picture=True, t_cube=0, t_patch=0, t_stretch=0, t_grain=0, t_grime_amount=0),
    "nukage": surface("slime", 64, roughness=0.2, glow_strength=2.2, glow_picture=True, t_cube=0.2, t_patch=0.1, t_stretch=0.2, t_grime_amount=0, t_flicker=0.35, t_flicker_speed=1.3),
    "red_glow": lamp("#ff3018", 1.8), "amber_glow": lamp("#ffa020", 2.2), "green_glow": lamp("#50ff40", 1.6),
    "exit_sign": lamp("#ff3018", 3), "light_strip": surface("lamp", 16, roughness=0.4, color="#c8ecff", glow="#a8e0ff", glow_strength=1.6, glow_picture=True, t_cube=0.03, t_patch=0, t_stretch=0.05, t_grime_amount=0),
    "spent_lamp": spent("lamp", "#5a554a"), "spent_strip": spent("lamp", "#48545a"), "spent_ember": spent("lamp", "#50362c"), "spent_egg": spent("lamp", "#5a3c18"),
    "spent_red": spent("lamp", "#4e140e"), "spent_amber": spent("lamp", "#543812"), "spent_green": spent("lamp", "#18441a"),
    "spent_screen": spent("screen", "#3c444a", 32), "spent_nukage": spent("slime", "#4e6840", 64),
    "broken_inside": surface("concrete", roughness=0.96, t_cube=0.2, t_patch=0.14, t_stretch=0.18, t_patch_size=[2, 2]),
    "scorch_crater": surface("concrete", color="#7a7068", roughness=0.96, t_cube=0.3, t_patch=0.2, t_stretch=0.1, t_odd="#141210", t_odd_share=0.4),
}

# Crates are light, worn edges and all: they float when water comes.
for name, like in (("crate_strut", "steel_wall"), ("crate_side", "olive_plate")):
    ALL[name] = ALL[like] | {"worn": f"{name}_worn"}
    ALL[f"{name}_worn"] = ALL[f"{like}_worn"]
ALL["crate_band"] = ALL["hazard"]
ALL["crate_char"] = surface("dark", color="#5a4a42", roughness=0.95, t_cube=0.3, t_patch=0.2, t_stretch=0.1)

# The generator bay's partition is thin and light, so that a blast blows it out.
for name, like in (("panel_sheet", "steel_wall"), ("panel_rail", "dark_steel"), ("panel_hazard", "hazard"), ("panel_olive", "olive_plate"), ("panel_blue", "comp_bank")):
    ALL[name] = {field: value for field, value in ALL[like].items() if field != "worn"}

# Paint is over sheet metal, and what no blast breaks says no "stands": the kilopascals that one cube of it takes, twice as
# thick four times that. "density" is kilograms a cubic metre and says what floats, too.
SHEET = {"like": "metal", "pitch": 0.9, "ring": 0.6, "hollow": 0.7, "volume": 1.8}
STEEL = {"like": "metal", "pitch": 0.75, "ring": 0.7, "volume": 1.8}
DRUM = {"like": "metal", "pitch": 0.6, "hollow": 1, "volume": 1.8}
STONE = {"like": "stone", "pitch": 0.9, "volume": 1.8}
GLASS = {"like": "glass"}
WET = {"like": "earth", "brightness": 0.7, "volume": 1.8}
WOOD = {"like": "wood", "hollow": 0.6, "volume": 1.8}
CHAR = {"like": "wood", "ring": 0.5, "brightness": 0.6, "volume": 1.2, "hollow": 0.6}
MATTER = {
    "tech_tan ochre_plate hazard": {"stands": 5, "sounds": SHEET},
    "green_tech olive_plate": {"stands": 8, "sounds": SHEET},
    "brown_wall": {"stands": 10, "sounds": SHEET},
    "white": {"stands": 4, "sounds": SHEET},
    "comp_bank": {"density": 1500, "stands": 4, "sounds": SHEET},
    "switch_wall": {"density": 7000, "stands": 8, "sounds": SHEET},
    "copper_plate": {"density": 7000, "stands": 5, "conducts": True, "sounds": SHEET},
    "blast_door": {"density": 1100, "stands": 8, "conducts": True, "sounds": SHEET},
    "exit_door": {"density": 1100, "stands": 20, "conducts": True, "sounds": SHEET},
    "steel_wall dark_steel door_track red blue": {"density": 7000, "stands": 10, "conducts": True, "sounds": STEEL},
    "yellow": {"stands": 10, "conducts": True, "sounds": STEEL},
    "support_strut": {"density": 7000, "stands": 14, "conducts": True, "sounds": STEEL},
    "steel_floor copper tread black": {"density": 7000, "stands": 8, "conducts": True, "sounds": STEEL},
    "step_trim": {"stands": 8, "conducts": True, "sounds": STEEL},
    "rust": {"density": 7000, "stands": 5, "conducts": True, "sounds": STEEL},
    "pipe": {"density": 7000, "stands": 10, "conducts": True, "sounds": DRUM},
    "broken_inside": {"stands": 8, "sounds": STONE},
    "cobalt_floor": {"stands": 10, "sounds": STONE},
    "slate_floor": {"sounds": STONE},
    "ceil_dark": {"density": 7000, "sounds": STONE},
    "ceil_light": {"density": 7000, "stands": 6, "sounds": STONE},
    "ember lamp screen red_glow amber_glow green_glow light_strip": {"stands": 3, "sounds": GLASS},
    "spent_lamp spent_strip spent_ember spent_red spent_amber spent_green spent_screen": {"stands": 3, "sounds": GLASS},
    "exit_sign": {"sounds": GLASS},
    "nukage spent_nukage": {"stands": 3},
    "flesh": {"stands": 3, "sounds": WET},
    "egg spent_egg": {"stands": 2, "sounds": WET},
    "crate_strut crate_side crate_band": {"density": 350, "stands": 1.5, "sounds": WOOD, "burns": {"like": "timber", "smoke": 0.6, "seconds": 12, "chars": "crate_char"}},
    "crate_char": {"density": 180, "stands": 0.7, "sounds": CHAR, "burns": {"like": "char", "seconds": 16}},
    "panel_olive panel_blue": {"density": 1050, "stands": 2, "sounds": SHEET},
    "panel_sheet panel_hazard": {"density": 1050, "stands": 0.8, "sounds": SHEET},
    "panel_rail": {"density": 1050, "stands": 0.8, "conducts": True, "sounds": SHEET},
    # What a blast or a shot has marked goes on sounding as the wall does.
    "scorch_crater": {},
}
OF = {name: matter for names, matter in MATTER.items() for name in names.split()}
ALL = {name: look | {"density": 2300} | OF[name.removesuffix("_worn")] for name, look in ALL.items()}

# What a piece's glowing cubes turn into once its light is shot out.
SPENT = {
    "lamp": "spent_lamp", "light_strip": "spent_strip", "ember": "spent_ember", "egg": "spent_egg", "red_glow": "spent_red", "exit_sign": "spent_red",
    "amber_glow": "spent_amber", "green_glow": "spent_green", "screen": "spent_screen", "nukage": "spent_nukage",
}

PICTURES = sorted({entry["texture"] for entry in ALL.values()})
