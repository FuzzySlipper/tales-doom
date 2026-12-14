using System.Buffers.Binary;
using System.Numerics;

namespace DoomImport;

internal sealed record DoomVertex(double X, double Y);

internal sealed record DoomLinedef(
    int StartVertex,
    int EndVertex,
    int Flags,
    int LineType,
    int SectorTag,
    int FrontSidedef,
    int BackSidedef);

internal sealed record DoomSidedef(
    int XOffset,
    int YOffset,
    string UpperTexture,
    string LowerTexture,
    string MiddleTexture,
    int Sector);

internal sealed record DoomSector(
    int FloorHeight,
    int CeilingHeight,
    string FloorTexture,
    string CeilingTexture,
    int LightLevel,
    int Special,
    int Tag);

internal sealed record DoomThing(
    int X,
    int Y,
    int Angle,
    int Type,
    int Options);

internal sealed record DoomLevel(
    string MapName,
    IReadOnlyList<DoomVertex> Vertices,
    IReadOnlyList<DoomLinedef> Linedefs,
    IReadOnlyList<DoomSidedef> Sidedefs,
    IReadOnlyList<DoomSector> Sectors,
    IReadOnlyList<DoomThing> Things);

internal sealed record SectorBounds(
    double MinX,
    double MaxX,
    double MinY,
    double MaxY,
    double CenterX,
    double CenterY,
    double FloorZ,
    double CeilZ);

/// <summary>
/// Builds a multi-part PRMESH02 binary mesh (Engine axes: X east, Y up, Z south) from E1M1 sector/linedef data,
/// triangulating arbitrary concave Doom sectors with inner pillar holes and separating doors, lowering floors,
/// and cycling lifts into movable PRMESH02 door parts.
/// </summary>
internal sealed class E1M1MeshBuilder
{
    public const double Scale = 32.0; // 32 Doom units = 1.0 Tales/Engine metre

    private readonly DoomLevel _level;
    private readonly double _minDoomX;
    private readonly double _maxDoomY;
    private readonly double _minDoomZ;
    private readonly Dictionary<string, int> _materialIndices = new(StringComparer.OrdinalIgnoreCase);
    private readonly List<string> _materialNames = [];

    public E1M1MeshBuilder(DoomLevel level)
    {
        _level = level;
        _minDoomX = level.Vertices.Min(v => v.X);
        _maxDoomY = level.Vertices.Max(v => v.Y);
        _minDoomZ = level.Sectors.Min(s => s.FloorHeight);
    }

    public IReadOnlyList<string> Materials => _materialNames;

    public double WorldWidth => (_level.Vertices.Max(v => v.X) - _minDoomX) / Scale;
    public double WorldDepth => (_maxDoomY - _level.Vertices.Min(v => v.Y)) / Scale;
    public double WorldHeight => (_level.Sectors.Max(s => s.CeilingHeight) - _minDoomZ) / Scale;

    public (double X, double Y) ToTalesXY(double doomX, double doomY) =>
        ((doomX - _minDoomX) / Scale, (_maxDoomY - doomY) / Scale);

    public double ToTalesZ(double doomH) => (doomH - _minDoomZ) / Scale;

    public Vector3 ToEngine(double doomX, double doomY, double doomH)
    {
        (double tx, double ty) = ToTalesXY(doomX, doomY);
        double tz = ToTalesZ(doomH);
        return new Vector3((float)tx, (float)tz, (float)ty);
    }

    public int MaterialIndex(string doomTex)
    {
        string key = string.IsNullOrWhiteSpace(doomTex) || doomTex == "-" ? "STARTAN3" : doomTex.ToUpperInvariant();
        if (!_materialIndices.TryGetValue(key, out int idx))
        {
            idx = _materialNames.Count;
            _materialNames.Add(key);
            _materialIndices[key] = idx;
        }
        return idx;
    }

    /// <summary>Computes lowest or highest adjacent sector floor/ceiling height in Doom units.</summary>
    public int LowestAdjacentCeiling(int sectorId)
    {
        int best = int.MaxValue;
        foreach (DoomLinedef line in _level.Linedefs)
        {
            if (line.BackSidedef < 0) continue;
            int fs = _level.Sidedefs[line.FrontSidedef].Sector;
            int bs = _level.Sidedefs[line.BackSidedef].Sector;
            if (fs == sectorId && bs != sectorId) best = Math.Min(best, _level.Sectors[bs].CeilingHeight);
            if (bs == sectorId && fs != sectorId) best = Math.Min(best, _level.Sectors[fs].CeilingHeight);
        }
        return best == int.MaxValue ? _level.Sectors[sectorId].FloorHeight + 72 : best;
    }

