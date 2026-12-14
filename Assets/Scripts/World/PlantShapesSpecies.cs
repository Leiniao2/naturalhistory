using UnityEngine;

namespace NaturalHistory.World
{
    // Species drawn after their own dossiers (tools/dossiers/plants/<id>.md), by plants.json
    // "shape", rather than with their form's generic shape. An empty or unknown shape gives the
    // form's default, so the other species of the form are unchanged.
    //   Bjuvia        (Triassic cycad) a slim column armoured in diamond leaf-base cushions, ~0.7 of
    //                 the height, under a shuttlecock of big undivided strap leaves (Taeniopteris) with
    //                 torn margins; a loose tuft of seed leaves with orange seeds in the middle
    //   Cycas         a cushioned trunk under a flat shuttlecock of stiff comb fronds; one felted
    //                 female head ringed with seeds, or one upright male cone
    //   Ctenis        a stout trunk under long arching fronds of broad, blunt leaflets (Cycad form)
    //   GiantSequoia  a vast, fluted, buttress-flared red column under a lumpy, blunt dome
    //   CoastRedwood  a tall red column under a narrow, ragged column of drooping sprays (Conifer form)
    //   BrazilNut     a clean pale column forking into ~3 limbs under an open dome
    //   Kapok         plank buttresses, a smooth grey column, tiered level limbs, a flat umbrella;
    //   KapokSeed     the same leafless, hung with split husks spilling floss
    //   Meranti       a tall clean bole on low buttresses under a cauliflower crown of florets
    //   Bombax        whorled tiers of sinuous limbs, leafless and flecked with red cups (Broadleaf form)
    // The emergent broadleaves grow few to a tile and big (PlantShapesFine.cs BigTree). The
    // broadleaves are drawn before their species' tall/wide stretch (PlantLooks.cs ApplyShape), so
    // their proportions are set to come out right after it.
    public static partial class MapFeatureMeshes
    {
        static readonly Color CycadArmour  = new(0.46f, 0.41f, 0.34f);
        static readonly Color CycadStrap   = new(0.22f, 0.42f, 0.18f);
        static readonly Color SporophyllTan = new(0.62f, 0.46f, 0.28f);

        // ---- Cycads ----

        static void AddShapedCycad(Builder b, System.Random rng, Vector3 root, float s, string shape)
        {
            switch (shape)
            {
                case "Bjuvia":
                    AddBjuvia(b, rng, root, s);
                    break;
                case "Cycas":
                    AddCycasTree(b, rng, root, s);
                    break;
                case "Ctenis":
                    AddCtenis(b, rng, root, s);
                    break;
                default:
                    AddCycad(b, rng, root, s);
                    break;
            }
        }

        // A trunk clothed in leaf-base cushions: a grid of `around` x `rows` corners round the
        // column, every other one pushed out, so the faces between them make a spiral of diamond
        // bosses (lit on top, dark in the grooves). Tapers from r0 to r1, swelling a little at the foot.
        static void CushionTrunk(Builder b, System.Random rng, Vector3 root, Vector3 top, float r0, float r1, int around, int rows, float boss, Color color)
        {
            var axis = top - root;
            var (u, v) = Across(axis);
            float spin = Range(rng, 0f, Mathf.PI * 2f);
            var p = new Vector3[rows + 1, around];
            for (int i = 0; i <= rows; i++)
            {
                float t = i / (float)rows;
                float r = Mathf.Lerp(r0, r1, t) * (1f + 0.18f * Mathf.Pow(1f - t, 6f)); // the swollen foot
                for (int j = 0; j < around; j++)
                {
                    // corners pushed out and in like a chequerboard, so each boss is a little pyramid
                    // and its four faces, lit and shaded differently, make a diamond
                    float a = spin + j * Mathf.PI * 2f / around + t * 0.35f;
                    float k = (i + j) % 2 == 0 ? 1f + boss : 1f - boss * 0.5f;
                    p[i, j] = root + axis * t + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * r * k * Range(rng, 0.97f, 1.03f);
                }
            }
            for (int i = 0; i < rows; i++)
            {
                var inside = root + axis * ((i + 0.5f) / rows);
                for (int j = 0; j < around; j++)
                {
                    int j1 = (j + 1) % around;
                    // split each quad across its pushed-out corners, so the faces fold round the bosses
                    var c = color * (0.85f + 0.25f * Hash01(p[i, j] * 7f));
                    if ((i + j) % 2 == 0)
                    {
                        b.AddTri(p[i, j], p[i, j1], p[i + 1, j1], c, inside, 0.6f);
                        b.AddTri(p[i, j], p[i + 1, j1], p[i + 1, j], c * 0.9f, inside, 0.6f);
                    }
                    else
                    {
                        b.AddTri(p[i, j], p[i, j1], p[i + 1, j], c * 0.9f, inside, 0.6f);
                        b.AddTri(p[i, j1], p[i + 1, j1], p[i + 1, j], c, inside, 0.6f);
                    }
                }
            }
        }

