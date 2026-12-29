using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    public static class WorldGenerator
    {
        // What the generator decided about a tile before any climate is applied, kept on the cell so
        // the map can be reclassified for another date (Reshape): sea level, temperature, aridity…
        public struct CellInputs
        {
            public float e, rugged, m, f; // ranks 0..1: elevation (whole map), ruggedness (land), moisture, forest patchiness
            public float lat;              // 0 at the equator, 1 at the poles
            public int level;              // terrace level as generated (0 = water)
        }

        // Climate of a date, as shifts of the thresholds (see Climate.EarthHistory). Today = no shift.
        public struct Conditions
        {
            public float sea;        // + floods low land, − exposes shelves (share of the map)
            public float warmth;     // added to temperature (0..1 scale); the poles warm most
            public float aridity;    // subtracted from moisture: + more desert, − wetter
            public float vegetation; // forest cover multiplier (1 = today)
            public float volcanism;  // share of mountains that are volcanoes multiplier (1 = today)

            public static readonly Conditions Today = new() { vegetation = 1f, volcanism = 1f };
        }

        private static Dictionary<TerrainKind, TerrainType> terrainCache;

        // The generator's version, kept in saves (SaveData.mapGenerator) because a saved map is made
        // again from its seed: 1 joins the seas (ConnectSeas), 2 joins them clear of the polar sea that
        // freezes over in cold times (FreezeLat). Loading sets NextVersion to the save's,
        // so an older save gets its map back unchanged; Generate uses it once, and LastVersion is the
        // version of the map on show (what a save then records).
        public const int Version = 2;
        public static int? NextVersion;
        public static int LastVersion { get; private set; } = Version;

        public static void Generate(HexCell[,] cells, int width, int height, int seed)
        {
            int version = NextVersion ?? Version;
            NextVersion = null;
            LastVersion = version;

            var terrains = new Dictionary<TerrainKind, TerrainType>();
            foreach (var t in Resources.LoadAll<TerrainType>("Terrains"))
                terrains[t.kind] = t;

            if (terrains.Count == 0)
            {
                Debug.LogWarning("[WorldGenerator] No terrain assets found in Resources/Terrains.");
                return;
            }

            var rng   = new System.Random(seed);
            Vector3 RandomOffset() => new((float)rng.NextDouble() * 1000f, (float)rng.NextDouble() * 1000f, (float)rng.NextDouble() * 1000f);
            var eOff = RandomOffset();
            var mOff = RandomOffset();
            var fOff = RandomOffset();
            var rOff = RandomOffset();
            var cOff = RandomOffset();
            const float scale       = 0.16f; // continent-sized elevation/moisture blobs
            const float ridgeScale  = 0.16f; // mountain ranges
            const float forestScale = 0.35f; // finer than climate noise → patchy woods, not one huge forest
            const float cliffScale  = 0.22f; // stretches of rocky, cliffed coast

            // Pass 1: raw noise per cell (index = r * width + q)
            int n = width * height;
            var rawE = new float[n];
            var rawM = new float[n];
            var rawF = new float[n];
            var rawR = new float[n];
            var rawC = new float[n];
            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
            {
                int i = r * width + q;
                // Position around the map's east–west loop (odd rows sit half a column right)
                float around = (q + 0.5f * (r & 1)) / width;
                // fBm elevation (5 octaves), sinking toward the poles so the top/bottom rows are sea
                float cy = (r / (float)(height - 1) - 0.5f) * 2f;
                rawE[i] = FBm(OnCylinder(around, r, width, scale) + eOff, 5) - Mathf.Pow(Mathf.Abs(cy), 3f) * 0.3f;
                rawM[i] = FBm(OnCylinder(around, r, width, scale) + mOff, 4);
                rawF[i] = FBm(OnCylinder(around, r, width, forestScale) + fOff, 3);
                rawR[i] = RidgedFBm(OnCylinder(around, r, width, ridgeScale) + rOff, 4);
                rawC[i] = FBm(OnCylinder(around, r, width, cliffScale) + cOff, 3);
            }

            // Pass 2: replace raw noise with ranks (0..1), so every threshold below is a share of
            // the map rather than a noise value. Land/mountain proportions then hold for any map
            // size and don't depend on Perlin noise's narrow, octave-averaged range.
            var all  = new List<int>(n);
            for (int i = 0; i < n; i++) all.Add(i);
            var e = Rank(rawE, all);
            var m = Rank(rawM, all);
            var f = Rank(rawF, all);

            var c = Rank(rawC, all);
            if (version >= 1) ConnectSeas(e, width, height, version >= 2);

            var land = all.FindAll(i => e[i] >= WaterThreshold);
            var coast = CoastDistance(e, width, height);
            // Ruggedness: ridged noise, nudged toward high ground so ranges favour the interior and
            // away from the sea, so land usually steps down highland → lowland → shore. Only in a few
            // stretches (CliffCoastShare of the map) may hills and mountains reach the water as cliffs.
            var ridge = new float[n];
            foreach (int i in land)
            {
                bool cliffCoast = c[i] > 1f - CliffCoastShare;
                float penalty = cliffCoast ? 0f : coast[i] switch { 1 => 0.6f, 2 => 0.3f, 3 => 0.1f, _ => 0f };
                ridge[i] = rawR[i] + 0.3f * e[i] - penalty;
            }
            var rugged = Rank(ridge, land);
            var landE  = Rank(rawE, land);

            for (int r = 0; r < height; r++)
            for (int q = 0; q < width; q++)
            {
                int i = r * width + q;
                bool isLand = e[i] >= WaterThreshold;
                int level   = isLand ? ToElevationLevel(landE[i], rugged[i]) : 0;
                // Lowland rises gently from the shore: level 1 on the coast, 2 one tile in, …
                if (isLand && level < 5) level = Mathf.Min(level, coast[i]);

                // Temperature: hot at equator (center row), cold at poles and altitude
                float lat  = Mathf.Abs(r / (float)(height - 1) - 0.5f) * 2f;
                float temp = Temperature(new CellInputs { lat = lat }, level, Conditions.Today);

                cells[q, r].SetInputs(new CellInputs { e = e[i], rugged = isLand ? rugged[i] : 0f, m = m[i], f = f[i], lat = lat, level = level });
                var kind = ClassifyTerrain(e[i], rugged[i], m[i], temp, Conditions.Today);
                if (terrains.TryGetValue(kind, out var terrain))
                    cells[q, r].SetTerrain(terrain);
                var feature = ChooseFeature(kind, m[i], temp, f[i], Conditions.Today);
                if (!isLand && kind == TerrainKind.IceSheet) level = 1; // polar ice cap over the sea
                cells[q, r].SetElevation(level);
                // Water depth from the same elevation ranks: 0 where it meets the land, 1 in the
                // deepest sea or the middle of the deepest lake
                cells[q, r].SetDepth(kind == TerrainKind.SaltWater  ? Mathf.InverseLerp(SaltWaterThreshold, 0f, e[i])
                                   : kind == TerrainKind.FreshWater ? Mathf.InverseLerp(WaterThreshold, SaltWaterThreshold, e[i])
                                   : 0f);
                cells[q, r].SetFeature(feature);
                cells[q, r].SetClimate(kind, feature, m[i]);
            }

            Debug.Log($"[WorldGenerator] Generated world (seed={seed}).");
        }

        public const int MaxElevation = 10;

        // Reclassifies every tile for a date's climate from its stored inputs: the shoreline moves
        // with sea level (low land floods into shallow sea, shelves come up as lowland), the
        // temperature belts shift (more or less tundra and ice), deserts grow or shrink with aridity,
        // forests with the vegetation factor, volcanoes with volcanism. Returns true if any tile
        // changed between land and water (meshes, rivers and the under layer need rebuilding then).
        public static bool Reshape(HexCell[,] cells, Conditions c)
        {
            if (terrainCache == null)
            {
                terrainCache = new Dictionary<TerrainKind, TerrainType>();
                foreach (var t in Resources.LoadAll<TerrainType>("Terrains")) terrainCache[t.kind] = t;
            }
            float saltT  = SaltWaterThreshold + c.sea;
            float waterT = WaterThreshold + c.sea;
            bool coastChanged = false;
            foreach (var cell in cells)
            {
                if (cell == null || !cell.HasInputs) continue;
                var g = cell.Inputs;
                var (land, level, kind, feature) = Classify(g, c, waterT);
                if (cell.IsWater == land || cell.Elevation != level) coastChanged |= cell.IsWater == land;
                if (terrainCache.TryGetValue(kind, out var terrain)) cell.SetTerrain(terrain);
                cell.SetElevation(level);
                cell.SetDepth(kind == TerrainKind.SaltWater  ? Mathf.InverseLerp(saltT, 0f, g.e)
                            : kind == TerrainKind.FreshWater ? Mathf.InverseLerp(waterT, saltT, g.e)
                            : 0f);
                cell.SetFeature(feature);
                cell.SetClimate(kind, feature, g.m);
            }
            return coastChanged;
        }

        // Whether Reshape for these conditions would change any tile (land or water, level, climate
        // kind or feature); nothing is changed. A shift in the climate too small to move a tile
        // isn't worth redrawing the map for (HexGrid.OnTimeChanged).
        public static bool WouldReshape(HexCell[,] cells, Conditions c)
        {
            float waterT = WaterThreshold + c.sea;
            foreach (var cell in cells)
            {
                if (cell == null || !cell.HasInputs || cell.Terrain == null) continue;
                var (land, level, kind, feature) = Classify(cell.Inputs, c, waterT);
                if (cell.IsWater == land || cell.Elevation != level || cell.Biome != kind || cell.BiomeFeature != feature) return true;
            }
            return false;
        }

        private static (bool land, int level, TerrainKind kind, TerrainFeature feature) Classify(CellInputs g, Conditions c, float waterT)
        {
            bool land = g.e >= waterT;
            int level = !land ? 0 : g.level > 0 ? g.level : 1; // an exposed shelf is low coastal plain
            float temp = Temperature(g, level, c);
            var kind = ClassifyTerrain(g.e, land ? g.rugged : 0f, g.m, temp, c);
            if (!land && kind == TerrainKind.IceSheet) { land = true; level = 1; } // the sea frozen into a polar ice cap
            return (land, level, kind, ChooseFeature(kind, g.m, temp, g.f, c));
        }

        // Shares of the map (elevation rank) and of the land (ruggedness rank)
        // The land share today comes from the New Game screen (GameOptions.LandShare; Normal = 50%):
        // below WaterThreshold is water, the 8% just under it shallow/fresh water, the rest open sea
        static float WaterThreshold     => 1f - Core.GameOptions.LandShare;
        static float SaltWaterThreshold => WaterThreshold - 0.08f;
        const float HillThreshold      = 0.62f; // most rugged 38% of land is hills or mountains…
        const float MountainThreshold  = 0.80f; // …and the top 20% of land is mountains

        const float TropicalTemp = 0.68f; // warmer than this is the tropical belt
        const float PolarCapTemp = 0.2f;  // colder than this the polar sea freezes into an ice cap
        const float CliffCoastShare = 0.15f; // share of the map where highland may meet the sea

        // ---------- One world ocean ----------

        // The lowest sea of the whole history (EarthHistory: the −125 m of the ice ages, at
        // 0.00035 of the map per metre, ≈ −0.044 of the map), so the seas stay joined at every date
        const float LowestSea = -0.05f;
        const int MinBasin = 3; // seas of fewer tiles may stay apart (lagoons, crater lakes)
        // The latitude (0 equator .. 1 pole) past which the sea freezes into a polar ice cap, which is
        // land (Classify), in the coldest time of the history (8 °C, the Late Ordovician and the ice
        // ages: Temperature < PolarCapTemp from about 0.79), less a little
        const float FreezeLat = 0.75f;

        // However much of the map is land, the open seas form one ocean: every sea of MinBasin tiles
        // or more, at the lowest sea level of the history, is joined to the largest by a strait cut
        // through the lowest land between them (cheapest path: short, and over low ground rather than
        // through mountains). The strait's tiles are lowered just under that sea level, so it stays
        // open at every date; the rest of the map is untouched. clearOfIce: the polar sea that may
        // freeze over (FreezeLat) neither joins seas nor carries a strait, so they stay joined in the
        // ice ages too (older maps: it did).
        static void ConnectSeas(float[] e, int width, int height, bool clearOfIce)
        {
            float sea = SaltWaterThreshold + LowestSea;
            int n = width * height;
            bool Frozen(int i) => clearOfIce && Mathf.Abs(i / width / (float)(height - 1) - 0.5f) * 2f > FreezeLat;
            bool Sea(int i) => e[i] < sea && !Frozen(i);
            var comp = new int[n];
            for (int pass = 0; pass < 200; pass++)
            {
                // the seas, as connected bodies of water
                var sizes = new List<int>();
                for (int i = 0; i < n; i++) comp[i] = -1;
                var queue = new Queue<int>();
                for (int i = 0; i < n; i++)
                {
                    if (!Sea(i) || comp[i] >= 0) continue;
                    int id = sizes.Count, size = 0;
                    comp[i] = id;
                    queue.Enqueue(i);
                    while (queue.Count > 0)
                    {
                        int k = queue.Dequeue();
                        size++;
                        foreach (int j in Neighbours(k, width, height))
                            if (Sea(j) && comp[j] < 0) { comp[j] = id; queue.Enqueue(j); }
                    }
                    sizes.Add(size);
                }
                if (sizes.Count < 2) return;
                int main = 0, apart = -1;
                for (int k = 1; k < sizes.Count; k++) if (sizes[k] > sizes[main]) main = k;
                for (int k = 0; k < sizes.Count; k++)
                    if (k != main && sizes[k] >= MinBasin && (apart < 0 || sizes[k] > sizes[apart])) apart = k;
                if (apart < 0) return;

                // the cheapest way from that sea to the ocean (Dijkstra): a step onto land costs 1 and
                // more the higher the land
                var cost = new float[n];
                var from = new int[n];
                for (int i = 0; i < n; i++) { cost[i] = float.MaxValue; from[i] = -1; }
                var open = new SortedSet<(float cost, int i)>();
                for (int i = 0; i < n; i++)
                    if (comp[i] == apart) { cost[i] = 0f; open.Add((0f, i)); }
                int reached = -1;
                while (open.Count > 0)
                {
                    var (cd, k) = open.Min;
                    open.Remove(open.Min);
                    if (comp[k] == main) { reached = k; break; }
                    foreach (int j in Neighbours(k, width, height))
                    {
                        if (Frozen(j)) continue;
                        float step = e[j] < sea ? 0.05f : 1f + 20f * (e[j] - sea);
                        if (cd + step >= cost[j]) continue;
                        if (cost[j] < float.MaxValue) open.Remove((cost[j], j));
                        cost[j] = cd + step;
                        from[j] = k;
                        open.Add((cost[j], j));
                    }
                }
                if (reached < 0) return;
                // the strait: just under the lowest sea
                for (int k = from[reached]; k >= 0 && comp[k] != apart; k = from[k])
                    if (e[k] >= sea) e[k] = sea - 0.004f;
            }
        }

        static IEnumerable<int> Neighbours(int i, int width, int height)
        {
            int q = i % width, r = i / width, shift = r & 1;
            for (int k = 0; k < 6; k++)
            {
                int nq, nr;
                switch (k)
                {
                    case 0:  nq = q - 1; nr = r; break;
                    case 1:  nq = q + 1; nr = r; break;
                    case 2:  nq = q - 1 + shift; nr = r - 1; break;
                    case 3:  nq = q + shift;     nr = r - 1; break;
                    case 4:  nq = q - 1 + shift; nr = r + 1; break;
                    default: nq = q + shift;     nr = r + 1; break;
                }
                if (nr < 0 || nr >= height) continue;
                yield return nr * width + ((nq % width) + width) % width;
            }
        }

        // Hex steps from each land cell to the nearest water (1 = on the coast); 0 for water.
        // Odd rows are shifted right (offset coordinates); columns wrap, rows don't.
        static int[] CoastDistance(float[] e, int width, int height)
        {
            var dist  = new int[width * height];
            var queue = new Queue<int>();
            for (int i = 0; i < dist.Length; i++)
            {
                if (e[i] < WaterThreshold) queue.Enqueue(i);
                else dist[i] = int.MaxValue;
            }
            while (queue.Count > 0)
            {
                int i = queue.Dequeue(), q = i % width, r = i / width;
                int shift = r & 1; // odd rows: diagonal neighbours are at q and q+1, even rows at q-1 and q
                for (int k = 0; k < 6; k++)
                {
                    int nq, nr;
                    switch (k)
                    {
                        case 0:  nq = q - 1; nr = r; break;
                        case 1:  nq = q + 1; nr = r; break;
                        case 2:  nq = q - 1 + shift; nr = r - 1; break;
                        case 3:  nq = q + shift;     nr = r - 1; break;
                        case 4:  nq = q - 1 + shift; nr = r + 1; break;
                        default: nq = q + shift;     nr = r + 1; break;
                    }
                    if (nr < 0 || nr >= height) continue;
                    int j = nr * width + ((nq % width) + width) % width;
                    if (dist[j] <= dist[i] + 1) continue;
                    dist[j] = dist[i] + 1;
                    queue.Enqueue(j);
                }
            }
            for (int i = 0; i < dist.Length; i++) if (dist[i] == int.MaxValue) dist[i] = 99; // no water on the map
            return dist;
        }

        // Terrace bands: lowland 1–4 (by elevation), hills 5–7 and mountains 8–10 (by ruggedness)
        public const int MountainElevation = 8;

        static int ToElevationLevel(float landElevation, float rugged)
        {
            if (rugged > MountainThreshold) return Band(MountainElevation, 3, Mathf.InverseLerp(MountainThreshold, 1f, rugged));
            if (rugged > HillThreshold)     return Band(5, 3, Mathf.InverseLerp(HillThreshold, MountainThreshold, rugged));
            return Band(1, 4, landElevation);
        }

        static int Band(int lowest, int levels, float t) => lowest + Mathf.Min(levels - 1, Mathf.FloorToInt(t * levels));

        // Rank of values[i] among `indices`, scaled to 0..1 (other entries stay 0). Ties break by index.
        static float[] Rank(float[] values, List<int> indices)
        {
            var result = new float[values.Length];
            var sorted = new List<int>(indices);
            sorted.Sort((a, b) => values[a] != values[b] ? values[a].CompareTo(values[b]) : a.CompareTo(b));
            float denom = Mathf.Max(1, sorted.Count - 1);
            for (int k = 0; k < sorted.Count; k++) result[sorted[k]] = k / denom;
            return result;
        }

        // Forests grow on moist, not-too-cold land; f is patchiness noise (both ranks).
        // Conifers take the cold end (tundra edge, high latitudes, altitude).
        static TerrainFeature ChooseFeature(TerrainKind kind, float m, float temp, float f, Conditions c)
        {
            m -= c.aridity;
            // Forest thresholds as today's share of the land, scaled by the vegetation factor
            float Cover(float todayShare) => 1f - Mathf.Clamp01(todayShare * c.vegetation);
            switch (kind)
            {
                case TerrainKind.Rainforest when f > Cover(0.8f):                    return TerrainFeature.Jungle;
                case TerrainKind.Wetland    when temp > TropicalTemp && f > Cover(0.45f): return TerrainFeature.Jungle;
                // no natural reefs on the map: reefs are built by players (World/Bioworks)
                case TerrainKind.Desert     when f > 0.93f:                          return TerrainFeature.Oasis;
                case TerrainKind.Mountain   when f > 1f - 0.06f * c.volcanism:       return TerrainFeature.Volcano;
            }

            bool forested = kind switch
            {
                TerrainKind.Plain   => m > 0.50f && f > Cover(0.55f),
                TerrainKind.Hill    => m > 0.40f && f > Cover(0.50f),
                TerrainKind.Wetland => f > Cover(0.45f),
                TerrainKind.Tundra  => m > 0.50f && f > Cover(0.50f),
                _                   => false,
            };
            if (!forested) return TerrainFeature.None;
            return kind == TerrainKind.Tundra || temp < 0.45f ? TerrainFeature.ConiferForest : TerrainFeature.BroadleafForest;
        }

        // Noise sample point for a cell: the map is rolled into a cylinder whose circumference
        // is `width` cells, so noise matches up where the east and west edges meet.
        // `scale` keeps the same feature size as sampling a flat grid at (col, row) * scale.
        static Vector3 OnCylinder(float around, int row, int width, float scale)
        {
            float angle  = around * Mathf.PI * 2f;
            float radius = width * scale / (Mathf.PI * 2f);
            return new Vector3(Mathf.Cos(angle) * radius, row * scale, Mathf.Sin(angle) * radius);
        }

        // Fractal Brownian Motion: sum octaves at doubling frequency, halving amplitude (0..1)
        static float FBm(Vector3 p, int octaves)
        {
            float val = 0f, amp = 0.5f, freq = 1f, max = 0f;
            for (int o = 0; o < octaves; o++)
            {
                val  += (PerlinNoise3D.Sample(p.x * freq, p.y * freq, p.z * freq) * 0.5f + 0.5f) * amp;
                max  += amp;
                amp  *= 0.5f;
                freq *= 2f;
            }
            return val / max;
        }

        // Ridged multifractal: 1 - |noise| folds each octave into sharp crests, which read as
        // mountain chains instead of round blobs.
        static float RidgedFBm(Vector3 p, int octaves)
        {
            float val = 0f, amp = 0.5f, freq = 1f, max = 0f;
            for (int o = 0; o < octaves; o++)
            {
                float ridge = 1f - Mathf.Abs(PerlinNoise3D.Sample(p.x * freq, p.y * freq, p.z * freq));
                val  += ridge * ridge * amp;
                max  += amp;
                amp  *= 0.5f;
                freq *= 2f;
            }
            return val / max;
        }

        // 0..1: hot at the equator, cold toward the poles and with altitude, shifted by the period's
        // warmth (more at the poles: polar amplification)
        public static float Temperature(CellInputs g, int level, Conditions c) =>
            Mathf.Clamp01(1f - g.lat * 0.9f - level / (float)MaxElevation * 0.3f + c.warmth * (0.5f + g.lat));

        // Whittaker biome classification: elevation rank drives water, ruggedness drives
        // mountain/hill, then temperature × moisture drive lowland biomes. All inputs are ranks.
        static TerrainKind ClassifyTerrain(float e, float rugged, float m, float temp, Conditions c)
        {
            // The polar caps: at the poles the cold freezes sea and land alike into ice (the map's top
            // and bottom rows are sea, so without this there'd be no polar ice at all). Two rows or so
            // at each pole today, more in cold times, none in hothouse periods.
            if (temp < PolarCapTemp) return TerrainKind.IceSheet;

            // Water: the shoreline moves with sea level
            if (e < SaltWaterThreshold + c.sea) return TerrainKind.SaltWater;
            if (e < WaterThreshold + c.sea)     return TerrainKind.FreshWater;
            m -= c.aridity; // drier worlds: the desert and steppe thresholds take more of the land

            // High, rugged terrain overrides climate
            if (rugged > MountainThreshold) return temp < 0.20f ? TerrainKind.IceSheet : TerrainKind.Mountain;
            if (rugged > HillThreshold)     return TerrainKind.Hill;

            // Lowland: Whittaker biome (temperature × moisture)
            // (the top and bottom rows are sea, so the ice and tundra belts start a few rows in)
            if (temp < 0.24f) return TerrainKind.IceSheet;
            if (temp < 0.36f) return TerrainKind.Tundra;
            if (temp > TropicalTemp)
            {
                if (m < 0.18f) return TerrainKind.Desert;
                if (m < 0.42f) return TerrainKind.Savanna;
                if (m > 0.88f) return TerrainKind.Wetland;
                if (m > 0.62f) return TerrainKind.Rainforest;
                return TerrainKind.Plain;
            }
            if (m < 0.15f) return TerrainKind.Desert; // cold desert
            if (m < 0.35f) return TerrainKind.Steppe;
            if (m > 0.82f) return TerrainKind.Wetland;
            return TerrainKind.Plain;
        }
    }
}