    public int LowestAdjacentFloor(int sectorId)
    {
        int best = int.MaxValue;
        foreach (DoomLinedef line in _level.Linedefs)
        {
            if (line.BackSidedef < 0) continue;
            int fs = _level.Sidedefs[line.FrontSidedef].Sector;
            int bs = _level.Sidedefs[line.BackSidedef].Sector;
            if (fs == sectorId && bs != sectorId) best = Math.Min(best, _level.Sectors[bs].FloorHeight);
            if (bs == sectorId && fs != sectorId) best = Math.Min(best, _level.Sectors[fs].FloorHeight);
        }
        return best == int.MaxValue ? _level.Sectors[sectorId].FloorHeight - 64 : best;
    }

    public SectorBounds GetSectorBounds(int sectorId)
    {
        List<DoomVertex> pts = [];
        foreach (DoomLinedef l in _level.Linedefs)
        {
            int fs = _level.Sidedefs[l.FrontSidedef].Sector;
            int bs = l.BackSidedef >= 0 ? _level.Sidedefs[l.BackSidedef].Sector : -1;
            if (fs == sectorId || bs == sectorId)
            {
                pts.Add(_level.Vertices[l.StartVertex]);
                pts.Add(_level.Vertices[l.EndVertex]);
            }
        }
        if (pts.Count == 0)
        {
            return new SectorBounds(0, 1, 0, 1, 0.5, 0.5, 0, 2);
        }

        double minX = double.MaxValue, maxX = double.MinValue;
        double minY = double.MaxValue, maxY = double.MinValue;
        foreach (DoomVertex p in pts)
        {
            (double tx, double ty) = ToTalesXY(p.X, p.Y);
            minX = Math.Min(minX, tx); maxX = Math.Max(maxX, tx);
            minY = Math.Min(minY, ty); maxY = Math.Max(maxY, ty);
        }
        DoomSector s = _level.Sectors[sectorId];
        return new SectorBounds(minX, maxX, minY, maxY, (minX + maxX) * 0.5, (minY + maxY) * 0.5, ToTalesZ(s.FloorHeight), ToTalesZ(s.CeilingHeight));
    }

    public int FindSectorAt(double doomX, double doomY)
    {
        for (int s = 0; s < _level.Sectors.Count; s++)
        {
            List<List<int>> loops = ExtractSectorLoops(s);
            if (PointInSectorLoops(doomX, doomY, loops))
            {
                return s;
            }
        }
        // Fallback: closest sector centroid
        int closest = 0;
        double bestDist = double.MaxValue;
        (double tx, double ty) = ToTalesXY(doomX, doomY);
        for (int s = 0; s < _level.Sectors.Count; s++)
        {
            SectorBounds b = GetSectorBounds(s);
            double d = Math.Pow(b.CenterX - tx, 2) + Math.Pow(b.CenterY - ty, 2);
            if (d < bestDist) { bestDist = d; closest = s; }
        }
        return closest;
    }

    public sealed record BuiltMover(
        int PartDoorIndex,
        string Id,
        int SectorId,
        string Kind, // "door" | "floor" | "lift"
        Vector3 TravelEngine,
        int DurationMs,
        int AutoCloseMs,
        SectorBounds Bounds);

