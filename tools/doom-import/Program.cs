using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace DoomImport;

internal static class Program
{
    private static readonly Dictionary<string, string> TextureFamily = new(StringComparer.OrdinalIgnoreCase)
    {
        ["STARTAN1"] = "tex_tech_tan",
        ["STARTAN3"] = "tex_tech_tan",
        ["STARGR1"] = "tex_steel_wall",
        ["STARG3"] = "tex_steel_wall",
        ["SLADWALL"] = "tex_green_tech",
        ["BROWN1"] = "tex_brown_wall",
        ["BROWN96"] = "tex_brown_wall",
        ["BROWN144"] = "tex_brown_wall",
        ["BROWNGRN"] = "tex_green_tech",
        ["BRNBIGC"] = "tex_brown_wall",
        ["BRNBIGL"] = "tex_brown_wall",
        ["BRNBIGR"] = "tex_brown_wall",
        ["COMPSPAN"] = "tex_comp_bank",
        ["COMPTALL"] = "tex_comp_bank",
        ["COMPTILE"] = "tex_comp_bank",
        ["COMPUTE2"] = "tex_comp_bank",
        ["PLANET1"] = "tex_comp_bank",
        ["TEKWALL1"] = "tex_comp_bank",
        ["TEKWALL4"] = "tex_comp_bank",
        ["BIGDOOR2"] = "tex_door_blast",
        ["BIGDOOR4"] = "tex_door_blast",
        ["DOOR3"] = "tex_door_blast",
        ["EXITDOOR"] = "tex_door_exit",
        ["DOORSTOP"] = "tex_door_track",
        ["DOORTRAK"] = "tex_door_track",
        ["EXITSIGN"] = "tex_exit_sign",
        ["LITE3"] = "tex_light_strip",
        ["SW1STRTN"] = "tex_switch_wall",
        ["STEP1"] = "tex_step_trim",
        ["STEP6"] = "tex_step_trim",
        ["STEP2"] = "tex_step_trim",
        ["SUPPORT2"] = "tex_support_strut",
        ["NUKE24"] = "tex_nukage_slime",
        ["NUKAGE3"] = "tex_nukage_slime",
        ["FLOOR1_1"] = "tex_floor_cobalt",
        ["FLAT14"] = "tex_floor_cobalt",
        ["FLOOR4_8"] = "tex_floor_steel",
        ["FLOOR5_1"] = "tex_floor_steel",
        ["FLOOR5_2"] = "tex_floor_slate",
        ["FLOOR6_2"] = "tex_floor_slate",
        ["FLOOR7_1"] = "tex_floor_slate",
        ["FLOOR7_2"] = "tex_floor_slate",
        ["FLAT18"] = "tex_floor_steel",
        ["FLAT20"] = "tex_floor_steel",
        ["FLAT23"] = "tex_floor_steel",
        ["FLAT5_5"] = "tex_floor_slate",
        ["CEIL3_5"] = "tex_ceil_dark",
        ["CEIL5_1"] = "tex_ceil_dark",
        ["CEIL5_2"] = "tex_ceil_dark",
        ["TLITE6_1"] = "tex_ceil_light",
        ["TLITE6_4"] = "tex_ceil_light",
        ["TLITE6_5"] = "tex_ceil_light",
        ["TLITE6_6"] = "tex_ceil_light",
    };

    private static readonly string[] AllTextureFamilies =
    [
        "tex_tech_tan", "tex_steel_wall", "tex_brown_wall", "tex_green_tech",
        "tex_comp_bank", "tex_door_blast", "tex_door_exit", "tex_door_track",
        "tex_exit_sign", "tex_light_strip", "tex_switch_wall", "tex_step_trim",
        "tex_support_strut", "tex_floor_steel", "tex_floor_cobalt", "tex_floor_slate",
        "tex_ceil_dark", "tex_ceil_light", "tex_nukage_slime",
    ];

