using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Karst tiles, in ten forms picked by the country they stand in:
    //   tower forest (fenglin, Guilin): tall lone towers out of a flat green valley, pools at their feet,
    //     now and then a natural arch
    //   peak cluster (fengcong): steep cones rising from one shared forested pedestal, with sinkhole
    //     pools in the hollows between them
    //   stone forest (Shilin, Tsingy): crowds of thin grey blades and pinnacles
    //   haystack hills (Chocolate Hills, mogotes): rounded grassy domes, brown where it is drier
    //   tiankeng / cenote: a forested limestone plateau broken by a great collapse pit, jungle or
    //     blue water at its bottom
    //   drowned towers (Ha Long Bay): towers rising sheer out of the sea, undercut at the waterline
    // and, mostly in hill country:
    //   cave hill: a great cliffed range with one dark cave mouth at its foot, a stream coming out of it
    //   pierced hill (Moon Hill, Chuanyan): a thin tower with a window right through it, sometimes
    //     a great natural bridge between two towers
    //   cave doline: a collapse pit with a cave mouth opening at the foot of its wall
    //   great stone forest (Shilin): dense groves of tall fluted blades split by narrow corridors
    //     along the rock's joints, a pool among them
    // Towers are fluted, undercut at the foot and stepped into ledges; their bare rock is streaked
    // black and ochre where water runs down it, and its ledges and top carry the plants of the
    // tile's climate (SetKarstClimate).
    public static partial class MapFeatureMeshes
    {
        static readonly Color Limestone     = new(0.66f, 0.66f, 0.62f);
        static readonly Color LimestonePale = new(0.80f, 0.79f, 0.74f);
        static readonly Color KarstStain    = new(0.24f, 0.25f, 0.27f);
        static readonly Color KarstOchre    = new(0.72f, 0.55f, 0.38f);
        // The plants on the rock and the valley floor follow the tile's climate (SetKarstClimate):
        // jungle where it is warm and wet, sparse olive and tan scrub where it is dry, dark conifers
        // and bare rock where it is cold
        static readonly Color[] WetJungle =
        {
            new(0.20f, 0.40f, 0.16f), new(0.26f, 0.46f, 0.18f), new(0.15f, 0.32f, 0.14f), new(0.33f, 0.50f, 0.22f),
        };
        static readonly Color[] DryScrub =
        {
            new(0.44f, 0.43f, 0.25f), new(0.55f, 0.49f, 0.30f), new(0.36f, 0.37f, 0.22f), new(0.60f, 0.53f, 0.34f),
        };
        static readonly Color[] ColdConifer =
        {
            new(0.12f, 0.22f, 0.17f), new(0.16f, 0.26f, 0.19f), new(0.10f, 0.18f, 0.15f), new(0.30f, 0.33f, 0.27f),
        };
        static readonly Color KarstSnow = new(0.92f, 0.94f, 0.97f);
        static Color[] KarstJungle = (Color[])WetJungle.Clone(); // this tile's plant colours
        static Color HillGrass = new(0.46f, 0.58f, 0.26f);
        static float plantShare = 1f; // 1 lush .. near 0 bare rock
        static float coldness;         // 0 warm .. 1 cold: conifer shapes
        static bool snowTops;          // snow on the flat tops and ledges
        static Color? groundTint;      // the tile's own ground colour, which the floor goes over to at its rim

        // Sets the plants for the tile being built. wet: effective moisture 0..1; cold 0..1; tint:
        // the tile's own ground colour, which dry and cold plants take some of
        static void SetKarstClimate(TerrainKind kind, float wet, float cold, Color? tint)
        {
            float lush = Mathf.InverseLerp(0.3f, 0.75f, wet);
            if (kind == TerrainKind.Rainforest) lush = Mathf.Max(lush, 0.9f);
            if (kind is TerrainKind.Savanna or TerrainKind.Steppe) lush = Mathf.Min(lush, 0.45f);
            if (kind is TerrainKind.Desert or TerrainKind.Barren) lush = Mathf.Min(lush, 0.12f);
            if (kind is TerrainKind.Tundra or TerrainKind.IceSheet) cold = Mathf.Max(cold, 0.85f);
            coldness = Mathf.Clamp01(cold);
            plantShare = Mathf.Lerp(0.2f, 1f, lush) * (1f - 0.55f * coldness);
            snowTops = coldness > 0.6f;
            groundTint = tint;
            for (int i = 0; i < KarstJungle.Length; i++)
            {
                var c = Color.Lerp(WetJungle[i], DryScrub[i], 1f - lush);
                c = Color.Lerp(c, ColdConifer[i], coldness);
                if (tint is Color t) c = Color.Lerp(c, t, 0.3f * Mathf.Max(1f - lush, coldness)); // the tile's own ground colour
                c.a = 1f;
                KarstJungle[i] = c;
            }
            HillGrass = Color.Lerp(Color.Lerp(new Color(0.46f, 0.58f, 0.26f), new Color(0.62f, 0.55f, 0.34f), 1f - lush), new Color(0.45f, 0.48f, 0.4f), coldness);
            HillGrass.a = 1f;
        }

        // A tree or shrub, as the climate allows: fewer where it is dry or cold, conifer-narrow where cold
        static void AddPlant(Builder b, System.Random rng, Vector3 at, float r, float squash, int detail)
        {
            if (rng.NextDouble() > plantShare) return;
            if (coldness > 0.5f) { AddBlob(b, rng, at + Vector3.up * r * 0.6f, r * 0.6f, 2.2f, detail, JungleClump(rng)); return; }
            AddBlob(b, rng, at, r * Mathf.Lerp(0.7f, 1f, plantShare), squash, detail, JungleClump(rng));
        }
        static readonly Color HillBrown = new(0.54f, 0.41f, 0.24f);
        static readonly Color CenoteBlue = new(0.16f, 0.60f, 0.66f);

        public enum KarstForm { TowerForest, PeakCluster, StoneForest, Haystacks, Sinkhole, Drowned, CaveHill, PiercedHill, CaveDoline, GrandStoneForest }

        // atSea: a shallow sea tile (its surface at y = 0, ground the sea floor). moisture 0..1.
        // kind: the tile's ground (hill karst is mostly caves and great stone forests). form: this one, not a random one.
        // cold 0..1 and wet (effective moisture; NaN: moisture) set the plants (SetKarstClimate); tint: the tile's ground colour.
        public static Mesh CreateKarst(System.Random rng, float size, System.Func<Vector2, float> ground, bool atSea = false, float moisture = 0.7f,
                                       TerrainKind kind = TerrainKind.Plain, KarstForm? form = null, float cold = 0f, float wet = float.NaN, Color? tint = null)
        {
            SetKarstClimate(kind, float.IsNaN(wet) ? moisture : wet, cold, tint);
            var b = new Builder();
            var f = form ?? (atSea ? KarstForm.Drowned : PickKarstForm(rng, moisture, kind));
            switch (f)
            {
                case KarstForm.TowerForest:      AddTowerForest(b, rng, size, ground); break;
                case KarstForm.PeakCluster:      AddPeakCluster(b, rng, size, ground); break;
                case KarstForm.StoneForest:      AddStoneForest(b, rng, size, ground); break;
                case KarstForm.Haystacks:        AddHaystacks(b, rng, size, ground, moisture); break;
                case KarstForm.Sinkhole:         AddSinkhole(b, rng, size, ground); break;
                case KarstForm.CaveHill:         AddCaveHill(b, rng, size, ground); break;
                case KarstForm.PiercedHill:      AddPiercedHill(b, rng, size, ground); break;
                case KarstForm.CaveDoline:       AddSinkhole(b, rng, size, ground, true); break;
                case KarstForm.GrandStoneForest: AddGrandStoneForest(b, rng, size, ground); break;
                default:                         AddDrownedTowers(b, rng, size, ground); break;
            }
            return b.ToMesh("Karst" + f);
        }

        static KarstForm PickKarstForm(System.Random rng, float moisture, TerrainKind kind)
        {
            bool wet = moisture > 0.68f;
            // weights in KarstForm order (no drowned towers on land). Wet country: towers, cones and
            // great pits under jungle; drier: grassy domes and bare stone forests. Hill country is
            // where the caves open and the great stone forests stand.
            float[] w = kind == TerrainKind.Hill
                ? wet ? new[] { 0.05f, 0.06f, 0f, 0f, 0.04f, 0f, 0.3f, 0.18f, 0.17f, 0.2f }
                      : new[] { 0.03f, 0.05f, 0.04f, 0.06f, 0f, 0f, 0.24f, 0.13f, 0.12f, 0.33f }
                : wet ? new[] { 0.3f, 0.24f, 0.08f, 0.05f, 0.18f, 0f, 0.06f, 0.06f, 0.03f, 0f }
                      : new[] { 0.18f, 0.1f, 0.2f, 0.28f, 0.08f, 0f, 0.04f, 0.04f, 0f, 0.08f };
            float r = (float)rng.NextDouble() * System.Linq.Enumerable.Sum(w), sum = 0f;
            for (int i = 0; i < w.Length; i++) { sum += w[i]; if (r < sum) return (KarstForm)i; }
            return KarstForm.TowerForest;
        }

        // ---- Towers

        sealed class Spire
        {
            public float radius, height;
            public float notch = 0.12f, notchAt = 0.05f; // undercut (fraction of radius) and where (0..1 up the tower)
            public float taper = 0.7f;                   // radius at the top / at the foot, before the top rounds over
            public float dome = 0.3f;                    // share of the height that rounds over into the top
            public bool sharp;                           // ends in a point instead of a dome
            public int flutes = 7; public float flute = 0.08f; // vertical solution grooves
            public int ledges = 2;                       // steps where the tower narrows: jungle grows on them
            public float lean = 0.05f, stretch = 1f;     // lean (fraction of the height), blade-like elongation
            public float stretchAngle = float.NaN;       // the way it is elongated (as Cave.angle); NaN: any way
            public float cover = 0.55f;                  // faces flatter than this (normal.y) are green
            public float stains = 1f;
            public float pale = 1f;                      // how far the open faces bleach toward pale grey-white
            public float grooveStain;                    // weathering dark in the flutes' grooves only (Shilin)
            public float jungle = 1f;                    // how many leaf clumps sit on ledges and top
            public Color rock = Limestone;
            public int sides = 18, rings = 16;
            public List<Cave> caves;                     // mouths cut into it
        }

        // A cave mouth cut into a tower: an arched opening with a dark passage running in behind it
        sealed class Cave
        {
            public float angle;          // the way it faces, as the tower's sides (0 = +z, π = -z: toward the camera)
            public float halfWidth;      // metres either side of its middle
            public float bottom, top;    // floor and crown, 0..1 up the tower
            public float depth = 0.7f;   // how far in a blind cave runs, share of the radius
            public bool through;         // runs right through to a second mouth opposite: a window (Moon Hill)
            public bool drips = true;    // stalactites hanging in the mouth
            public bool round;           // an oval window rather than an arch on a flat floor
            public float fall;           // a window's far mouth this much lower (0..1 of the height), so it is seen through from above
            // set by AddSpire: the middle of the floor at the mouth, and the way out
            public Vector3 sill, outward;
        }

        static float Sq(float x) => x * x;

        // Lowest ground under a footprint, so a tower never floats on a slope. Its base ring reaches past
        // r where the face wobbles, bulges and stretches (AddSpire, up to ~1.35 r), so that is sampled too
        static float FootY(System.Func<Vector2, float> ground, Vector2 at, float r)
        {
            float y = ground(at);
            for (int i = 0; i < 6; i++)
            {
                var d = new Vector2(Mathf.Sin(i * 1.0472f), Mathf.Cos(i * 1.0472f));
                y = Mathf.Min(y, Mathf.Min(ground(at + d * r), ground(at + d * r * 1.35f)));
            }
            return y;
        }

        // The outline of a cave mouth, counter-clockwise from the middle of its floor: x -1..1 across,
        // y 0 at the floor to 1 at the crown. A flat floor, steep jambs and a ragged vault; round: an
        // oval window
        static List<Vector2> MouthOutline(System.Random rng, bool round = false)
        {
            float seed = Range(rng, 0f, 100f);
            if (round)
            {
                var w = new List<Vector2>();
                for (int j = 0; j < 16; j++)
                {
                    float th = -Mathf.PI * 0.5f + j * Mathf.PI * 2f / 16f, rag = 1f + 0.1f * (Mathf.PerlinNoise(seed, j * 0.6f) - 0.5f);
                    w.Add(new Vector2(Mathf.Cos(th) * rag, 0.5f + 0.5f * Mathf.Sin(th) * rag));
                }
                return w;
            }
            var o = new List<Vector2> { new(0f, 0f), new(0.5f, 0f), new(1f, 0f) };
            const int J = 12;
            for (int j = 1; j < J; j++)
            {
                float th = j * Mathf.PI / J, c = Mathf.Cos(th);
                float rag = 1f + 0.16f * (Mathf.PerlinNoise(seed, j * 0.7f) - 0.5f);
                o.Add(new Vector2(Mathf.Sign(c) * Mathf.Pow(Mathf.Abs(c), 0.65f), Mathf.Pow(Mathf.Sin(th), 0.7f) * rag));
            }
            o.Add(new Vector2(-1f, 0f)); o.Add(new Vector2(-0.5f, 0f));
            return o;
        }

        // Zips the gap between two closed loops round a common middle (both given with their points'
        // coordinates in one plane, any winding) into triangles
        static void Zip(Builder b, List<(Vector3 p, Vector2 uv)> outer, List<(Vector3 p, Vector2 uv)> inner, Vector2 mid,
                        System.Func<Vector3, Color> paint, Vector3 inside)
        {
            List<(Vector3 p, float th)> Prep(List<(Vector3 p, Vector2 uv)> loop)
            {
                float area = 0f;
                for (int i = 0; i < loop.Count; i++) { var u0 = loop[i].uv; var u1 = loop[(i + 1) % loop.Count].uv; area += u0.x * u1.y - u1.x * u0.y; }
                var l = loop.ConvertAll(v =>
                {
                    float th = Mathf.Atan2(v.uv.y - mid.y, v.uv.x - mid.x);
                    return (v.p, th < 0f ? th + Mathf.PI * 2f : th);
                });
                if (area < 0f) l.Reverse();
                int first = 0;
                for (int i = 1; i < l.Count; i++) if (l[i].Item2 < l[first].Item2) first = i;
                var r = new List<(Vector3, float)>();
                for (int i = 0; i < l.Count; i++) r.Add(l[(first + i) % l.Count]);
                return r;
            }
            var o = Prep(outer); var n = Prep(inner);
            float Th(List<(Vector3 p, float th)> l, int i) => i < l.Count ? l[i].th : l[0].th + Mathf.PI * 2f;
            int a = 0, c = 0;
            while (a < o.Count || c < n.Count)
            {
                var p0 = o[a % o.Count].p; var q0 = n[c % n.Count].p;
                if (c >= n.Count || (a < o.Count && Th(o, a + 1) < Th(n, c + 1)))
                {
                    var p1 = o[(a + 1) % o.Count].p;
                    b.AddTri(p0, p1, q0, paint((p0 + p1 + q0) / 3f), inside, 0.3f);
                    a++;
                }
                else
                {
                    var q1 = n[(c + 1) % n.Count].p;
                    b.AddTri(p0, q1, q0, paint((p0 + q1 + q0) / 3f), inside, 0.3f);
                    c++;
                }
            }
        }

        // A thin stalactite hanging from `root`
        static void AddDrip(Builder b, Vector3 root, float len, float r, Color col)
        {
            const int S = 5;
            var tip = root - Vector3.up * len;
            for (int i = 0; i < S; i++)
            {
                float a0 = i * Mathf.PI * 2f / S, a1 = (i + 1) * Mathf.PI * 2f / S;
                var p0 = root + new Vector3(Mathf.Sin(a0), 0f, Mathf.Cos(a0)) * r;
                var p1 = root + new Vector3(Mathf.Sin(a1), 0f, Mathf.Cos(a1)) * r;
                b.AddTri(p0, p1, tip, col, root - Vector3.up * len * 0.3f);
            }
        }

        static void AddSpire(Builder b, System.Random rng, float size, Vector2 at, float footY, Spire s)
        {
            int S = s.sides, K = s.rings;
            float seed = Range(rng, 0f, 100f);
            float leanA = Range(rng, 0f, Mathf.PI * 2f), stretchA = float.IsNaN(s.stretchAngle) ? Range(rng, 0f, Mathf.PI) : s.stretchAngle;
            var leanDir = new Vector3(Mathf.Sin(leanA), 0f, Mathf.Cos(leanA));
            var axis = new Vector2(Mathf.Sin(stretchA), Mathf.Cos(stretchA));

            // ledges: soft shelves where the tower narrows, deepest on one side and fading round it, so
            // it steps in like a weathered tower rather than a stack of drums; jungle grows on them
            var ledges = new List<(float at, float by, float dir)>();
            for (int l = 0; l < s.ledges; l++) ledges.Add((Range(rng, 0.25f, 0.72f), Range(rng, 0.78f, 0.9f), Range(rng, 0f, Mathf.PI * 2f)));
            // rings crowd toward the top, where the profile rounds over
            var ty = new float[K + 1];
            for (int k = 0; k <= K; k++) ty[k] = 1f - Mathf.Pow(1f - k / (float)K, 1.35f);

            // haystack profile: steep flanks rounding smoothly into the top (1 - t^e)^½, the rounder the
            // bigger `dome`; a pointed spire goes straight in to its tip
            float e = s.dome < 0.15f ? Mathf.Lerp(10f, 5f, s.dome / 0.15f) // a table top on sheer walls
                                     : Mathf.Lerp(5f, 1.6f, Mathf.InverseLerp(0.15f, 0.55f, s.dome));
            float Profile(float t, float a)
            {
                float body  = Mathf.Lerp(1f, s.taper, t);
                float notch = 1f - s.notch * Mathf.Exp(-Sq((t - s.notchAt) / 0.06f));
                float cap;
                if (s.sharp)
                {
                    float d0 = 1f - s.dome;
                    cap = t > d0 ? 1f - (t - d0) / s.dome : 1f;
                }
                else cap = Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(t, e)));
                float narrow = 1f;
                foreach (var (lt, by, dir) in ledges)
                {
                    float side = Mathf.Clamp01(0.45f + 0.75f * Mathf.Cos(a - dir));
                    narrow *= Mathf.Lerp(1f, by, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(lt - 0.03f, lt + 0.05f, t)) * side);
                }
                return body * notch * narrow * Mathf.Max(cap, 0.05f);
            }
            Vector3 Mid(float t) => new Vector3(at.x, footY + t * s.height, at.y) + leanDir * s.lean * s.height * t * t;
            // the face at height t (0..1) and angle a round the tower
            Vector3 Surf(float t, float a)
            {
                float twist = Mathf.PerlinNoise(seed, t * 2f) * 2f;
                var dir = new Vector2(Mathf.Sin(a), Mathf.Cos(a));
                dir += axis * Vector2.Dot(dir, axis) * (s.stretch - 1f);
                float wob = 1f + 0.36f * (Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.3f + t * 0.9f, seed + Mathf.Sin(a) * 1.3f) - 0.5f);
                // bulges and overhangs up the face
                float bulge = s.sharp ? 1f : 1f + 0.22f * (Mathf.PerlinNoise(seed * 1.3f + Mathf.Cos(a) * 1.8f, seed + Mathf.Sin(a) * 1.8f + t * 3.5f) - 0.5f);
                float fl = 1f - s.flute * Mathf.Pow(0.5f + 0.5f * Mathf.Cos(a * s.flutes + twist), 3f);
                return Mid(t) + new Vector3(dir.x, 0f, dir.y) * (s.radius * Profile(t, a) * wob * bulge * fl);
            }

            var g = new Vector3[K + 1, S];
            var mid = new Vector3[K + 1];
            for (int k = 0; k <= K; k++)
            {
                mid[k] = Mid(ty[k]);
                for (int i = 0; i < S; i++)
                {
                    float jy = k > 0 && k < K ? Range(rng, -0.25f, 0.25f) * (ty[k] - ty[k - 1]) * s.height : 0f;
                    g[k, i] = Surf(ty[k], i * Mathf.PI * 2f / S) + Vector3.up * jy;
                }
            }
            // the base ring is sunk well into the ground, so the foot never shows a seam or a floating lip
            // where the floor or a slope runs up against it (the visible tower above is unchanged)
            for (int i = 0; i < S; i++) g[0, i].y -= 0.045f * size;

            Color Green() => Shade(rng, KarstJungle[rng.Next(KarstJungle.Length)], 0.08f);
            Color Rock(int i, float t)
            {
                float streak = Mathf.PerlinNoise(seed + i * 0.83f, t * 1.3f + seed * 0.3f);
                // grey-white limestone: pale on the open faces, a few dark and ochre streaks where water runs
                var c = Color.Lerp(s.rock, LimestonePale, (0.45f + Mathf.PerlinNoise(seed * 0.5f + i * 0.4f, t * 3f) * 0.5f) * s.pale);
                if (streak > 0.64f) c = Color.Lerp(c, KarstStain, Mathf.InverseLerp(0.64f, 0.88f, streak) * 0.55f * s.stains);
                else if (streak < 0.3f) c = Color.Lerp(c, KarstOchre, Mathf.InverseLerp(0.3f, 0.1f, streak) * 0.45f * s.stains);
                if (t < s.notchAt + 0.05f) c *= 0.8f; // wet and shaded in the undercut
                return c * Range(rng, 0.95f, 1.05f);
            }

            // cave mouths: the faces over each are left out, the mouth's arch is zipped to the hole's
            // edge and a passage runs in from it, darker the deeper it goes
            var hole = new bool[K, S];
            float step = Mathf.PI * 2f / S;
            if (s.caves != null)
                foreach (var cv in s.caves)
                {
                    var outline = MouthOutline(rng, cv.round);
                    float tm = (cv.bottom + cv.top) * 0.5f;
                    // its half-width in radians round the tower here
                    float Span(float ang) => cv.halfWidth * 0.02f / Mathf.Max(1e-4f, (Surf(tm, ang + 0.01f) - Surf(tm, ang - 0.01f)).magnitude);
                    List<(Vector3 p, Vector2 uv)> Mouth(float ang, float w, bool mirror, float lo, float hi, out List<(Vector3 p, Vector2 uv)> rim)
                    {
                        // the arch, on the face
                        var arch = outline.ConvertAll(o => (Surf(lo + o.y * (hi - lo), ang + (mirror ? -o.x : o.x) * w), mirror ? new Vector2(-o.x, o.y) : o));
                        // the hole's edge round it: the grid's vertices
                        int iL = Mathf.FloorToInt((ang - w * 1.15f) / step), iR = Mathf.CeilToInt((ang + w * 1.15f) / step);
                        int kB = 0, kT = K - 1;
                        while (kB + 1 < K && ty[kB + 1] < lo) kB++;
                        float crown = hi + (hi - lo) * 0.12f;
                        for (int k = 1; k < K; k++) if (ty[k] > crown) { kT = k; break; }
                        int W(int i) => ((i % S) + S) % S;
                        Vector2 Uv(int k, int i) => new((i * step - ang) / w, (ty[k] - lo) / (hi - lo));
                        rim = new List<(Vector3 p, Vector2 uv)>();
                        for (int i = iL; i < iR; i++) rim.Add((g[kB, W(i)], Uv(kB, i)));
                        for (int k = kB; k < kT; k++) rim.Add((g[k, W(iR)], Uv(k, iR)));
                        for (int i = iR; i > iL; i--) rim.Add((g[kT, W(i)], Uv(kT, i)));
                        for (int k = kT; k > kB; k--) rim.Add((g[k, W(iL)], Uv(k, iL)));
                        for (int k = kB; k < kT; k++) for (int i = iL; i < iR; i++) hole[k, W(i)] = true;
                        return arch;
                    }
                    Color Lip(Vector3 p) => Rock(0, (p.y - footY) / s.height) * 0.82f; // shaded round the mouth

                    float wA = Span(cv.angle);
                    var archA = Mouth(cv.angle, wA, false, cv.bottom, cv.top, out var rimA);
                    Zip(b, rimA, archA, new Vector2(0f, 0.45f), Lip, Mid(tm));
                    var floorA = archA[0].p;
                    var axisA = Mid(cv.bottom);
                    cv.outward = new Vector3(floorA.x - axisA.x, 0f, floorA.z - axisA.z).normalized;
                    cv.sill = archA[0].p;

                    // the passage: rings of the arch, in from the mouth
                    var rings = new List<List<Vector3>> { archA.ConvertAll(v => v.p) };
                    var shade = new List<float> { 0.55f };
                    var centreA = Vector3.zero; foreach (var v in archA) centreA += v.p; centreA /= archA.Count;
                    if (cv.through)
                    {
                        float wB = cv.halfWidth * 0.02f / Mathf.Max(1e-4f, (Surf(tm - cv.fall, cv.angle + Mathf.PI + 0.01f) - Surf(tm - cv.fall, cv.angle + Mathf.PI - 0.01f)).magnitude);
                        var archB = Mouth(cv.angle + Mathf.PI, wB, true, cv.bottom - cv.fall, cv.top - cv.fall, out var rimB);
                        Zip(b, rimB, archB, new Vector2(0f, 0.45f), Lip, Mid(tm));
                        const int D = 5;
                        var centreB = Vector3.zero; foreach (var v in archB) centreB += v.p; centreB /= archB.Count;
                        for (int d = 1; d < D; d++)
                        {
                            float f = d / (float)D, swell = 1f + 0.12f * Mathf.Sin(f * Mathf.PI);
                            var c = Vector3.Lerp(centreA, centreB, f);
                            var ring = new List<Vector3>();
                            for (int u = 0; u < archA.Count; u++) ring.Add(c + (Vector3.Lerp(archA[u].p, archB[u].p, f) - c) * swell);
                            rings.Add(ring); shade.Add(Mathf.Lerp(0.55f, 0.35f, Mathf.Sin(f * Mathf.PI))); // daylight from both ends
                        }
                        rings.Add(archB.ConvertAll(v => v.p)); shade.Add(0.55f);
                    }
                    else
                    {
                        const int D = 4;
                        float run = cv.depth * s.radius;
                        for (int d = 1; d <= D; d++)
                        {
                            float f = d / (float)D, swell = (1f + 0.2f * Mathf.Sin(f * Mathf.PI)) * (1f - 0.55f * f * f);
                            // a cave high in a cliff slopes down into the dark; one at the foot runs level
                            // (sloping down it would go under the tile's ground, which would show inside)
                            float slope = cv.bottom > 0.25f ? 0.35f : 0f;
                            var c = centreA - cv.outward * run * f - Vector3.up * slope * (cv.top - cv.bottom) * s.height * f;
                            var ring = new List<Vector3>();
                            for (int u = 0; u < archA.Count; u++) ring.Add(c + (archA[u].p - centreA) * swell);
                            rings.Add(ring); shade.Add(Mathf.Lerp(0.32f, 0.03f, Mathf.Sqrt(f)));
                        }
                    }
                    for (int d = 0; d + 1 < rings.Count; d++)
                    {
                        var r0 = rings[d]; var r1 = rings[d + 1];
                        var c0 = Vector3.zero; foreach (var v in r0) c0 += v; c0 /= r0.Count;
                        for (int u = 0; u < r0.Count; u++)
                        {
                            int w = (u + 1) % r0.Count;
                            var col = Color.Lerp(CaveDark, s.rock * 0.8f, (shade[d] + shade[d + 1]) * 0.5f) * Range(rng, 0.9f, 1.1f);
                            var m = (r0[u] + r0[w] + r1[u] + r1[w]) * 0.25f;
                            var away = m * 2f - c0; // faces turned in, toward the passage's middle
                            b.AddTri(r0[u], r0[w], r1[w], col, away, 0.35f);
                            b.AddTri(r0[u], r1[w], r1[u], col, away, 0.35f);
                        }
                    }
                    if (!cv.through) // the dark end
                    {
                        var last = rings[rings.Count - 1];
                        var end = Vector3.zero; foreach (var v in last) end += v; end /= last.Count;
                        end -= cv.outward * 0.05f * s.radius;
                        for (int u = 0; u < last.Count; u++) b.AddTri(last[u], last[(u + 1) % last.Count], end, CaveDark, end + cv.outward);
                    }
                    if (cv.drips) // stalactites under the vault, just inside
                    {
                        float hgt = (cv.top - cv.bottom) * s.height;
                        for (int n = rng.Next(5, 9); n > 0; n--)
                        {
                            float x = Range(rng, -0.75f, 0.75f);
                            float yTop = Mathf.Pow(1f - Mathf.Pow(Mathf.Abs(x), 1.6f), 0.7f) * 0.92f;
                            var root = Surf(cv.bottom + yTop * (cv.top - cv.bottom), cv.angle + x * wA) - cv.outward * Range(rng, 0.02f, 0.08f) * s.radius;
                            AddDrip(b, root, hgt * Range(rng, 0.08f, 0.22f), hgt * Range(rng, 0.02f, 0.035f), s.rock * Range(rng, 0.55f, 0.75f));
                        }
                    }
                    if (s.jungle > 0f) // creepers hanging over the lintel
                        for (int n = rng.Next(3, 6); n > 0; n--)
                        {
                            float x = Range(rng, -0.9f, 0.9f);
                            var p = Surf(cv.top + (cv.top - cv.bottom) * Range(rng, 0.04f, 0.14f), cv.angle + x * wA) + cv.outward * 0.01f * size;
                            AddPlant(b, rng, p, (cv.top - cv.bottom) * s.height * Range(rng, 0.08f, 0.13f), 1.4f, 1);
                        }
                }

            var spots = new List<(Vector3 p, Vector3 n)>();
            for (int k = 0; k < K; k++)
            for (int i = 0; i < S; i++)
            {
                if (hole[k, i]) continue;
                int j = (i + 1) % S;
                Vector3 p0 = g[k, i], p1 = g[k, j], p2 = g[k + 1, j], p3 = g[k + 1, i];
                var inside = (mid[k] + mid[k + 1]) * 0.5f;
                var c = (p0 + p1 + p2 + p3) * 0.25f;
                var nrm = Vector3.Cross(p1 - p0, p3 - p0).normalized;
                if (Vector3.Dot(nrm, c - inside) < 0f) nrm = -nrm;
                float t = (ty[k] + ty[k + 1]) * 0.5f;
                // the climate thins the green: a full cap and creepers where it is wet, patches of scrub
                // where it is dry or cold, snow on the flat tops where it is cold
                bool top   = !s.sharp && s.jungle > 0f && nrm.y > 0.25f && t > 1f - s.dome * (0.45f + 0.6f * Mathf.PerlinNoise(seed + i * 0.7f, 3.1f)) // a ragged edge to the green cap
                          && Mathf.PerlinNoise(seed + i * 1.3f, t * 4f) < plantShare + 0.2f;
                bool vines = nrm.y > -0.1f && t > 0.15f && Mathf.PerlinNoise(seed * 1.7f + i * 1.9f, t * 5f) > 0.68f && plantShare > 0.55f;
                bool snow  = snowTops && nrm.y > 0.5f && t > 0.4f;
                bool green = !snow && (nrm.y > Mathf.Lerp(0.97f, s.cover, plantShare) || top || (vines && s.cover < 0.8f));
                var col = snow ? KarstSnow * Range(rng, 0.96f, 1.02f) : green ? Green() : Rock(i, t);
                if (!green && s.grooveStain > 0f) // the grooves hold the damp and darken; the ribs stay pale
                {
                    float am = (i + 0.5f) * Mathf.PI * 2f / S;
                    float groove = Mathf.Pow(0.5f + 0.5f * Mathf.Cos(am * s.flutes + Mathf.PerlinNoise(seed, t * 2f) * 2f), 3f);
                    col = Color.Lerp(col, KarstStain, groove * s.grooveStain * (0.6f + 0.4f * t));
                }
                col.a = 1f; // well clear of the shader's alpha marks (leaves, horn, membranes)
                b.AddTri(p0, p1, p2, col, inside, 0.3f);
                b.AddTri(p0, p2, p3, col, inside, 0.3f);
                if (green && nrm.y > 0.3f) spots.Add((c, nrm));
            }
            // close the top
            var apex = mid[K] + Vector3.up * (s.sharp ? 0.02f : 0.004f) * s.height;
            var capCol = s.sharp || plantShare < 0.35f ? Rock(0, 1f) : Green();
            if (snowTops && !s.sharp) capCol = KarstSnow;
            for (int i = 0; i < S; i++) b.AddTri(g[K, i], g[K, (i + 1) % S], apex, capCol, mid[K] - Vector3.up * 0.01f * s.height);

            // leaf clumps on the shelves and the top
            if (s.jungle <= 0f) return;
            float crown = Mathf.Min(s.radius, 0.1f * size); // on a great massif no bigger than a big tree's, more of them instead
            int clumps = spots.Count == 0 ? 0 : Mathf.RoundToInt(Mathf.Min(spots.Count, (4 + s.height / size * 22f) * s.jungle * Mathf.Sqrt(s.radius / crown)));
            for (int c = 0; c < clumps; c++)
            {
                var (p, nr) = spots[rng.Next(spots.Count)];
                float r = crown * Range(rng, 0.18f, 0.32f);
                AddPlant(b, rng, p + nr * r * 0.4f, r, 0.75f, 1);
            }
            if (!s.sharp) // a few crowns over the rounded top, sitting on it rather than heaped on the tip
                for (int c = Mathf.RoundToInt(rng.Next(2, 4) * s.radius / crown); c > 0; c--)
                {
                    int k = K - 1 - rng.Next(0, Mathf.Max(1, K / 5)), i = rng.Next(S);
                    var nr = (g[k, i] - mid[k]).normalized + Vector3.up;
                    AddPlant(b, rng, g[k, i] + nr.normalized * crown * 0.06f, crown * Range(rng, 0.2f, 0.3f), 0.7f, 1);
                }
        }

        // A natural arch from a to b (feet on the ground), its opening `height` high
        // (scale: thicker and wider, a great natural bridge)
        static void AddArch(Builder b, System.Random rng, float size, Vector3 a, Vector3 c, float height, float scale = 1f)
        {
            const int segs = 18;
            float width = size * Range(rng, 0.045f, 0.06f) * scale, thick = size * Range(rng, 0.03f, 0.04f) * scale;
            var span = c - a;
            var side = Vector3.Cross(Vector3.up, span).normalized;
            float seed = Range(rng, 0f, 100f);
            const int E = 8; // a rounded section, not a square beam
            var rings = new Vector3[segs + 1, E];
            var mids = new Vector3[segs + 1];
            for (int k = 0; k <= segs; k++)
            {
                float u = k / (float)segs, arc = Mathf.Sin(u * Mathf.PI);
                var m = a + span * u + Vector3.up * (height * arc);
                var tangent = (span + Vector3.up * (height * Mathf.PI * Mathf.Cos(u * Mathf.PI))).normalized;
                var outward = Vector3.Cross(tangent, side).normalized;
                if (outward.y < 0f) outward = -outward;
                float th = thick * (1f + 1.3f * (1f - arc)) * (0.85f + 0.3f * Mathf.PerlinNoise(seed, u * 4f));
                float w  = width * (1f + 0.6f * (1f - arc));
                if (k == 0 || k == segs) m -= Vector3.up * 0.03f * size; // the feet run into the ground
                mids[k] = m + outward * th * 0.5f;
                for (int e = 0; e < E; e++)
                {
                    float ang = (e + 0.5f) * Mathf.PI * 2f / E, wob = 0.9f + 0.2f * Mathf.PerlinNoise(seed + e * 1.1f, u * 5f);
                    rings[k, e] = mids[k] + side * (Mathf.Cos(ang) * w * 0.5f * wob) + outward * (Mathf.Sin(ang) * th * 0.5f * wob);
                }
            }
            for (int k = 0; k < segs; k++)
            for (int e = 0; e < E; e++)
            {
                int f = (e + 1) % E;
                Vector3 p0 = rings[k, e], p1 = rings[k, f], p2 = rings[k + 1, f], p3 = rings[k + 1, e];
                var inside = (mids[k] + mids[k + 1]) * 0.5f;
                var nrm = Vector3.Cross(p1 - p0, p3 - p0).normalized;
                if (Vector3.Dot(nrm, (p0 + p2) * 0.5f - inside) < 0f) nrm = -nrm;
                float streak = Mathf.PerlinNoise(seed + k * 0.6f, e * 1.3f);
                var col = nrm.y > 0.55f ? Shade(rng, KarstJungle[rng.Next(KarstJungle.Length)], 0.08f)
                        : Color.Lerp(Limestone, streak > 0.6f ? KarstStain : LimestonePale, Mathf.Abs(streak - 0.5f)) * Range(rng, 0.95f, 1.05f);
                b.AddTri(p0, p1, p2, col, inside, 0.4f);
                b.AddTri(p0, p2, p3, col, inside, 0.4f);
            }
            for (int k = 3; k < segs - 2; k += 3) // shrubs on the crest
                AddBlob(b, rng, mids[k] + Vector3.up * thick * 0.6f, thick * Range(rng, 0.5f, 0.8f), 0.7f, 1, Shade(rng, KarstJungle[rng.Next(KarstJungle.Length)], 0.08f));
        }

        // A smooth rounded hill (haystacks, islets)
        static void AddDome(Builder b, System.Random rng, float size, Vector2 at, float footY, float r, float h, Color low, Color high)
        {
            const int S = 18, K = 8;
            float seed = Range(rng, 0f, 100f);
            var g = new Vector3[K + 1, S];
            var center = new Vector3(at.x, footY, at.y);
            for (int k = 0; k <= K; k++)
            {
                float th = k / (float)K * Mathf.PI * 0.5f;
                float u = Mathf.Cos(th), y = h * Mathf.Pow(Mathf.Sin(th), 1.4f);
                for (int i = 0; i < S; i++)
                {
                    float a = i * Mathf.PI * 2f / S;
                    float wob = 1f + 0.18f * (Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.2f, seed + Mathf.Sin(a) * 1.2f + k * 0.15f) - 0.5f);
                    g[k, i] = center + new Vector3(Mathf.Sin(a) * u * r * wob, k == 0 ? -0.03f * size : y, Mathf.Cos(a) * u * r * wob);
                }
            }
            var apex = center + Vector3.up * h;
            Vector3 N(int k, int i)
            {
                if (k >= K) return Vector3.up;
                var across = g[k, (i + 1) % S] - g[k, (i + S - 1) % S];
                var up = g[Mathf.Min(k + 1, K), i] - g[Mathf.Max(k - 1, 0), i];
                var n = Vector3.Cross(up, across).normalized;
                return n.y < 0f ? -n : n;
            }
            Color C(int k) => Color.Lerp(low, high, k / (float)K) * (0.97f + 0.06f * Mathf.PerlinNoise(seed + k, seed));
            var inside = center + Vector3.up * h * 0.3f;
            for (int k = 0; k < K; k++)
            for (int i = 0; i < S; i++)
            {
                int j = (i + 1) % S;
                b.AddSmoothTri(g[k, i], g[k, j], g[k + 1, j], N(k, i), N(k, j), N(k + 1, j), C(k), C(k), C(k + 1), inside);
                b.AddSmoothTri(g[k, i], g[k + 1, j], g[k + 1, i], N(k, i), N(k + 1, j), N(k + 1, i), C(k), C(k + 1), C(k + 1), inside);
            }
            for (int i = 0; i < S; i++)
                b.AddSmoothTri(g[K, i], g[K, (i + 1) % S], apex, N(K - 1, i), N(K - 1, (i + 1) % S), Vector3.up, C(K), C(K), C(K), inside);
        }

        static Color JungleClump(System.Random rng) => Shade(rng, KarstJungle[rng.Next(KarstJungle.Length)], 0.08f);

        // Forest canopy seen from above, its shade drifting smoothly across a surface (not facet by facet)
        static Color Canopy(Vector3 m, float size)
        {
            float k = Mathf.PerlinNoise(m.x / size * 6f + 31f, m.z / size * 6f) * 0.7f + Mathf.PerlinNoise(m.x / size * 19f, m.z / size * 19f + 7f) * 0.3f;
            return Color.Lerp(KarstJungle[2], KarstJungle[3], k);
        }

        static float DistToLine(List<Vector2> line, Vector2 p)
        {
            float best = float.MaxValue;
            for (int k = 0; k + 1 < line.Count; k++)
            {
                var ab = line[k + 1] - line[k];
                float t = Mathf.Clamp01(Vector2.Dot(p - line[k], ab) / ab.sqrMagnitude);
                best = Mathf.Min(best, (p - (line[k] + ab * t)).magnitude);
            }
            return best;
        }

        // ---- Tower forest: lone towers out of a green valley floor, pools at their feet

        static void AddTowerForest(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float a = size * 0.8660254f;
            // no river of its own: landforms only go on tiles without one (HexGrid.PlaceLandforms), and
            // one drawn here would come from nowhere and go nowhere; pools lie at the towers' feet instead
            var towers = new List<(Vector2 p, float r)>();
            // clumps of towers of mixed heights, each led by one tall one, the smaller ones crowding its
            // foot, sometimes a lone one between; each clump stands on a low wooded mound of its own scree
            foreach (var c in HexScatter(rng, rng.Next(5, 7), a * 0.72f, 0.2f * size, new List<Vector2>()))
            {
                float tall = size * Range(rng, 0.4f, 0.62f);
                int want = rng.NextDouble() < 0.3 ? 1 : rng.Next(2, 4), placed = 0;
                float reach = 0f;
                for (int tries = 0; tries < want * 4 && placed < want; tries++)
                {
                    float ang = Range(rng, 0f, Mathf.PI * 2f);
                    var p = placed == 0 ? c : c + new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * size * Range(rng, 0.07f, 0.15f);
                    float r = size * (placed == 0 ? Range(rng, 0.07f, 0.09f) : Range(rng, 0.045f, 0.075f));
                    if (!InHex(p, a * 0.84f)) continue;
                    if (towers.Exists(t => (t.p - p).magnitude < (t.r + r) * 0.8f)) continue;
                    float h = placed == 0 ? tall : tall * Range(rng, 0.35f, 0.8f);
                    towers.Add((p, r));
                    placed++;
                    reach = Mathf.Max(reach, (p - c).magnitude + r);
                    AddSpire(b, rng, size, p, FootY(ground, p, r), new Spire
                    {
                        radius = r, height = h, taper = Range(rng, 0.6f, 0.8f), dome = Range(rng, 0.3f, 0.5f),
                        notch = Range(rng, 0.06f, 0.16f), ledges = rng.Next(1, 3), lean = Range(rng, 0f, 0.1f),
                        flutes = rng.Next(6, 10), flute = Range(rng, 0.05f, 0.1f), cover = Range(rng, 0.5f, 0.6f),
                        stretch = Range(rng, 1f, 1.25f), jungle = 0.55f, sides = 16, rings = 14,
                    });
                }
                if (placed > 0) // the mound: forest over the scree at the clump's foot, merging into the hill
                    AddMound(b, rng, size, c, reach * 1.45f, size * Range(rng, 0.045f, 0.065f), ground);
                if (rng.NextDouble() < 0.55) // a pool at the clump's foot
                {
                    float ang = Range(rng, 0f, Mathf.PI * 2f);
                    var q = c + new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * (reach * 1.3f + 0.03f * size);
                    if (InHex(q, a * 0.72f))
                        AddPond(b, rng, new Vector3(q.x, ground(q) + 0.014f * size, q.y), size * Range(rng, 0.03f, 0.045f), Shade(rng, GorgeRiver, 0.05f));
                }
            }
            // now and then a natural arch (Moon Hill)
            if (rng.NextDouble() < 0.3)
                foreach (var p in HexScatter(rng, 1, a * 0.55f, 0.24f * size, towers.ConvertAll(t => t.p)))
                {
                    float ang = Range(rng, 0f, Mathf.PI), half = size * Range(rng, 0.07f, 0.1f);
                    var d = new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * half;
                    Vector3 On(Vector2 q) => new(q.x, ground(q), q.y);
                    AddArch(b, rng, size, On(p - d), On(p + d), size * Range(rng, 0.1f, 0.16f));
                    towers.Add((p, half));
                }
            // trees round the tower feet
            foreach (var (p, r) in towers)
                for (int i = rng.Next(2, 4); i > 0; i--)
                {
                    float ang = Range(rng, 0f, Mathf.PI * 2f);
                    var q = p + new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * r * Range(rng, 1.05f, 1.3f);
                    AddPlant(b, rng, new Vector3(q.x, ground(q) + 0.012f * size, q.y), size * Range(rng, 0.02f, 0.032f), 0.8f, 1);
                }
            // the floor runs on in to the towers' feet (their faces wobble in to ~0.65 r), so no gap shows between
            AddKarstFloor(b, rng, size, ground, towers.ConvertAll(t => (t.p, t.r * 0.6f)), 0f, 26);
        }

        // A low wooded mound of scree round a clump of towers: it follows the ground and swells gently out
        // of it (no lip), grass at its edge going over to jungle on its crown
        static void AddMound(Builder b, System.Random rng, float size, Vector2 at, float r, float h, System.Func<Vector2, float> ground)
        {
            const int S = 14, K = 5;
            float seed = Range(rng, 0f, 100f);
            var crown = JungleClump(rng);
            var g = new Vector3[K + 1, S];
            var col = new Color[K + 1];
            for (int k = 0; k <= K; k++)
            {
                float u = 1f - k / (K + 1f); // 1 at the edge, toward 0 at the middle
                col[k] = Color.Lerp(crown, Shade(rng, Color.Lerp(HillGrass, KarstJungle[1], 0.35f), 0.04f), u * u);
                for (int i = 0; i < S; i++)
                {
                    float a = i * Mathf.PI * 2f / S;
                    float wob = 1f + 0.3f * (Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.2f, seed + Mathf.Sin(a) * 1.2f) - 0.5f);
                    var q = at + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * r * wob * u;
                    g[k, i] = new Vector3(q.x, ground(q) + h * Sq(1f - u * u) - (k == 0 ? 0.004f * size : 0f), q.y);
                }
            }
            var inside = new Vector3(at.x, ground(at) - h, at.y);
            for (int k = 0; k < K; k++)
            for (int i = 0; i < S; i++)
            {
                int j = (i + 1) % S;
                b.AddQuad(g[k, i], g[k, j], g[k + 1, j], g[k + 1, i], Color.Lerp(col[k], col[k + 1], 0.5f) * Range(rng, 0.96f, 1.04f), inside);
            }
            var top = new Vector3(at.x, ground(at) + h, at.y);
            for (int i = 0; i < S; i++) b.AddTri(g[K, i], g[K, (i + 1) % S], top, col[K], inside);
        }

        static bool InHex(Vector2 p, float apothem)
        {
            for (int e = 0; e < 3; e++)
            {
                float ang = (60f * e + 30f) * Mathf.Deg2Rad;
                if (Mathf.Abs(p.x * Mathf.Sin(ang) + p.y * Mathf.Cos(ang)) > apothem) return false;
            }
            return true;
        }

        // ---- Peak cluster: steep cones on one forested pedestal, pools in the hollows between

        static void AddPeakCluster(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float a = size * 0.8660254f, seed = Range(rng, 0f, 100f);
            var peaks = HexScatter(rng, rng.Next(7, 11), a * 0.68f, 0.15f * size, new List<Vector2>());
            var radii = peaks.ConvertAll(_ => size * Range(rng, 0.08f, 0.12f));
            var hollows = HexScatter(rng, rng.Next(1, 4), a * 0.5f, 0.1f * size, peaks);
            float Hp = size * Range(rng, 0.05f, 0.08f);
            float Pedestal(Vector2 p)
            {
                float m = 0f;
                for (int i = 0; i < peaks.Count; i++)
                    m = Mathf.Max(m, Mathf.Clamp01(1f - ((p - peaks[i]).magnitude - radii[i]) / (0.16f * size)));
                float h = Hp * Mathf.SmoothStep(0f, 1f, m) * (0.85f + 0.3f * Mathf.PerlinNoise(seed + p.x / size * 5f, seed + p.y / size * 5f));
                foreach (var q in hollows) h -= Hp * 1.4f * Mathf.Exp(-Sq((p - q).magnitude / (0.07f * size))); // sinkholes
                return Mathf.Max(0f, h) * RimFade(p, size);
            }
            AddHeightField(b, size, 30, Pedestal, ground, (m, h, nrm) =>
                nrm.y > 0.72f ? Canopy(m, size) : Color.Lerp(Limestone, KarstStain, Mathf.PerlinNoise(m.x * 9f, m.z * 9f) * 0.5f) * Range(rng, 0.95f, 1.05f));
            for (int i = 0; i < peaks.Count; i++)
            {
                var p = peaks[i];
                float foot = FootY(p2 => ground(p2) + Pedestal(p2), p, radii[i] * 0.8f);
                AddSpire(b, rng, size, p, foot, new Spire
                {
                    radius = radii[i], height = size * Range(rng, 0.26f, 0.42f), taper = Range(rng, 0.25f, 0.4f), dome = Range(rng, 0.35f, 0.5f),
                    notch = 0f, ledges = rng.Next(0, 2), lean = Range(rng, 0f, 0.06f), flutes = rng.Next(4, 7), flute = Range(rng, 0.06f, 0.12f),
                    cover = Range(rng, 0.42f, 0.52f), jungle = 0.8f,
                });
            }
            foreach (var q in hollows)
                AddPond(b, rng, new Vector3(q.x, ground(q) + Pedestal(q) + 0.014f * size, q.y), size * Range(rng, 0.035f, 0.055f), Shade(rng, GorgeRiver, 0.05f));
            var holes = new List<(Vector2 p, float r)>();
            for (int i = 0; i < peaks.Count; i++) holes.Add((peaks[i], radii[i] * 0.9f));
            AddKarstFloor(b, rng, size, ground, holes, 0f, 16);
        }

        // ---- Stone forest: crowds of thin grey blades and pinnacles

        static void AddStoneForest(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float a = size * 0.8660254f;
            var groves = HexScatter(rng, rng.Next(5, 8), a * 0.66f, 0.2f * size, new List<Vector2>());
            var taken = new List<Vector2>();
            bool fine = rng.NextDouble() < 0.5; // Tsingy: finer, sharper, denser
            foreach (var g in groves)
            {
                float spread = size * Range(rng, 0.11f, 0.17f);
                for (int i = rng.Next(12, 20); i > 0; i--)
                {
                    var p = g + new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * spread;
                    if (!InHex(p, a * 0.82f) || taken.Exists(q => (q - p).sqrMagnitude < Sq(0.028f * size))) continue;
                    taken.Add(p);
                    float centre = 1f - Mathf.Clamp01((p - g).magnitude / spread) * 0.5f;
                    float r = size * Range(rng, 0.016f, 0.032f) * (fine ? 0.8f : 1f);
                    AddSpire(b, rng, size, p, FootY(ground, p, r), new Spire
                    {
                        radius = r, height = size * Range(rng, 0.1f, 0.26f) * centre, sharp = true, dome = Range(rng, 0.3f, 0.5f),
                        taper = Range(rng, 0.45f, 0.7f), notch = Range(rng, 0.05f, 0.15f), ledges = 0, lean = Range(rng, 0f, 0.1f),
                        flutes = rng.Next(3, 6), flute = Range(rng, 0.15f, 0.28f), stretch = Range(rng, 1.2f, 2f),
                        cover = 0.9f, stains = 1.2f, jungle = 0f, rock = fine ? Limestone * 0.9f : LimestonePale * 0.95f,
                        sides = 9, rings = 7,
                    });
                }
            }
            // shrubs and grass tussocks between, on bare pavement
            foreach (var p in HexScatter(rng, 14, a * 0.85f, 0.04f * size, taken))
                AddBlob(b, rng, new Vector3(p.x, ground(p) + 0.014f * size, p.y), size * Range(rng, 0.012f, 0.025f), 0.6f, 1, Shade(rng, rng.NextDouble() < 0.5 ? HillGrass : KarstJungle[1], 0.1f));
            AddKarstFloor(b, rng, size, ground, taken.ConvertAll(t => (t, 0.012f * size)), 0.6f, 16);
        }

        // ---- Haystack hills: rounded grassy domes, brown where it is drier

        static void AddHaystacks(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground, float moisture)
        {
            float a = size * 0.8660254f;
            var grass = Color.Lerp(HillBrown, HillGrass, Mathf.InverseLerp(0.4f, 0.75f, moisture));
            var spots = HexScatter(rng, rng.Next(11, 17), a * 0.8f, 0.13f * size, new List<Vector2>());
            foreach (var p in spots)
            {
                float r = size * Range(rng, 0.08f, 0.12f);
                var low = Shade(rng, Color.Lerp(grass, HillGrass * 0.8f, 0.4f), 0.05f);
                AddDome(b, rng, size, p, FootY(ground, p, r), r, r * Range(rng, 0.9f, 1.3f), low, Shade(rng, grass, 0.05f));
            }
            // forest in the flats between the hills
            foreach (var p in HexScatter(rng, 22, a * 0.88f, 0.04f * size, spots.ConvertAll(s => s)))
            {
                bool nearHill = spots.Exists(s => (s - p).magnitude < 0.12f * size);
                if (!nearHill && rng.NextDouble() < 0.5) continue;
                AddPlant(b, rng, new Vector3(p.x, ground(p) + 0.025f * size, p.y), size * Range(rng, 0.018f, 0.03f), 0.85f, 1);
            }
            AddKarstFloor(b, rng, size, ground, spots.ConvertAll(q => (q, 0.06f * size)), 0.12f, 10);
        }

        // ---- Tiankeng / cenote: a forested plateau broken by a great collapse pit. cave: a cave
        //      doline, a great cave mouth opening at the foot of the far wall, a stream out of it

        static void AddSinkhole(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground, bool cave = false)
        {
            float a = size * 0.8660254f, seed = Range(rng, 0f, 100f);
            var pit = cave ? new Vector2(Range(rng, -0.06f, 0.06f), Range(rng, -0.1f, -0.03f)) * size
                           : new Vector2(Range(rng, -0.08f, 0.08f), Range(rng, -0.08f, 0.08f)) * size;
            float pr = size * (cave ? Range(rng, 0.29f, 0.33f) : Range(rng, 0.2f, 0.26f)), H = size * (cave ? Range(rng, 0.18f, 0.22f) : Range(rng, 0.11f, 0.15f));
            float Edge(Vector2 p)
            {
                var d = p - pit;
                float ang = Mathf.Atan2(d.x, d.y);
                return pr * (1f + 0.2f * (Mathf.PerlinNoise(seed + Mathf.Cos(ang) * 1.4f, seed + Mathf.Sin(ang) * 1.4f) - 0.5f));
            }
            float Plateau(Vector2 p)
            {
                float e = Edge(p), d = (p - pit).magnitude;
                float wall = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(e - 0.012f * size, e + 0.02f * size, d));
                float bumps = 0.85f + 0.3f * Mathf.PerlinNoise(seed + p.x / size * 4f, seed + p.y / size * 4f);
                // a rounded, lobed outline falling away in a slope, not a hex block with walls
                float ang = Mathf.Atan2(p.x, p.y);
                float lobe = a * (0.82f + 0.14f * Mathf.PerlinNoise(seed * 0.7f + Mathf.Cos(ang), seed * 0.7f + Mathf.Sin(ang)));
                float round = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(lobe, lobe - 0.22f * size, p.magnitude));
                return H * wall * bumps * round * RimFade(p, size);
            }
            AddHeightField(b, size, 40, Plateau, ground, (m, h, nrm) =>
            {
                if (nrm.y > 0.66f) return Canopy(m, size);
                // grey limestone cliffs, shrubs and creepers clinging in streaks down them
                float v = Mathf.PerlinNoise(m.x / size * 9f + seed, m.y / size * 4f);
                if (v > 0.7f || nrm.y > 0.86f) return Canopy(m, size) * 0.92f;
                var g = Color.Lerp(CliffGrey, LimestonePale, Mathf.PerlinNoise(m.x / size * 20f, m.z / size * 20f + m.y / size * 6f) * 0.35f);
                if (v < 0.3f) g = Color.Lerp(g, KarstStain, (0.3f - v) * 1.6f);
                return g * (h < H * 0.35f ? 0.75f : 1f) * Range(rng, 0.94f, 1.05f); // the shadowed depths darker
            });
            bool cenote = !cave && rng.NextDouble() < 0.5;
            var floor = new Vector3(pit.x, ground(pit), pit.y);
            if (cave)
            {
                // the far wall (the camera's side looks across to it) swells into a buttress with the
                // mouth at its foot; most of it is buried in the plateau
                float ang = Range(rng, -0.35f, 0.35f);
                var dir = new Vector2(Mathf.Sin(ang), Mathf.Cos(ang));
                float br = size * Range(rng, 0.14f, 0.16f);
                var bp = pit + dir * (Edge(pit + dir * pr) + br * 0.05f);
                float foot = FootY(ground, bp, br);
                var mouth = new Cave
                {
                    angle = ang + Mathf.PI, halfWidth = size * Range(rng, 0.1f, 0.115f),
                    bottom = 0.03f, top = Range(rng, 0.72f, 0.82f), depth = 0.9f,
                };
                AddSpire(b, rng, size, bp, foot, new Spire
                {
                    radius = br, height = H * 0.97f, taper = 0.78f, dome = 0.06f, notch = 0.03f, ledges = 0, lean = 0f, // leaning back, so the mouth shows from above
                    flutes = rng.Next(8, 12), flute = 0.05f, cover = 0.62f, rock = CliffGrey, pale = 0.5f, stains = 1.4f, sides = 28, rings = 14, jungle = 0.6f,
                    caves = new List<Cave> { mouth },
                });
                // a stream out of the cave, across the floor to a pool
                var pool = pit - dir * pr * Range(rng, 0.2f, 0.4f) + new Vector2(dir.y, -dir.x) * pr * Range(rng, -0.25f, 0.25f);
                var start = new Vector2(mouth.sill.x, mouth.sill.z) - new Vector2(mouth.outward.x, mouth.outward.z) * br * 0.25f;
                var line = new List<Vector2>();
                for (int k = 0; k <= 10; k++)
                {
                    float t = k / 10f;
                    var side = new Vector2((pool - start).y, -(pool - start).x).normalized;
                    line.Add(Vector2.Lerp(start, pool, t) + side * Mathf.Sin(t * Mathf.PI * 2f) * 0.03f * size * Mathf.Sin(t * Mathf.PI));
                }
                AddStream(b, rng, size, line, 0.018f * size, q => Mathf.Max(ground(q), mouth.sill.y));
                AddPond(b, rng, new Vector3(pool.x, ground(pool) + 0.005f * size, pool.y), size * Range(rng, 0.05f, 0.07f), Shade(rng, GorgeRiver, 0.05f));
                // boulders fallen from the roof, and a lost forest round them
                for (int i = rng.Next(4, 7); i > 0; i--)
                {
                    var q = pit + new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * pr * 0.6f;
                    if (DistToLine(line, q) < 0.03f * size) continue;
                    AddBlob(b, rng, new Vector3(q.x, ground(q), q.y), size * Range(rng, 0.012f, 0.025f), 0.7f, 0, Shade(rng, Limestone * 0.85f, 0.06f), true);
                }
                for (int i = rng.Next(10, 15); i > 0; i--)
                {
                    float an = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * pr * 0.85f;
                    var q = pit + new Vector2(Mathf.Sin(an), Mathf.Cos(an)) * d;
                    if (DistToLine(line, q) < 0.035f * size || (q - new Vector2(mouth.sill.x, mouth.sill.z)).magnitude < 0.1f * size) continue;
                    AddPlant(b, rng, new Vector3(q.x, ground(q) + 0.02f * size, q.y), size * Range(rng, 0.02f, 0.032f), 0.85f, 1);
                }
            }
            else if (cenote)
            {
                AddPond(b, rng, floor + Vector3.up * 0.006f * size, pr * 0.85f, CenoteBlue);
                AddPond(b, rng, floor + Vector3.up * 0.007f * size, pr * 0.45f, CenoteBlue * 0.7f); // deep blue middle
            }
            else
                for (int i = rng.Next(14, 22); i > 0; i--) // a lost forest at the bottom
                {
                    float ang = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * pr * 0.8f;
                    var q = pit + new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * d;
                    AddPlant(b, rng, new Vector3(q.x, ground(q) + 0.02f * size, q.y), size * Range(rng, 0.02f, 0.035f), 0.85f, 1);
                }
            // vines hanging over the lip
            for (int i = 0; i < 16; i++)
            {
                float ang = i / 16f * Mathf.PI * 2f + Range(rng, -0.1f, 0.1f);
                var dir = new Vector2(Mathf.Sin(ang), Mathf.Cos(ang));
                var q = pit + dir * (Edge(pit + dir * pr) + 0.025f * size);
                AddPlant(b, rng, new Vector3(q.x, ground(q) + Plateau(q), q.y), size * Range(rng, 0.016f, 0.026f), 0.8f, 1);
            }
            // a few small towers on the plateau (a crowd of peaks round a cave doline), and forest
            var onTop = new List<Vector2>();
            foreach (var p in HexScatter(rng, rng.Next(5, 8), a * 0.66f, 0.13f * size, new List<Vector2> { pit, pit + Vector2.up * pr * 0.7f, pit - Vector2.up * pr * 0.7f }))
            {
                if ((p - pit).magnitude < pr + 0.1f * size) continue;
                if (p.y < pit.y - pr && Mathf.Abs(p.x - pit.x) < pr) continue; // not in front of the pit
                float r = size * Range(rng, 0.05f, 0.075f);
                onTop.Add(p);
                AddSpire(b, rng, size, p, FootY(q => ground(q) + Plateau(q), p, r), new Spire
                {
                    radius = r * 1.2f, height = size * Range(rng, 0.18f, 0.34f), taper = Range(rng, 0.45f, 0.65f), dome = Range(rng, 0.35f, 0.45f), notch = 0.04f,
                    ledges = rng.Next(0, 2), cover = 0.52f, rock = Color.Lerp(CliffGrey, Limestone, 0.5f), pale = 0.7f, stains = 1.3f, jungle = 0.6f,
                });
            }
            foreach (var q in HexScatter(rng, 24, a * 0.72f, 0.08f * size, onTop))
                {
                    if ((q - pit).magnitude < pr + 0.05f * size) continue;
                    AddPlant(b, rng, new Vector3(q.x, ground(q) + Plateau(q) + 0.015f * size, q.y), size * Range(rng, 0.025f, 0.04f), 0.85f, 1);
                }
        }

        // A ribbon of water along a line; y(p) the bed under it
        static void AddStream(Builder b, System.Random rng, float size, List<Vector2> line, float half, System.Func<Vector2, float> y)
        {
            // the banks' offsets at each point, square to the line there, so the pieces meet
            Vector2 Side(int k)
            {
                var d = line[Mathf.Min(k + 1, line.Count - 1)] - line[Mathf.Max(k - 1, 0)];
                return new Vector2(d.y, -d.x).normalized * half * Mathf.Lerp(0.7f, 1f, k / (float)line.Count);
            }
            Vector3 V(Vector2 q) => new(q.x, y(q) + 0.005f * size, q.y);
            for (int k = 0; k + 1 < line.Count; k++)
            {
                Vector2 q0 = line[k], q1 = line[k + 1], n0 = Side(k), n1 = Side(k + 1);
                b.AddQuad(V(q0 + n0), V(q1 + n1), V(q1 - n1), V(q0 - n0), Shade(rng, GorgeRiver, 0.04f), V((q0 + q1) * 0.5f) - Vector3.up);
            }
        }

        // A line from `from`, heading `dir`, meandering until it is `length` long or near the hex's edge
        static List<Vector2> RunOut(System.Random rng, float size, Vector2 from, Vector2 dir, float length)
        {
            float a = size * 0.8660254f, phase = Range(rng, 0f, 6f), turn = Range(rng, -0.5f, 0.5f);
            var line = new List<Vector2> { from };
            var p = from;
            for (int k = 1; k * 0.035f * size <= length && InHex(p, a * 0.62f); k++)
            {
                float ang = Mathf.Atan2(dir.x, dir.y) + Mathf.Sin(k * 0.55f + phase) * 0.45f + turn * k * 0.03f;
                p += new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * 0.035f * size;
                line.Add(p);
            }
            return line;
        }

        // Grey limestone of the great cliffs and blades: darker than the towers' pale rock
        static readonly Color CliffGrey = new(0.5f, 0.5f, 0.49f);
        static readonly Color KarstSoil = new(0.42f, 0.36f, 0.25f);

        // The valley floor between the towers: forest floor and soil in the hollows, patches of bare
        // grey limestone pavement with soft ragged edges cut by dark grikes, colour varying smoothly
        // (shared vertices, so no blocky cells). It settles into the ground toward the rim, where the
        // neighbours' ground runs on. holes: towers' feet, rivers and cave mouths, where it leaves
        // off (inside a cave it would show as a lit floor). pavement: how much of it is bare rock.
        static void AddKarstFloor(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground, List<(Vector2 p, float r)> holes,
                                  float pavement = 0.35f, int shrubs = 30)
        {
            const int n = 26;
            float a = size * 0.8660254f, seed = Range(rng, 0f, 100f);
            pavement = Mathf.Lerp(Mathf.Min(1f, pavement + 0.45f), pavement, plantShare); // dry or cold: more bare rock
            float paved = Mathf.Clamp01(pavement / 0.1f); // none at all where the country is green (the tower forest and the peak cluster)
            float Noise(Vector2 p, float f, float o) => Mathf.PerlinNoise(seed + o + p.x / size * f, seed - o + p.y / size * f);
            // 0..1: how bare the rock is here (soft-edged patches), and how deep a hollow
            float Bare(Vector2 p) => paved * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.7f - pavement * 0.3f, 0.8f - pavement * 0.3f, Noise(p, 4.5f, 0f) + 0.18f * (Noise(p, 13f, 7f) - 0.5f)));
            float Grike(Vector2 p) => Mathf.Clamp01(1f - Mathf.Abs(Noise(p, 11f, 31f) - 0.5f) / 0.035f) * Mathf.Clamp01(1f - Mathf.Abs(Noise(p, 3f, 53f) - 0.5f) / 0.25f);
            float Hole(Vector2 p)
            {
                float m = 1f;
                foreach (var (hp, hr) in holes) m = Mathf.Min(m, Mathf.InverseLerp(hr, hr + 0.015f * size, (hp - p).magnitude));
                return m;
            }
            // toward the rim and in the holes it dips just under the ground, so its edge there is the
            // smooth line where it meets the tile rather than a row of cells. The rim is a ragged
            // round line well inside the hex (Rim), not the hex itself: following the hex's sides, the
            // floor's edge drew a hexagon on the map; the hex's corners are left to the tile's ground,
            // which blends into the neighbours'
            float Rim(Vector2 p)
            {
                float r = p.magnitude / a, ang = Mathf.Atan2(p.y, p.x);
                float wob = 0.09f * (Mathf.PerlinNoise(seed + 40f + Mathf.Cos(ang) * 1.6f, seed + 40f + Mathf.Sin(ang) * 1.6f) - 0.5f)
                          + 0.04f * (Noise(p, 6f, 23f) - 0.5f);
                return 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.5f + wob, 0.84f + wob, r));
            }
            float Height(Vector2 p, float bare) => Mathf.Lerp(-0.005f * size, 0.006f * size + 0.006f * size * bare - 0.004f * size * Grike(p) * bare,
                                                              Mathf.Clamp01(Rim(p) * 1.6f - 0.3f) * Hole(p));
            var e1 = new Vector2(0f, 1f) * size * 0.985f / n;
            var e2 = new Vector2(0.8660254f, 0.5f) * size * 0.985f / n;
            int span = 2 * n + 1;
            var pos = new Vector3[span, span]; var col = new Color[span, span]; var hgt = new float[span, span];
            bool In(int i, int j) => Mathf.Abs(i) <= n && Mathf.Abs(j) <= n && Mathf.Abs(i + j) <= n;
            for (int i = -n; i <= n; i++)
            for (int j = -n; j <= n; j++)
            {
                if (!In(i, j)) continue;
                var p = e1 * i + e2 * j;
                float bare = Bare(p), grike = Grike(p) * bare, hollow = Noise(p, 7f, 17f);
                float h = Height(p, bare);
                hgt[i + n, j + n] = h;
                pos[i + n, j + n] = new Vector3(p.x, ground(p) + h, p.y);
                // forest floor and moss, brown soil in the hollows, grey pavement, darker grikes
                var green = Color.Lerp(KarstJungle[2], KarstJungle[3], Noise(p, 9f, 3f));
                var soil = Color.Lerp(KarstSoil, KarstJungle[2], 0.35f);
                var rock = Color.Lerp(Color.Lerp(CliffGrey * 0.92f, LimestonePale, 0.05f + 0.25f * Noise(p, 16f, 11f)), KarstOchre, 0.08f);
                var c = Color.Lerp(green, soil, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.42f, 0.28f, hollow)) * 0.8f);
                c = Color.Lerp(c, snowTops ? Color.Lerp(rock, KarstSnow, 0.6f) : rock, bare);
                c = Color.Lerp(c, KarstStain * 0.9f, grike * 0.7f);
                if (groundTint is Color t) c = Color.Lerp(c, t, 1f - Rim(p)); // into the tile's own ground at the rim, no seam of colour
                c.a = 1f;
                col[i + n, j + n] = c;
            }
            Vector3 Normal(int i, int j)
            {
                int i0 = Mathf.Max(i - 1, -n), i1 = Mathf.Min(i + 1, n), j0 = Mathf.Max(j - 1, -n), j1 = Mathf.Min(j + 1, n);
                Vector3 P(int x, int y) => In(x, y) ? pos[x + n, y + n] : pos[i + n, j + n];
                var nr = Vector3.Cross(P(i, j1) - P(i, j0), P(i1, j) - P(i0, j)).normalized;
                return nr.y < 0f ? -nr : nr;
            }
            var idx = new int[span, span];
            for (int i = -n; i <= n; i++)
            for (int j = -n; j <= n; j++)
                if (In(i, j)) idx[i + n, j + n] = b.AddVertex(pos[i + n, j + n], Normal(i, j), col[i + n, j + n]);
            float under = -0.004f * size;
            void Tri(int ai, int aj, int bi, int bj, int ci, int cj)
            {
                if (hgt[ai + n, aj + n] < under && hgt[bi + n, bj + n] < under && hgt[ci + n, cj + n] < under) return; // under the tile's own ground
                var m = (pos[ai + n, aj + n] + pos[bi + n, bj + n] + pos[ci + n, cj + n]) / 3f;
                b.AddSharedTri(idx[ai + n, aj + n], idx[bi + n, bj + n], idx[ci + n, cj + n], m - Vector3.up);
            }
            for (int i = -n; i < n; i++)
            for (int j = -n; j < n; j++)
            {
                if (In(i, j) && In(i + 1, j) && In(i, j + 1)) Tri(i, j, i + 1, j, i, j + 1);
                if (In(i + 1, j) && In(i + 1, j + 1) && In(i, j + 1)) Tri(i + 1, j, i + 1, j + 1, i, j + 1);
            }
            // forest and shrubs on the soil, blocks of rock on the pavement
            foreach (var q in HexScatter(rng, shrubs, a * 0.84f, 0.065f * size, new List<Vector2>()))
            {
                if (Hole(q) < 1f || holes.Exists(t => (t.p - q).magnitude < t.r + 0.035f * size)) continue;
                float bare = Bare(q), y = ground(q) + Height(q, bare);
                if (bare > 0.6f) AddBlob(b, rng, new Vector3(q.x, y, q.y), size * Range(rng, 0.012f, 0.024f), 0.7f, 0, Shade(rng, Color.Lerp(CliffGrey, LimestonePale, 0.3f), 0.06f), true);
                else AddPlant(b, rng, new Vector3(q.x, y + 0.016f * size, q.y), size * Range(rng, 0.024f, 0.038f), 0.85f, 1);
            }
        }

        // ---- Cave hill: a long cliffed range of two or three massifs grown together across the back
        //      of the tile, peaks on its top, one great cave mouth at the foot of its middle with a lit
        //      pool in it and a stream running out to a pool on the valley floor; towers round about.
        //      (The caves themselves are in the layer below: HexGrid.Under puts one under every karst tile.)

        static void AddCaveHill(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float a = size * 0.8660254f;
            Vector2 Dir(float ang) => new(Mathf.Sin(ang), Mathf.Cos(ang));
            float tilt = Range(rng, -0.2f, 0.2f);
            var across = new Vector2(Mathf.Cos(tilt), -Mathf.Sin(tilt)); // the range runs about east-west
            var at = new Vector2(Range(rng, -0.05f, 0.05f), Range(rng, 0.14f, 0.2f)) * size;
            float r = size * Range(rng, 0.23f, 0.26f), h = size * Range(rng, 0.62f, 0.75f), stretch = Range(rng, 1.2f, 1.35f);
            float foot = FootY(ground, at, r * stretch);
            float front = Mathf.PI + tilt * 0.5f; // the great mouth faces the camera
            // a mouth's floor on the ground in front of it
            float Floor(Vector2 c, float rr, float fy, float hh) => Mathf.Clamp((ground(c + Dir(front) * rr) - fy + 0.014f * size) / hh, 0.03f, 0.2f);
            var great = new Cave { angle = front, halfWidth = size * Range(rng, 0.13f, 0.15f), depth = 0.85f };
            great.bottom = Floor(at, r, foot, h);
            great.top = great.bottom + size * Range(rng, 0.27f, 0.32f) / h;
            var caves = new List<Cave> { great };
            AddSpire(b, rng, size, at, foot, new Spire
            {
                radius = r, height = h, taper = Range(rng, 0.72f, 0.8f), dome = Range(rng, 0.07f, 0.11f),
                notch = 0.03f, notchAt = 0.02f, ledges = rng.Next(1, 3), lean = 0f,
                flutes = rng.Next(14, 19), flute = Range(rng, 0.05f, 0.08f), stretch = stretch, stretchAngle = Mathf.PI * 0.5f - tilt,
                cover = 0.6f, stains = 1.5f, rock = CliffGrey, pale = 0.5f, sides = 36, rings = 20, jungle = 0.7f, caves = caves,
            });
            var taken = new List<Vector2> { at };
            var massifs = new List<(Vector2 p, float r)> { (at, r * stretch) };
            // the flanking massifs, set back a little
            foreach (float sgn in new[] { -1f, 1f })
            {
                if (sgn > 0f && rng.NextDouble() < 0.3) continue;
                var p = at + across * sgn * size * Range(rng, 0.32f, 0.38f) + Vector2.up * size * Range(rng, 0.03f, 0.08f);
                float fr = size * Range(rng, 0.16f, 0.2f), fh = size * Range(rng, 0.45f, 0.6f), ff = FootY(ground, p, fr * 1.2f);
                AddSpire(b, rng, size, p, ff, new Spire
                {
                    radius = fr, height = fh, taper = Range(rng, 0.65f, 0.8f), dome = Range(rng, 0.12f, 0.25f), notch = 0.05f,
                    ledges = rng.Next(1, 3), lean = Range(rng, 0f, 0.03f), flutes = rng.Next(11, 15), flute = 0.06f, stretch = Range(rng, 1.1f, 1.3f),
                    cover = 0.58f, stains = 1.5f, rock = CliffGrey, pale = 0.55f, sides = 26, rings = 15, jungle = 0.55f,
                });
                taken.Add(p); massifs.Add((p, fr * 1.2f));
            }
            // peaks off the summit and a crowd of towers behind: the range's skyline
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var p = at + Dir(front + Mathf.PI + Range(rng, -1.5f, 1.5f)) * r * Range(rng, 0.1f, 0.55f);
                AddSpire(b, rng, size, p, foot + h * Range(rng, 0.82f, 0.9f), new Spire
                {
                    radius = size * Range(rng, 0.08f, 0.11f), height = size * Range(rng, 0.18f, 0.28f), taper = Range(rng, 0.5f, 0.7f), dome = Range(rng, 0.35f, 0.5f), notch = 0f,
                    ledges = 1, lean = Range(rng, 0f, 0.08f), flutes = rng.Next(6, 10), flute = 0.07f, cover = 0.52f, stains = 1.4f,
                    rock = CliffGrey, pale = 0.5f, jungle = 1f,
                });
            }
            // the great mouth: a lit pool in its throat and a stream running out to a pool on the valley floor
            var sill = new Vector2(great.sill.x, great.sill.z);
            var outward = new Vector2(great.outward.x, great.outward.z);
            var pool = sill + outward * 0.05f * size;
            AddPond(b, rng, new Vector3(pool.x, Mathf.Max(ground(pool) + 0.012f * size, great.sill.y + 0.003f * size), pool.y), size * Range(rng, 0.06f, 0.075f), Shade(rng, Color.Lerp(CenoteBlue, GorgeRiver, 0.3f), 0.04f));
            var river = RunOut(rng, size, pool, outward, size * Range(rng, 0.22f, 0.34f));
            AddStream(b, rng, size, river, 0.028f * size, q => Mathf.Max(ground(q), great.sill.y - 0.004f * size) + 0.012f * size);
            var end = river[river.Count - 1];
            AddPond(b, rng, new Vector3(end.x, ground(end) + 0.014f * size, end.y), size * Range(rng, 0.05f, 0.07f), Shade(rng, GorgeRiver, 0.05f));
            taken.Add(end);
            taken.AddRange(river); taken.Add(pool);
            for (int i = rng.Next(5, 9); i > 0; i--) // blocks fallen from the lintel
            {
                var q = sill + outward * Range(rng, 0.03f, 0.14f) * size + new Vector2(outward.y, -outward.x) * Range(rng, -0.14f, 0.14f) * size;
                if (DistToLine(river, q) < 0.045f * size || (q - pool).magnitude < 0.08f * size) continue;
                AddBlob(b, rng, new Vector3(q.x, ground(q), q.y), size * Range(rng, 0.014f, 0.03f), 0.7f, 0, Shade(rng, CliffGrey * 1.2f, 0.06f), true);
            }
            // towers: tall ones behind the range, lower ones out on the valley floor to the sides
            foreach (var p in HexScatter(rng, rng.Next(6, 10), a * 0.8f, 0.14f * size, taken))
            {
                float tr = size * Range(rng, 0.055f, 0.09f);
                var d = p - at;
                if (massifs.Exists(m => (m.p - p).magnitude < m.r + tr)) continue;
                if (d.y < 0f && Mathf.Abs(d.x) < great.halfWidth * 2.2f) continue; // keep the view of the mouth open
                if (DistToLine(river, p) < tr + 0.05f * size) continue;
                bool behind = d.y > 0f;
                taken.Add(p);
                AddSpire(b, rng, size, p, FootY(ground, p, tr), new Spire
                {
                    radius = tr, height = size * (behind ? Range(rng, 0.4f, 0.6f) : Range(rng, 0.22f, 0.38f)), taper = Range(rng, 0.6f, 0.8f), dome = Range(rng, 0.3f, 0.45f),
                    notch = Range(rng, 0.06f, 0.14f), ledges = rng.Next(1, 3), lean = Range(rng, 0f, 0.08f),
                    flutes = rng.Next(6, 10), flute = Range(rng, 0.05f, 0.1f), cover = 0.55f, stretch = Range(rng, 1f, 1.25f),
                    rock = Color.Lerp(CliffGrey, Limestone, 0.5f), stains = 1.3f, pale = 0.7f, jungle = 0.6f,
                });
            }
            var holes = massifs.ConvertAll(m => (m.p, m.r * 0.9f));
            holes.Add((sill, great.halfWidth * 1.1f));
            holes.Add((pool, 0.08f * size));
            foreach (var q in river) holes.Add((q, 0.04f * size));
            holes.Add((end, 0.075f * size));
            foreach (var t in taken) holes.Add((t, 0.03f * size));
            AddKarstFloor(b, rng, size, ground, holes);
        }

        // ---- Pierced hill (Moon Hill, Chuanyan): a tall thin fin with a great window right through it,
        //      the far mouth lower so the window is seen through from above; a crowd of towers round
        //      it, sometimes a massive natural bridge between two

        static void AddPiercedHill(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float a = size * 0.8660254f;
            var at = new Vector2(Range(rng, -0.08f, 0.08f), Range(rng, 0.02f, 0.1f)) * size;
            float r = size * Range(rng, 0.065f, 0.075f), stretch = Range(rng, 2.8f, 3.3f), h = size * Range(rng, 0.6f, 0.72f);
            float along = Mathf.PI * 0.5f + Range(rng, -0.25f, 0.25f); // a fin running across the view, the window facing it
            float wb = Range(rng, 0.42f, 0.5f), wh = size * Range(rng, 0.13f, 0.16f);
            // the far mouth lower by what a line of sight from the map camera (63° down) drops across the fin
            float thick = 2f * r * 0.8f;
            var window = new Cave
            {
                angle = along + Mathf.PI * 0.5f, halfWidth = size * Range(rng, 0.075f, 0.09f), through = true, drips = false, round = true,
                bottom = wb, top = wb + wh / h, fall = Mathf.Clamp((1.96f * thick - wh * 0.4f) / h, 0f, wb - 0.12f),
            };
            AddSpire(b, rng, size, at, FootY(ground, at, r * stretch), new Spire
            {
                radius = r, height = h, taper = Range(rng, 0.62f, 0.72f), dome = Range(rng, 0.32f, 0.42f), notch = 0.06f,
                ledges = rng.Next(1, 3), lean = 0f, flutes = rng.Next(8, 12), flute = Range(rng, 0.05f, 0.08f),
                stretch = stretch, stretchAngle = along, cover = 0.52f, stains = 1.4f, rock = Color.Lerp(CliffGrey, Limestone, 0.4f), pale = 0.65f,
                sides = 32, rings = 24, caves = new List<Cave> { window },
            });
            var towers = new List<(Vector2 p, float r)> { (at, r * stretch) };
            // a bridge: two towers with a great arch between
            if (rng.NextDouble() < 0.45)
                foreach (var p in HexScatter(rng, 1, a * 0.55f, 0.3f * size, new List<Vector2> { at }))
                {
                    float ang = Range(rng, -0.4f, 0.4f) + Mathf.PI * 0.5f, half = size * Range(rng, 0.11f, 0.14f);
                    var d = new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * half;
                    if ((p - at).magnitude < r * stretch + half + 0.06f * size || !InHex(p - d, a * 0.8f) || !InHex(p + d, a * 0.8f)) break;
                    float tr = size * Range(rng, 0.065f, 0.08f), th = size * Range(rng, 0.3f, 0.38f);
                    foreach (var q in new[] { p - d * 1.15f, p + d * 1.15f })
                    {
                        AddSpire(b, rng, size, q, FootY(ground, q, tr), new Spire
                        {
                            radius = tr, height = th * Range(rng, 0.95f, 1.2f), taper = 0.7f, dome = 0.35f, notch = 0.08f, ledges = 1,
                            flutes = rng.Next(6, 9), flute = 0.07f, cover = 0.55f, rock = Color.Lerp(CliffGrey, Limestone, 0.5f), stains = 1.3f, pale = 0.7f,
                        });
                        towers.Add((q, tr));
                    }
                    Vector3 On(Vector2 q) => new(q.x, ground(q), q.y);
                    AddArch(b, rng, size, On(p - d), On(p + d), th * Range(rng, 0.6f, 0.75f), 2.1f);
                    towers.Add((p, half * 0.6f));
                }
            // a fenglin of towers round about; none right in front of the window, so it shows
            foreach (var p in HexScatter(rng, rng.Next(9, 13), a * 0.8f, 0.12f * size, towers.ConvertAll(t => t.p)))
            {
                float tr = size * Range(rng, 0.05f, 0.09f);
                var d = p - at;
                if (towers.Exists(t => (t.p - p).magnitude < t.r + tr + 0.02f * size)) continue;
                if (d.y < 0f && Mathf.Abs(d.x) < r * stretch) continue;
                towers.Add((p, tr));
                AddSpire(b, rng, size, p, FootY(ground, p, tr), new Spire
                {
                    radius = tr, height = size * Range(rng, 0.22f, 0.5f) * (d.y > 0f ? 1.15f : 0.85f), taper = Range(rng, 0.6f, 0.8f), dome = Range(rng, 0.3f, 0.5f),
                    notch = Range(rng, 0.06f, 0.16f), ledges = rng.Next(1, 3), lean = Range(rng, 0f, 0.1f),
                    flutes = rng.Next(6, 10), flute = Range(rng, 0.05f, 0.1f), cover = Range(rng, 0.5f, 0.6f), stretch = Range(rng, 1f, 1.25f),
                    rock = Color.Lerp(CliffGrey, Limestone, 0.5f), stains = 1.3f, pale = 0.7f, jungle = 0.6f,
                });
            }
            AddKarstFloor(b, rng, size, ground, towers.ConvertAll(t => (t.p, t.r * 0.6f))); // in to the feet, as AddTowerForest
        }

        // ---- Great stone forest (Shilin): ragged groves of tall limestone pillars over the whole
        //      tile, out to its edges, of every build (stout columns, horns, thin fins), some alone,
        //      some grown together in clumps, with winding lanes and glades between; their tops are
        //      broken and uneven: lumpy crowns of knobs and horns of different heights, blunt rounded
        //      tops, flat broken tables. Grey pavement, soil pockets and trees between, a pool

        static void AddGrandStoneForest(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float a = size * 0.8660254f, seed = Range(rng, 0f, 100f);
            float th = Range(rng, 0f, Mathf.PI); // the main joints: fins mostly run along them, loosely
            var u = new Vector2(Mathf.Sin(th), Mathf.Cos(th));
            float tall = size * Range(rng, 1.28f, 1.52f);
            // several groves over the whole tile (the forest runs on into the next tile)
            var groves = HexScatter(rng, rng.Next(4, 6), a * 0.8f, 0.34f * size, new List<Vector2>());
            var reach = groves.ConvertAll(_ => size * Range(rng, 0.2f, 0.3f));
            float Grove(Vector2 p)
            {
                float m = -1f;
                for (int i = 0; i < groves.Count; i++)
                {
                    var d = p - groves[i];
                    float rag = 1f + 0.6f * (Mathf.PerlinNoise(seed + d.x / size * 5f, seed + d.y / size * 5f) - 0.5f);
                    m = Mathf.Max(m, 1f - d.magnitude / (reach[i] * rag));
                }
                return m;
            }
            // a pool in a glade at the edge of a grove (Sword Peak Pond)
            Vector2? pool = null; float poolR = size * Range(rng, 0.07f, 0.09f);
            if (rng.NextDouble() < 0.75)
            {
                float ang = Range(rng, 0f, Mathf.PI * 2f);
                var q = groves[0] + new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * reach[0] * 0.7f;
                if (InHex(q, a * 0.7f)) pool = q;
            }

            // the pillars: scattered loosely through the groves (lanes left open by a winding band of
            // noise), now and then a clump of two or three grown together; each stays on the tile
            var pillars = new List<(Vector2 p, float r, float g)>();
            int want = rng.Next(22, 30);
            bool Clear(Vector2 p, float r, float spread) =>
                InHex(p, a * 0.97f - r * 1.3f) && !(pool is Vector2 pp && (p - pp).magnitude < poolR + r + 0.01f * size)
                && !pillars.Exists(o => (o.p - p).magnitude < (o.r + r) * spread);
            for (int tries = 0; tries < 600 && pillars.Count < want; tries++)
            {
                var p = new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * a * 0.95f;
                float g = Grove(p);
                if (g <= 0.05f) continue;
                if (Mathf.Abs(Mathf.PerlinNoise(seed + p.x / size * 4f, seed * 0.5f + p.y / size * 4f) - 0.5f) < 0.06f) continue; // a lane
                float r = size * Range(rng, 0.045f, 0.075f) * Mathf.Lerp(0.85f, 1.25f, g);
                if (!Clear(p, r, Range(rng, 1.3f, 2.2f))) continue;
                pillars.Add((p, r, g));
                if (rng.NextDouble() < 0.3)
                    for (int k = rng.Next(1, 3); k > 0; k--)
                    {
                        float ang = Range(rng, 0f, Mathf.PI * 2f), r2 = r * Range(rng, 0.55f, 0.85f);
                        var q = p + new Vector2(Mathf.Cos(ang), Mathf.Sin(ang)) * (r + r2) * 0.75f;
                        if (Clear(q, r2, 0.6f) && pillars.TrueForAll(o => o.p == p || (o.p - q).magnitude > (o.r + r2) * 1.2f))
                            pillars.Add((q, r2, g));
                    }
            }
            var holes = new List<(Vector2 p, float r)>();
            foreach (var (p, r, g) in pillars)
            {
                holes.Add((p, r * 0.9f));
                // most stand tall, a few low stumps among them
                float hgt = tall * (0.65f + 0.35f * Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(g * 2f)))
                          * (0.7f + 0.5f * Mathf.PerlinNoise(seed + p.x / size * 7f, seed - p.y / size * 7f)) * (rng.NextDouble() < 0.15 ? Range(rng, 0.4f, 0.6f) : Range(rng, 0.85f, 1.15f));
                hgt = Mathf.Clamp(hgt, r * 6f, r * 22f); // no needles
                float foot = FootY(ground, p, r);
                var rock = Shade(rng, Color.Lerp(CliffGrey, KarstStain, Range(rng, 0f, 0.3f)), 0.06f);
                bool fin = rng.NextDouble() < 0.22;
                float stretch = fin ? Range(rng, 1.6f, 2.4f) : Range(rng, 1f, 1.35f);
                float stretchAngle = fin ? th + Range(rng, -0.5f, 0.5f) : Range(rng, 0f, Mathf.PI);
                var along = new Vector2(Mathf.Sin(stretchAngle), Mathf.Cos(stretchAngle));
                double top = rng.NextDouble();
                bool table = top < 0.25;          // snapped off: a flat, broken table
                bool knob  = !table && top < 0.5; // weathered round: a blunt knob, perhaps a stub on it
                // the shaft, its shoulders rounding in under the top
                float body = hgt * (table ? Range(rng, 0.9f, 0.97f) : knob ? Range(rng, 0.85f, 0.95f) : Range(rng, 0.8f, 0.88f));
                float taper = Range(rng, 0.82f, 0.95f); // wide right up to the top
                AddSpire(b, rng, size, p, foot, new Spire
                {
                    radius = fin ? r * 0.8f : r, height = body, sharp = false,
                    dome = table ? Range(rng, 0.02f, 0.05f) : knob ? Range(rng, 0.2f, 0.35f) : Range(rng, 0.05f, 0.1f), taper = taper, // (above 0.15 it rounds in from low down)
                    notch = Range(rng, 0.04f, 0.14f), notchAt = Range(rng, 0.04f, 0.3f), ledges = rng.Next(0, 2), lean = Range(rng, 0f, 0.006f), // upright: the crown sits on its axis
                    flutes = rng.Next(5, 9), flute = Range(rng, 0.12f, 0.28f), stretch = stretch, stretchAngle = stretchAngle,
                    cover = 0.97f, stains = 1.6f, pale = 0.35f, jungle = 0f, rock = rock, sides = 10, rings = 8,
                });
                // the crown: knobs and horns of different heights and builds rising off the top (a
                // fin's along its length); a knob or a table gets at most a stub or two
                float topR = r * taper * (fin ? 0.8f : 1f);
                int horns = table ? (rng.NextDouble() < 0.5 ? 1 : 0) : knob ? rng.Next(0, 2) : rng.Next(3, 6);
                float spin = Range(rng, 0f, Mathf.PI * 2f);
                float rest = hgt - body;
                for (int k = 0; k < horns; k++)
                {
                    bool small = table || knob;
                    float hr = topR * (small ? Range(rng, 0.3f, 0.45f) : Range(rng, 0.32f, 0.52f));
                    float hh = small ? Range(rng, 0.03f, 0.06f) * hgt : rest * (k == 0 ? Range(rng, 1f, 1.6f) : Range(rng, 0.3f, 1f)); // ragged: no two alike
                    // within the top, so no horn overhangs the shaft's edge
                    float room = Mathf.Max(0f, topR * 0.85f - hr);
                    var off = fin ? along * Range(rng, -1f, 1f) * Mathf.Max(0f, topR * stretch * 0.75f - hr)
                            : small ? new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * room * 0.5f
                            : new Vector2(Mathf.Cos(spin + k * Mathf.PI * 2f / horns), Mathf.Sin(spin + k * Mathf.PI * 2f / horns)) * room * Range(rng, 0.5f, 1f); // round the rim
                    bool sharp = rng.NextDouble() < 0.3;
                    AddSpire(b, rng, size, p + off, foot + body * Range(rng, 0.8f, 0.88f), new Spire
                    {
                        radius = hr, height = hh + body * 0.16f, sharp = sharp, dome = sharp ? Range(rng, 0.3f, 0.5f) : Range(rng, 0.16f, 0.35f),
                        taper = Range(rng, 0.7f, 0.9f), notch = 0f, ledges = 0, lean = Range(rng, 0.02f, 0.08f),
                        flutes = rng.Next(4, 7), flute = Range(rng, 0.12f, 0.22f), stretch = fin ? Range(rng, 1.2f, 1.6f) : Range(rng, 1f, 1.1f), stretchAngle = fin ? stretchAngle : float.NaN,
                        cover = 0.97f, stains = 1.6f, pale = 0.35f, jungle = 0f, rock = rock * Range(rng, 0.96f, 1.04f), sides = 9, rings = 6,
                    });
                }
            }
            if (pool is Vector2 pc)
            {
                AddPond(b, rng, new Vector3(pc.x, ground(pc) + 0.012f * size, pc.y), poolR, Shade(rng, Color.Lerp(GorgeRiver, CenoteBlue, 0.4f), 0.05f));
                holes.Add((pc, poolR * 1.05f));
                // a pillar standing in the water, its top split in two
                var bp = pc + u * poolR * 0.35f;
                float ph = tall * Range(rng, 0.55f, 0.7f), pr = size * 0.04f;
                AddSpire(b, rng, size, bp, ground(pc) - 0.01f * size, new Spire
                {
                    radius = pr, height = ph * 0.8f, sharp = false, dome = 0.25f, taper = 0.8f, notch = 0.15f, notchAt = 0.06f,
                    ledges = 0, lean = 0.02f, flutes = 6, flute = 0.25f, stretch = 1.6f, stretchAngle = th, cover = 0.97f, stains = 1.6f, jungle = 0f,
                    rock = CliffGrey, pale = 0.35f, sides = 12, rings = 8,
                });
                for (int k = 0; k < 2; k++)
                    AddSpire(b, rng, size, bp + u * (k == 0 ? -0.35f : 0.4f) * pr, ground(pc) + ph * 0.72f, new Spire
                    {
                        radius = pr * Range(rng, 0.45f, 0.6f), height = ph * (k == 0 ? 0.28f : 0.18f), sharp = k == 0, dome = 0.55f, taper = 0.75f,
                        notch = 0f, ledges = 0, lean = Range(rng, 0.03f, 0.08f), flutes = 4, flute = 0.2f, stretch = 1.2f, stretchAngle = th,
                        cover = 0.97f, stains = 1.6f, pale = 0.35f, jungle = 0f, rock = CliffGrey, sides = 9, rings = 6,
                    });
            }
            // grey pavement, soil pockets and forest in the lanes and round the groves
            AddKarstFloor(b, rng, size, ground, holes);
        }

        // ---- Drowned towers: sheer towers out of a shallow sea, undercut by the waves at the waterline

        static void AddDrownedTowers(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float a = size * 0.8660254f;
            var spots = HexScatter(rng, rng.Next(11, 16), a * 0.84f, 0.12f * size, new List<Vector2>());
            foreach (var p in spots)
            {
                float r = size * Range(rng, 0.045f, 0.1f);
                float foot = FootY(ground, p, r);
                float above = size * Range(rng, 0.16f, 0.46f) * Mathf.Lerp(0.6f, 1.1f, r / (0.1f * size));
                float hgt = above - foot;
                if (rng.NextDouble() < 0.2) // a low wooded islet
                {
                    AddDome(b, rng, size, p, foot, r, -foot + r * 0.6f, JungleClump(rng) * 0.9f, JungleClump(rng));
                    continue;
                }
                AddSpire(b, rng, size, p, foot, new Spire
                {
                    radius = r, height = hgt, taper = Range(rng, 0.55f, 0.85f), dome = Range(rng, 0.18f, 0.3f),
                    notch = Range(rng, 0.2f, 0.3f), notchAt = Mathf.Clamp01(-foot / hgt + 0.01f), // the wave-cut notch
                    ledges = rng.Next(1, 3), lean = Range(rng, 0f, 0.06f), flutes = rng.Next(5, 9), flute = Range(rng, 0.06f, 0.12f),
                    cover = Range(rng, 0.48f, 0.6f),
                });
                if (rng.NextDouble() < 0.25) // a pocket beach at the foot
                {
                    float ang = Range(rng, 0f, Mathf.PI * 2f);
                    var q = p + new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * r * 1.1f;
                    AddBlob(b, rng, new Vector3(q.x, 0.002f * size, q.y), r * 0.5f, 0.12f, 1, Shade(rng, Sand, 0.05f), true);
                }
            }
        }
    }
}