    public (byte[] PrMeshBytes, IReadOnlyList<BuiltMover> Movers) Build(
        IReadOnlyList<int> doorSectors,
        IReadOnlyList<(int SectorId, string Id, int TargetFloorOffset)> loweringFloors,
        IReadOnlyList<(int SectorId, string Id, int WaitMs)> lifts)
    {
        HashSet<int> doorSet = [.. doorSectors];
        Dictionary<int, (string Id, int TargetOffset)> floorMap = loweringFloors.ToDictionary(x => x.SectorId, x => (x.Id, x.TargetFloorOffset));
        Dictionary<int, (string Id, int WaitMs)> liftMap = lifts.ToDictionary(x => x.SectorId, x => (x.Id, x.WaitMs));

        PartBuffer staticPart = new(null);
        List<PartBuffer> moverParts = [];
        List<BuiltMover> movers = [];

        Dictionary<int, PartBuffer> doorBuffers = [];
        Dictionary<int, int> doorOpenCeil = [];
        int nextDoorIdx = 0;

        foreach (int secId in doorSectors)
        {
            int adjCeil = LowestAdjacentCeiling(secId);
            int openCeil = adjCeil - 4;
            int closedFloor = _level.Sectors[secId].FloorHeight;
            double liftMeters = Math.Max(0.5, (openCeil - closedFloor) / Scale);
            Vector3 travel = new(0f, (float)liftMeters, 0f);
            int idx = nextDoorIdx++;
            PartBuffer buf = new(idx, travel);
            doorBuffers[secId] = buf;
            doorOpenCeil[secId] = openCeil;
            moverParts.Add(buf);
            movers.Add(new BuiltMover(idx, $"door_sec{secId}", secId, "door", travel, 960, 4280, GetSectorBounds(secId)));
        }

        Dictionary<int, (PartBuffer Buf, int TargetFloor)> floorBuffers = [];
        foreach (var (secId, id, offset) in loweringFloors)
        {
            int curFloor = _level.Sectors[secId].FloorHeight;
            int targetFloor = LowestAdjacentFloor(secId) + offset;
            double dropMeters = (targetFloor - curFloor) / Scale; // negative
            Vector3 travel = new(0f, (float)dropMeters, 0f);
            int idx = nextDoorIdx++;
            PartBuffer buf = new(idx, travel);
            floorBuffers[secId] = (buf, targetFloor);
            moverParts.Add(buf);
            movers.Add(new BuiltMover(idx, id, secId, "floor", travel, 1000, 0, GetSectorBounds(secId)));
        }

        Dictionary<int, (PartBuffer Buf, int TargetFloor)> liftBuffers = [];
        foreach (var (secId, id, waitMs) in lifts)
        {
            int curFloor = _level.Sectors[secId].FloorHeight;
            int targetFloor = LowestAdjacentFloor(secId);
            double dropMeters = (targetFloor - curFloor) / Scale; // negative
            Vector3 travel = new(0f, (float)dropMeters, 0f);
            int idx = nextDoorIdx++;
            PartBuffer buf = new(idx, travel);
            liftBuffers[secId] = (buf, targetFloor);
            moverParts.Add(buf);
            movers.Add(new BuiltMover(idx, id, secId, "lift", travel, 1100, waitMs, GetSectorBounds(secId)));
        }

        // 1. Emit sector floors & ceilings.
        for (int s = 0; s < _level.Sectors.Count; s++)
        {
            DoomSector sec = _level.Sectors[s];
            List<List<int>> loops = ExtractSectorLoops(s);
            if (loops.Count == 0) continue;
            List<(int A, int B, int C)> tris = TriangulateSector(loops);
            if (tris.Count == 0) continue;

            // Floor: goes to movable part for lowering floors/lifts, else static part.
            if (floorBuffers.TryGetValue(s, out var fMover))
            {
                EmitHorizontal(fMover.Buf, tris, sec.FloorHeight, up: true, MaterialIndex(sec.FloorTexture));
            }
            else if (liftBuffers.TryGetValue(s, out var lMover))
            {
                EmitHorizontal(lMover.Buf, tris, sec.FloorHeight, up: true, MaterialIndex(sec.FloorTexture));
            }
            else
            {
                EmitHorizontal(staticPart, tris, sec.FloorHeight, up: true, MaterialIndex(sec.FloorTexture));
            }

            // Ceiling: skip F_SKY1 so sky panorama shows; for closed doors, put underside in door part AND static recess ceiling above!
            if (doorBuffers.TryGetValue(s, out PartBuffer? dBuf))
            {
                int openC = doorOpenCeil[s];
                // Underside of the moving door panel (at closedFloor, moves up with door).
                EmitHorizontal(dBuf, tris, sec.FloorHeight, up: false, MaterialIndex(sec.CeilingTexture));
                // Static ceiling of the door recess above it.
                EmitHorizontal(staticPart, tris, openC + 4, up: false, MaterialIndex(sec.CeilingTexture));
            }
            else if (!string.Equals(sec.CeilingTexture, "F_SKY1", StringComparison.OrdinalIgnoreCase))
            {
                EmitHorizontal(staticPart, tris, sec.CeilingHeight, up: false, MaterialIndex(sec.CeilingTexture));
            }
        }

        // 2. Emit linedef walls.
        foreach (DoomLinedef line in _level.Linedefs)
        {
            DoomVertex v0 = _level.Vertices[line.StartVertex];
            DoomVertex v1 = _level.Vertices[line.EndVertex];
            DoomSidedef frontSide = _level.Sidedefs[line.FrontSidedef];
            DoomSector frontSec = _level.Sectors[frontSide.Sector];

            if (line.BackSidedef < 0)
            {
                // 1-sided solid wall.
                int top = doorOpenCeil.TryGetValue(frontSide.Sector, out int oc) ? oc + 4 : frontSec.CeilingHeight;
                if (top > frontSec.FloorHeight)
                {
                    EmitWall(staticPart, v0, v1, frontSec.FloorHeight, top, MaterialIndex(frontSide.MiddleTexture));
                }
                continue;
            }

            DoomSidedef backSide = _level.Sidedefs[line.BackSidedef];
            DoomSector backSec = _level.Sectors[backSide.Sector];

            bool frontIsDoor = doorSet.Contains(frontSide.Sector);
            bool backIsDoor = doorSet.Contains(backSide.Sector);

            // Handle door doorway panels (front or back sector is a closed door sector).
            if (frontIsDoor || backIsDoor)
            {
                int doorSecId = backIsDoor ? backSide.Sector : frontSide.Sector;
                DoomSector dSec = _level.Sectors[doorSecId];
                DoomSector otherSec = backIsDoor ? frontSec : backSec;
                DoomSidedef outerSide = backIsDoor ? frontSide : backSide;
                PartBuffer dBuf = doorBuffers[doorSecId];
                int openC = doorOpenCeil[doorSecId];

                // Door leaf face facing into otherSec, from door floor up to openCeil.
                string doorTex = outerSide.UpperTexture != "-" ? outerSide.UpperTexture : "BIGDOOR2";
                if (backIsDoor)
                {
                    EmitWall(dBuf, v0, v1, dSec.FloorHeight, openC, MaterialIndex(doorTex));
                }
                else
                {
                    EmitWall(dBuf, v1, v0, dSec.FloorHeight, openC, MaterialIndex(doorTex));
                }

                // Static upper header above the open door frame if otherSec ceiling is taller.
                if (otherSec.CeilingHeight > openC + 4)
                {
                    string hdrTex = outerSide.UpperTexture != "-" ? outerSide.UpperTexture : "STARTAN3";
                    if (backIsDoor) EmitWall(staticPart, v0, v1, openC + 4, otherSec.CeilingHeight, MaterialIndex(hdrTex));
                    else EmitWall(staticPart, v1, v0, openC + 4, otherSec.CeilingHeight, MaterialIndex(hdrTex));
                }

                // Static lower step if floor heights differ.
                if (otherSec.FloorHeight < dSec.FloorHeight)
                {
                    string lowTex = outerSide.LowerTexture != "-" ? outerSide.LowerTexture : "STEP1";
                    if (backIsDoor) EmitWall(staticPart, v0, v1, otherSec.FloorHeight, dSec.FloorHeight, MaterialIndex(lowTex));
                    else EmitWall(staticPart, v1, v0, otherSec.FloorHeight, dSec.FloorHeight, MaterialIndex(lowTex));
                }
                continue;
            }

            // Standard 2-sided linedef.
            bool bothSky = string.Equals(frontSec.CeilingTexture, "F_SKY1", StringComparison.OrdinalIgnoreCase)
                && string.Equals(backSec.CeilingTexture, "F_SKY1", StringComparison.OrdinalIgnoreCase);

            // Upper walls
            if (!bothSky)
            {
                if (frontSec.CeilingHeight > backSec.CeilingHeight && frontSide.UpperTexture != "-")
                {
                    EmitWall(staticPart, v0, v1, backSec.CeilingHeight, frontSec.CeilingHeight, MaterialIndex(frontSide.UpperTexture));
                }
                if (backSec.CeilingHeight > frontSec.CeilingHeight && backSide.UpperTexture != "-")
                {
                    EmitWall(staticPart, v1, v0, frontSec.CeilingHeight, backSec.CeilingHeight, MaterialIndex(backSide.UpperTexture));
                }
            }

            // Lower walls (attach skirt to moving floor/lift part if the higher floor moves!)
            if (backSec.FloorHeight > frontSec.FloorHeight)
            {
                string tex = frontSide.LowerTexture != "-" ? frontSide.LowerTexture : "STARTAN3";
                if (floorBuffers.TryGetValue(backSide.Sector, out var fBack))
                {
                    EmitWall(fBack.Buf, v0, v1, Math.Min(frontSec.FloorHeight, fBack.TargetFloor), backSec.FloorHeight, MaterialIndex(tex));
                }
                else if (liftBuffers.TryGetValue(backSide.Sector, out var lBack))
                {
                    EmitWall(lBack.Buf, v0, v1, Math.Min(frontSec.FloorHeight, lBack.TargetFloor), backSec.FloorHeight, MaterialIndex(tex));
                }
                else
                {
                    EmitWall(staticPart, v0, v1, frontSec.FloorHeight, backSec.FloorHeight, MaterialIndex(tex));
                }
            }
            if (frontSec.FloorHeight > backSec.FloorHeight)
            {
                string tex = backSide.LowerTexture != "-" ? backSide.LowerTexture : "STARTAN3";
                if (floorBuffers.TryGetValue(frontSide.Sector, out var fFront))
                {
                    EmitWall(fFront.Buf, v1, v0, Math.Min(backSec.FloorHeight, fFront.TargetFloor), frontSec.FloorHeight, MaterialIndex(tex));
                }
                else if (liftBuffers.TryGetValue(frontSide.Sector, out var lFront))
                {
                    EmitWall(lFront.Buf, v1, v0, Math.Min(backSec.FloorHeight, lFront.TargetFloor), frontSec.FloorHeight, MaterialIndex(tex));
                }
                else
                {
                    EmitWall(staticPart, v1, v0, backSec.FloorHeight, frontSec.FloorHeight, MaterialIndex(tex));
                }
            }

            // Middle wall on 2-sided linedef (if any)
            int midBot = Math.Max(frontSec.FloorHeight, backSec.FloorHeight);
            int midTop = Math.Min(frontSec.CeilingHeight, backSec.CeilingHeight);
            if (midTop > midBot)
            {
                if (frontSide.MiddleTexture != "-")
                {
                    EmitWall(staticPart, v0, v1, midBot, midTop, MaterialIndex(frontSide.MiddleTexture));
                }
                if (backSide.MiddleTexture != "-")
                {
                    EmitWall(staticPart, v1, v0, midBot, midTop, MaterialIndex(backSide.MiddleTexture));
                }
            }
        }

        List<PartBuffer> allParts = [staticPart, .. moverParts.Where(p => p.TriangleCount > 0)];
        byte[] binary = SerializePrMesh02(allParts);
        return (binary, movers);
    }

