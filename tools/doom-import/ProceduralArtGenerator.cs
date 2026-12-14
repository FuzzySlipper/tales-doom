using System.Buffers.Binary;
using System.IO.Compression;

namespace DoomImport;

/// <summary>
/// Generates 100% original procedural 1993-VGA starter textures, sprites, portraits, and sky panorama
/// in the Phobos Industrial VGA palette (zero id Software pixels). These make modules/doom-art
/// immediately valid and playable in Milestone M1 while Milestone M2 replaces them with LoRA-crafted VGA art.
/// </summary>
internal static class ProceduralArtGenerator
{
    public static void WritePng(string path, int width, int height, byte[] rgba)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        using FileStream fs = File.Create(path);
        fs.Write([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A]);

        byte[] ihdr = new byte[13];
        BinaryPrimitives.WriteInt32BigEndian(ihdr.AsSpan(0, 4), width);
        BinaryPrimitives.WriteInt32BigEndian(ihdr.AsSpan(4, 4), height);
        ihdr[8] = 8; // bit depth
        ihdr[9] = 6; // RGBA
        WriteChunk(fs, "IHDR", ihdr);

        byte[] raw = new byte[height * (1 + width * 4)];
        for (int y = 0; y < height; y++)
        {
            int dst = y * (1 + width * 4);
            raw[dst] = 0; // filter None
            Buffer.BlockCopy(rgba, y * width * 4, raw, dst + 1, width * 4);
        }

