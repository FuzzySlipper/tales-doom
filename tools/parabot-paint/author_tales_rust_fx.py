#!/usr/bin/env python3
"""
Author all 11 Tales of Rust 'Diet Brutal Doom' Kinetic FX workspaces inside
modules/tales-rust/source/fx/<id>/ using `studio fx new`, then validate and
export them cleanly to modules/tales-rust/fx.json via `studio fx validate` & `studio fx rebuild`.
"""
import json
import os
import subprocess

STUDIO = "../asset-studio/bin/studio"
MOD_DIR = "modules/tales-rust"

FX_DEFS = [
    # 1. Primary Hell-Bug Hit: Acid-Green Ichor Spray + Crimson Chitin Shards + Floor Splat
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_bug_ichor_burst",
            "name": "Hell-Bug Acid Ichor & Chitin Burst",
            "duration": 0.65,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 24,
                    "max_particles": 32,
                    "sprite": "acid_glob_tex",
                    "blend": "alpha",
                    "lifetime": [0.22, 0.56],
                    "offset": [0, 0.15, 0],
                    "velocity_min": [-2.2, 0.4, -2.2],
                    "velocity_max": [2.2, 2.8, 2.2],
                    "acceleration": [0, -6.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.14},
                        {"age": 0.5, "value": 0.11},
                        {"age": 1.0, "value": 0.03}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#d8ff88ff"},
                        {"age": 0.45, "color": "#74e832ff"},
                        {"age": 1.0, "color": "#28661400"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 12,
                    "max_particles": 18,
                    "sprite": "chitin_shard_tex",
                    "blend": "alpha",
                    "lifetime": [0.28, 0.64],
                    "offset": [0, 0.18, 0],
                    "velocity_min": [-2.6, 0.8, -2.6],
                    "velocity_max": [2.6, 3.2, 2.6],
                    "acceleration": [0, -9.2, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.16},
                        {"age": 0.7, "value": 0.14},
                        {"age": 1.0, "value": 0.05}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffffff"},
                        {"age": 0.75, "color": "#e0d8d8ee"},
                        {"age": 1.0, "color": "#70404000"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 8,
                    "max_particles": 12,
                    "blend": "additive",
                    "sampling": "nearest",
                    "lifetime": [0.10, 0.24],
                    "offset": [0, 0.15, 0],
                    "velocity_min": [-1.4, 0.1, -1.4],
                    "velocity_max": [1.4, 1.4, 1.4],
                    "acceleration": [0, -2.0, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.09},
                        {"age": 1.0, "value": 0.01}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#eeffbbff"},
                        {"age": 0.5, "color": "#88ff44ee"},
                        {"age": 1.0, "color": "#22660800"}
                    ]
                }
            ],
            "lights": [
                {"color": "#7cff38", "intensity": 3.4, "range": 4.2, "offset": [0, 0.35, 0]}
            ],
            "decals": [
                {
                    "asset": "ichor_splat_decal",
                    "size": [1.05, 0.5, 1.05],
                    "color": "#e4ffbbe8",
                    "emission": "#58e024",
                    "emission_intensity": 0.45
                }
            ]
        }
    },
    # 2. Heavy Shotgun / Magnum / Crowbar Bug Impact: MASSIVE Diet Brutal Spray
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_bug_ichor_heavy",
            "name": "Heavy Shotgun Bug Carapace Shatter",
            "duration": 0.85,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 40,
                    "max_particles": 48,
                    "sprite": "acid_glob_tex",
                    "blend": "alpha",
                    "lifetime": [0.26, 0.72],
                    "offset": [0, 0.20, 0],
                    "velocity_min": [-3.1, 0.5, -3.1],
                    "velocity_max": [3.1, 3.8, 3.1],
                    "acceleration": [0, -7.2, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.19},
                        {"age": 0.45, "value": 0.14},
                        {"age": 1.0, "value": 0.04}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#e4ff98ff"},
                        {"age": 0.45, "color": "#78ee34ff"},
                        {"age": 1.0, "color": "#225a1000"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 22,
                    "max_particles": 28,
                    "sprite": "chitin_shard_tex",
                    "blend": "alpha",
                    "lifetime": [0.35, 0.82],
                    "offset": [0, 0.22, 0],
                    "velocity_min": [-3.4, 1.1, -3.4],
                    "velocity_max": [3.4, 4.4, 3.4],
                    "acceleration": [0, -9.8, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.21},
                        {"age": 0.75, "value": 0.17},
                        {"age": 1.0, "value": 0.06}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffffff"},
                        {"age": 0.8, "color": "#d8ccccf0"},
                        {"age": 1.0, "color": "#58282800"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 10,
                    "max_particles": 14,
                    "sprite": "gunsmoke_puff_tex",
                    "blend": "alpha",
                    "softness": 0.2,
                    "lifetime": [0.35, 0.75],
                    "offset": [0, 0.18, 0],
                    "velocity_min": [-0.7, 0.15, -0.7],
                    "velocity_max": [0.7, 0.85, 0.7],
                    "acceleration": [0, 0.2, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.22},
                        {"age": 1.0, "value": 0.68}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#94e85ca0"},
                        {"age": 0.5, "color": "#52a83066"},
                        {"age": 1.0, "color": "#20401200"}
                    ]
                }
            ],
            "lights": [
                {"color": "#88ff44", "intensity": 5.2, "range": 5.8, "offset": [0, 0.4, 0]}
            ],
            "decals": [
                {
                    "asset": "ichor_splat_decal",
                    "size": [1.45, 0.6, 1.45],
                    "color": "#ecffc6f0",
                    "emission": "#66ee2a",
                    "emission_intensity": 0.58
                }
            ]
        }
    },
    # 3. Heavy 12-Gauge / Breacher-12 / Sawed-Off Muzzle Blast
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_muzzle_shotgun",
            "name": "12-Gauge Shotgun Muzzle Blast",
            "duration": 0.45,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 24,
                    "max_particles": 32,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.08, 0.24],
                    "velocity_min": [-1.2, -0.35, -1.2],
                    "velocity_max": [1.2, 0.95, 1.2],
                    "acceleration": [0, -3.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.11},
                        {"age": 0.5, "value": 0.06},
                        {"age": 1.0, "value": 0.01}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#fffce0ff"},
                        {"age": 0.4, "color": "#ffaa2cff"},
                        {"age": 1.0, "color": "#cc2e0800"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 10,
                    "max_particles": 14,
                    "sprite": "gunsmoke_puff_tex",
                    "blend": "alpha",
                    "softness": 0.25,
                    "lifetime": [0.22, 0.48],
                    "velocity_min": [-0.45, 0.08, -0.45],
                    "velocity_max": [0.45, 0.48, 0.45],
                    "acceleration": [0, 0.18, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.14},
                        {"age": 1.0, "value": 0.52}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ddd4c4b8"},
                        {"age": 0.6, "color": "#8e8c8e66"},
                        {"age": 1.0, "color": "#44464c00"}
                    ]
                }
            ],
            "sprites": [
                {
                    "asset": "muzzle_blast_tex",
                    "height": 0.56,
                    "billboard": "spherical",
                    "blend": "additive",
                    "tint": "#fff2ccff",
                    "emission_color": "#ffb438",
                    "emission_intensity": 3.2
                }
            ],
            "lights": [
                {"color": "#ffca66", "intensity": 8.0, "range": 8.5, "offset": [0, 0.05, 0]}
            ]
        }
    },
    # 4. Pulse Carbine / Rapid SMG Muzzle Flash
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_muzzle_carbine",
            "name": "Pulse Carbine & SMG Muzzle Flash",
            "duration": 0.30,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 16,
                    "max_particles": 24,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.06, 0.18],
                    "velocity_min": [-0.9, -0.25, -0.9],
                    "velocity_max": [0.9, 0.75, 0.9],
                    "acceleration": [0, -2.6, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.09},
                        {"age": 1.0, "value": 0.01}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#fff8d4ff"},
                        {"age": 0.45, "color": "#ffa422ff"},
                        {"age": 1.0, "color": "#b8280600"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 5,
                    "max_particles": 8,
                    "sprite": "gunsmoke_puff_tex",
                    "blend": "alpha",
                    "softness": 0.2,
                    "lifetime": [0.16, 0.32],
                    "velocity_min": [-0.3, 0.05, -0.3],
                    "velocity_max": [0.3, 0.32, 0.3],
                    "size_curve": [
                        {"age": 0.0, "value": 0.11},
                        {"age": 1.0, "value": 0.36}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#d4ccc099"},
                        {"age": 1.0, "color": "#484a5000"}
                    ]
                }
            ],
            "sprites": [
                {
                    "asset": "muzzle_blast_tex",
                    "height": 0.42,
                    "billboard": "spherical",
                    "blend": "additive",
                    "tint": "#ffeeccff",
                    "emission_color": "#ff9e28",
                    "emission_intensity": 2.6
                }
            ],
            "lights": [
                {"color": "#ffb64c", "intensity": 5.8, "range": 6.8, "offset": [0, 0.05, 0]}
            ]
        }
    },
    # 5. Sidearm Pistol / Mars .44 Flash
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_muzzle_pistol",
            "name": "Sidearm Muzzle Flash",
            "duration": 0.24,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 12,
                    "max_particles": 16,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.06, 0.16],
                    "velocity_min": [-0.75, -0.2, -0.75],
                    "velocity_max": [0.75, 0.6, 0.75],
                    "acceleration": [0, -2.2, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.08},
                        {"age": 1.0, "value": 0.01}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#fff8d8ff"},
                        {"age": 0.5, "color": "#ffaa38ee"},
                        {"age": 1.0, "color": "#99220400"}
                    ]
                }
            ],
            "sprites": [
                {
                    "asset": "muzzle_blast_tex",
                    "height": 0.34,
                    "billboard": "spherical",
                    "blend": "additive",
                    "tint": "#fff0ccff",
                    "emission_color": "#ffaa33",
                    "emission_intensity": 2.2
                }
            ],
            "lights": [
                {"color": "#ffbe5a", "intensity": 4.5, "range": 5.5, "offset": [0, 0.04, 0]}
            ]
        }
    },
    # 6. Vibro-Bayonet / Crowbar / Quick Kick Impact (Hot Sparks + Bug Ichor)
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_melee_vibro_slash",
            "name": "Vibro-Blade & Crowbar Kinetic Impact",
            "duration": 0.58,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 20,
                    "max_particles": 28,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.12, 0.34],
                    "offset": [0, 0.16, 0],
                    "velocity_min": [-2.6, 0.4, -2.6],
                    "velocity_max": [2.6, 2.8, 2.6],
                    "acceleration": [0, -6.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.11},
                        {"age": 1.0, "value": 0.012}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#fffbe0ff"},
                        {"age": 0.4, "color": "#ff8e1eff"},
                        {"age": 1.0, "color": "#aa180000"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 18,
                    "max_particles": 24,
                    "sprite": "acid_glob_tex",
                    "blend": "alpha",
                    "lifetime": [0.22, 0.55],
                    "offset": [0, 0.16, 0],
                    "velocity_min": [-2.2, 0.3, -2.2],
                    "velocity_max": [2.2, 2.6, 2.2],
                    "acceleration": [0, -6.8, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.15},
                        {"age": 1.0, "value": 0.03}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#d8ff88ff"},
                        {"age": 0.5, "color": "#6ce02eff"},
                        {"age": 1.0, "color": "#20581000"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 10,
                    "max_particles": 14,
                    "sprite": "chitin_shard_tex",
                    "blend": "alpha",
                    "lifetime": [0.26, 0.58],
                    "offset": [0, 0.18, 0],
                    "velocity_min": [-2.4, 0.9, -2.4],
                    "velocity_max": [2.4, 3.1, 2.4],
                    "acceleration": [0, -9.0, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.16},
                        {"age": 1.0, "value": 0.05}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffffff"},
                        {"age": 1.0, "color": "#66282800"}
                    ]
                }
            ],
            "lights": [
                {"color": "#ff9e2c", "intensity": 4.2, "range": 4.8, "offset": [0, 0.3, 0]}
            ],
            "decals": [
                {
                    "asset": "ichor_splat_decal",
                    "size": [0.95, 0.5, 0.95],
                    "color": "#dcffaae0",
                    "emission": "#54d820",
                    "emission_intensity": 0.42
                }
            ]
        }
    },
    # 7. Enemy Hits on Squad Bots: Welding Sparks + Electric Arc + Steel Rivets (Zero Gore!)
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_bot_sparks_hit",
            "name": "Bot Chassis Spark & Short-Circuit Shower",
            "duration": 0.55,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 28,
                    "max_particles": 36,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.14, 0.42],
                    "offset": [0, 0.22, 0],
                    "velocity_min": [-2.8, 0.5, -2.8],
                    "velocity_max": [2.8, 3.2, 2.8],
                    "acceleration": [0, -8.5, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.11},
                        {"age": 0.5, "value": 0.07},
                        {"age": 1.0, "value": 0.01}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffffff"},
                        {"age": 0.35, "color": "#ffbb38ff"},
                        {"age": 0.75, "color": "#ff6214dd"},
                        {"age": 1.0, "color": "#88180000"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 14,
                    "max_particles": 20,
                    "blend": "additive",
                    "sampling": "nearest",
                    "lifetime": [0.08, 0.22],
                    "offset": [0, 0.24, 0],
                    "velocity_min": [-1.8, 0.2, -1.8],
                    "velocity_max": [1.8, 1.8, 1.8],
                    "acceleration": [0, -2.0, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.08},
                        {"age": 1.0, "value": 0.01}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#e0fffffe"},
                        {"age": 0.5, "color": "#38d8ffee"},
                        {"age": 1.0, "color": "#0844aa00"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 8,
                    "max_particles": 12,
                    "visual": "cube",
                    "sampling": "nearest",
                    "blend": "alpha",
                    "lifetime": [0.28, 0.56],
                    "offset": [0, 0.22, 0],
                    "velocity_min": [-2.1, 0.8, -2.1],
                    "velocity_max": [2.1, 2.8, 2.1],
                    "acceleration": [0, -9.8, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.06},
                        {"age": 1.0, "value": 0.04}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#8c9298ff"},
                        {"age": 0.8, "color": "#484c52ff"},
                        {"age": 1.0, "color": "#282a2e00"}
                    ]
                }
            ],
            "lights": [
                {"color": "#58dcff", "intensity": 4.2, "range": 4.5, "offset": [0, 0.35, 0]}
            ]
        }
    },
    # 8. Hell-Bug Acid Plasma Spit / Fireball Launch & Splat
    {
        "template": "projectile",
        "fx": {
            "type": "fx",
            "id": "fx_acid_plasma_blast",
            "name": "Hell-Bug Bio-Plasma Acid Burst",
            "duration": 0.52,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 20,
                    "max_particles": 28,
                    "sprite": "acid_glob_tex",
                    "blend": "additive",
                    "lifetime": [0.18, 0.48],
                    "velocity_min": [-1.8, 0.1, -1.8],
                    "velocity_max": [1.8, 1.9, 1.8],
                    "acceleration": [0, -4.0, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.18},
                        {"age": 0.5, "value": 0.13},
                        {"age": 1.0, "value": 0.02}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#eeffb8ff"},
                        {"age": 0.45, "color": "#74ff2cee"},
                        {"age": 1.0, "color": "#1a660800"}
                    ]
                }
            ],
            "lights": [
                {"color": "#78ff30", "intensity": 4.8, "range": 5.5, "offset": [0, 0.2, 0]}
            ],
            "decals": [
                {
                    "asset": "ichor_splat_decal",
                    "size": [0.85, 0.45, 0.85],
                    "color": "#d8ff98dd",
                    "emission": "#5ce820",
                    "emission_intensity": 0.55
                }
            ]
        }
    },
    # 9. M-84 Frag Grenade & Hazard Barrel Detonation: Massive Diet Brutal Fireball & Scorch Crater
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_frag_explosion",
            "name": "Frag Grenade & Barrel Concussion Blast",
            "duration": 1.25,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 48,
                    "max_particles": 64,
                    "blend": "additive",
                    "sampling": "nearest",
                    "lifetime": [0.22, 0.68],
                    "offset": [0, 0.35, 0],
                    "velocity_min": [-3.6, 0.4, -3.6],
                    "velocity_max": [3.6, 4.6, 3.6],
                    "acceleration": [0, -3.2, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.34},
                        {"age": 0.4, "value": 0.24},
                        {"age": 1.0, "value": 0.03}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffd8ff"},
                        {"age": 0.35, "color": "#ff9220ff"},
                        {"age": 0.75, "color": "#cc2808cc"},
                        {"age": 1.0, "color": "#38060000"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 32,
                    "max_particles": 40,
                    "sprite": "spark_streak_tex",
                    "blend": "additive",
                    "lifetime": [0.28, 0.82],
                    "offset": [0, 0.3, 0],
                    "velocity_min": [-5.2, 1.2, -5.2],
                    "velocity_max": [5.2, 5.8, 5.2],
                    "acceleration": [0, -9.8, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.13},
                        {"age": 1.0, "value": 0.02}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffe8ff"},
                        {"age": 0.5, "color": "#ffaa2cff"},
                        {"age": 1.0, "color": "#aa1c0400"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 18,
                    "max_particles": 24,
                    "sprite": "gunsmoke_puff_tex",
                    "blend": "alpha",
                    "softness": 0.35,
                    "lifetime": [0.55, 1.20],
                    "offset": [0, 0.4, 0],
                    "velocity_min": [-1.2, 0.4, -1.2],
                    "velocity_max": [1.2, 1.8, 1.2],
                    "acceleration": [0, 0.35, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.32},
                        {"age": 0.4, "value": 0.82},
                        {"age": 1.0, "value": 1.25}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#443c38d8"},
                        {"age": 0.55, "color": "#2c282899"},
                        {"age": 1.0, "color": "#18181800"}
                    ]
                }
            ],
            "sprites": [
                {
                    "asset": "muzzle_blast_tex",
                    "height": 1.65,
                    "offset": [0, 0.45, 0],
                    "billboard": "spherical",
                    "blend": "additive",
                    "tint": "#ffeeaaff",
                    "emission_color": "#ff7818",
                    "emission_intensity": 3.8
                }
            ],
            "lights": [
                {"color": "#ff8a24", "intensity": 11.0, "range": 12.0, "offset": [0, 0.65, 0]}
            ],
            "decals": [
                {
                    "asset": "scorch_crater_decal",
                    "size": [2.0, 0.65, 2.0],
                    "color": "#fffffff0",
                    "emission": "#ff5a14",
                    "emission_intensity": 0.85
                }
            ]
        }
    },
    # 10. Hell-Bug Kill Carapace Rupture (Spawned on Enemy Defeat / Boss Kill)
    {
        "template": "impact",
        "fx": {
            "type": "fx",
            "id": "fx_bug_kill_rupture",
            "name": "Hell-Bug Carapace Kill Rupture",
            "duration": 1.0,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 48,
                    "max_particles": 56,
                    "sprite": "acid_glob_tex",
                    "blend": "alpha",
                    "lifetime": [0.32, 0.88],
                    "offset": [0, 0.4, 0],
                    "velocity_min": [-3.6, 0.8, -3.6],
                    "velocity_max": [3.6, 4.6, 3.6],
                    "acceleration": [0, -7.8, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.22},
                        {"age": 0.5, "value": 0.16},
                        {"age": 1.0, "value": 0.04}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ecff9eff"},
                        {"age": 0.5, "color": "#74ee30ff"},
                        {"age": 1.0, "color": "#1e520e00"}
                    ]
                },
                {
                    "mode": "burst",
                    "burst": 28,
                    "max_particles": 36,
                    "sprite": "chitin_shard_tex",
                    "blend": "alpha",
                    "lifetime": [0.40, 0.95],
                    "offset": [0, 0.45, 0],
                    "velocity_min": [-4.0, 1.4, -4.0],
                    "velocity_max": [4.0, 5.2, 4.0],
                    "acceleration": [0, -10.2, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.24},
                        {"age": 0.75, "value": 0.19},
                        {"age": 1.0, "value": 0.07}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#ffffffff"},
                        {"age": 0.8, "color": "#ccbabaf0"},
                        {"age": 1.0, "color": "#481c1c00"}
                    ]
                }
            ],
            "lights": [
                {"color": "#8cff3a", "intensity": 6.4, "range": 7.0, "offset": [0, 0.55, 0]}
            ],
            "decals": [
                {
                    "asset": "ichor_splat_decal",
                    "size": [1.85, 0.65, 1.85],
                    "color": "#f0ffccf5",
                    "emission": "#68f22c",
                    "emission_intensity": 0.65
                }
            ]
        }
    },
    # 11. Squad Gadget Field Pulse (Med-Injector / Armor Patch Cell / Adrenaline Rig)
    {
        "template": "aura",
        "fx": {
            "type": "fx",
            "id": "fx_gadget_field_pulse",
            "name": "Bot Repair & Shield Nanite Pulse",
            "duration": 0.75,
            "particles": [
                {
                    "mode": "burst",
                    "burst": 24,
                    "max_particles": 32,
                    "blend": "additive",
                    "sampling": "nearest",
                    "lifetime": [0.35, 0.72],
                    "offset": [0, 0.15, 0],
                    "velocity_min": [-0.85, 0.9, -0.85],
                    "velocity_max": [0.85, 2.2, 0.85],
                    "acceleration": [0, 0.4, 0],
                    "size_curve": [
                        {"age": 0.0, "value": 0.09},
                        {"age": 0.5, "value": 0.07},
                        {"age": 1.0, "value": 0.01}
                    ],
                    "color_curve": [
                        {"age": 0.0, "color": "#e0ffffff"},
                        {"age": 0.5, "color": "#38f0c8ee"},
                        {"age": 1.0, "color": "#0866aa00"}
                    ]
                }
            ],
            "lights": [
                {"color": "#40f0d8", "intensity": 4.2, "range": 5.0, "offset": [0, 0.6, 0]}
            ]
        }
    }
]


def run(cmd):
    res = subprocess.run(cmd, text=True, capture_output=True)
    if res.returncode != 0:
        print("FAILED:", " ".join(cmd))
        print(res.stdout)
        print(res.stderr)
        raise SystemExit(res.returncode)
    return res.stdout


def main():
    for entry in FX_DEFS:
        fx = entry["fx"]
        fx_id = fx["id"]
        run([
            STUDIO, "fx", "new", MOD_DIR, fx_id,
            "--template", entry["template"],
            "--target", "fx.json",
            "--name", fx["name"],
            "--overwrite",
        ])
        fx_path = os.path.join(MOD_DIR, "source", "fx", fx_id, "fx.json")
        with open(fx_path, "w") as f:
            json.dump(fx, f, indent=2)
            f.write("\n")

    print("=== Validating all 11 FX workspaces via `studio fx validate` ===")
    print(run([STUDIO, "fx", "validate", MOD_DIR]))
    print("=== Rebuilding runtime modules/tales-rust/fx.json via `studio fx rebuild` ===")
    print(run([STUDIO, "fx", "rebuild", MOD_DIR]))
    print("=== Studio FX inventory ===")
    print(run([STUDIO, "fx", "list", MOD_DIR]))


if __name__ == "__main__":
    main()