    private void EmitHorizontal(PartBuffer part, List<(int A, int B, int C)> tris, int height, bool up, int matIdx)
    {
        Vector3 normal = up ? Vector3.UnitY : -Vector3.UnitY;
        foreach (var (ia, ib, ic) in tris)
        {
            DoomVertex va = _level.Vertices[ia];
            DoomVertex vb = _level.Vertices[ib];
            DoomVertex vc = _level.Vertices[ic];
            Vector3 pa = ToEngine(va.X, va.Y, height);
            Vector3 pb = ToEngine(vb.X, vb.Y, height);
            Vector3 pc = ToEngine(vc.X, vc.Y, height);

            // Check orientation: (pb - pa) x (pc - pa) Y sign.
            Vector3 cross = Vector3.Cross(pb - pa, pc - pa);
            bool pointsUp = cross.Y >= 0;
            if (up != pointsUp)
            {
                (pb, pc) = (pc, pb);
            }

            Vector2 Uv(Vector3 p) => new(p.X / 2.0f, p.Z / 2.0f);
            part.AddTriangle(matIdx, pa, pb, pc, normal, Uv(pa), Uv(pb), Uv(pc));
        }
    }

    private void EmitWall(PartBuffer part, DoomVertex v0, DoomVertex v1, int botH, int topH, int matIdx)
    {
        if (topH <= botH) return;
        Vector3 p0Bot = ToEngine(v0.X, v0.Y, botH);
        Vector3 p1Bot = ToEngine(v1.X, v1.Y, botH);
        Vector3 p1Top = ToEngine(v1.X, v1.Y, topH);
        Vector3 p0Top = ToEngine(v0.X, v0.Y, topH);

        float dx = p1Bot.X - p0Bot.X;
        float dz = p1Bot.Z - p0Bot.Z;
        float len = MathF.Sqrt(dx * dx + dz * dz);
        if (len < 1e-4f) return;

        Vector3 normal = Vector3.Normalize(new Vector3(-dz, 0f, dx));
        float h = (float)((topH - botH) / Scale);
        float uMax = len / 2.0f; // 64 Doom units = 2.0 m
        float vMax = h / 2.0f;

        Vector2 uv00 = new(0f, vMax);
        Vector2 uv10 = new(uMax, vMax);
        Vector2 uv11 = new(uMax, 0f);
        Vector2 uv01 = new(0f, 0f);

        part.AddTriangle(matIdx, p0Bot, p1Bot, p1Top, normal, uv00, uv10, uv11);
        part.AddTriangle(matIdx, p0Bot, p1Top, p0Top, normal, uv00, uv11, uv01);
    }