    public static int Main(string[] args)
    {
        string repoRoot = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", ".."));
        string intermediatePath = Path.GetFullPath(Path.Combine(repoRoot, "..", "rusty-doom", "content", "doom-e1m1", "e1m1.intermediate.json"));
        bool generateArt = true;

        for (int i = 0; i < args.Length; i++)
        {
            if (args[i] == "--intermediate" && i + 1 < args.Length) intermediatePath = Path.GetFullPath(args[++i]);
            else if (args[i] == "--out" && i + 1 < args.Length) repoRoot = Path.GetFullPath(args[++i]);
            else if (args[i] == "--no-art") generateArt = false;
        }

        if (!File.Exists(intermediatePath))
        {
            Console.Error.WriteLine($"error: E1M1 intermediate file not found: {intermediatePath}");
            return 1;
        }

        DoomLevel level = LoadLevel(intermediatePath);
        Console.WriteLine($"Loaded {level.MapName}: {level.Vertices.Count} vertices, {level.Linedefs.Count} linedefs, {level.Sectors.Count} sectors, {level.Things.Count} things.");

        E1M1MeshBuilder builder = new(level);
        int[] doorSectors = [4, 68, 76, 81];
        (int, string, int)[] loweringFloors = [(59, "floor_sec59", 8)];
        (int, string, int)[] lifts = [(70, "lift_sec70", 3000)];

        (byte[] prmeshBytes, IReadOnlyList<E1M1MeshBuilder.BuiltMover> movers) = builder.Build(doorSectors, loweringFloors, lifts);

        string e1m1Dir = Path.Combine(repoRoot, "modules", "doom-e1m1");
        string artDir = Path.Combine(repoRoot, "modules", "doom-art");
        Directory.CreateDirectory(Path.Combine(e1m1Dir, "meshes"));

        string meshOut = Path.Combine(e1m1Dir, "meshes", "hangar.prmesh");
        File.WriteAllBytes(meshOut, prmeshBytes);
        Console.WriteLine($"Wrote {meshOut} ({prmeshBytes.Length:N0} bytes, {builder.Materials.Count} materials, {movers.Count} movable parts).");

        // Emit starter procedural VGA art if requested (100% original procedural pixels).
        if (generateArt)
        {
            EmitStarterArt(artDir);
        }

        EmitAreasJson(e1m1Dir, level, builder, movers);
        EmitTacticsJson(e1m1Dir, level, builder);
        Console.WriteLine("E1M1 Tales conversion complete.");
        return 0;
    }

    private static DoomLevel LoadLevel(string path)
    {
        using JsonDocument doc = JsonDocument.Parse(File.ReadAllText(path));
        JsonElement lvl = doc.RootElement.GetProperty("level");

        List<DoomVertex> verts = [];
        foreach (JsonElement v in lvl.GetProperty("vertices").EnumerateArray())
        {
            verts.Add(new DoomVertex(v.GetProperty("x").GetDouble(), v.GetProperty("y").GetDouble()));
        }

        List<DoomLinedef> linedefs = [];
        foreach (JsonElement l in lvl.GetProperty("linedefs").EnumerateArray())
        {
            linedefs.Add(new DoomLinedef(
                l.GetProperty("startVertex").GetInt32(),
                l.GetProperty("endVertex").GetInt32(),
                l.GetProperty("flags").GetInt32(),
                l.GetProperty("lineType").GetInt32(),
                l.GetProperty("sectorTag").GetInt32(),
                l.GetProperty("frontSidedef").GetInt32(),
                l.GetProperty("backSidedef").GetInt32()));
        }

        List<DoomSidedef> sidedefs = [];
        foreach (JsonElement s in lvl.GetProperty("sidedefs").EnumerateArray())
        {
            sidedefs.Add(new DoomSidedef(
                s.GetProperty("xOffset").GetInt32(),
                s.GetProperty("yOffset").GetInt32(),
                s.GetProperty("upperTexture").GetString() ?? "-",
                s.GetProperty("lowerTexture").GetString() ?? "-",
                s.GetProperty("middleTexture").GetString() ?? "-",
                s.GetProperty("sector").GetInt32()));
        }

        List<DoomSector> sectors = [];
        foreach (JsonElement s in lvl.GetProperty("sectors").EnumerateArray())
        {
            sectors.Add(new DoomSector(
                s.GetProperty("floorHeight").GetInt32(),
                s.GetProperty("ceilingHeight").GetInt32(),
                s.GetProperty("floorTexture").GetString() ?? "FLOOR4_8",
                s.GetProperty("ceilingTexture").GetString() ?? "CEIL3_5",
                s.GetProperty("lightLevel").GetInt32(),
                s.GetProperty("special").GetInt32(),
                s.GetProperty("tag").GetInt32()));
        }

        List<DoomThing> things = [];
        foreach (JsonElement t in lvl.GetProperty("things").EnumerateArray())
        {
            things.Add(new DoomThing(
                t.GetProperty("x").GetInt32(),
                t.GetProperty("y").GetInt32(),
                t.GetProperty("angle").GetInt32(),
                t.GetProperty("type").GetInt32(),
                t.GetProperty("options").GetInt32()));
        }

        return new DoomLevel(lvl.GetProperty("mapName").GetString() ?? "E1M1", verts, linedefs, sidedefs, sectors, things);
    }

