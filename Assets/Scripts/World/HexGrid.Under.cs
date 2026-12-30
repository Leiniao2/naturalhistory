using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // The layer under sea level, shown instead of the surface while UnderView is on.
    //
    //   - Under land: a maze. Solid bedrock that nothing can get through, with winding tunnels of
    //     soil and burrows carved through it from the caves (karst regions, ~25% of land) and the
    //     coast; every open tile can be reached from the others.
    //   - Under the sea: sunlit shallow seabed with its water plants, or the dark deep seabed, with
    //     the odd underwater volcano and field of hydrothermal vents. Under lakes: lakebed.
    //   - Now and then a sea cave or a buried headland under shallow coastal water, and here and
    //     there an underground lake under the land (groundwater, nothing growing in it).
    //
    // In the under view each tile wears its under skin, the surface props (forests, mountains,
    // rivers…) are hidden and the under props appear; only underground-niche animals are shown.
    public partial class HexGrid
    {
        private const float CaveShare = 0.25f;   // of land
        private const float VolcanoShare = 0.03f; // of sea tiles
        private const float VentShare    = 0.02f; // of deep sea tiles
        private const float TrenchesPerDeep = 0.003f; // trenches per deep sea tile (at least one where there is deep sea)
        private const int   TrenchMinLength = 4, TrenchMaxLength = 10; // tiles
        private const float TunnelShare  = 0.3f;  // of land carved into tunnels (the rest that isn't cave is bedrock)
        private const float UnderWaterGrowth = 0.5f; // the layer below has this much more water than the surface (of the surface's water tiles)

        private readonly List<GameObject> underObjects = new();
        private readonly Dictionary<UnderKind, Material> underMaterials = new();
        private bool underDirty = true;
        private float nextGroupCheck;

        // ---------- Generation ----------

        private void GenerateUnder(int worldSeed)
        {
            var rng = new System.Random(worldSeed ^ 0x0DDBA11);
            Vector3 Offset() => new((float)rng.NextDouble() * 1000f, (float)rng.NextDouble() * 1000f, (float)rng.NextDouble() * 1000f);
            var karstOff = Offset(); var oddOff = Offset(); var volcanoOff = Offset(); var ventOff = Offset();
            float Noise(HexCell c, float freq, Vector3 off)
            {
                var pos = c.Coordinates.ToWorldPosition(cellSize);
                var p = OnMapLoop(new Vector2(pos.x, pos.z)) * (freq / cellSize) + off;
                return PerlinNoise3D.Sample(p.x, p.y, p.z);
            }

            // Caves: the karstiest share of the land (hills and mountains a little more often)
            var land = new List<(HexCell cell, float v)>();
            var sea  = new List<(HexCell cell, float v)>();
            var deep = new List<(HexCell cell, float v)>();
            foreach (var cell in cells)
            {
                if (cell.Terrain == null) continue;
                if (!cell.IsWater) land.Add((cell, Noise(cell, 0.3f, karstOff) + (cell.Elevation >= 5 ? 0.15f : 0f)));
            }
            land.Sort((a, b) => b.v.CompareTo(a.v));
            var caves = new HashSet<HexCell>();
            for (int i = 0; i < land.Count * CaveShare; i++) caves.Add(land[i].cell);
            // and always under karst country, so a karst tile's caves go on below it
            var karst = new HashSet<HexCell>();
            foreach (var (cell, _) in land)
            {
                var (q, r) = cell.Coordinates.ToOffsetCoordinates();
                if (KarstCountry(cell, q, r)) { karst.Add(cell); caves.Add(cell); }
            }

            foreach (var cell in cells)
            {
                if (cell.Terrain == null) continue;
                // Small clusters where the layer below doesn't match the surface: |odd| near 0.5 is rare
                float odd = Noise(cell, 0.9f, oddOff);
                bool coast = false, lake = cell.Terrain.kind == TerrainKind.Wetland;
                foreach (var n in GetNeighbors(cell))
                {
                    if (n.Terrain == null) continue;
                    if (n.IsWater != cell.IsWater) coast = true;
                    if (n.Terrain.kind == TerrainKind.FreshWater) lake = true;
                }

                UnderKind kind;
                if (cell.Terrain.kind == TerrainKind.FreshWater)
                    kind = odd > 0.42f ? UnderKind.Cave : UnderKind.Lakebed;              // a flooded cave system
                else if (cell.IsWater)
                {
                    kind = cell.Depth >= 0.7f ? UnderKind.DeepSeabed : UnderKind.Seabed; // only the deepest water: its floor is bare mud and bacterial mats
                    if (kind == UnderKind.Seabed && coast && odd > 0.36f)
                        kind = odd > 0.44f ? UnderKind.Rock : UnderKind.Cave;              // sea caves, a buried headland
                }
                else
                {
                    kind = caves.Contains(cell) ? UnderKind.Cave : UnderKind.Bedrock; // tunnels are carved below
                    // Underground lakes: now and then (more often near surface lakes and wetlands) an
                    // inland tile holds groundwater, a basin of dark water in the plateau with nothing
                    // growing in it. Otherwise the land below is plain dry ground: no drowned valleys.
                    if (!coast && !karst.Contains(cell) && odd < (lake ? -0.3f : -0.4f)) kind = UnderKind.Lakebed;
                }
                cell.SetUnder(kind, UnderFeature.None);
                if (kind is UnderKind.Seabed or UnderKind.DeepSeabed) sea.Add((cell, Noise(cell, 0.35f, volcanoOff) + (kind == UnderKind.DeepSeabed ? 0.1f : 0f)));
                if (kind == UnderKind.DeepSeabed) deep.Add((cell, Noise(cell, 0.6f, ventOff)));
            }

            // A buried headland never cuts the seabed in two: one by one, a headland's rock stays only
            // where the open seabed round it is one stretch (the ring of neighbours), so it can't close
            // a narrow strait; elsewhere it is a sea cave, open to the seabed's animals (UnderView.FitsBelow)
            var headlands = new List<HexCell>();
            foreach (var cell in cells)
                if (cell.Terrain != null && cell.IsWater && cell.Under == UnderKind.Rock) { headlands.Add(cell); cell.SetUnder(UnderKind.Cave, UnderFeature.None); }
            static bool OpenBed(HexCell c) => c != null && c.Terrain != null && c.IsWater && c.Under != UnderKind.Rock;
            foreach (var cell in headlands)
            {
                var ring = EdgeNeighbors(cell);
                int stretches = 0;
                for (int k = 0; k < 6; k++) if (OpenBed(ring[k]) && !OpenBed(ring[(k + 5) % 6])) stretches++;
                if (stretches <= 1) cell.SetUnder(UnderKind.Rock, UnderFeature.None);
            }
            LogSeabeds();

            Offset(); // (was the offset for drowning land below; kept so the later noise stays the same)
            CarveTunnels(rng);

            sea.Sort((a, b) => b.v.CompareTo(a.v));
            for (int i = 0; i < sea.Count * VolcanoShare; i++) sea[i].cell.SetUnder(sea[i].cell.Under, UnderFeature.Volcano);
            deep.Sort((a, b) => b.v.CompareTo(a.v));
            int vents = 0;
            foreach (var (cell, _) in deep)
            {
                if (vents >= deep.Count * VentShare) break;
                if (cell.UnderFeature != UnderFeature.None) continue;
                cell.SetUnder(cell.Under, UnderFeature.Vents);
                vents++;
            }
            // shallow hydrothermal fields: on the shelf around seamounts, and now and then elsewhere
            foreach (var (cell, v) in sea)
            {
                if (cell.Under != UnderKind.Seabed || cell.UnderFeature != UnderFeature.None) continue;
                bool nearSeamount = false;
                foreach (var n in GetNeighbors(cell)) if (n.UnderFeature == UnderFeature.Volcano) nearSeamount = true;
                double roll = rng.NextDouble();
                if (nearSeamount ? roll < 0.3 : roll < 0.006) cell.SetUnder(cell.Under, UnderFeature.Geothermal);
            }
            CutTrenches(deep, rng);
            ComputeSeabedRelief(worldSeed);
            underDirty = true;
        }

        // Hadal trenches run like rivers through several tiles of deep sea: long, narrow, gently
        // curving gashes that keep near the edge of the continental shelf, as real trenches follow
        // the margin where one plate dives under another. Each starts on the deepest free tile near
        // the shelf and grows both ways, straight on or turning 60 degrees, along the deepest free
        // tiles that stay near the shelf, never touching another trench, a seamount or vents.
        private void CutTrenches(List<(HexCell cell, float v)> deep, System.Random rng)
        {
            // steps from the shelf (any sea floor that isn't deep), over the deep sea only
            var shelf = new Dictionary<HexCell, int>();
            var queue = new Queue<HexCell>();
            foreach (var (cell, _) in deep)
                foreach (var n in GetNeighbors(cell))
                    if (n.Terrain != null && n.IsWater && n.Under != UnderKind.DeepSeabed && !shelf.ContainsKey(cell)) { shelf[cell] = 1; queue.Enqueue(cell); }
            while (queue.Count > 0)
            {
                var c = queue.Dequeue();
                foreach (var n in GetNeighbors(c))
                    if (n.Under == UnderKind.DeepSeabed && !shelf.ContainsKey(n)) { shelf[n] = shelf[c] + 1; queue.Enqueue(n); }
            }
            int Margin(HexCell c) => shelf.TryGetValue(c, out int d) ? d : 99;
            bool Free(HexCell c) => c != null && c.Terrain != null && c.Under == UnderKind.DeepSeabed && c.UnderFeature == UnderFeature.None;
            bool Clear(HexCell c, HexCell from) // free, and no other trench next to it but the tile it comes from
            {
                if (!Free(c)) return false;
                foreach (var n in GetNeighbors(c)) if (n != from && n.UnderFeature == UnderFeature.Trench) return false;
                return true;
            }

            var starts = new List<HexCell>();
            foreach (var (cell, _) in deep) if (Free(cell) && Margin(cell) is >= 1 and <= 3) starts.Add(cell);
            starts.Sort((a, b) => b.Depth.CompareTo(a.Depth));
            int wanted = deep.Count == 0 ? 0 : Mathf.Max(1, Mathf.RoundToInt(deep.Count * TrenchesPerDeep)), made = 0, tiles = 0;
            foreach (var start in starts)
            {
                if (made >= wanted) break;
                if (!Clear(start, null)) continue;
                int length = rng.Next(TrenchMinLength, TrenchMaxLength + 1);
                // the first step: towards its deepest free neighbour near the shelf
                var ring = EdgeNeighbors(start);
                int first = -1;
                for (int e = 0; e < 6; e++)
                    if (Clear(ring[e], start) && Margin(ring[e]) <= 4 && (first < 0 || ring[e].Depth > ring[first].Depth)) first = e;
                if (first < 0) continue;
                var path = new List<HexCell> { start };
                var claimed = new HashSet<HexCell> { start };
                // grow one way, then the other, from the start
                List<HexCell> Grow(int heading)
                {
                    var run = new List<HexCell>();
                    var here = start;
                    while (path.Count + run.Count < length)
                    {
                        var n = EdgeNeighbors(here);
                        int best = -1; float bestScore = float.MinValue;
                        foreach (int turn in new[] { 0, 1, -1 })
                        {
                            int e = (heading + turn + 6) % 6;
                            var c = n[e];
                            if (c == null || claimed.Contains(c) || !Clear(c, here) || Margin(c) > 4) continue;
                            // and not beside a tile of this trench but the one it comes from (no loops, no bulges)
                            bool touches = false;
                            foreach (var m in GetNeighbors(c)) if (m != here && claimed.Contains(m)) touches = true;
                            if (touches) continue;
                            float score = c.Depth + (turn == 0 ? 0.08f : 0f) - 0.03f * Mathf.Abs(Margin(c) - 2) + 0.04f * (float)rng.NextDouble();
                            if (score > bestScore) { bestScore = score; best = e; }
                        }
                        if (best < 0) break;
                        here = n[best];
                        heading = best;
                        run.Add(here);
                        claimed.Add(here);
                    }
                    return run;
                }
                var ahead = Grow(first);
                var behind = Grow((first + 3) % 6);
                behind.Reverse();
                path.InsertRange(0, behind);
                path.AddRange(ahead);
                if (path.Count < TrenchMinLength) continue;
                // the edges each tile crosses into the next
                var edges = new int[path.Count];
                for (int i = 0; i + 1 < path.Count; i++)
                {
                    var n = EdgeNeighbors(path[i]);
                    for (int e = 0; e < 6; e++)
                        if (n[e] == path[i + 1]) { edges[i] |= 1 << e; edges[i + 1] |= 1 << ((e + 3) % 6); }
                }
                for (int i = 0; i < path.Count; i++) path[i].SetTrench(edges[i]);
                made++;
                tiles += path.Count;
            }
            Debug.Log($"[HexGrid] CutTrenches — {made} trenches, {tiles} tiles");
        }

        // Winding tunnels through the bedrock: "worms" set out from the caves, the coast and earlier
        // tunnels, keep roughly to a heading and turn now and then, and stop rather than open into a
        // passage beside them (now and then they break through, making loops), so corridors stay one
        // tile wide. Then any pocket still cut off is joined to the rest by the shortest way through.
        // Below the land near the coast and lakes lie drowned valleys, old sea floors and buried lakes:
        // land tiles are taken nearest the water first (with noise, so the edge wanders), and lower
        // ground before high, until the layer below has UnderWaterGrowth more water than the surface.
        // Near lakes and far from the sea they are lakebeds, otherwise seabed.
        private void DrownUnderLand(List<(HexCell cell, float v)> sea, Vector3 off)
        {
            int water = 0;
            foreach (var c in cells) if (c?.Terrain != null && c.IsWater) water++;
            int already = 0;
            foreach (var c in cells) if (c?.Terrain != null && !c.IsWater && WaterBed(c.Under)) already++;
            int want = Mathf.RoundToInt(water * UnderWaterGrowth) - already;
            if (want <= 0) return;

            // steps to the nearest salt and fresh water
            var toSea = new Dictionary<HexCell, int>(); var toLake = new Dictionary<HexCell, int>();
            void Steps(Dictionary<HexCell, int> dist, System.Func<HexCell, bool> source)
            {
                var queue = new Queue<HexCell>();
                foreach (var c in cells) if (c?.Terrain != null && source(c)) { dist[c] = 0; queue.Enqueue(c); }
                while (queue.Count > 0)
                {
                    var c = queue.Dequeue();
                    foreach (var n in GetNeighbors(c))
                        if (n?.Terrain != null && !dist.ContainsKey(n)) { dist[n] = dist[c] + 1; queue.Enqueue(n); }
                }
            }
            Steps(toSea, c => c.Terrain.kind == TerrainKind.SaltWater);
            Steps(toLake, c => c.Terrain.kind == TerrainKind.FreshWater || c.Terrain.kind == TerrainKind.Wetland);

            var land = new List<(HexCell cell, float score)>();
            foreach (var c in cells)
            {
                if (c?.Terrain == null || c.IsWater || WaterBed(c.Under)) continue;
                int s = toSea.TryGetValue(c, out var ds) ? ds : 99, l = toLake.TryGetValue(c, out var dl) ? dl : 99;
                var pos = c.Coordinates.ToWorldPosition(cellSize);
                var p = OnMapLoop(new Vector2(pos.x, pos.z)) * (0.35f / cellSize) + off;
                float score = Mathf.Min(s, l + 0.5f) + PerlinNoise3D.Sample(p.x, p.y, p.z) * 4f + c.Elevation * 0.25f + (c.IsMountain ? 3f : 0f);
                land.Add((c, score));
            }
            land.Sort((a, b) => a.score.CompareTo(b.score));
            for (int i = 0; i < Mathf.Min(want, land.Count); i++)
            {
                var c = land[i].cell;
                int s = toSea.TryGetValue(c, out var ds) ? ds : 99, l = toLake.TryGetValue(c, out var dl) ? dl : 99;
                var kind = l + 1 < s ? UnderKind.Lakebed : UnderKind.Seabed;
                c.SetUnder(kind, UnderFeature.None);
                if (kind == UnderKind.Seabed) sea.Add((c, -1f)); // shallow old sea floor: rarely a seamount
            }
        }

        private void CarveTunnels(System.Random rng)
        {
            bool Open(HexCell c) => c != null && c.Terrain != null && !UnderView.Blocks(c.Under);
            var starts = new List<HexCell>();
            int landCount = 0;
            foreach (var cell in cells)
            {
                if (cell.Terrain == null || cell.IsWater) continue;
                if (WaterBed(cell.Under)) continue;                                                                       // drowned: not part of the maze
                landCount++;
                if (!Open(cell)) foreach (var n in GetNeighbors(cell)) { if (n.IsWater || WaterBed(n.Under)) { starts.Add(cell); break; } } // in from the water
                else starts.Add(cell);                                                                                  // cave edges
            }
            if (starts.Count == 0) return;

            int budget = Mathf.RoundToInt(landCount * TunnelShare), carved = 0;
            for (int worm = 0; carved < budget && worm < budget * 4; worm++)
            {
                var here = starts[rng.Next(starts.Count)];
                if (!Open(here)) { here.SetUnder(UnderKind.Rock, UnderFeature.None); carved++; }
                int dir = rng.Next(6), length = rng.Next(5, 16);
                for (int step = 0; step < length; step++)
                {
                    double turn = rng.NextDouble();
                    if (turn < 0.2) dir = (dir + 1) % 6; else if (turn < 0.4) dir = (dir + 5) % 6;
                    var next = EdgeNeighbors(here)[dir];
                    if (next == null || next.Terrain == null || next.IsWater) break;
                    if (!Open(next))
                    {
                        int openAround = 0;
                        foreach (var n in GetNeighbors(next)) if (n != here && !n.IsWater && Open(n)) openAround++;
                        if (openAround >= 2 && rng.NextDouble() > 0.12) break; // would widen into a hall: stop here
                        next.SetUnder(UnderKind.Rock, UnderFeature.None);
                        carved++;
                    }
                    here = next;
                    if (rng.NextDouble() < 0.15) starts.Add(here); // a branch may set out from here later
                }
            }

            // Join up: flood the open layer from the water (the seabed is all one), then dig the
            // shortest way from each pocket left over to the reached part
            var reached = new HashSet<HexCell>();
            int joins = 0;
            void Flood(HexCell from)
            {
                var queue = new Queue<HexCell>();
                if (reached.Add(from)) queue.Enqueue(from);
                while (queue.Count > 0)
                    foreach (var n in GetNeighbors(queue.Dequeue()))
                        if (Open(n) && reached.Add(n)) queue.Enqueue(n);
            }
            foreach (var cell in cells) if (cell.Terrain != null && cell.IsWater && Open(cell) && !reached.Contains(cell)) Flood(cell);
            foreach (var cell in cells)
            {
                if (!Open(cell) || reached.Contains(cell)) continue;
                var parent = new Dictionary<HexCell, HexCell> { [cell] = null };
                var queue  = new Queue<HexCell>();
                queue.Enqueue(cell);
                HexCell meet = null;
                while (queue.Count > 0 && meet == null)
                {
                    var c = queue.Dequeue();
                    foreach (var n in GetNeighbors(c))
                    {
                        if (n.Terrain == null || parent.ContainsKey(n)) continue;
                        parent[n] = c;
                        if (reached.Contains(n)) { meet = n; break; }
                        queue.Enqueue(n);
                    }
                }
                for (var c = meet != null ? parent[meet] : null; c != null; c = parent[c])
                    if (!Open(c)) { c.SetUnder(UnderKind.Rock, UnderFeature.None); joins++; }
                Flood(cell);
            }
            int solid = 0;
            foreach (var cell in cells) if (cell.Terrain != null && !cell.IsWater && !Open(cell)) solid++;
            Debug.Log($"[HexGrid] Underground maze — {carved} tunnel tiles carved, {joins} dug to join pockets, {solid} of {landCount} land tiles solid bedrock");
        }

        // How many separate stretches of seabed (water tiles open below, joined tile to tile) the map
        // has, in the log: lagoons apart, there should be one
        private void LogSeabeds()
        {
            var seen = new HashSet<HexCell>();
            var sizes = new List<int>();
            foreach (var start in cells)
            {
                if (start.Terrain == null || !start.IsWater || start.Under == UnderKind.Rock || !seen.Add(start)) continue;
                int size = 0;
                var queue = new Queue<HexCell>();
                queue.Enqueue(start);
                while (queue.Count > 0)
                {
                    size++;
                    foreach (var n in GetNeighbors(queue.Dequeue()))
                        if (n.Terrain != null && n.IsWater && n.Under != UnderKind.Rock && seen.Add(n)) queue.Enqueue(n);
                }
                sizes.Add(size);
            }
            sizes.Sort((x, y) => y.CompareTo(x));
            int big = sizes.FindAll(x => x >= 3).Count;
            Debug.Log($"[HexGrid] Seabed — {big} stretch(es) of 3+ tiles ({string.Join(", ", sizes.GetRange(0, Mathf.Min(5, sizes.Count)))}{(sizes.Count > 5 ? ", …" : "")})");
        }

        // ---------- Dressing ----------

        // After the surface is dressed for a period: pick the water plants below (named in the tile
        // panel straight away), and rebuild the under props when they are next shown.
        // The Ediacaran and Cambrian seafloor was mostly microbial: in broad regions of the shallow
        // seabed and lakebed stromatolites (about 30% of tiles) or microbial mats (about 30%) are the
        // main growth there, the tile's other plant coming second; HexGrid.UnderMaterial then paints
        // them into the floor. Noise thresholds are quantiles of PerlinNoise3D (0.155: top 30%,
        // -0.074: top 60%).
        private void MoreMicrobialFloors(GeologicalAge age, List<(HexCell cell, PlantDefinition main, PlantDefinition second)> beds)
        {
            if (age > GeologicalAge.Cambrian || beds.Count == 0) return;
            var alive = PlantCatalog.AliveIn(age);
            var offset = new Vector3(613f, 151f, 277f) + Vector3.one * (WorldSeed % 997);
            for (int i = 0; i < beds.Count; i++)
            {
                var (cell, main, second) = beds[i];
                if (cell.UnderFeature != UnderFeature.None) continue;
                string kind = cell.Under.ToString();
                var stromatolite = alive.Find(p => p.layer == "under" && p.form == "Stromatolite" && p.terrains.Contains(kind));
                var mat          = alive.Find(p => p.layer == "under" && p.form == "Mat" && p.terrains.Contains(kind));
                var pos = cell.Coordinates.ToWorldPosition(cellSize);
                var q = OnMapLoop(new Vector2(pos.x, pos.z)) * (0.3f / cellSize) + offset;
                float n = PerlinNoise3D.Sample(q.x, q.y, q.z);
                var floor = n > 0.3f ? stromatolite : n > -0.074f ? mat : null; // stromatolite floors on ~15% of the beds
                if (floor == null || floor == main) continue;
                beds[i] = (cell, floor, main != null && main != floor ? main : second);
            }
        }

        private void DressUnder(GeologicalAge age)
        {
            var steps = DressUnderSteps(age);
            while (steps.MoveNext()) { }
        }

        // The same in steps: the props of the under view (when it is on) are built a tile at a time
        private IEnumerator<object> DressUnderSteps(GeologicalAge age)
        {
            var plants = new PlantPlanner(age, WorldSeed, cellSize, WrapWidth, Track);
            var seabed = new List<(HexCell cell, PlantDefinition main, PlantDefinition second)>();
            var lakebed = new List<(HexCell cell, PlantDefinition main, PlantDefinition second)>();
            foreach (var cell in cells)
            {
                if (cell.Terrain == null) continue;
                var (main, second) = plants.ChooseUnder(cell);
                if (cell.Under == UnderKind.Seabed) seabed.Add((cell, main, second));
                else if (cell.Under == UnderKind.Lakebed) lakebed.Add((cell, main, second));
                else cell.SetUnderPlants(main, second);
            }
            MoreAlgalTurf(plants, seabed);
            MoreMicrobialFloors(age, seabed);
            MoreMicrobialFloors(age, lakebed);
            foreach (var (cell, main, second) in seabed) cell.SetUnderPlants(main, second);
            foreach (var (cell, main, second) in lakebed) cell.SetUnderPlants(main, second);
            ThinSeaDeserts(age); // HexGrid.Barren
            underDirty = true;
            if (!UnderView.On) yield break;
            yield return null;
            var props = BuildUnderPropsSteps();
            while (props.MoveNext()) yield return null;
            ApplyUnderView();
        }

        // Algal turf covers far more of the seabed, most of all in warm water: at least twice the
        // share the species ranking alone gives (up to 85% of seabed tiles), made up by turning the
        // warmest tiles that aren't turf yet into turf. Warmth is the water's temperature by
        // latitude, with a broad patchy noise so the turf edge isn't a straight band.
        private const float AlgalTurfBoost = 2.2f, AlgalTurfMax = 0.85f;

        private void MoreAlgalTurf(PlantPlanner plants, List<(HexCell cell, PlantDefinition main, PlantDefinition second)> seabed)
        {
            if (seabed.Count == 0) return;
            bool Turf(PlantDefinition a, PlantDefinition b) => MapFeatureMeshes.CoverOf(UnderKind.Seabed, a, b) == "AlgalTurf";
            int turf = 0;
            foreach (var t in seabed) if (Turf(t.main, t.second)) turf++;
            int target = Mathf.Min(Mathf.RoundToInt(seabed.Count * AlgalTurfMax),
                                   Mathf.Max(Mathf.CeilToInt(turf * AlgalTurfBoost), Mathf.CeilToInt(seabed.Count * 0.2f)));
            if (turf >= target) return;

            var off = new Vector3(17.3f, 41.9f, 5.7f) + Vector3.one * (WorldSeed % 997);
            float Warmth(HexCell c)
            {
                float lat = c.HasInputs ? c.Inputs.lat
                          : Mathf.Abs(c.Coordinates.ToOffsetCoordinates().row / (float)Mathf.Max(Height - 1, 1) * 2f - 1f);
                var pos = c.Coordinates.ToWorldPosition(cellSize);
                var p = OnMapLoop(new Vector2(pos.x, pos.z)) * (0.22f / cellSize) + off;
                return 1f - 0.9f * lat + 0.25f * PerlinNoise3D.Sample(p.x, p.y, p.z);
            }
            var order = new List<int>();
            for (int i = 0; i < seabed.Count; i++) if (!Turf(seabed[i].main, seabed[i].second)) order.Add(i);
            var warmth = new Dictionary<int, float>();
            foreach (int i in order) warmth[i] = Warmth(seabed[i].cell);
            order.Sort((a, b) => warmth[b].CompareTo(warmth[a]));
            foreach (int i in order)
            {
                if (turf >= target) break;
                var (cell, main, second) = seabed[i];
                var (m, s) = plants.WithAlgalTurf(cell, main, second);
                if (!Turf(m, s)) continue;
                seabed[i] = (cell, m, s);
                turf++;
            }
        }

        private void BuildUnderProps()
        {
            var steps = BuildUnderPropsSteps();
            while (steps.MoveNext()) { }
        }

        private IEnumerator<object> BuildUnderPropsSteps()
        {
            foreach (var go in underObjects) if (go != null) { if (Application.isPlaying) Destroy(go); else DestroyImmediate(go); }
            plantProps.ExceptWith(underObjects);
            underObjects.Clear();
            underDirty = false;
            if (featureMaterial == null) featureMaterial = Resources.Load<Material>("Materials/MapFeatures");
            if (featureMaterial == null) yield break;

            var rng = new System.Random(WorldSeed ^ 0x5EABED);
            var plants = new PlantPlanner(DisplayedAge, WorldSeed, cellSize, WrapWidth, Track);
            // Water-plant beds vary a little across the map, but every seabed and lakebed tile is covered
            var bedOffset = new Vector3((float)rng.NextDouble(), (float)rng.NextDouble(), (float)rng.NextDouble()) * 1000f;
            float BedDensity(HexCell c)
            {
                if (c.Under is not (UnderKind.Seabed or UnderKind.DeepSeabed or UnderKind.Lakebed)) return 1f;
                if (sparseBeds.Contains(c)) return SparseBedDensity; // a sea desert: a few plants of one kind
                var pos = c.Coordinates.ToWorldPosition(cellSize);
                var p = OnMapLoop(new Vector2(pos.x, pos.z)) * (0.18f / cellSize) + bedOffset;
                float n = PerlinNoise3D.Sample(p.x, p.y, p.z);
                return n < -0.25f ? 0.85f : n > 0.25f ? 1.15f : 1f; // three steps, so the meshes can still be shared
            }
            foreach (var cell in cells)
            {
                yield return null;
                if (cell.Terrain == null) continue;
                if (!cell.IsWater && WaterBed(cell.Under)) continue; // underground lakes: open dark water, nothing growing
                bool rock = cell.Under == UnderKind.Bedrock;
                Mesh mesh = rock ? Track(CreateBedrockMesh(cell, EdgeNeighbors(cell))) // one granite mass (see CreateBedrockMesh)
                          : cell.IsWater && cell.Under == UnderKind.Cave && cell.UnderFeature == UnderFeature.None ? Track(MapFeatureMeshes.CreateSeaCave(rng, cellSize)) // a sea cave
                          : cell.UnderFeature switch
                {
                    UnderFeature.Volcano => Track(MapFeatureMeshes.CreateVolcano(rng, cellSize, 0.5f + 0.3f * (float)rng.NextDouble(), underwater: true)),
                    UnderFeature.Vents   => Track(MapFeatureMeshes.CreateVents(rng, cellSize)),
                    UnderFeature.Geothermal => Track(MapFeatureMeshes.CreateShallowVents(rng, cellSize)),
                    UnderFeature.Trench  => Track(MapFeatureMeshes.CreateTrench(rng, cellSize, cell.TrenchEdges)),
                    _ => plants.Under(rng, cell.Under,
                                      cell.UnderPlants.Count > 0 ? cell.UnderPlants[0] : null,
                                      cell.UnderPlants.Count > 1 ? cell.UnderPlants[1] : null,
                                      BedDensity(cell) * (MeadowCovered(cell) ? MeadowPropShare : 1f),
                                      groundwater: !cell.IsWater && cell.Under == UnderKind.Lakebed),
                };
                if (mesh == null) continue;
                var go = new GameObject(mesh.name);
                if (!Application.isPlaying) go.hideFlags = HideFlags.DontSave;
                go.transform.SetParent(cell.transform, false);
                go.transform.localPosition = Vector3.up * UnderSurface(cell); // on the seabed, below sea level
                go.transform.localRotation = rock || cell.UnderFeature == UnderFeature.Trench ? Quaternion.identity // sampled in map space / meets its neighbours edge to edge: must not turn
                                           : Quaternion.Euler(0f, 60f * rng.Next(6), 0f); // hex-filling: keep edges aligned
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                bool water = cell.Under is UnderKind.Seabed or UnderKind.Lakebed && cell.UnderFeature == UnderFeature.None;
                var rend = go.AddComponent<MeshRenderer>();
                rend.sharedMaterial = rock ? BedrockMaterial() : water ? SwayMaterial() : featureMaterial;
                if (!rock) FitPropsToSeabed(cell, rend); // follow the floor's slope across the tile (the plateau under the rock is flat)
                if (cell.UnderFeature == UnderFeature.Geothermal && Application.isPlaying && MapFeatureMeshes.TryGetSteamVents(mesh, out var seeps))
                    go.AddComponent<GeothermalSteam>().Init(cellSize, WorldSeed ^ cell.Coordinates.GetHashCode(), seeps, -1, underwater: true);
                go.SetActive(false);
                underObjects.Add(go);
                if (!rock && cell.UnderFeature == UnderFeature.None && !(cell.IsWater && cell.Under == UnderKind.Cave))
                    MarkPlantProp(cell, go, under: true); // a bed of the tile's plants (a habitat grove may stand in for it)
            }
        }

        // The prop material with swaying turned on, for seabed and lakebed plants: tall fronds lean
        // slowly with the swell, low algae barely stir (MapFeature.shader _Sway)
        private Material swayMaterial;
        private Material SwayMaterial()
        {
            if (swayMaterial == null)
            {
                swayMaterial = new Material(featureMaterial) { name = "MapFeaturesSway" };
                swayMaterial.SetVector("_Sway", new Vector4(0.18f, 0.25f * cellSize, 0.9f, 2.5f * cellSize));
            }
            return swayMaterial;
        }

        // Solid bedrock as one mass of rock rather than hex blocks: each bedrock tile's piece fills
        // the whole hex (no groove), and its top, strata and skin are all sampled in map space, so
        // neighbouring pieces meet seamlessly. Only where the rock meets an open tile does it show a
        // wall, and that edge wanders in and out instead of running along the hex side. The top is
        // broad, gently terraced sheets; the walls step out a little band by band. The look comes
        // from real rock textures (RockMass.shader): granite, limestone, basalt and sandstone, each
        // covering its own broad regions and blending into the next (weights in the vertex colour).
        private const int BedrockRings = 4, BedrockBands = 4;
        private static readonly string[] BedrockSkins = { "CliffGranite", "CliffLimestone", "CliffBasalt", "CliffSandstone" };
        private Material bedrockMaterial;

        private Material BedrockMaterial()
        {
            if (bedrockMaterial != null) return bedrockMaterial;
            var shader = Resources.Load<Shader>("Shaders/RockMass") ?? Shader.Find("NaturalHistory/RockMass");
            if (shader == null) return featureMaterial;
            bedrockMaterial = new Material(shader) { name = "Bedrock", hideFlags = HideFlags.DontSave };
            string[] slots = { "_SkinA", "_SkinB", "_SkinC", "_SkinD" };
            for (int i = 0; i < slots.Length; i++)
            {
                var tex = Resources.Load<Texture2D>("TerrainSurfaces/" + BedrockSkins[i]);
                if (tex != null) bedrockMaterial.SetTexture(slots[i], tex);
            }
            bedrockMaterial.SetFloat("_Tiling", 0.45f / cellSize);
            return bedrockMaterial;
        }

        private Mesh CreateBedrockMesh(HexCell cell, HexCell[] edgeNeighbors)
        {
            float corner = cellSize, apo = corner * 0.8660254f;
            var here = cell.Coordinates.ToWorldPosition(cellSize);
            float Noise(Vector3 local, float freq, float shift)
            {
                var p = OnMapLoop(new Vector2(here.x + local.x, here.z + local.z)) * (freq / cellSize)
                      + new Vector3(shift, shift * 0.37f, shift * 1.91f) + Vector3.one * (WorldSeed % 911);
                return PerlinNoise3D.Sample(p.x, p.y, p.z);
            }
            // Height of the top: broad sheets, softly stepped, with a finer roughness on them
            float Top(Vector3 local)
            {
                float q = (0.5f + 0.7f * Noise(local, 0.5f, 11f)) * 2.5f;
                float step = Mathf.Floor(q) + Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.55f, 1f, q - Mathf.Floor(q)));
                return cellSize * (0.16f + 0.06f * Mathf.Clamp(step, 0f, 3f) + 0.02f * Noise(local, 2.2f, 23f));
            }
            Vector3 TopNormal(Vector3 local)
            {
                float e = cellSize * 0.04f;
                float dx = Top(local + new Vector3(e, 0f, 0f)) - Top(local - new Vector3(e, 0f, 0f));
                float dz = Top(local + new Vector3(0f, 0f, e)) - Top(local - new Vector3(0f, 0f, e));
                return new Vector3(-dx, 2f * e, -dz).normalized;
            }
            // Which rock: four broad regional fields, the strongest dominating, blended at the edges
            Color Skin(Vector3 local)
            {
                var w = new Vector4(Noise(local, 0.07f, 101f), Noise(local, 0.07f, 211f), Noise(local, 0.07f, 307f), Noise(local, 0.07f, 401f));
                for (int i = 0; i < 4; i++) w[i] = Mathf.Exp(9f * w[i]);
                float sum = w.x + w.y + w.z + w.w;
                return new Color(w.x / sum, w.y / sum, w.z / sum, w.w / sum);
            }
            bool Open(int e) => edgeNeighbors[e] != null && edgeNeighbors[e].Terrain != null && edgeNeighbors[e].Under != UnderKind.Bedrock;
            var cornerDir = new Vector3[6];
            for (int i = 0; i < 6; i++) cornerDir[i] = new Vector3(Mathf.Sin(Mathf.Deg2Rad * 60f * i), 0f, Mathf.Cos(Mathf.Deg2Rad * 60f * i));
            Vector3 EdgeNormal(int e) => new(Mathf.Sin(Mathf.Deg2Rad * (60f * e + 30f)), 0f, Mathf.Cos(Mathf.Deg2Rad * (60f * e + 30f)));

            // Point b of ring a in sector s (between corners s and s + 1); on an open edge the rim
            // wanders in and out, never at the corners (shared with the neighbouring pieces)
            Vector3 Point(int s, int a, int b)
            {
                if (a == 0) return Vector3.zero;
                var p = Vector3.Lerp(cornerDir[s], cornerDir[(s + 1) % 6], b / (float)a) * (corner * a / BedrockRings);
                if (a == BedrockRings && b > 0 && b < a && Open(s))
                    p += EdgeNormal(s) * (apo * Mathf.Lerp(-0.16f, 0.1f, 0.5f + 0.8f * Noise(p, 1.7f, 41f)) * Mathf.Sin(Mathf.PI * b / a));
                return p;
            }

            var verts = new List<Vector3>(); var normals = new List<Vector3>(); var colors = new List<Color>();
            var uv0 = new List<Vector2>(); var uv1 = new List<Vector2>(); var tris = new List<int>();
            int Vertex(Vector3 p, Vector3 n)
            {
                verts.Add(p); normals.Add(n); colors.Add(Skin(p));
                uv0.Add(new Vector2(here.x + p.x, here.z + p.z)); // map position: the skin runs on across tiles
                uv1.Add(new Vector2(p.y, 0f));
                return verts.Count - 1;
            }

            // The top: each sector a triangular grid sharing its vertices, smooth
            var top = new Dictionary<(int, int, int), int>();
            int TopVertex(int s, int a, int b)
            {
                // the same point seen from the next sector: ring a's last point of sector s is the first of s + 1
                if (a == 0) { s = 0; b = 0; }
                else if (b == a) { s = (s + 1) % 6; b = 0; }
                if (top.TryGetValue((s, a, b), out int i)) return i;
                var p = Point(s, a, b);
                p.y = Top(p);
                return top[(s, a, b)] = Vertex(p, TopNormal(p));
            }
            for (int s = 0; s < 6; s++)
                for (int a = 0; a < BedrockRings; a++)
                    for (int b = 0; b <= a; b++)
                    {
                        int i0 = TopVertex(s, a, b), i1 = TopVertex(s, a + 1, b), i2 = TopVertex(s, a + 1, b + 1);
                        tris.Add(i0); tris.Add(i1); tris.Add(i2);
                        if (b < a) { int i3 = TopVertex(s, a, b + 1); tris.Add(i0); tris.Add(i2); tris.Add(i3); }
                    }

            // Walls where the rock meets an open tile: bands, each a little proud of the one above
            float bottom = -cellSize * 0.2f;
            Vector3 Level(int s, int b, int k)
            {
                var p = Point(s, BedrockRings, b);
                float h = Top(p);
                if (k == BedrockBands) return new Vector3(p.x, h, p.z);
                float t = k / (float)BedrockBands;
                float y = Mathf.Lerp(bottom, h, t) + (k > 0 ? 0.015f * cellSize * Noise(p, 3f, 71f + k) : 0f);
                float ledge = k > 0 ? apo * 0.03f * (BedrockBands - k) * (0.6f + 0.4f * Noise(p, 2f, 83f + k)) * Mathf.Sin(Mathf.PI * b / BedrockRings) : 0f;
                return new Vector3(p.x, y, p.z) + EdgeNormal(s) * ledge;
            }
            void Quad(Vector3 t0, Vector3 t1, Vector3 b0, Vector3 b1)
            {
                var n = Vector3.Cross(b0 - t0, t1 - t0).normalized;
                int i0 = Vertex(t0, n), i1 = Vertex(b0, n), i2 = Vertex(t1, n), i3 = Vertex(b1, n);
                tris.Add(i0); tris.Add(i1); tris.Add(i2);
                tris.Add(i2); tris.Add(i1); tris.Add(i3);
            }
            for (int s = 0; s < 6; s++)
            {
                if (!Open(s)) continue;
                for (int b = 0; b < BedrockRings; b++)
                    for (int k = 0; k < BedrockBands; k++)
                        Quad(Level(s, b, k + 1), Level(s, b + 1, k + 1), Level(s, b, k), Level(s, b + 1, k));
            }

            var mesh = new Mesh { name = "Bedrock" };
            mesh.SetVertices(verts);
            mesh.SetNormals(normals);
            mesh.SetColors(colors);
            mesh.SetUVs(0, uv0);
            mesh.SetUVs(1, uv1);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            return mesh;
        }

        // ---------- The view ----------

        private static bool WaterBed(UnderKind k) => k is UnderKind.Seabed or UnderKind.DeepSeabed or UnderKind.Lakebed;

        private void ApplyUnderView()
        {
            if (cells == null) return;
            bool on = UnderView.On;
            foreach (var go in featureObjects) if (go != null) go.SetActive(!on);
            if (on && underDirty) BuildUnderProps();
            foreach (var go in underObjects) if (go != null) go.SetActive(on);

            ShowSeabedRelief(on);
            ShowPlateau(on);
            var textures = new Texture[6];
            var tints    = new Vector4[6];
            var scales   = new float[6];
            foreach (var cell in cells)
            {
                if (cell.Terrain == null) continue;
                if (!on) { cell.ShowSurface(); continue; }
                // Fade into the neighbouring beds: water beds into water beds, rock and caves into rock
                System.Array.Clear(textures, 0, 6);
                System.Array.Clear(tints, 0, 6);
                System.Array.Clear(scales, 0, 6);
                var n = EdgeNeighbors(cell);
                for (int e = 0; e < 6; e++)
                {
                    if (n[e]?.Terrain == null || WaterBed(n[e].Under) != WaterBed(cell.Under)) continue;
                    var m = UnderMaterial(n[e]);
                    if (m == null || !m.HasProperty("_BaseMap")) continue;
                    var t = UnderTint(n[e]);
                    textures[e] = m.GetTexture("_BaseMap");
                    tints[e]    = new Vector4(t.r, t.g, t.b, 1f);
                    scales[e]   = m.HasProperty("_Tiling") ? m.GetFloat("_Tiling") : 0f;
                }
                // (water tiles too, whatever lies below: a flooded cave under a lake sits at the lake's depth,
                // where the land shading would paint a sandy beach over it)
                cell.ShowUnder(UnderMaterial(cell), UnderTint(cell), textures, tints, scales, waterBed: WaterBed(cell.Under) || cell.IsWater);
            }
            ShowGroupsForView();
        }

        private Material UnderMaterial(UnderKind kind)
        {
            if (!underMaterials.TryGetValue(kind, out var m) || m == null)
                underMaterials[kind] = m = Resources.Load<Material>($"Materials/Under/Under{kind}");
            return m;
        }

        // A water tile whose plants are mats, crusts or turf shows them painted into its floor
        // (UnderMeshes.CoverOf), e.g. Materials/Under/UnderSeabedCoralline; otherwise the plain floor.
        private readonly Dictionary<string, Material> coverMaterials = new();
        // Meadows: about 40% of the seabed and lakebed with water plants, in broad regions, shows its
        // plants painted into the floor (seagrass meadow, kelp bed, seaweed or waterweed meadow, by
        // the main species) with only MeadowPropShare of the 3D plants standing on it — much less to draw.
        private const float MeadowPropShare = 0.3f;
        private const float SparseBedDensity = 0.25f;
        // noise above this is meadow: 40% of the beds, 55% from the Cretaceous on, when the seas hold
        // much more plant bed (measured on PerlinNoise3D's distribution)
        private float MeadowThreshold => DisplayedAge >= NaturalHistory.Core.GeologicalAge.Cretaceous ? -0.037f : 0.074f;
        private bool IsMeadow(HexCell cell)
        {
            if (cell.Under is not (UnderKind.Seabed or UnderKind.Lakebed) || cell.UnderPlants.Count == 0) return false;
            var pos = cell.Coordinates.ToWorldPosition(cellSize);
            var p = OnMapLoop(new Vector2(pos.x, pos.z)) * (0.22f / cellSize) + new Vector3(311f, 77f, 913f) + Vector3.one * (WorldSeed % 1000);
            return PerlinNoise3D.Sample(p.x, p.y, p.z) > MeadowThreshold;
        }

        // Whether this tile's floor is shown as a stromatolite floor (named so in the tile panel)
        public bool ShowsStromatoliteFloor(HexCell cell) => FloorCover(cell) == "Stromatolite";

        private bool MeadowCovered(HexCell cell) => MapFeatureMeshes.IsMeadowCover(FloorCover(cell));

        // The painted floor a water tile shows (now only stromatolites, on the tiles where they are the
        // floor), or null for the plain, sunlit seabed.
        private string FloorCover(HexCell cell)
        {
            if (cell.UnderFeature != UnderFeature.None || cell.Under is not (UnderKind.Seabed or UnderKind.DeepSeabed or UnderKind.Lakebed)) return null;
            if (!cell.IsWater) return null; // underground lakes: dark water, no mats or stromatolites
            if (sparseBeds.Contains(cell)) return null; // sea deserts: plain sand floor (HexGrid.Barren)
            var plants = cell.UnderPlants;
            string cover = MapFeatureMeshes.CoverOf(cell.Under, plants.Count > 0 ? plants[0] : null, plants.Count > 1 ? plants[1] : null, IsMeadow(cell));
            // painted: stromatolite floors; mats, algal turf and meadows as see-through clumps on the
            // plain floor (tools/terrain/mat_patches.py). Coralline crusts show as their 3D plants.
            return cover is "Stromatolite" or "MicrobialMat" or "BacterialMat" or "AlgalTurf" || MapFeatureMeshes.IsMeadowCover(cover) ? cover : null;
        }

        private int StromatoliteVariant(HexCell cell)
        {
            var pos = cell.Coordinates.ToWorldPosition(cellSize);
            var p = OnMapLoop(new Vector2(pos.x, pos.z)) * (0.3f / cellSize) + Vector3.one * 517f;
            float n = PerlinNoise3D.Sample(p.x, p.y, p.z);
            var (q, r) = cell.Coordinates.ToOffsetCoordinates();
            int jitter = ((q * 7 + r * 13) & 7) == 0 ? 1 : 0; // the odd tile breaks a patch up
            return ((n < -0.128f ? 0 : n > 0.128f ? 2 : 1) + jitter) % 3;
        }

        private Material groundwaterMaterial;

        private Material UnderMaterial(HexCell cell)
        {
            // underground lakes under the land: clear lake-blue water (tools/terrain/groundwater.py),
            // not the green-brown lakebed
            if (!cell.IsWater && cell.Under == UnderKind.Lakebed)
            {
                groundwaterMaterial ??= Resources.Load<Material>("Materials/Under/UnderGroundwater");
                if (groundwaterMaterial != null) return groundwaterMaterial;
            }
            string cover = FloorCover(cell);
            if (cover != null)
            {
                string name = $"Under{cell.Under}{cover}";
                // stromatolite fields come in three kinds (domes, current-drawn heads, columns), mixed
                // in patches so neighbouring tiles differ (Materials/Under/...Stromatolite, 2, 3)
                if (cover == "Stromatolite") name += StromatoliteVariant(cell) switch { 1 => "2", 2 => "3", _ => "" };
                if (!coverMaterials.TryGetValue(name, out var m) || m == null)
                    coverMaterials[name] = m = Resources.Load<Material>($"Materials/Under/{name}");
                if (m != null) return m;
            }
            return UnderMaterial(cell.Under);
        }

        // Floors keep their own colours under a light veil of water: seabed (and old sea floors under
        // the land) a faint pale blue, lakebeds a fainter green-blue, so they read as under water
        // without hiding the floor; only the deepest layer, the deep seabed, is tinted deep blue
        // (darker the deeper it lies). Stromatolite floors take the same veil, and so do the 3D
        // stromatolites on them (MapFeatureMeshes.SeaVeil), so floor and domes are one tone. Plus slight per-tile variation; volcanic ground and bedrock are darker.
        private static readonly Color DeepSea   = new(0.62f, 0.82f, 1.5f);
        private static Color SeaVeil  => MapFeatureMeshes.SeaVeil;
        private static Color LakeVeil => MapFeatureMeshes.LakeVeil;

        private Color UnderTint(HexCell cell)
        {
            var (q, r) = cell.Coordinates.ToOffsetCoordinates();
            uint h = unchecked((uint)(q * 73856093) ^ (uint)(r * 19349663));
            float j = 0.97f + 0.06f * ((h & 0xFFFF) / 65535f); // slight, so neighbouring tiles read as one floor
            if (cell.UnderFeature != UnderFeature.None) j *= 0.92f;
            if (cell.Under == UnderKind.Bedrock) j *= 0.6f;
            // a little lighter on the banks and darker in the hollows and the deep, so the seabed's
            // relief (HexGrid.Seabed) shows in its shading too
            if (cell.IsWater && cell.Terrain.kind == TerrainKind.SaltWater)
                j *= Mathf.Lerp(1.06f, 0.72f, Mathf.InverseLerp(0.03f, 0.5f, cell.SurfaceHeight - UnderSurface(cell)));
            if (cell.Under == UnderKind.Seabed) return SeaVeil * j;
            if (cell.Under == UnderKind.Lakebed) return (cell.IsWater ? LakeVeil : Color.white) * j; // groundwater lakes: their floor is lake-blue already (UnderGroundwater)
            if (cell.Under != UnderKind.DeepSeabed || FloorCover(cell) == "Stromatolite") return Color.white * j;
            j *= Mathf.Lerp(1f, 0.8f, Mathf.InverseLerp(0.5f, 1f, cell.Depth));
            return DeepSea * j;
        }

        // Each layer shows its own animals (UnderView.Shows): the under layer its niches and the
        // burrowers, the surface its niches and the air-breathers coming up, the sky the fliers
        private void ShowGroupsForView()
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null) return;
            foreach (var g in colonies.Groups)
            {
                if (g == null) continue;
                bool visible = UnderView.Shows(g);
                var cell = g.Cell;
                float depth = 0f;
                bool seabed = false;
                if (UnderView.On && cell != null && cell.Terrain != null)
                {
                    // down to the seabed in the under view: bottom dwellers onto it, swimmers half way;
                    // on land the underground animals stand on the plateau (above or below the surface's top)
                    depth = cell.SurfaceHeight - UnderSurface(cell);
                    bool bottom = !cell.IsWater || g.Niche == Niche.Benthic || Niches.OnSeabed(g.Definition);
                    if (!bottom) depth *= 0.5f;
                    seabed = bottom && cell.IsWater;
                }
                else if (UnderView.Sky && visible && cell != null)
                    depth = -Mathf.Max(0f, SkyLayer.DeckHeight + 0.05f - (cell.transform.position.y + cell.SurfaceHeight)); // up above the clouds
                g.DepthOffset = depth;
                g.OnSeabed = seabed;
                foreach (var rend in g.GetComponentsInChildren<Renderer>(true))
                    if (rend.enabled != visible) rend.enabled = visible;
            }
        }

        // Groups spawn, move, reproduce and evolve at any time: keep their visibility in step, and
        // follow a new tile selection or Tab at once
        private int shownFocus = -1;
        private HexCell shownSelection;
        private void LateUpdate()
        {
            if (!Application.isPlaying) return;
            bool focusChanged = UnderView.Focus.Version != shownFocus || CellSelector.Selected != shownSelection;
            if (!focusChanged && Time.unscaledTime < nextGroupCheck) return;
            nextGroupCheck = Time.unscaledTime + 0.25f;
            shownFocus = UnderView.Focus.Version;
            shownSelection = CellSelector.Selected;
            ShowGroupsForView();
        }
    }
}