    // --- Polygon Loop Extraction & Ear-Clipping Triangulation (with Hole Bridging) ---

    private List<List<int>> ExtractSectorLoops(int sectorId)
    {
        // Collect directed half-edges bounding sectorId (skip internal 2-sided linedefs with same sector on both sides).
        Dictionary<int, List<int>> outgoing = [];
        foreach (DoomLinedef l in _level.Linedefs)
        {
            int fs = _level.Sidedefs[l.FrontSidedef].Sector;
            int bs = l.BackSidedef >= 0 ? _level.Sidedefs[l.BackSidedef].Sector : -1;
            if (fs == bs) continue;
            if (fs == sectorId)
            {
                if (!outgoing.TryGetValue(l.StartVertex, out var list)) outgoing[l.StartVertex] = list = [];
                list.Add(l.EndVertex);
            }
            if (bs == sectorId)
            {
                if (!outgoing.TryGetValue(l.EndVertex, out var list)) outgoing[l.EndVertex] = list = [];
                list.Add(l.StartVertex);
            }
        }

        List<List<int>> loops = [];
        while (true)
        {
            int start = -1;
            foreach (var kv in outgoing)
            {
                if (kv.Value.Count > 0) { start = kv.Key; break; }
            }
            if (start < 0) break;

            List<int> loop = [];
            int prev = -1;
            int curr = start;
            int safety = 0;
            while (safety++ < 2048)
            {
                loop.Add(curr);
                if (!outgoing.TryGetValue(curr, out var nexts) || nexts.Count == 0) break;
                int pickIdx = 0;
                if (nexts.Count > 1 && prev >= 0)
                {
                    // Pick rightmost turn to keep loops non-crossing.
                    DoomVertex vp = _level.Vertices[prev];
                    DoomVertex vc = _level.Vertices[curr];
                    double inAng = Math.Atan2(vc.Y - vp.Y, vc.X - vp.X);
                    double bestTurn = double.MaxValue;
                    for (int i = 0; i < nexts.Count; i++)
                    {
                        DoomVertex vn = _level.Vertices[nexts[i]];
                        double outAng = Math.Atan2(vn.Y - vc.Y, vn.X - vc.X);
                        double turn = NormalizeAngle(inAng + Math.PI - outAng);
                        if (turn < bestTurn) { bestTurn = turn; pickIdx = i; }
                    }
                }
                int next = nexts[pickIdx];
                nexts.RemoveAt(pickIdx);
                prev = curr;
                curr = next;
                if (curr == start) break;
            }
            if (loop.Count >= 3)
            {
                loops.Add(loop);
            }
        }

        return loops;
    }