    private static void EmitStarterArt(string artDir)
    {
        Directory.CreateDirectory(Path.Combine(artDir, "textures"));
        Directory.CreateDirectory(Path.Combine(artDir, "skies"));
        Directory.CreateDirectory(Path.Combine(artDir, "sprites"));
        Directory.CreateDirectory(Path.Combine(artDir, "portraits"));

        JsonArray assets = [];

        foreach (string family in AllTextureFamilies)
        {
            string rel = $"textures/{family}.png";
            ProceduralArtGenerator.WritePng(Path.Combine(artDir, rel), 64, 64, ProceduralArtGenerator.GenerateTexture(family, 64));
            assets.Add(new JsonObject
            {
                ["type"] = "asset",
                ["id"] = family,
                ["media"] = "image",
                ["file"] = rel,
                ["sampling"] = "nearest",
            });
        }

        ProceduralArtGenerator.WritePng(Path.Combine(artDir, "skies/phobos_sky.png"), 512, 256, ProceduralArtGenerator.GenerateSkyPanorama(512, 256));
        assets.Add(new JsonObject
        {
            ["type"] = "asset",
            ["id"] = "phobos_sky",
            ["media"] = "image",
            ["file"] = "skies/phobos_sky.png",
            ["sampling"] = "nearest",
        });

        (string Id, string Kind, string Folder)[] figures =
        [
            ("sprite_zombieman", "zombieman", "sprites"),
            ("sprite_shotgun_guy", "shotgun_guy", "sprites"),
            ("sprite_imp", "imp", "sprites"),
            ("sprite_barrel", "barrel", "sprites"),
            ("portrait_marine", "marine_portrait", "portraits"),
            ("icon_health", "pickup_health", "sprites"),
            ("icon_armor_green", "pickup_armor_green", "sprites"),
            ("icon_armor_blue", "pickup_armor_blue", "sprites"),
            ("icon_ammo", "pickup_ammo", "sprites"),
            ("icon_weapon", "pickup_weapon", "sprites"),
        ];

        foreach (var (id, kind, folder) in figures)
        {
            string rel = $"{folder}/{id}.png";
            ProceduralArtGenerator.WritePng(Path.Combine(artDir, rel), 64, 64, ProceduralArtGenerator.GenerateBillboardSprite(kind, 64));
            if (id.StartsWith("sprite_", StringComparison.Ordinal))
            {
                assets.Add(new JsonObject
                {
                    ["type"] = "asset",
                    ["id"] = id,
                    ["media"] = "sheet",
                    ["file"] = rel,
                    ["sampling"] = "nearest",
                    ["frame_size"] = new JsonArray(64, 64),
                    ["faces"] = "right",
                    ["height"] = kind == "barrel" ? 1.35 : 1.75,
                });
            }
            else
            {
                assets.Add(new JsonObject
                {
                    ["type"] = "asset",
                    ["id"] = id,
                    ["media"] = "image",
                    ["file"] = rel,
                    ["sampling"] = "nearest",
                });
            }
        }

        File.WriteAllText(
            Path.Combine(artDir, "assets.json"),
            assets.ToJsonString(new JsonSerializerOptions { WriteIndented = true }) + "\n");
        Console.WriteLine($"Generated {assets.Count} original procedural VGA starter assets in {artDir}.");
    }