        using MemoryStream idatMs = new();
        using (ZLibStream zlib = new(idatMs, CompressionLevel.SmallestSize, leaveOpen: true))
        {
            zlib.Write(raw, 0, raw.Length);
        }
        WriteChunk(fs, "IDAT", idatMs.ToArray());
        WriteChunk(fs, "IEND", []);
    }

    private static void WriteChunk(Stream s, string type, byte[] data)
    {
        Span<byte> lenBuf = stackalloc byte[4];
        BinaryPrimitives.WriteInt32BigEndian(lenBuf, data.Length);
        s.Write(lenBuf);
        byte[] typeBytes = System.Text.Encoding.ASCII.GetBytes(type);
        s.Write(typeBytes);
        s.Write(data);
        uint crc = Crc32(typeBytes, data);
        BinaryPrimitives.WriteUInt32BigEndian(lenBuf, crc);
        s.Write(lenBuf);
    }

    private static uint Crc32(byte[] type, byte[] data)
    {
        uint crc = 0xFFFFFFFFu;
        void Feed(byte[] buf)
        {
            foreach (byte b in buf)
            {
                crc ^= b;
                for (int k = 0; k < 8; k++)
                {
                    crc = (crc & 1) != 0 ? (crc >> 1) ^ 0xEDB88320u : crc >> 1;
                }
            }
        }
        Feed(type);
        Feed(data);
        return crc ^ 0xFFFFFFFFu;
    }

    private static void SetPixel(byte[] buf, int w, int x, int y, byte r, byte g, byte b, byte a = 255)
    {
        if (x < 0 || y < 0 || x >= w) return;
        int i = (y * w + x) * 4;
        if (i + 3 >= buf.Length) return;
        buf[i] = r; buf[i + 1] = g; buf[i + 2] = b; buf[i + 3] = a;
    }

    private static int Hash2(int x, int y, int seed)
    {
        unchecked
        {
            int h = x * 374761393 + y * 668265263 + seed * 1442695041;
            h = (h ^ (h >> 13)) * 1274126177;
            return h ^ (h >> 16);
        }
    }

    private static byte ClampByte(int v) => (byte)Math.Clamp(v, 0, 255);

    public static byte[] GenerateTexture(string categoryId, int size = 64)
    {
        byte[] px = new byte[size * size * 4];
        int seed = StringComparer.Ordinal.GetHashCode(categoryId);

        (byte R, byte G, byte B, string Pattern) spec = categoryId switch
        {
            "tex_tech_tan" => (156, 134, 96, "panel"),
            "tex_steel_wall" => (108, 116, 124, "panel"),
            "tex_brown_wall" => (116, 86, 60, "ribbed"),
            "tex_green_tech" => (86, 102, 74, "panel"),
            "tex_comp_bank" => (46, 56, 68, "computer"),
            "tex_door_blast" => (124, 128, 132, "door"),
            "tex_door_exit" => (122, 104, 96, "exitdoor"),
            "tex_door_track" => (58, 62, 66, "track"),
            "tex_exit_sign" => (178, 42, 38, "exitsign"),
            "tex_light_strip" => (232, 224, 192, "light"),
            "tex_switch_wall" => (142, 126, 98, "switch"),
            "tex_step_trim" => (114, 108, 96, "step"),
            "tex_support_strut" => (78, 82, 86, "ribbed"),
            "tex_floor_steel" => (86, 92, 98, "hex"),
            "tex_floor_cobalt" => (44, 72, 124, "carpet"),
            "tex_floor_slate" => (96, 88, 76, "hex"),
            "tex_ceil_dark" => (54, 58, 64, "grid"),
            "tex_ceil_light" => (224, 212, 172, "ceillight"),
            "tex_nukage_slime" => (58, 188, 48, "slime"),
            _ => (120, 114, 104, "panel"),
        };

        for (int y = 0; y < size; y++)
        {
            for (int x = 0; x < size; x++)
            {
                int n = (Hash2(x, y, seed) & 31) - 16;
                int dither = (((x & 1) ^ (y & 1)) == 0 ? 4 : -4);
                int r = spec.R + n / 2 + dither;
                int g = spec.G + n / 2 + dither;
                int b = spec.B + n / 2 + dither;

                switch (spec.Pattern)
                {
                    case "panel":
                        if (x % 32 == 0 || y % 32 == 0) { r -= 42; g -= 42; b -= 42; }
                        else if (x % 32 == 1 || y % 32 == 1) { r += 26; g += 26; b += 26; }
                        // Corner rivets
                        if ((x % 32 is 3 or 28) && (y % 32 is 3 or 28)) { r += 36; g += 36; b += 36; }
                        break;
                    case "ribbed":
                        if (x % 8 == 0) { r -= 34; g -= 34; b -= 34; }
                        else if (x % 8 == 1) { r += 22; g += 22; b += 22; }
                        if (y is 0 or 63 or 31) { r -= 28; g -= 28; b -= 28; }
                        break;
                    case "computer":
                        if (x % 16 == 0 || y % 16 == 0) { r = 24; g = 28; b = 34; }
                        else if ((x % 16 is >= 3 and <= 12) && (y % 16 is >= 3 and <= 10))
                        {
                            // CRT glow
                            bool blink = ((x / 16 + y / 16) % 3) == 0;
                            r = blink ? 42 : 30;
                            g = blink ? 176 : 112;
                            b = blink ? 86 : 164;
                            if (y % 2 == 0) { r -= 12; g -= 20; b -= 18; }
                        }
                        else if ((x % 16 is 4 or 7 or 10) && y % 16 == 13)
                        {
                            r = 216; g = 62; b = 48;
                        }
                        break;
                    case "door":
                        if (x is < 4 or > 59 || y is < 4 or > 59) { r -= 38; g -= 38; b -= 38; }
                        if (Math.Abs(x - 32) <= 1) { r -= 48; g -= 48; b -= 48; }
                        if ((y is >= 26 and <= 37) && ((x + y) % 8 < 4)) { r = 212; g = 166; b = 42; }
                        else if (y is >= 26 and <= 37) { r = 34; g = 36; b = 40; }
                        break;
                    case "exitdoor":
                        if (x is < 5 or > 58 || y is < 5 or > 58) { r -= 42; g -= 42; b -= 42; }
                        if (y is >= 20 and <= 42 && x is >= 14 and <= 49) { r = 186; g = 42; b = 38; }
                        if (y is >= 24 and <= 38 && x is >= 18 and <= 45 && ((x + y) % 6 == 0)) { r = 236; g = 218; b = 188; }
                        break;
                    case "track":
                        if (x % 4 < 2) { r -= 24; g -= 24; b -= 24; }
                        if (y % 8 == 0) { r += 20; g += 20; b += 20; }
                        break;
                    case "exitsign":
                        if (x is < 4 or > 59 || y is < 4 or > 59) { r = 46; g = 48; b = 52; }
                        else if (y is >= 18 and <= 44 && x is >= 10 and <= 53) { r = 228; g = 58; b = 48; }
                        break;
                    case "light":
                        if (x is < 6 or > 57) { r = 56; g = 60; b = 66; }
                        else if (y % 8 == 0) { r -= 30; g -= 30; b -= 24; }
                        break;
                    case "switch":
                        if (x is >= 20 and <= 43 && y is >= 20 and <= 43) { r = 42; g = 46; b = 52; }
                        if (x is >= 25 and <= 38 && y is >= 25 and <= 38) { r = 212; g = 56; b = 42; }
                        break;
                    case "step":
                        if (y % 16 is 0 or 1) { r += 34; g += 34; b += 34; }
                        if (y % 16 is 14 or 15) { r -= 36; g -= 36; b -= 36; }
                        break;
                    case "hex":
                        if ((x % 16 == 0) || (y % 16 == 0)) { r -= 26; g -= 26; b -= 26; }
                        if (((x + y) % 16) == 8) { r += 14; g += 14; b += 14; }
                        break;
                    case "carpet":
                        if ((x % 8 == 0) || (y % 8 == 0)) { r -= 10; g -= 12; b -= 16; }
                        break;
                    case "grid":
                        if (x % 16 == 0 || y % 16 == 0) { r -= 18; g -= 18; b -= 18; }
                        break;
                    case "ceillight":
                        if (x is < 8 or > 55 || y is < 8 or > 55) { r = 56; g = 60; b = 66; }
                        break;
                    case "slime":
                        double wave = Math.Sin(x * 0.25) + Math.Cos(y * 0.25 + x * 0.12);
                        r = (int)(36 + wave * 18);
                        g = (int)(168 + wave * 36);
                        b = (int)(34 + wave * 14);
                        if (((x * 7 + y * 13) % 47) == 0) { r = 136; g = 242; b = 96; }
                        break;
                }

                SetPixel(px, size, x, y, ClampByte(r), ClampByte(g), ClampByte(b));
            }
        }

        return px;
    }

    public static byte[] GenerateSkyPanorama(int width = 512, int height = 256)
    {
        byte[] px = new byte[width * height * 4];
        for (int y = 0; y < height; y++)
        {
            double ny = (double)y / height;
            for (int x = 0; x < width; x++)
            {
                double ang = (double)x / width * Math.PI * 2.0;
                // Seamless periodic mountain silhouette around 360 deg.
                double ridge1 = 0.56 - 0.14 * Math.Sin(ang * 2.0 + 0.4) - 0.08 * Math.Cos(ang * 5.0 - 1.1) - 0.04 * Math.Sin(ang * 11.0);
                double ridge2 = 0.64 - 0.10 * Math.Cos(ang * 3.0 + 1.2) - 0.06 * Math.Sin(ang * 7.0 + 0.5) - 0.03 * Math.Cos(ang * 13.0);
                int dither = (((x & 1) ^ (y & 1)) == 0 ? 3 : -3);
                int r, g, b;
                if (ny < ridge1)
                {
                    // Overcast Phobos sky clouds
                    double cloud = Math.Sin(ang * 3.0 + ny * 8.0) * 0.5 + Math.Cos(ang * 6.0 - ny * 5.0) * 0.5;
                    double t = ny / Math.Max(0.01, ridge1);
                    r = (int)(84 + t * 52 + cloud * 18) + dither;
                    g = (int)(92 + t * 54 + cloud * 18) + dither;
                    b = (int)(108 + t * 56 + cloud * 16) + dither;
                }
                else if (ny < ridge2)
                {
                    // Far slate ridge
                    r = 62 + dither; g = 68 + dither; b = 78 + dither;
                }
                else
                {
                    // Near craggy dark peak
                    double rock = Math.Sin(ang * 19.0 + ny * 24.0) * 10;
                    r = (int)(38 + rock) + dither;
                    g = (int)(42 + rock) + dither;
                    b = (int)(48 + rock) + dither;
                }
                SetPixel(px, width, x, y, ClampByte(r), ClampByte(g), ClampByte(b));
            }
        }
        return px;
    }

    public static byte[] GenerateBillboardSprite(string kind, int size = 64)
    {
        byte[] px = new byte[size * size * 4];
        (byte R, byte G, byte B, byte AccentR, byte AccentG, byte AccentB) pal = kind switch
        {
            "zombieman" => (112, 124, 88, 186, 48, 42),
            "shotgun_guy" => (68, 72, 78, 198, 46, 42),
            "imp" => (136, 78, 46, 236, 152, 42),
            "barrel" => (96, 102, 108, 76, 218, 62),
            "marine_portrait" => (96, 122, 86, 212, 174, 140),
            "pickup_health" => (216, 222, 226, 206, 38, 38),
            "pickup_armor_green" => (62, 148, 72, 142, 216, 134),
            "pickup_armor_blue" => (46, 92, 188, 126, 178, 242),
            "pickup_ammo" => (148, 128, 72, 218, 186, 74),
            "pickup_weapon" => (78, 84, 92, 156, 108, 68),
            _ => (140, 140, 140, 220, 180, 80),
        };

        for (int y = 0; y < size; y++)
        {
            for (int x = 0; x < size; x++)
            {
                int cx = x - size / 2;
                bool draw = false;
                bool accent = false;

                if (kind == "barrel")
                {
                    if (Math.Abs(cx) <= 14 && y is >= 18 and <= 58)
                    {
                        draw = true;
                        if (y is >= 18 and <= 23) accent = true; // glowing slime top
                        if (y is 30 or 46) { accent = false; }
                    }
                }
                else if (kind == "marine_portrait")
                {
                    draw = true;
                    if (Math.Abs(cx) <= 18 && y is >= 10 and <= 54) accent = true;
                }
                else if (kind.StartsWith("pickup_", StringComparison.Ordinal))
                {
                    if (Math.Abs(cx) <= 14 && y is >= 32 and <= 58)
                    {
                        draw = true;
                        if (Math.Abs(cx) <= 4 || Math.Abs(y - 45) <= 3) accent = true;
                    }
                }
                else
                {
                    // Humanoid / Demon silhouette
                    bool head = (cx * cx + (y - 16) * (y - 16)) <= 64;
                    bool torso = Math.Abs(cx) <= 12 && y is >= 24 and <= 44;
                    bool legs = (Math.Abs(cx - 5) <= 4 || Math.Abs(cx + 5) <= 4) && y is >= 44 and <= 60;
                    draw = head || torso || legs;
                    if (head && y is >= 14 and <= 17 && (Math.Abs(cx - 3) <= 1 || Math.Abs(cx + 3) <= 1)) accent = true;
                    if (torso && Math.Abs(cx) <= 6 && y is >= 28 and <= 36) accent = true;
                }

                if (!draw) continue;
                int shade = (cx < 0 ? 14 : -14) + (((x ^ y) & 1) == 0 ? 5 : -5);
                byte r = ClampByte((accent ? pal.AccentR : pal.R) + shade);
                byte g = ClampByte((accent ? pal.AccentG : pal.G) + shade);
                byte b = ClampByte((accent ? pal.AccentB : pal.B) + shade);
                SetPixel(px, size, x, y, r, g, b, 255);
            }
        }
        return px;
    }
}