    private static double NormalizeAngle(double a)
    {
        while (a <= 0) a += Math.PI * 2;
        while (a > Math.PI * 2) a -= Math.PI * 2;
        return a;
    }

    private double SignedAreaDoom(List<int> loop)
    {
        double area = 0;
        for (int i = 0; i < loop.Count; i++)
        {
            DoomVertex a = _level.Vertices[loop[i]];
            DoomVertex b = _level.Vertices[loop[(i + 1) % loop.Count]];
            area += (a.X * b.Y) - (b.X * a.Y);
        }
        return area * 0.5;
    }

    private bool PointInLoopDoom(double x, double y, List<int> loop)
    {
        bool inside = false;
        for (int i = 0, j = loop.Count - 1; i < loop.Count; j = i++)
        {
            DoomVertex vi = _level.Vertices[loop[i]];
            DoomVertex vj = _level.Vertices[loop[j]];
            if (((vi.Y > y) != (vj.Y > y)) && (x < (vj.X - vi.X) * (y - vi.Y) / (vj.Y - vi.Y) + vi.X))
            {
                inside = !inside;
            }
        }
        return inside;
    }

    private bool PointInSectorLoops(double x, double y, List<List<int>> loops)
    {
        int count = 0;
        foreach (var loop in loops)
        {
            if (PointInLoopDoom(x, y, loop)) count++;
        }
        return (count % 2) == 1;
    }

    private List<(int A, int B, int C)> TriangulateSector(List<List<int>> rawLoops)
    {
        // In Doom, front-side of linedef is RIGHT -> outer loops are CW (negative signed area), holes are CCW (positive).
        // Separate outer loops and holes by containment parity.
        List<List<int>> loops = rawLoops.Where(l => Math.Abs(SignedAreaDoom(l)) > 1e-3).ToList();
        if (loops.Count == 0) return [];

        List<List<int>> outers = [];
        List<List<int>> holes = [];
        for (int i = 0; i < loops.Count; i++)
        {
            DoomVertex sample = _level.Vertices[loops[i][0]];
            int parents = 0;
            for (int j = 0; j < loops.Count; j++)
            {
                if (i == j) continue;
                if (Math.Abs(SignedAreaDoom(loops[j])) > Math.Abs(SignedAreaDoom(loops[i]))
                    && PointInLoopDoom(sample.X, sample.Y, loops[j]))
                {
                    parents++;
                }
            }
            if (parents % 2 == 0) outers.Add(loops[i]);
            else holes.Add(loops[i]);
        }

        List<(int A, int B, int C)> result = [];
        foreach (List<int> outerRaw in outers)
        {
            // Normalize outer to CCW (positive area) for ear clipping.
            List<int> poly = SignedAreaDoom(outerRaw) > 0 ? [.. outerRaw] : outerRaw.AsEnumerable().Reverse().ToList();

            // Attach holes contained in this outer loop (normalized to CW, negative area).
            List<List<int>> myHoles = [];
            foreach (List<int> hRaw in holes)
            {
                DoomVertex hs = _level.Vertices[hRaw[0]];
                if (PointInLoopDoom(hs.X, hs.Y, poly))
                {
                    List<int> h = SignedAreaDoom(hRaw) < 0 ? [.. hRaw] : hRaw.AsEnumerable().Reverse().ToList();
                    myHoles.Add(h);
                }
            }

            // Sort holes by rightmost vertex descending (standard Eberly bridging).
            myHoles.Sort((a, b) => b.Max(v => _level.Vertices[v].X).CompareTo(a.Max(v => _level.Vertices[v].X)));
            foreach (List<int> hole in myHoles)
            {
                poly = BridgeHole(poly, hole);
            }

            result.AddRange(EarClip(poly));
        }

        return result;
    }