        // An undivided strap leaf (Taeniopteris) from `root`, leaving at `rise` radians above the
        // horizontal toward `dir` and arching down by `droop` (fraction of its length) at the tip:
        // nearly parallel-sided with a rounded end, a paler midrib, and the margins torn into
        // strips (every other station notched in), like a banana leaf.
        static void StrapLeaf(Builder b, Vector3 root, Vector3 dir, float length, float width, float rise, float droop, Color color, bool torn)
        {
            var side = Vector3.Cross(Vector3.up, dir).normalized;
            var start = (dir * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise)).normalized;
            Vector3 At(float t) => root + start * length * t - Vector3.up * droop * length * t * t;
            const int n = 7;
            var below = root - Vector3.up * length;
            int first = b.VertexCount;
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n;
                var m = At(t);
                var along = (At(Mathf.Min(1f, t + 0.05f)) - At(Mathf.Max(0f, t - 0.05f))).normalized;
                var up = Vector3.Cross(side, along).normalized;
                if (up.y < 0f) up = -up;
                // nearly parallel-sided, narrowing at the foot and rounding off at the tip
                float w = width * (t < 0.15f ? Mathf.Lerp(0.35f, 1f, t / 0.15f) : t > 0.8f ? Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow((t - 0.8f) / 0.2f, 2f))) : 1f);
                if (torn && i % 2 == 1 && t > 0.2f && t < 0.9f) w *= 0.62f; // torn into strips
                var c = color * Mathf.Lerp(1.02f, 0.86f, t); c.a = 0f;
                var mc = Color.Lerp(c, Color.white, 0.15f); mc.a = 0f;
                b.AddVertex(m + up * width * 0.12f, up, mc); // the keel of the midrib
                for (int k = -1; k <= 1; k += 2)
                {
                    var e = m + side * (w * k) - up * width * 0.1f;
                    var ce = c * 0.9f; ce.a = 0f;
                    b.AddVertex(e, (up + side * (0.4f * k)).normalized, ce);
                }
            }
            for (int i = 0; i < n; i++)
            {
                int m0 = first + i * 3, l0 = m0 + 1, r0 = m0 + 2, m1 = m0 + 3, l1 = m1 + 1, r1 = m1 + 2;
                b.AddSharedTri(m0, l0, l1, below); b.AddSharedTri(m0, l1, m1, below);
                b.AddSharedTri(m0, m1, r1, below); b.AddSharedTri(m0, r1, r0, below);
            }
        }

        // A loose tuft of seed leaves (megasporophylls) in the middle of a cycad's crown: felted
        // tan stalks curving up and out, each with orange seeds along its sides and a small
        // sterile blade at the tip. `len` is a seed leaf's length.
        static void SeedLeafTuft(Builder b, System.Random rng, Vector3 at, int count, float len, Color tan, Color seed)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < count; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / count + Range(rng, -0.2f, 0.2f);
                var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float tilt = Range(rng, 0.35f, 0.75f); // radians from upright
                var dir = (Vector3.up * Mathf.Cos(tilt) + outward * Mathf.Sin(tilt)).normalized;
                var mid = at + dir * len * 0.55f;
                var tip = mid + (dir + outward * 0.4f).normalized * len * 0.45f;
                AddLimb(b, at, mid, len * 0.07f, len * 0.06f, tan * Range(rng, 0.9f, 1.08f));
                AddLimb(b, mid, tip, len * 0.06f, len * 0.02f, tan * Range(rng, 0.9f, 1.08f));
                Bead(b, tip, new Vector3(len * 0.12f, len * 0.2f, len * 0.05f), tan * 1.08f, (tip - mid).normalized); // the sterile blade
                var (u, _) = Across(dir);
                for (int k = 0; k < 2; k++) // seeds in two rows down the stalk
                    for (int side = -1; side <= 1; side += 2)
                        Bead(b, Vector3.Lerp(at, mid, 0.45f + 0.4f * k) + u * side * len * 0.09f, Vector3.one * len * 0.075f,
                             seed * Range(rng, 0.9f, 1.1f), dir); // (20 faces: they are small)
            }
        }

        // Bjuvia simplex (dossier: tools/dossiers/plants/bjuvia.md; MUSE Trento restoration): trunk
        // ~0.7 of the height and ~7x as tall as thick, crown spread ~0.45 of the height, leaves
        // ~0.25 of the height and ~4x as long as wide.
        static void AddBjuvia(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.4f, 0.5f);
            float trunkH = 0.68f * H;
            float r = trunkH / 14f;
            var top = root + up * trunkH + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.03f * trunkH;
            CushionTrunk(b, rng, root - up * 0.01f * s, top, r * 1.12f, r * 0.92f, 8, 24, 0.14f, Shade(rng, CycadArmour));
            AddBlob(b, rng, top, r * 1.1f, 0.6f, 1, Shade(rng, CycadArmour) * 0.8f); // the crown's woolly apex
            // the crown: a spiral of leaves, youngest (erect) at the top, oldest (drooping) outside
            var leaf = L(CycadStrap);
            int n = rng.Next(28, 35);
            float golden = 2.39996f, a0 = Range(rng, 0f, Mathf.PI * 2f);
            float len = 0.27f * H;
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1);               // 0 oldest, 1 youngest
                float a = a0 + i * golden;
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float rise = Mathf.Lerp(-0.1f, 1.35f, Mathf.Pow(t, 0.8f)) + Range(rng, -0.12f, 0.12f); // drooping .. nearly upright
                float droop = Mathf.Lerp(0.5f, 0.08f, t);
                float l = len * Mathf.Lerp(1f, 0.72f, t * t) * Range(rng, 0.88f, 1.1f);
                var foot = top + dir * r * 0.6f + up * Mathf.Lerp(-0.35f, 0.4f, t) * r;
                StrapLeaf(b, foot, dir, l, l * 0.15f, rise, droop, Shade(rng, leaf, 0.08f) * Mathf.Lerp(0.9f, 1.12f, t), torn: true);
            }
            if (showCones) SeedLeafTuft(b, rng, top + up * r * 0.5f, rng.Next(6, 9), 0.09f * H, SporophyllTan, Sporangium);
        }

        // ---- Giant conifers and emergent trees ----

        static readonly Color SequoiaBark  = new(0.76f, 0.43f, 0.26f);
        static readonly Color SequoiaLeaf  = new(0.30f, 0.50f, 0.34f);

        // A big trunk as one lofted surface: rings of `around` corners at the heights `ts` (0 foot,
        // 1 top) with radii `rs`, the ring scaled by `flute` vertical furrows (ridges lighter, the
        // furrows dark) and, toward the foot, `lobes` root buttresses swelling out by `flare` (the
        // flare fading by `flareTop`). Bends by `lean` toward the top. Returns nothing; shades smooth.
        static void LoftTrunk(Builder b, System.Random rng, Vector3 root, float H, float[] ts, float[] rs, int around, int flute, float furrow,
                              int lobes, float flare, float flareTop, Vector3 lean, Color bark)
        {
            float spin = Range(rng, 0f, Mathf.PI * 2f), lobeSpin = Range(rng, 0f, Mathf.PI * 2f);
            var lobeAmp = new float[Mathf.Max(1, lobes)];
            for (int k = 0; k < lobeAmp.Length; k++) lobeAmp[k] = Range(rng, 0.6f, 1.25f);
            int rows = ts.Length;
            var idx = new int[rows, around + 1];
            for (int i = 0; i < rows; i++)
            {
                float t = ts[i];
                var c = root + Vector3.up * t * H + lean * t * t;
                float fl = flareTop > 0f ? Mathf.Pow(Mathf.Clamp01(1f - t / flareTop), 2f) : 0f;
                for (int j = 0; j <= around; j++)
                {
                    float a = spin + j * Mathf.PI * 2f / around;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float rib = Mathf.Cos(flute * a + t * 1.3f);           // ridges and furrows
                    float lobe = 0f;
                    if (lobes > 0)
                    {
                        float la = (a - lobeSpin) * lobes / (Mathf.PI * 2f);
                        int li = ((int)Mathf.Floor(la) % lobes + lobes) % lobes;
                        float f = la - Mathf.Floor(la);
                        lobe = Mathf.Pow(Mathf.Max(0f, Mathf.Sin(f * Mathf.PI)), 3f) * lobeAmp[li];
                    }
                    float r = rs[i] * (1f + furrow * rib) * (1f + flare * fl * lobe) * (1f + flare * fl * 0.15f);
                    var n = (d + Vector3.up * 0.15f * (rs[Mathf.Max(0, i - 1)] - rs[Mathf.Min(rows - 1, i + 1)]) / Mathf.Max(1e-4f, rs[i])).normalized;
                    var col = bark * (0.88f + 0.22f * rib) * (0.9f + 0.2f * Hash01(c * 3f + d)) * Mathf.Lerp(0.82f, 1f, Mathf.Clamp01(t * 6f));
                    col.a = 1f;
                    idx[i, j] = b.AddVertex(c + d * r, n, col);
                }
            }
            for (int i = 0; i < rows - 1; i++)
            {
                var inside = root + Vector3.up * (ts[i] + ts[i + 1]) * 0.5f * H + lean * ts[i] * ts[i];
                for (int j = 0; j < around; j++)
                {
                    b.AddSharedTri(idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], inside);
                    b.AddSharedTri(idx[i, j], idx[i + 1, j + 1], idx[i + 1, j], inside);
                }
            }
        }

        // The point on a loft trunk's axis at height t (as LoftTrunk)
        static Vector3 TrunkAt(Vector3 root, float H, Vector3 lean, float t) => root + Vector3.up * t * H + lean * t * t;

        // Giant sequoia (dossier: tools/dossiers/plants/sequoiadendron.md; General Sherman): height :
        // basal diameter ~8, a flare with root swellings in the lowest ~6%, the bole barely tapering
        // (0.45 of the base at the crown's foot); the crown from ~0.5 H, ~0.36 H wide, a lumpy upright
        // dome of 3-6 masses on a few huge limbs that leave level and turn up, blunt at the top.
        static void AddGiantSequoia(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.95f, 1.1f);
            float rb = H / 13f;                                   // base radius, flare included
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.02f * H;
            var bark = Shade(rng, SequoiaBark, 0.06f);
            float crownBase = Range(rng, 0.46f, 0.54f);
            LoftTrunk(b, rng, root - up * 0.02f * H, H * 1.02f,
                      new[] { 0f, 0.02f, 0.05f, 0.09f, 0.2f, 0.35f, 0.5f, 0.65f, 0.8f, 0.92f },
                      new[] { rb * 0.66f, rb * 0.62f, rb * 0.57f, rb * 0.54f, rb * 0.51f, rb * 0.48f, rb * 0.44f, rb * 0.36f, rb * 0.25f, rb * 0.1f },
                      12, 7, 0.06f, 5, 1.1f, 0.15f, lean, bark);
            // the limbs: few and huge, leaving level (or drooping a little), turning up at the ends
            var leaf = L(SequoiaLeaf);
            var tips = new System.Collections.Generic.List<Vector3>();
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            int limbs = rng.Next(7, 10);
            for (int i = 0; i < limbs; i++)
            {
                float t = Mathf.Lerp(crownBase + 0.02f, 0.84f, i / (float)(limbs - 1)) + Range(rng, -0.03f, 0.03f);
                float a = a0 + i * 2.39996f;
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = TrunkAt(root, H, lean, t);
                float reach = H * Mathf.Lerp(0.15f, 0.08f, (t - crownBase) / (0.9f - crownBase)) * Range(rng, 0.85f, 1.15f);
                float rr = rb * Mathf.Lerp(0.2f, 0.12f, t);
                var elbow = from + dir * reach * 0.6f - up * reach * Range(rng, 0f, 0.12f);
                var tip = elbow + (dir * 0.45f + up).normalized * reach * 0.55f;
                AddLimb(b, from, elbow, rr, rr * 0.75f, bark * 0.95f);
                AddLimb(b, elbow, tip, rr * 0.75f, rr * 0.35f, bark * 0.95f);
                tips.Add(tip);
            }
            // the crown: dense rounded clouds of foliage on the limb ends, filled in round the
            // trunk as an upright, lumpy ellipsoid, rounded (not pointed) at the top
            float cw = 0.18f * H;                                   // crown half-width
            foreach (var tip in tips) // a cloud of 2-3 clumps on each limb end, the limb showing beneath
                for (int k = 0, m = rng.Next(3, 5); k < m; k++)
                    AddBlob(b, rng, tip + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.4f, 0.9f), Range(rng, -1f, 1f)) * 0.04f * H,
                            H * Range(rng, 0.042f, 0.058f), 0.8f, 1, leaf * Range(rng, 0.88f, 1.12f));
            int fills = rng.Next(8, 11); // clumps close round the upper trunk, so it isn't hollow
            for (int i = 0; i < fills; i++)
            {
                float t = Mathf.Lerp(crownBase + 0.15f, 0.95f, (i + Range(rng, 0f, 0.8f)) / fills);
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var at = TrunkAt(root, H, lean, t) + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * cw * Range(rng, 0.2f, 0.45f);
                AddBlob(b, rng, at, H * Range(rng, 0.05f, 0.068f), 0.85f, 1, leaf * Range(rng, 0.85f, 1.02f) * (1f + 0.12f * t));
            }
            AddBlob(b, rng, TrunkAt(root, H, lean, 0.96f), H * 0.045f, 0.9f, 1, leaf * 1.1f); // the blunt top
        }

        static readonly Color BrazilNutBark = new(0.62f, 0.60f, 0.55f);
        static readonly Color BrazilNutLeaf = new(0.30f, 0.47f, 0.24f);

        // A branch from `from` along `dir` (any direction) of length `len` and foot radius `r`, in
        // three wavy segments, forking `depth` more times into two or three; the ends of the last
        // twigs, which bend over and droop by `droop`, go into `tips`.
        static void Branch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, float droop, Color bark,
                           System.Collections.Generic.List<Vector3> tips)
        {
            var (u, v) = Across(dir);
            var p = from;
            var d = dir.normalized;
            for (int k = 0; k < 3; k++)
            {
                float t1 = (k + 1) / 3f;
                // wander a little, and bend over toward the end of the finest twigs
                d = (d + (u * Range(rng, -1f, 1f) + v * Range(rng, -1f, 1f)) * 0.18f + Vector3.down * (depth == 0 ? droop * t1 : 0f)).normalized;
                var q = p + d * len / 3f;
                AddLimb(b, p, q, Mathf.Lerp(r, r * 0.6f, k / 3f), Mathf.Lerp(r, r * 0.6f, t1), bark);
                p = q;
            }
            if (depth <= 0) { tips.Add(p); return; }
            int n = rng.Next(2, 4);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / n;
                var nd = (d * 1.1f + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * 0.75f).normalized;
                Branch(b, rng, p, nd, len * Range(rng, 0.55f, 0.72f), r * 0.6f, depth - 1, droop, bark, tips);
            }
        }

        // Brazil nut (dossier: tools/dossiers/plants/bertholletia.md). Drawn before the species'
        // stretch (tall 1.35, wide 0.9, WoodyStretch 1.2), so after it: a straight, pale grey column
        // ~28x as tall as thick with no buttresses (a slight flare), clear for ~half the height,
        // forking into 2-4 (mostly 3) limbs rising 30-45 degrees from upright, branching again into
        // wavy boughs whose tips droop; an open dome ~0.65 H wide and ~0.4 H deep of leaf clumps at
        // the branch ends, with gaps. (Its big capsules: fruitForm Ball, dangling at the tips.)
        static void AddBrazilNut(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.7f, 0.8f);
            var bark = Shade(rng, BrazilNutBark, 0.06f);
            var leaf = L(Color.Lerp(BrazilNutLeaf, LeafLight, Range(rng, 0f, 0.15f)));
            float fork = Range(rng, 0.5f, 0.56f) * H;
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.015f * H;
            var top = root + up * fork + lean;
            LoftTrunk(b, rng, root - up * 0.01f * s, fork / 0.99f, new[] { 0f, 0.03f, 0.08f, 0.4f, 1f },
                      new[] { 0.026f * s, 0.024f * s, 0.022f * s, 0.021f * s, 0.019f * s }, 8, 5, 0.03f, 0, 0f, 0f, lean, bark);
            // the limbs: 2-4 (mostly 3) rising from the fork to elbows under the crown, each feeding
            // a sector of the dome through wavy boughs to the twig ends
            int limbs = rng.NextDouble() < 0.15 ? 2 : rng.NextDouble() < 0.8 ? 3 : 4;
            float a0 = Range(rng, 0f, Mathf.PI * 2f), R = H * Range(rng, 0.5f, 0.58f);
            for (int i = 0; i < limbs; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / limbs + Range(rng, -0.25f, 0.25f);
                var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var elbow = top + outward * R * Range(rng, 0.3f, 0.4f) + up * H * Range(rng, 0.17f, 0.22f);
                var mid = Vector3.Lerp(top, elbow, 0.5f) + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.02f * H;
                AddLimb(b, top, mid, 0.016f * s, 0.013f * s, bark);
                AddLimb(b, mid, elbow, 0.013f * s, 0.01f * s, bark);
                int twigs = rng.Next(8, 11);
                for (int k = 0; k < twigs; k++)
                {
                    float ta = a + Range(rng, -1f, 1f) * Mathf.PI / limbs;
                    float d = R * Mathf.Sqrt(Range(rng, 0.15f, 1f));
                    var tip = root + lean + new Vector3(Mathf.Cos(ta) * d, H * (0.97f - 0.3f * (d / R) * (d / R)) + Range(rng, -0.03f, 0.03f) * H, Mathf.Sin(ta) * d);
                    var bend = Vector3.Lerp(elbow, tip, 0.55f) + up * H * Range(rng, 0.02f, 0.06f);
                    AddLimb(b, elbow, bend, 0.008f * s, 0.006f * s, bark);
                    AddLimb(b, bend, tip, 0.006f * s, 0.003f * s, bark);
                    // a clump of leaves over each twig end, flattened, lighter where the sun is
                    float k01 = 1f - d / R;
                    AddBlob(b, rng, tip + up * 0.015f * H, H * Range(rng, 0.12f, 0.15f), 0.55f, 1, leaf * Range(rng, 0.88f, 1.06f) * (0.94f + 0.14f * k01));
                }
            }
            for (int i = 0, n = rng.Next(4, 6); i < n; i++) // and the middle of the dome, so it closes over the fork
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = R * Range(rng, 0f, 0.45f);
                AddBlob(b, rng, root + lean + new Vector3(Mathf.Cos(a) * d, H * Range(rng, 0.9f, 0.98f), Mathf.Sin(a) * d), H * Range(rng, 0.13f, 0.16f), 0.55f, 1,
                        leaf * Range(rng, 1f, 1.1f));
            }
        }

        static readonly Color KapokBark = new(0.66f, 0.65f, 0.60f);
        static readonly Color KapokLeaf = new(0.36f, 0.56f, 0.26f);
        static readonly Color KapokHusk = new(0.98f, 0.72f, 0.38f); // (bright enough, even shaded, that ApplyAccent leaves it tan)

        // Thin plank buttresses round a trunk's foot: `count` fins, each a thin wedge from the trunk
        // (up to `height`) out along the ground to `reach`, its top edge sweeping down in a concave
        // curve. `r` is the trunk's radius there.
        static void PlankButtresses(Builder b, System.Random rng, Vector3 root, float r, float height, float reach, int count, Color bark)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < count; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / count + Range(rng, -0.25f, 0.25f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var side = Vector3.Cross(Vector3.up, d) * r * 0.2f;
                float h = height * Range(rng, 0.7f, 1.15f), far = reach * Range(rng, 0.75f, 1.2f);
                // the top edge: from high on the trunk curving down to the ground at the fin's tip
                const int n = 4;
                var top = new Vector3[n + 1];
                for (int k = 0; k <= n; k++)
                {
                    float t = k / (float)n;
                    top[k] = root + d * Mathf.Lerp(r * 0.7f, far, t) + Vector3.up * h * Mathf.Pow(1f - t, 2.2f) - Vector3.up * 0.01f * height;
                }
                var c = bark * Range(rng, 0.92f, 1.05f);
                var inside = root + d * r * 0.5f + Vector3.up * h * 0.2f;
                var foot0 = root + d * r * 0.7f - Vector3.up * 0.01f * height;
                for (int k = 0; k < n; k++)
                {
                    var g0 = Vector3.Lerp(foot0, new Vector3(top[n].x, foot0.y, top[n].z), k / (float)n);
                    var g1 = Vector3.Lerp(foot0, new Vector3(top[n].x, foot0.y, top[n].z), (k + 1f) / n);
                    for (int sgn = -1; sgn <= 1; sgn += 2) // the two faces of the plank
                    {
                        var o = side * sgn * (1f - k / (float)n * 0.6f);
                        b.AddTri(g0 + o, top[k] + o, top[k + 1] + o, c * (sgn < 0 ? 0.88f : 1f), inside + side * -sgn * 3f);
                        b.AddTri(g0 + o, top[k + 1] + o, g1 + o, c * (sgn < 0 ? 0.88f : 1f), inside + side * -sgn * 3f);
                    }
                    b.AddQuad(top[k] + side, top[k + 1] + side * 0.6f, top[k + 1] - side * 0.6f, top[k] - side, c * 1.05f, inside - Vector3.up * h); // the rounded crest
                }
            }
        }

        // Kapok (dossier: tools/dossiers/plants/ceiba.md). Drawn before the species' stretch (ceiba:
        // tall 1.15, wide 1.2, WoodyStretch 1.2), so after it: a smooth pale grey column ~25x as tall
        // as thick, clear to ~0.58 H, on thin plank buttresses ~0.1 H high; 4-6 massive limbs in
        // tiers, 10-30 degrees above level, running far out and forking; a flat-topped, airy umbrella
        // ~0.9 H wide and ~0.35 H deep of thin, flat leaf sprays. `seed`: the same tree leafless in
        // the dry season, its bare twigs hung with burst pods spilling white floss (the crown colour).
        static void AddKapok(Builder b, System.Random rng, Vector3 root, float s, bool seed)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.62f, 0.7f);
            var bark = Shade(rng, KapokBark, 0.05f);
            float fork = Range(rng, 0.55f, 0.6f) * H, R = H * Range(rng, 0.48f, 0.55f);
            float r = H / 34f;
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.01f * H;
            LoftTrunk(b, rng, root - up * 0.01f * s, fork / 0.99f, new[] { 0f, 0.04f, 0.12f, 0.5f, 0.85f, 1f },
                      new[] { r * 1.35f, r * 1.2f, r * 1.08f, r * 1.02f, r * 1.05f, r * 1.12f }, 9, 4, 0.025f, 0, 0f, 0f, lean, bark);
            PlankButtresses(b, rng, root, r * 1.2f, 0.12f * H, r * 5.5f, rng.Next(5, 8), bark * 0.95f);
            var top = root + up * fork + lean;
            // the limbs: in two tiers, nearly level, each a heavy bough out toward the rim that
            // forks into lighter ones, the twigs fanning out flat under the umbrella
            var twigEnds = new System.Collections.Generic.List<Vector3>();
            int limbs = rng.Next(4, 7);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < limbs; i++)
            {
                bool upper = i >= 3;
                float a = a0 + (upper ? (i - 3 + 0.5f) : i) * Mathf.PI * 2f / 3f + Range(rng, -0.25f, 0.25f);
                var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = upper ? top + up * H * Range(rng, 0.08f, 0.12f) : top;
                float reach = R * Range(rng, 0.62f, 0.78f) * (upper ? 0.85f : 1f);
                float rise = Range(rng, 0.18f, 0.5f); // radians above level
                var elbow = from + outward * reach * 0.55f + up * reach * 0.55f * Mathf.Tan(rise);
                var end = elbow + (outward + up * 0.12f).normalized * reach * 0.45f;
                float lr = r * (upper ? 0.6f : 0.75f);
                AddLimb(b, from, elbow, lr, lr * 0.72f, bark);
                AddLimb(b, elbow, end, lr * 0.72f, lr * 0.45f, bark);
                if (upper) AddLimb(b, top, from, r * 0.95f, r * 0.85f, bark); // the leader between the tiers
                // forks: lighter boughs spreading to the rim and up to the umbrella's flat top
                foreach (var start in new[] { elbow, end })
                    for (int k = 0, m = rng.Next(2, 4); k < m; k++)
                    {
                        float ta = a + Range(rng, -0.9f, 0.9f);
                        float d = Mathf.Min(R, (start - root).magnitude * 0f + new Vector2(start.x - root.x, start.z - root.z).magnitude + R * Range(rng, 0.15f, 0.4f));
                        var tip = root + lean + new Vector3(Mathf.Cos(ta) * d, H * (0.9f + Range(rng, -0.04f, 0.04f)) - 0.08f * H * (d / R) * (d / R), Mathf.Sin(ta) * d);
                        // a sinuous bough: out level first, sagging a little, then up to the canopy
                        var sag = Vector3.Lerp(start, tip, 0.5f) + new Vector3(0f, (start.y - tip.y) * 0.4f, 0f) + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.03f * H;
                        AddLimb(b, start, sag, lr * 0.45f, lr * 0.3f, bark);
                        AddLimb(b, sag, tip, lr * 0.3f, lr * 0.14f, bark);
                        twigEnds.Add(tip);
                    }
            }
            if (!seed)
            {
                // the umbrella: thin, flat sprays of palmate leaves over every twig end, light and
                // airy, flat on top, sun-bleached on top and shaded beneath
                var leaf = L(Color.Lerp(KapokLeaf, LeafLight, Range(rng, 0f, 0.3f)));
                foreach (var t in twigEnds)
                    for (int k = 0; k < 3; k++) // layered: a spray on the twig end, others a little below it
                        AddBlob(b, rng, t + new Vector3(Range(rng, -1f, 1f) * 0.07f, -k * 0.045f, Range(rng, -1f, 1f) * 0.07f) * H,
                                H * Range(rng, 0.1f, 0.13f) * (1f - 0.12f * k), 0.42f, 1, leaf * Range(rng, 0.9f, 1.08f) * (1f - 0.07f * k));
                return;
            }
            // in seed: a twiggy fringe on the bare boughs, and the burst pods hanging from them,
            // husks dark, their floss spilling out in white puffs (the crown colour, so the pods
            // AddFruitAndBlossom hangs on them sit among the floss)
            var floss = hasCrown ? crownColor : new Color(0.95f, 0.94f, 0.9f);
            foreach (var t in twigEnds)
            {
                for (int k = 0, m = rng.Next(4, 7); k < m; k++)
                {
                    // a twig fanning up and out, and along it the pods hanging straight down: tan,
                    // cigar-shaped husks (~4:1), some split with a puff of floss spilling below
                    var twig = t + new Vector3(Range(rng, -0.8f, 0.8f), Range(rng, 0.4f, 1.1f), Range(rng, -0.8f, 0.8f)) * 0.14f * H;
                    Rod(b, t, twig, r * 0.16f, r * 0.07f, bark, bark, false);
                    for (int f = 0; f < 2; f++) // and finer twigs off it, so the bare crown reads as a dense, rounded mesh
                    {
                        var from = Vector3.Lerp(t, twig, Range(rng, 0.3f, 0.8f));
                        Rod(b, from, from + new Vector3(Range(rng, -1f, 1f), Range(rng, 0.3f, 1f), Range(rng, -1f, 1f)) * 0.08f * H,
                            r * 0.09f, r * 0.04f, bark * 1.05f, bark, false);
                    }
                    for (int j = 0, pods = rng.Next(0, 3); j < pods; j++)
                    {
                        var at = Vector3.Lerp(t, twig, Range(rng, 0.35f, 1f));
                        float pl = H * Range(rng, 0.032f, 0.045f);
                        var husk = at - up * pl * 0.55f;
                        Bead(b, husk, new Vector3(pl * 0.13f, pl * 0.5f, pl * 0.13f), KapokHusk * Range(rng, 0.85f, 1f), Vector3.up);
                        if (rng.NextDouble() < 0.45)
                            AddBlob(b, rng, husk - up * pl * 0.45f, pl * Range(rng, 0.38f, 0.55f), 1.25f, 0, floss * Range(rng, 0.95f, 1.03f));
                    }
                }
            }
        }

        static readonly Color CycasLeaf  = new(0.14f, 0.36f, 0.14f);
        static readonly Color CycasYoung = new(0.36f, 0.56f, 0.22f);
        static readonly Color CycasFelt  = new(0.66f, 0.52f, 0.34f);

        // A crown of stiff pinnate cycad fronds round `top`: `n` fronds of length `len` in a
        // spiral, the youngest (inside, lighter) rising steeply, the oldest arching out and down;
        // `pinnae` leaflet pairs, leaflets `width` (half the frond's breadth, at its widest) long.
        static void CycadFrondCrown(Builder b, System.Random rng, Vector3 top, float trunkR, int n, float len, float width, int pinnae,
                                    float riseYoung, float riseOld, Color old, Color young)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1);                         // 0 oldest .. 1 youngest
                float a = a0 + i * 2.39996f;
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float e = Mathf.Lerp(riseOld, riseYoung, t) + Range(rng, -0.1f, 0.1f); // elevation, radians
                float l = len * Mathf.Lerp(1f, 0.8f, t * t) * Range(rng, 0.9f, 1.08f);
                float reach = l * Mathf.Cos(Mathf.Max(e, 0f)), rise = l * Mathf.Sin(Mathf.Max(e, 0f)) * 0.55f; // (AddFrond's rise is a control point: the frond peaks at ~0.6 of it)
                float droop = l * Mathf.Lerp(0.22f, 0.04f, t) + (e < 0f ? -e * l * 0.6f : 0f);
                var foot = top + dir * trunkR * 0.5f + Vector3.up * Mathf.Lerp(-0.4f, 0.3f, t) * trunkR;
                AddFrond(b, foot, dir, reach, rise, droop, width * Range(rng, 0.9f, 1.1f), Color.Lerp(old, young, t * t) * Range(rng, 0.92f, 1.06f),
                         FrondCut.Pinnate, pinnae);
            }
        }

        // Cycas (dossier: tools/dossiers/plants/cycas.md; C. revoluta): an armoured trunk ~0.6 of the
        // height and 4-5x as tall as thick, a shuttlecock of 24-34 stiff comb-like fronds each ~0.85x
        // the trunk, the crown ~1.1x as wide as the plant is tall; in its middle (when it shows its
        // cones) a female's felted tan head ringed with orange seeds, or a male's single upright cone.
        static void AddCycasTree(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.3f, 0.38f);
            float trunkH = H * Range(rng, 0.55f, 0.65f), r = trunkH / 7.5f;
            var top = root + up * trunkH + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.05f * trunkH;
            CushionTrunk(b, rng, root - up * 0.01f * s, top, r * 1.1f, r * 0.95f, 8, 14, 0.16f, Shade(rng, CycadTrunk));
            float len = trunkH * Range(rng, 0.95f, 1.1f);
            CycadFrondCrown(b, rng, top, r, rng.Next(24, 33), len, len * 0.13f, 18, 0.62f, -0.1f, L(CycasLeaf), L(CycasYoung)); // (18 leaflet pairs: enough to read as a comb, lighter tiles)
            if (!showCones) return;
            if (rng.NextDouble() < 0.65)
            {
                // female: a loose, felted tan head of seed leaves, orange seeds round its foot
                Bead(b, top + up * r * 0.35f, new Vector3(r * 0.95f, r * 0.7f, r * 0.95f), CycasFelt * Range(rng, 0.92f, 1.05f), up, 1);
                for (int k = 0, m = rng.Next(7, 11); k < m; k++)
                {
                    float a = k * Mathf.PI * 2f / m + Range(rng, -0.2f, 0.2f);
                    Bead(b, top + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r * 0.9f + up * r * Range(rng, 0.05f, 0.3f),
                         Vector3.one * r * 0.22f, Sporangium * Range(rng, 0.9f, 1.1f), up);
                }
            }
            else // male: one tall upright cone
                Bead(b, top + up * r * 1.6f, new Vector3(r * 0.45f, r * 1.7f, r * 0.45f), Sporangium * Range(rng, 0.85f, 1.0f), up, 1);
        }

        static readonly Color MerantiBark = new(0.56f, 0.50f, 0.42f);
        static readonly Color MerantiLeaf = new(0.26f, 0.44f, 0.20f);

        // Meranti, a dipterocarp emergent (dossier: tools/dossiers/plants/dipterocarp.md). Drawn
        // before the species' stretch (tall 1.3, wide 0.85, WoodyStretch 1.2), so after it: a very
        // straight, barely tapering grey-brown bole ~40x as tall as thick, clear to ~0.6 H, on low
        // plank buttresses; 3-6 limbs forking from one point and rising 30-50 degrees from upright;
        // a "cauliflower" crown ~0.42 H wide and ~0.35 H deep of 6-10 separate rounded florets.
        static void AddMeranti(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.66f, 0.74f);
            var bark = Shade(rng, MerantiBark, 0.05f);
            var leaf = L(Color.Lerp(MerantiLeaf, LeafLight, Range(rng, 0f, 0.2f)));
            float fork = Range(rng, 0.57f, 0.62f) * H, R = H * Range(rng, 0.42f, 0.48f);
            float r = H / 36f;
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.01f * H;
            LoftTrunk(b, rng, root - up * 0.01f * s, fork / 0.99f, new[] { 0f, 0.03f, 0.1f, 0.5f, 1f },
                      new[] { r * 1.3f, r * 1.15f, r * 1.05f, r * 0.98f, r * 0.9f }, 8, 5, 0.03f, 0, 0f, 0f, lean, bark);
            PlankButtresses(b, rng, root, r * 1.1f, 0.06f * H, r * 3.2f, rng.Next(4, 6), bark * 0.95f);
            var top = root + up * fork + lean;
            // the florets: rounded masses spread over a dome, each fed by a limb (or a fork of one)
            int florets = rng.Next(6, 11), limbs = Mathf.Min(florets, rng.Next(3, 7));
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var elbows = new Vector3[limbs];
            for (int i = 0; i < limbs; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / limbs + Range(rng, -0.2f, 0.2f);
                float tilt = Range(rng, 0.55f, 0.85f); // 30-50 degrees from upright, before the sideways squeeze
                var dir = up * Mathf.Cos(tilt) + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Mathf.Sin(tilt);
                elbows[i] = top + dir * H * Range(rng, 0.17f, 0.22f);
                AddLimb(b, top, elbows[i], r * 0.6f, r * 0.42f, bark);
            }
            for (int i = 0; i < florets; i++)
            {
                float a = a0 + (i + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / florets;
                bool middle = i == 0 || (i == 1 && florets > 8);
                float d = middle ? R * Range(rng, 0f, 0.25f) : R * Range(rng, 0.6f, 0.95f);
                float y = H * (middle ? Range(rng, 0.88f, 0.94f) : 0.93f - 0.24f * (d / R) * (d / R) + Range(rng, -0.03f, 0.03f));
                var c = root + lean + new Vector3(Mathf.Cos(a) * d, y, Mathf.Sin(a) * d);
                // its bough from the nearest elbow
                var from = elbows[0];
                foreach (var e in elbows) if ((e - c).sqrMagnitude < (from - c).sqrMagnitude) from = e;
                var stem = c - up * 0.06f * H;
                AddLimb(b, from, stem, r * 0.4f, r * 0.22f, bark);
                // the floret: one big rounded clump, a few smaller round its shoulders
                float fr = H * Range(rng, 0.1f, 0.125f);
                AddBlob(b, rng, c, fr, 0.8f, 1, leaf * Range(rng, 0.94f, 1.06f));
                for (int k = 0, m = rng.Next(2, 4); k < m; k++)
                {
                    float ka = Range(rng, 0f, Mathf.PI * 2f);
                    AddBlob(b, rng, c + new Vector3(Mathf.Cos(ka) * fr * 0.8f, -fr * Range(rng, 0.1f, 0.45f), Mathf.Sin(ka) * fr * 0.8f),
                            fr * Range(rng, 0.55f, 0.75f), 0.8f, 1, leaf * Range(rng, 0.85f, 0.98f));
                }
            }
        }

        static readonly Color CoastRedwoodLeaf = new(0.18f, 0.36f, 0.22f);

        // Coast redwood (dossier: tools/dossiers/plants/sequoia.md). Drawn before the species' stretch
        // (tall 1.15, wide 0.85, WoodyStretch 1.2), so after it: a tall red-brown fluted column, height
        // ~17x the base, flaring ~1.6x in the lowest ~4%, clear of branches for about half its height;
        // the trunk runs on as one straight leader to the top, and all the way up the crown it carries
        // tier upon tier of short, slightly drooping branches clothed in dark, flat, two-ranked needle
        // sprays, so the crown is a narrow, layered cone-to-column ~0.2 H wide: a conifer, irregular
        // and blunter on old trees (a thin or missing tier, now and then a dead spike), never a puff.
        static void AddCoastRedwood(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 1.1f, 1.25f);
            float rb = H / 18f;                                   // base radius, flare included
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * H;
            var bark = Shade(rng, SequoiaBark * 0.8f, 0.06f);
            float crownBase = Range(rng, 0.4f, 0.5f), Rmax = H * Range(rng, 0.19f, 0.22f);
            // the column and its leader, tapering to a point at the top
            LoftTrunk(b, rng, root - up * 0.02f * H, H,
                      new[] { 0f, 0.015f, 0.04f, 0.1f, 0.3f, 0.5f, 0.7f, 0.85f, 1f },
                      new[] { rb, rb * 0.82f, rb * 0.64f, rb * 0.58f, rb * 0.5f, rb * 0.42f, rb * 0.28f, rb * 0.15f, rb * 0.02f },
                      10, 6, 0.06f, 5, 0.35f, 0.05f, lean, bark);
            var dark = L(CoastRedwoodLeaf);
            var light = L(Color.Lerp(CoastRedwoodLeaf, new Color(0.30f, 0.50f, 0.28f), 0.6f));
            int tiers = rng.Next(14, 20);
            bool blunt = rng.NextDouble() < 0.55; // old trees: a blunter, flatter top
            for (int i = 0; i < tiers; i++)
            {
                float k = (i + Range(rng, 0f, 0.5f)) / tiers;     // 0 lowest tier .. 1 top
                float t = Mathf.Lerp(crownBase, 0.97f, k);
                // a narrow column below, tapering to the top: a cone-to-column outline
                float prof = k < 0.35f ? Mathf.Lerp(0.85f, 1f, k / 0.35f) : Mathf.Lerp(1f, blunt ? 0.35f : 0.12f, Mathf.Pow((k - 0.35f) / 0.65f, 1.2f));
                float r = Rmax * prof * Range(rng, 0.8f, 1.15f);
                if (k < 0.85f && rng.NextDouble() < 0.12) r *= 0.55f; // now and then a thin tier, as on old trees
                var c = TrunkAt(root, H, lean, t);
                float depth = H * Range(rng, 0.045f, 0.065f);
                // short branches out to the tier, slightly drooping, under the sprays
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                for (int j = 0, m = rng.Next(3, 5); j < m; j++)
                {
                    float a = a0 + j * Mathf.PI * 2f / m;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    AddLimb(b, c, c + d * r * 0.75f - up * depth * 0.4f, rb * 0.06f, rb * 0.025f, bark * 0.95f);
                }
                // the tier: a ring of drooping needle boughs, and flat two-ranked sprays hanging from it
                var col = Color.Lerp(dark, light, k * 0.5f) * Range(rng, 0.92f, 1.06f);
                AddBoughTier(b, rng, c - up * depth * 0.3f, r, depth, col);
                for (int j = 0, m = rng.Next(3, 5); j < m; j++)
                {
                    float a = a0 + (j + 0.5f) * Mathf.PI * 2f / m;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    AddFrond(b, c + d * r * 0.35f - up * depth * 0.2f, d, r * Range(rng, 0.6f, 0.8f), depth * 0.15f, depth * 0.9f,
                             r * 0.16f, col * 0.95f, FrondCut.Pinnate, 6);
                }
            }
            // the top: the leader's tip, or on old trees now and then a dead spike above a blunt crown
            var top = TrunkAt(root, H, lean, 0.97f);
            if (blunt && rng.NextDouble() < 0.5)
                AddLimb(b, top, top + (up + new Vector3(Range(rng, -0.2f, 0.2f), 0f, Range(rng, -0.2f, 0.2f))).normalized * 0.06f * H, rb * 0.05f, rb * 0.01f, Bark * 1.3f);
            else
                AddCone(b, rng, top - up * 0.01f * H, Rmax * 0.12f, 0.05f * H, light);
        }

        static readonly Color BombaxBark  = new(0.64f, 0.62f, 0.58f);
        static readonly Color BombaxBloom = new(0.86f, 0.18f, 0.12f);

        // Red silk-cotton tree, Bombax ceiba, in flower (dossier: tools/dossiers/plants/bombax.md). Drawn
        // before the species' stretch (tall 1.15, wide 0.95, WoodyStretch 1.2), so after it: a grey
        // column ~15x as tall as thick over a foot flared ~1.6x with low rounded buttresses, set with
        // conical spines; a straight leader to ~0.82 H; limbs in 4-6 whorls of 3-5 from ~0.34 H, nearly
        // level (60-80 degrees from upright, steeper higher up) and turning up at the tips; an ovoid
        // crown ~0.8 H wide. Leafless: a grey framework of twigs dotted with red cup flowers (the crown
        // colour), so from afar it reads as grey branches flecked red.
        static void AddBombax(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.56f, 0.64f);
            var bark = Shade(rng, BombaxBark, 0.05f);
            var bloom = hasCrown ? crownColor : BombaxBloom;
            float r = H / 22f, R = H * Range(rng, 0.62f, 0.7f);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * H;
            LoftTrunk(b, rng, root - up * 0.01f * s, H * 0.84f, new[] { 0f, 0.03f, 0.1f, 0.3f, 0.5f, 0.75f, 1f },
                      new[] { r * 1.35f, r * 1.15f, r * 1.02f, r * 0.92f, r * 0.7f, r * 0.45f, r * 0.2f }, 9, 5, 0.03f, 5, 0.45f, 0.1f, lean, bark);
            // conical spines on the lower trunk
            for (int i = 0, n = rng.Next(14, 22); i < n; i++)
            {
                float t = Range(rng, 0.04f, 0.4f), a = Range(rng, 0f, Mathf.PI * 2f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var at = TrunkAt(root, H * 0.84f, lean, t) + d * r * Mathf.Lerp(1.05f, 0.9f, t);
                var tip = at + d * r * 0.35f;
                AddLimb(b, at - d * r * 0.05f, tip, r * 0.12f, r * 0.01f, bark * 0.9f);
            }
            int tiers = rng.Next(4, 6);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < tiers; k++)
            {
                float tk = k / (float)Mathf.Max(1, tiers - 1);            // 0 lowest tier .. 1 top
                float t = Mathf.Lerp(0.34f, 0.8f, tk) + Range(rng, -0.02f, 0.02f);
                var from = TrunkAt(root, H * 0.84f, lean, t / 0.84f);
                int whorl = rng.Next(3, 5);
                // an ovoid crown: the middle tiers reach furthest
                float reach = R * Mathf.Lerp(0.75f, 1f, Mathf.Sin(Mathf.Lerp(0.3f, 1f, tk) * Mathf.PI * 0.9f)) * Mathf.Lerp(1f, 0.55f, tk * tk);
                float tilt = Mathf.Lerp(1.3f, 0.95f, tk);                // radians from upright
                for (int i = 0; i < whorl; i++)
                {
                    float a = a0 + k * 0.7f + i * Mathf.PI * 2f / whorl + Range(rng, -0.2f, 0.2f);
                    var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float l = reach * Range(rng, 0.8f, 1.1f);
                    var dir = up * Mathf.Cos(tilt) + outward * Mathf.Sin(tilt);
                    // a sinuous limb forking toward its end, the twigs turning up (Branch), and on the
                    // fork ends fans of twigs tipped with red cups
                    var ends = new System.Collections.Generic.List<Vector3>();
                    Branch(b, rng, from, dir, l * 0.62f, r * Mathf.Lerp(0.32f, 0.2f, tk), 1, -0.35f, bark, ends);
                    foreach (var end in ends)
                        for (int j = 0, m = rng.Next(1, 3); j < m; j++)
                        {
                            var twig = end + new Vector3(Range(rng, -1f, 1f) * 0.7f, Range(rng, 0.3f, 1f), Range(rng, -1f, 1f) * 0.7f) * 0.1f * H;
                            Rod(b, end, twig, r * 0.1f, r * 0.04f, bark, bark, false);
                            for (int f = 0, nf = rng.Next(2, 4); f < nf; f++)
                                Bead(b, Vector3.Lerp(end, twig, Range(rng, 0.4f, 1f)) + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * H,
                                     new Vector3(0.016f, 0.011f, 0.016f) * H, bloom * Range(rng, 0.88f, 1.08f), up);
                        }
                }
            }
        }

        static readonly Color CtenisLeaf = new(0.20f, 0.42f, 0.18f);

        // A cycad frond with broad, blunt, parallel-sided leaflets (Ctenis): a rachis from `root`
        // leaving at `rise` radians above level toward `dir` and arching down by `droop` (fraction of
        // its length); `pairs` leaflets a side, each ~`leaflet` long and a tenth as wide, joined by
        // their whole base and set close, standing out near square at the foot and swept forward to
        // ~45 degrees at the tip, shortening toward both ends; each a quad with a blunt end.
        static void BluntPinnateFrond(Builder b, Vector3 root, Vector3 dir, float length, float rise, float droop, float leaflet, int pairs, Color color)
        {
            var side = Vector3.Cross(Vector3.up, dir).normalized;
            var start = (dir * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise)).normalized;
            Vector3 At(float t) => root + start * length * t - Vector3.up * droop * length * t * t;
            var below = root - Vector3.up * length;
            for (int i = 0; i < pairs; i++)
            {
                float t0 = 0.12f + 0.86f * i / pairs, t1 = 0.12f + 0.86f * (i + 0.85f) / pairs, tm = (t0 + t1) * 0.5f;
                var p0 = At(t0); var p1 = At(t1);
                var along = (p1 - p0).normalized;
                var up = Vector3.Cross(side, along).normalized; if (up.y < 0f) up = -up;
                float sweep = Mathf.Lerp(0.1f, 0.75f, tm);                  // radians forward from square
                float len = leaflet * Mathf.Sin(Mathf.Lerp(0.35f, 1f, Mathf.Min(1f, tm * 3f)) * Mathf.PI * 0.5f) * Mathf.Lerp(1f, 0.45f, Mathf.Pow(tm, 2f));
                var col = color * Mathf.Lerp(1.04f, 0.9f, tm);
                for (int k = -1; k <= 1; k += 2)
                {
                    var outDir = (side * k * Mathf.Cos(sweep) + along * Mathf.Sin(sweep) - up * 0.18f).normalized;
                    var q0 = p0 + outDir * len;
                    var q1 = p1 + outDir * len * 0.97f;                  // the blunt, nearly square end
                    var n = (up + side * k * 0.25f).normalized;
                    b.AddSmoothTri(p0, q0, q1, n, n, n, col * 0.9f, col * 1.06f, col * 1.06f, below);
                    b.AddSmoothTri(p0, q1, p1, n, n, n, col * 0.9f, col * 1.06f, col * 0.9f, below);
                }
            }
        }

        // Ctenis (dossier: tools/dossiers/plants/ctenis.md). Only the leaves are known; the plant is
        // inferred from living cycads with broad leaflets (Lepidozamia): a stout trunk armoured in
        // leaf bases, ~0.4 of the height and ~3x as tall as thick, under 14-20 long arching fronds
        // (each ~1.6x the trunk) of broad, blunt, close-set leaflets; one or two barrel cones in the
        // middle when it shows them.
        static void AddCtenis(Builder b, System.Random rng, Vector3 root, float s)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.3f, 0.36f);
            float trunkH = H * Range(rng, 0.36f, 0.44f), r = trunkH / 6f;
            var top = root + up * trunkH + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.04f * trunkH;
            CushionTrunk(b, rng, root - up * 0.01f * s, top, r * 1.12f, r * 0.95f, 9, 12, 0.15f, Shade(rng, CycadTrunk));
            var old = L(CtenisLeaf); var young = L(Color.Lerp(CtenisLeaf, LeafLight, 0.45f));
            int n = rng.Next(14, 21);
            float a0 = Range(rng, 0f, Mathf.PI * 2f), len = trunkH * Range(rng, 1.5f, 1.75f);
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)(n - 1);                         // 0 oldest .. 1 youngest
                float a = a0 + i * 2.39996f;
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float l = len * Mathf.Lerp(1f, 0.82f, t * t) * Range(rng, 0.9f, 1.08f);
                var foot = top + dir * r * 0.5f + up * Mathf.Lerp(-0.3f, 0.3f, t) * r;
                BluntPinnateFrond(b, foot, dir, l, Mathf.Lerp(0.3f, 1.15f, t) + Range(rng, -0.1f, 0.1f), Mathf.Lerp(0.62f, 0.18f, t), l * 0.18f,
                                  rng.Next(17, 21), Color.Lerp(old, young, t * t) * Range(rng, 0.92f, 1.06f));
            }
            if (!showCones) return;
            for (int k = 0, m = rng.Next(1, 3); k < m; k++)
                Bead(b, top + up * r * 0.9f + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * r * 0.35f * k,
                     new Vector3(r * 0.5f, r * 0.95f, r * 0.5f), Sporangium * Range(rng, 0.85f, 1f), up, 1);
        }
    
        // ---- Species drawn by plant id (canopy layer) ----

        // Called first for every canopy plant (EraFloraMeshes.cs AddCanopyPlant): draws the species
        // with its own builder and returns true, or returns false to leave it to its form's shape.
        // The builders draw before the species' tall/wide stretch and WoodyStretch, so they aim at
        // the final proportions through Aspect().
        static bool AddSpeciesCanopy(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var lyco = LycoSpecFor(plant.id);
            if (lyco != null) { AddScaleTree(b, rng, root, s, plant, lyco); return true; }
            return false;
        }

        // How much taller than wide a builder's shape comes out after the species' stretch
        static float Aspect(PlantDefinition p) => 1.2f * (p.tall > 0f ? p.tall : 1f) / (p.wide > 0f ? p.wide : 1f);
        static float TallOf(PlantDefinition p) => 1.2f * (p.tall > 0f ? p.tall : 1f);
        static float WideOf(PlantDefinition p) => p.wide > 0f ? p.wide : 1f;
    
        // ---- Arborescent lycopsids (scale trees) ----
        // One builder, set per species from its dossier (tools/dossiers/plants/<id>.md): a tall
        // unbranched pole clad in leaf cushions on a four-armed stigmarian root, ending in a crown of
        // repeated equal forks (each pair at right angles to the last) with grassy leaves along the
        // young shoots and spore cones at their tips; or a pole with two rows of short, cone-bearing
        // side branches (and their round scars), or an unbranched pole with a brush of leaves.

        sealed class LycoSpec
        {
            public float H = 0.85f;        // height, × s (before the species' stretch)
            public float slender = 22f;    // final height : basal diameter (above the flare)
            public float crownAt = 0.75f;  // where the trunk first forks, × height
            public float width = 0.3f;     // final crown width : final height
            public int forks = 5;          // levels of equal forking in the crown
            public float forkDeg = 30f;    // each fork's angle off its parent
            public float droop = 0.3f;     // how far the outer shoots arch over (0 .. 1)
            public float leaf = 0.04f;     // leaf length, × height
            public int bark;               // 0 diamond cushions, 1 wide transverse cushions, 2 vertical ribs, 3 fine dotted
            public float flare = 0.7f;     // how much the foot swells
            public int roots = 4;          // stigmarian arms
            public int laterals;           // short two-ranked side branches below the crown
            public bool scars;             // big round scars of shed side branches in two rows
            public bool brush;             // no crown of forks: one (or two) brush(es) of leaves at the top
            public float coneP = 0.35f;    // chance a crown shoot ends in a cone
            public bool coneRing;          // a ring of stalked cones just under the leaf brush
            public float coneLen = 0.05f;  // cone length × height
            public Color barkCol = new(0.36f, 0.38f, 0.28f);
        }

        static LycoSpec LycoSpecFor(string id) => id switch
        {
            "lepidodendron" => new LycoSpec { slender = 17f, width = 0.42f, crownAt = 0.78f, forks = 4, forkDeg = 30f, droop = 0.35f, leaf = 0.08f },
            _ => null,
        };

        struct LycoSeg { public Vector3 a, b; public float ra, rb; public int depth; }

        static void AddScaleTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, LycoSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            // the trunk radius that comes out at the wanted slenderness after the stretch
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.barkCol, 0.06f);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * H;
            float topT = q.brush ? 0.94f : q.crownAt;
            var top = root + up * H * topT + lean;
            // the trunk: rings of leaf cushions
            int rings = q.bark == 1 ? 26 : q.bark == 2 ? 16 : 20;
            var pts = new System.Collections.Generic.List<Vector3>(); var radii = new System.Collections.Generic.List<float>();
            for (int i = 0; i <= rings; i++)
            {
                float t = i / (float)rings;
                pts.Add(Vector3.Lerp(root - up * 0.01f * H, top, t) + lean * (t * t - t));
                float taper = Mathf.Lerp(1f, q.brush ? 0.75f : 0.62f, t);
                radii.Add(rb * taper * (1f + q.flare * Mathf.Pow(1f - t, 10f)));
            }
            switch (q.bark)
            {
                case 1: // Lepidophloios: wide, low cushions overlapping like roof tiles
                    Tube(b, pts, radii, bark, 8, ring => ring % 2 == 0 ? 1.18f : 0.66f, null, halfTwist: true, mottle: 0.15f);
                    break;
                case 2: // Sigillaria: straight vertical ribs, a row of scars along each
                    Tube(b, pts, radii, bark, 12, ring => ring % 2 == 0 ? 1f : 0.88f, side => side % 2 == 0 ? 1.07f : 0.9f,
                         paint: (ring, side) => side % 2 == 1 ? 0.7f : (ring % 2 == 0 ? 0.62f : 1.12f));
                    break;
                case 3: // small, sparse dot scars on smoothish bark
                    Tube(b, pts, radii, bark, 8, ring => ring % 3 == 0 ? 0.86f : 1.04f, null, halfTwist: true, mottle: 0.12f);
                    break;
                default: // Lepidodendron: spindle-shaped cushions in a tight diamond lattice
                    Tube(b, pts, radii, bark, 8, ring => ring % 2 == 0 ? 1.15f : 0.72f, null, halfTwist: true);
                    break;
            }
            // the stigmarian root: arms spreading flat from the foot, each forking
            for (int i = 0; i < q.roots; i++)
            {
                float a = (i + Range(rng, -0.15f, 0.15f)) * Mathf.PI * 2f / q.roots;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var p0 = root + d * rb * 0.6f + up * rb * 0.2f;
                var p1 = root + d * rb * 3.2f - up * rb * 0.15f;
                Tube(b, new System.Collections.Generic.List<Vector3> { p0, p1 }, new[] { rb * 0.42f, rb * 0.3f }, bark * 0.88f, 4);
                for (int k = -1; k <= 1; k += 2)
                {
                    var d2 = (d + new Vector3(-d.z, 0f, d.x) * k * 0.45f).normalized;
                    Tube(b, new System.Collections.Generic.List<Vector3> { p1, p1 + d2 * rb * 3.2f - up * rb * 0.3f }, new[] { rb * 0.26f, rb * 0.1f }, bark * 0.88f, 3);
                }
            }
            var leaf = L(LycopsidLeaf);
            float leafLen = q.leaf * H;
            float yaw0 = Range(rng, 0f, Mathf.PI * 2f);
            // two rows of short side branches below the crown (cone-bearing), and the round scars
            // left where older ones fell
            if (q.laterals > 0 || q.scars)
            {
                float lo = q.brush ? 0.55f : Mathf.Max(0.3f, q.crownAt - 0.3f), hi = topT - 0.02f;
                if (q.scars)
                    for (int i = 0, n = rng.Next(5, 8); i < n; i++)
                        for (int k = 0; k < 2; k++)
                        {
                            float t = Mathf.Lerp(0.2f, lo, (i + 0.5f) / n);
                            float a = yaw0 + k * Mathf.PI;
                            var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                            float rr = rb * Mathf.Lerp(1f, 0.7f, t);
                            Bead(b, root + up * H * t + lean * t * t + d * rr * 0.98f, new Vector3(rr * 0.55f, rr * 0.12f, rr * 0.55f),
                                 bark * 0.62f, d, 1);
                        }
                for (int i = 0; i < q.laterals; i++)
                    for (int k = 0; k < 2; k++)
                    {
                        float t = Mathf.Lerp(lo, hi, (i + 0.5f * k + 0.25f) / q.laterals);
                        float a = yaw0 + k * Mathf.PI + Range(rng, -0.25f, 0.25f);
                        var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                        var from = root + up * H * t + lean * t * t;
                        float len = H * Range(rng, 0.07f, 0.1f);
                        var dir = (d + up * 0.9f).normalized;
                        var tip = from + dir * len;
                        Tube(b, new System.Collections.Generic.List<Vector3> { from, tip }, new[] { rb * 0.3f, rb * 0.16f }, bark, 5);
                        for (int f = -1; f <= 1; f += 2)
                        {
                            var fd = (dir + new Vector3(-d.z, 0f, d.x) * f * 0.55f).normalized;
                            var ft = tip + fd * len * 0.6f;
                            Tube(b, new System.Collections.Generic.List<Vector3> { tip, ft }, new[] { rb * 0.14f, rb * 0.08f }, bark, 4);
                            LycoLeaves(b, rng, tip, fd, len * 0.55f, leafLen * 0.8f, 12, Shade(rng, leaf));
                            // the cone hanging from the shoot's end
                            Strobilus(b, rng, ft, (fd + Vector3.down * 1.4f).normalized, q.coneLen * H, q.coneLen * H * 0.22f, Shade(rng, Sporangium, 0.08f));
                        }
                    }
            }
            if (q.brush)
            {
                // one brush, or now and then a single fork into two
                if (q.forks > 0 && rng.NextDouble() < 0.4)
                {
                    var axis = new Vector3(Mathf.Cos(yaw0), 0f, Mathf.Sin(yaw0));
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var tip = top + up * 0.07f * H + axis * (k * 0.045f * H);
                        Tube(b, Curve(top, top + up * 0.03f * H + axis * k * 0.01f * H, tip, 2), new[] { rb * 0.75f, rb * 0.7f, rb * 0.65f }, bark, 8);
                        LycoBrush(b, rng, tip, H, leafLen, leaf, q);
                    }
                }
                else LycoBrush(b, rng, top, H, leafLen, leaf, q);
                return;
            }
            // the crown: equal forks, built in unit space, then fitted to the wanted width and depth
            var segs = new System.Collections.Generic.List<LycoSeg>();
            LycoFork(rng, segs, Vector3.zero, up, 1f, 1f, q.forks, yaw0, q.forkDeg * Mathf.Deg2Rad, q.droop);
            float maxR = 1e-4f, maxY = 1e-4f;
            foreach (var g in segs)
            {
                maxR = Mathf.Max(maxR, new Vector2(g.b.x, g.b.z).magnitude);
                maxY = Mathf.Max(maxY, g.b.y);
            }
            float crownH = H * (1f - q.crownAt);
            float wantR = q.width * H * tallK / wideK * 0.5f;
            float kx = wantR / maxR, ky = crownH / maxY;
            Vector3 Fit(Vector3 p) => top + new Vector3(p.x * kx, p.y * ky, p.z * kx);
            float r0 = rb * 0.62f;
            foreach (var g in segs)
            {
                var a = Fit(g.a); var e = Fit(g.b);
                int sides = g.depth >= q.forks - 1 ? 6 : g.depth >= q.forks - 2 ? 4 : 3;
                Tube(b, new System.Collections.Generic.List<Vector3> { a, e }, new[] { r0 * g.ra, r0 * g.rb }, bark, sides);
                int fromTip = g.depth;              // 1 = the last forks
                if (fromTip <= 3)
                {
                    var dir = (e - a).normalized;
                    float len = (e - a).magnitude;
                    // leaves all along the young shoots, longest at their ends
                    var col = Shade(rng, leaf) * (fromTip == 1 ? 1.08f : 0.95f);
                    LycoLeaves(b, rng, a, dir, len, leafLen * (fromTip == 1 ? 1f : fromTip == 2 ? 0.85f : 0.65f), fromTip == 1 ? 30 : fromTip == 2 ? 18 : 8, col, q.droop * 1.2f);
                    if (fromTip == 1)
                    {
                        LycoLeaves(b, rng, e, dir, leafLen * 0.5f, leafLen, 14, col * 1.05f, q.droop); // the tuft past the tip
                        if (rng.NextDouble() < (showCones ? Mathf.Min(1f, q.coneP * 1.7f) : q.coneP))
                            Strobilus(b, rng, e + dir * leafLen * 0.3f, (dir + Vector3.down * 0.5f).normalized, q.coneLen * H, q.coneLen * H * 0.2f,
                                      Shade(rng, Sporangium, 0.08f));
                    }
                }
            }
        }

        // Forks `depth` more times: two equal branches `ang` either side of `dir`, in the plane at
        // `yaw`, the next pair at right angles; the outer shoots arch over by `droop`
        static void LycoFork(System.Random rng, System.Collections.Generic.List<LycoSeg> segs, Vector3 from, Vector3 dir, float len, float r,
                             int depth, float yaw, float ang, float droop)
        {
            var axis = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
            axis = (axis - dir * Vector3.Dot(axis, dir)).normalized;
            if (axis.sqrMagnitude < 1e-6f) axis = Vector3.right;
            for (int k = -1; k <= 1; k += 2)
            {
                float a = ang * Range(rng, 0.85f, 1.15f);
                var d = (dir * Mathf.Cos(a) + axis * (k * Mathf.Sin(a))).normalized;
                if (depth <= 1) d = (d + Vector3.down * droop * 0.6f).normalized;
                var to = from + d * len * Range(rng, 0.88f, 1.08f);
                segs.Add(new LycoSeg { a = from, b = to, ra = r, rb = r * 0.8f, depth = depth });
                if (depth > 1) LycoFork(rng, segs, to, d, len * 0.8f, r * 0.7f, depth - 1, yaw + Mathf.PI * 0.5f + Range(rng, -0.2f, 0.2f), ang, droop);
            }
        }

        // Grass-like leaves standing out from a shoot, curving out and arching down at the ends
        // (a loose bottle brush): each a long thin two-sided spike, 2 triangles
        static void LycoLeaves(Builder b, System.Random rng, Vector3 from, Vector3 dir, float along, float length, int n, Color c, float sag = 0.35f)
        {
            var (u, v) = Across(dir);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float t = (i + 0.5f) / n;
                float a = a0 + i * 2.39996f;
                var at = from + dir * along * t;
                var o = ((u * Mathf.Cos(a) + v * Mathf.Sin(a)) * 1.1f + dir * 0.6f).normalized;
                float l = length * Range(rng, 0.8f, 1.15f);
                var tip = at + o * l + Vector3.down * sag * l;
                Spike(b, at, tip, 0.12f * l, c * Range(rng, 0.88f, 1.1f));
            }
        }

        // A thin leaf from `from` to `to`, `width` wide at its foot: one triangle a side, turned
        // toward the sky
        static void Spike(Builder b, Vector3 from, Vector3 to, float width, Color c)
        {
            var d = to - from;
            var side = Vector3.Cross(d, Vector3.up);
            if (side.sqrMagnitude < 1e-10f) side = Vector3.Cross(d, Vector3.right);
            side = side.normalized * width * 0.5f;
            var n = Vector3.Cross(d, side).normalized;
            if (n.y < 0f) n = -n;
            c.a = 1f;
            var back = c * 0.78f; back.a = 1f;
            b.AddTri(from - side, from + side, to, c, from - n * width);
            b.AddTri(from + side, from - side, to, back, from + n * width);
        }

        // A brush of long grassy leaves at the top of an unbranched pole, drooping at the outside,
        // and (coneRing) a ring of stalked cones just below it
        static void LycoBrush(Builder b, System.Random rng, Vector3 top, float H, float leafLen, Color leaf, LycoSpec q)
        {
            int n = rng.Next(40, 52);
            for (int i = 0; i < n; i++)
            {
                float a = i * 2.39996f, e = Mathf.Lerp(1.4f, -0.1f, (i + 0.5f) / n);
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Sin(a) * Mathf.Cos(e));
                float len = leafLen * Range(rng, 0.85f, 1.15f);
                var at = top - Vector3.up * leafLen * 0.25f * (1f - e / 1.4f);
                var mid = at + d * len * 0.55f;
                var tip = mid + (d - Vector3.up * 0.6f).normalized * len * 0.5f;
                var col = Shade(rng, Color.Lerp(leaf, leaf * 1.2f, Mathf.Clamp01(e / 1.4f)));
                Sliver(b, at, mid, 0.09f * len, col);
                Sliver(b, mid, tip, 0.07f * len, col * 1.05f);
            }
            if (!q.coneRing) return;
            for (int i = 0, m = rng.Next(8, 12); i < m; i++)
            {
                float a = (i + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / m;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var at = top - Vector3.up * leafLen * 0.55f + o * leafLen * 0.18f;
                var stalkEnd = at + (o - Vector3.up * 0.3f).normalized * leafLen * 0.15f;
                Stick(b, at, stalkEnd, 0.004f * H, q.barkCol);
                Strobilus(b, rng, stalkEnd, (o - Vector3.up * 0.8f).normalized, q.coneLen * H, q.coneLen * H * 0.24f, Shade(rng, Sporangium, 0.08f));
            }
        }
    }
}