    private static double R(double v) => Math.Round(v, 3);

    private static JsonArray Vec3(double x, double y, double z) => new(R(x), R(y), R(z));

    private static void EmitAreasJson(string e1m1Dir, DoomLevel level, E1M1MeshBuilder builder, IReadOnlyList<E1M1MeshBuilder.BuiltMover> movers)
    {
        // Player start (Thing type 1)
        DoomThing startThing = level.Things.First(t => t.Type == 1);
        (double sx, double sy) = builder.ToTalesXY(startThing.X, startThing.Y);
        int startSec = builder.FindSectorAt(startThing.X, startThing.Y);
        double sz = builder.ToTalesZ(level.Sectors[startSec].FloorHeight);
        double startYaw = ((90 - startThing.Angle) % 360 + 360) % 360;

        // Materials array matching PRMESH02 indices
        JsonArray materials = [];
        for (int i = 0; i < builder.Materials.Count; i++)
        {
            string doomTex = builder.Materials[i];
            string family = TextureFamily.GetValueOrDefault(doomTex, "tex_tech_tan");
            bool emissive = family is "tex_light_strip" or "tex_ceil_light" or "tex_nukage_slime" or "tex_exit_sign";
            JsonObject mat = new()
            {
                ["id"] = $"m{i}_{doomTex.ToLowerInvariant()}",
                ["texture"] = $"doom-art:{family}",
                ["roughness"] = emissive ? 0.35 : 0.85,
                ["double_sided"] = true,
            };
            if (emissive)
            {
                mat["emissive"] = true;
                mat["emissive_intensity"] = family == "tex_nukage_slime" ? 0.65 : 0.9;
            }
            materials.Add(mat);
        }

        // Doors / Movers
        JsonArray doors = [];
        foreach (var m in movers)
        {
            // PlaceMeshDomain DoorFieldKind travel is in Tales axes [dx, dy, dz] where Z is up!
            // BuiltMover.TravelEngine has Y up -> Tales Z = TravelEngine.Y.
            JsonObject d = new()
            {
                ["id"] = m.Id,
                ["part_index"] = m.PartDoorIndex,
                ["travel"] = Vec3(m.TravelEngine.X, m.TravelEngine.Z, m.TravelEngine.Y),
                ["duration_ms"] = m.DurationMs,
                ["starts_open"] = false,
                ["rest_state"] = "closed",
                ["auto_close_ms"] = m.AutoCloseMs,
            };
            doors.Add(d);
        }

        // Stationary point lights on lit ceiling/techbase sectors
        JsonArray lights = [];
        int lightId = 0;
        for (int s = 0; s < level.Sectors.Count; s++)
        {
            DoomSector sec = level.Sectors[s];
            if (sec.LightLevel < 176 && !sec.CeilingTexture.StartsWith("TLITE", StringComparison.OrdinalIgnoreCase) && sec.FloorTexture != "NUKAGE3")
                continue;
            SectorBounds b = builder.GetSectorBounds(s);
            if (b.CeilZ - b.FloorZ < 0.5) continue;
            bool isNukage = sec.FloorTexture == "NUKAGE3";
            lights.Add(new JsonObject
            {
                ["id"] = $"light_sec{s}_{lightId++}",
                ["pos"] = Vec3(b.CenterX, b.CenterY, isNukage ? b.FloorZ + 1.1 : b.CeilZ - 0.35),
                ["color"] = isNukage ? "#48d63e" : "#e8e4d4",
                ["intensity"] = isNukage ? 1.8 : 2.2,
                ["range"] = isNukage ? 9.0 : 12.0,
                ["starts_on"] = true,
            });
        }

        // Continuous surface hazards (4 nukage sectors: 13, 55, 57, 61)
        JsonArray surfaces = [];
        foreach (int nukSec in new[] { 13, 55, 57, 61 })
        {
            SectorBounds b = builder.GetSectorBounds(nukSec);
            surfaces.Add(new JsonObject
            {
                ["id"] = $"nukage_sec{nukSec}",
                ["kind"] = "hazard",
                ["speed_scale"] = 0.85,
                ["jump_scale"] = 0.9,
                ["on_enter"] = "nukage_burn",
                ["min"] = Vec3(b.MinX, b.MinY, b.FloorZ - 0.4),
                ["max"] = Vec3(b.MaxX, b.MaxY, b.FloorZ + 0.6),
            });
        }

        // 3D Trigger volumes: linedef 308 lowering floor, linedef 195 cycling lift, and 3 secret sectors (68, 69, 70)
        JsonArray triggers = [];
        void AddLinedefTrigger(string id, int lineIdx, string evt, bool once)
        {
            DoomLinedef l = level.Linedefs[lineIdx];
            DoomVertex v0 = level.Vertices[l.StartVertex];
            DoomVertex v1 = level.Vertices[l.EndVertex];
            (double x0, double y0) = builder.ToTalesXY(v0.X, v0.Y);
            (double x1, double y1) = builder.ToTalesXY(v1.X, v1.Y);
            double fz = builder.ToTalesZ(level.Sectors[level.Sidedefs[l.FrontSidedef].Sector].FloorHeight);
            triggers.Add(new JsonObject
            {
                ["id"] = id,
                ["kind"] = "plate",
                ["min"] = Vec3(Math.Min(x0, x1) - 0.6, Math.Min(y0, y1) - 0.6, fz - 0.4),
                ["max"] = Vec3(Math.Max(x0, x1) + 0.6, Math.Max(y0, y1) + 0.6, fz + 2.2),
                ["once"] = once,
                ["event"] = evt,
            });
        }
        AddLinedefTrigger("trig_lower_floor_59", 308, "activate_floor_59", once: true);
        AddLinedefTrigger("trig_cycle_lift_70", 195, "activate_lift_70", once: false);

        (int SecId, string Id, string Evt)[] secrets =
        [
            (68, "trig_secret_1", "secret_1_found"),
            (69, "trig_secret_2", "secret_2_found"),
            (70, "trig_secret_3", "secret_3_found"),
        ];
        foreach (var (secId, id, evt) in secrets)
        {
            SectorBounds b = builder.GetSectorBounds(secId);
            triggers.Add(new JsonObject
            {
                ["id"] = id,
                ["kind"] = "plate",
                ["min"] = Vec3(b.MinX, b.MinY, b.FloorZ - 0.5),
                ["max"] = Vec3(b.MaxX, b.MaxY, Math.Max(b.CeilZ, b.FloorZ + 2.5)),
                ["once"] = true,
                ["event"] = evt,
            });
        }

        // WorldInteractionDomain interactables: 4 manual doors + lift recall switch + exit switch (linedef 330) + pickups
        JsonArray interactables = [];
        foreach (var m in movers.Where(x => x.Kind == "door"))
        {
            interactables.Add(new JsonObject
            {
                ["id"] = $"use_{m.Id}",
                ["name"] = m.SectorId == 81 ? "Exit Airlock Door" : m.SectorId == 68 ? "Hidden Service Door" : "Blast Door",
                ["kind"] = "door",
                ["pos"] = Vec3(m.Bounds.CenterX, m.Bounds.CenterY, m.Bounds.FloorZ + 1.1),
                ["radius"] = 1.4,
                ["reach"] = 3.2,
                ["sight"] = false,
                ["door"] = m.Id,
                ["label"] = "Open Door",
            });
        }

        var liftMover = movers.First(x => x.Id == "lift_sec70");
        interactables.Add(new JsonObject
        {
            ["id"] = "use_lift_70",
            ["name"] = "Eastern Gallery Lift",
            ["kind"] = "lever",
            ["pos"] = Vec3(liftMover.Bounds.CenterX, liftMover.Bounds.CenterY, liftMover.Bounds.FloorZ + 0.5),
            ["radius"] = 1.8,
            ["reach"] = 4.0,
            ["sight"] = false,
            ["door"] = "lift_sec70",
            ["label"] = "Cycle Lift",
        });

        // Exit switch at linedef 330
        DoomLinedef exitLine = level.Linedefs[330];
        DoomVertex ev0 = level.Vertices[exitLine.StartVertex];
        DoomVertex ev1 = level.Vertices[exitLine.EndVertex];
        (double ex0, double ey0) = builder.ToTalesXY(ev0.X, ev0.Y);
        (double ex1, double ey1) = builder.ToTalesXY(ev1.X, ev1.Y);
        double exitZ = builder.ToTalesZ(level.Sectors[level.Sidedefs[exitLine.FrontSidedef].Sector].FloorHeight);
        interactables.Add(new JsonObject
        {
            ["id"] = "exit_switch",
            ["name"] = "Hangar Exit Switch",
            ["kind"] = "lever",
            ["pos"] = Vec3((ex0 + ex1) * 0.5, (ey0 + ey1) * 0.5, exitZ + 1.0),
            ["radius"] = 1.2,
            ["reach"] = 3.2,
            ["sight"] = false,
            ["once"] = true,
            ["label"] = "Complete E1M1: Hangar",
            ["event"] = "exit_e1m1",
        });

        // Pickups (single-player things, options bit 16 == 0 means not multiplayer-only)
        int pickupIdx = 0;
        foreach (DoomThing t in level.Things)
        {
            if ((t.Options & 16) != 0) continue; // multiplayer-only
            (string Name, string Evt)? pickupInfo = t.Type switch
            {
                2014 => ("Health Bonus", "pickup_health_bonus"),
                2015 => ("Armor Bonus", "pickup_armor_bonus"),
                2011 => ("Stimpack", "pickup_stimpack"),
                2012 => ("Medikit", "pickup_medikit"),
                2018 => ("Security Armor (Green)", "pickup_green_armor"),
                2019 => ("Combat Armor (Blue)", "pickup_blue_armor"),
                2007 => ("Ammo Clip (+10 Bullets)", "pickup_bullet_clip"),
                2048 => ("Box of Bullets (+50)", "pickup_bullet_box"),
                2008 => ("4 Shotgun Shells", "pickup_shell_pack"),
                2049 => ("Box of Shells (+20)", "pickup_shell_box"),
                2001 => ("Pump Shotgun", "pickup_shotgun"),
                _ => null,
            };
            if (pickupInfo is null) continue;
            (double px, double py) = builder.ToTalesXY(t.X, t.Y);
            int pSec = builder.FindSectorAt(t.X, t.Y);
            double pz = builder.ToTalesZ(level.Sectors[pSec].FloorHeight);
            interactables.Add(new JsonObject
            {
                ["id"] = $"pickup_{pickupIdx++}_{t.Type}",
                ["name"] = pickupInfo.Value.Name,
                ["kind"] = "fixture",
                ["pos"] = Vec3(px, py, pz + 0.5),
                ["radius"] = 0.85,
                ["reach"] = 2.5,
                ["sight"] = false,
                ["once"] = true,
                ["label"] = $"Take {pickupInfo.Value.Name}",
                ["event"] = pickupInfo.Value.Evt,
                ["automap_landmark"] = false,
            });
        }

        JsonObject hangarArea = new()
        {
            ["type"] = "area",
            ["id"] = "hangar",
            ["name"] = "E1M1: Hangar",
            ["renderer"] = "place_mesh",
            ["clock"] = new JsonObject { ["mode"] = "real_time" },
            ["entries"] = new JsonObject
            {
                ["spawn"] = new JsonObject
                {
                    ["at"] = new JsonArray((int)Math.Floor(sx), (int)Math.Floor(sy)),
                    ["facing"] = "north",
                    ["pos"] = Vec3(sx, sy, sz),
                    ["yaw"] = R(startYaw),
                    ["pitch"] = 0,
                },
            },
            ["continuous"] = new JsonObject
            {
                ["bounds"] = new JsonObject
                {
                    ["min"] = Vec3(-2, -2, -2),
                    ["max"] = Vec3(builder.WorldWidth + 2, builder.WorldDepth + 2, builder.WorldHeight + 4),
                },
                ["eye_height"] = 1.32,
                ["body_radius"] = 0.42,
                ["body_height"] = 1.65,
                ["walk_speed"] = 8.5,
                ["strafe_speed"] = 8.0,
                ["turn_speed"] = 140.0,
                ["pitch_speed"] = 100.0,
                ["pitch_min"] = -65.0,
                ["pitch_max"] = 65.0,
                ["max_slope"] = 50.0,
                ["step_height"] = 0.78,
                ["jump_speed"] = 6.5,
                ["gravity"] = 20.0,
                ["air_control"] = 0.4,
                ["indoor"] = true,
                ["reticle"] = new JsonObject
                {
                    ["reach"] = 3.5,
                    ["cone_angle"] = 45,
                    ["elevation_tolerance"] = 55,
                    ["scan_radius"] = 16.0,
                },
                ["surfaces"] = surfaces,
            },
            ["sky"] = new JsonObject
            {
                ["color"] = "#626d7a",
                ["horizon"] = "#8f9aa6",
                ["panorama"] = "doom-art:phobos_sky",
                ["light"] = 0.45,
            },
            ["lighting"] = new JsonObject
            {
                ["ambient"] = "0.62",
                ["tint"] = new JsonArray { new JsonObject { ["color"] = "#dde2e8" } },
            },
            ["place_mesh"] = new JsonObject
            {
                ["eye_height"] = 1.35,
                ["mesh"] = "meshes/hangar.prmesh",
                ["axes"] = "engine",
                ["materials"] = materials,
                ["doors"] = doors,
                ["lights"] = lights,
                ["triggers"] = triggers,
            },
            ["interactables"] = interactables,
        };

        JsonArray areas = [hangarArea];
        File.WriteAllText(
            Path.Combine(e1m1Dir, "areas.json"),
            areas.ToJsonString(new JsonSerializerOptions { WriteIndented = true }) + "\n");
        Console.WriteLine($"Wrote areas.json: spawn=({R(sx)},{R(sy)},{R(sz)}) yaw={R(startYaw)}, doors={doors.Count}, lights={lights.Count}, triggers={triggers.Count}, interactables={interactables.Count}.");
    }