    private List<int> BridgeHole(List<int> outer, List<int> hole)
    {
        // Find rightmost vertex in hole.
        int hIdx = 0;
        double maxX = double.MinValue;
        for (int i = 0; i < hole.Count; i++)
        {
            double x = _level.Vertices[hole[i]].X;
            if (x > maxX) { maxX = x; hIdx = i; }
        }
        DoomVertex hp = _level.Vertices[hole[hIdx]];

        // Pick closest visible outer vertex to the right (or nearest overall as robust fallback).
        int bestOuter = 0;
        double bestDist = double.MaxValue;
        for (int i = 0; i < outer.Count; i++)
        {
            DoomVertex op = _level.Vertices[outer[i]];
            double d = Math.Pow(op.X - hp.X, 2) + Math.Pow(op.Y - hp.Y, 2);
            if (op.X >= hp.X - 1e-4 && d < bestDist && SegmentClearOfPolygon(hp, op, outer, i, hole, hIdx))
            {
                bestDist = d;
                bestOuter = i;
            }
        }
        if (bestDist == double.MaxValue)
        {
            for (int i = 0; i < outer.Count; i++)
            {
                DoomVertex op = _level.Vertices[outer[i]];
                double d = Math.Pow(op.X - hp.X, 2) + Math.Pow(op.Y - hp.Y, 2);
                if (d < bestDist) { bestDist = d; bestOuter = i; }
            }
        }

        List<int> merged = new(outer.Count + hole.Count + 2);
        for (int i = 0; i <= bestOuter; i++) merged.Add(outer[i]);
        for (int i = 0; i < hole.Count; i++) merged.Add(hole[(hIdx + i) % hole.Count]);
        merged.Add(hole[hIdx]);
        merged.Add(outer[bestOuter]);
        for (int i = bestOuter + 1; i < outer.Count; i++) merged.Add(outer[i]);
        return merged;
    }

    private bool SegmentClearOfPolygon(DoomVertex a, DoomVertex b, List<int> outer, int skipOuter, List<int> hole, int skipHole)
    {
        for (int i = 0; i < outer.Count; i++)
        {
            int j = (i + 1) % outer.Count;
            if (i == skipOuter || j == skipOuter) continue;
            if (SegmentsIntersect(a, b, _level.Vertices[outer[i]], _level.Vertices[outer[j]])) return false;
        }
        for (int i = 0; i < hole.Count; i++)
        {
            int j = (i + 1) % hole.Count;
            if (i == skipHole || j == skipHole) continue;
            if (SegmentsIntersect(a, b, _level.Vertices[hole[i]], _level.Vertices[hole[j]])) return false;
        }
        return true;
    }

    private static bool SegmentsIntersect(DoomVertex a, DoomVertex b, DoomVertex c, DoomVertex d)
    {
        static double Cross(DoomVertex p, DoomVertex q, DoomVertex r) => (q.X - p.X) * (r.Y - p.Y) - (q.Y - p.Y) * (r.X - p.X);
        double d1 = Cross(a, b, c), d2 = Cross(a, b, d);
        double d3 = Cross(c, d, a), d4 = Cross(c, d, b);
        return ((d1 > 1e-6 && d2 < -1e-6) || (d1 < -1e-6 && d2 > 1e-6))
            && ((d3 > 1e-6 && d4 < -1e-6) || (d3 < -1e-6 && d4 > 1e-6));
    }

    private List<(int A, int B, int C)> EarClip(List<int> polygon)
    {
        List<int> pts = [.. polygon];
        List<(int, int, int)> tris = [];
        int guard = pts.Count * pts.Count + 64;

        while (pts.Count > 3 && guard-- > 0)
        {
            bool clipped = false;
            for (int i = 0; i < pts.Count; i++)
            {
                int prev = pts[(i - 1 + pts.Count) % pts.Count];
                int curr = pts[i];
                int next = pts[(i + 1) % pts.Count];
                if (prev == curr || curr == next || prev == next)
                {
                    pts.RemoveAt(i);
                    clipped = true;
                    break;
                }

                DoomVertex a = _level.Vertices[prev];
                DoomVertex b = _level.Vertices[curr];
                DoomVertex c = _level.Vertices[next];
                double cross = (b.X - a.X) * (c.Y - a.Y) - (b.Y - a.Y) * (c.X - a.X);
                if (cross <= 1e-5) continue; // reflex or collinear

                bool containsOther = false;
                for (int k = 0; k < pts.Count; k++)
                {
                    int v = pts[k];
                    if (v == prev || v == curr || v == next) continue;
                    if (PointInTriangle(_level.Vertices[v], a, b, c))
                    {
                        containsOther = true;
                        break;
                    }
                }
                if (containsOther) continue;

                tris.Add((prev, curr, next));
                pts.RemoveAt(i);
                clipped = true;
                break;
            }
            if (!clipped)
            {
                // Relax collinear check if numerical degeneracy remains.
                if (pts.Count >= 3)
                {
                    tris.Add((pts[0], pts[1], pts[2]));
                    pts.RemoveAt(1);
                }
            }
        }

        if (pts.Count == 3 && pts[0] != pts[1] && pts[1] != pts[2] && pts[0] != pts[2])
        {
            tris.Add((pts[0], pts[1], pts[2]));
        }

        return tris;
    }

