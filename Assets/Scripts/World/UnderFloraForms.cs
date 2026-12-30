using UnityEngine;

namespace NaturalHistory.World
{
    // More forms of the layer under sea level (plants.json layer "under"), for organisms none of
    // the older forms drew truly. As in UnderFlora.cs, `c` is the species' actual colour and `s` a
    // typical clump size.
    //   Stinkhorn   Aseroe: a white stalk rising from an egg-like cup, a dark slimy disc and a star
    //               of red arms forked at their tips
    //   Pondweed    Potamogeton: sinuous stems from the lakebed with narrow submerged leaves and
    //               flat oval leaves floating at the top
    //   StemPlant   Ludwigia, Alternanthera: upright stems set with pairs of small oval leaves
    //   Streamer    Fontinalis: long leafy strands from a holdfast, all streaming one way
    //   Thrombolite clotted microbial mounds: domes built of lumps, not layers
    //   Submerged   Montsechia: rootless, branching stems densely set with small narrow leaves
    //   Plankton    drifting single cells and colonies, specks suspended in the water above the floor
    //   Algae       the generic seaweed, drawn by species and group: feathery red fronds, ruffled
    //               green sheets, Halimeda's chains of lime coins, forked bladderwrack straps with air
    //               bladders, Spirogyra's clouds of threads, curled phylloid blades
    // and the blades (AddBlade) that the sea lettuce, tuft and rosette forms are built of here too.
    public static partial class MapFeatureMeshes
    {
        static readonly Color StinkGleba = new(0.22f, 0.17f, 0.10f);
        static readonly Color FloatLeaf  = new(0.36f, 0.56f, 0.22f);

        static bool AddMoreUnderFlora(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, Color c)
        {
            switch (plant.form)
            {
                case "Stinkhorn": AddStinkhorns(b, rng, root, s, c); break;
                case "Pondweed":  AddPondweed(b, rng, root, s * 3f, c); break;
                case "StemPlant": AddStemPlants(b, rng, root, s * 2f, c); break;
                case "Streamer":  AddStreamers(b, rng, root, s * 2.4f, c); break;
                case "Thrombolite": AddThrombolites(b, rng, root, s * 1.2f, c); break;
                case "Submerged": AddSubmerged(b, rng, root, s * 2.2f, c); break;
                case "Plankton":  AddPlankton(b, rng, root, s * 2.5f, c); break;
                case "Algae":     AddAlgaeOf(b, rng, root, s, plant, c); break;
                default: return false;
            }
            return true;
        }

