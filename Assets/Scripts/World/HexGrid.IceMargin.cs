using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Ice-sheet margins: where an ice sheet meets the open sea its edge doesn't follow the hexes. The
    // ice runs on past the tile and falls away to a low front that wanders out in tongues and back in
    // bays across the neighbouring sea tiles, filling the notches between ice tiles, with loose floes
    // and small bergs broken off beyond it. (Between ice tiles there is no groove: the sheet is one
    // surface, UpdateCellMeshes.)
    //
    // The shelf is part of the ice tile's own mesh, so it takes the tile's material, tint and wrap
    // shift and its texture runs on without a seam, but not of its collider: a click on it still
    // picks the sea tile under it. Its outline is one field over the world (distance to the ice,
    // against a width that wanders with the noise), sampled on a lattice anchored to the world and
    // wrapping with the map, so the shelves of neighbouring ice tiles meet exactly where they split
    // a sea tile between them, and a rebuilt map (a loaded save) draws the same coast.
    public partial class HexGrid
    {
        private const float ShelfMinWidth = 0.12f; // how far the shelf reaches at least past the ice tiles' circumcircles, relative to cellSize
        private const float ShelfMaxWidth = 0.6f;  // and how much farther its tongues reach
        private const float ShelfWarp     = 0.5f;  // how far the noise pushes the outline about
        private const float ShelfSmoothing = 1.2f; // how smoothly the ice tiles' outlines merge
        private const float ShelfShoreGap  = 0.04f; // open water left between the shelf and other coasts
        private const float FloeReach     = 0.32f; // floes drift up to this far beyond the shelf front
        private const float ShelfLattice  = 1f / 10f; // sampling step, relative to cellSize
        private const float ShelfFrontLean = 0.8f;  // the front's run per unit of drop (steep, but lit as ice, not rock)
        private const float ShelfDraft     = 0.012f; // the front reaches this far below the water

        private static readonly Vector2[] EdgeDirs = BuildEdgeDirs(); // unit vectors out through each edge (60e + 30 degrees from +Z)

        private static Vector2[] BuildEdgeDirs()
        {
            var d = new Vector2[6];
            for (int e = 0; e < 6; e++) { float a = (60f * e + 30f) * Mathf.Deg2Rad; d[e] = new Vector2(Mathf.Sin(a), Mathf.Cos(a)); }
            return d;
        }

        private static bool IsIce(HexCell c) => c != null && c.Terrain != null && !c.IsWater && c.Terrain.kind == TerrainKind.IceSheet;
        private static bool IsSea(HexCell c) => c != null && c.Terrain != null && c.Terrain.kind == TerrainKind.SaltWater;

        // Which tiles are ice, as a number: when the period's dressing changes it after the tile
        // meshes were built, they are rebuilt (DressSteps)
        private int meshedIce;
        private int IceLayout()
        {
            int hash = 17;
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
                if (IsIce(cells[q, r])) hash = hash * 31 + (r * width + q);
            return hash;
        }

        // The ice tile's mesh (`tile`, cached under `tileKey`) with its shelf added past each edge
        // facing the open sea (null: none does). `n`: the tile's edge neighbours. Kept in meshCache
        // under a key of its own, so an unchanged tile isn't rebuilt; shelves no tile uses any more
        // are dropped after each pass (PruneShelves).
        private readonly HashSet<string> shelvesUsed = new();
        private Mesh IceShelfMesh(HexCell cell, Mesh tile, string tileKey, HexCell[] n)
        {
            var key = new System.Text.StringBuilder("shelf").Append(cell.Coordinates.Q).Append(',').Append(cell.Coordinates.R).Append('|').Append(tileKey);
            var seaEdges = new List<int>();
            for (int e = 0; e < 6; e++)
            {
                if (!IsSea(n[e])) continue;
                seaEdges.Add(e);
                var around = EdgeNeighbors(n[e]);
                key.Append('|').Append(e);
                for (int k = 0; k < 6; k++)
                {
                    key.Append(IsIce(around[k]) ? (char)('A' + around[k].Elevation) : '-');
                    if (around[k] != null) foreach (var f in EdgeNeighbors(around[k])) key.Append(IsIce(f) ? (char)('a' + f.Elevation) : '-');
                }
            }
            if (seaEdges.Count == 0) return null;
            string shelfKey = key.ToString();
            shelvesUsed.Add(shelfKey);
            if (meshCache.TryGetValue(shelfKey, out var cached) && cached != null) return cached;

            var verts = new List<Vector3>(tile.vertices);
            var norms = new List<Vector3>(tile.normals);
            var uvs   = new List<Vector2>(); tile.GetUVs(0, uvs);
            var tris  = new List<int>(tile.triangles);
            int before = verts.Count;
            var basePos = cell.Coordinates.ToWorldPosition(cellSize);
            foreach (int e in seaEdges) AddShelf(verts, norms, uvs, tris, new Vector2(basePos.x, basePos.z), e, n[e]);
            if (verts.Count == before) return null;

            var mesh = new Mesh { name = "HexTileIceShelf", hideFlags = HideFlags.DontSave };
            if (verts.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.SetVertices(verts); mesh.SetNormals(norms); mesh.SetUVs(0, uvs); mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            meshCache[shelfKey] = mesh;
            return mesh;
        }

        private void PruneShelves()
        {
            var stale = new List<string>();
            foreach (var k in meshCache.Keys) if (k.StartsWith("shelf") && !shelvesUsed.Contains(k)) stale.Add(k);
            foreach (var k in stale) { DestroyMesh(meshCache[k]); meshCache.Remove(k); }
            shelvesUsed.Clear();
        }

        // The shelf over sea tile `sea` (across edge e of the ice tile at world xz `origin`), on the
        // part of it nearer this ice tile than any other ice tile touching it. Points are tile-local.
        // The ice keeps its tile's height out over the edge (UpdateCellMeshes gives a low ice coast no
        // beach), then falls away to a low front just above the water: the slope follows the front's
        // wandering line, not the hex.
        private void AddShelf(List<Vector3> verts, List<Vector3> norms, List<Vector2> uvs, List<int> tris, Vector2 origin, int e, HexCell sea)
        {
            float step = Mathf.Sqrt(3f) * cellSize;
            var seaCentre = EdgeDirs[e] * step;
            float seaY  = sea.SurfaceHeight;
            float frontY = seaY + ShoreLip;
            // The ice tiles touching this sea tile, and those one further out (all that can shape the
            // ice over it), by centre (this tile at the origin), with the height each comes out over
            // the sea at (a highland ice coast stands in a cliff: its shelf lies low)
            var ice = new List<(Vector2 c, float h)>();
            var touching = new List<Vector2>();
            var shores = new List<Vector2>(); // land and lakes by this sea tile: the shelf stops short of them
            var around = EdgeNeighbors(sea);
            void AddIce(HexCell c, Vector2 centre)
            {
                if (!IsIce(c)) return;
                foreach (var (o, _) in ice) if ((o - centre).sqrMagnitude < 0.01f) return;
                ice.Add((centre, c.Elevation < CliffElevation ? c.SurfaceHeight : frontY));
            }
            for (int k = 0; k < 6; k++)
            {
                if (around[k] == null) continue;
                var centre = ((k + 3) % 6) == e ? Vector2.zero : seaCentre + EdgeDirs[k] * step;
                if (IsIce(around[k]) && centre != Vector2.zero) touching.Add(centre);
                if (!IsIce(around[k]) && !IsSea(around[k]) && around[k].Terrain != null) shores.Add(centre);
                AddIce(around[k], centre);
                var further = EdgeNeighbors(around[k]);
                for (int m = 0; m < 6; m++) AddIce(further[m], centre + EdgeDirs[m] * step);
            }
            if (ice.Count == 0) return;

            // The part of the sea tile this tile's shelf covers: its hex, cut by the perpendicular
            // bisector toward each other ice tile around it (all convex)
            var region = new List<Vector2>(6);
            for (int i = 0; i < 6; i++) { float a = 60f * i * Mathf.Deg2Rad; region.Add(seaCentre + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * cellSize); }
            var cuts = new List<(Vector2 n, float d)>(); // inside: dot(n, p) <= d
            for (int i = 0; i < 6; i++)
            {
                var a = region[i]; var b = region[(i + 1) % 6];
                var nrm = new Vector2(b.y - a.y, a.x - b.x).normalized;
                if (Vector2.Dot(nrm, a - seaCentre) < 0f) nrm = -nrm; // out of the hex
                cuts.Add((nrm, Vector2.Dot(nrm, a)));
            }
            foreach (var c in touching) cuts.Add((c.normalized, c.magnitude * 0.5f));
            for (int i = 6; i < cuts.Count; i++) region = ClipPolygon(region, cuts[i].n, cuts[i].d);
            if (region.Count < 3) return;

            // The ice at a point: field (> 0: ice) and surface height. Distances are to the ice
            // tiles' circumcircles, merged smoothly (so the outline doesn't zigzag with the hexes);
            // heights are blended by nearness, so where two tiles' shelves meet they agree.
            // (plain floats in the loops below: they run tens of thousands of times a tile)
            int count = ice.Count;
            var cx = new float[count]; var cz = new float[count]; var ch = new float[count];
            for (int i = 0; i < count; i++) { cx[i] = ice[i].c.x; cz[i] = ice[i].c.y; ch[i] = ice[i].h; }
            var dist = new float[count];
            var near = new float[count];
            float D(float px, float pz)
            {
                float k = ShelfSmoothing * cellSize, best = float.MaxValue;
                for (int i = 0; i < count; i++)
                {
                    float dx = px - cx[i], dz = pz - cz[i];
                    dist[i] = Mathf.Sqrt(dx * dx + dz * dz) - cellSize;
                    if (dist[i] < best) best = dist[i];
                }
                // the tiles within k of the nearest, nearest first: the farther ones would leave the
                // smooth minimum exactly as it is, so tiles that know different far tiles agree
                int n = 0;
                for (int i = 0; i < count; i++)
                {
                    if (dist[i] - best >= k) continue;
                    int slot = n++;
                    while (slot > 0 && near[slot - 1] > dist[i]) { near[slot] = near[slot - 1]; slot--; }
                    near[slot] = dist[i];
                }
                float d = near[0];
                for (int i = 1; i < n; i++)
                {
                    float m = Mathf.Max(k - Mathf.Abs(d - near[i]), 0f) / k;
                    d = Mathf.Min(d, near[i]) - m * m * k * 0.25f;
                }
                return d;
            }
            float floeY = frontY + 0.004f;
            float maxRise = 0f;
            foreach (var (_, h) in ice) maxRise = Mathf.Max(maxRise, h - frontY);
            float reach = Mathf.Max(ShelfMinWidth * cellSize, maxRise * 0.85f) + (ShelfMaxWidth + ShelfWarp + FloeReach) * cellSize;
            (float f, float y) Sample(Vector2 p)
            {
                float d = D(p.x, p.y);
                if (d > reach) return (-1f, floeY); // out of reach of any ice
                float wsum = 0f, hsum = 0f;
                for (int i = 0; i < count; i++)
                {
                    float x = Mathf.Max(dist[i] + 0.2f * cellSize, 0.02f * cellSize), x2 = x * x; // (dist: as D left it)
                    float wi = 1f / (x2 * x2);
                    wsum += wi; hsum += wi * ch[i];
                }
                float rise = Mathf.Max(0f, hsum / wsum - frontY);
                float room = float.MaxValue;
                foreach (var c in shores) room = Mathf.Min(room, HexDistance(p - c) - ShelfShoreGap * cellSize);
                float brow = Brow(rise);
                if (d <= 0f && room >= brow) return (brow - d, frontY + rise); // within the tiles' own reach: the full height (the noise can only add)
                var w = p + origin;
                float wx = WrappedNoise(w, 0.8f, 51.7f) * ShelfWarp * cellSize, wz = WrappedNoise(w, 0.8f, 83.3f) * ShelfWarp * cellSize;
                return ShelfField(w, d, D(p.x + wx, p.y + wz), rise, frontY, room);
            }

            // Lattice in world coordinates, its x step dividing the map's width so it wraps with it.
            // The field and height are sampled at its points (those near enough this tile's part of the
            // sea tile to matter); between them they are interpolated across the lattice's triangles,
            // the same for every tile, and so are the normals, from the heights round each point.
            var wrap = WrapWidth;
            float s = wrap / Mathf.Max(1f, Mathf.Round(wrap / (ShelfLattice * cellSize)));
            Vector2 lo = region[0], hi = region[0];
            foreach (var p in region) { lo = Vector2.Min(lo, p); hi = Vector2.Max(hi, p); }
            int i0 = Mathf.FloorToInt((lo.x + origin.x) / s), i1 = Mathf.CeilToInt((hi.x + origin.x) / s);
            int j0 = Mathf.FloorToInt((lo.y + origin.y) / s), j1 = Mathf.CeilToInt((hi.y + origin.y) / s);
            int nx = i1 - i0 + 1, nz = j1 - j0 + 1;
            var field  = new float[nx, nz];
            var height = new float[nx, nz];
            var known  = new bool[nx, nz];
            var inside = new bool[nx, nz]; // within the region
            var at     = new Vector2[nx, nz];
            var normal = new Vector3[nx, nz]; // zero until needed
            float Outside(Vector2 p)
            {
                float o = float.MinValue;
                for (int k = 0; k < cuts.Count; k++) o = Mathf.Max(o, cuts[k].n.x * p.x + cuts[k].n.y * p.y - cuts[k].d);
                return o;
            }
            for (int i = 0; i < nx; i++)
            for (int j = 0; j < nz; j++)
            {
                at[i, j] = new Vector2((i0 + i) * s, (j0 + j) * s) - origin;
                field[i, j] = -1f;
                float outside = Outside(at[i, j]);
                inside[i, j] = outside <= 0f;
                if (outside > 1.5f * s) continue; // no lattice triangle with this corner reaches the region
                (field[i, j], height[i, j]) = Sample(at[i, j]);
                known[i, j] = true;
            }
            float HeightAt(int i, int j)
            {
                bool ours = i >= 0 && j >= 0 && i < nx && j < nz;
                if (ours && known[i, j]) return height[i, j];
                float y = Sample(new Vector2((i0 + i) * s, (j0 + j) * s) - origin).y;
                if (ours) { height[i, j] = y; known[i, j] = true; } // (its field stays out of the region's)
                return y;
            }
            Vector3 NormalAt(int i, int j)
            {
                if (normal[i, j] != Vector3.zero) return normal[i, j];
                float dx = HeightAt(i + 1, j) - HeightAt(i - 1, j);
                float dz = HeightAt(i, j + 1) - HeightAt(i, j - 1);
                return normal[i, j] = new Vector3(-dx, 2f * s, -dz).normalized;
            }

            float bottom = seaY - ShelfDraft;
            var poly = new List<Vector2>(5);
            var ti = new int[3]; var tj = new int[3]; var val = new float[3];
            var ny = new Vector3[3];
            // a point of the current lattice triangle, lifted to the interpolated surface, and its normal
            (Vector3 p, Vector3 n) Top(Vector2 p)
            {
                Vector2 a = at[ti[0], tj[0]], b = at[ti[1], tj[1]], c = at[ti[2], tj[2]];
                float det = (b.y - c.y) * (a.x - c.x) + (c.x - b.x) * (a.y - c.y);
                float la = ((b.y - c.y) * (p.x - c.x) + (c.x - b.x) * (p.y - c.y)) / det;
                float lb = ((c.y - a.y) * (p.x - c.x) + (a.x - c.x) * (p.y - c.y)) / det;
                float lc = 1f - la - lb;
                float y = la * height[ti[0], tj[0]] + lb * height[ti[1], tj[1]] + lc * height[ti[2], tj[2]];
                return (Lift(p, y), (la * ny[0] + lb * ny[1] + lc * ny[2]).normalized);
            }
            void Triangle(int ia, int ja, int ib, int jb, int ic, int jc)
            {
                ti[0] = ia; tj[0] = ja; ti[1] = ib; tj[1] = jb; ti[2] = ic; tj[2] = jc;
                for (int k = 0; k < 3; k++) val[k] = field[ti[k], tj[k]];
                if (val[0] <= 0f && val[1] <= 0f && val[2] <= 0f) return;
                for (int k = 0; k < 3; k++) ny[k] = NormalAt(ti[k], tj[k]);
                bool within = inside[ia, ja] && inside[ib, jb] && inside[ic, jc];
                if (within && val[0] > 0f && val[1] > 0f && val[2] > 0f)
                {
                    // all ice, all in the region (most of them): the lattice points as they are
                    AddFacet(verts, norms, uvs, tris, Lift(at[ia, ja], height[ia, ja]), Lift(at[ib, jb], height[ib, jb]), Lift(at[ic, jc], height[ic, jc]),
                             null, ny[0], ny[1], ny[2]);
                    return;
                }
                // the ice part of the triangle, and the front crossing it
                poly.Clear();
                Vector2? f0 = null, f1 = null;
                for (int k = 0; k < 3; k++)
                {
                    var p = at[ti[k], tj[k]]; var q = at[ti[(k + 1) % 3], tj[(k + 1) % 3]];
                    float vp = val[k], vq = val[(k + 1) % 3];
                    if (vp > 0f) poly.Add(p);
                    if ((vp > 0f) != (vq > 0f))
                    {
                        var x = Vector2.Lerp(p, q, vp / (vp - vq));
                        poly.Add(x);
                        if (f0 == null) f0 = x; else f1 = x;
                    }
                }
                var top = poly;
                if (!within)
                    for (int k = 0; k < cuts.Count && top.Count >= 3; k++) top = ClipPolygon(top, cuts[k].n, cuts[k].d);
                if (top.Count >= 3)
                {
                    var first = Top(top[0]);
                    for (int k = 1; k + 1 < top.Count; k++)
                    {
                        var m = Top(top[k]); var l = Top(top[k + 1]);
                        AddFacet(verts, norms, uvs, tris, first.p, m.p, l.p, null, first.n, m.n, l.n);
                    }
                }
                if (f0 == null || f1 == null) return;
                // The front: a steep face from the edge of the ice down under the water, leaning out
                // toward the open water
                var g0 = f0.Value; var g1 = f1.Value;
                if (!within && !ClipSegment(ref g0, ref g1, cuts)) return;
                var along = g1 - g0;
                var outward = new Vector2(along.y, -along.x).normalized;
                int icy = val[0] > 0f ? 0 : val[1] > 0f ? 1 : 2;
                if (Vector2.Dot(outward, at[ti[icy], tj[icy]] - g0) > 0f) outward = -outward;
                var t0 = Top(g0).p; var t1 = Top(g1).p;
                var b0 = Lift(g0 + outward * (t0.y - bottom) * ShelfFrontLean, bottom);
                var b1 = Lift(g1 + outward * (t1.y - bottom) * ShelfFrontLean, bottom);
                var facing = new Vector3(outward.x, 0f, outward.y);
                AddFacet(verts, norms, uvs, tris, t0, b0, b1, facing);
                AddFacet(verts, norms, uvs, tris, t0, b1, t1, facing);
            }
            for (int i = 0; i < nx - 1; i++)
            for (int j = 0; j < nz - 1; j++)
            {
                // two triangles per lattice square, split the same way by every tile
                Triangle(i, j, i + 1, j, i + 1, j + 1);
                Triangle(i, j, i + 1, j + 1, i, j + 1);
            }
        }

        // The ice at world xz `w` (> 0 where there is ice, surface height); `d` its distance from the
        // ice tiles (D above), `dw` the same at a point pushed about by the noise. The shelf reaches
        // out to a width that wanders up to ShelfMaxWidth in broad tongues and bays (measured from the
        // pushed point, so the hexes' rhythm is lost), and always at least a band round the tiles, so
        // it never leaves their edge. Across the last stretch before the front the ice falls `rise`
        // (the ice tiles' height over the front) in a rounded brow, gently at first, so the tiles'
        // tops run on into it without a crease, and wide enough that the slope stays an ice slope,
        // not a cliff. Beyond the front: floes and small bergs, fewer the farther out. None of it
        // comes nearer than `room` allows to the land and lakes beside the sea.
        private (float f, float y) ShelfField(Vector2 w, float d, float dw, float rise, float frontY, float room)
        {
            float broad  = WrappedNoise(w, 0.45f, 11.3f);
            float middle = WrappedNoise(w, 1.4f, 37.9f);
            float t = Mathf.Clamp01(0.55f + 1.1f * broad + 0.4f * middle);
            float brow  = Brow(rise);
            float width = brow + t * ShelfMaxWidth * cellSize;
            float shelf = Mathf.Min(Mathf.Max(width - dw, brow - d), room);
            if (shelf > 0f)
            {
                float u = 1f - Mathf.Min(shelf / brow, 1f);
                return (shelf, frontY + rise * (1f - u * Mathf.Sqrt(u)));
            }
            // floes: blobs of a finer noise, thinning out over FloeReach past the front
            float beyond = -shelf / (FloeReach * cellSize);
            float floe = WrappedNoise(w, 4.5f, 93.7f) + 0.5f * WrappedNoise(w, 10f, 19.3f) - 0.22f - 0.5f * beyond;
            floe = Mathf.Min(Mathf.Min(floe * 0.1f * cellSize, FloeReach * cellSize + shelf), room);
            return (Mathf.Max(shelf, floe), frontY + 0.004f);
        }

        // How wide the slope down to the front is for ice standing `rise` over it
        private float Brow(float rise) => Mathf.Max(ShelfMinWidth * cellSize, rise * 0.85f);

        // Perlin noise (about −1..1) at world xz, `frequency` per cell, sampled round a cylinder so it
        // repeats exactly over the map's width
        private float WrappedNoise(Vector2 w, float frequency, float salt)
        {
            float wrap = WrapWidth;
            if (w.x != noiseAt) // the same point is asked for several times over: its angle once
            {
                float angle = w.x / wrap * 2f * Mathf.PI;
                noiseAt = w.x; noiseCos = Mathf.Cos(angle); noiseSin = Mathf.Sin(angle);
            }
            float k = wrap * frequency / cellSize / (2f * Mathf.PI); // the radius whose circumference is the map's width in noise units
            return PerlinNoise3D.Sample(noiseCos * k + salt, noiseSin * k + salt * 0.37f, w.y * frequency / cellSize + salt * 1.71f);
        }
        private float noiseAt = float.NaN, noiseCos, noiseSin;

        // Distance from a pointy-top hexagon of this map's cell size, centred on the origin (0 inside)
        private float HexDistance(Vector2 p)
        {
            // Inigo Quilez's hexagon distance, axes swapped (our corners point along ±z)
            const float kx = -0.8660254f, ky = 0.5f, kz = 0.5773503f;
            float apothem = cellSize * 0.8660254f;
            var v = new Vector2(Mathf.Abs(p.y), Mathf.Abs(p.x));
            float dt = Mathf.Min(kx * v.x + ky * v.y, 0f);
            v -= 2f * dt * new Vector2(kx, ky);
            v -= new Vector2(Mathf.Clamp(v.x, -kz * apothem, kz * apothem), apothem);
            return v.y > 0f ? v.magnitude : 0f;
        }

        private static Vector3 Lift(Vector2 p, float y) => new(p.x, y, p.y);

        // A flat-shaded triangle facing `facing` (up by default), with its own vertices. Its radial UV
        // is the tile's middle: the shader's rim darkening stays off.
        // Smooth-shaded instead when given the normals at its corners.
        private static void AddFacet(List<Vector3> verts, List<Vector3> norms, List<Vector2> uvs, List<int> tris, Vector3 a, Vector3 b, Vector3 c,
                                     Vector3? facing = null, Vector3? na = null, Vector3? nb = null, Vector3? nc = null)
        {
            var nrm = Vector3.Cross(b - a, c - a);
            if (nrm.sqrMagnitude < 1e-14f) return;
            nrm.Normalize();
            Vector3 n0 = na ?? nrm, n1 = nb ?? nrm, n2 = nc ?? nrm;
            if (Vector3.Dot(nrm, facing ?? Vector3.up) < 0f) { (b, c) = (c, b); (n1, n2) = (n2, n1); }
            int i = verts.Count;
            verts.Add(a); verts.Add(b); verts.Add(c);
            norms.Add(n0); norms.Add(n1); norms.Add(n2);
            uvs.Add(new Vector2(0.5f, 0.5f)); uvs.Add(new Vector2(0.5f, 0.5f)); uvs.Add(new Vector2(0.5f, 0.5f));
            tris.Add(i); tris.Add(i + 1); tris.Add(i + 2);
        }

        // Sutherland–Hodgman against one half-plane: keeps dot(n, p) <= d
        private static List<Vector2> ClipPolygon(List<Vector2> poly, Vector2 n, float d)
        {
            var result = new List<Vector2>(poly.Count + 2);
            for (int k = 0; k < poly.Count; k++)
            {
                var p = poly[k]; var q = poly[(k + 1) % poly.Count];
                float dp = Vector2.Dot(n, p) - d, dq = Vector2.Dot(n, q) - d;
                if (dp <= 0f) result.Add(p);
                if ((dp <= 0f) != (dq <= 0f)) result.Add(Vector2.Lerp(p, q, dp / (dp - dq)));
            }
            return result;
        }

        private static bool ClipSegment(ref Vector2 a, ref Vector2 b, List<(Vector2 n, float d)> cuts)
        {
            foreach (var (n, d) in cuts)
            {
                float da = Vector2.Dot(n, a) - d, db = Vector2.Dot(n, b) - d;
                if (da > 0f && db > 0f) return false;
                if (da > 0f) a = Vector2.Lerp(a, b, da / (da - db));
                else if (db > 0f) b = Vector2.Lerp(a, b, da / (da - db));
            }
            return (b - a).sqrMagnitude > 1e-12f;
        }
    }
}