    private static bool PointInTriangle(DoomVertex p, DoomVertex a, DoomVertex b, DoomVertex c)
    {
        static double Sign(DoomVertex p1, DoomVertex p2, DoomVertex p3) =>
            (p1.X - p3.X) * (p2.Y - p3.Y) - (p2.X - p3.X) * (p1.Y - p3.Y);
        double d1 = Sign(p, a, b);
        double d2 = Sign(p, b, c);
        double d3 = Sign(p, c, a);
        bool hasNeg = d1 < -1e-6 || d2 < -1e-6 || d3 < -1e-6;
        bool hasPos = d1 > 1e-6 || d2 > 1e-6 || d3 > 1e-6;
        return !(hasNeg && hasPos);
    }

    // --- PRMESH02 Serialization ---

    private sealed class PartBuffer
    {
        public int? DoorIndex { get; }
        public Vector3 Travel { get; }
        private readonly Dictionary<int, List<(Vector3 P, Vector3 N, Vector2 Uv)>> _byMat = [];

        public PartBuffer(int? doorIndex, Vector3 travel = default)
        {
            DoorIndex = doorIndex;
            Travel = travel;
        }

        public int TriangleCount => _byMat.Values.Sum(v => v.Count / 3);

        public void AddTriangle(int matIdx, Vector3 a, Vector3 b, Vector3 c, Vector3 normal, Vector2 uvA, Vector2 uvB, Vector2 uvC)
        {
            if (!_byMat.TryGetValue(matIdx, out var list)) _byMat[matIdx] = list = [];
            list.Add((a, normal, uvA));
            list.Add((b, normal, uvB));
            list.Add((c, normal, uvC));
        }

        public IEnumerable<(int MatIdx, List<(Vector3 P, Vector3 N, Vector2 Uv)> Verts)> Groups =>
            _byMat.OrderBy(kv => kv.Key).Select(kv => (kv.Key, kv.Value));
    }

    private static byte[] SerializePrMesh02(List<PartBuffer> parts)
    {
        List<Vector3> positions = [];
        List<Vector3> normals = [];
        List<Vector2> uvs = [];
        List<Vector3> travel = [];
        List<uint> indices = [];
        List<(int Door, int Switch, uint Flags, int VStart, int VCount, int IStart, int ICount, int GStart, int GCount)> partRows = [];
        List<(int Mat, int Start, int Count)> groups = [];

        foreach (PartBuffer part in parts)
        {
            int vStart = positions.Count;
            int iStart = indices.Count;
            int gStart = groups.Count;
            int localV = 0;
            int localI = 0;

            foreach (var (matIdx, verts) in part.Groups)
            {
                int gIStart = localI;
                foreach (var (p, n, uv) in verts)
                {
                    positions.Add(p);
                    normals.Add(n);
                    uvs.Add(uv);
                    travel.Add(part.Travel);
                    indices.Add((uint)localV++);
                    localI++;
                }
                groups.Add((matIdx, gIStart, localI - gIStart));
            }

            partRows.Add((part.DoorIndex ?? -1, -1, 0u, vStart, localV, iStart, localI, gStart, groups.Count - gStart));
        }

        int vCount = positions.Count;
        int iCount = indices.Count;
        int pCount = partRows.Count;
        int gCount = groups.Count;
        byte[] output = new byte[24 + (vCount * 44) + (iCount * 4) + (pCount * 36) + (gCount * 12)];
        "PRMESH02"u8.CopyTo(output);
        int at = 8;

        void WriteU32(uint v) { BinaryPrimitives.WriteUInt32LittleEndian(output.AsSpan(at), v); at += 4; }
        void WriteF32(float v) { BinaryPrimitives.WriteSingleLittleEndian(output.AsSpan(at), v); at += 4; }

        WriteU32((uint)vCount);
        WriteU32((uint)iCount);
        WriteU32((uint)pCount);
        WriteU32((uint)gCount);

        foreach (Vector3 p in positions) { WriteF32(p.X); WriteF32(p.Y); WriteF32(p.Z); }
        foreach (Vector3 n in normals) { WriteF32(n.X); WriteF32(n.Y); WriteF32(n.Z); }
        foreach (Vector2 uv in uvs) { WriteF32(uv.X); WriteF32(uv.Y); }
        foreach (Vector3 t in travel) { WriteF32(t.X); WriteF32(t.Y); WriteF32(t.Z); }
        foreach (uint idx in indices) { WriteU32(idx); }

        foreach (var r in partRows)
        {
            WriteU32((uint)r.Door);
            WriteU32((uint)r.Switch);
            WriteU32(r.Flags);
            WriteU32((uint)r.VStart);
            WriteU32((uint)r.VCount);
            WriteU32((uint)r.IStart);
            WriteU32((uint)r.ICount);
            WriteU32((uint)r.GStart);
            WriteU32((uint)r.GCount);
        }

        foreach (var g in groups)
        {
            WriteU32((uint)g.Mat);
            WriteU32((uint)g.Start);
            WriteU32((uint)g.Count);
        }

        return output;
    }
}