        static void AddStinkhorns(Builder b, System.Random rng, Vector3 root, float s, Color red)
        {
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.6f);
                float h = s * Range(rng, 0.5f, 0.8f);
                AddBlob(b, rng, foot + Vector3.up * 0.1f * s, 0.2f * s, 0.7f, 0, FungusStem * 0.92f); // the egg's cup (volva)
                var top = foot + Vector3.up * h;
                AddLimb(b, foot, top, 0.11f * s, 0.13f * s, Shade(rng, Color.Lerp(FungusStem, red, 0.15f), 0.05f));
                AddBlob(b, rng, top + Vector3.up * 0.02f * s, 0.14f * s, 0.35f, 0, StinkGleba); // the slimy, smelly disc
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                for (int k = 0, n = rng.Next(6, 10); k < n; k++)
                {
                    float a = a0 + k * Mathf.PI * 2f / n;
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var fork = top + dir * 0.32f * s + Vector3.up * 0.04f * s;
                    AddLimb(b, top, fork, 0.045f * s, 0.035f * s, Shade(rng, red, 0.05f));
                    var side = new Vector3(-dir.z, 0f, dir.x) * 0.1f * s;
                    for (int t = -1; t <= 1; t += 2) // each arm splits in two, the tips curling down
                        AddLimb(b, fork, fork + dir * 0.18f * s + side * t - Vector3.up * 0.05f * s, 0.032f * s, 0.012f * s, Shade(rng, red, 0.05f));
                }
            }
        }

        static void AddPondweed(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.15f);
                float phase = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Sin(phase), 0f, Mathf.Cos(phase));
                var prev = foot;
                for (int k = 1; k <= 5; k++)
                {
                    float t = k / 5f;
                    var p = foot + Vector3.up * h * t + dir * Mathf.Sin(t * 3f + phase) * 0.07f * h;
                    AddLimb(b, prev, p, 0.008f * h, 0.006f * h, Shade(rng, c * 0.85f, 0.05f));
                    if (k < 5) // narrow submerged leaves
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        AddLimb(b, p, p + new Vector3(Mathf.Cos(a) * 0.12f, 0.05f, Mathf.Sin(a) * 0.12f) * h, 0.012f * h, 0.002f * h, Shade(rng, c, 0.06f));
                    }
                    prev = p;
                }
                for (int k = 0, n = rng.Next(2, 4); k < n; k++) // flat oval leaves floating at the top
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var at = prev + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Range(rng, 0.05f, 0.12f) * h;
                    AddLimb(b, prev, at, 0.004f * h, 0.004f * h, c * 0.85f);
                    AddBlob(b, rng, at, 0.07f * h, 0.12f, 0, Shade(rng, L(FloatLeaf), 0.06f));
                }
            }
        }

        static void AddStemPlants(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            for (int i = rng.Next(4, 7); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.25f);
                var tip  = foot + new Vector3(Range(rng, -0.08f, 0.08f), Range(rng, 0.7f, 1f), Range(rng, -0.08f, 0.08f)) * h;
                AddLimb(b, foot, tip, 0.012f * h, 0.008f * h, Shade(rng, c * 0.8f, 0.05f));
                for (int k = 1; k <= 5; k++) // opposite pairs, each pair turned a quarter from the last
                {
                    var at = Vector3.Lerp(foot, tip, k / 5.5f);
                    float a = k * Mathf.PI * 0.5f;
                    var d = new Vector3(Mathf.Cos(a), 0.15f, Mathf.Sin(a)) * 0.07f * h;
                    AddBlob(b, rng, at + d, 0.045f * h, 0.45f, 0, Shade(rng, c, 0.06f));
                    AddBlob(b, rng, at - new Vector3(d.x, -d.y, d.z), 0.045f * h, 0.45f, 0, Shade(rng, c, 0.06f));
                }
                AddBlob(b, rng, tip, 0.05f * h, 0.8f, 0, Shade(rng, c * 1.1f, 0.05f)); // the crowded leaves at the tip
            }
        }

        static void AddStreamers(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f); // the current's direction
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            AddBlob(b, rng, root + Vector3.up * 0.02f * h, 0.06f * h, 0.6f, 0, c * 0.8f); // holdfast on the stone
            for (int i = rng.Next(5, 9); i > 0; i--)
            {
                var dir = (flow + new Vector3(Range(rng, -0.35f, 0.35f), 0f, Range(rng, -0.35f, 0.35f))).normalized;
                var prev = root + Vector3.up * 0.03f * h;
                float len = Range(rng, 0.7f, 1.1f) * h;
                for (int k = 1; k <= 5; k++)
                {
                    float t = k / 5f;
                    var p = root + dir * len * t + Vector3.up * (0.03f + 0.12f * Mathf.Sin(t * Mathf.PI * 0.8f)) * h;
                    AddLimb(b, prev, p, 0.012f * h, 0.01f * h, Shade(rng, c, 0.06f));
                    AddBlob(b, rng, p, 0.028f * h, 0.6f, 0, Shade(rng, c * 1.05f, 0.06f)); // the leafy shoot
                    prev = p;
                }
            }
        }

        static void AddThrombolites(Builder b, System.Random rng, Vector3 root, float r, Color c)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var at = root + Jitter(rng, r);
                float R = r * Range(rng, 0.5f, 0.9f);
                AddBlob(b, rng, at, R * 0.8f, 0.6f, 0, Shade(rng, c * 0.9f, 0.05f));
                for (int k = 0, n = rng.Next(9, 14); k < n; k++) // the clots: lumps all over the dome
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), y = Range(rng, 0f, 0.9f), q = Mathf.Sqrt(1f - y * y);
                    AddBlob(b, rng, at + new Vector3(Mathf.Cos(a) * q * R, y * R * 0.6f, Mathf.Sin(a) * q * R) * 0.85f,
                            R * Range(rng, 0.18f, 0.3f), 0.8f, 0, Shade(rng, c, 0.1f), angular: true);
                }
            }
        }

        static void AddSubmerged(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            for (int i = rng.Next(3, 5); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.2f);
                var mid  = foot + new Vector3(Range(rng, -0.12f, 0.12f), Range(rng, 0.4f, 0.55f), Range(rng, -0.12f, 0.12f)) * h;
                AddLimb(b, foot, mid, 0.01f * h, 0.008f * h, Shade(rng, c * 0.85f, 0.05f));
                for (int k = -1; k <= 1; k += 2) // forking stems
                {
                    var tip = mid + new Vector3(k * Range(rng, 0.1f, 0.2f), Range(rng, 0.3f, 0.45f), Range(rng, -0.1f, 0.1f)) * h;
                    AddLimb(b, mid, tip, 0.008f * h, 0.005f * h, Shade(rng, c * 0.85f, 0.05f));
                    for (int l = 0; l < 6; l++) // small, narrow leaves all along
                    {
                        var at = Vector3.Lerp(foot, tip, Range(rng, 0.2f, 1f));
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        AddLimb(b, at, at + new Vector3(Mathf.Cos(a), 0.6f, Mathf.Sin(a)) * 0.06f * h, 0.005f * h, 0.001f * h, Shade(rng, c, 0.06f));
                    }
                }
            }
        }

        // Specks of a drifting cell or colony at different depths over the floor (and none on it)
        static void AddPlankton(Builder b, System.Random rng, Vector3 root, float r, Color c)
        {
            for (int i = rng.Next(14, 22); i > 0; i--)
            {
                var at = root + Jitter(rng, r) + Vector3.up * Range(rng, 0.15f, 1f) * r;
                AddGem(b, at, Vector3.one * Range(rng, 0.03f, 0.05f) * r, Shade(rng, c, 0.08f), Random3(rng));
            }
        }

        static Vector3 Random3(System.Random rng) => new(Range(rng, -1f, 1f), Range(rng, -1f, 1f), Range(rng, -1f, 1f));

        // ---- Blades: the soft fronds, sheets and leaves the seaweeds and water plants below are made of ----

        static readonly Color BladeUnder = new(0.72f, 0.72f, 0.72f); // a blade's underside, darker
        static readonly Color Lime       = new(0.86f, 0.88f, 0.80f); // the chalky white of calcified segments

        // A blade, frond or sheet along `spine`, `half[k]` the half-width vector across it at each point.
        // `cols` columns of vertices across it (3 or more gives it a midrib); `ruffle` waves the margins
        // in and out of the blade's plane, `waves` times along it (as a share of the half-width, strongest
        // at the edges), and `crease` lifts the midrib (below 0: a cupped blade). Shared vertices, the
        // normals taken from the surface so ruffles shade as folds; both faces drawn, the underside
        // `back` × the colour. `colour(t)` from base (0) to tip (1); `bands` darkens every other row.
        static void AddBlade(Builder b, Vector3[] spine, Vector3[] half, System.Func<float, Color> colour, Color back,
                             int cols = 3, float ruffle = 0f, float waves = 3f, float crease = 0f, float phase = 0f, bool bands = false)
        {
            int n = spine.Length;
            var P = new Vector3[n, cols];
            var up = new Vector3[n];
            for (int k = 0; k < n; k++)
            {
                var tan = spine[Mathf.Min(k + 1, n - 1)] - spine[Mathf.Max(k - 1, 0)];
                var nrm = Vector3.Cross(tan, half[k]);
                up[k] = nrm.sqrMagnitude > 1e-18f ? nrm.normalized : k > 0 ? up[k - 1] : Vector3.up;
                float w = half[k].magnitude, t = k / (n - 1f);
                for (int j = 0; j < cols; j++)
                {
                    float u = -1f + 2f * j / (cols - 1f), e = Mathf.Abs(u);
                    float lift = ruffle * w * e * Mathf.Sqrt(e) * Mathf.Sin(phase + t * waves * Mathf.PI * 2f + (u < 0f ? 2.1f : 0f))
                               + crease * w * (1f - u * u);
                    P[k, j] = spine[k] + half[k] * u + up[k] * lift;
                }
            }
            var front = new int[n, cols];
            var rear  = new int[n, cols];
            for (int k = 0; k < n; k++)
            {
                var col = colour(k / (n - 1f)) * (bands && k % 2 == 1 ? 0.86f : 1f);
                col.a = 1f;
                var under = col * back;
                under.a = 1f;
                for (int j = 0; j < cols; j++)
                {
                    var nn = Vector3.Cross(P[Mathf.Min(k + 1, n - 1), j] - P[Mathf.Max(k - 1, 0), j],
                                           P[k, Mathf.Min(j + 1, cols - 1)] - P[k, Mathf.Max(j - 1, 0)]);
                    nn = nn.sqrMagnitude > 1e-18f ? nn.normalized : up[k];
                    if (Vector3.Dot(nn, up[k]) < 0f) nn = -nn;
                    front[k, j] = b.AddVertex(P[k, j], nn, col);
                    rear[k, j]  = b.AddVertex(P[k, j], -nn, under);
                }
            }
            for (int k = 0; k < n - 1; k++)
                for (int j = 0; j < cols - 1; j++)
                {
                    var mid = (P[k, j] + P[k + 1, j + 1]) * 0.5f;
                    b.AddSharedTri(front[k, j], front[k, j + 1], front[k + 1, j + 1], mid - up[k]);
                    b.AddSharedTri(front[k, j], front[k + 1, j + 1], front[k + 1, j], mid - up[k]);
                    b.AddSharedTri(rear[k, j], rear[k, j + 1], rear[k + 1, j + 1], mid + up[k]);
                    b.AddSharedTri(rear[k, j], rear[k + 1, j + 1], rear[k + 1, j], mid + up[k]);
                }
        }

        static void AddBlade(Builder b, Vector3[] spine, Vector3[] half, Color c0, Color c1, Color back,
                             int cols = 3, float ruffle = 0f, float waves = 3f, float crease = 0f, float phase = 0f, bool bands = false)
            => AddBlade(b, spine, half, t => Color.Lerp(c0, c1, t), back, cols, ruffle, waves, crease, phase, bands);

        // A curving line of `segs` steps from `from`, setting out along `dir` and turning by `bend`
        // over its length, wandering a little (`wander`) as it goes
        static Vector3[] Spine(System.Random rng, Vector3 from, Vector3 dir, float length, int segs, Vector3 bend, float wander)
        {
            var pts = new Vector3[segs + 1];
            pts[0] = from;
            dir = dir.normalized;
            for (int k = 1; k <= segs; k++)
            {
                dir = (dir + (bend + Random3(rng) * wander) / segs).normalized;
                pts[k] = pts[k - 1] + dir * length / segs;
            }
            return pts;
        }

        // The half-width vectors along a spine: `across` at its base, carried along square to it and
        // turned `twist` radians by the tip, `width(t)` long
        static Vector3[] Halves(Vector3[] spine, Vector3 across, float twist, System.Func<float, float> width)
        {
            int n = spine.Length;
            var half = new Vector3[n];
            var a = across;
            for (int k = 0; k < n; k++)
            {
                var tan = (spine[Mathf.Min(k + 1, n - 1)] - spine[Mathf.Max(k - 1, 0)]).normalized;
                a -= tan * Vector3.Dot(a, tan);
                if (a.sqrMagnitude < 1e-12f) a = Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.99f ? Vector3.up : Vector3.right);
                a.Normalize();
                float t = k / (n - 1f);
                half[k] = Quaternion.AngleAxis(twist * t * Mathf.Rad2Deg, tan) * a * Mathf.Max(0f, width(t));
            }
            return half;
        }

        // ---- The generic "Algae" form: each main group of seaweed drawn as itself ----

        static void AddAlgaeOf(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, Color c)
        {
            switch (plant.id)
            {
                case "halimeda":               AddHalimeda(b, rng, root, s * 1.5f, c); return;
                case "bladderwrack":           AddWeed(b, rng, root, s * 1.6f, c, Wrack); return;
                case "spirogyra":              AddFilamentCloud(b, rng, root, s * 1.6f, c); return;
                case "cladophora_glomerata":   AddWeed(b, rng, root, s * 2f, c, Cladophora); AddFilamentCloud(b, rng, root, s * 1.2f, c, small: true); return;
                case "cladophora_rupestris":   AddWeed(b, rng, root, s * 1.7f, c, Cladophora); return;
                case "flabellophyton":         AddWeed(b, rng, root, s * 1.5f, c, Cladophora); return; // a fan of fine threads
                case "anchicodium":            AddSheets(b, rng, root, s * 1.5f, c, rng.Next(5, 8), 0.7f, 0.34f, 1f, 0.3f, 1.2f, crease: -0.5f, stalk: 0.25f, scatter: 0.35f); return;
                case "buthotrephis":           AddWeed(b, rng, root, s * 1.8f, c, Wrack); return;       // large, repeatedly forking fronds
                case "waputikia":              AddWeed(b, rng, root, s * 1.4f, c * 0.9f, IrishMoss); return; // small, forking red thallus
            }
            switch (plant.group)
            {
                case "Red alga":   AddWeed(b, rng, root, s * 1.6f, c * 0.9f, RedFeather); break;
                case "Brown alga": AddWeed(b, rng, root, s * 1.6f, c, Wrack); break;
                default:           AddSheets(b, rng, root, s * 1.5f, c, rng.Next(5, 8), 0.75f, 0.42f, 0.4f, 0.45f, 2f); break;
            }
        }

        // How a branching seaweed grows (AddWeed): its main fronds, how they branch, and their blades
        sealed class Weed
        {
            public int Stems = 6, Depth = 2, Sides = 3, Rows = 4, Cols = 3, TwigCols = 2;
            public int TwigSides;                  // side branches on the last branches (short twigs), if not Sides
            public bool Fork;                      // forks in two at each tip (wracks, Irish moss); else side branches along it
            public float Length = 0.5f, Width = 0.03f; // a main frond's length and half-width, × s
            public float Taper = 0.6f;             // width at an internode's end / at its start
            public float Shrink = 0.6f;            // a branch's length / its parent's
            public float Spread = 40f;             // branching angle, degrees
            public float Lean = 0.4f;              // how far the main fronds lean out (0 upright)
            public float Curl = 0.6f, Rise = 0.3f, Wander = 0.4f, Twist = 1f;
            public float Ruffle, Waves = 2f, Crease = 0.15f, Jag = 0.12f;
            public float Point = 1f;               // 1 pointed tips, 0 blunt, rounded ones
            public float Bladders;                 // chance of a pair of air bladders on an internode
            public bool Receptacles;               // swollen fruiting tips
            public float BaseShade = 0.7f, TipShade = 1.1f;
            public float TwigWidth = 1f;           // the last twigs' width × what they would get (leaflets)
            public float Berries;                  // chance of a cluster of berry-like floats on a branch (Sargassum)
        }

        // Red algae: dark red, finely and repeatedly branched feathery fronds
        static readonly Weed RedFeather = new() { Stems = 8, Depth = 2, Sides = 4, TwigSides = 7, Rows = 5, Length = 0.42f, Width = 0.03f, Taper = 0.5f,
            Shrink = 0.58f, Spread = 55f, Lean = 1f, Curl = 1.4f, Rise = -0.15f, Wander = 0.6f, Twist = 1f, Crease = 0.2f, BaseShade = 0.6f, TipShade = 1.1f };
        // Bladderwrack: tough, forked, olive straps with a midrib, paired air bladders and swollen tips
        static readonly Weed Wrack = new() { Stems = 5, Depth = 3, Fork = true, Rows = 4, TwigCols = 3, Length = 0.3f, Width = 0.07f,
            Taper = 0.92f, Shrink = 0.85f, Spread = 42f, Lean = 0.7f, Curl = 0.5f, Rise = 0.25f, Twist = 0.35f, Ruffle = 0.15f, Waves = 1.5f,
            Crease = 0.45f, Jag = 0.08f, Point = 0f, Bladders = 0.6f, Receptacles = true, BaseShade = 0.8f, TipShade = 1.1f };
        // Cladophora and its kin: tufts of fine green threads branching again and again
        static readonly Weed Cladophora = new() { Stems = 12, Depth = 2, Sides = 3, Rows = 4, Cols = 2, Length = 0.5f, Width = 0.014f,
            Taper = 0.8f, Shrink = 0.55f, Spread = 30f, Lean = 0.6f, Curl = 1.2f, Wander = 0.8f, Twist = 4f, Crease = 0f, Jag = 0f,
            BaseShade = 0.75f, TipShade = 1.1f };

        static void AddWeed(Builder b, System.Random rng, Vector3 root, float s, Color c, Weed w)
        {
            Bead(b, root + Vector3.up * 0.008f * s, new Vector3(0.05f, 0.025f, 0.05f) * s, c * 0.55f, Vector3.up, 1); // holdfast
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < w.Stems; i++)
            {
                float a = spin + (i + Range(rng, -0.35f, 0.35f)) * Mathf.PI * 2f / w.Stems;
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var dir = (Vector3.up + outward * w.Lean * Range(rng, 0.4f, 1.6f)).normalized;
                var across = Quaternion.AngleAxis(Range(rng, -50f, 50f), dir) * Vector3.Cross(Vector3.up, outward);
                AddWeedFrond(b, rng, root + outward * 0.015f * s, dir, across, w.Length * s * Range(rng, 0.65f, 1.2f),
                             w.Width * s * Range(rng, 0.8f, 1.2f), w.Depth, w, Shade(rng, c, 0.08f));
            }
        }

        static void AddWeedFrond(Builder b, System.Random rng, Vector3 from, Vector3 dir, Vector3 across, float len, float width, int depth, Weed w, Color c)
        {
            var normal = Vector3.Cross(dir, across).normalized;
            var bend = (normal * Range(rng, -1f, 1f) + across.normalized * Range(rng, -0.5f, 0.5f)) * w.Curl + Vector3.up * w.Rise;
            bool last = depth == 0;
            var spine = Spine(rng, from, dir, len, depth == w.Depth ? w.Rows : Mathf.Max(2, w.Rows - 1 - (last && w.TwigSides > 0 ? 1 : 0)), bend, w.Wander);
            float end = width * w.Taper, ph = Range(rng, 0f, 6.3f);
            float WidthAt(float t)
            {
                float x = Mathf.Lerp(width, end, t) * (1f + w.Jag * Mathf.Sin(ph + t * 7f));
                if (last) x *= Mathf.Lerp(Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(t, 5f))), 1f - t * t, w.Point); // the tip
                return x;
            }
            var half = Halves(spine, across, w.Twist * Range(rng, -1f, 1f), WidthAt);
            float f0 = (w.Depth - depth) / (w.Depth + 1f), f1 = (w.Depth - depth + 1f) / (w.Depth + 1f);
            AddBlade(b, spine, half, c * Mathf.Lerp(w.BaseShade, w.TipShade, f0), c * Mathf.Lerp(w.BaseShade, w.TipShade, f1), BladeUnder,
                     last && w.Depth >= 2 ? w.TwigCols : w.Cols, w.Ruffle, w.Waves, w.Crease, ph);
            int n = spine.Length - 1;
            if (!last && w.Berries > 0f && rng.NextDouble() < w.Berries) // berry-like floats on short stalks
                for (int k = rng.Next(2, 4), at = rng.Next(1, n); k > 0; k--)
                    Bead(b, spine[at] + Random3(rng) * len * 0.05f, Vector3.one * len * 0.035f, Color.Lerp(c, new Color(0.8f, 0.7f, 0.35f), 0.3f) * 1.1f, Vector3.up);
            if (!last && w.Bladders > 0f && rng.NextDouble() < w.Bladders) // a pair of air bladders, one each side of the midrib
            {
                int k = n / 2;
                float r = half[k].magnitude * 0.62f;
                var along = spine[k + 1] - spine[k];
                for (int sgn = -1; sgn <= 1; sgn += 2)
                    Bead(b, spine[k] + half[k] * 0.5f * sgn, new Vector3(r, r * 1.5f, r), Color.Lerp(c, Color.white, 0.12f) * 1.1f, along, 1);
            }
            if (last)
            {
                if (w.Receptacles && rng.NextDouble() < 0.6) // the swollen, warty fruiting tips
                    Bead(b, spine[n - 1], new Vector3(width * 0.9f, width * 1.8f, width * 0.9f), Color.Lerp(c, new Color(0.8f, 0.66f, 0.3f), 0.4f), spine[n] - spine[n - 2], 1);
                return;
            }
            var tanEnd = (spine[n] - spine[n - 1]).normalized;
            var acrossEnd = half[n].sqrMagnitude > 1e-18f ? half[n].normalized : across;
            if (w.Fork) // forks in two, in the blade's own plane
            {
                var nEnd = Vector3.Cross(tanEnd, acrossEnd).normalized;
                float sp = w.Spread * Range(rng, 0.7f, 1.2f) * 0.5f;
                for (int k = -1; k <= 1; k += 2)
                {
                    if (rng.NextDouble() < 0.1) continue; // a branch broken off, or never grown
                    var q = Quaternion.AngleAxis(k * sp, nEnd) * Quaternion.AngleAxis(Range(rng, -15f, 15f), tanEnd);
                    AddWeedFrond(b, rng, spine[n], q * tanEnd, q * acrossEnd, len * w.Shrink * Range(rng, 0.8f, 1.15f), end * Range(rng, 0.88f, 1.02f), depth - 1, w, c);
                }
                return;
            }
            int count = (depth == 1 && w.TwigSides > 0 ? w.TwigSides : w.Sides) + rng.Next(0, 2); // side branches, alternately left and right
            float side = rng.NextDouble() < 0.5 ? -1f : 1f;
            for (int i = 0; i < count; i++, side = -side)
            {
                float t = Mathf.Lerp(0.22f, 0.92f, (i + Range(rng, 0.2f, 0.8f)) / count);
                float fk = t * n;
                int k0 = Mathf.Min((int)fk, n - 1);
                var at  = Vector3.Lerp(spine[k0], spine[k0 + 1], fk - k0);
                var tan = (spine[k0 + 1] - spine[k0]).normalized;
                var ac  = Vector3.Lerp(half[k0], half[k0 + 1], fk - k0);
                ac = ac.sqrMagnitude > 1e-18f ? ac.normalized : acrossEnd;
                var q = Quaternion.AngleAxis(side * w.Spread * Range(rng, 0.75f, 1.25f), Vector3.Cross(tan, ac)) * Quaternion.AngleAxis(Range(rng, -30f, 30f), tan);
                AddWeedFrond(b, rng, at, q * tan, q * ac, len * w.Shrink * Mathf.Lerp(1.15f, 0.5f, t) * Range(rng, 0.8f, 1.2f), WidthAt(t) * 0.8f * (depth == 1 ? w.TwigWidth : 1f), depth - 1, w, c);
            }
        }

        // Sea lettuce, nori, phylloid "potato crisps": thin, broad sheets from one tiny holdfast, narrow
        // at the foot, their margins lobed and ruffled. `length` × s; `breadth` half-width / length;
        // `rise` how steeply they stand (0 lying, 1 upright).
        static void AddSheets(Builder b, System.Random rng, Vector3 root, float s, Color c, int count, float length, float breadth,
                              float rise, float ruffle, float waves, float crease = 0f, float jag = 0.18f, float stalk = 0.12f, int rows = 10, float scatter = 0f)
        {
            Bead(b, root + Vector3.up * 0.005f * s, new Vector3(0.03f, 0.015f, 0.03f) * s, c * 0.6f, Vector3.up); // holdfast
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < count; i++)
            {
                float a = spin + (i + Range(rng, -0.35f, 0.35f)) * Mathf.PI * 2f / count;
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                float elev = Mathf.Clamp(rise * Range(rng, 0.6f, 1.25f), 0.05f, 0.97f) * Mathf.PI * 0.5f;
                var dir = outward * Mathf.Cos(elev) + Vector3.up * Mathf.Sin(elev);
                float len = length * s * Range(rng, 0.6f, 1.15f), wid = breadth * len * Range(rng, 0.75f, 1.25f);
                var bend = outward * Range(rng, 0.2f, 0.7f) - Vector3.up * Range(rng, 0.2f, 0.9f) * (1f - rise) + Random3(rng) * 0.4f;
                var spine = Spine(rng, root + outward * (0.01f + scatter * Range(rng, 0.3f, 1f)) * s + Vector3.up * 0.004f * s, dir, len, rows, bend, 0.5f);
                float ph = Range(rng, 0f, 6.3f), lobe = Range(rng, 0f, 6.3f), lobes = Range(rng, 7f, 12f);
                var half = Halves(spine, Quaternion.AngleAxis(Range(rng, -25f, 25f), dir) * Vector3.Cross(Vector3.up, outward), Range(rng, -0.8f, 0.8f), t =>
                    wid * Mathf.Lerp(stalk, 1f, Mathf.Sin(Mathf.Min(1f, t / 0.45f) * Mathf.PI * 0.5f))
                        * Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(t, 4f))) * (1f + jag * Mathf.Sin(lobe + t * lobes)));
                AddBlade(b, spine, half, Shade(rng, c * 0.78f, 0.06f), Shade(rng, c * 1.1f, 0.06f), BladeUnder, 5,
                         ruffle * Range(rng, 0.7f, 1.3f), waves * Range(rng, 0.8f, 1.25f), crease, ph);
            }
        }

        // Halimeda: branching chains of flat, kidney-shaped segments stiffened with lime, rising from a
        // short stalk like a little cactus; the old segments at the base chalky white
        static void AddHalimeda(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            Bead(b, root + Vector3.up * 0.01f * s, new Vector3(0.05f, 0.03f, 0.05f) * s, Color.Lerp(c, Lime, 0.5f) * 0.6f, Vector3.up, 1); // holdfast
            var stalkTop = root + Vector3.up * 0.06f * s;
            AddLimb(b, root, stalkTop, 0.018f * s, 0.022f * s, Color.Lerp(c, Lime, 0.55f) * 0.8f);
            int chains = rng.Next(4, 7);
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < chains; i++)
            {
                float a = spin + (i + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / chains;
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var dir = (Vector3.up + outward * Range(rng, 0.25f, 0.9f)).normalized;
                var across = Quaternion.AngleAxis(Range(rng, -40f, 40f), dir) * Vector3.Cross(Vector3.up, outward);
                int budget = rng.Next(10, 15);
                AddCoinChain(b, rng, stalkTop, dir, across, s * Range(rng, 0.06f, 0.075f), 0, ref budget, c);
            }
        }

        static void AddCoinChain(Builder b, System.Random rng, Vector3 at, Vector3 dir, Vector3 across, float r, int k, ref int budget, Color c)
        {
            for (; budget > 0 && k < (fineDetail ? 13 : 9); k++)
            {
                budget--;
                var face = Color.Lerp(Color.Lerp(c, Lime, 0.4f), c * 1.06f, Mathf.Clamp01(k / 3f)) * Range(rng, 0.93f, 1.06f);
                AddCoin(b, at, dir, across, r, face, Color.Lerp(face, Lime, 0.25f));
                at += dir * r * 1.35f;
                var nrm = Vector3.Cross(dir, across).normalized;
                if (k > 0 && rng.NextDouble() < 0.38) // branches in two (now and then three) at a joint
                {
                    float sp = Range(rng, 22f, 38f);
                    var q = Quaternion.AngleAxis(sp, nrm) * Quaternion.AngleAxis(Range(rng, -35f, 35f), dir);
                    AddCoinChain(b, rng, at, q * dir, q * across, r * Range(rng, 0.88f, 0.98f), k + 1, ref budget, c);
                    q = Quaternion.AngleAxis(-sp, nrm);
                    dir = q * dir; across = q * across;
                }
                else
                {
                    var q = Quaternion.AngleAxis(Range(rng, -14f, 14f), nrm) * Quaternion.AngleAxis(Range(rng, -25f, 25f), dir);
                    dir = q * dir; across = q * across;
                }
                dir = (dir + Vector3.up * 0.06f).normalized; // stiff, mostly standing
                r *= Range(rng, 0.92f, 1.03f);
            }
        }

        // One flat, calcified segment: a kidney-shaped pillow in the plane of `along` and `across`,
        // narrower at its foot (`foot`) and a little notched at the top; `rim` the colour of its edge
        static void AddCoin(Builder b, Vector3 foot, Vector3 along, Vector3 across, float r, Color face, Color rim, bool kidney = true)
        {
            const int n = 10;
            var nrm = Vector3.Cross(along, across).normalized;
            var center = foot + along * r * 0.85f;
            float th = r * 0.14f;
            face.a = rim.a = 1f;
            int cf = b.AddVertex(center + nrm * th, nrm, face), cb = b.AddVertex(center - nrm * th, -nrm, face * 0.8f);
            var fr = new int[n];
            var br = new int[n];
            for (int i = 0; i < n; i++)
            {
                float a = (i + 0.5f) * Mathf.PI * 2f / n, x = Mathf.Cos(a), y = Mathf.Sin(a);
                float wx = kidney ? r * (0.72f + 0.32f * (0.5f + 0.5f * y)) : r;
                float wy = kidney ? r * 0.85f * (1f - 0.18f * Mathf.Max(0f, y) * Mathf.Pow(1f - Mathf.Abs(x), 3f)) : r;
                var radial = (across * x + along * y).normalized;
                var p = center + across * x * wx + along * y * wy;
                fr[i] = b.AddVertex(p + nrm * th * 0.35f, (nrm + radial).normalized, rim);
                br[i] = b.AddVertex(p - nrm * th * 0.35f, (-nrm + radial).normalized, rim * 0.8f);
            }
            for (int i = 0; i < n; i++)
            {
                int j = (i + 1) % n;
                b.AddSharedTri(cf, fr[i], fr[j], center - nrm * r);
                b.AddSharedTri(cb, br[i], br[j], center + nrm * r);
                b.AddSharedTri(fr[i], fr[j], br[j], center);
                b.AddSharedTri(fr[i], br[j], br[i], center);
            }
        }

        // Spirogyra, pond scum: loose, slimy green clouds of fine unbranched threads tangled together,
        // drifting over the bed with a few strands trailing down to it and silvery oxygen bubbles caught
        // in them. `small`: wisps among other algae.
        static void AddFilamentCloud(Builder b, System.Random rng, Vector3 root, float s, Color c, bool small = false)
        {
            for (int m = small ? 1 : rng.Next(1, 3); m > 0; m--)
            {
                float R = s * Range(rng, 0.42f, 0.58f);
                var core = root + Jitter(rng, s * 0.3f) + Vector3.up * (R * 0.5f + s * Range(rng, 0.05f, 0.25f));
                for (int i = small ? 1 : rng.Next(3, 5); i > 0; i--) // the dense, slimy heart of the mass, in lumps
                    Bead(b, core + Vector3.Scale(Random3(rng), new Vector3(0.5f, 0.2f, 0.5f)) * R,
                         new Vector3(Range(rng, 0.22f, 0.34f), Range(rng, 0.14f, 0.22f), Range(rng, 0.22f, 0.34f)) * R, Shade(rng, c * 0.85f, 0.06f), Vector3.up, 1);
                for (int i = small ? 12 : rng.Next(44, 54); i > 0; i--) // threads wound through and around it
                {
                    var start = core + Vector3.Scale(Random3(rng), new Vector3(1.1f, 0.5f, 1.1f)) * R;
                    var dir = Random3(rng);
                    dir.y *= 0.4f;
                    var spine = Spine(rng, start, dir, R * Range(rng, 1.2f, 2f), 7, (core - start) / R * 1.4f, 1.8f);
                    float w = s * Range(rng, 0.007f, 0.011f);
                    AddBlade(b, spine, Halves(spine, Random3(rng), Range(rng, 3f, 6f), t => w), Shade(rng, c * 1.05f, 0.1f), Shade(rng, c * 1.2f, 0.1f), BladeUnder, 2);
                }
                for (int i = small ? 2 : rng.Next(4, 7); i > 0; i--) // strands trailing down to the bed
                {
                    var start = core + Vector3.Scale(Random3(rng), new Vector3(0.8f, 0.2f, 0.8f)) * R;
                    float h = Mathf.Max(start.y - root.y, 0.05f * s);
                    var spine = Spine(rng, start, Vector3.down + Random3(rng) * 0.5f, h * 1.15f, 6, Random3(rng), 1f);
                    float w = s * 0.008f;
                    AddBlade(b, spine, Halves(spine, Random3(rng), 4f, t => w), c * 0.95f, c * 0.75f, BladeUnder, 2);
                }
                for (int i = small ? 1 : rng.Next(3, 7); i > 0; i--) // oxygen bubbles
                    Bead(b, core + Vector3.Scale(Random3(rng), new Vector3(0.9f, 0.5f, 0.9f)) * R + Vector3.up * R * 0.3f,
                         Vector3.one * s * Range(rng, 0.014f, 0.024f), Color.Lerp(c, Color.white, 0.75f), Vector3.up);
            }
        }

        // Sargassum: bushy, branched, with small toothed leaflets and berry-like floats
        static readonly Weed Sargassum = new() { Stems = 4, Depth = 2, Sides = 4, TwigSides = 5, Rows = 5, Length = 0.5f, Width = 0.01f, Taper = 0.8f,
            Shrink = 0.45f, Spread = 50f, Lean = 0.4f, Curl = 0.8f, Twist = 1f, Crease = 0.2f, Jag = 0.3f, TwigWidth = 3f, TwigCols = 3, Berries = 0.6f,
            BaseShade = 0.7f, TipShade = 1.1f };
        // Buthotrephis and other kelp-like fossils: branching, forking fronds
        static readonly Weed KelpWeed = new() { Stems = 5, Depth = 3, Fork = true, Rows = 4, TwigCols = 3, Length = 0.25f, Width = 0.025f, Taper = 0.9f,
            Shrink = 0.85f, Spread = 35f, Lean = 0.4f, Curl = 0.6f, Twist = 0.8f, Ruffle = 0.15f, Crease = 0.2f, Point = 0.5f };

        // A round stem along `spine`, radius r0 at its foot to r1 at its top
        static void AddStem(Builder b, Vector3[] spine, float r0, float r1, Color c0, Color c1)
        {
            var radii = new System.Collections.Generic.List<float>();
            for (int k = 0; k < spine.Length; k++) radii.Add(Mathf.Lerp(r0, r1, k / (spine.Length - 1f)));
            SmoothTube(b, new System.Collections.Generic.List<Vector3>(spine), radii, Gradient(c0, c1, spine.Length), false, 6);
        }

        // A kelp's holdfast: a low knot with root-like claws (haptera) gripping the rock round it
        static void AddHoldfast(Builder b, System.Random rng, Vector3 root, float r, Color c)
        {
            Bead(b, root + Vector3.up * 0.3f * r, new Vector3(0.6f, 0.45f, 0.6f) * r, c, Vector3.up, 1);
            for (int k = rng.Next(5, 8); k > 0; k--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var d = new Vector3(Mathf.Cos(a), -0.35f, Mathf.Sin(a));
                Bead(b, root + Vector3.up * 0.2f * r + d * 0.6f * r, new Vector3(0.18f, 0.55f, 0.18f) * r, c * Range(rng, 0.85f, 1.05f), d);
            }
        }

        // ---- Sea lettuce form: each species' sheets ----

        static void AddSeaSheets(Builder b, System.Random rng, Vector3 root, float s, Color c, string id)
        {
            switch (id)
            {
                case "porphyra": // nori: long, thin, purple, very ruffled sheets, drooping
                    AddSheets(b, rng, root, s, c, rng.Next(5, 8), 1.15f, 0.2f, 0.5f, 0.45f, 2.6f, jag: 0.12f, stalk: 0.08f, rows: 10); break;
                case "halymenia": // slippery, lobed and forked rosy blades
                    AddWeed(b, rng, root, s, c, Halymenia); break;
                case "drydenia": // broad, leaf-like blades narrowing to a short stalk
                    AddSheets(b, rng, root, s, c, rng.Next(3, 6), 0.8f, 0.3f, 0.7f, 0.2f, 1.5f, crease: 0.25f, jag: 0.06f, stalk: 0.06f); break;
                case "protosalvinia": // small, flat, forked and lobed bodies lying on the bed
                    AddWeed(b, rng, root, s, c, Protosalvinia); break;
                case "parka": // flat round discs of cells lying on the bed
                    for (int i = rng.Next(4, 8); i > 0; i--)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var tilt = Quaternion.Euler(Range(rng, -12f, 12f), 0f, Range(rng, -12f, 12f));
                        var along = tilt * new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                        var across = tilt * new Vector3(Mathf.Cos(a), 0f, -Mathf.Sin(a));
                        float r = s * Range(rng, 0.1f, 0.18f);
                        var col = Shade(rng, c, 0.08f);
                        AddCoin(b, root + Jitter(rng, s * 0.4f) + Vector3.up * r * 0.12f - along * r * 0.85f, along, across, r, col, col * 0.85f, kidney: false);
                    }
                    break;
                default: // sea lettuce: broad, crinkled bright sheets, spreading low
                    AddSheets(b, rng, root, s, c, rng.Next(5, 8), 0.85f, 0.42f, 0.35f, 0.5f, 2.2f, rows: 9); break;
            }
        }

        static readonly Weed Halymenia = new() { Stems = 3, Depth = 2, Fork = true, Rows = 4, Cols = 5, TwigCols = 3, Length = 0.38f, Width = 0.06f,
            Taper = 1.1f, Shrink = 0.75f, Spread = 55f, Lean = 0.8f, Curl = 0.7f, Rise = 0.1f, Twist = 0.6f, Ruffle = 0.45f, Waves = 1.5f,
            Crease = 0f, Jag = 0.15f, Point = 0f, BaseShade = 0.75f, TipShade = 1.1f };
        static readonly Weed Protosalvinia = new() { Stems = 4, Depth = 2, Fork = true, Rows = 3, TwigCols = 3, Length = 0.2f, Width = 0.045f,
            Taper = 1.1f, Shrink = 0.8f, Spread = 60f, Lean = 3f, Curl = 0.3f, Rise = -0.4f, Twist = 0.3f, Ruffle = 0.1f, Crease = 0.2f,
            Jag = 0.1f, Point = 0f, BaseShade = 0.85f, TipShade = 1.05f };

        // ---- Tuft form: each species' branching ----

        static void AddWeedTuft(Builder b, System.Random rng, Vector3 root, float s, Color c, string id)
        {
            switch (id)
            {
                case "chondrus":    AddWeed(b, rng, root, s, c, IrishMoss); break;
                case "gracilaria":  AddWeed(b, rng, root, s, c, Wiry); break;
                case "asparagopsis": AddWeed(b, rng, root, s, c, RedPlume); break;
                case "jania":       AddWeed(b, rng, root, s * 0.8f, c, Jointed); break;
                case "penicillus":  AddShavingBrushes(b, rng, root, s, c); break;
                default:            AddWeed(b, rng, root, s, c, Bushy); break;
            }
        }

        // Irish moss: flat fans forking again and again, widening to blunt tips
        static readonly Weed IrishMoss = new() { Stems = 6, Depth = 3, Fork = true, Rows = 3, TwigCols = 3, Length = 0.2f, Width = 0.022f,
            Taper = 1.3f, Shrink = 0.85f, Spread = 50f, Lean = 0.5f, Curl = 0.5f, Rise = 0.2f, Twist = 0.5f, Ruffle = 0.2f, Crease = -0.2f,
            Jag = 0.05f, Point = 0f, BaseShade = 0.7f, TipShade = 1.15f };
        // Gracilaria: wiry, round, much-branched fronds
        static readonly Weed Wiry = new() { Stems = 7, Depth = 2, Sides = 3, Rows = 5, Length = 0.5f, Width = 0.02f, Taper = 0.7f,
            Shrink = 0.55f, Spread = 40f, Lean = 0.8f, Curl = 1.4f, Wander = 0.6f, Twist = 3f, Crease = 0.5f, Jag = 0f };
        // Red sea plume: soft, fluffy pink plumes of fine branchlets
        static readonly Weed RedPlume = new() { Stems = 5, Depth = 2, Sides = 3, TwigSides = 6, Rows = 5, Length = 0.5f, Width = 0.032f, Taper = 0.7f,
            Shrink = 0.42f, Spread = 50f, Lean = 0.45f, Curl = 1f, Twist = 1.5f, Crease = 0.2f, BaseShade = 0.8f, TipShade = 1.15f };
        // Jania: very slender, pink, forking and forking again
        static readonly Weed Jointed = new() { Stems = 10, Depth = 3, Fork = true, Rows = 3, Length = 0.16f, Width = 0.016f, Taper = 0.95f,
            Shrink = 0.85f, Spread = 45f, Lean = 0.5f, Curl = 0.5f, Twist = 2f, Crease = 0.4f, Jag = 0f, Point = 0f, BaseShade = 0.85f, TipShade = 1.1f };
        // the rest (Burgess Shale and Ediacaran tufts, calcified filaments): slender, bushy, forking
        static readonly Weed Bushy = new() { Stems = 8, Depth = 3, Fork = true, Rows = 3, Length = 0.2f, Width = 0.016f, Taper = 0.85f,
            Shrink = 0.8f, Spread = 38f, Lean = 0.5f, Curl = 0.8f, Wander = 0.6f, Twist = 2f, Crease = 0.3f, Jag = 0f };

        // Penicillus, the merman's shaving brush: a stalk from a bulbous holdfast in the sand, topped by
        // a dense tuft of fine filaments
        static void AddShavingBrushes(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.35f);
                Bead(b, foot, new Vector3(0.05f, 0.03f, 0.05f) * s, Color.Lerp(c, Lime, 0.4f) * 0.7f, Vector3.up, 1);
                var top = foot + new Vector3(Range(rng, -0.06f, 0.06f), Range(rng, 0.25f, 0.4f), Range(rng, -0.06f, 0.06f)) * s;
                AddLimb(b, foot, top, 0.022f * s, 0.018f * s, Color.Lerp(c, Lime, 0.35f) * 0.85f);
                for (int k = rng.Next(22, 28); k > 0; k--)
                {
                    var d = (Vector3.up * 1.1f + Random3(rng)).normalized;
                    var spine = Spine(rng, top, d, s * Range(rng, 0.2f, 0.3f), 4, new Vector3(d.x, 0f, d.z) * 0.8f, 0.5f);
                    float w = s * 0.016f;
                    AddBlade(b, spine, Halves(spine, Random3(rng), 2f, t => w * (1f - 0.5f * t)), c * 0.85f, c * 1.1f, BladeUnder, 2);
                }
            }
        }

        // ---- Rosette form: each water plant's leaves drawn as its own ----

        static readonly Color CryptBronze = new(0.58f, 0.40f, 0.22f);
        static readonly Color CryptRed    = new(0.95f, 0.62f, 0.64f); // the leaves' reddish undersides
        static readonly Color SpatheThroat = new(0.88f, 0.76f, 0.32f);
        static readonly Color SpatheLimb   = new(0.46f, 0.14f, 0.16f);

        static void AddWaterRosette(Builder b, System.Random rng, Vector3 root, float s, Color c, string id)
        {
            root += Vector3.up * 0.003f;
            switch (id)
            {
                case "cryptocoryne":
                    // low rosette of lance-shaped, slightly wavy leaves on petioles, green at the base and
                    // bronze to the tips, reddish beneath; often a spathe's tube ending in a twisted trumpet
                    AddLeafRosette(b, rng, root, rng.Next(7, 11), s * 2.3f, 0.3f, 0.16f, 0.5f, 1f, 0.6f, 0.3f, 3f, Lance,
                                   t => Color.Lerp(Color.Lerp(c, new Color(0.3f, 0.44f, 0.2f), 0.45f), Color.Lerp(c, CryptBronze, 0.55f), t), CryptRed * 0.75f);
                    if (rng.NextDouble() < 0.75) AddSpathe(b, rng, root, s * 2.3f);
                    break;
                case "stratiotes": // water soldier: stiff, saw-edged sword leaves, like an aloe
                    AddLeafRosette(b, rng, root, rng.Next(10, 14), s * 2.2f, 0f, 0.07f, 0.55f, 1.2f, 0.25f, 0.12f, 5f, Sword,
                                   t => Color.Lerp(c * 0.75f, c * 1.1f, t), BladeUnder, 8);
                    break;
                case "trapa": // water chestnut: a flat rosette of toothed diamond leaves on swollen stalks, up on a stem
                    AddTrapa(b, rng, root, s * 2.2f, c);
                    break;
                default: // Amazon sword: long-stalked, lance- or sword-shaped leaves, taller
                    AddLeafRosette(b, rng, root, rng.Next(9, 13), s * 2.8f, 0.42f, 0.12f, 0.75f, 1.3f, 0.8f, 0.1f, 2f, Lance,
                                   t => Color.Lerp(c * 0.8f, c * 1.1f, t), BladeUnder);
                    break;
            }
        }

        // Leaf outlines, half-width from base (0) to tip (1) of the blade (after the petiole), largest 1
        static float Lance(float u) => Mathf.Sin(Mathf.PI * Mathf.Pow(Mathf.Clamp01(u), 0.75f)) * (1f - 0.15f * u);
        static float Sword(float u) => Mathf.Pow(1f - Mathf.Clamp01(u), 0.85f) * Mathf.Lerp(0.7f, 1f, Mathf.Clamp01(u * 5f));
        static float Diamond(float u) => u < 0.55f ? Mathf.Lerp(0.15f, 1f, u / 0.55f) : (1f - u) / 0.45f;

        // `count` leaves round `root`, `length` long, the first `petiole` of each a thin stalk; `breadth`
        // the blade's half-width / length; rising at `elev0`..`elev1` radians and arching over by `arch`
        static void AddLeafRosette(Builder b, System.Random rng, Vector3 root, int count, float length, float petiole, float breadth,
                                   float elev0, float elev1, float arch, float ruffle, float waves, System.Func<float, float> outline,
                                   System.Func<float, Color> colour, Color back, int rows = 10)
        {
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < count; i++)
            {
                float a = spin + i * 2.39996f + Range(rng, -0.2f, 0.2f); // spiralling, the golden angle apart
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                float young = (float)i / count; // the later leaves are the inner, younger, more upright ones
                float elev = Mathf.Lerp(elev0, elev1, Mathf.Lerp(young, Range(rng, 0f, 1f), 0.5f));
                float len = length * Range(rng, 0.7f, 1.1f) * Mathf.Lerp(1f, 0.75f, young);
                float wid = breadth * len * Range(rng, 0.8f, 1.2f);
                var dir = outward * Mathf.Cos(elev) + Vector3.up * Mathf.Sin(elev);
                var spine = Spine(rng, root, dir, len, rows, (outward * 0.6f - Vector3.up) * arch * Range(rng, 0.6f, 1.4f), 0.2f);
                float stalk = Mathf.Max(0.012f * len, petiole > 0f ? 0f : 0.3f * wid);
                var half = Halves(spine, Quaternion.AngleAxis(Range(rng, -20f, 20f), dir) * Vector3.Cross(Vector3.up, outward), Range(rng, -0.4f, 0.4f),
                                  t => t <= petiole ? stalk : Mathf.Max(stalk * (1f - t), wid * outline((t - petiole) / (1f - petiole))));
                float shade = Range(rng, 0.9f, 1.08f), tone = Range(rng, -0.15f, 0.15f);
                AddBlade(b, spine, half, t => colour(Mathf.Clamp01(t + tone)) * shade, back, 3, ruffle, waves * len / length, 0.25f, Range(rng, 0f, 6.3f));
            }
        }

        // Cryptocoryne's flower: a slender pale tube rising from the rosette, opening at the top into a
        // twisted trumpet, yellow in the throat, the limb dark red drawn out into a curling tail
        static void AddSpathe(Builder b, System.Random rng, Vector3 root, float length)
        {
            float h = length * Range(rng, 0.65f, 0.9f);
            var lean = Jitter(rng, 0.15f * h);
            var pts = new System.Collections.Generic.List<Vector3>();
            var radii = new System.Collections.Generic.List<float>();
            for (int k = 0; k <= 5; k++)
            {
                float t = k / 5f;
                pts.Add(root + Vector3.up * h * t + lean * t * t);
                radii.Add(length * Mathf.Lerp(0.022f, 0.016f, t));
            }
            SmoothTube(b, pts, radii, Gradient(new Color(0.62f, 0.6f, 0.42f), new Color(0.72f, 0.62f, 0.44f), pts.Count), false, 6);
            var top = pts[5];
            var up = (pts[5] - pts[4]).normalized;
            var away = lean.sqrMagnitude > 1e-12f ? lean.normalized : Vector3.right;
            var spine = Spine(rng, top, up + away * 0.4f, length * 0.42f, 8, away * 1.2f - Vector3.up * 1.6f, 0.2f);
            var half = Halves(spine, Vector3.Cross(up, away), Range(rng, 2.5f, 3.5f) * (rng.NextDouble() < 0.5 ? -1f : 1f),
                              t => length * (t < 0.3f ? Mathf.Lerp(0.024f, 0.1f, t / 0.3f) : 0.1f * Mathf.Pow(1f - (t - 0.3f) / 0.7f, 1.2f)));
            AddBlade(b, spine, half, t => Color.Lerp(SpatheThroat, SpatheLimb, Mathf.Clamp01(t * 4f)), new Color(0.8f, 0.7f, 0.65f), 3, 0.35f, 2f, -0.8f);
        }

        // Trapa: a stem from the mud, crowned by a flat rosette of toothed, diamond-shaped leaves on
        // stalks swollen into floats
        static void AddTrapa(Builder b, System.Random rng, Vector3 root, float s, Color c)
        {
            var top = root + new Vector3(Range(rng, -0.05f, 0.05f), Range(rng, 0.45f, 0.6f), Range(rng, -0.05f, 0.05f)) * s;
            AddLimb(b, root, top, 0.012f * s, 0.009f * s, c * 0.6f);
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0, n = rng.Next(10, 15); i < n; i++)
            {
                float a = spin + i * 2.39996f, young = (float)i / n;
                var outward = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                float len = s * Range(rng, 0.3f, 0.38f) * Mathf.Lerp(1f, 0.6f, young);
                var dir = outward + Vector3.up * Range(rng, 0.05f, 0.2f);
                var spine = Spine(rng, top, dir, len, 6, -Vector3.up * 0.15f, 0.1f);
                Bead(b, Vector3.Lerp(spine[1], spine[2], 0.5f), new Vector3(0.022f, 0.04f, 0.022f) * s, c * 0.85f, spine[2] - spine[1]); // the float
                float wid = len * 0.42f;
                var half = Halves(spine, Vector3.Cross(Vector3.up, outward), 0f, t => t < 0.35f ? 0.012f * len : wid * Diamond((t - 0.35f) / 0.65f));
                var tip = Shade(rng, c * 1.05f, 0.05f);
                AddBlade(b, spine, half, c * 0.8f, tip, new Color(0.75f, 0.6f, 0.55f), 3, 0.12f, 3f, 0.15f);
            }
        }
    }
}