    private static void EmitTacticsJson(string e1m1Dir, DoomLevel level, E1M1MeshBuilder builder)
    {
        JsonArray bodies =
        [
            new JsonObject
            {
                ["id"] = "party",
                ["body"] = "doom-rules:marine_body",
                ["party"] = true,
            },
        ];

        int zIdx = 0, sIdx = 0, iIdx = 0, bIdx = 0;
        foreach (DoomThing t in level.Things)
        {
            if ((t.Options & 16) != 0) continue; // skip multiplayer-only
            // Include skill-3 ("Hurt Me Plenty" = options bit 2) or all standard solo placements (bits 1|2|4)
            if ((t.Options & 7) == 0) continue;

            (double tx, double ty) = builder.ToTalesXY(t.X, t.Y);
            int sec = builder.FindSectorAt(t.X, t.Y);
            double tz = builder.ToTalesZ(level.Sectors[sec].FloorHeight);
            double yaw = ((90 - t.Angle) % 360 + 360) % 360;

            switch (t.Type)
            {
                case 3004: // Zombieman
                    bodies.Add(new JsonObject
                    {
                        ["id"] = $"trooper_{++zIdx}",
                        ["body"] = "doom-rules:zombieman_body",
                        ["name"] = $"Former Trooper #{zIdx}",
                        ["pos"] = Vec3(tx, ty, tz),
                        ["yaw"] = R(yaw),
                        ["behavior"] = "doom-rules:trooper_ai",
                        ["on_defeat"] = "on_enemy_defeated",
                        ["members"] = new JsonArray { new JsonObject { ["character"] = "doom-rules:zombieman" } },
                    });
                    break;
                case 9: // Shotgun Guy
                    bodies.Add(new JsonObject
                    {
                        ["id"] = $"breacher_{++sIdx}",
                        ["body"] = "doom-rules:shotgun_guy_body",
                        ["name"] = $"Former Breacher #{sIdx}",
                        ["pos"] = Vec3(tx, ty, tz),
                        ["yaw"] = R(yaw),
                        ["behavior"] = "doom-rules:breacher_ai",
                        ["on_defeat"] = "on_enemy_defeated",
                        ["members"] = new JsonArray { new JsonObject { ["character"] = "doom-rules:shotgun_guy" } },
                    });
                    break;
                case 3001: // Imp
                    bodies.Add(new JsonObject
                    {
                        ["id"] = $"imp_{++iIdx}",
                        ["body"] = "doom-rules:imp_body",
                        ["name"] = $"Hellion Imp #{iIdx}",
                        ["pos"] = Vec3(tx, ty, tz),
                        ["yaw"] = R(yaw),
                        ["behavior"] = "doom-rules:imp_ai",
                        ["on_defeat"] = "on_enemy_defeated",
                        ["members"] = new JsonArray { new JsonObject { ["character"] = "doom-rules:imp" } },
                    });
                    break;
                case 2035: // Explosive Barrel
                    bodies.Add(new JsonObject
                    {
                        ["id"] = $"barrel_{++bIdx}",
                        ["body"] = "doom-rules:barrel_body",
                        ["name"] = $"Hazard Drum #{bIdx}",
                        ["pos"] = Vec3(tx, ty, tz),
                        ["yaw"] = 0,
                        ["on_defeat"] = "on_barrel_exploded",
                        ["members"] = new JsonArray { new JsonObject { ["character"] = "doom-rules:explosive_barrel" } },
                    });
                    break;
            }
        }

        JsonArray tactics =
        [
            new JsonObject
            {
                ["type"] = "tactics",
                ["id"] = "hangar_tactics",
                ["area"] = "hangar",
                ["corpse_ttl_ms"] = 0,
                ["provocation_radius"] = 10.0,
                ["turn_movement_ms"] = 2000,
                ["factions"] = new JsonObject
                {
                    ["marine"] = new JsonObject { ["hostile_to"] = new JsonArray("demons") },
                    ["demons"] = new JsonObject { ["hostile_to"] = new JsonArray("marine"), ["allies"] = new JsonArray("demons") },
                    ["hazards"] = new JsonObject { ["hostile_to"] = new JsonArray(), ["allies"] = new JsonArray() },
                },
                ["bodies"] = bodies,
            },
        ];

        File.WriteAllText(
            Path.Combine(e1m1Dir, "tactics.json"),
            tactics.ToJsonString(new JsonSerializerOptions { WriteIndented = true }) + "\n");
        Console.WriteLine($"Wrote tactics.json: {zIdx} troopers, {sIdx} breachers, {iIdx} imps, {bIdx} barrels.");
    }
}
