using System.Linq;
using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Props for the layer under sea level (HexGrid.Under): cave formations, soil and burrows, seabed
    // with its water plants (plants.json layer "under"), underwater volcanoes and hydrothermal vents.
    public static partial class MapFeatureMeshes
    {
        static readonly Color CaveRock    = new(0.42f, 0.44f, 0.48f);
        static readonly Color Dripstone   = new(0.78f, 0.72f, 0.62f);
        static readonly Color CavePool    = new(0.10f, 0.22f, 0.30f);
        static readonly Color Crystal     = new(0.80f, 0.86f, 0.95f);
        static readonly Color Soil        = new(0.40f, 0.30f, 0.22f);
        static readonly Color Root        = new(0.48f, 0.38f, 0.28f);
        static readonly Color Burrow      = new(0.12f, 0.09f, 0.07f);
        static readonly Color SeabedStone = new(0.50f, 0.52f, 0.50f);
        static readonly Color Shell       = new(0.92f, 0.86f, 0.76f);
        static readonly Color Nodule      = new(0.16f, 0.15f, 0.16f);
        static readonly Color Chimney     = new(0.16f, 0.14f, 0.14f);
        static readonly Color VentGlow    = new(1.20f, 0.55f, 0.20f);
        static readonly Color TubeWorm    = new(0.92f, 0.90f, 0.85f);
        static readonly Color WormPlume   = new(0.95f, 0.15f, 0.15f);
        static readonly Color Seagrass    = new(0.30f, 0.55f, 0.25f);
        static readonly Color KelpBrown   = new(0.50f, 0.42f, 0.18f);
        static readonly Color CorallinePink = new(0.78f, 0.4f, 0.48f);
        static readonly Color Charophyte  = new(0.40f, 0.58f, 0.30f);

        // The tile's ground in the under layer: formations for caves and soil, water plants (main and
        // second species, may be null) with stones and shells for seabed and lakebed. Fills the hex.
        // density: how thick this tile's water-plant bed is (patchy across the map, see HexGrid.BuildUnderProps)
        public static Mesh CreateUnderDetail(System.Random rng, float size, UnderKind kind, PlantDefinition main, PlantDefinition second,
                                             IReadOnlyList<PlantDefinition> extras = null, float density = 1f, bool groundwater = false)
        {
            var b = new Builder();
            var taken = new List<Vector2>();
            float apothem = 0.8660254f * size;
            // Plants, algae and fungi (dense = true) come ~1.7× as many and a little closer
            // together, and reach slightly past the tile's edge so beds run on into the
            // neighbouring tiles instead of stopping at a bare seam.
            bool waterBed = kind is UnderKind.Seabed or UnderKind.DeepSeabed or UnderKind.Lakebed;
            List<Vector2> Spots(int min, int max, float gap, bool dense = false)
            {
                int count = rng.Next(min, max + 1);
                // Not Denser(): the old periods' density boost is for tiny early land plants; under water
                // the beds are already thick, and the boost made early seabeds needlessly heavy to draw.
                // Their microbes still get the old periods' bigger size (AgeSize), so they stay visible.
                if (dense) { count = Mathf.RoundToInt(count * DenseCount * (waterBed ? WaterBedDensity * AgeWaterDensity * density : 1f)); gap *= DenseGap; }
                // spacing in step with the count, so the bed stays even from edge to edge
                if (dense && waterBed) gap /= Mathf.Sqrt(WaterBedDensity * AgeWaterDensity * density);
                var spots = HexScatter(rng, count, apothem * (dense ? 1.06f : 0.95f), gap * size, taken);
                taken.AddRange(spots);
                return spots;
            }
            Vector3 At(Vector2 p) => new(p.x, 0f, p.y);
            void AddUnderSpecies(PlantDefinition first, PlantDefinition other)
            {
                // giant Prototaxites trunks stand alone, one to three to a tile, not in clumps
                bool Giant(PlantDefinition d) => d.form == "Prototaxites";
                // fungi in caves and soil: a few clumps scattered over the floor, not a carpet
                // (the deep seabed's bacterial mats stay thick)
                List<Vector2> Many(int min, int max) => waterBed ? Spots(min, max, 0.11f, true) : Spots(Mathf.Max(1, min / 3), Mathf.Max(2, max / 3), 0.2f);
                // late periods: one cave or soil clump in five left out (AgeThin); water beds are thinned by AgeWaterDensity
                bool Keep(PlantDefinition d) => waterBed || Giant(d) || rng.NextDouble() < AgeThin;
                if (first != null)  foreach (var p in Giant(first) ? Spots(1, 3, 0.3f) : Many(6, 11)) if (Keep(first)) AddUnderPlant(b, rng, At(p), size, first, 1f);
                if (other != null) foreach (var p in Giant(other) ? Spots(1, 2, 0.3f) : Many(2, 5)) if (Keep(other)) AddUnderPlant(b, rng, At(p), size, other, 0.85f);
            }
            maxBlobDetail = 0;
            fineDetail = true;
            waterPlantScale = waterBed ? AgeWaterSize : 1f;
            stromatoliteTint = kind == UnderKind.Seabed ? SeaVeil : kind == UnderKind.Lakebed ? (groundwater ? Groundwater : LakeVeil) : Color.white;
            fineBlobRadius = 0.012f * size;
            skipPainted = waterBed; // mats, crusts and turf are in the floor texture there (CoverOf)

            switch (kind)
            {
                case UnderKind.Cave:
                    // no stalagmites, columns or crystal spikes: rounded rocks and pools keep the floor open
                    foreach (var p in Spots(3, 6, 0.14f))  AddRock(b, rng, At(p), size * Range(rng, 0.025f, 0.05f), Color.Lerp(Dripstone, CaveRock, Range(rng, 0.3f, 1f)));
                    foreach (var p in Spots(1, 2, 0.2f))   AddPond(b, rng, At(p) + Vector3.up * 0.004f, size * Range(rng, 0.07f, 0.12f), CavePool);
                    AddUnderSpecies(main, second); // cave fungi, glowing mushrooms, moulds
                    break;
                case UnderKind.Rock:
                    foreach (var p in Spots(3, 6, 0.14f)) AddRock(b, rng, At(p), size * Range(rng, 0.03f, 0.06f), Color.Lerp(Soil, CaveRock, Range(rng, 0f, 1f)));
                    foreach (var p in Spots(2, 4, 0.15f)) AddRoots(b, rng, At(p), size);
                    foreach (var p in Spots(2, 4, 0.1f))  AddPond(b, rng, At(p) + Vector3.up * 0.003f, size * Range(rng, 0.02f, 0.035f), Burrow); // burrow mouths
                    AddUnderSpecies(main, second); // soil fungi: mushrooms, truffles, mycelium, slime moulds
                    break;
                case UnderKind.DeepSeabed:
                    foreach (var p in Spots(3, 7, 0.12f)) AddRock(b, rng, At(p), size * Range(rng, 0.015f, 0.03f), Nodule); // manganese nodules
                    foreach (var p in Spots(1, 3, 0.15f)) AddRock(b, rng, At(p), size * Range(rng, 0.03f, 0.05f), SeabedStone);
                    AddUnderSpecies(main, second); // bacterial mats
                    break;
                default: // Seabed, Lakebed
                {
                    // A few big specimens of the tallest species first, then the rest around them
                    // at varied sizes, so a water tile reads as a mixed bed rather than one carpet.
                    var all = new List<PlantDefinition>();
                    if (main != null) all.Add(main);
                    if (second != null) all.Add(second);
                    if (extras != null) all.AddRange(extras);
                    // Fungi already stand out more than the bed's other plants at their size
                    // (FungusScale): fewer of them keep a bed from looking crowded with them
                    (int min, int max) Thin(PlantDefinition d, int min, int max) =>
                        Fungal(d.form) ? (Mathf.Max(1, min / 2), Mathf.Max(1, max / 2)) : (min, max);
                    if (all.Count > 0)
                    {
                        var hero = all.OrderByDescending(UnderStature).First();
                        var (hMin, hMax) = Thin(hero, 1, 3);
                        foreach (var p in Spots(hMin, hMax, 0.22f, true)) AddUnderPlant(b, rng, At(p), size, hero, Range(rng, 1.7f, 2.4f));
                    }
                    if (main != null)
                    {
                        bool big = UnderStature(main) >= 3f;
                        var (mMin, mMax) = Thin(main, big ? 6 : 10, big ? 10 : 16);
                        foreach (var p in Spots(mMin, mMax, big ? 0.13f : 0.1f, true)) AddUnderPlant(b, rng, At(p), size, main, Range(rng, 0.8f, 1.5f));
                    }
                    if (second != null)
                    {
                        var (sMin, sMax) = Thin(second, 4, 7);
                        foreach (var p in Spots(sMin, sMax, 0.1f, true)) AddUnderPlant(b, rng, At(p), size, second, Range(rng, 0.8f, 1.35f));
                    }
                    if (extras != null)
                        foreach (var extra in extras)
                        {
                            var (eMin, eMax) = Thin(extra, 2, 4);
                            foreach (var p in Spots(eMin, eMax, 0.1f, true)) AddUnderPlant(b, rng, At(p), size, extra, Range(rng, 0.75f, 1.3f));
                        }
                    // a few low tufts of the smallest species between them (open seabed between plants is fine)
                    if (all.Count > 0)
                    {
                        var low = all.OrderBy(UnderStature).First();
                        var (lMin, lMax) = Thin(low, 4, 8);
                        foreach (var p in Spots(lMin, lMax, 0.08f, true)) AddUnderPlant(b, rng, At(p), size, low, Range(rng, 0.5f, 0.8f));
                    }
                    foreach (var p in Spots(1, 4, 0.1f)) AddRock(b, rng, At(p), size * Range(rng, 0.02f, 0.045f), SeabedStone);
                    if (kind == UnderKind.Seabed)
                        foreach (var p in Spots(1, 4, 0.06f)) AddBlob(b, rng, At(p) + Vector3.up * 0.004f, size * 0.012f, 0.45f, 0, Shade(rng, Shell));
                    break;
                }
            }
            maxBlobDetail = 1;
            fineDetail = false;
            waterPlantScale = 1f;
            stromatoliteTint = Color.white;
            skipPainted = false;
            return b.ToMesh($"Under_{kind}_{main?.id}_{second?.id}");
        }

        // A field of hydrothermal vents: chimneys glowing at the top, ringed by tube worms
        public static Mesh CreateVents(System.Random rng, float size)
        {
            var b = new Builder();
            float apothem = 0.8660254f * size;
            var chimneys = HexScatter(rng, rng.Next(3, 6), apothem * 0.6f, 0.18f * size, new List<Vector2>());
            foreach (var p in chimneys)
            {
                var root = new Vector3(p.x, 0f, p.y);
                float h  = size * Range(rng, 0.18f, 0.4f);
                var prev = root - Vector3.up * 0.01f;
                int segs = rng.Next(3, 5);
                for (int k = 1; k <= segs; k++)
                {
                    float t = k / (float)segs;
                    var next = root + new Vector3(Range(rng, -0.02f, 0.02f) * size, h * t, Range(rng, -0.02f, 0.02f) * size);
                    AddLimb(b, prev, next, Mathf.Lerp(0.05f, 0.025f, t - 1f / segs) * size, Mathf.Lerp(0.05f, 0.025f, t) * size, Shade(rng, Chimney, 0.06f));
                    prev = next;
                }
                AddBlob(b, rng, prev, 0.03f * size, 0.6f, 0, VentGlow); // the hot vent mouth
                for (int i = rng.Next(4, 8); i > 0; i--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.06f, 0.11f) * size;
                    var foot = root + new Vector3(Mathf.Sin(a) * d, 0f, Mathf.Cos(a) * d);
                    var tip  = foot + Vector3.up * Range(rng, 0.04f, 0.08f) * size;
                    AddLimb(b, foot, tip, 0.006f * size, 0.005f * size, TubeWorm);
                    AddBlob(b, rng, tip, 0.008f * size, 1f, 0, WormPlume);
                }
            }
            foreach (var p in HexScatter(rng, rng.Next(3, 6), apothem * 0.9f, 0.1f * size, chimneys))
                AddRock(b, rng, new Vector3(p.x, 0f, p.y), size * Range(rng, 0.02f, 0.04f), Nodule);
            return b.ToMesh("Vents");
        }

        // A hadal trench, one tile of it: trenches run through several tiles like rivers (HexGrid.Under,
        // HexCell.TrenchEdges), so the cut enters by the middle of each edge it crosses (`edges`, a bit
        // per edge, edge e facing 60e + 30 degrees from +Z) and curves through the tile; with one edge
        // it is the trench's end and fades into the plain inside the tile. The tile's ground stays
        // flat, so the depth is built up instead: a bank rises gently from the plain on either side
        // to a broken rim, and from the rim a steep inner wall drops to a black floor. The cross
        // section is the same wherever it crosses an edge, so the tiles meet without a seam. Broken
        // blocks sit along the rims, scree at the foot of the walls, and manganese nodules dot the
        // plain either side; nothing grows down there.
        static readonly Color TrenchWall = new(0.09f, 0.10f, 0.13f);
        static readonly Color TrenchPlain = new(0.22f, 0.24f, 0.27f); // the deep seabed tile's colour

        public static Mesh CreateTrench(System.Random rng, float size, int edges)
        {
            var b = new Builder();
            float a = 0.8660254f * size;
            float floorHalf = 0.075f * size;          // the black floor
            float rimHalf   = floorHalf + 0.035f * size; // the steep inner wall's top
            float footHalf  = rimHalf + 0.17f * size; // where the outer bank meets the plain
            float rimHeight = 0.062f * size;
            float lift = 0.002f * size; // above the tile's top, so nothing is buried in it
            Vector2 Out(int e) { float r = (60f * e + 30f) * Mathf.Deg2Rad; return new Vector2(Mathf.Sin(r), Mathf.Cos(r)); }

            var ends = new List<int>();
            for (int e = 0; e < 6; e++) if ((edges & 1 << e) != 0) ends.Add(e);
            // the centreline, a quadratic curve from p0 through (towards) c to p2, and which of its
            // ends lie on an edge (no fade there: the next tile goes on)
            Vector2 p0, c, p2; bool open0, open2;
            if (ends.Count >= 2)
            {
                p0 = Out(ends[0]) * a; p2 = Out(ends[1]) * a; c = Vector2.zero; open0 = open2 = true;
            }
            else if (ends.Count == 1)
            {
                var o = Out(ends[0]);
                var side = new Vector2(o.y, -o.x) * Range(rng, -0.15f, 0.15f) * a;
                p0 = o * a; c = -o * 0.1f * a + side * 0.5f; p2 = -o * 0.5f * a + side; open0 = true; open2 = false;
            }
            else // a lone tile (not made by the map, but the encyclopedia may ask)
            {
                float r = Range(rng, 0f, Mathf.PI);
                var o = new Vector2(Mathf.Sin(r), Mathf.Cos(r));
                p0 = o * 0.8f * a; p2 = -o * 0.8f * a; c = new Vector2(o.y, -o.x) * 0.1f * a; open0 = open2 = false;
            }

            const int steps = 24;
            var centre = new Vector2[steps + 1]; var across = new Vector2[steps + 1];
            var fade = new float[steps + 1]; var rimL = new float[steps + 1]; var rimR = new float[steps + 1];
            for (int k = 0; k <= steps; k++)
            {
                float u = k / (float)steps;
                centre[k] = (1f - u) * (1f - u) * p0 + 2f * u * (1f - u) * c + u * u * p2;
                var t = (2f * (1f - u) * (c - p0) + 2f * u * (p2 - c)).normalized;
                across[k] = new Vector2(t.y, -t.x);
                float f0 = open0 ? 1f : Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(u / 0.4f));
                float f2 = open2 ? 1f : Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((1f - u) / 0.4f));
                fade[k] = Mathf.Min(f0, f2);
                // rims vary inside the tile, the same height where they cross an edge
                float vary = Mathf.Sin(Mathf.PI * u);
                rimL[k] = rimHeight * (1f + vary * Range(rng, -0.2f, 0.15f));
                rimR[k] = rimHeight * (1f + vary * Range(rng, -0.2f, 0.15f));
            }
            Vector3 P(int k, float off, float h) // off: out from the centreline (+ left, - right)
            {
                var q = centre[k] + across[k] * (off * Mathf.Lerp(0.55f, 1f, fade[k]));
                return new Vector3(q.x, lift + h, q.y);
            }
            void Quad(Vector3 q0, Vector3 q1, Vector3 q2, Vector3 q3, Color col)
            {
                var below = (q0 + q1 + q2 + q3) * 0.25f - Vector3.up; // every face here looks up
                b.AddTri(q0, q1, q2, col, below);
                b.AddTri(q0, q2, q3, col, below);
            }
            Color Shade(Color deep, int k) => Color.Lerp(TrenchPlain, deep, fade[k]);
            var wallTint = new float[steps + 1];
            for (int k = 0; k <= steps; k++) wallTint[k] = Range(rng, 0.95f, 1.15f);
            for (int k = 0; k < steps; k++)
            {
                int n = k + 1;
                foreach (int side in new[] { 1, -1 })
                {
                    float hk = (side > 0 ? rimL[k] : rimR[k]) * fade[k], hn = (side > 0 ? rimL[n] : rimR[n]) * fade[n];
                    float wallMid = floorHalf + 0.35f * (rimHalf - floorHalf), bankMid = rimHalf + 0.3f * (footHalf - rimHalf);
                    // floor: from the centreline to the foot of the inner wall, level with the plain
                    Quad(P(k, 0f, 0f), P(n, 0f, 0f), P(n, side * floorHalf, 0f), P(k, side * floorHalf, 0f), Shade(CaveDeep, k));
                    // inner wall: steep, darkening toward its foot (two bands)
                    Quad(P(k, side * floorHalf, 0f), P(n, side * floorHalf, 0f), P(n, side * wallMid, hn * 0.45f), P(k, side * wallMid, hk * 0.45f),
                         Shade(Color.Lerp(CaveDeep, TrenchWall, 0.45f), k));
                    Quad(P(k, side * wallMid, hk * 0.45f), P(n, side * wallMid, hn * 0.45f), P(n, side * rimHalf, hn), P(k, side * rimHalf, hk),
                         Shade(TrenchWall * wallTint[k], k));
                    // outer bank: a long gentle slope back down to the plain
                    Quad(P(k, side * rimHalf, hk), P(n, side * rimHalf, hn), P(n, side * bankMid, hn * 0.7f), P(k, side * bankMid, hk * 0.7f),
                         Shade(Color.Lerp(TrenchWall, CaveRock, 0.35f), k));
                    Quad(P(k, side * bankMid, hk * 0.7f), P(n, side * bankMid, hn * 0.7f), P(n, side * footHalf, 0f), P(k, side * footHalf, 0f),
                         Shade(Color.Lerp(TrenchPlain, CaveRock, 0.15f), k));
                }
            }

            // broken blocks along the rims, of every size, not a row of beads (none right on an edge,
            // where half of one would stick into the next tile's)
            for (int k = 2; k <= steps - 2; k++)
            {
                if (fade[k] < 0.3f) continue;
                foreach (int side in new[] { 1, -1 })
                {
                    if (rng.NextDouble() < 0.45) continue;
                    float h = (side > 0 ? rimL[k] : rimR[k]) * fade[k];
                    var at = P(k, side * (rimHalf + Range(rng, -0.01f, 0.05f) * size), h * Range(rng, 0.6f, 0.95f));
                    var stone = Color.Lerp(TrenchWall, CaveRock, Range(rng, 0.15f, 0.45f)) * Range(rng, 0.85f, 1.05f);
                    AddBlob(b, rng, at, size * Range(rng, 0.018f, 0.045f), Range(rng, 0.45f, 0.8f), 1, stone, angular: true);
                }
                if (rng.NextDouble() < 0.3) // scree fallen to the foot of a wall
                {
                    int side = rng.NextDouble() < 0.5 ? 1 : -1;
                    AddRock(b, rng, P(k, side * floorHalf * Range(rng, 0.5f, 0.95f), 0f), size * Range(rng, 0.008f, 0.016f), TrenchWall * 1.2f);
                }
            }
            // manganese nodules on the plain beyond the banks
            var taken = new List<Vector2>();
            for (int k = 0; k <= steps; k += 2)
                foreach (float off in new[] { 0f, 0.35f, 0.7f, 1f, -0.35f, -0.7f, -1f })
                    taken.Add(centre[k] + across[k] * (off * footHalf * Mathf.Lerp(0.55f, 1f, fade[k])));
            foreach (var q in HexScatter(rng, rng.Next(5, 9), a * 0.9f, 0.1f * size, taken))
                AddRock(b, rng, new Vector3(q.x, 0f, q.y), size * Range(rng, 0.018f, 0.032f), Nodule);
            return b.ToMesh("Trench");
        }

        // Rough height class of a water plant's form, for picking the big specimens of a tile
        static float UnderStature(PlantDefinition p) => p.Span * p.form switch
        {
            "Kelp" => 5f, "Ribbon" => 4f, "Lotus" => 3f, "Whorl" => 2.6f, "Feather" => 2.2f, "Rosette" => 2.2f,
            "Fingers" => 1.8f, "Tubes" => 1.8f, "Tuft" => 1.8f, "Grape" => 1.6f, "SeaLettuce" => 1.6f, "Fan" => 1.5f, "Wineglass" => 1.4f,
            "Seagrass" => 1.8f, "Charophyte" => 1.6f, _ => 1f,
        };

        // Under-layer plants and fungi: how much more of them a tile holds and how much closer they
        // stand (their size is their own now, real height based, no extra blanket magnification)
        const float DenseCount = 1.7f, DenseGap = 0.8f;

        // How much a water plant's form sways with the swell (0 = stays still)
        static float UnderSway(string form) => form switch
        {
            "Kelp" => 1f, "Ribbon" => 1f, "Seagrass" => 0.8f, "Feather" => 0.6f,
            "Streamer" => 1f, "Pondweed" => 0.6f, "Submerged" => 0.5f, "StemPlant" => 0.3f,
            _ => 0f,
        };

        static float PlantHeight(Builder b, int from, Vector3 root)
        {
            float top = 0f;
            for (int i = from; i < b.VertexCount; i++) top = Mathf.Max(top, b.Vertex(i).y - root.y);
            return top;
        }
        // Seabed, deep seabed and lakebed plant beds get this share of the count (caves and soil
        // keep theirs), times the period's AgeWaterDensity (up to 2.3× from the Paleogene on).
        const float WaterBedDensity = 0.75f;
        // Seabed and lakebed plants' era zoom (AgeWaterSize), same as land; caves' and soil's fungi
        // keep their own (age, below). Set by CreateUnderDetail.
        static float waterPlantScale = 1f;

        // The light veil of water over the seabed and lakebed in the under view (HexGrid.UnderTint);
        // the 3D stromatolites take it too, so they match the stromatolite floor they stand on
        public static readonly Color SeaVeil  = new(0.8f, 0.94f, 1.14f);
        public static readonly Color LakeVeil = new(0.88f, 0.98f, 1.06f);
        public static readonly Color Groundwater = new(0.42f, 0.76f, 0.98f); // lake-blue groundwater lakes under the land (HexGrid.Plateau)
        static Color stromatoliteTint = Color.white;

        // A sea cave below a shallow sea or lake: a dark hollow under an overhanging roof of rock, its
        // walls heaped round three sides, a natural arch spanning the mouth on the open side and a few
        // fallen blocks in the entrance. Seen from above it reads as a cave, not a rock floor.
        static readonly Color CaveDark  = new(0.05f, 0.06f, 0.08f);
        static readonly Color CaveDeep  = new(0.015f, 0.02f, 0.03f);

        public static Mesh CreateSeaCave(System.Random rng, float size)
        {
            var b = new Builder();
            float a = 0.8660254f * size;
            float mouth = Range(rng, 0f, Mathf.PI * 2f);
            Vector3 Dir(float ang) => new(Mathf.Sin(ang), 0f, Mathf.Cos(ang));
            var back = -Dir(mouth) * 0.08f * a;
            Color Stone() => Color.Lerp(CaveRock, Dripstone, Range(rng, 0f, 0.35f)) * Range(rng, 0.85f, 1.05f);

            // the hollow: dark, darkest deep inside under the roof
            AddGroundPatch(b, rng, back + Vector3.up * 0.003f * size, 0.5f * a, CaveDark, 20, 0.1f);
            AddGroundPatch(b, rng, back * 2.5f + Vector3.up * 0.004f * size, 0.3f * a, CaveDeep, 16, 0.12f);

            // walls round the back three quarters, rising and leaning in over the hollow as a roof lip
            const int steps = 16;
            for (int i = 0; i <= steps; i++)
            {
                float ang = mouth + Mathf.Deg2Rad * Mathf.Lerp(55f, 305f, i / (float)steps) + Range(rng, -0.08f, 0.08f);
                var d = Dir(ang);
                float r0 = Range(rng, 0.55f, 0.62f) * a;
                AddBlob(b, rng, d * r0 + Vector3.up * 0.02f * size, size * Range(rng, 0.09f, 0.13f), 0.75f, 1, Stone());
                AddBlob(b, rng, d * (r0 - 0.1f * a) + Vector3.up * 0.09f * size, size * Range(rng, 0.07f, 0.1f), 0.7f, 1, Stone());
                if (i % 2 == 0)
                    AddBlob(b, rng, d * (r0 - 0.2f * a) + Vector3.up * 0.15f * size, size * Range(rng, 0.06f, 0.085f), 0.5f, 1, Stone() * 0.95f);
            }

            // a natural arch over the mouth, from one end of the walls to the other
            var left  = Dir(mouth + 55f * Mathf.Deg2Rad) * 0.56f * a;
            var right = Dir(mouth - 55f * Mathf.Deg2Rad) * 0.56f * a;
            float rise = 0.2f * size;
            const int seg = 8;
            var prev = left;
            for (int k = 1; k <= seg; k++)
            {
                float t = k / (float)seg;
                var next = Vector3.Lerp(left, right, t) + Dir(mouth) * 0.06f * a * Mathf.Sin(Mathf.PI * t) + Vector3.up * rise * Mathf.Sin(Mathf.PI * t);
                AddLimb(b, prev, next, 0.055f * size, 0.055f * size, Stone());
                prev = next;
            }

            // fallen blocks in the entrance
            for (int k = rng.Next(2, 5); k > 0; k--)
            {
                var at = Dir(mouth + Range(rng, -0.6f, 0.6f)) * Range(rng, 0.25f, 0.5f) * a;
                AddRock(b, rng, at, size * Range(rng, 0.025f, 0.045f), Stone());
            }
            return b.ToMesh("SeaCave");
        }

        // Simple, flat water plants (microbial and bacterial mats, coralline crusts, low algal turf) are
        // painted into the floor texture of seabed, deep seabed and lakebed tiles instead of being built
        // as props: they would only be a thin carpet of geometry. Set by CreateUnderDetail.
        static bool skipPainted;
        // (coralline crusts are no longer painted, HexGrid.Under.FloorCover: they stand as props again)
        static bool Painted(string form) => form is "Mat" or "Algae";

        // Fungi, lichens and slime moulds of caves and soil are drawn this much bigger (Prototaxites
        // has its own size)
        const float FungusScale = 2f;
        // Bacterial life: mats, stromatolites, calcimicrobes
        static bool Microbial(PlantDefinition p) => p.form is "Mat" or "Stromatolite" or "Thrombolite"
            || p.group is "Cyanobacteria" or "Cyanobacterium" or "Calcimicrobe" or "Sulphur bacteria" or "Microbial mat" or "Microbialite";

        static bool Fungal(string form) => form is "Mushroom" or "Toadstool" or "GlowCap" or "Inkcap" or "Funnel" or "Bracket"
            or "Puffball" or "Earthstar" or "Lattice" or "CoralFungus" or "Cup" or "Morel" or "Mycelium" or "SlimeMold"
            or "Stalks" or "Lichen" or "Truffle" or "Stinkhorn";

        // The floor texture a water tile gets for its plants ("BacterialMat", "MicrobialMat",
        // "Coralline", "AlgalTurf", "Stromatolite"; null = the plain floor): from its main species if that is a painted
        // form, else its second. HexGrid.Under loads Materials/Under/Under{kind}{cover}.
        // meadow: the tile lies in a meadow region (HexGrid.Under.IsMeadow) — if nothing above
        // applies, its water plants are painted into the floor as a meadow ("SeagrassMeadow",
        // "KelpBed", "SeaweedMeadow"; lakebed "WaterweedMeadow") and only a few stand as 3D plants.
        public static string CoverOf(UnderKind kind, PlantDefinition main, PlantDefinition second, bool meadow = false)
        {
            // stromatolites make the whole floor, so they win over a mat or turf
            if (kind is UnderKind.Seabed or UnderKind.Lakebed && (UnderView.IsFloor(main) || UnderView.IsFloor(second))) return "Stromatolite";
            foreach (var p in new[] { main, second })
            {
                if (p == null || !Painted(p.form)) continue;
                string cover = (p.form, kind) switch
                {
                    ("Mat", UnderKind.DeepSeabed)                 => "BacterialMat",
                    ("Mat", UnderKind.Seabed or UnderKind.Lakebed) => "MicrobialMat",
                    ("Coralline", UnderKind.Seabed)               => "Coralline",
                    ("Algae", UnderKind.Seabed or UnderKind.Lakebed) => "AlgalTurf",
                    _ => null,
                };
                if (cover != null) return cover;
            }
            if (!meadow || main == null) return null;
            if (kind == UnderKind.Lakebed) return "WaterweedMeadow";
            if (kind != UnderKind.Seabed) return null;
            return main.form switch
            {
                "Seagrass" => "SeagrassMeadow",
                "Kelp"     => "KelpBed",
                _          => "SeaweedMeadow",
            };
        }

        public static bool IsMeadowCover(string cover) => cover is "SeagrassMeadow" or "KelpBed" or "SeaweedMeadow" or "WaterweedMeadow";

        static void AddUnderPlant(Builder b, System.Random rng, Vector3 root, float size, PlantDefinition plant, float scale)
        {
            if (skipPainted && Painted(plant.form)) return; // painted into the floor instead
            // stromatolites are mostly painted into the floor (CoverOf): only one in five stands as a 3D dome
            if (plant.form == "Stromatolite" && rng.NextDouble() < 0.8) return;
            // Water beds' plants all get the era zoom already, through waterPlantScale (AgeWaterSize);
            // this is only for cave and soil fungi/microbes, which don't (skipPainted stands in for
            // "is a water bed" here, AddUnderPlant has no waterBed of its own to read)
            float age = !skipPainted && (Microbial(plant) || Fungal(plant.form)) ? Mathf.Lerp(1f, AgeSize, 0.6f) : 1f;
            float m = scale * waterPlantScale * age * Range(rng, 0.8f, 1.15f);
            if (Fungal(plant.form)) m *= FungusScale; // mushrooms, brackets, moulds... were too small to see
            leafTint = plant.Tint;
            int from = b.VertexCount;
            if (!AddUnderSpeciesShape(b, rng, root, size, plant, m)) switch (plant.form) // species with their own shape first (PlantShapesUnder.cs)
            {
                case "Seagrass":     AddSeagrass(b, rng, root, size * 0.09f * m, plant.id); break;
                case "Kelp":         AddKelp(b, rng, root, size * 0.35f * m, plant.id); break;
                case "Coralline":    AddCoralline(b, rng, root, Mathf.Min(size * 0.04f * m, CorallineMaxR * size), plant); break;
                case "Charophyte":   AddCharophyte(b, rng, root, size * 0.08f * m); break;
                case "Stromatolite": AddStromatolites(b, rng, root, size * 0.04f * m, stromatoliteTint); break;
                default:
                    AddUnderFlora(b, rng, root, size, plant, m); // fungi, algae and more water plants: UnderFlora.cs, UnderFloraForms.cs
                    break;
            }
            ApplyAccent(b, from, plant); // the species' own look (PlantLooks.cs)
            ApplyShape(b, rng, from, root, plant);
            b.ScaleFrom(from, root, MeasuredSpanScale(b, from, root, plant));
            // only tall, slender plants sway in the water (MapFeature.shader ApplySway); short ones stay still
            float sway = UnderSway(plant.form);
            if (sway > 0f && PlantHeight(b, from, root) >= 0.08f * size) MakeFlexible(b, from, root, sway, size);
            leafTint = Color.white;
        }

        // Seagrass and the meadow-forming water plants (blades: UnderFloraForms.cs): shoots of long,
        // curved strap leaves of uneven length from a creeping rhizome, all bending a little one way;
        // paddle weed's pairs of oval leaves on stalks; Thalassodendron's upright stems crowned with
        // fans of leaves; quillwort's tuft of stiff quills
        static void AddSeagrass(Builder b, System.Random rng, Vector3 root, float h, string id)
        {
            var color = Shade(rng, L(Seagrass));
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var run = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            var flow = Quaternion.AngleAxis(Range(rng, -60f, 60f), Vector3.up) * Vector3.Cross(Vector3.up, run); // the way the leaves bend
            switch (id)
            {
                case "isoetes": // quillwort: a tuft of stiff, rounded quills, curving out a little
                    for (int i = rng.Next(14, 20); i > 0; i--)
                    {
                        float q = Range(rng, 0f, Mathf.PI * 2f);
                        var outward = new Vector3(Mathf.Cos(q), 0f, Mathf.Sin(q));
                        var spine = Spine(rng, root, Vector3.up + outward * Range(rng, 0.1f, 0.6f), h * Range(rng, 0.5f, 0.8f), 4, outward * 0.6f, 0.15f);
                        AddBlade(b, spine, Halves(spine, Vector3.Cross(Vector3.up, outward), 0f, t => 0.025f * h * (1f - 0.8f * t)),
                                 color * 0.8f, color * 1.1f, BladeUnder, 3, 0f, 1f, 0.9f);
                    }
                    return;
                case "halophila": // paddle weed: pairs of small oval leaves on stalks along the runner
                {
                    var runner = Spine(rng, root - run * 0.5f * h, run, h, 6, flow * Range(rng, -0.8f, 0.8f), 0.2f);
                    for (int k = 0; k < runner.Length; k++) runner[k].y = root.y + 0.01f * h;
                    AddBlade(b, runner, Halves(runner, flow, 0f, t => 0.012f * h), color * 0.7f, color * 0.8f, BladeUnder, 2);
                    for (int k = 1; k < runner.Length; k++)
                        for (int sgn = -1; sgn <= 1; sgn += 2)
                        {
                            var d = (Vector3.up * 1.2f + Vector3.Cross(Vector3.up, run) * sgn + Random3(rng) * 0.3f).normalized;
                            var spine = Spine(rng, runner[k], d, h * Range(rng, 0.3f, 0.4f), 5, -Vector3.up * 0.5f, 0.1f);
                            AddBlade(b, spine, Halves(spine, Vector3.Cross(Vector3.up, d), 0f,
                                                      t => t < 0.4f ? 0.008f * h : 0.075f * h * Mathf.Sin(Mathf.PI * (t - 0.4f) / 0.6f) + 0.004f * h),
                                     color * 0.85f, color * 1.1f, BladeUnder, 3, 0f, 1f, 0.15f);
                        }
                    return;
                }
                case "thalassodendron": // upright, woody stems, each ending in a fan of curved leaves
                    for (int i = rng.Next(3, 6); i > 0; i--)
                    {
                        var foot = root + Jitter(rng, 0.4f * h);
                        var stem = Spine(rng, foot, Vector3.up + Random3(rng) * 0.2f, h * Range(rng, 0.5f, 0.8f), 4, Random3(rng) * 0.3f, 0.2f);
                        AddStem(b, stem, 0.018f * h, 0.014f * h, L(KelpBrown) * 0.7f, L(KelpBrown) * 0.8f);
                        var top = stem[stem.Length - 1];
                        for (int k = rng.Next(5, 8); k > 0; k--)
                        {
                            var d = (Vector3.up + flow * Range(rng, -0.2f, 1f) + Random3(rng) * 0.4f).normalized;
                            var spine = Spine(rng, top, d, h * Range(rng, 0.35f, 0.6f), 6, flow * 1.2f - Vector3.up * 0.5f, 0.2f);
                            AddBlade(b, spine, Halves(spine, Vector3.Cross(Vector3.up, d), Range(rng, -0.6f, 0.6f),
                                                      t => 0.035f * h * Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(t, 6f)))),
                                     color * 0.85f, color * 1.1f, BladeUnder, 3, 0.1f, 2f, 0.2f);
                        }
                    }
                    return;
            }
            // strap-leaved: shoots of two to four leaves along the rhizome, each leaf long, curved and
            // of its own length, the tip rounded (eelgrass, Posidonia, turtle grass, tape grass...)
            float reach = id is "vallisneria" or "enhalus" or "posidonia" ? 1.35f : 1f;
            float wide = id is "thalassia" or "enhalus" ? 1.4f : id is "zostera" or "phyllospadix" ? 0.75f : 1f;
            for (int i = rng.Next(5, 8); i > 0; i--)
            {
                var foot = root + run * Range(rng, -0.55f, 0.55f) * h + flow * Range(rng, -0.25f, 0.25f) * h;
                for (int k = rng.Next(2, 5); k > 0; k--)
                {
                    var d = (Vector3.up + flow * Range(rng, -0.1f, 0.35f) + Random3(rng) * 0.18f).normalized;
                    float len = h * Range(rng, 0.55f, 1.35f) * reach, w = 0.032f * h * wide * Range(rng, 0.85f, 1.15f);
                    var spine = Spine(rng, foot, d, len, 6, flow * Range(rng, 0.3f, 1.6f) + Random3(rng) * 0.3f, 0.15f);
                    AddBlade(b, spine, Halves(spine, Quaternion.AngleAxis(Range(rng, -30f, 30f), Vector3.up) * Vector3.Cross(Vector3.up, flow),
                                              Range(rng, -0.9f, 0.9f), t => w * Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(t, 8f)))),
                             color * Range(rng, 0.7f, 0.8f), color * Range(rng, 1f, 1.15f), BladeUnder, 2);
                }
            }
        }

        // Kelps (blades and weeds: UnderFloraForms.cs):
        //   giant kelp   stipes rising to the surface and leaning over with the current, set all the
        //                way with wavy blades, each on a small gas bulb
        //   laminaria    oarweed: a stiff stipe ending in one broad blade split into many straps
        //   nereocystis  bull kelp: a long whip of a stipe ending in a single round float, from which
        //                long ribbon blades stream away
        //   sargassum    a bushy, branched weed with small toothed leaflets and berry-like floats
        static void AddKelp(Builder b, System.Random rng, Vector3 root, float h, string id)
        {
            var color = Shade(rng, L(KelpBrown));
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var flow = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)); // the way the current bends it
            switch (id)
            {
                case "sargassum":    AddWeed(b, rng, root, h * 0.9f, color, Sargassum); return;
                case "buthotrephis": AddWeed(b, rng, root, h * 0.8f, color, KelpWeed); return;
            }
            AddHoldfast(b, rng, root, 0.07f * h, color * 0.6f);
            if (id == "nereocystis")
            {
                for (int i = rng.Next(1, 3); i > 0; i--)
                {
                    var stipe = Spine(rng, root, Vector3.up + flow * Range(rng, 0.1f, 0.3f), h * Range(rng, 0.75f, 1f), 10, flow * Range(rng, 0.3f, 0.8f), 0.3f);
                    AddStem(b, stipe, 0.007f * h, 0.016f * h, color * 0.75f, color * 0.95f); // thickening up to the float
                    var top = stipe[stipe.Length - 1];
                    Bead(b, top, Vector3.one * 0.055f * h, color * 1.12f, Vector3.up, 1); // the float
                    for (int k = rng.Next(8, 13); k > 0; k--)
                    {
                        var d = (flow + Random3(rng) * 0.6f + Vector3.up * 0.2f).normalized;
                        // half the old blade, not cut down to a strictly real-world share of h
                        float w = h * Range(rng, 0.013f, 0.018f);
                        var spine = Spine(rng, top, d, h * Range(rng, 0.15f, 0.25f), 8, flow * 0.8f - Vector3.up * 0.6f, 0.5f);
                        AddBlade(b, spine, Halves(spine, Vector3.Cross(Vector3.up, d), Range(rng, -1.5f, 1.5f),
                                                  t => w * Mathf.Lerp(0.4f, 1f, Mathf.Min(1f, t * 4f)) * (1f - 0.8f * t * t)),
                                 color * 0.95f, color * 1.1f, BladeUnder, 3, 0.4f, 3f, 0.1f, Range(rng, 0f, 6.3f));
                    }
                }
                return;
            }
            if (id == "giant_kelp")
            {
                for (int i = rng.Next(2, 4); i > 0; i--)
                {
                    var stipe = Spine(rng, root + Jitter(rng, 0.08f * h), Vector3.up + Random3(rng) * 0.15f, h * Range(rng, 0.85f, 1.05f), 10,
                                      flow * Range(rng, 0.8f, 1.6f), 0.3f);
                    AddStem(b, stipe, 0.008f * h, 0.006f * h, color * 0.75f, color * 0.9f);
                    float side = 1f;
                    for (int k = 1; k < stipe.Length; k++, side = -side)
                    {
                        var tan = (stipe[k] - stipe[k - 1]).normalized;
                        var across = Vector3.Cross(tan, flow);
                        across = across.sqrMagnitude > 1e-6f ? across.normalized : Vector3.Cross(tan, Vector3.right).normalized;
                        var bulb = stipe[k] + across * side * 0.015f * h;
                        Bead(b, bulb, new Vector3(0.012f, 0.02f, 0.012f) * h, color * 1.15f, across * side + tan); // the gas bulb at the blade's foot
                        var d = (across * side + tan * 0.9f + flow * 0.3f).normalized;
                        // half the old blade, not cut down to a strictly real-world share of h
                        float w = h * Range(rng, 0.016f, 0.0225f) * Mathf.Lerp(1f, 0.7f, k / (float)stipe.Length);
                        var spine = Spine(rng, bulb, d, h * Range(rng, 0.11f, 0.15f), 6, flow * 0.6f - Vector3.up * 0.4f, 0.4f);
                        AddBlade(b, spine, Halves(spine, Vector3.Cross(d, Vector3.Cross(tan, d)), Range(rng, -0.8f, 0.8f),
                                                  t => w * Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Max(0.04f, t), 0.6f))),
                                 color * 0.9f, color * 1.1f, BladeUnder, 3, 0.45f, 2.5f, 0.15f, Range(rng, 0f, 6.3f));
                    }
                }
                return;
            }
            // oarweed (and other kelps): a stiff stipe, then a broad blade split into straps
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                var foot = root + Jitter(rng, 0.12f * h);
                var stipe = Spine(rng, foot, Vector3.up + Random3(rng) * 0.25f, h * Range(rng, 0.3f, 0.45f), 4, flow * 0.3f, 0.2f);
                AddStem(b, stipe, 0.016f * h, 0.012f * h, color * 0.7f, color * 0.85f);
                var top = stipe[stipe.Length - 1];
                var tan = (top - stipe[stipe.Length - 2]).normalized;
                var across = Vector3.Cross(tan, flow).normalized;
                int n = rng.Next(5, 9);
                for (int k = 0; k < n; k++) // the straps fanning out from the top of the stipe
                {
                    float f = (k + 0.5f) / n - 0.5f;
                    var d = (tan + across * f * 1.4f + flow * Range(rng, 0.1f, 0.4f)).normalized;
                    float w = h * Range(rng, 0.03f, 0.045f) * (1.1f - Mathf.Abs(f));
                    var spine = Spine(rng, top + across * f * 0.04f * h, d, h * Range(rng, 0.4f, 0.6f) * (1f - 0.4f * Mathf.Abs(f)), 8,
                                      flow * Range(rng, 0.6f, 1.2f) - Vector3.up * 0.5f + Random3(rng) * 0.3f, 0.3f);
                    AddBlade(b, spine, Halves(spine, across, Range(rng, -0.6f, 0.6f), t => w * Mathf.Lerp(0.7f, 1f, Mathf.Min(1f, t * 5f)) * Mathf.Pow(1f - t, 0.6f)),
                             color * 0.85f, color * 1.1f, BladeUnder, 3, 0.2f, 2f, 0.05f, Range(rng, 0f, 6.3f));
                }
            }
        }

        // Coralline red algae and their stony kin (Solenopora, calcimicrobes): a low crust spread over
        // the bottom, knobbly with clustered nodules, its rose-red stone banded darker by its growth
        // layers. Kept to the size of a stone on the bed: as smooth, pale half-balls, bigger than the
        // plants around them, they read as white boulders. The coralline red algae add jointed,
        // branching pink tufts (coralline algae also knobbly rhodolith balls), the calcimicrobes tiny
        // limy bushes; Receptaculites is a saucer patterned like a sunflower's head.
        const float CorallineMaxR = 0.11f; // of the cell
        static void AddCoralline(Builder b, System.Random rng, Vector3 root, float r, PlantDefinition plant)
        {
            var color = Shade(rng, L(CorallinePink));
            if (plant.id == "receptaculites")
            {
                var col = Color.Lerp(color, Lime, 0.3f);
                AddCoin(b, root + Vector3.up * 0.12f * r - Vector3.forward * 1.3f * r * 0.85f, Vector3.forward, Vector3.right, 1.3f * r, col, col * 0.8f, kidney: false);
                for (int k = 0; k < 34; k++) // the spiral rows of plates
                {
                    float q = k * 2.39996f, d = Mathf.Sqrt((k + 0.5f) / 34f) * 1.15f * r;
                    Bead(b, root + new Vector3(Mathf.Cos(q) * d, 0.3f * r, Mathf.Sin(q) * d), new Vector3(0.11f, 0.05f, 0.11f) * r, Shade(rng, col * 1.05f, 0.06f), Vector3.up);
                }
                return;
            }
            // the crust: a few flat, overlapping sheets
            var stone = color * 0.82f;
            int from = b.VertexCount;
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var at = root + new Vector3(Range(rng, -0.5f, 0.5f), -0.15f, Range(rng, -0.5f, 0.5f)) * r;
                AddBlob(b, rng, at, r * Range(rng, 0.8f, 1.15f), 0.2f, 1, stone * 0.85f);
            }
            // the nodules: knobs of all sizes clustered towards the middle, the small ones on the big
            int knobs = rng.Next(6, 11);
            for (int i = 0; i < knobs; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.85f * r;
                float kr = r * (i < 2 ? Range(rng, 0.38f, 0.5f) : Range(rng, 0.14f, 0.3f));
                var at = root + new Vector3(Mathf.Cos(a) * d, 0.08f * r + kr * 0.45f * (i < 2 ? 1f : 1.6f), Mathf.Sin(a) * d);
                AddBlob(b, rng, at, kr, Range(rng, 0.7f, 0.95f), 1, stone * Range(rng, 0.92f, 1.08f));
            }
            // growth layers: darker bands round the knobs, like a tree's rings
            float phase = Range(rng, 0f, 6.3f);
            for (int i = from; i < b.VertexCount; i++)
            {
                float y = (b.Vertex(i).y - root.y) / r;
                float band = Mathf.SmoothStep(0f, 1f, Mathf.Sin(y * 16f + phase) * 2f + 0.5f);
                b.SetVertexColor(i, b.VertexColor(i) * Mathf.Lerp(0.8f, 1f, band));
            }
            if (plant.group == "Red alga")
            {
                for (int i = rng.Next(1, 3); i > 0; i--) // jointed, branching tufts
                    AddCoinChains(b, rng, root + Jitter(rng, 1.1f * r), 2.2f * r, color * 1.05f);
                if (plant.id == "coralline_algae")
                    for (int i = rng.Next(1, 3); i > 0; i--) // rhodoliths: free, knobbly balls
                    {
                        var at = root + Jitter(rng, 1.3f * r) + Vector3.up * 0.25f * r;
                        Bead(b, at, Vector3.one * 0.28f * r, color, Vector3.up, 1);
                        for (int k = 0; k < 8; k++)
                            Bead(b, at + Random3(rng).normalized * 0.26f * r, Vector3.one * 0.08f * r, color * 1.05f, Random3(rng));
                    }
            }
            else if (plant.group is "Calcimicrobe" or "Cyanobacteria" or "Cyanobacterium")
                for (int i = rng.Next(2, 4); i > 0; i--) // tiny bushes of calcified threads
                    AddWeed(b, rng, root + Jitter(rng, 1.1f * r), 1.6f * r, Color.Lerp(color, Lime, 0.4f), Bushy);
        }

        // Stonewort: jointed stems with whorls of jointed branchlets curving in at each node, shorter
        // toward the tip, now and then an orange oogonium at a node (blades: UnderFloraForms.cs)
        static void AddCharophyte(Builder b, System.Random rng, Vector3 root, float h)
        {
            var color = Shade(rng, L(Charophyte));
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var foot = root + new Vector3(Range(rng, -0.4f, 0.4f), 0f, Range(rng, -0.4f, 0.4f)) * h;
                int nodes = rng.Next(4, 6);
                var stem = Spine(rng, foot, Vector3.up + Random3(rng) * 0.2f, h * Range(rng, 0.85f, 1.15f), nodes, Random3(rng) * 0.5f, 0.3f);
                AddStem(b, stem, 0.018f * h, 0.014f * h, color * 0.8f, color * 0.95f);
                for (int k = 1; k < stem.Length; k++)
                {
                    var tan = (stem[k] - stem[k - 1]).normalized;
                    var u = Vector3.Cross(tan, Vector3.right).normalized;
                    Bead(b, stem[k], Vector3.one * 0.024f * h, color * 0.9f, tan); // the node
                    float t = k / (float)nodes, len = h * Range(rng, 0.34f, 0.42f) * (1f - 0.5f * t);
                    for (int w = 0, n = rng.Next(6, 9); w < n; w++)
                    {
                        var radial = Quaternion.AngleAxis(w * 360f / n + k * 20f + Range(rng, -10f, 10f), tan) * u;
                        var d = (radial + tan * Range(rng, 0.3f, 0.6f)).normalized;
                        var joint = stem[k] + d * len * 0.5f;
                        var d2 = (d + tan * 0.9f).normalized; // bent in at the joint
                        var leg1 = new[] { stem[k], joint };
                        var leg2 = new[] { joint, joint + d2 * len * 0.5f };
                        AddBlade(b, leg1, Halves(leg1, Vector3.Cross(tan, radial), 1.2f, x => 0.011f * h), color * 0.9f, color, BladeUnder, 2);
                        AddBlade(b, leg2, Halves(leg2, Vector3.Cross(tan, radial), 1.2f, x => 0.011f * h * (1f - 0.6f * x)), color, color * 1.1f, BladeUnder, 2);
                    }
                    if (k < stem.Length - 1 && rng.NextDouble() < 0.3) // an oogonium
                        Bead(b, stem[k] + u * 0.03f * h, new Vector3(0.016f, 0.024f, 0.016f) * h, new Color(0.85f, 0.45f, 0.15f), tan);
                }
            }
        }

        // Dripstone rising from the cave floor
        static void AddStalagmite(Builder b, System.Random rng, Vector3 root, float h)
        {
            var c = Color.Lerp(Dripstone, CaveRock, Range(rng, 0f, 0.6f));
            AddLimb(b, root - Vector3.up * 0.01f, root + Vector3.up * h * 0.6f, 0.12f * h, 0.07f * h, Shade(rng, c, 0.05f));
            AddCone(b, rng, root + Vector3.up * h * 0.58f, 0.07f * h, h * 0.42f, Shade(rng, c * 1.05f, 0.05f));
        }

        // Where a stalactite and stalagmite met: a column, thick at both ends
        static void AddDripColumn(Builder b, System.Random rng, Vector3 root, float h)
        {
            var c = Shade(rng, Dripstone, 0.06f);
            AddLimb(b, root - Vector3.up * 0.01f, root + Vector3.up * h * 0.5f, 0.11f * h, 0.05f * h, c);
            AddLimb(b, root + Vector3.up * h * 0.5f, root + Vector3.up * h, 0.05f * h, 0.12f * h, c * 0.95f);
        }

        // Roots reaching down from the surface, poking out of the soil
        static void AddRoots(Builder b, System.Random rng, Vector3 root, float size)
        {
            var color = Shade(rng, Root);
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var mid = root + dir * 0.05f * size + Vector3.up * 0.03f * size;
                var end = root + dir * Range(rng, 0.09f, 0.15f) * size - Vector3.up * 0.01f;
                AddLimb(b, root - Vector3.up * 0.01f, mid, 0.008f * size, 0.006f * size, color);
                AddLimb(b, mid, end, 0.006f * size, 0.002f * size, color);
            }
        }
    }
}
