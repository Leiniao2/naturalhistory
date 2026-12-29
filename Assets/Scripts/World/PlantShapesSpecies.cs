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
            int from = b.VertexCount;
            if (!BuildSpeciesCanopy(b, rng, root, s, plant, out bool ownFruit)) return false;
            if (!ownFruit) LightFruitAndBlossom(b, rng, from, root, s, plant);
            return true;
        }

        // ownFruit: the builder drew the species' cones, spores or seeds itself
        static bool BuildSpeciesCanopy(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, out bool ownFruit)
        {
            ownFruit = true;
            switch (plant.id)
            {
                // Permian/Mesozoic cycads drawn with the approved living-cycad builders: Crossozamia's
                // Cycas-like seed leaves, Nilssonia's broad segmented leaves (as Ctenis)
                case "crossozamia": AddCycasTree(b, rng, root, s * 1.4f); return true;
                case "nilssonia": AddCtenis(b, rng, root, s * 1.4f); return true;
                case "bamboo": AddBambooClump(b, rng, root, s, plant); ownFruit = false; return true;
            }
            var lyco = LycoSpecFor(plant.id);
            if (lyco != null) { AddScaleTree(b, rng, root, s, plant, lyco); return true; }
            var cala = CalaSpecFor(plant.id);
            if (cala != null) { AddTreeHorsetail(b, rng, root, s, plant, cala); return true; }
            var fern = FernSpecFor(plant.id);
            if (fern != null) { AddFernTree(b, rng, root, s, plant, fern); return true; }
            var cord = CordSpecFor(plant.id);
            if (cord != null) { AddCordaitean(b, rng, root, s, plant, cord); ownFruit = false; return true; }
            var clado = CladoSpecFor(plant.id);
            if (clado != null) { AddCladoxyl(b, rng, root, s, plant, clado); return true; }
            var spray = SpraySpecFor(plant.id);
            if (spray != null) { AddSprayTree(b, rng, root, s, plant, spray); ownFruit = false; return true; }
            var con = ConSpecFor(plant.id);
            if (con != null) { AddConiferTree(b, rng, root, s, plant, con); ownFruit = false; return true; }
            var palm = PalmSpecFor(plant.id);
            if (palm != null) { AddPalmTree(b, rng, root, s, plant, palm); ownFruit = false; return true; }
            var gink = GinkgoSpecFor(plant.id);
            if (gink != null) { AddGinkgoTree(b, rng, root, s, plant, gink); ownFruit = false; return true; }
            var broad = LeafSpecFor(plant.id);
            if (broad != null) { if (broad.cards) AddCardCrownTree(b, rng, root, s, plant, broad); else AddBroadleafTree(b, rng, root, s, plant, broad); ownFruit = false; return true; }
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
            public bool tipCone;           // one upright cone at the top of the brush
            public float coneLen = 0.05f;  // cone length × height
            public float mass = 1.3f;      // the leafy masses in the crown, × leaf length
            public Color barkCol = new(0.36f, 0.38f, 0.28f);
        }

        static LycoSpec LycoSpecFor(string id) => id switch
        {
            "lepidodendron" => new LycoSpec { mass = 1.8f, slender = 17f, width = 0.6f, crownAt = 0.72f, forks = 5, forkDeg = 30f, droop = 0.4f, leaf = 0.06f },
            "lepidophloios" => new LycoSpec { mass = 1.5f, slender = 12f, width = 0.17f, crownAt = 0.58f, forks = 5, forkDeg = 20f, droop = 0.3f, leaf = 0.07f, bark = 1, coneP = 0.5f },
            "diaphorodendron" => new LycoSpec { slender = 20f, width = 0.36f, crownAt = 0.8f, forks = 5, forkDeg = 28f, droop = 0.35f, leaf = 0.05f, laterals = 1, scars = true, coneP = 0.1f },
            "synchysidendron" => new LycoSpec { slender = 20f, width = 0.38f, crownAt = 0.8f, forks = 5, forkDeg = 26f, droop = 0.35f, leaf = 0.055f, coneP = 0.45f },
            "paralycopodites" => new LycoSpec { H = 0.7f, slender = 16f, width = 0.46f, crownAt = 0.62f, forks = 4, forkDeg = 32f, droop = 0.4f, leaf = 0.06f, laterals = 4, coneP = 0.15f },
            "ulodendron" => new LycoSpec { H = 0.75f, slender = 18f, width = 0.34f, crownAt = 0.8f, forks = 4, forkDeg = 30f, droop = 0.35f, leaf = 0.06f, laterals = 3, scars = true, coneP = 0.05f },
            "bothrodendron" => new LycoSpec { slender = 22f, width = 0.4f, crownAt = 0.75f, forks = 5, forkDeg = 30f, droop = 0.35f, leaf = 0.045f, bark = 3, laterals = 1, scars = true, coneP = 0.15f, barkCol = new Color(0.42f, 0.42f, 0.33f) },
            "cathaysiodendron" => new LycoSpec { slender = 18f, width = 0.4f, crownAt = 0.76f, forks = 5, forkDeg = 28f, droop = 0.4f, leaf = 0.06f },
            "cyclostigma" => new LycoSpec { H = 0.75f, slender = 24f, width = 0.32f, crownAt = 0.78f, forks = 4, forkDeg = 28f, droop = 0.3f, leaf = 0.05f, bark = 3, coneP = 0.45f, coneLen = 0.06f },
            "leptophloeum" => new LycoSpec { H = 0.75f, slender = 20f, width = 0.32f, crownAt = 0.78f, forks = 4, forkDeg = 30f, droop = 0.3f, leaf = 0.05f, coneP = 0.4f },
            "lepidodendropsis" => new LycoSpec { H = 0.72f, slender = 20f, width = 0.36f, crownAt = 0.72f, forks = 4, forkDeg = 32f, droop = 0.35f, leaf = 0.05f, coneP = 0.4f },
            "guangdedendron" => new LycoSpec { H = 0.75f, slender = 13f, brush = true, forks = 0, leaf = 0.15f, tipCone = true, coneLen = 0.12f, flare = 1.2f, roots = 5, bark = 3 },
            "longostachys" => new LycoSpec { H = 0.75f, slender = 24f, width = 0.28f, crownAt = 0.86f, forks = 2, forkDeg = 25f, droop = 0.2f, leaf = 0.07f, laterals = 4, coneP = 0.6f, coneLen = 0.05f, flare = 0.4f, roots = 3 },
            "sigillaria" => new LycoSpec { H = 0.68f, slender = 14f, brush = true, forks = 1, leaf = 0.17f, bark = 2, coneRing = true, coneLen = 0.06f, flare = 0.8f, barkCol = new Color(0.39f, 0.41f, 0.30f) },
            "lepidosigillaria" => new LycoSpec { H = 0.75f, slender = 15f, brush = true, forks = 0, leaf = 0.15f, bark = 2, coneRing = true, coneLen = 0.05f, flare = 0.6f },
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
            int rings = q.bark == 1 ? 22 : q.bark == 2 ? 14 : 16;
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
                                 bark * 0.62f, d);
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
                            LycoCone(b, rng, ft, (fd + Vector3.down * 1.4f).normalized, q.coneLen * H, q.coneLen * H * 0.22f);
                        }
                    }
            }
            if (q.brush)
            {
                // one brush, or now and then a single fork into two
                if (q.forks > 0 && rng.NextDouble() < 0.55)
                {
                    var axis = new Vector3(Mathf.Cos(yaw0), 0f, Mathf.Sin(yaw0));
                    for (int k = -1; k <= 1; k += 2)
                    {
                        var tip = top + up * 0.1f * H + axis * (k * 0.06f * H);
                        Tube(b, Curve(top, top + up * 0.05f * H + axis * k * 0.01f * H, tip, 2), new[] { rb * 0.7f, rb * 0.6f, rb * 0.55f }, bark, 8);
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
            float r0 = rb * 0.5f;
            // the crown's dome over the first forks, so it isn't hollow from above
            if (q.mass > 0f && q.forks >= 4)
                AddBlob(b, rng, top + Vector3.up * crownH * 0.75f, Mathf.Min(wantR * 0.45f, crownH * 0.5f), 0.7f, 1, Shade(rng, L(LycopsidLeaf)) * 0.75f);
            foreach (var g in segs)
            {
                var a = Fit(g.a); var e = Fit(g.b);
                int sides = g.depth >= q.forks - 1 ? 6 : g.depth >= q.forks - 2 ? 4 : 3;
                Tube(b, new System.Collections.Generic.List<Vector3> { a, e }, new[] { r0 * g.ra, r0 * g.rb }, bark, sides);
                int fromTip = g.depth;              // 1 = the last forks
                if (fromTip <= 2)
                {
                    var dir = (e - a).normalized;
                    float len = (e - a).magnitude;
                    // leaves all along the young shoots, longest at their ends
                    var col = Shade(rng, leaf) * (fromTip == 1 ? 1.08f : 0.95f);
                    LycoLeaves(b, rng, a, dir, len, leafLen * (fromTip == 1 ? 1f : fromTip == 2 ? 0.85f : 0.65f), fromTip == 1 ? 6 : fromTip == 2 ? 4 : 3, col, q.droop * 1.2f);
                    if (fromTip == 2)
                    {
                        LeafSkirt(b, rng, e, dir, leafLen * 0.7f, leafLen * 0.9f, 6, Shade(rng, leaf) * 0.85f);
                        // the dense, drooping mass of leafy shoots round this fork (the reconstructions' full crown)
                        AddBlob(b, rng, e + dir * leafLen * 0.4f - Vector3.up * leafLen * (0.6f + q.droop), leafLen * q.mass, 1.1f, 1, Shade(rng, leaf) * 0.8f);
                    }
                    if (fromTip == 1)
                    {
                        LeafSkirt(b, rng, e + dir * leafLen * 0.2f, dir, leafLen * 0.85f, leafLen * (0.8f + q.droop), 6, Shade(rng, leaf) * 0.92f);
                        LycoLeaves(b, rng, e, dir, leafLen * 0.5f, leafLen, 6, col * 1.05f, q.droop); // the tuft past the tip
                        if (rng.NextDouble() < (showCones ? Mathf.Min(1f, q.coneP * 1.7f) : q.coneP))
                            LycoCone(b, rng, e + dir * leafLen * 0.3f, (dir + Vector3.down * 0.5f).normalized, q.coneLen * H, q.coneLen * H * 0.2f);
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
                segs.Add(new LycoSeg { a = from, b = to, ra = r, rb = r * 0.78f, depth = depth });
                if (depth > 1) LycoFork(rng, segs, to, d, len * 0.8f, r * 0.66f, depth - 1, yaw + Mathf.PI * 0.5f + Range(rng, -0.2f, 0.2f), ang, droop);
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

        // A hanging skirt of leaves round a shoot's end: a jagged open cone from `apex` (on the
        // shoot) down and out to a ring of `n` leaf tips `radius` out and `drop` below, alternately
        // long and short, both faces drawn. Gives the mass of a leafy shoot at little cost.
        static void LeafSkirt(Builder b, System.Random rng, Vector3 apex, Vector3 dir, float radius, float drop, int n, Color c)
        {
            var flat = new Vector3(dir.x, 0f, dir.z);
            var (u, v) = Across(Vector3.up);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var ring = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / n;
                var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                float k = (i % 2 == 0 ? 1f : 0.7f) * Range(rng, 0.85f, 1.15f);
                // pushed out on the side the shoot points to, so the skirt leans with it
                float lean = 1f + 0.5f * Mathf.Max(0f, Vector3.Dot(o, flat.normalized));
                ring[i] = apex + o * radius * k * lean - Vector3.up * drop * k;
            }
            var top = c * 1.06f; top.a = 1f;
            var under = c * 0.7f; under.a = 1f;
            for (int i = 0; i < n; i++)
            {
                var p0 = ring[i]; var p1 = ring[(i + 1) % n];
                var mid = (p0 + p1) * 0.5f;
                var outN = (mid - apex); outN.y = Mathf.Abs(outN.y) + 0.3f * outN.magnitude;
                b.AddTri(apex, p0, p1, top * Range(rng, 0.9f, 1.08f), apex - outN);
                b.AddTri(apex, p1, p0, under, apex + outN);
            }
        }

        // A spore cone hanging from `at` along `axis`: a slim spindle, 20 faces
        static void LycoCone(Builder b, System.Random rng, Vector3 at, Vector3 axis, float length, float radius)
        {
            axis.Normalize();
            Bead(b, at + axis * length * 0.5f, new Vector3(radius, length * 0.5f, radius), Shade(rng, Sporangium, 0.08f), axis);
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
            int n = rng.Next(36, 46);
            for (int i = 0; i < n; i++)
            {
                float a = i * 2.39996f, e = Mathf.Lerp(1.4f, -0.1f, (i + 0.5f) / n);
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Sin(a) * Mathf.Cos(e));
                float len = leafLen * Range(rng, 0.85f, 1.15f);
                var at = top - Vector3.up * leafLen * 0.25f * (1f - e / 1.4f);
                var mid = at + d * len * 0.55f;
                var tip = mid + (d - Vector3.up * 0.6f).normalized * len * 0.5f;
                var col = Shade(rng, Color.Lerp(leaf, leaf * 1.2f, Mathf.Clamp01(e / 1.4f)));
                Spike(b, at, mid, 0.14f * len, col);
                Spike(b, mid, tip, 0.12f * len, col * 1.05f);
            }
            // the mass of the brush: two jagged skirts of leaves, an upper upright one and an outer drooping one
            LeafSkirt(b, rng, top - Vector3.up * leafLen * 0.05f, Vector3.up, leafLen * 0.7f, -leafLen * 0.95f, 10, Shade(rng, leaf) * 1.1f);
            LeafSkirt(b, rng, top + Vector3.up * leafLen * 0.2f, Vector3.up, leafLen * 1.15f, leafLen * 0.55f, 12, Shade(rng, leaf) * 0.95f);
            if (q.tipCone) LycoCone(b, rng, top + Vector3.up * leafLen * 0.1f, Vector3.up, q.coneLen * H, q.coneLen * H * 0.22f);
            if (!q.coneRing) return;
            for (int i = 0, m = rng.Next(8, 12); i < m; i++)
            {
                float a = (i + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / m;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var at = top - Vector3.up * leafLen * 0.55f + o * leafLen * 0.18f;
                var stalkEnd = at + (o - Vector3.up * 0.3f).normalized * leafLen * 0.15f;
                Stick(b, at, stalkEnd, 0.004f * H, q.barkCol);
                LycoCone(b, rng, stalkEnd, (o - Vector3.up * 0.8f).normalized, q.coneLen * H, q.coneLen * H * 0.24f);
            }
        }
    
        // ---- Tree horsetails (calamites) ----
        // A jointed, ribbed stem with whorls of branches at the nodes; the branches jointed in turn,
        // with whorls of twigs, and every twig node ringed by a star of narrow leaves (Annularia /
        // Asterophyllites), cones at some twig ends. The whorls shorten upward, so the crown is a
        // narrow cone or column, as in Hirmer's and Rößler's reconstructions.

        sealed class CalaSpec
        {
            public float H = 0.75f;        // height × s
            public float slender = 22f;    // final height : basal diameter
            public int nodes = 9;         // nodes on the main stem
            public float branchFrom = 0.3f;// lowest branched node, × height
            public int every = 1;          // branches at every n-th node
            public int whorl = 4;          // branches per whorl
            public float reach = 0.16f;    // the longest branch, × final height
            public float rise = 0.75f;     // branch angle from upright at the foot (radians), they turn up
            public float profile;          // 0 cone (longest low), 1 column, 2 crown (longest high)
            public float leaf = 0.025f;    // leaf length × height
            public int leaves = 7;         // leaves per star
            public float coneP = 0.15f;
            public bool dissected;         // Pseudobornia: big, deeply cut leaves
            public float tipUp = 0.5f;     // how the branch ends turn: up (>0) or droop (<0)
            public Color stem = new(0.42f, 0.46f, 0.28f);
        }

        static CalaSpec CalaSpecFor(string id) => id switch
        {
            "calamites" => new CalaSpec { whorl = 3, reach = 0.27f, rise = 1.2f, branchFrom = 0.22f, leaf = 0.055f},
            "arthropitys" => new CalaSpec { slender = 18f, reach = 0.45f, rise = 1.0f, branchFrom = 0.42f, profile = 2f, leaf = 0.035f, tipUp = 0.8f },
            "calamodendron" => new CalaSpec { slender = 15f, reach = 0.34f, rise = 1.15f, branchFrom = 0.25f, profile = 1f, leaf = 0.035f, nodes = 9, whorl = 3 },
            "pseudobornia" => new CalaSpec { slender = 20f, reach = 0.32f, rise = 1.1f, branchFrom = 0.35f, leaf = 0.05f, leaves = 4, dissected = true, whorl = 3, tipUp = 0.2f, coneP = 0.05f, stem = new Color(0.40f, 0.40f, 0.27f) },
            _ => null,
        };

        static void AddTreeHorsetail(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, CalaSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var stem = Shade(rng, q.stem, 0.06f);
            var leaf = L(Horsetail);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * H;
            Vector3 At(float t) => root + up * H * t + lean * t * t;
            // the stem: a ring at each node (swollen, paler) and one between, ribbed
            var pts = new System.Collections.Generic.List<Vector3>(); var radii = new System.Collections.Generic.List<float>();
            int n = q.nodes;
            for (int i = 0; i <= n * 2; i++)
            {
                float t = i / (float)(n * 2);
                pts.Add(At(t) - (i == 0 ? up * 0.01f * H : Vector3.zero));
                radii.Add(rb * Mathf.Lerp(1f, 0.25f, Mathf.Pow(t, 1.3f)) * (i % 2 == 0 ? 1.1f : 1f) * (1f + 0.5f * Mathf.Pow(1f - t, 10f)));
            }
            Tube(b, pts, radii, stem, 8, ring => ring % 2 == 0 ? 1.22f : 0.92f, side => side % 2 == 0 ? 1.06f : 0.93f, mottle: 0.12f);
            // a short rhizome foot: a few roots from the lowest node
            for (int i = 0, m = rng.Next(4, 6); i < m; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                Tube(b, new System.Collections.Generic.List<Vector3> { root + up * rb * 0.6f, root + d * rb * 2.4f - up * rb * 0.3f }, new[] { rb * 0.3f, rb * 0.1f }, stem * 0.8f, 3);
            }
            float reachB = q.reach * H * tallK / wideK;
            float rot0 = Range(rng, 0f, Mathf.PI * 2f);
            int first = Mathf.CeilToInt(q.branchFrom * n);
            for (int i = first, k = 0; i < n; i++, k++)
            {
                if (k % q.every != 0) continue;
                float t = i / (float)n;
                float u = (t - q.branchFrom) / Mathf.Max(0.01f, 1f - q.branchFrom);  // 0 lowest whorl .. 1 top
                float prof = q.profile < 1f ? Mathf.Lerp(1f, 0.25f, u) : q.profile < 2f ? Mathf.Lerp(1f, 0.55f, u * u * u) : Mathf.Lerp(0.55f, 1f, Mathf.Sin(u * Mathf.PI * 0.85f));
                float len = reachB * prof * Range(rng, 0.85f, 1.1f);
                var at = At(t);
                float rot = rot0 + i * Mathf.PI / q.whorl;                         // whorls alternate
                for (int j = 0; j < q.whorl; j++)
                {
                    float a = rot + j * Mathf.PI * 2f / q.whorl + Range(rng, -0.12f, 0.12f);
                    var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float tilt = q.rise * Mathf.Lerp(1f, 0.75f, u);
                    var d0 = up * Mathf.Cos(tilt) + o * Mathf.Sin(tilt);
                    var p1 = at + d0 * len * 0.5f;
                    var p2 = p1 + (o + up * q.tipUp).normalized * len * 0.5f;      // turning up (or drooping)
                    float br = rb * Mathf.Lerp(0.22f, 0.12f, u);
                    Tube(b, new System.Collections.Generic.List<Vector3> { at, p1, p2 }, new[] { br, br * 0.75f, br * 0.35f }, stem * 1.04f, 4);
                    // twigs at the branch's nodes, each with leaf stars along it
                    for (int w = 1; w <= 2; w++)
                    {
                        float tw = w / 2.6f;
                        var foot = w < 2 ? Vector3.Lerp(at, p1, tw * 2f) : Vector3.Lerp(p1, p2, (tw - 0.5f) * 2f);
                        var along = (w < 2 ? p1 - at : p2 - p1).normalized;
                        var side = Vector3.Cross(along, up).normalized;
                        for (int f = w == 1 ? -1 : 1; f <= 1; f += 2)
                        {
                            var td = (along * 0.6f + side * f * 0.8f + up * 0.25f).normalized;
                            float tl = len * Range(rng, 0.28f, 0.38f) * (1f - 0.2f * w / 3f);
                            var tip = foot + td * tl;
                            Stick(b, foot, tip, br * 0.18f, stem * 1.08f);
                                                        Fringe(b, rng, foot, tip + td * q.leaf * H * 0.5f, q.leaf * H, 3, Shade(rng, leaf));
                            if (rng.NextDouble() < q.coneP * (showCones ? 1.6f : 1f))
                                LycoCone(b, rng, tip, td, q.leaf * H * 1.4f, q.leaf * H * 0.28f);
                        }
                    }
                    LeafStar(b, rng, p2, (p2 - p1).normalized, q.leaf * H, q.leaves, Shade(rng, leaf) * 1.05f, q.dissected);
                    {
                        Fringe(b, rng, Vector3.Lerp(at, p1, 0.3f), p1, q.leaf * H * 0.9f, 3, Shade(rng, leaf) * 0.95f);
                        Fringe(b, rng, p1, p2, q.leaf * H * 0.8f, 3, Shade(rng, leaf));
                    }
                }
            }
            // the leader's tip
            var topAt = At(1f);
            LeafStar(b, rng, At(0.97f), up, q.leaf * H * 0.9f, q.leaves, Shade(rng, leaf) * 1.08f, q.dissected);
            LycoCone(b, rng, topAt, up, q.leaf * H * 1.2f, q.leaf * H * 0.25f);
        }

        // A leafy fringe along a shoot from `a` to `b`: a flat, sky-facing strip `half` wide each
        // side, its edges cut into a zigzag of leaf tips (`steps` teeth a side), both faces drawn,
        // drooping a little at the edges. The look of a shoot densely set with narrow leaves, cheap.
        static void Fringe(Builder b, System.Random rng, Vector3 a, Vector3 e, float half, int steps, Color c, float droop = 0.3f)
        {
            var d = e - a;
            var side = Vector3.Cross(d, Vector3.up);
            if (side.sqrMagnitude < 1e-10f) side = Vector3.Cross(d, Vector3.right);
            side = side.normalized;
            var top = c; top.a = 1f;
            var under = c * 0.72f; under.a = 1f;
            for (int i = 0; i < steps; i++)
            {
                float t0 = i / (float)steps, t1 = (i + 1f) / steps, tm = (t0 + t1) * 0.5f;
                var p0 = a + d * t0; var p1 = a + d * t1;
                float w = half * Mathf.Lerp(1f, 0.55f, tm) * Range(rng, 0.85f, 1.15f);
                for (int k = -1; k <= 1; k += 2)
                {
                    var tip = a + d * (tm + 0.5f / steps) + side * (k * w) - Vector3.up * w * droop;
                    var n = Vector3.Cross(p1 - p0, tip - p0) * k;
                    if (n.y < 0f) n = -n;
                    var col = top * Range(rng, 0.9f, 1.1f); col.a = 1f;
                    b.AddTri(p0, tip, p1, col, p0 - n.normalized * half);
                    b.AddTri(p0, p1, tip, under, p0 + n.normalized * half);
                }
            }
        }

        // A star of narrow leaves round a twig at `at` (axis `axis`), spread nearly flat and tilted
        // to face the light: `n` spikes, one triangle a side; `dissected` doubles each into a fork
        static void LeafStar(Builder b, System.Random rng, Vector3 at, Vector3 axis, float length, int n, Color c, bool dissected)
        {
            var normal = (axis * 0.5f + Vector3.up).normalized;
            var (u, v) = Across(normal);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / n;
                var d = (u * Mathf.Cos(a) + v * Mathf.Sin(a) + normal * 0.15f).normalized;
                float l = length * Range(rng, 0.85f, 1.1f);
                if (dissected)
                {
                    var mid = at + d * l * 0.5f;
                    Spike(b, at, mid, 0.16f * l, c);
                    for (int f = -1; f <= 1; f += 2)
                        Spike(b, mid, mid + (d + (u * -Mathf.Sin(a) + v * Mathf.Cos(a)) * f * 0.45f).normalized * l * 0.55f, 0.1f * l, c * 1.04f);
                }
                else Spike(b, at, at + d * l, 0.18f * l, c * Range(rng, 0.92f, 1.08f));
            }
        }
    
        // ---- Tree ferns and frond-crowned seed ferns ----
        // A trunk (slim, or swollen at the foot by a mantle of roots) under a crown of big pinnate
        // fronds arching out and drooping, a skirt of dead brown fronds below them on some; or the
        // fronds in two opposite rows (Megaphyton), or scattered along the upper trunk (Tempskya).

        sealed class FernSpec
        {
            public float H = 0.42f;         // height × s
            public float slender = 12f;     // final height : trunk diameter (above any mantle)
            public float mantle;            // the root mantle: the foot this many times wider than the trunk above
            public int fronds = 14;
            public float frondLen = 0.55f;  // frond length × final height
            public float width = 0.22f;     // frond half-width : length
            public float rise = 0.5f;       // radians above level at the foot of a young frond
            public float droop = 0.45f;     // how far a frond's tip falls, × its length
            public int pinnae = 9;
            public int dead;                // dead fronds hanging down the trunk
            public bool bases;              // persistent leaf bases studding the trunk (medullosans)
            public bool rows;               // fronds in two opposite rows (Megaphyton), big scars in two rows
            public bool along;              // small fronds all along the upper trunk (Tempskya), no crown
            public Color trunk = new(0.30f, 0.24f, 0.17f);
            public Color frond = new(0.24f, 0.46f, 0.18f);
        }

        // Canopy species whose builder draws its own spores (sori, cones), so AddFruitAndBlossom
        // doesn't dot them over the leaves as well (EarlyTrees.cs DrawsOwnSpores)
        static readonly OwnSporesSet CanopyDrawsOwn = new();

        // Every canopy species drawn by its own builder here draws its own fruit, flowers, cones and
        // spores (cheap, low-poly: LightFruitAndBlossom), so the generic dotting is skipped for it.
        sealed class OwnSporesSet
        {
            readonly System.Collections.Concurrent.ConcurrentDictionary<string, bool> cache = new();
            public bool Contains(string id) => id != null && cache.GetOrAdd(id, HasOwnBuilder);
        }

        static bool HasOwnBuilder(string id) =>
            id is "crossozamia" or "nilssonia" or "bamboo" ||
            LycoSpecFor(id) != null || CalaSpecFor(id) != null || FernSpecFor(id) != null || CordSpecFor(id) != null ||
            CladoSpecFor(id) != null || SpraySpecFor(id) != null || ConSpecFor(id) != null || PalmSpecFor(id) != null ||
            GinkgoSpecFor(id) != null || LeafSpecFor(id) != null || ClimbSpecFor(id) != null;

        static FernSpec FernSpecFor(string id) => id switch
        {
            "psaronius" => new FernSpec { H = 0.75f, slender = 16f, mantle = 2.4f, fronds = 13, frondLen = 0.5f, rise = 0.5f, droop = 0.4f, width = 0.17f, dead = 2, pinnae = 12, trunk = new Color(0.27f, 0.22f, 0.16f) },
            "medullosa" => new FernSpec { H = 0.55f, slender = 9f, fronds = 9, frondLen = 0.6f, rise = 0.45f, droop = 0.6f, width = 0.26f, bases = true, pinnae = 11, trunk = new Color(0.33f, 0.28f, 0.20f), frond = new Color(0.20f, 0.40f, 0.17f) },
            "sutcliffia" => new FernSpec { H = 0.45f, slender = 9f, fronds = 8, frondLen = 0.55f, rise = 0.45f, droop = 0.55f, width = 0.26f, bases = true, pinnae = 10, trunk = new Color(0.33f, 0.28f, 0.20f), frond = new Color(0.21f, 0.41f, 0.17f) },
            "dicksonia" => new FernSpec { H = 0.45f, slender = 8f, mantle = 1.35f, fronds = 18, frondLen = 0.55f, rise = 0.55f, droop = 0.35f, width = 0.2f, dead = 5, pinnae = 11, trunk = new Color(0.33f, 0.22f, 0.15f), frond = new Color(0.24f, 0.46f, 0.16f) },
            "tempskya" => new FernSpec { H = 0.5f, slender = 6f, mantle = 1.7f, along = true, fronds = 30, frondLen = 0.16f, rise = 0.4f, droop = 0.25f, width = 0.3f, pinnae = 5, trunk = new Color(0.30f, 0.24f, 0.17f) },
            "megaphyton" => new FernSpec { H = 0.75f, slender = 15f, mantle = 2.0f, rows = true, fronds = 10, frondLen = 0.42f, rise = 0.5f, droop = 0.4f, width = 0.18f, pinnae = 12},
            _ => null,
        };

        static void AddFernTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, FernSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.88f, 1.12f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float r = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.trunk, 0.06f);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.03f * H;
            Vector3 At(float t) => root + up * H * t + lean * t * t;
            // the trunk, swollen at the foot by its root mantle (a cone of roots), rough and fibrous
            var pts = new System.Collections.Generic.List<Vector3>(); var radii = new System.Collections.Generic.List<float>();
            const int rings = 10;
            for (int i = 0; i <= rings; i++)
            {
                float t = i / (float)rings;
                pts.Add(At(t) - (i == 0 ? up * 0.01f * H : Vector3.zero));
                float m = q.mantle > 0f ? 1f + (q.mantle - 1f) * Mathf.Pow(1f - t, 1.6f) : 1f + 0.25f * Mathf.Pow(1f - t, 8f);
                radii.Add(r * m * (q.along ? Mathf.Lerp(1f, 0.55f, t) : Mathf.Lerp(1f, 0.85f, t)));
            }
            Tube(b, pts, radii, bark, 9, ring => ring % 2 == 0 ? 1.08f : 0.9f, side => side % 3 == 0 ? 1.1f : 0.96f, halfTwist: true, mottle: 0.3f);
            var top = At(1f);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            float len = q.frondLen * H * tallK / wideK;     // fronds spread sideways, so drawn at their final reach
            var green = L(q.frond);
            if (q.bases || q.rows)
            {
                // leaf bases or big leaf scars on the trunk
                int n = q.rows ? 8 : 14;
                for (int i = 0; i < n; i++)
                {
                    float t = Mathf.Lerp(0.15f, 0.92f, (i + 0.5f) / n);
                    float a = q.rows ? a0 + (i % 2) * Mathf.PI : a0 + i * 2.39996f;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float rr = r * (q.mantle > 0f ? 1f + (q.mantle - 1f) * Mathf.Pow(1f - t, 1.6f) : 1f);
                    if (q.rows) Bead(b, At(t) + d * rr * 0.95f, new Vector3(rr * 0.5f, rr * 0.12f, rr * 0.7f), bark * 0.65f, d);
                    else AddLimb(b, At(t) + d * rr * 0.8f, At(t) + d * rr * 1.7f - up * rr * 0.6f, rr * 0.3f, rr * 0.15f, bark * 1.1f);
                }
            }
            if (q.along)
            {
                // Tempskya: small fronds standing out all over the upper part of the false trunk
                for (int i = 0; i < q.fronds; i++)
                {
                    float t = Mathf.Lerp(0.45f, 1f, Mathf.Sqrt((i + 0.5f) / q.fronds));
                    float a = a0 + i * 2.39996f;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float rr = radii[Mathf.Clamp(Mathf.RoundToInt(t * rings), 0, rings)];
                    float l = len * Range(rng, 0.8f, 1.15f);
                    AddFrond(b, At(t) + d * rr * 0.9f, d, l, l * Mathf.Sin(q.rise), l * q.droop, l * q.width, Shade(rng, green, 0.08f), FrondCut.Pinnate, q.pinnae);
                }
                return;
            }
            // the dead fronds hanging down below the crown
            var brown = new Color(0.45f, 0.34f, 0.20f);
            for (int i = 0; i < q.dead; i++)
            {
                float a = a0 + (i + 0.5f) * Mathf.PI * 2f / Mathf.Max(1, q.dead) + Range(rng, -0.3f, 0.3f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float l = len * Range(rng, 0.55f, 0.75f);
                AddFrond(b, top - up * r * 0.5f + d * r, (d - up * 2.2f).normalized, l, 0f, l * 0.15f, l * q.width * 0.6f, brown * Range(rng, 0.85f, 1.1f), FrondCut.Pinnate, 6);
            }
            // the crown: young fronds rising in the middle, older ones arching out and drooping
            for (int i = 0; i < q.fronds; i++)
            {
                float t = i / (float)(q.fronds - 1);                 // 0 oldest .. 1 youngest
                float a = q.rows ? a0 + (i % 2) * Mathf.PI + Range(rng, -0.35f, 0.35f) : a0 + i * 2.39996f;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float l = len * Mathf.Lerp(1f, 0.75f, t * t) * Range(rng, 0.88f, 1.1f);
                float rise = Mathf.Lerp(0.2f, q.rise + 0.5f, t) + Range(rng, -0.1f, 0.1f);
                var foot = top + d * r * 0.6f + up * r * Mathf.Lerp(-0.4f, 0.6f, t);
                var col = Color.Lerp(green * 0.9f, green * 1.12f, t) * Range(rng, 0.93f, 1.06f);
                AddFrond(b, foot, d, l, l * Mathf.Sin(rise) * 0.8f, l * q.droop * Mathf.Lerp(0.7f, 0.25f, t), l * q.width, col, FrondCut.Pinnate, q.pinnae);
                // ripe sori on about half the fronds: a few rusty dots along the frond, seen from above
                if (TryColor(plant.fruit, out var sorus) && plant.fruitForm == "Sori" && rng.NextDouble() < 0.5)
                    for (int k = 1; k <= 3; k++)
                    {
                        float ft = k / 4.5f;
                        var dot = foot + d * l * ft + up * (l * Mathf.Sin(rise) * 0.8f * Mathf.Sin(ft * Mathf.PI) * 0.8f - l * q.droop * 0.5f * ft * ft) + up * l * 0.01f;
                        Bead(b, dot, new Vector3(l * 0.03f, l * 0.012f, l * 0.03f), sorus * Range(rng, 0.9f, 1.1f), up);
                    }
            }
            // a fiddlehead or two in the middle
            for (int i = 0, n = rng.Next(1, 3); i < n; i++)
            {
                var d = new Vector3(Range(rng, -0.3f, 0.3f), 1f, Range(rng, -0.3f, 0.3f)).normalized;
                var p0 = top + up * r * 0.5f; var p1 = p0 + d * len * 0.12f;
                AddLimb(b, p0, p1, r * 0.12f, r * 0.09f, green * 1.1f);
                Bead(b, p1, Vector3.one * r * 0.22f, green * 1.15f, up);
            }
        }

        // A strap leaf in three segments (6 triangles, both faces drawn by the leaf material as
        // StrapLeaf's): from `root` toward `dir`, leaving `rise` radians above level and arching
        // down by `droop` × its length; narrowing at the foot, blunt at the tip
        static void LightStrap(Builder b, Vector3 root, Vector3 dir, float length, float half, float rise, float droop, Color color)
        {
            var side = Vector3.Cross(Vector3.up, dir).normalized;
            var start = (dir * Mathf.Cos(rise) + Vector3.up * Mathf.Sin(rise)).normalized;
            Vector3 At(float t) => root + start * length * t - Vector3.up * droop * length * t * t;
            var below = root - Vector3.up * length;
            float[] ts = { 0f, 0.3f, 0.7f, 1f }, ws = { 0.35f, 1f, 0.95f, 0.55f };
            int first = b.VertexCount;
            for (int i = 0; i < 4; i++)
            {
                var m = At(ts[i]);
                var along = (At(Mathf.Min(1f, ts[i] + 0.05f)) - At(Mathf.Max(0f, ts[i] - 0.05f))).normalized;
                var up = Vector3.Cross(side, along).normalized; if (up.y < 0f) up = -up;
                var c = color * Mathf.Lerp(1.02f, 0.88f, ts[i]); c.a = 0f;
                b.AddVertex(m + side * half * ws[i], up, c);
                b.AddVertex(m - side * half * ws[i], up, c * 0.92f);
            }
            for (int i = 0; i < 3; i++)
            {
                int a0 = first + i * 2, a1 = a0 + 1, b0 = a0 + 2, b1 = a0 + 3;
                b.AddSharedTri(a0, b0, b1, below); b.AddSharedTri(a0, b1, a1, below);
            }
        }

        // ---- Cordaitean trees ----
        // A tall, straight trunk clear for much of its height, branching at the top into ascending
        // limbs that fork once or twice; each branch end a dense spiral tuft of big strap-shaped,
        // parallel-veined leaves (Grand'Eury's reconstruction). Or (stilt) a shrubby clump of stems
        // on arching stilt roots, as Cridland reconstructed Mesoxylon for brackish swamps.

        sealed class CordSpec
        {
            public float H = 0.9f;
            public float slender = 28f;     // final height : basal diameter
            public float crownAt = 0.62f;   // where the limbs start, × height
            public float width = 0.42f;     // final crown width : final height
            public int limbs = 6;
            public int depth = 1;           // forks of each limb
            public float leaf = 0.075f;     // leaf length × height
            public float leafW = 0.13f;     // leaf width : length
            public int leaves = 7;          // per tuft
            public bool stilt;              // a clump of stems on stilt roots (Mesoxylon)
            public bool pyramid;            // a conifer-like tiered crown (Pitus, inferred)
            public Color bark = new(0.40f, 0.34f, 0.27f);
            public Color leafC = new(0.20f, 0.40f, 0.18f);
        }

        static CordSpec CordSpecFor(string id) => id switch
        {
            "cordaites" => new CordSpec { leaf = 0.14f, leafW = 0.28f, leaves = 10, depth = 1, limbs = 11},
            "rufloria" => new CordSpec { H = 0.8f, slender = 24f, leaf = 0.11f, leafW = 0.2f, leaves = 13, depth = 1, limbs = 8, width = 0.45f },
            "noeggerathiopsis" => new CordSpec { H = 0.8f, slender = 24f, leaf = 0.12f, leafW = 0.3f, leaves = 13, depth = 1, limbs = 8, width = 0.45f },
            "pitus" => new CordSpec { H = 1.0f, slender = 18f, crownAt = 0.6f, leaf = 0.11f, leafW = 0.26f, leaves = 13, depth = 1, limbs = 8, width = 0.45f },
            "mesoxylon" => new CordSpec { H = 0.55f, slender = 16f, stilt = true, leaf = 0.14f, leafW = 0.28f, leaves = 12, width = 0.5f },
            _ => null,
        };

        static void AddCordaitean(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, CordSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.bark, 0.06f);
            var leaf = L(q.leafC);
            float leafLen = q.leaf * H;
            float R = q.width * H * tallK / wideK * 0.5f;
            var tips = new System.Collections.Generic.List<Vector3>();
            if (q.stilt)
            {
                // several leaning stems from a nest of arching stilt roots
                int stems = rng.Next(2, 4);
                for (int k = 0; k < stems; k++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var foot = root + o * rb * 1.5f * k + up * H * 0.12f;
                    var top = foot + (up + o * Range(rng, 0.1f, 0.3f)).normalized * H * Range(rng, 0.65f, 0.8f);
                    AddLimb(b, foot, top, rb * 0.8f, rb * 0.45f, bark);
                    for (int i = 0, n = rng.Next(4, 6); i < n; i++)
                    {
                        float ra = a + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                        var ro = new Vector3(Mathf.Cos(ra), 0f, Mathf.Sin(ra));
                        var end = foot + ro * H * Range(rng, 0.12f, 0.18f) - up * H * 0.12f;
                        Tube(b, Curve(foot, foot + ro * H * 0.08f + up * H * 0.02f, end, 3), new[] { rb * 0.35f, rb * 0.3f, rb * 0.25f, rb * 0.2f }, bark * 0.9f, 4);
                    }
                    for (int i = 0, n = rng.Next(3, 5); i < n; i++)
                    {
                        float ba = Range(rng, 0f, Mathf.PI * 2f);
                        var bo = new Vector3(Mathf.Cos(ba), 0f, Mathf.Sin(ba));
                        var from = Vector3.Lerp(foot, top, Range(rng, 0.55f, 0.95f));
                        Branch(b, rng, from, (bo + up * 0.9f).normalized, R * Range(rng, 0.5f, 0.75f), rb * 0.3f, 0, -0.2f, bark, tips);
                    }
                    tips.Add(top);
                }
            }
            else
            {
                var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.01f * H;
                float topT = q.pyramid ? 0.97f : q.crownAt + 0.12f;
                LoftTrunk(b, rng, root - up * 0.01f * H, H * topT, new[] { 0f, 0.03f, 0.1f, 0.5f, 0.85f, 1f },
                          new[] { rb * 1.3f, rb * 1.1f, rb, rb * 0.85f, rb * 0.65f, rb * 0.5f }, 8, 5, 0.03f, 4, 0.3f, 0.06f, lean, bark);
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                if (q.pyramid)
                {
                    // tiers of level branches shortening upward, a conifer-like spire
                    int tiers = rng.Next(6, 8);
                    for (int k = 0; k < tiers; k++)
                    {
                        float u = k / (float)(tiers - 1);
                        float t = Mathf.Lerp(q.crownAt, 0.95f, u);
                        var at = TrunkAt(root, H * topT, lean, t / topT);
                        for (int j = 0, m = 4; j < m; j++)
                        {
                            float a = a0 + k * 0.8f + j * Mathf.PI * 2f / m;
                            var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                            Branch(b, rng, at, (o + up * 0.35f).normalized, R * Mathf.Lerp(1f, 0.3f, u) * Range(rng, 0.85f, 1.1f), rb * 0.25f, 1, -0.3f, bark, tips);
                        }
                    }
                    tips.Add(TrunkAt(root, H * topT, lean, 1f));
                }
                else
                {
                    // limbs from the top of the bole, ascending 30-50 degrees and forking
                    for (int j = 0; j < q.limbs; j++)
                    {
                        float t = Mathf.Lerp(q.crownAt, topT, j / (float)Mathf.Max(1, q.limbs - 1));
                        float a = a0 + j * 2.39996f;
                        var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                        var at = TrunkAt(root, H * topT, lean, t / topT);
                        float tilt = Range(rng, 0.55f, 0.95f);
                        var dir = up * Mathf.Cos(tilt) + o * Mathf.Sin(tilt);
                        Branch(b, rng, at, dir, R * Range(rng, 0.7f, 0.9f) / Mathf.Max(0.4f, Mathf.Sin(tilt)) * 0.75f, rb * 0.42f, q.depth, -0.15f, bark, tips);
                    }
                    tips.Add(TrunkAt(root, H * topT, lean, 1f));
                }
            }
            // a spiral tuft of strap leaves on every branch end, the outer ones arching down
            foreach (var tip in tips)
            {
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                for (int i = 0; i < q.leaves; i++)
                {
                    float t = i / (float)(q.leaves - 1);
                    float a = a0 + i * 2.39996f;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float l = leafLen * Range(rng, 0.8f, 1.15f);
                    LightStrap(b, tip, d, l, l * q.leafW * 0.5f, Mathf.Lerp(0.1f, 1.2f, t) + Range(rng, -0.15f, 0.15f), Mathf.Lerp(0.5f, 0.1f, t),
                               Shade(rng, leaf, 0.08f) * Mathf.Lerp(0.9f, 1.1f, t));
                }
            }
        }
    
        // ---- Cladoxylopsids (Wattieza, Calamophyton, Pseudosporochnus, Xinicaulis) ----
        // A slender, straight trunk on a swollen, bulb-like foot, crowned by a goblet of many
        // branches that rise steeply and fan out, each dividing digitately into thin branchlets
        // tipped with fine, forking, leafless twig systems; no leaves (Stein et al. 2007, Nature).

        sealed class CladoSpec
        {
            public float H = 0.75f;
            public float slender = 26f;     // final height : trunk diameter above the bulb
            public float bulb = 2.2f;       // the foot's swelling
            public float crownAt = 0.8f;    // where the branches leave, × height
            public float width = 0.4f;      // final crown width : final height
            public int branches = 12;
            public int fingers = 3;         // branchlets per branch
            public float twig = 0.05f;      // twig fan length × height
            public float coneP = 0.15f;     // fertile twigs (spore sacs)
            public Color bark = new(0.42f, 0.36f, 0.24f);
            public Color twigC = new(0.36f, 0.44f, 0.20f);
        }

        static CladoSpec CladoSpecFor(string id) => id switch
        {
            "wattieza" => new CladoSpec { bulb = 3f, branches = 13, twig = 0.07f, width = 0.46f, crownAt = 0.78f },
            "calamophyton" => new CladoSpec { H = 0.6f, slender = 14f, bulb = 1.6f, crownAt = 0.62f, branches = 6, fingers = 3, width = 0.55f, twig = 0.06f },
            "pseudosporochnus" => new CladoSpec { H = 0.65f, slender = 18f, bulb = 1.8f, crownAt = 0.72f, branches = 8, fingers = 3, width = 0.45f, twig = 0.06f },
            "xinicaulis" => new CladoSpec { H = 0.8f, slender = 18f, bulb = 2.4f, crownAt = 0.78f, branches = 12, fingers = 3, width = 0.5f },
            _ => null,
        };

        static void AddCladoxyl(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, CladoSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float r = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.bark, 0.06f);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.01f * H;
            float top = q.crownAt;
            // the trunk: a bulb at the foot narrowing quickly into a slim column, ribbed by its strands
            var pts = new System.Collections.Generic.List<Vector3>(); var radii = new System.Collections.Generic.List<float>();
            for (int i = 0; i <= 12; i++)
            {
                float t = i / 12f;
                pts.Add(root + up * H * top * t + lean * t * t - (i == 0 ? up * 0.01f * H : Vector3.zero));
                float bulge = 1f + (q.bulb - 1f) * Mathf.Exp(-t * 14f) * (t < 0.03f ? Mathf.Lerp(0.85f, 1f, t / 0.03f) : 1f);
                radii.Add(r * bulge * Mathf.Lerp(1f, 1.1f, t));   // a little wider under the crown
            }
            Tube(b, pts, radii, bark, 10, null, side => side % 2 == 0 ? 1.05f : 0.95f, mottle: 0.2f);
            var crown = root + up * H * top + lean;
            float R = q.width * H * tallK / wideK * 0.5f;
            float crownH = H * (1f - top);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var twigC = L(q.twigC);
            for (int i = 0; i < q.branches; i++)
            {
                // branches in a spiral round the top, the inner ones steeper
                float a = a0 + i * 2.39996f;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float k = Range(rng, 0.65f, 1f);
                var foot = crown + o * r * 0.8f - up * Range(rng, 0f, 0.04f) * H;
                var end = crown + o * R * 0.55f * k + up * crownH * Mathf.Lerp(0.55f, 0.8f, k);
                var mid = Vector3.Lerp(foot, end, 0.5f) - o * R * 0.08f;   // rising steeply, then spreading
                Tube(b, new System.Collections.Generic.List<Vector3> { foot, mid, end }, new[] { r * 0.32f, r * 0.26f, r * 0.18f }, bark * 1.05f, 4);
                // digitate branchlets fanning up and out from the branch end, each with twig fans
                for (int f = 0; f < q.fingers; f++)
                {
                    float fa = a + Mathf.Lerp(-0.6f, 0.6f, (f + 0.5f) / q.fingers);
                    var fo = new Vector3(Mathf.Cos(fa), 0f, Mathf.Sin(fa));
                    var tip = end + fo * R * 0.4f * k + up * crownH * Range(rng, 0.15f, 0.3f);
                    Stick(b, end, tip, r * 0.1f, bark * 1.1f);
                    TwigFan(b, rng, Vector3.Lerp(end, tip, 0.5f), (fo + up * 0.6f).normalized, q.twig * H, 3, Shade(rng, twigC), false);
                    TwigFan(b, rng, tip, (fo + up * 0.3f).normalized, q.twig * H * 1.2f, 4, Shade(rng, twigC) * 1.05f, rng.NextDouble() < q.coneP);
                }
            }
        }

        // ---- Spray-branched trees: Archaeopteris, Glossopteris, Dicroidium ----
        // A straight trunk with branches in a spiral up the crown, each a flat, horizontal frond-like
        // branch system: an axis with side branches, all set with leaves in one plane. The leaves are
        // `kind` 0 small, fern-like (Archaeopteris: a leafy fringe), 1 tongue-shaped in clusters
        // (Glossopteris), 2 forked fronds (Dicroidium).

        sealed class SpraySpec
        {
            public float H = 0.85f;
            public float slender = 26f;
            public float crownAt = 0.25f;   // the lowest branches, × height
            public float width = 0.45f;     // final crown width : final height
            public int branches = 18;
            public float shape;             // 0 cone, 1 ovoid / column, 2 umbrella (wide at the top)
            public float droop = 0.15f;
            public int kind;
            public float leaf = 0.05f;      // leaf (or fringe width) × height
            public bool spire = true;       // a leader to the top
            public Color bark = new(0.40f, 0.33f, 0.26f);
            public Color leafC = new(0.24f, 0.42f, 0.18f);
        }

        static SpraySpec SpraySpecFor(string id) => id switch
        {
            "archaeopteris" => new SpraySpec { branches = 40, leaf = 0.09f, width = 0.5f, crownAt = 0.3f },
            "svalbardia" => new SpraySpec { H = 0.7f, slender = 22f, branches = 22, leaf = 0.07f, width = 0.48f, crownAt = 0.28f, leafC = new Color(0.26f, 0.44f, 0.19f) },
            "glossopteris" => new SpraySpec { H = 0.85f, slender = 22f, branches = 32, kind = 1, shape = 1f, leaf = 0.09f, width = 0.6f, crownAt = 0.3f, droop = 0.05f, leafC = new Color(0.22f, 0.40f, 0.17f) },
            "gangamopteris" => new SpraySpec { H = 0.7f, slender = 20f, branches = 26, kind = 1, shape = 1f, leaf = 0.095f, width = 0.6f, crownAt = 0.2f, droop = 0.05f, leafC = new Color(0.24f, 0.42f, 0.18f) },
            "dicroidium" => new SpraySpec { H = 0.85f, slender = 22f, branches = 14, kind = 2, shape = 1f, leaf = 0.09f, width = 0.55f, crownAt = 0.38f, spire = false, droop = 0.1f, leafC = new Color(0.25f, 0.44f, 0.18f) },
            _ => null,
        };

        static void AddSprayTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, SpraySpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.bark, 0.06f);
            var leaf = L(q.leafC);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * H;
            float topT = q.spire ? 0.98f : 0.8f;
            LoftTrunk(b, rng, root - up * 0.01f * H, H * topT, new[] { 0f, 0.03f, 0.1f, 0.4f, 0.7f, 1f },
                      new[] { rb * 1.3f, rb * 1.1f, rb, rb * 0.8f, rb * 0.55f, rb * 0.15f }, 8, 5, 0.04f, 4, 0.35f, 0.06f, lean, bark);
            float R = q.width * H * tallK / wideK * 0.5f;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < q.branches; i++)
            {
                float u = (i + Range(rng, 0f, 0.6f)) / q.branches;     // 0 lowest .. 1 top
                float t = Mathf.Lerp(q.crownAt, topT * 0.97f, u);
                float prof = q.shape < 1f ? Mathf.Lerp(1f, 0.15f, u)
                           : q.shape < 2f ? Mathf.Sin(Mathf.Lerp(0.35f, 1f, u) * Mathf.PI) * 0.9f + 0.1f
                           : Mathf.Lerp(0.45f, 1f, Mathf.Sqrt(u));
                float len = R * prof * Range(rng, 0.85f, 1.1f);
                float a = a0 + i * 2.39996f;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = TrunkAt(root, H * topT, lean, t / topT);
                var dir = (o + up * Mathf.Lerp(0.15f, 0.5f, u) - up * q.droop).normalized;
                var end = from + dir * len;
                var side = Vector3.Cross(dir, up).normalized;
                AddLimb(b, from, end, rb * 0.3f, rb * 0.08f, bark * 1.05f);
                if (q.kind == 0)
                {
                    // the flat spray: the axis and two rows of side branchlets, all fringed with leaves
                    Fringe(b, rng, Vector3.Lerp(from, end, 0.15f), end + dir * q.leaf * H * 0.5f, q.leaf * H, 4, Shade(rng, leaf, 0.08f), 0.2f);
                    for (int j = 1; j <= 3; j++)
                        for (int k = -1; k <= 1; k += 2)
                        {
                            var at = Vector3.Lerp(from, end, j / 4.2f);
                            var bd = (dir * 0.7f + side * k).normalized;
                            Fringe(b, rng, at, at + bd * len * Mathf.Lerp(0.4f, 0.2f, j / 3f), q.leaf * H * 0.8f, 2, Shade(rng, leaf, 0.08f) * 0.95f, 0.25f);
                        }
                }
                else
                {
                    // leaf clusters (tongues) or forked fronds along and at the end of the branch
                    for (int j = q.kind == 2 ? 2 : 1; j <= 3; j++)
                    {
                        var at = Vector3.Lerp(from, end, j / 3f);
                        if (q.kind == 1)
                        {
                            float c0 = Range(rng, 0f, Mathf.PI * 2f);
                            for (int m = 0; m < 5; m++)
                            {
                                float ca = c0 + m * Mathf.PI * 2f / 5f;
                                var cd = new Vector3(Mathf.Cos(ca), 0f, Mathf.Sin(ca));
                                float l = q.leaf * H * Range(rng, 0.85f, 1.15f);
                                LightStrap(b, at, cd, l, l * 0.17f, Range(rng, 0.2f, 0.7f), 0.25f, Shade(rng, leaf, 0.08f));
                            }
                        }
                        else
                        {
                            for (int k = -1; k <= 1; k += 2)
                            {
                                var fd = (dir * 0.6f + side * k * 0.8f).normalized;
                                float l = q.leaf * H * Range(rng, 0.85f, 1.15f);
                                // the forked (Y) frond: a short stalk and two pinnate halves
                                var fork = at + fd * l * 0.15f + up * l * 0.05f;
                                AddLimb(b, at, fork, rb * 0.05f, rb * 0.04f, Shade(rng, leaf) * 0.8f);
                                for (int y = -1; y <= 1; y += 2)
                                    AddFrond(b, fork, (fd + side * k * 0.0f + Vector3.Cross(fd, up).normalized * y * 0.45f).normalized, l, l * 0.15f, l * 0.25f, l * 0.16f,
                                             Shade(rng, leaf, 0.08f), FrondCut.Pinnate, 6);
                            }
                        }
                    }
                }
            }
            if (q.spire) Fringe(b, rng, TrunkAt(root, H * topT, lean, 0.94f), TrunkAt(root, H * topT, lean, 1f) + up * q.leaf * H, q.leaf * H * 0.7f, 2, leaf);
        }
    
        // ---- Conifers ----
        // After the approved coast redwood: a tapering bole running on as one leader, carrying tier
        // upon tier of branches clothed in needle boughs, so the outline stays a conifer's (cone,
        // column, spire) whatever its proportions. Per species: the crown's outline (`profile`),
        // how the branches hang (`droop`), whorled or scattered tiers, and the foliage: dense
        // boughs (firs, spruces), tufts at the branch ends (pines), flat sprays (cypresses, cedars of
        // the scale-leaved kind), or a light, airy veil (larches, deciduous redwoods).

        sealed class ConSpec
        {
            public float H = 0.9f;
            public float slender = 26f;       // final height : basal diameter
            public float crownAt = 0.15f;     // the lowest live branches, × height
            public float width = 0.36f;       // final crown width : final height
            public int profile;               // 0 cone, 1 narrow column, 2 flat-topped umbrella, 3 open ovoid (old pine), 4 broad dome-cone
            public int tiers = 12;
            public int whorl = 4;             // branches per tier
            public float droop;               // branch tips hang (+) or sweep up (-)
            public int foliage;               // 0 boughs, 1 pine tufts, 2 flat sprays, 3 airy (deciduous)
            public float density = 1f;        // foliage per branch
            public bool blunt;                // a rounded / flat top instead of a spire
            public bool regularWhorls;        // neat whorls (araucarians, Sciadopitys)
            public float flare = 0.3f;        // foot flare
            public int knees;                 // cypress knees round the foot (bald cypress)
            public float lean;                // trunk lean, × height
            public Color needle = new(0.10f, 0.29f, 0.18f);
            public Color tip = new(0.22f, 0.45f, 0.26f);
            public Color bark = new(0.36f, 0.25f, 0.16f);
        }

        static ConSpec ConSpecFor(string id) => id switch
        {
            "picea" => new ConSpec { density = 1.35f, width = 0.27f, tiers = 14, droop = 0.15f, crownAt = 0.08f },
            "abies" => new ConSpec { width = 0.46f, tiers = 16, density = 2.0f, droop = -0.02f, crownAt = 0.04f, needle = new Color(0.08f, 0.26f, 0.17f), bark = new Color(0.42f, 0.40f, 0.36f) },
            "tsuga" => new ConSpec { width = 0.33f, profile = 4, foliage = 2, droop = 0.2f, tiers = 12, crownAt = 0.08f, bark = new Color(0.38f, 0.27f, 0.20f) },
            "pseudotsuga" => new ConSpec { H = 1.0f, slender = 22f, width = 0.3f, crownAt = 0.4f, tiers = 14, droop = 0.1f, bark = new Color(0.34f, 0.24f, 0.17f) },
            "pinus" => new ConSpec { slender = 20f, profile = 3, foliage = 1, density = 1.0f, crownAt = 0.4f, width = 0.55f, tiers = 8, whorl = 4, lean = 0.03f, bark = new Color(0.55f, 0.35f, 0.22f), needle = new Color(0.16f, 0.36f, 0.20f) },
            "woodworthia" => new ConSpec { slender = 24f, profile = 4, crownAt = 0.4f, width = 0.38f, tiers = 11, bark = new Color(0.40f, 0.30f, 0.22f) },
            "eathiestrobus" => new ConSpec { slender = 26f, profile = 4, foliage = 1, density = 0.8f, crownAt = 0.3f, width = 0.42f, tiers = 7, bark = new Color(0.46f, 0.32f, 0.22f) },
            "larix" => new ConSpec { density = 1.3f, foliage = 3, width = 0.34f, tiers = 11, droop = 0.1f, crownAt = 0.15f, needle = new Color(0.24f, 0.44f, 0.20f), tip = new Color(0.40f, 0.60f, 0.28f), bark = new Color(0.40f, 0.28f, 0.22f) },
            "metasequoia" => new ConSpec { foliage = 3, density = 1.9f, width = 0.32f, tiers = 20, flare = 0.9f, crownAt = 0.1f, needle = new Color(0.22f, 0.44f, 0.22f), tip = new Color(0.36f, 0.58f, 0.28f), bark = new Color(0.50f, 0.30f, 0.20f) },
            "pseudolarix" => new ConSpec { foliage = 3, density = 2.4f, profile = 4, width = 0.65f, tiers = 12, crownAt = 0.1f, slender = 22f, needle = new Color(0.26f, 0.46f, 0.22f), tip = new Color(0.42f, 0.60f, 0.30f) },
            "schizolepis" => new ConSpec { foliage = 3, width = 0.36f, tiers = 10, crownAt = 0.2f, needle = new Color(0.22f, 0.42f, 0.20f), tip = new Color(0.36f, 0.56f, 0.26f) },
            "taxodium" => new ConSpec { foliage = 0, density = 1.5f, profile = 4, blunt = true, flare = 1.4f, knees = 7, width = 0.56f, tiers = 13, whorl = 5, crownAt = 0.15f, needle = new Color(0.22f, 0.42f, 0.20f), tip = new Color(0.36f, 0.54f, 0.26f), bark = new Color(0.46f, 0.32f, 0.24f) },
            "glyptostrobus" => new ConSpec { foliage = 0, density = 1.4f, width = 0.36f, tiers = 13, whorl = 5, flare = 1.0f, knees = 4, crownAt = 0.18f, needle = new Color(0.22f, 0.42f, 0.20f), tip = new Color(0.36f, 0.54f, 0.26f), bark = new Color(0.46f, 0.32f, 0.24f) },
            "cupressus" => new ConSpec { density = 2.0f, profile = 1, foliage = 2, width = 0.11f, tiers = 14, whorl = 4, droop = -0.3f, crownAt = 0.03f, needle = new Color(0.10f, 0.26f, 0.16f) },
            "thuja" => new ConSpec { H = 0.7f, profile = 1, foliage = 2, density = 2.2f, width = 0.32f, tiers = 16, crownAt = 0.02f, needle = new Color(0.18f, 0.38f, 0.20f), tip = new Color(0.28f, 0.50f, 0.26f), bark = new Color(0.45f, 0.32f, 0.24f) },
            "juniperus" => new ConSpec { whorl = 4, H = 0.6f, profile = 1, foliage = 0, density = 3f, width = 0.45f, tiers = 14, crownAt = 0.0f, droop = -0.15f, blunt = true, needle = new Color(0.18f, 0.32f, 0.24f), bark = new Color(0.45f, 0.30f, 0.22f) },
            "cunninghamia" => new ConSpec { width = 0.52f, tiers = 13, density = 1.5f, droop = 0.2f, crownAt = 0.05f, regularWhorls = true, needle = new Color(0.18f, 0.40f, 0.22f), tip = new Color(0.30f, 0.52f, 0.30f), bark = new Color(0.46f, 0.30f, 0.22f) },
            "sciadopitys" => new ConSpec { H = 0.75f, width = 0.5f, foliage = 0, density = 1.7f, regularWhorls = true, whorl = 5, tiers = 15, crownAt = 0.03f, needle = new Color(0.17f, 0.42f, 0.18f), tip = new Color(0.30f, 0.55f, 0.22f), bark = new Color(0.48f, 0.30f, 0.22f) },
            "pinus_pinea" => new ConSpec { H = 0.62f, slender = 16f, profile = 2, foliage = 1, density = 1.5f, blunt = true, droop = 0.25f, crownAt = 0.6f, width = 1.15f, tiers = 4, whorl = 6, lean = 0.03f, bark = new Color(0.55f, 0.34f, 0.24f), needle = new Color(0.16f, 0.34f, 0.20f) },
            "cedrus" => new ConSpec { slender = 16f, profile = 4, width = 0.62f, tiers = 7, whorl = 5, blunt = true, crownAt = 0.18f, density = 1.3f, droop = -0.04f, needle = new Color(0.12f, 0.28f, 0.24f), tip = new Color(0.24f, 0.42f, 0.36f), bark = new Color(0.36f, 0.30f, 0.27f) },
            // Paleozoic-Mesozoic conifers: regular whorls of level branches with leafy sprays, as
            // Walchia/Utrechtia are restored, after the living Norfolk Island pine (inferred)
            "walchia" => new ConSpec { H = 0.8f, foliage = 2, regularWhorls = true, whorl = 5, width = 0.28f, tiers = 11, crownAt = 0.15f, needle = new Color(0.14f, 0.32f, 0.18f) },
            "lebachia" => new ConSpec { H = 0.75f, foliage = 2, regularWhorls = true, whorl = 5, width = 0.34f, tiers = 11, crownAt = 0.15f, needle = new Color(0.14f, 0.32f, 0.18f) },
            "otovicia" => new ConSpec { H = 0.75f, foliage = 2, regularWhorls = true, whorl = 4, width = 0.36f, tiers = 11, crownAt = 0.2f, needle = new Color(0.15f, 0.33f, 0.19f) },
            "ernestiodendron" => new ConSpec { H = 0.75f, foliage = 2, regularWhorls = true, whorl = 5, width = 0.42f, tiers = 10, crownAt = 0.2f, droop = 0.08f, needle = new Color(0.15f, 0.33f, 0.19f) },
            "swillingtonia" => new ConSpec { H = 0.6f, foliage = 2, regularWhorls = true, whorl = 4, width = 0.34f, tiers = 10, crownAt = 0.15f, needle = new Color(0.16f, 0.34f, 0.19f) },
            "ullmannia" => new ConSpec { H = 0.8f, regularWhorls = true, whorl = 5, width = 0.32f, tiers = 12, crownAt = 0.2f, needle = new Color(0.14f, 0.32f, 0.20f) },
            "voltzia" => new ConSpec { H = 0.85f, regularWhorls = true, whorl = 5, width = 0.36f, tiers = 12, crownAt = 0.2f, droop = 0.05f, needle = new Color(0.14f, 0.32f, 0.19f) },
            "voltziopsis" => new ConSpec { H = 0.8f, regularWhorls = true, whorl = 4, width = 0.36f, tiers = 11, crownAt = 0.2f, needle = new Color(0.15f, 0.33f, 0.19f) },
            "pseudovoltzia" => new ConSpec { H = 0.8f, profile = 1, regularWhorls = true, whorl = 4, width = 0.3f, tiers = 12, crownAt = 0.15f, needle = new Color(0.14f, 0.32f, 0.19f) },
            "quadrocladus" => new ConSpec { H = 0.8f, foliage = 2, profile = 4, width = 0.4f, tiers = 11, crownAt = 0.2f, needle = new Color(0.15f, 0.33f, 0.19f) },
            "majonica" => new ConSpec { H = 0.5f, slender = 16f, profile = 4, foliage = 2, width = 0.5f, tiers = 8, crownAt = 0.05f, needle = new Color(0.16f, 0.34f, 0.20f) },
            "frenelopsis" => new ConSpec { H = 0.5f, slender = 14f, profile = 4, foliage = 2, density = 0.9f, width = 0.5f, tiers = 8, crownAt = 0.08f, droop = -0.1f, needle = new Color(0.22f, 0.38f, 0.22f) },
            "pseudofrenelopsis" => new ConSpec { H = 0.45f, slender = 14f, profile = 4, foliage = 2, density = 0.9f, width = 0.55f, tiers = 7, crownAt = 0.08f, droop = -0.1f, needle = new Color(0.22f, 0.38f, 0.22f) },
            "brachyphyllum" => new ConSpec { H = 0.8f, foliage = 2, profile = 4, width = 0.4f, tiers = 11, crownAt = 0.2f, droop = -0.05f, needle = new Color(0.16f, 0.32f, 0.22f) },
            "pagiophyllum" => new ConSpec { H = 0.85f, foliage = 2, regularWhorls = true, whorl = 5, width = 0.36f, tiers = 12, crownAt = 0.2f, needle = new Color(0.14f, 0.32f, 0.19f) },
            "rissikia" => new ConSpec { H = 0.7f, foliage = 0, profile = 4, width = 0.42f, tiers = 10, crownAt = 0.15f, droop = 0.1f, needle = new Color(0.16f, 0.36f, 0.20f) },
            "hirmeriella" => new ConSpec { H = 0.85f, foliage = 2, profile = 1, width = 0.3f, tiers = 13, crownAt = 0.12f, needle = new Color(0.18f, 0.34f, 0.22f) },
            "pararaucaria" => new ConSpec { H = 0.85f, foliage = 2, regularWhorls = true, whorl = 5, width = 0.32f, tiers = 12, crownAt = 0.25f, needle = new Color(0.14f, 0.32f, 0.19f) },
            "elatides" => new ConSpec { H = 0.85f, foliage = 0, width = 0.32f, tiers = 13, crownAt = 0.12f, droop = 0.08f, needle = new Color(0.14f, 0.34f, 0.20f), bark = new Color(0.46f, 0.30f, 0.22f) },
            "podozamites" => new ConSpec { H = 0.75f, profile = 3, density = 0.8f, width = 0.45f, tiers = 9, crownAt = 0.3f, needle = new Color(0.18f, 0.38f, 0.20f) },
            "heidiphyllum" => new ConSpec { H = 0.7f, profile = 3, density = 0.8f, width = 0.42f, tiers = 9, crownAt = 0.25f, needle = new Color(0.18f, 0.38f, 0.20f) },
            "schilderia" => new ConSpec { H = 0.9f, slender = 24f, profile = 3, width = 0.36f, tiers = 10, crownAt = 0.45f, needle = new Color(0.16f, 0.34f, 0.20f) },
            // araucarians
            "araucarioxylon" => new ConSpec { H = 1.05f, slender = 26f, profile = 0, foliage = 2, density = 0.7f, regularWhorls = true, whorl = 4, width = 0.48f, tiers = 13, crownAt = 0.07f, droop = 0.22f, needle = new Color(0.12f, 0.30f, 0.18f), bark = new Color(0.42f, 0.32f, 0.26f) },
            "araucaria_mirabilis" => new ConSpec { H = 0.9f, foliage = 2, regularWhorls = true, whorl = 5, width = 0.36f, tiers = 12, crownAt = 0.25f, needle = new Color(0.12f, 0.30f, 0.18f) },
            "agathis_jurassica" => new ConSpec { H = 0.95f, slender = 22f, profile = 3, width = 0.45f, tiers = 8, crownAt = 0.5f, density = 1.2f, needle = new Color(0.14f, 0.32f, 0.20f), bark = new Color(0.52f, 0.46f, 0.40f) },
            "wollemia" => new ConSpec { H = 0.85f, profile = 1, foliage = 2, density = 1.25f, regularWhorls = true, whorl = 5, width = 0.38f, tiers = 13, crownAt = 0.04f, droop = 0.1f, needle = new Color(0.10f, 0.26f, 0.16f), bark = new Color(0.40f, 0.26f, 0.20f) },
            _ => null,
        };

        static void AddConiferTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, ConSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.bark, 0.06f);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized * (q.lean + 0.01f) * H;
            float topT = q.profile == 2 || q.profile == 3 ? 0.9f : 1f;
            LoftTrunk(b, rng, root - up * 0.02f * H, H * topT,
                      new[] { 0f, 0.02f, 0.06f, 0.2f, 0.45f, 0.7f, 0.88f, 1f },
                      new[] { rb, rb * 0.86f, rb * 0.76f, rb * 0.68f, rb * 0.55f, rb * 0.38f, rb * 0.2f, rb * 0.04f },
                      9, 6, 0.05f, 5, q.flare, 0.06f, lean, bark);
            for (int i = 0; i < q.knees; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = rb * Range(rng, 2.5f, 5f);
                var at = root + new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                AddLimb(b, at - up * rb * 0.3f, at + up * rb * Range(rng, 0.8f, 1.6f), rb * 0.3f, rb * 0.12f, bark * 1.05f);
            }
            var dark = L(q.needle); var light = L(q.tip);
            float R = q.width * H * tallK / wideK * 0.5f;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            int tiers = q.tiers;
            for (int i = 0; i < tiers; i++)
            {
                float k = (i + (q.regularWhorls ? 0.3f : Range(rng, 0f, 0.6f))) / tiers;   // 0 lowest .. 1 top
                float t = Mathf.Lerp(q.crownAt, topT * 0.96f, k);
                float prof = q.profile switch
                {
                    1 => k < 0.6f ? Mathf.Lerp(0.85f, 1f, k / 0.6f) : Mathf.Lerp(1f, 0.25f, (k - 0.6f) / 0.4f),
                    2 => Mathf.Lerp(0.35f, 1f, Mathf.Pow(k, 0.6f)) * (k > 0.85f ? Mathf.Lerp(1f, 0.7f, (k - 0.85f) / 0.15f) : 1f),
                    3 => Mathf.Sin(Mathf.Lerp(0.25f, 1f, k) * Mathf.PI) * 0.85f + 0.15f,
                    4 => Mathf.Lerp(1f, 0.25f, Mathf.Pow(k, 1.4f)),
                    _ => Mathf.Lerp(1f, 0.08f, Mathf.Pow(k, 0.95f)),
                };
                float r = R * prof * (q.regularWhorls ? Range(rng, 0.92f, 1.05f) : Range(rng, 0.8f, 1.15f));
                var c = TrunkAt(root, H * topT, lean, t / topT);
                float depth = H * Mathf.Lerp(0.05f, 0.035f, k) * (q.profile == 2 ? 1.3f : 1f);
                var col = Color.Lerp(dark, light, k * 0.45f) * Range(rng, 0.92f, 1.06f);
                int m = q.regularWhorls ? q.whorl : Mathf.Max(2, q.whorl + rng.Next(-1, 2));
                float tierRot = q.regularWhorls ? a0 + i * Mathf.PI / m : Range(rng, 0f, Mathf.PI * 2f);
                for (int j = 0; j < m; j++)
                {
                    float a = tierRot + j * Mathf.PI * 2f / m + (q.regularWhorls ? 0f : Range(rng, -0.3f, 0.3f));
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float rr = r * (q.regularWhorls ? 1f : Range(rng, 0.8f, 1.1f));
                    // the branch: out from the trunk, rising or hanging toward its tip
                    float rise = q.profile == 2 || q.profile == 3 ? 0.45f : 0.12f;
                    var end = c + d * rr + up * rr * (rise - q.droop);
                    var mid = c + d * rr * 0.5f + up * rr * (rise * 0.6f - q.droop * 0.25f);
                    float br = rb * Mathf.Lerp(0.2f, 0.07f, k) * (q.profile >= 2 ? 1.6f : 1f);
                    AddLimb(b, c, mid, br, br * 0.7f, bark * 0.95f);
                    AddLimb(b, mid, end, br * 0.7f, br * 0.3f, bark * 0.95f);
                    switch (q.foliage)
                    {
                        case 1: // pine: tufts of needles at the ends of the twigs
                            for (int f = 0, nf = Mathf.Max(1, Mathf.RoundToInt(3 * q.density)); f < nf; f++)
                            {
                                var at = Vector3.Lerp(mid, end, Range(rng, 0.3f, 1f)) + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.2f, 0.6f), Range(rng, -1f, 1f)) * rr * 0.18f;
                                NeedleTuft(b, rng, at, depth * Range(rng, 2.4f, 3.2f), Color.Lerp(col, light, Range(rng, 0.1f, 0.45f)));
                            }
                            break;
                        case 2: // scale-leaved: flat, drooping sprays along the branch
                            Fringe(b, rng, Vector3.Lerp(c, end, 0.15f), end + d * depth, depth * 1.4f * q.density, 4, col, 0.3f + q.droop);
                            Fringe(b, rng, Vector3.Lerp(c, end, 0.3f) + up * depth * 0.3f, end - d * rr * 0.1f + up * depth * 0.6f, depth * 1.1f * q.density, 3, col * 1.06f, 0.2f);
                            break;
                        default: // boughs (3: thinner and paler)
                        {
                            var bc = q.foliage == 3 ? Color.Lerp(col, light, 0.45f) : col;
                            Fringe(b, rng, Vector3.Lerp(c, end, 0.1f), end + d * depth * 0.4f, depth * (q.foliage == 3 ? 1.0f : 1.6f) * q.density, 4, bc, 0.45f + q.droop);
                            break;
                        }
                    }
                }
                // the tier's needle mass round the trunk, so the crown reads solid between branches
                if (q.foliage != 1 && q.foliage != 3)
                    AddBoughTier(b, rng, c - up * depth * 0.4f, r * 0.75f, depth, col * 0.95f);
                else if (q.foliage == 3 && rng.NextDouble() < 0.5)
                    AddBoughTier(b, rng, c - up * depth * 0.4f, r * 0.55f, depth * 0.6f, Color.Lerp(col, light, 0.5f));
            }
            var top = TrunkAt(root, H * topT, lean, 1f);
            if (q.profile == 2 || q.profile == 3 || q.blunt)
            {
                if (q.foliage == 1) for (int f = 0; f < 3; f++) NeedleTuft(b, rng, top + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * R * 0.25f, H * 0.06f, light);
                else AddBoughTier(b, rng, top - up * H * 0.03f, R * 0.35f, H * 0.04f, light);
            }
            else AddCone(b, rng, top - up * 0.03f * H, R * 0.1f + rb * 0.2f, 0.06f * H, light);
        }

        // A pine's tuft of needles: a starburst of needle spikes round a point, splayed up and out,
        // over a small dark core, ~24 triangles
        static void NeedleTuft(Builder b, System.Random rng, Vector3 at, float size, Color c)
        {
            // a bristling, flattened pad: needle bundles radiating out and up from a small dark core
            LeafSkirt(b, rng, at + Vector3.up * size * 0.1f, Vector3.up, size * 0.75f, size * 0.25f, 7, c * 0.85f);
            for (int i = 0; i < 8; i++)
            {
                float a = i * 2.39996f + Range(rng, 0f, 0.5f);
                float e = Mathf.Lerp(-0.15f, 0.9f, (i % 4) / 3f);
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e) * 0.7f, Mathf.Sin(a) * Mathf.Cos(e));
                float l = size * Range(rng, 0.7f, 1.05f);
                Spike(b, at, at + d * l, l * 0.28f, c * Range(rng, 0.85f, 1.15f));
            }
        }
    
        // ---- Palms and bananas ----
        // A ringed trunk (straight, curving, swollen or forked; bare, booted with old leaf bases or
        // wrapped in a skirt of dead leaves) under a crown of feather fronds, fans or paddles;
        // or no trunk at all (nipa: fronds rising straight from the mud).

        sealed class PalmSpec
        {
            public float H = 0.75f;
            public float slender = 45f;     // final height : trunk diameter
            public float curve;             // how far the trunk bows, × height
            public int kind;                // 0 feather, 1 fan, 2 banana paddles, 3 stemless feather
            public int fronds = 22;
            public float frondLen = 0.22f;  // × final height
            public float width = 0.13f;     // frond (or paddle) half-width : length
            public float rise = 0.35f;      // radians above level for a middle-aged frond
            public float droop = 0.45f;     // × length
            public float skirt;             // dead leaves hanging down the trunk, × height
            public bool boots;              // old leaf bases stud the trunk
            public int forks;               // the trunk forks this many times (doum palm)
            public float swell = 0.4f;      // the swollen foot
            public int suckers;             // offshoots round the foot
            public Color trunk = new(0.46f, 0.40f, 0.32f);
            public Color leafC = new(0.24f, 0.46f, 0.18f);
        }

        static PalmSpec PalmSpecFor(string id) => id switch
        {
            "cocos" => new PalmSpec { H = 0.85f, slender = 45f, curve = 0.14f, fronds = 28, frondLen = 0.38f, droop = 0.12f, rise = 0.55f, width = 0.13f, swell = 0.6f, trunk = new Color(0.50f, 0.44f, 0.36f), leafC = new Color(0.34f, 0.52f, 0.22f) },
            "phoenix" => new PalmSpec { H = 0.8f, slender = 38f, curve = 0.03f, fronds = 26, frondLen = 0.3f, rise = 0.8f, droop = 0.1f, width = 0.18f, boots = true, swell = 0.2f, suckers = 2, trunk = new Color(0.50f, 0.40f, 0.30f), leafC = new Color(0.30f, 0.44f, 0.30f) },
            "sabal" => new PalmSpec { H = 0.7f, slender = 36f, kind = 1, fronds = 16, frondLen = 0.27f, rise = 0.4f, boots = true, swell = 0.15f, trunk = new Color(0.48f, 0.42f, 0.34f), leafC = new Color(0.26f, 0.44f, 0.22f) },
            "washingtonia" => new PalmSpec { H = 0.8f, slender = 18f, kind = 1, fronds = 15, frondLen = 0.25f, rise = 0.35f, skirt = 0.45f, swell = 0.3f, trunk = new Color(0.50f, 0.44f, 0.36f), leafC = new Color(0.30f, 0.46f, 0.24f) },
            "mauritia" => new PalmSpec { H = 0.9f, slender = 55f, kind = 1, fronds = 15, frondLen = 0.3f, rise = 0.45f, swell = 0.1f, trunk = new Color(0.52f, 0.48f, 0.40f), leafC = new Color(0.22f, 0.44f, 0.18f) },
            "hyphaene" => new PalmSpec { H = 0.7f, slender = 30f, kind = 1, forks = 2, fronds = 20, frondLen = 0.24f, rise = 0.4f, swell = 0.2f, trunk = new Color(0.46f, 0.40f, 0.33f), leafC = new Color(0.32f, 0.46f, 0.26f) },
            "nypa" => new PalmSpec { H = 0.5f, kind = 3, fronds = 9, frondLen = 1.0f, droop = 0.15f, width = 0.14f, leafC = new Color(0.24f, 0.46f, 0.20f) },
            "musa" => new PalmSpec { H = 0.5f, slender = 14f, kind = 2, fronds = 9, frondLen = 0.55f, width = 0.22f, rise = 0.6f, droop = 0.5f, swell = 0.25f, suckers = 1, trunk = new Color(0.40f, 0.48f, 0.26f), leafC = new Color(0.30f, 0.52f, 0.20f) },
            _ => null,
        };

        static void AddPalmTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, PalmSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.88f, 1.12f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float r = H * tallK / q.slender / wideK * 0.5f;
            var trunkC = Shade(rng, q.trunk, 0.06f);
            var leaf = L(q.leafC);
            float len = q.frondLen * H * tallK / wideK;
            float yaw = Range(rng, 0f, Mathf.PI * 2f);
            var bowDir = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
            var crowns = new System.Collections.Generic.List<Vector3>();
            if (q.kind == 3) crowns.Add(root);
            else
            {
                // the trunk: rings of leaf scars, bowing toward the light
                float h1 = q.forks > 0 ? Range(rng, 0.35f, 0.5f) : 1f;
                var pts = new System.Collections.Generic.List<Vector3>(); var radii = new System.Collections.Generic.List<float>();
                int rings = 14;
                for (int i = 0; i <= rings; i++)
                {
                    float t = i / (float)rings * h1;
                    pts.Add(root + up * H * t + bowDir * q.curve * H * Mathf.Sin(t * Mathf.PI * 0.5f) * t - (i == 0 ? up * 0.01f * H : Vector3.zero));
                    radii.Add(r * (1f + q.swell * Mathf.Pow(1f - t, 6f)) * Mathf.Lerp(1f, 0.85f, t) * (q.boots ? 1.12f : 1f));
                }
                Tube(b, pts, radii, trunkC, q.boots ? 7 : 9, ring => ring % 2 == 0 ? 1.08f : 0.86f, null, halfTwist: q.boots, mottle: 0.15f);
                var top = pts[pts.Count - 1];
                if (q.forks > 0)
                    // doum palm: the trunk forks in two, each arm forking again
                    PalmFork(b, rng, top, (up + bowDir * 0.1f).normalized, H * (1f - h1) * 0.55f, r * 0.85f, q.forks, trunkC, crowns);
                else crowns.Add(top);
                for (int i = 0; i < q.suckers; i++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var at = root + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r * 2.5f;
                    for (int f = 0; f < 6; f++)
                    {
                        float fa = Range(rng, 0f, Mathf.PI * 2f);
                        var fd = new Vector3(Mathf.Cos(fa), 0f, Mathf.Sin(fa));
                        AddFrond(b, at, fd, len * 0.35f, len * 0.25f, len * 0.08f, len * 0.35f * q.width, Shade(rng, leaf, 0.08f), FrondCut.Pinnate, 5);
                    }
                }
            }
            foreach (var crown in crowns)
            {
                float scale = crowns.Count > 1 ? 0.7f : 1f;
                int n = Mathf.Max(5, Mathf.RoundToInt(q.fronds * (crowns.Count > 1 ? 0.6f : 1f)));
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                for (int i = 0; i < n; i++)
                {
                    float t = i / (float)(n - 1);                    // 0 oldest (lowest) .. 1 youngest
                    float a = a0 + i * 2.39996f;
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float l = len * scale * Mathf.Lerp(1f, 0.75f, t * t) * Range(rng, 0.88f, 1.1f);
                    float rise = q.kind == 3 ? Mathf.Lerp(1.15f, 1.45f, t) : Mathf.Lerp(q.kind == 1 ? -0.2f : 0.15f, q.rise + 0.55f, t) + Range(rng, -0.1f, 0.1f);
                    var foot = crown + up * r * Mathf.Lerp(-0.6f, 0.8f, t) + d * r * 0.4f;
                    var col = Color.Lerp(leaf * 0.88f, leaf * 1.1f, t) * Range(rng, 0.93f, 1.07f);
                    switch (q.kind)
                    {
                        case 1: // fan: a stiff stalk and a pleated fan
                        {
                            var dir = (d * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                            FanLeaf(b, foot, dir, l * 0.45f, l * 0.55f, 1.25f, 9, l * 0.12f, col);
                            break;
                        }
                        case 2: // banana: a broad paddle, torn into strips
                            StrapLeaf(b, foot, d, l, l * q.width, rise, q.droop * Mathf.Lerp(1f, 0.4f, t), col, torn: true);
                            break;
                        case 3: // nipa: stiff feather fronds rising almost straight from the mud
                        {
                            var dir = (d * Mathf.Cos(rise) + up * Mathf.Sin(rise)).normalized;
                            FeatherFrond(b, foot, dir, l, l * 0.16f, 14, col, q.droop);
                            break;
                        }
                        default: // feather fronds arching out, leaflets drooping
                            AddFrond(b, foot, d, l, l * (0.12f + Mathf.Sin(rise) * 0.7f), l * q.droop * Mathf.Lerp(1.2f, 0.3f, t), l * q.width, col, FrondCut.Pinnate, 16);
                            break;
                    }
                }
                // dead leaves hanging down against the trunk (petticoat), or the brown old ones under the crown
                int dead = q.skirt > 0f ? 7 : q.kind == 3 ? 0 : q.kind == 0 ? 1 : 3;
                for (int i = 0; i < dead; i++)
                {
                    float a = a0 + (i + 0.5f) * Mathf.PI * 2f / Mathf.Max(1, dead);
                    var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float l = q.skirt > 0f ? q.skirt * H : len * 0.5f;
                    var dc = Shade(rng, new Color(0.55f, 0.45f, 0.30f), 0.1f);
                    if (q.kind == 1) FanLeaf(b, crown - up * r * 0.8f + d * r * 1.1f, (d * 0.25f - up).normalized, l * 0.3f, l * 0.6f, 0.9f, 7, l * 0.05f, dc);
                    else AddFrond(b, crown - up * r * 0.6f + d * r, (d * 0.35f - up).normalized, l, 0f, l * 0.1f, l * q.width * 0.6f, dc, FrondCut.Pinnate, 6);
                }
            }
        }

        static void PalmFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color c, System.Collections.Generic.List<Vector3> crowns)
        {
            var (u, _) = Across(dir);
            for (int k = -1; k <= 1; k += 2)
            {
                var d = (dir + u * k * Range(rng, 0.45f, 0.7f)).normalized;
                var mid = from + d * len * 0.5f;
                var to = mid + (d + Vector3.up * 0.8f).normalized * len * 0.5f;
                Tube(b, Curve(from, mid, to, 3), new[] { r, r * 0.95f, r * 0.9f, r * 0.85f }, c, 7, ring => ring % 2 == 0 ? 1.06f : 0.9f);
                if (depth > 1) PalmFork(b, rng, to, (to - mid).normalized, len * 0.75f, r * 0.85f, depth - 1, c, crowns);
                else crowns.Add(to);
            }
        }

        // ---- Ginkgos and their relatives ----
        // A trunk with a leader and long ascending branches studded with short spur shoots, each
        // spur bearing a cluster of leaves: Ginkgo's notched fans, Baiera's and Sphenobaiera's
        // fans split into narrow lobes, Czekanowskia's bundles of thread-like leaves, Phoenicopsis's
        // tufts of straps. Young trees are conical, old ones broad and irregular.

        sealed class GinkgoSpec
        {
            public float H = 0.8f;
            public float slender = 28f;
            public float crownAt = 0.22f;
            public float width = 0.5f;       // final crown width : final height
            public int limbs = 9;
            public float rise = 0.75f;       // limb angle from upright (radians)
            public int leafKind;             // 0 fan, 1 split fan, 2 thread bundle, 3 strap tuft
            public float leaf = 0.035f;      // leaf length × height
            public int perSpur = 4;
            public int spurs = 4;            // spur clusters per limb
            public Color bark = new(0.40f, 0.34f, 0.28f);
            public Color leafC = new(0.36f, 0.52f, 0.20f);
        }

        static GinkgoSpec GinkgoSpecFor(string id) => id switch
        {
            "ginkgo_biloba" => new GinkgoSpec { limbs = 11, spurs = 8, perSpur = 8, leaf = 0.1f, crownAt = 0.12f, width = 0.55f, rise = 0.6f },
            "ginkgo_huttonii" => new GinkgoSpec { limbs = 9, spurs = 5, perSpur = 5, leaf = 0.07f, leafKind = 1, width = 0.52f },
            "ginkgo_yimaensis" => new GinkgoSpec { limbs = 9, spurs = 5, perSpur = 5, leaf = 0.065f, leafKind = 1, width = 0.48f },
            "ginkgoites" => new GinkgoSpec { limbs = 9, spurs = 5, perSpur = 5, leaf = 0.065f, width = 0.55f },
            "baiera" => new GinkgoSpec { H = 0.7f, limbs = 9, spurs = 5, perSpur = 5, leaf = 0.07f, leafKind = 1, width = 0.55f },
            "sphenobaiera" => new GinkgoSpec { H = 0.75f, limbs = 9, spurs = 5, perSpur = 5, leaf = 0.075f, leafKind = 1, width = 0.5f },
            "trichopitys" => new GinkgoSpec { H = 0.6f, slender = 22f, limbs = 9, spurs = 5, perSpur = 5, leaf = 0.07f, leafKind = 2, width = 0.5f, crownAt = 0.15f },
            "czekanowskia" => new GinkgoSpec { H = 0.7f, limbs = 9, spurs = 5, leaf = 0.09f, leafKind = 2, width = 0.48f, perSpur = 5, leafC = new Color(0.30f, 0.48f, 0.20f) },
            "phoenicopsis" => new GinkgoSpec { H = 0.75f, limbs = 9, spurs = 5, leaf = 0.085f, leafKind = 3, width = 0.48f, perSpur = 5, leafC = new Color(0.28f, 0.46f, 0.20f) },
            _ => null,
        };

        static void AddGinkgoTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, GinkgoSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.bark, 0.06f);
            var leaf = L(q.leafC);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.015f * H;
            LoftTrunk(b, rng, root - up * 0.01f * H, H * 0.95f, new[] { 0f, 0.03f, 0.1f, 0.4f, 0.7f, 1f },
                      new[] { rb * 1.25f, rb * 1.08f, rb, rb * 0.78f, rb * 0.5f, rb * 0.12f }, 8, 5, 0.04f, 4, 0.3f, 0.06f, lean, bark);
            float R = q.width * H * tallK / wideK * 0.5f;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < q.limbs; i++)
            {
                float u = (i + Range(rng, 0f, 0.7f)) / q.limbs;                 // 0 lowest .. 1 top
                float t = Mathf.Lerp(q.crownAt, 0.9f, u);
                float a = a0 + i * 2.39996f;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = TrunkAt(root, H * 0.95f, lean, t / 0.95f);
                // an irregular, broad-ovoid crown: the middle limbs longest
                float reach = R * (0.45f + 0.6f * Mathf.Sin(Mathf.Lerp(0.2f, 1f, u) * Mathf.PI)) * Range(rng, 0.8f, 1.1f);
                float tilt = q.rise * Mathf.Lerp(1.1f, 0.7f, u);
                var dir = up * Mathf.Cos(tilt) + o * Mathf.Sin(tilt);
                float len = reach / Mathf.Max(0.35f, Mathf.Sin(tilt));
                var end = from + dir * len;
                AddLimb(b, from, end, rb * Mathf.Lerp(0.32f, 0.15f, u), rb * 0.06f, bark * 1.03f);
                for (int k = 0; k < q.spurs; k++)
                {
                    float tk = Mathf.Lerp(0.3f, 1f, (k + 0.5f) / q.spurs);
                    var at = Vector3.Lerp(from, end, tk) + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.3f, 0.5f), Range(rng, -1f, 1f)) * len * 0.08f;
                    GinkgoSpur(b, rng, at, q.leafKind, q.leaf * H * Range(rng, 0.85f, 1.15f), q.perSpur, Shade(rng, leaf, 0.08f));
                }
            }
            GinkgoSpur(b, rng, TrunkAt(root, H * 0.95f, lean, 1f), q.leafKind, q.leaf * H, q.perSpur + 2, leaf * 1.05f);
        }

        // One spur shoot's cluster of leaves, spreading round `at` and tilted to the sky
        static void GinkgoSpur(Builder b, System.Random rng, Vector3 at, int kind, float l, int n, Color c)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var col = c * Range(rng, 0.9f, 1.1f);
                switch (kind)
                {
                    case 0: // a fan on its stalk: a wedge of four facets notched in the middle, held at its own tilt
                    {
                        float tilt = Range(rng, -0.35f, 1.0f);
                        var dd = (d * Mathf.Cos(tilt) + Vector3.up * Mathf.Sin(tilt)).normalized;
                        var side = Vector3.Cross(Vector3.up, d).normalized;
                        var foot = at + dd * l * 0.3f;
                        var fn = Vector3.Cross(side, dd).normalized; if (fn.y < 0f) fn = -fn;
                        Vector3 F(float ang, float r) => foot + (dd * Mathf.Cos(ang) + side * Mathf.Sin(ang)) * l * r;
                        var p0 = F(-0.95f, 0.7f); var p1 = F(-0.35f, 0.78f); var p2 = F(0f, 0.55f); var p3 = F(0.35f, 0.78f); var p4 = F(0.95f, 0.7f);
                        var cc = col; cc.a = 0f; var ce = col * 1.08f; ce.a = 0f;
                        var below = foot - fn * l;
                        b.AddSmoothTri(foot, p0, p1, fn, fn, fn, cc, ce, ce, below);
                        b.AddSmoothTri(foot, p1, p2, fn, fn, fn, cc, ce, cc, below);
                        b.AddSmoothTri(foot, p2, p3, fn, fn, fn, cc, cc, ce, below);
                        b.AddSmoothTri(foot, p3, p4, fn, fn, fn, cc, ce, ce, below);
                        break;
                    }
                    case 1: // a fan split into narrow lobes
                        for (int k = -2; k <= 2; k++)
                        {
                            var ld = (d + new Vector3(-d.z, 0f, d.x) * k * 0.28f + Vector3.up * 0.4f).normalized;
                            Spike(b, at, at + ld * l, l * 0.16f, col * (1f + 0.04f * k));
                        }
                        break;
                    case 2: // a bundle of thread-like leaves
                        for (int k = 0; k < 4; k++)
                        {
                            var ld = (d + new Vector3(Range(rng, -0.4f, 0.4f), Range(rng, 0.2f, 0.8f), Range(rng, -0.4f, 0.4f))).normalized;
                            Spike(b, at, at + ld * l * 1.2f, l * 0.07f, col);
                        }
                        break;
                    default: // a tuft of straps
                        LightStrap(b, at, d, l * 1.2f, l * 0.1f, Range(rng, 0.4f, 0.9f), 0.35f, col);
                        break;
                }
            }
        }
    
        // ---- Broadleaf trees ----
        // A bole (one or several stems) forking into limbs that reach for the edge of the species'
        // crown envelope (round, ovoid, conical, vase, umbrella, column or open), each limb branching
        // again, and the branch ends set with clusters of real two-sided leaves lying on the
        // envelope, so the crown reads as a mass of foliage with the limbs showing through its gaps
        // and from below. Flowers and fruit come from the species' data (AddFruitAndBlossom,
        // PaintCrown), so a jacaranda's crown turns purple without its own code here.

        sealed class LeafSpec
        {
            public float H = 0.62f;          // height × s (before the stretch)
            public float slender = 22f;      // final height : basal diameter
            public float fork = 0.38f;       // where the bole forks into limbs, × height
            public float crownBase = 0.3f;   // the lowest foliage, × height
            public float width = 0.7f;       // final crown width : final height
            public int shape;                // 0 ellipsoid, 1 cone, 2 vase, 3 umbrella, 4 column, 5 open (clumped)
            public int limbs = 5;
            public float leaf = 0.035f;      // leaf length × height
            public int clumps = 12;
            public float core = 1f;          // inner masses that fill the crown (0 for see-through crowns)          // leaf clusters over the crown
            public int perClump = 9;
            public float blob = 0.37f;      // foliage mass radius × crown half-width
            public float squash = 0.8f;
            public float droop;              // the leaf clusters hang below their twigs (weeping)
            public int stems = 1;
            public float lean;
            public bool leader;              // the trunk runs on to the top (excurrent: tulip tree, sweetgum)
            public float buttress;           // buttress flare
            public int stilts;               // arching prop roots from the lower trunk (red mangrove)
            public int pencils;              // pencil-like breathing roots poking up round the foot (grey mangrove)
            public bool bottle;              // a vast swollen bottle trunk (baobab)
            public bool bloom;               // in flower before the leaves: the masses are the blossom colour (redbud, magnolia)
            public int trunkFruit;           // fruit (and flowers) borne on the trunk and main limbs (cacao pods, cannonballs)
            public bool cards = true;        // a branched crown of leaf-cluster cards (AddCardCrownTree); false: merged masses (AddBroadleafTree)
            public Color bark = new(0.36f, 0.27f, 0.19f);
            public Color leafC = new(0.30f, 0.50f, 0.20f);
        }

        static LeafSpec LeafSpecFor(string id) => id switch
        {
            "albizia" => new LeafSpec { H = 0.5f, slender = 14f, fork = 0.3f, crownBase = 0.55f, width = 1.5f, shape = 3, squash = 0.45f, core = 0.8f, clumps = 18, blob = 0.3f, bark = new Color(0.45f, 0.43f, 0.40f), leafC = new Color(0.38f, 0.51f, 0.23f) },
            "acacia" => new LeafSpec { cards = false, H = 0.55f, slender = 16f, fork = 0.3f, crownBase = 0.66f, width = 1.75f, shape = 3, squash = 0.3f, core = 0.7f, blob = 0.2f, clumps = 20, limbs = 6, bark = new Color(0.34f, 0.28f, 0.22f), leafC = new Color(0.36f, 0.48f, 0.22f) },
            "baobab" => new LeafSpec { cards = false, clumps = 16, H = 0.62f, slender = 2.6f, fork = 0.5f, crownBase = 0.5f, width = 1.3f, shape = 3, squash = 0.55f, core = 0f, blob = 0.17f, limbs = 8, bottle = true, bark = new Color(0.52f, 0.47f, 0.42f), leafC = new Color(0.34f, 0.50f, 0.22f) },
            "rhizophora" => new LeafSpec { cards = false, H = 0.55f, slender = 10f, fork = 0.5f, crownBase = 0.58f, width = 1.0f, stilts = 11, clumps = 12, blob = 0.34f, squash = 0.6f, bark = new Color(0.40f, 0.33f, 0.26f), leafC = new Color(0.20f, 0.40f, 0.16f) },
            "avicennia" => new LeafSpec { cards = false, H = 0.5f, slender = 12f, fork = 0.22f, crownBase = 0.2f, width = 1.15f, stems = 3, clumps = 18, blob = 0.34f, pencils = 18, bark = new Color(0.50f, 0.48f, 0.42f), leafC = new Color(0.42f, 0.54f, 0.36f) },
            // redbud in bloom: a low, broad, open vase of dark twigs smothered in small magenta flowers
            "cercis" => new LeafSpec { H = 0.42f, stems = 2, fork = 0.22f, crownBase = 0.25f, width = 1.14f, shape = 2, bloom = true, clumps = 22, blob = 0.2f, squash = 0.7f, core = 0f, perClump = 0, bark = new Color(0.28f, 0.22f, 0.19f) },
            // magnolia in bloom: a broad, open, often multi-stemmed tree, bare grey branches carrying big
            // white-and-pink goblets: loose clusters, the limbs showing between them
            "magnolia" => new LeafSpec { H = 0.55f, stems = 2, fork = 0.25f, crownBase = 0.25f, width = 0.74f, bloom = true, clumps = 24, blob = 0.15f, squash = 0.9f, core = 0f, perClump = 0, bark = new Color(0.50f, 0.48f, 0.45f) },
            "quercus" => new LeafSpec { cards = true, shape = 3, slender = 11f, fork = 0.34f, crownBase = 0.32f, width = 1.3f, limbs = 7, clumps = 17, blob = 0.33f, squash = 0.75f, bark = new Color(0.34f, 0.29f, 0.23f), leafC = new Color(0.36f, 0.55f, 0.22f) },
            "acer" => new LeafSpec { slender = 16f, fork = 0.3f, crownBase = 0.2f, width = 1.0f, limbs = 6, clumps = 16, blob = 0.36f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.44f, 0.68f, 0.28f) },
            "acer_saccharum" => new LeafSpec { cards = true, slender = 20f, fork = 0.25f, crownBase = 0.13f, width = 0.85f, clumps = 18, blob = 0.32f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "acer_rubrum" => new LeafSpec { slender = 18f, fork = 0.3f, crownBase = 0.2f, width = 0.77f, clumps = 16, blob = 0.36f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "acer_palmatum" => new LeafSpec { H = 0.45f, fork = 0.15f, crownBase = 0.05f, width = 1.64f, stems = 3, clumps = 24, blob = 0.26f, squash = 0.7f, droop = 0.2f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "prunus_serrulata" => new LeafSpec { H = 0.45f, slender = 14f, fork = 0.25f, crownBase = 0.25f, width = 1.4f, shape = 2, clumps = 16, blob = 0.33f, bark = new Color(0.6f, 0.3f, 0.2f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "prunus_persica" => new LeafSpec { H = 0.4f, fork = 0.2f, crownBase = 0.2f, width = 1.24f, shape = 2, clumps = 16, blob = 0.32f, bark = new Color(0.28f, 0.22f, 0.17f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "malus" => new LeafSpec { H = 0.42f, slender = 12f, fork = 0.25f, crownBase = 0.2f, width = 1.28f, clumps = 18, blob = 0.32f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "paulownia" => new LeafSpec { slender = 18f, fork = 0.3f, crownBase = 0.25f, width = 1.15f, clumps = 18, blob = 0.32f, squash = 0.75f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.38f, 0.56f, 0.22f) },
            "koelreuteria" => new LeafSpec { H = 0.5f, slender = 15f, fork = 0.28f, crownBase = 0.25f, width = 1.05f, clumps = 15, blob = 0.35f, bark = new Color(0.36f, 0.27f, 0.19f), leafC = new Color(0.30f, 0.48f, 0.20f) },
            "diospyros_kaki" => new LeafSpec { H = 0.5f, slender = 14f, fork = 0.28f, crownBase = 0.2f, width = 0.95f, clumps = 15, blob = 0.35f, bark = new Color(0.28f, 0.22f, 0.17f), leafC = new Color(0.18f, 0.36f, 0.14f) },
            "populus_deltoides" => new LeafSpec { H = 0.8f, slender = 16f, fork = 0.3f, crownBase = 0.3f, width = 1.1f, shape = 2, clumps = 20, blob = 0.3f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.41f, 0.55f, 0.26f) },
            "dryophyllum" => new LeafSpec { slender = 16f, fork = 0.32f, crownBase = 0.25f, width = 0.9f, bark = new Color(0.36f, 0.27f, 0.19f), leafC = new Color(0.44f, 0.63f, 0.34f) },
            "juglans" => new LeafSpec { slender = 14f, fork = 0.3f, crownBase = 0.3f, width = 1.1f, limbs = 6, clumps = 15, blob = 0.33f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.44f, 0.60f, 0.27f) },
            "zelkova" => new LeafSpec { slender = 12f, fork = 0.22f, crownBase = 0.3f, width = 1.45f, shape = 2, clumps = 22, blob = 0.28f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.37f, 0.53f, 0.30f) },
            "fagus" => new LeafSpec { cards = true, slender = 18f, fork = 0.24f, crownBase = 0.1f, width = 1.05f, clumps = 19, blob = 0.36f, droop = 0.1f, bark = new Color(0.55f, 0.53f, 0.5f), leafC = new Color(0.43f, 0.62f, 0.29f) },
            "fagus_purpurea" => new LeafSpec { slender = 18f, fork = 0.22f, crownBase = 0.02f, width = 1.09f, clumps = 22, blob = 0.36f, droop = 0.1f, bark = new Color(0.55f, 0.53f, 0.5f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "cinnamomum" => new LeafSpec { slender = 12f, fork = 0.25f, crownBase = 0.18f, width = 1.3f, limbs = 7, clumps = 15, blob = 0.35f, squash = 0.75f, bark = new Color(0.36f, 0.27f, 0.19f), leafC = new Color(0.54f, 0.71f, 0.33f) },
            "tilia" => new LeafSpec { cards = true, slender = 18f, fork = 0.3f, crownBase = 0.2f, width = 0.66f, clumps = 17, blob = 0.36f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.35f, 0.55f, 0.24f) },
            "castanopsis" => new LeafSpec { slender = 12f, fork = 0.25f, crownBase = 0.2f, width = 1.2f, limbs = 7, clumps = 17, blob = 0.36f, squash = 0.75f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.48f, 0.67f, 0.35f) },
            "mangifera" => new LeafSpec { slender = 16f, fork = 0.25f, crownBase = 0.15f, width = 1.0f, clumps = 20, blob = 0.32f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.37f, 0.54f, 0.26f) },
            "tamarindus" => new LeafSpec { slender = 14f, fork = 0.3f, crownBase = 0.25f, width = 0.89f, clumps = 20, blob = 0.3f, bark = new Color(0.28f, 0.22f, 0.17f), leafC = new Color(0.35f, 0.48f, 0.25f) },
            "laurus" => new LeafSpec { H = 0.55f, slender = 16f, fork = 0.18f, crownBase = 0.1f, width = 0.72f, stems = 2, clumps = 18, blob = 0.34f, squash = 0.85f, bark = new Color(0.28f, 0.22f, 0.17f), leafC = new Color(0.35f, 0.55f, 0.30f) },
            "lagerstroemia" => new LeafSpec { H = 0.45f, fork = 0.3f, crownBase = 0.3f, width = 0.92f, shape = 2, stems = 3, clumps = 18, blob = 0.3f, bark = new Color(0.62f, 0.52f, 0.42f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "cotinus" => new LeafSpec { H = 0.35f, fork = 0.08f, crownBase = 0.03f, width = 1.08f, stems = 4, clumps = 18, blob = 0.32f, perClump = 4, bark = new Color(0.28f, 0.22f, 0.17f), leafC = new Color(0.38f, 0.5f, 0.4f) },
            "laburnum" => new LeafSpec { H = 0.45f, fork = 0.3f, crownBase = 0.28f, width = 0.88f, clumps = 18, blob = 0.28f, droop = 0.4f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.38f, 0.56f, 0.22f) },
            "crataegus" => new LeafSpec { H = 0.4f, slender = 10f, fork = 0.18f, crownBase = 0.15f, width = 1.07f, stems = 2, clumps = 16, blob = 0.32f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "syringa" => new LeafSpec { H = 0.38f, fork = 0.12f, crownBase = 0.12f, width = 0.89f, stems = 4, clumps = 18, blob = 0.3f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "mauldinia" => new LeafSpec { H = 0.5f, fork = 0.2f, crownBase = 0.15f, width = 0.75f, stems = 2, bark = new Color(0.36f, 0.27f, 0.19f), leafC = new Color(0.36f, 0.54f, 0.26f) },
            "elaeocarpus" => new LeafSpec { H = 0.7f, slender = 22f, fork = 0.4f, crownBase = 0.42f, width = 0.75f, shape = 4, buttress = 0.4f, bark = new Color(0.56f, 0.54f, 0.49f), /* (mi-g4) photo: tall pale buttressed bole, crown from ~0.45H */ leafC = new Color(0.33f, 0.55f, 0.31f) },
            "theobroma" => new LeafSpec { trunkFruit = 14, H = 0.45f, slender = 14f, fork = 0.25f, crownBase = 0.25f, width = 1f, clumps = 18, blob = 0.3f, bark = new Color(0.62f, 0.52f, 0.42f), leafC = new Color(0.36f, 0.54f, 0.27f) },
            "arbutus" => new LeafSpec { H = 0.45f, slender = 10f, fork = 0.2f, crownBase = 0.15f, width = 1.05f, stems = 2, clumps = 16, blob = 0.34f, bark = new Color(0.6f, 0.3f, 0.2f), leafC = new Color(0.36f, 0.55f, 0.24f) },
            "handroanthus" => new LeafSpec { H = 0.75f, slender = 18f, fork = 0.3f, crownBase = 0.25f, width = 1.05f, shape = 0, clumps = 16, blob = 0.35f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "handroanthus_chrysotrichus" => new LeafSpec { H = 0.5f, slender = 14f, fork = 0.33f, crownBase = 0.33f, width = 1.15f, shape = 5, core = 0.4f, clumps = 18, blob = 0.26f, limbs = 6, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "spathodea" => new LeafSpec { H = 0.65f, slender = 18f, fork = 0.33f, crownBase = 0.3f, width = 0.79f, clumps = 16, blob = 0.36f, buttress = 0.3f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.23f, 0.39f, 0.16f) },
            "hymenaea" => new LeafSpec { H = 0.8f, slender = 20f, fork = 0.4f, crownBase = 0.4f, width = 1.15f, clumps = 20, blob = 0.3f, buttress = 0.5f, bark = new Color(0.62f, 0.6f, 0.55f), leafC = new Color(0.37f, 0.54f, 0.27f) },
            "archaeanthus" => new LeafSpec { H = 0.55f, fork = 0.3f, crownBase = 0.25f, width = 0.66f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.26f, 0.41f, 0.20f) },
            "aesculus" => new LeafSpec { slender = 14f, fork = 0.28f, crownBase = 0.18f, width = 0.87f, clumps = 16, blob = 0.36f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.41f, 0.61f, 0.29f) },
            "nothofagus" => new LeafSpec { slender = 20f, fork = 0.25f, crownBase = 0.14f, width = 0.8f, clumps = 22, squash = 0.5f, blob = 0.3f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.37f, 0.56f, 0.28f) },
            "cornus_florida" => new LeafSpec { H = 0.35f, fork = 0.2f, crownBase = 0.36f, width = 1.23f, shape = 3, squash = 0.45f, clumps = 18, bark = new Color(0.28f, 0.22f, 0.17f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "nordenskioldia" => new LeafSpec { H = 0.6f, fork = 0.3f, crownBase = 0.25f, width = 0.74f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.50f, 0.73f, 0.24f) },
            "platanus" => new LeafSpec { slender = 11f, fork = 0.3f, crownBase = 0.28f, width = 1.0f, limbs = 6, clumps = 15, blob = 0.35f, bark = new Color(0.7f, 0.66f, 0.55f), leafC = new Color(0.43f, 0.55f, 0.33f) },
            "credneria" => new LeafSpec { H = 0.55f, slender = 16f, fork = 0.3f, crownBase = 0.3f, width = 0.91f, bark = new Color(0.7f, 0.66f, 0.55f), leafC = new Color(0.40f, 0.59f, 0.30f) },
            "macginitiea" => new LeafSpec { H = 0.6f, slender = 18f, fork = 0.32f, crownBase = 0.3f, width = 0.79f, bark = new Color(0.7f, 0.66f, 0.55f), leafC = new Color(0.43f, 0.63f, 0.30f) },
            "eucalyptus" => new LeafSpec { H = 0.85f, slender = 22f, fork = 0.4f, crownBase = 0.33f, width = 0.65f, shape = 5, clumps = 17, blob = 0.25f, core = 0.3f, limbs = 6, lean = 0.03f, bark = new Color(0.8f, 0.76f, 0.68f), leafC = new Color(0.55f, 0.63f, 0.48f) },
            "erythrina" => new LeafSpec { H = 0.45f, slender = 12f, fork = 0.22f, crownBase = 0.32f, width = 1.1f, shape = 5, core = 0.4f, clumps = 17, blob = 0.28f, lean = 0.04f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.31f, 0.46f, 0.20f) },
            "cassia_fistula" => new LeafSpec { H = 0.55f, fork = 0.32f, crownBase = 0.3f, width = 1.06f, clumps = 20, blob = 0.26f, droop = 0.4f, core = 0.6f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "couroupita" => new LeafSpec { trunkFruit = 13, H = 0.75f, slender = 22f, fork = 0.5f, crownBase = 0.45f, width = 0.61f, shape = 4, clumps = 18, blob = 0.3f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.41f, 0.58f, 0.31f) },
            "sassafras" => new LeafSpec { H = 0.6f, slender = 26f, fork = 0.4f, crownBase = 0.38f, width = 0.64f, clumps = 16, blob = 0.3f, squash = 0.7f, leader = true, bark = new Color(0.36f, 0.27f, 0.19f), leafC = new Color(0.41f, 0.58f, 0.27f) },
            "alnus" => new LeafSpec { H = 0.65f, slender = 22f, fork = 0.25f, crownBase = 0.22f, width = 0.62f, shape = 0, leader = true, clumps = 15, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.39f, 0.58f, 0.27f) },
            "liquidambar" => new LeafSpec { H = 0.7f, slender = 24f, fork = 0.2f, crownBase = 0.12f, width = 0.62f, clumps = 22, blob = 0.3f, squash = 0.9f, leader = true, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "magnolia_soulangeana" => new LeafSpec { H = 0.45f, fork = 0.18f, crownBase = 0.12f, width = 1.26f, stems = 3, clumps = 18, blob = 0.32f, squash = 0.75f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "pyrus_calleryana" => new LeafSpec { H = 0.55f, slender = 18f, fork = 0.22f, crownBase = 0.18f, width = 0.71f, shape = 0, leader = true, clumps = 16, blob = 0.36f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.18f, 0.36f, 0.14f) },
            "ulmus" => new LeafSpec { slender = 18f, fork = 0.3f, crownBase = 0.31f, width = 1.33f, shape = 2, clumps = 22, blob = 0.3f, droop = 0.15f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.32f, 0.55f, 0.29f) },
            "cercidiphyllum" => new LeafSpec { fork = 0.2f, crownBase = 0.15f, width = 1.04f, stems = 2, clumps = 20, blob = 0.3f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "nyssa" => new LeafSpec { H = 0.65f, slender = 24f, fork = 0.2f, crownBase = 0.2f, width = 0.67f, shape = 1, leader = true, clumps = 15, bark = new Color(0.28f, 0.22f, 0.17f), leafC = new Color(0.18f, 0.36f, 0.14f) },
            "fraxinus" => new LeafSpec { H = 0.75f, slender = 22f, fork = 0.35f, crownBase = 0.3f, width = 0.8f, clumps = 20, blob = 0.3f, core = 0.8f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.45f, 0.70f, 0.36f) },
            "brachychiton" => new LeafSpec { H = 0.65f, slender = 16f, fork = 0.25f, crownBase = 0.2f, width = 0.78f, /* (mi-g4) photos: pyramidal but fuller crown, W/H ~0.7-0.8 in the open */ shape = 1, leader = true, clumps = 16, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "liriodendron" => new LeafSpec { H = 0.8f, slender = 20f, fork = 0.25f, crownBase = 0.28f, width = 0.6f, shape = 1, leader = true, clumps = 16, blob = 0.36f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.34f, 0.52f, 0.24f) },
            "sapindopsis" => new LeafSpec { H = 0.45f, fork = 0.25f, crownBase = 0.2f, width = 0.79f, bark = new Color(0.36f, 0.27f, 0.19f), leafC = new Color(0.42f, 0.61f, 0.29f) },
            "carya" => new LeafSpec { H = 0.75f, slender = 22f, fork = 0.4f, crownBase = 0.3f, width = 0.7f, clumps = 20, blob = 0.3f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.42f, 0.63f, 0.31f) },
            "durio" => new LeafSpec { H = 0.8f, slender = 20f, fork = 0.35f, crownBase = 0.33f, width = 0.8f, clumps = 16, blob = 0.34f, buttress = 0.4f, bark = new Color(0.62f, 0.52f, 0.42f), leafC = new Color(0.41f, 0.59f, 0.30f) },
            "betula" => new LeafSpec { H = 0.7f, slender = 30f, fork = 0.3f, crownBase = 0.2f, width = 0.48f, clumps = 26, blob = 0.25f, core = 0.35f, droop = 0.3f, leader = true, bark = new Color(0.86f, 0.85f, 0.8f), leafC = new Color(0.41f, 0.54f, 0.26f) },
            "populus_tremuloides" => new LeafSpec { H = 0.7f, slender = 30f, fork = 0.4f, crownBase = 0.45f, width = 0.41f, shape = 4, clumps = 22, blob = 0.26f, core = 0.3f, leader = true, bark = new Color(0.76f, 0.76f, 0.66f), leafC = new Color(0.38f, 0.56f, 0.22f) },
            "salix_alba" => new LeafSpec { slender = 12f, fork = 0.28f, crownBase = 0.25f, width = 0.98f, clumps = 16, blob = 0.32f, droop = 0.3f, lean = 0.04f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.59f, 0.64f, 0.47f) },
            "jacaranda" => new LeafSpec { fork = 0.3f, crownBase = 0.35f, width = 1.2f, shape = 5, core = 0.3f, clumps = 18, blob = 0.24f, limbs = 6, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "bauhinia" => new LeafSpec { H = 0.45f, slender = 14f, fork = 0.22f, crownBase = 0.22f, width = 1.27f, shape = 0, squash = 0.7f, clumps = 17, blob = 0.3f, droop = 0.1f, lean = 0.04f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.34f, 0.51f, 0.23f) },
            "parrotia" => new LeafSpec { H = 0.4f, fork = 0.12f, crownBase = 0.05f, width = 1.6f, stems = 4, clumps = 22, blob = 0.28f, squash = 0.65f, bark = new Color(0.62f, 0.52f, 0.42f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "butea" => new LeafSpec { H = 0.5f, slender = 10f, fork = 0.3f, crownBase = 0.3f, width = 1.1f, shape = 5, core = 0.5f, clumps = 15, blob = 0.28f, lean = 0.1f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "wisteria" => new LeafSpec { H = 0.35f, fork = 0.3f, crownBase = 0.47f, width = 1.2f, shape = 3, stems = 2, clumps = 16, blob = 0.3f, droop = 0.45f, perClump = 5, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.28f, 0.48f, 0.18f) },
            "castanea" => new LeafSpec { slender = 12f, fork = 0.25f, crownBase = 0.18f, width = 1.03f, limbs = 6, clumps = 16, blob = 0.36f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.39f, 0.58f, 0.29f) },
            "pterocarya" => new LeafSpec { slender = 12f, fork = 0.25f, crownBase = 0.22f, width = 1.3f, stems = 2, limbs = 7, clumps = 16, blob = 0.33f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.41f, 0.57f, 0.29f) },
            "sclerocarya" => new LeafSpec { slender = 10f, fork = 0.35f, crownBase = 0.49f, width = 1.33f, shape = 3, squash = 0.6f, core = 0.6f, clumps = 17, blob = 0.3f, limbs = 7, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.37f, 0.53f, 0.28f) },
            "brachystegia" => new LeafSpec { fork = 0.3f, crownBase = 0.47f, width = 1.37f, shape = 3, clumps = 22, blob = 0.28f, squash = 0.6f, core = 0.8f, lean = 0.04f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.37f, 0.53f, 0.27f) },
            "kigelia" => new LeafSpec { slender = 10f, fork = 0.3f, crownBase = 0.23f, width = 1.33f, squash = 0.65f, limbs = 7, clumps = 18, blob = 0.32f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.40f, 0.64f, 0.29f) },
            "olea" => new LeafSpec { H = 0.4f, slender = 6f, fork = 0.22f, crownBase = 0.2f, width = 1.49f, clumps = 20, blob = 0.3f, lean = 0.05f, bark = new Color(0.45f, 0.43f, 0.4f), leafC = new Color(0.60f, 0.67f, 0.51f) },
            "metrosideros" => new LeafSpec { H = 0.45f, fork = 0.18f, crownBase = 0.15f, width = 1.6f, stems = 4, clumps = 22, blob = 0.32f, squash = 0.85f, bark = new Color(0.34f, 0.31f, 0.28f), leafC = new Color(0.18f, 0.36f, 0.14f) },
            _ => null,
        };

        // The crown envelope's radius (fraction of its half-width) at height fraction u (0 base .. 1 top)
        static float Envelope(int shape, float u)
        {
            u = Mathf.Clamp01(u);
            switch (shape)
            {
                case 1: return Mathf.Lerp(1f, 0.05f, Mathf.Pow(u, 0.9f)) * Mathf.Min(1f, u * 6f + 0.4f);            // cone
                case 2: return Mathf.Lerp(0.35f, 1f, Mathf.Sqrt(u)) * Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(Mathf.Max(0f, u - 0.7f) / 0.3f, 2f))); // vase
                case 3: return u < 0.5f ? Mathf.Lerp(0.55f, 1f, u * 2f) : Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow((u - 0.5f) / 0.5f, 2f)));     // umbrella
                case 4: return Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(Mathf.Abs(u - 0.45f) / 0.55f, 4f)));       // column
                default: return Mathf.Sqrt(Mathf.Max(0f, 1f - Mathf.Pow(2f * u - 1f, 2f)));                            // ellipsoid
            }
        }

        // The foot and stems shared by the broadleaf builders: a baobab's barrel, mangrove stilts and
        // breathing roots, the stem(s) up to the fork (or to the top, for a leader), and fruit borne on
        // the trunk; returns the fork points
        static System.Collections.Generic.List<Vector3> BroadleafFoot(Builder b, System.Random rng, Vector3 root, float H, float rb, float R, Vector3 cc,
                                                                       LeafSpec q, PlantDefinition plant, Color bark)
        {
            var up = Vector3.up;
            if (q.bottle)
            {
                // baobab: a vast barrel trunk swelling below the middle, a short squat crown of stubby limbs
                LoftTrunk(b, rng, root - up * 0.01f * H, q.fork * H * 1.05f, new[] { 0f, 0.1f, 0.35f, 0.6f, 0.85f, 1f },
                          new[] { rb * 1.02f, rb * 1.1f, rb * 1.12f, rb * 1.08f, rb * 1.0f, rb * 0.82f }, 12, 9, 0.05f, 0, 0f, 0f, Vector3.zero, bark);
            }
            for (int i = 0; i < q.stilts; i++)
            {
                float a = i * Mathf.PI * 2f / q.stilts + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = root + up * H * Range(rng, 0.15f, 0.36f) + o * rb * 0.6f;
                var end = root + o * H * Range(rng, 0.24f, 0.36f) - up * 0.01f * H;
                var mid = Vector3.Lerp(from, end, 0.5f) + o * H * 0.05f + up * H * 0.06f;
                Tube(b, Curve(from, mid, end, 4), new[] { rb * 0.3f, rb * 0.28f, rb * 0.26f, rb * 0.24f, rb * 0.22f }, bark * 1.1f, 5);
            }
            for (int i = 0; i < q.pencils; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = H * Range(rng, 0.06f, 0.3f);
                var at = root + new Vector3(Mathf.Cos(a) * d, 0f, Mathf.Sin(a) * d);
                Stick(b, at, at + up * H * Range(rng, 0.025f, 0.05f), rb * 0.08f, bark * 1.2f);
            }
            // the stems
            var forks = new System.Collections.Generic.List<Vector3>();
            for (int k = 0; k < q.stems; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var foot = root + (q.stems > 1 ? new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * rb * 1.2f : Vector3.zero);
                float fh = q.fork * H * Range(rng, 0.9f, 1.1f) * (q.stems > 1 ? Range(rng, 0.85f, 1.05f) : 1f);
                var lean = (cc - root) * (fh / H) + (q.stems > 1 ? new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * R * 0.25f : Vector3.zero);
                float r = q.stems > 1 ? rb * 0.7f : rb;
                float topH = q.leader ? H * 0.97f : fh;
                if (!q.bottle) LoftTrunk(b, rng, foot - up * 0.01f * H, topH, new[] { 0f, 0.04f, 0.15f, 0.6f, 1f },
                          new[] { r * 1.25f, r * 1.05f, r, r * 0.88f, q.leader ? r * 0.15f : r * 0.78f }, 9, 6, 0.04f, 5, 0.3f + q.buttress, 0.08f + q.buttress * 0.1f,
                          lean * (topH / Mathf.Max(fh, 1e-4f)), bark);
                forks.Add(foot + up * fh + lean);
            }
            // cauliflory: pods or cannonballs (and flowers) straight on the trunk
            if (q.trunkFruit > 0 && TryColor(plant.fruit, out var tf))
            {
                bool flowers = TryColor(plant.blossom, out var tb);
                for (int i = 0; i < q.trunkFruit; i++)
                {
                    float t = Range(rng, 0.12f, 0.95f) * q.fork, a = Range(rng, 0f, Mathf.PI * 2f);
                    var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var at = root + up * H * t + (cc - root) * t + o * rb * 1.05f;
                    bool pod = plant.fruitForm is "Pod" or "Hanging";
                    var rr = pod ? new Vector3(rb * 0.35f, rb * 0.8f, rb * 0.35f) : Vector3.one * rb * 0.55f;
                    Bead(b, at + o * rr.x - up * rr.y * 0.6f, rr, tf * Range(rng, 0.88f, 1.1f), pod ? Vector3.down : Vector3.up);
                    if (flowers && i % 2 == 0)
                        Bead(b, at + o * rb * 0.3f + up * rb * 0.6f, Vector3.one * rb * 0.3f, tb * Range(rng, 0.9f, 1.1f), o);
                }
            }
            return forks;
        }

        static void AddBroadleafTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, LeafSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.bark, 0.06f);
            var leaf = L(Color.Lerp(q.leafC, q.leafC * 1.25f, Range(rng, 0f, 0.3f)));
            if (q.bloom && TryColor(plant.blossom, out var bloomC)) leaf = Color.Lerp(bloomC, bloomC * 1.1f, Range(rng, 0f, 0.4f));
            float R = q.width * H * tallK / wideK * 0.5f;           // crown half-width, drawn
            float c0 = q.crownBase * H, c1 = H;                       // crown bottom and top
            var leanDir = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized;
            var cc = root + leanDir * q.lean * H;                     // the crown's axis foot
            var forks = BroadleafFoot(b, rng, root, H, rb, R, cc, q, plant, bark);
            // the limbs: each aims at a point on the envelope, branching toward clump sites near it
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var ends = new System.Collections.Generic.List<Vector3>();
            int limbs = q.limbs;
            for (int i = 0; i < limbs; i++)
            {
                var from = forks[i % forks.Count];
                if (q.leader) from = root + up * Mathf.Lerp(q.fork, 0.85f, (i + 0.5f) / limbs) * H;
                float a = a0 + i * 2.39996f;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float u = q.leader ? Mathf.Clamp01(((from - root).y - c0) / (c1 - c0) + 0.08f) : Range(rng, 0.35f, 0.75f);
                float er = Envelope(q.shape, u) * R * Range(rng, 0.65f, 0.85f);
                var target = cc + up * Mathf.Lerp(c0, c1, u) + o * er;
                var mid = Vector3.Lerp(from, target, 0.5f) + up * (target - from).magnitude * 0.08f;
                float lr = rb * (q.leader ? 0.3f : 0.5f) * Mathf.Sqrt(q.stems > 1 ? 0.7f : 1f);
                AddLimb(b, from, mid, lr, lr * 0.75f, bark);
                AddLimb(b, mid, target, lr * 0.75f, lr * 0.4f, bark);
                ends.Add(target);
                // two side branches off each limb
                for (int k = 0; k < 2; k++)
                {
                    var at = Vector3.Lerp(from, target, Range(rng, 0.45f, 0.8f));
                    float ba = a + (k == 0 ? -1f : 1f) * Range(rng, 0.5f, 0.9f);
                    var bo = new Vector3(Mathf.Cos(ba), 0f, Mathf.Sin(ba));
                    float bu = Mathf.Clamp01(u + Range(rng, -0.25f, 0.3f));
                    var bt = cc + up * Mathf.Lerp(c0, c1, bu) + bo * Envelope(q.shape, bu) * R * Range(rng, 0.7f, 0.9f);
                    AddLimb(b, at, bt, lr * 0.4f, lr * 0.15f, bark);
                    ends.Add(bt);
                }
            }
            // inner masses so the crown is solid from afar
            for (int i = 0, n = q.shape == 5 ? 0 : Mathf.RoundToInt(3 * q.core); i < n; i++)
            {
                float u = Range(rng, 0.3f, 0.7f), a = Range(rng, 0f, Mathf.PI * 2f);
                var at = cc + up * Mathf.Lerp(c0, c1, u) + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Envelope(q.shape, u) * R * 0.35f;
                AddBlob(b, rng, at, Mathf.Min(Envelope(q.shape, u) * R * 0.45f + R * 0.08f, (c1 - c0) * 0.3f), q.squash, 1, leaf * 0.85f);
            }
            // the foliage: clusters spread over the envelope's surface (a little inside it), each fed
            // by a twig from the nearest branch end
            for (int i = 0; i < q.clumps; i++)
            {
                float u = q.shape == 3 ? Mathf.Lerp(0.25f, 1f, Mathf.Sqrt(Range(rng, 0f, 1f))) : Mathf.Pow(Range(rng, 0f, 1f), q.shape == 1 ? 1.3f : 0.85f);
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float er = Envelope(q.shape, u) * R * Mathf.Sqrt(Range(rng, 0.55f, 1f));
                var at = cc + up * Mathf.Lerp(c0, c1, u) + o * er;
                if (q.shape == 5 && rng.NextDouble() < 0.5) at = ends[rng.Next(ends.Count)] + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.3f, 0.6f), Range(rng, -1f, 1f)) * R * 0.15f;
                var near = ends[0];
                foreach (var e in ends) if ((e - at).sqrMagnitude < (near - at).sqrMagnitude) near = e;
                if ((near - at).sqrMagnitude > (R * 0.15f) * (R * 0.15f)) Stick(b, near, at, rb * 0.06f, bark);
                var outward = (o * 0.8f + up * (u - 0.3f)).normalized;
                // a lumpy mass of foliage, its outline broken by single leaves standing out of it
                float cs = q.blob * R * Range(rng, 0.8f, 1.15f);
                var lc = leaf * Range(rng, 0.88f, 1.1f) * Mathf.Lerp(0.88f, 1.08f, u);
                var bc = at - up * q.droop * cs;
                AddBlob(b, rng, bc, cs, q.squash, 1, lc);
                LeafClump(b, rng, bc + outward * cs * 0.6f, outward, cs * 1.5f, q.perClump, lc * 1.05f, q.leaf * H * 1.4f, q.droop);
            }
        }

        // A cluster of `n` two-sided leaves within `size` of `at`, turned outward and to the sky:
        // each a pointed oval of 2 triangles, `leafLen` long; alpha 0 marks them as leaves for the
        // shader's leaf texture. `hang` tips them down (weeping trees).
        static void LeafClump(Builder b, System.Random rng, Vector3 at, Vector3 outward, float size, int n, Color c, float leafLen, float hang)
        {
            for (int i = 0; i < n; i++)
            {
                var p = at + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.6f, 0.8f), Range(rng, -1f, 1f)) * size * 0.5f;
                var d = (outward * 0.6f + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.3f, 0.5f) - hang * 1.5f, Range(rng, -1f, 1f))).normalized;
                var side = Vector3.Cross(d, Vector3.up);
                if (side.sqrMagnitude < 1e-6f) side = Vector3.right;
                side = side.normalized * leafLen * 0.3f;
                float l = leafLen * Range(rng, 0.8f, 1.2f);
                var tip = p + d * l;
                var mid = p + d * l * 0.45f;
                var n0 = Vector3.Cross(d, side).normalized; if (n0.y < 0f) n0 = -n0;
                n0 = (n0 + outward * 0.4f).normalized;
                var col = c * Range(rng, 0.88f, 1.12f); col.a = 0f;
                var col2 = col * 0.9f; col2.a = 0f;
                b.AddSmoothTri(p, mid + side, tip, n0, n0, n0, col, col, col2, p - n0 * l);
                b.AddSmoothTri(p, tip, mid - side, n0, n0, n0, col, col2, col, p - n0 * l);
            }
        }
    
        // ---- Bamboo ----
        // Phyllostachys: a dense clump of tall, jointed culms leaning out and arching at the top,
        // bare below with a ring at every node, leafy above: fans of narrow leaves on the side
        // branches at the upper nodes, so the clump reads as a feathery green plume.
        static void AddBambooClump(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var up = Vector3.up;
            float H = s * Range(rng, 0.75f, 0.9f);
            var culmC = Shade(rng, new Color(0.46f, 0.56f, 0.26f), 0.08f);
            var leaf = L(new Color(0.34f, 0.54f, 0.20f));
            int culms = rng.Next(11, 16);
            for (int c = 0; c < culms; c++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.05f) * H;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var foot = root + o * d;
                float h = H * Range(rng, 0.65f, 1f);
                float leanK = Range(rng, 0.08f, 0.3f);
                Vector3 At(float t) => foot + up * h * t + o * h * leanK * t * t;
                float r = H * 0.012f * Range(rng, 0.8f, 1.2f);
                int nodes = 9;
                var pts = new System.Collections.Generic.List<Vector3>(); var radii = new System.Collections.Generic.List<float>();
                for (int i = 0; i <= nodes; i++) { pts.Add(At(i / (float)nodes)); radii.Add(r * Mathf.Lerp(1f, 0.45f, i / (float)nodes)); }
                Tube(b, pts, radii, culmC, 5, ring => ring % 1 == 0 ? (ring % 2 == 0 ? 1.15f : 0.95f) : 1f, null, mottle: 0.08f);
                for (int i = 4; i <= nodes; i++)
                {
                    float t = i / (float)nodes;
                    var at = At(t);
                    for (int k = 0; k < 2; k++)
                    {
                        float ba = a + (k == 0 ? 1f : -1f) * Range(rng, 0.8f, 1.6f);
                        var bo = new Vector3(Mathf.Cos(ba), 0f, Mathf.Sin(ba));
                        var end = at + (bo + up * 0.2f).normalized * H * Range(rng, 0.07f, 0.12f) * Mathf.Lerp(1f, 0.6f, t);
                        Fringe(b, rng, at, end, H * 0.045f, 3, Shade(rng, leaf, 0.1f), 0.6f);
                    }
                }
                Fringe(b, rng, At(0.9f), At(1f) + o * H * 0.04f, H * 0.025f, 2, leaf * 1.08f, 0.6f);
            }
        }
    
        // ---- Fruit and flowers, low-poly ----
        // The species' fruit (plants.json fruit / fruitForm) and flowers (blossom) for the trees drawn
        // here, after AddFruitAndBlossom but much cheaper: 8-20-face beads and small shapes, fewer
        // of them, so a tile of a fruiting tree stays within budget. Drawn before the species'
        // stretch, so their heights are divided by it (they come out round).
        static void LightFruitAndBlossom(Builder b, System.Random rng, int from, Vector3 root, float s, PlantDefinition plant)
        {
            bool bloom = TryColor(plant.blossom, out var petal);
            bool fruit = TryColor(plant.fruit, out var fruitColor);
            if (!bloom && !fruit) return;
            float sy = 1f / TallOf(plant), sx = 1f / WideOf(plant);
            var top = new System.Collections.Generic.List<int>(); var side = new System.Collections.Generic.List<int>();
            float maxY = 0f;
            for (int i = from; i < b.VertexCount; i += 3)
            {
                var c = b.VertexColor(i);
                if (!IsLeafColor(c) && c.a > 0.5f) continue;
                if (!IsGreen(c) && !IsLeafColor(c)) continue;
                var n = b.Normal(i);
                if (n.y > 0.45f) top.Add(i); else if (n.y > -0.7f) side.Add(i);
                maxY = Mathf.Max(maxY, b.Vertex(i).y - root.y);
            }
            if (top.Count + side.Count == 0) return;
            int Pick(System.Collections.Generic.List<int> prefer)
            {
                var list = prefer.Count > 0 ? prefer : (top.Count > 0 ? top : side);
                return list[rng.Next(list.Count)];
            }
            float u = Mathf.Max(maxY, 0.1f * s) * 0.03f;          // a unit scaled to the plant
            Vector3 R(float x, float y) => new(x * sx, y * sy, x * sx);
            if (bloom)
            {
                // flower clusters over the upper crown: a few petal-coloured beads, one pale heart
                var heart = petal.grayscale > 0.6f ? new Color(0.98f, 0.82f, 0.25f) : Color.Lerp(petal, Color.white, 0.55f);
                // the showy flowering trees (rare, colourful: flame of the forest, tulip tree, golden rain)
                // carry many more and bigger clusters scattered through the green crown
                bool showy = plant.rarity >= 0.9f && plant.layer == "canopy";
                float fs = showy ? 1.7f : 1f;
                for (int i = 0, n = showy ? rng.Next(24, 32) : rng.Next(12, 18); i < n; i++)
                {
                    int v = Pick(rng.NextDouble() < 0.75 ? top : side);
                    var at = b.Vertex(v) + b.Normal(v) * 0.3f * u * fs;
                    for (int k = 0, m = showy ? 2 : 3; k < m; k++)
                        Bead(b, at + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.3f, 0.6f), Range(rng, -1f, 1f)) * 0.7f * u * fs,
                             R(0.55f * u * fs, 0.35f * u * fs), petal * Range(rng, 0.9f, 1.1f), Vector3.up);
                    Bead(b, at + Vector3.up * 0.3f * u, R(0.25f * u, 0.2f * u), heart, Vector3.up);
                }
            }
            if (!fruit) return;
            var down = Vector3.down;
            switch (plant.fruitForm)
            {
                case "Pod": case "Hanging": case "Catkin": case "Cone":
                {
                    // hanging: pods, bunches, catkins, pendant cones, below the outer crown
                    float len = plant.fruitForm switch { "Pod" => 2.2f, "Catkin" => 1.6f, "Cone" => 1.1f, _ => 1.6f } * u;
                    float wid = plant.fruitForm switch { "Pod" => 0.28f, "Catkin" => 0.25f, "Cone" => 0.45f, _ => 0.6f } * u;
                    for (int i = 0, n = rng.Next(8, 13); i < n; i++)
                    {
                        int v = Pick(side);
                        var at = b.Vertex(v) - Vector3.up * len * 0.5f * sy;
                        Bead(b, at, new Vector3(wid * sx, len * 0.5f * sy, wid * sx), fruitColor * Range(rng, 0.88f, 1.1f), down);
                    }
                    break;
                }
                case "UprightCone": case "Strobilus":
                    for (int i = 0, n = rng.Next(6, 10); i < n; i++)
                    {
                        int v = Pick(top);
                        Bead(b, b.Vertex(v) + Vector3.up * 0.7f * u * sy, new Vector3(0.4f * u * sx, 0.8f * u * sy, 0.4f * u * sx), fruitColor * Range(rng, 0.9f, 1.1f), Vector3.up);
                    }
                    break;
                case "Coconut":
                {
                    // a ring of big nuts right under the crown's middle
                    var c0 = root + Vector3.up * maxY * 0.82f;
                    float best = float.MaxValue;
                    foreach (var v in side) { var p = b.Vertex(v); float d = new Vector2(p.x - root.x, p.z - root.z).sqrMagnitude; if (d < best) { best = d; c0 = p; } }
                    for (int i = 0, n = rng.Next(4, 8); i < n; i++)
                    {
                        float a = i * 2.39996f;
                        Bead(b, c0 + new Vector3(Mathf.Cos(a), -0.6f, Mathf.Sin(a)) * 0.9f * u, R(0.75f * u, 0.85f * u), fruitColor * Range(rng, 0.9f, 1.1f), Vector3.up);
                    }
                    break;
                }
                default: // Round, Berry, Nut, Seed, Samara, Ball: small fruit in twos and threes over the crown
                {
                    float r = plant.fruitForm switch { "Round" => 0.6f, "Ball" => 0.55f, "Berry" => 0.32f, _ => 0.38f } * u;
                    for (int i = 0, n = rng.Next(9, 14); i < n; i++)
                    {
                        int v = Pick(rng.NextDouble() < 0.5 ? side : top);
                        var at = b.Vertex(v) + b.Normal(v) * r;
                        for (int k = 0, m = plant.fruitForm == "Berry" ? 3 : 2; k < m; k++)
                            Bead(b, at + new Vector3(Range(rng, -1f, 1f), -k, Range(rng, -1f, 1f)) * r, R(r, r), fruitColor * Range(rng, 0.88f, 1.1f), down);
                    }
                    break;
                }
            }
        }
    
        // ---- Climbers by species ----
        // Called from AddClimber (ClimberShapes.cs) once the host has been measured: draws the
        // species' own habit (stems winding up the trunk, a blanket of its leaves laid over the
        // host's crown, strands and swags hanging from the crown's edge), with its own leaf shape,
        // and its own flowers and fruit (low-poly), in colours brighter or darker than the host's so
        // they read on a dense crown. Returns false for the climbers left to their shape's look.

        enum ClimbLeaf { Ovate, Heart, Lance, Lobed, Trifoliate, Pinnate, Needle, Big }
        enum ClimbFlower { None, Raceme, Bracts, Star, Tubes, Puffs, Spike }
        enum ClimbFruit { None, Bunch, Spike, Pod, Berries, Round, Puffs, Seeds, Cones, Sori }

        sealed class ClimbSpec
        {
            public ClimbLeaf leaf = ClimbLeaf.Ovate;
            public float leafLen = 0.034f;   // × s
            public int helices = 2;          // stems winding up the trunk
            public bool pressed;             // leaves flat on the bark (ivy)
            public float helixTop = 1.05f;   // how high the stems wind, × crown base
            public int blanket = 40;         // leaves laid over the host crown
            public float cover = 0.6f;       // how much of the crown round they cover (× 2π)
            public int strands = 5;          // leafy strands hanging from the crown's edge
            public int mats = 0;             // low mounds of its foliage draped over the host crown
            public float drape = 0.3f;       // share of the host crown's surface the climber smothers (recoloured to its leaves)
            public bool drapeBloom;          // the smothered patches take the flower colour (bougainvillea)
            public bool drapeFruit;          // ... or the fruit colour (clematis's silky seed heads, old man's beard)
            public float strandLen = 0.3f;   // × host height
            public float stemR = 0.004f;     // stem radius × s (woody lianas thicker)
            public ClimbFlower flower;
            public int flowers = 14;
            public ClimbFruit fruit;
            public int fruits = 10;
            public Color leafC = new(0.28f, 0.50f, 0.18f);
            public Color stemC = new(0.40f, 0.34f, 0.20f);
        }

        static ClimbSpec ClimbSpecFor(string id) => id switch
        {
            "vitis" => new ClimbSpec { drape = 0.4f, leaf = ClimbLeaf.Lobed, leafLen = 0.04f, helices = 2, blanket = 22, cover = 1f, strands = 6, strandLen = 0.35f, stemR = 0.006f, fruit = ClimbFruit.Bunch, fruits = 9, leafC = new Color(0.44f, 0.58f, 0.24f), stemC = new Color(0.42f, 0.32f, 0.22f) },
            "pueraria" => new ClimbSpec { drape = 0.8f, leaf = ClimbLeaf.Trifoliate, leafLen = 0.045f, helices = 3, blanket = 22, cover = 1f, strands = 6, strandLen = 0.5f, flower = ClimbFlower.Spike, flowers = 10, leafC = new Color(0.50f, 0.68f, 0.22f) },
            "clematis" => new ClimbSpec { drapeFruit = true, drape = 0.45f, leaf = ClimbLeaf.Pinnate, leafLen = 0.04f, helices = 2, blanket = 16, cover = 1f, strands = 6, strandLen = 0.35f, flower = ClimbFlower.Puffs, flowers = 24, fruit = ClimbFruit.Puffs, fruits = 14, leafC = new Color(0.50f, 0.56f, 0.40f) },
            "bougainvillea" => new ClimbSpec { drape = 0.35f, drapeBloom = true, leaf = ClimbLeaf.Ovate, leafLen = 0.026f, helices = 2, blanket = 32, cover = 1f, strands = 6, strandLen = 0.3f, stemR = 0.005f, flower = ClimbFlower.Bracts, flowers = 26, leafC = new Color(0.26f, 0.46f, 0.16f) },
            "hedera" => new ClimbSpec { drape = 0.12f, leaf = ClimbLeaf.Lobed, leafLen = 0.028f, helices = 2, pressed = true, helixTop = 1.15f, blanket = 12, cover = 1f, strands = 2, strandLen = 0.15f, flower = ClimbFlower.Puffs, flowers = 9, fruit = ClimbFruit.Berries, fruits = 8, leafC = new Color(0.09f, 0.20f, 0.09f) },
            "piper" => new ClimbSpec { drape = 0.1f, leaf = ClimbLeaf.Heart, leafLen = 0.034f, helices = 3, pressed = true, helixTop = 1.1f, blanket = 20, cover = 1f, strands = 3, strandLen = 0.15f, fruit = ClimbFruit.Spike, fruits = 14, leafC = new Color(0.16f, 0.36f, 0.12f) },
            "gilboaphyton" => new ClimbSpec { drape = 0.25f, leaf = ClimbLeaf.Needle, leafLen = 0.016f, helices = 3, blanket = 22, cover = 1f, strands = 6, strandLen = 0.3f, stemR = 0.0025f, fruit = ClimbFruit.Cones, fruits = 8, leafC = new Color(0.40f, 0.56f, 0.26f) },
            "lyginopteris" => new ClimbSpec { drape = 0.35f, leaf = ClimbLeaf.Pinnate, leafLen = 0.05f, helices = 1, blanket = 10, cover = 1f, strands = 3, strandLen = 0.22f, stemR = 0.005f, fruit = ClimbFruit.Seeds, fruits = 8, leafC = new Color(0.36f, 0.54f, 0.24f) },
            "mariopteris" => new ClimbSpec { drape = 0.4f, leaf = ClimbLeaf.Pinnate, leafLen = 0.055f, helices = 1, blanket = 10, cover = 1f, strands = 3, strandLen = 0.22f, stemR = 0.005f, fruit = ClimbFruit.Seeds, fruits = 8, leafC = new Color(0.34f, 0.52f, 0.22f) },
            "gigantopteris" => new ClimbSpec { drape = 0.35f, leaf = ClimbLeaf.Big, leafLen = 0.06f, helices = 2, blanket = 28, cover = 1f, strands = 5, strandLen = 0.3f, stemR = 0.005f, fruit = ClimbFruit.Seeds, fruits = 6, leafC = new Color(0.38f, 0.56f, 0.24f) },
            "gigantonoclea" => new ClimbSpec { drape = 0.35f, leaf = ClimbLeaf.Big, leafLen = 0.05f, helices = 2, blanket = 30, cover = 1f, strands = 5, strandLen = 0.3f, stemR = 0.005f, fruit = ClimbFruit.Seeds, fruits = 6, leafC = new Color(0.40f, 0.58f, 0.25f) },
            "lygodium" => new ClimbSpec { drape = 0.35f, leaf = ClimbLeaf.Pinnate, leafLen = 0.04f, helices = 3, helixTop = 1.2f, blanket = 22, cover = 1f, strands = 6, strandLen = 0.35f, stemR = 0.0025f, fruit = ClimbFruit.Sori, fruits = 10, leafC = new Color(0.50f, 0.66f, 0.30f) },
            "smilax" => new ClimbSpec { drape = 0.3f, leaf = ClimbLeaf.Heart, leafLen = 0.032f, helices = 2, blanket = 32, cover = 1f, strands = 6, strandLen = 0.3f, fruit = ClimbFruit.Berries, fruits = 9, leafC = new Color(0.14f, 0.30f, 0.12f) },
            "entada" => new ClimbSpec { drape = 0.4f, leaf = ClimbLeaf.Pinnate, leafLen = 0.045f, helices = 2, blanket = 22, cover = 1f, strands = 4, strandLen = 0.45f, stemR = 0.012f, fruit = ClimbFruit.Pod, fruits = 4, leafC = new Color(0.36f, 0.54f, 0.20f), stemC = new Color(0.36f, 0.30f, 0.22f) },
            "passiflora" => new ClimbSpec { drape = 0.3f, leaf = ClimbLeaf.Lobed, leafLen = 0.034f, helices = 2, blanket = 16, cover = 1f, strands = 6, strandLen = 0.3f, flower = ClimbFlower.Star, flowers = 10, fruit = ClimbFruit.Round, fruits = 6, leafC = new Color(0.40f, 0.60f, 0.24f) },
            "wisteria_vine" => new ClimbSpec { drape = 0.35f, leaf = ClimbLeaf.Pinnate, leafLen = 0.04f, helices = 2, blanket = 22, cover = 1f, strands = 6, strandLen = 0.3f, stemR = 0.008f, flower = ClimbFlower.Raceme, flowers = 39, fruit = ClimbFruit.Pod, fruits = 4, leafC = new Color(0.42f, 0.58f, 0.26f), stemC = new Color(0.46f, 0.42f, 0.36f) },
            "lonicera" => new ClimbSpec { drape = 0.3f, leaf = ClimbLeaf.Ovate, leafLen = 0.026f, helices = 2, blanket = 20, cover = 1f, strands = 5, strandLen = 0.25f, flower = ClimbFlower.Tubes, flowers = 8, fruit = ClimbFruit.Berries, fruits = 5, leafC = new Color(0.44f, 0.60f, 0.30f) },
            _ => null,
        };

        static bool AddSpeciesClimber(Builder b, System.Random rng, Vector3 root, float h, float top, float rim, float trunk, float crownBase, float s,
                                      PlantDefinition plant, float a0)
        {
            var q = ClimbSpecFor(plant.id);
            if (q == null) return false;
            var up = Vector3.up;
            var leaf = L(q.leafC);
            var stem = Shade(rng, q.stemC);
            Vector3 Around(float a, float r, float y) => new(root.x + Mathf.Cos(a) * r, y, root.z + Mathf.Sin(a) * r);
            float ll = q.leafLen * s;
            // stems winding up the trunk, leafy all the way
            float yTop = Mathf.Min(top, crownBase * q.helixTop + 0.05f * h);
            for (int i = 0; i < q.helices; i++)
            {
                float phase = a0 + i * Mathf.PI * 2f / q.helices;
                float turns = Range(rng, 1.4f, 2.4f);
                int n = Mathf.Max(5, Mathf.RoundToInt(turns * 5f));
                Vector3 At(float t) { float a = phase + t * turns * Mathf.PI * 2f; return Around(a, trunk * 1.08f, Mathf.Lerp(root.y + 0.01f * h, yTop, t)); }
                var prev = At(0f);
                for (int k = 1; k <= n; k++)
                {
                    var p = At(k / (float)n);
                    AddLimb(b, prev, p, q.stemR * s, q.stemR * s * 0.9f, stem);
                    var outward = new Vector3(p.x - root.x, 0f, p.z - root.z).normalized;
                    var along = (p - prev).normalized;
                    float sgn = k % 2 == 0 ? 1f : -1f;
                    var dir = q.pressed ? (outward * 0.3f + up * 0.8f + along * sgn * 0.6f).normalized : (outward * 0.9f + along * sgn * 0.5f + Vector3.down * 0.25f).normalized;
                    ClimbLeafAt(b, rng, q.leaf, p + outward * q.stemR * s, dir, ll * Range(rng, 0.8f, 1.1f), Vary(rng, leaf, 0.1f), q.pressed);
                    if (q.pressed && k % 2 == 0) ClimbLeafAt(b, rng, q.leaf, p + outward * q.stemR * s, (outward * 0.3f + up * 0.8f - along * sgn * 0.6f).normalized, ll * Range(rng, 0.7f, 1f), Vary(rng, leaf * 0.92f, 0.1f), true);
                    prev = p;
                }
            }
            // the smothered host: patches of the host crown's own surface take the climber's colour (its
            // leaves, or its flowers for bougainvillea), in blotches from the side it climbed, so the
            // climber reads as a blanket over the crown at any distance, at no cost in triangles
            if (crownSkin.Count > 0 && q.drape > 0f)
            {
                int first = int.MaxValue; foreach (var i in crownSkin) first = Mathf.Min(first, i);
                var patch = q.drapeBloom && TryColor(plant.blossom, out var bc) ? bc : q.drapeFruit && TryColor(plant.fruit, out var fc0) ? Color.Lerp(leaf, fc0, 0.75f) : leaf;
                float yMid = (crownBase + top) * 0.5f;
                for (int i = Mathf.Max(0, first - 2); i < b.VertexCount; i++)
                {
                    var vc = b.VertexColor(i);
                    if (!IsGreen(vc)) continue;
                    var v = b.Vertex(i);
                    if (v.y < crownBase) continue;
                    float az = Mathf.Atan2(v.z - root.z, v.x - root.x);
                    float side = Mathf.Cos(az - a0) * 0.5f + 0.5f;                      // 1 on the side it climbed
                    float blot = Hash01(new Vector3(Mathf.Floor(v.x / (0.05f * s)), Mathf.Floor(v.y / (0.05f * s)), Mathf.Floor(v.z / (0.05f * s))));
                    float hang = v.y < yMid ? 0.15f : 0f;                               // more on the outer, lower skirts
                    if (blot < q.drape * (0.55f + 0.9f * side) + hang)
                    {
                        var nc = Color.Lerp(vc, patch * (0.85f + 0.3f * Hash01(v * 9f)), 0.85f); nc.a = vc.a;
                        b.SetVertexColor(i, nc);
                    }
                }
            }
            // the blanket over the host crown, on its own leaves, from the side the stems came up
            var c = new Vector3(root.x, (crownBase + top) * 0.5f, root.z);
            var radii = new Vector3(rim, (top - crownBase) * 0.55f, rim);
            var tips = new System.Collections.Generic.List<(Vector3 at, Vector3 n)>();
            if (q.mats == 3 && q.cover >= 0.9f) { }
            for (int i = 0; i < q.blanket; i++)
            {
                float a = a0 + Range(rng, -0.5f, 0.5f) * q.cover * Mathf.PI * 2f, y = Range(rng, -0.1f, 0.95f), k = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
                var dir = new Vector3(Mathf.Cos(a) * k, y, Mathf.Sin(a) * k);
                var at = c + Vector3.Scale(dir, radii) * Range(rng, 1f, 1.08f);
                var n = dir;
                if (SkinPoint(b, rng, root, a, y, out var onSkin, out var nn)) { at = onSkin + nn * ll * 0.9f; n = nn; }
                var point = (new Vector3(n.x, 0f, n.z).normalized * 0.8f + Vector3.down * 0.4f + up * Mathf.Max(0f, n.y) * 0.9f).normalized;
                ClimbLeafAt(b, rng, q.leaf, at, point, ll * Range(rng, 1.3f, 1.7f), Vary(rng, leaf, 0.1f), false);
                if (i % 3 == 0) tips.Add((at, n));
            }
            // mats of its own foliage draped over the host's crown, so it reads on a dense crown from afar
            for (int i = 0; i < q.mats; i++)
            {
                float a = a0 + Range(rng, -0.5f, 0.5f) * q.cover * Mathf.PI * 2f, y = Range(rng, 0.2f, 0.9f);
                if (!SkinPoint(b, rng, root, a, y, out var at, out var nn)) continue;
                float mr = rim * Range(rng, 0.16f, 0.24f);
                AddBlob(b, rng, at + nn * mr * 0.75f, mr, 0.45f, 1, Vary(rng, leaf, 0.08f));
                for (int k = 0; k < 4; k++) tips.Add((at + nn * mr * 1.15f + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * mr * 0.6f, nn));
            }
            // strands hanging from the crown's edge, and a swag or two slung between them
            var feet = new System.Collections.Generic.List<Vector3>();
            for (int i = 0; i < q.strands; i++)
            {
                float a = a0 + (i / (float)Mathf.Max(1, q.strands) - 0.5f) * q.cover * Mathf.PI * 2f + Range(rng, -0.2f, 0.2f);
                var (ea, ed, ey) = CrownEdge(b, rng, root, a, rim * 0.95f, c.y);
                float length = q.strandLen * h * Range(rng, 0.7f, 1.2f);
                float y1 = Mathf.Max(root.y + 0.03f * h, ey - length);
                int steps = Mathf.Max(3, Mathf.RoundToInt((ey - y1) / (0.04f * s)));
                var prev = Around(ea, ed, ey);
                feet.Add(prev);
                float ph = Range(rng, 0f, 6.3f);
                for (int k = 1; k <= steps; k++)
                {
                    float t = k / (float)steps;
                    var p = Around(ea + Mathf.Sin(t * 3f + ph) * 0.05f, ed * Mathf.Lerp(1f, 0.94f, t), Mathf.Lerp(ey, y1, t));
                    AddLimb(b, prev, p, q.stemR * s * 0.6f, q.stemR * s * 0.5f, stem);
                    var outward = new Vector3(p.x - root.x, 0f, p.z - root.z).normalized;
                    var side = Vector3.Cross(up, outward);
                    float len = Mathf.Lerp(1f, 0.7f, t) * ll;
                    // on the strands, the species' leaf every other step and a plain one between (cheaper)
                    var sk = k % 2 == 0 ? q.leaf : ClimbLeaf.Ovate;
                    ClimbLeafAt(b, rng, sk, p, ((k % 4 < 2 ? side : -side) * 0.8f + outward + Vector3.down * 0.4f).normalized, len, Vary(rng, leaf, 0.1f), false);
                    prev = p;
                }
            }
            for (int i = 0; i + 1 < feet.Count && i < 3; i += 2) // swags: a stem sagging between two hanging points
            {
                var p0 = feet[i]; var p1 = feet[i + 1];
                var mid = (p0 + p1) * 0.5f + Vector3.down * Vector3.Distance(p0, p1) * 0.35f;
                Tube(b, Curve(p0, mid, p1, 4), new[] { q.stemR * s, q.stemR * s, q.stemR * s, q.stemR * s, q.stemR * s }, stem, 4);
            }
            // flowers and fruit, on the climber's own leaves (the blanket's tips and the strands)
            bool bloom = TryColor(plant.blossom, out var petal);
            bool hasFruit = TryColor(plant.fruit, out var fruitC);
            if (hasCrown) { bloom = true; petal = crownColor; }
            float u = 0.016f * s;
            for (int i = 0; bloom && q.flower != ClimbFlower.None && i < q.flowers && tips.Count > 0; i++)
            {
                var (at, n) = tips[rng.Next(tips.Count)];
                at += n * u * 1.2f + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.5f, 0.5f), Range(rng, -1f, 1f)) * ll * 0.6f;
                switch (q.flower)
                {
                    case ClimbFlower.Raceme: // wisteria: long hanging tassels
                        Bead(b, at - up * 3.2f * u, new Vector3(0.9f * u, 3.2f * u, 0.9f * u), petal * Range(rng, 0.9f, 1.1f), up);
                        break;
                    case ClimbFlower.Spike: // kudzu: short upright spikes
                        Bead(b, at + up * 1.4f * u, new Vector3(0.6f * u, 1.6f * u, 0.6f * u), petal * Range(rng, 0.9f, 1.1f), up);
                        break;
                    case ClimbFlower.Bracts: // bougainvillea: masses of papery bracts
                        for (int k = 0; k < 2; k++)
                            Bead(b, at + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.4f, 0.6f), Range(rng, -1f, 1f)) * 1.3f * u, new Vector3(1.4f * u, 0.9f * u, 1.4f * u), petal * Range(rng, 0.88f, 1.1f), n);
                        break;
                    case ClimbFlower.Star: // passionflower: a flat star with a dark ring
                        Bead(b, at, new Vector3(1.7f * u, 0.3f * u, 1.7f * u), petal * 1.05f, n);
                        Bead(b, at + n * 0.3f * u, new Vector3(0.9f * u, 0.35f * u, 0.9f * u), Color.Lerp(petal, new Color(0.25f, 0.12f, 0.35f), 0.6f), n);
                        break;
                    case ClimbFlower.Tubes: // honeysuckle: whorls of slender trumpets
                        for (int k = 0; k < 3; k++)
                        {
                            float ka = k * Mathf.PI * 0.667f;
                            var d = (new Vector3(Mathf.Cos(ka), 0.6f, Mathf.Sin(ka))).normalized;
                            Bead(b, at + d * 0.9f * u, new Vector3(0.3f * u, 1.0f * u, 0.3f * u), petal * Range(rng, 0.9f, 1.1f), d);
                        }
                        break;
                    default: // puffs: clusters of small pale flowers
                        Bead(b, at, Vector3.one * 0.9f * u, petal * Range(rng, 0.92f, 1.06f), up);
                        break;
                }
            }
            for (int i = 0; hasFruit && q.fruit != ClimbFruit.None && i < q.fruits && tips.Count > 0; i++)
            {
                var (at, n) = tips[rng.Next(tips.Count)];
                at += new Vector3(Range(rng, -1f, 1f), -0.5f, Range(rng, -1f, 1f)) * ll * 0.5f;
                var fc = fruitC * Range(rng, 0.88f, 1.08f);
                switch (q.fruit)
                {
                    case ClimbFruit.Bunch: // grapes: a tapering hanging bunch
                        Bead(b, at - up * 1.6f * u, new Vector3(1.1f * u, 1.8f * u, 1.1f * u), fc, Vector3.down);
                        Bead(b, at - up * 3.0f * u, new Vector3(0.7f * u, 1.1f * u, 0.7f * u), fc * 0.95f, Vector3.down);
                        break;
                    case ClimbFruit.Spike: // pepper: hanging spikes of red berries
                        Bead(b, at - up * 2f * u, new Vector3(0.45f * u, 2.2f * u, 0.45f * u), fc, Vector3.down);
                        break;
                    case ClimbFruit.Pod: // entada, wisteria: long hanging pods (entada's a metre long)
                    {
                        float len = plant.id == "entada" ? 9f * u : 3f * u;
                        Bead(b, at - up * len, new Vector3(0.8f * u, len, 0.35f * u), fc, Vector3.down);
                        break;
                    }
                    case ClimbFruit.Berries: // ivy, greenbrier, honeysuckle: small clusters
                        for (int k = 0; k < 3; k++) Bead(b, at + new Vector3(Range(rng, -1f, 1f), Range(rng, -1f, 0f), Range(rng, -1f, 1f)) * 0.7f * u, Vector3.one * 0.5f * u, fc, up);
                        break;
                    case ClimbFruit.Puffs: // clematis: silky seed heads, old man's beard
                        Bead(b, at, Vector3.one * 1.1f * u, fc, up);
                        break;
                    case ClimbFruit.Cones: // lycopsid cones at the shoot tips
                        Bead(b, at + n * 0.8f * u, new Vector3(0.4f * u, 1.0f * u, 0.4f * u), fc, n);
                        break;
                    case ClimbFruit.Sori: // fern: fertile leaflets, rusty
                        Bead(b, at, new Vector3(0.8f * u, 0.2f * u, 0.8f * u), fc, n);
                        break;
                    case ClimbFruit.Seeds: // seed ferns and gigantopterids: seeds on the leaves
                        Bead(b, at, Vector3.one * 0.45f * u, fc, up);
                        break;
                    default: // round fruit (passionfruit)
                        Bead(b, at - up * 0.8f * u, Vector3.one * 0.9f * u, fc, up);
                        break;
                }
            }
            return true;
        }

        // One climber leaf of the species' kind from `at` toward `dir`
        static void ClimbLeafAt(Builder b, System.Random rng, ClimbLeaf kind, Vector3 at, Vector3 dir, float len, Color c, bool pressed)
        {
            float droop = len * (pressed ? 0.05f : 0.2f);
            switch (kind)
            {
                case ClimbLeaf.Heart: Blade(b, at, dir, len, len * 0.75f, droop, c, LeafCut.Ovate); break;
                case ClimbLeaf.Lance: Blade(b, at, dir, len, len * 0.3f, droop, c, LeafCut.Lance); break;
                case ClimbLeaf.Needle: Spike(b, at, at + dir * len, len * 0.2f, c); Spike(b, at, at + (dir + Vector3.up * 0.4f).normalized * len * 0.8f, len * 0.2f, c * 1.05f); break;
                case ClimbLeaf.Big: Blade(b, at, dir, len * 1.3f, len * 0.7f, droop, c, LeafCut.Ovate, wavy: true); break;
                case ClimbLeaf.Lobed: // palmate: three to five lobes from one point (grape, ivy, passionflower)
                {
                    var side = Vector3.Cross(Vector3.up, dir); if (side.sqrMagnitude < 1e-6f) side = Vector3.right; side.Normalize();
                    Blade(b, at, dir, len, len * 0.45f, droop, c, LeafCut.Ovate);
                    for (int k = -1; k <= 1; k += 2)
                        Blade(b, at, (dir + side * k * 0.8f).normalized, len * 0.75f, len * 0.38f, droop, c * 0.95f, LeafCut.Ovate);
                    break;
                }
                case ClimbLeaf.Trifoliate: // kudzu: three broad leaflets on a stalk
                {
                    var side = Vector3.Cross(Vector3.up, dir); if (side.sqrMagnitude < 1e-6f) side = Vector3.right; side.Normalize();
                    var foot = at + dir * len * 0.3f;
                    Blade(b, foot, dir, len * 0.8f, len * 0.6f, droop, c, LeafCut.Ovate);
                    for (int k = -1; k <= 1; k += 2) Blade(b, foot, (dir * 0.3f + side * k).normalized, len * 0.65f, len * 0.5f, droop, c * 0.96f, LeafCut.Ovate);
                    break;
                }
                case ClimbLeaf.Pinnate: // a small pinnate frond or compound leaf
                    AddFrond(b, at, new Vector3(dir.x, 0f, dir.z).sqrMagnitude > 1e-4f ? new Vector3(dir.x, 0f, dir.z).normalized : Vector3.right,
                             len * 1.2f, len * Mathf.Max(0f, dir.y) * 0.5f, len * 0.35f, len * 0.3f, c, FrondCut.Pinnate, 5);
                    break;
                default: Blade(b, at, dir, len, len * 0.55f, droop, c, LeafCut.Ovate); break;
            }
        }
    
        // A straight-ish feather frond from `foot` along `dir` (any elevation): a rachis bending over
        // by `bend` toward its tip, `pairs` narrow leaflets a side angled forward, both faces
        static void FeatherFrond(Builder b, Vector3 foot, Vector3 dir, float len, float leaflet, int pairs, Color c, float bend)
        {
            var flat = new Vector3(dir.x, 0f, dir.z); if (flat.sqrMagnitude < 1e-6f) flat = Vector3.right; flat.Normalize();
            var side = Vector3.Cross(Vector3.up, flat).normalized;
            Vector3 At(float t) => foot + dir * len * t + (flat * 0.4f - Vector3.up) * bend * len * t * t;
            AddLimb(b, foot, At(0.5f), len * 0.012f, len * 0.009f, c * 0.8f);
            AddLimb(b, At(0.5f), At(1f), len * 0.009f, len * 0.004f, c * 0.8f);
            for (int i = 0; i < pairs; i++)
            {
                float t = 0.15f + 0.85f * (i + 0.5f) / pairs;
                var p = At(t);
                var along = (At(Mathf.Min(1f, t + 0.05f)) - At(t - 0.05f)).normalized;
                float l = leaflet * Mathf.Sin(Mathf.Lerp(0.3f, 1f, Mathf.Min(1f, t * 2f)) * Mathf.PI * 0.5f) * Mathf.Lerp(1f, 0.5f, t * t);
                for (int k = -1; k <= 1; k += 2)
                    Spike(b, p, p + (side * k + along * 0.7f + Vector3.down * 0.2f).normalized * l, l * 0.22f, c * Mathf.Lerp(1.05f, 0.9f, t));
            }
        }
    
        // ---- Broadleaf crowns of leaf-cluster cards (every LeafSpec tree but acacia, baobab and the mangroves) ----
        // Instead of merged foliage masses: a visible branch framework (scaffold limbs from the fork,
        // each forking twice toward the crown's edge) carrying many leaf-cluster cards - lobed,
        // two-sided rosettes of leaves - at the twig ends and along the outer twigs, each at its own
        // tilt and size, so the crown has a broken outline, gaps showing sky and branches, and depth:
        // cards on the sunny outside light, those inside and underneath dark. Uses the same LeafSpec
        // envelope (width, crownBase, fork, shape) as AddBroadleafTree.
        // Card-crown trees grow seven to nine to a tile, close enough for their crowns to meet
        // (EraFloraMeshes.cs CreatePlantStand: CardStandSize, CardStandGap)
        static bool CardCrown(PlantDefinition p) => p != null && LeafSpecFor(p.id) is { cards: true };

        // The cards are drawn this much bigger, and this share of them filling the crown: fewer,
        // larger leaf clusters, so a crown reads as one leafy mass from the map, not a scatter of
        // small pieces (about as much leaf in all: 1.5² × 0.5)
        const float CardScale = 1.5f;
        const float CardFill  = 0.5f;
        // ...round a solid core of this many leaf masses (× the species' core; at least two)
        const float CardCore  = 4f;

        static void AddCardCrownTree(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, LeafSpec q)
        {
            var up = Vector3.up;
            float H = s * q.H * Range(rng, 0.9f, 1.1f);
            float tallK = TallOf(plant), wideK = WideOf(plant);
            float rb = H * tallK / q.slender / wideK * 0.5f;
            var bark = Shade(rng, q.bark, 0.06f);
            var leaf = L(Color.Lerp(q.leafC, q.leafC * 1.2f, Range(rng, 0f, 0.3f)));
            if (q.bloom && TryColor(plant.blossom, out var bloomC)) leaf = Color.Lerp(bloomC, bloomC * 1.1f, Range(rng, 0f, 0.4f));
            float R = q.width * H * tallK / wideK * 0.5f;
            float c0 = q.crownBase * H, c1 = H;
            var leanDir = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized;
            var cc = root + leanDir * q.lean * H;                     // the crown's axis foot
            // the bole(s), flared at the foot, running a little into the crown (or to the top: leader)
            var forks = BroadleafFoot(b, rng, root, H, rb, R, cc, q, plant, bark);
            // the framework: scaffold limbs to the envelope, each forking twice; the twig ends collected
            var tips = new System.Collections.Generic.List<(Vector3 p, Vector3 d)>();
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            int limbs = Mathf.Max(4, q.limbs) + (q.leader ? 2 : 0);
            for (int i = 0; i < limbs; i++)
            {
                float a = a0 + i * 2.39996f;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = forks[i % forks.Count] + up * Range(rng, -0.04f, 0.06f) * H;
                float u = Mathf.Lerp(0.3f, 0.8f, (i + 0.5f) / limbs) + Range(rng, -0.08f, 0.08f);
                if (q.leader) // tiers of limbs off the running trunk, rising a little to the envelope
                {
                    float t = Mathf.Lerp(q.fork, 0.85f, (i + 0.5f) / limbs);
                    from = root + (cc - root) * t + up * t * H;
                    u = Mathf.Clamp01((t * H - c0) / (c1 - c0) + 0.08f);
                }
                var target = cc + up * Mathf.Lerp(c0, c1, u) + o * Envelope(q.shape, u) * R * Range(rng, 0.55f, 0.7f);
                var mid = Vector3.Lerp(from, target, 0.55f) + up * (target - from).magnitude * 0.1f;
                float lr = rb * (q.leader ? 0.32f : 0.55f) * Mathf.Sqrt(q.stems > 1 ? 0.7f : 1f);
                AddLimb(b, from, mid, lr, lr * 0.72f, bark);
                AddLimb(b, mid, target, lr * 0.72f, lr * 0.45f, bark);
                CardFork(b, rng, target, (target - mid).normalized, (target - from).magnitude * 0.45f, lr * 0.45f, 2, bark, tips, cc, up, c0, c1, R, q.shape);
            }
            // a solid core of leaf masses inside the cards (CardCore), shaded as the crown's inside,
            // so the crown reads as one mass from the map, no sky through its middle (not the open,
            // clumped crowns: eucalypts, coral trees)
            for (int i = 0, n = q.shape == 5 ? 0 : Mathf.Max(2, Mathf.RoundToInt(CardCore * q.core)); i < n; i++)
            {
                float u = Range(rng, 0.3f, 0.7f), a = a0 + i * 2.39996f;
                var at = cc + up * Mathf.Lerp(c0, c1, u) + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Envelope(q.shape, u) * R * 0.3f;
                AddBlob(b, rng, at, Mathf.Min(Envelope(q.shape, u) * R * 0.6f + R * 0.08f, (c1 - c0) * 0.38f), q.squash, 1, leaf * (q.bloom ? 0.85f : 0.65f));
            }
            // the cards: a cluster at every twig end, and more filling the envelope's outer shell
            // (smaller cards for fine-leaved crowns; hanging lower on weeping ones)
            float card = Mathf.Max(R, Mathf.Sqrt(R * (c1 - c0) * 0.5f)) * 0.2f * CardScale * Mathf.Clamp(q.blob / 0.34f, 0.7f, 1.1f); // (narrow crowns: by their height too)
            float yLo = root.y + c0, yHi = root.y + c1;
            void Card(Vector3 at, Vector3 outward, float size)
            {
                at -= up * q.droop * size * 1.2f;
                float hgt = Mathf.InverseLerp(yLo, yHi, at.y);
                var flat = new Vector3(at.x - cc.x, 0f, at.z - cc.z);
                float uu = Mathf.Clamp01((at.y - yLo) / Mathf.Max(1e-4f, yHi - yLo));
                float er = Mathf.Max(1e-4f, Envelope(q.shape, uu) * R);
                float outer = Mathf.Clamp01(flat.magnitude / er);                    // 0 inside .. 1 at the edge
                float light = q.bloom ? Mathf.Lerp(0.85f, 1.08f, 0.55f * outer + 0.45f * hgt)  // pale blossom stays pale
                                      : Mathf.Lerp(0.6f, 1.4f, 0.55f * outer + 0.45f * hgt); // depth: inside and below dark
                var n = (outward * 0.7f + up * Range(rng, 0.2f, 1f) + new Vector3(Range(rng, -0.6f, 0.6f), 0f, Range(rng, -0.6f, 0.6f))).normalized;
                LeafCard(b, rng, at, n, size, leaf * light * Range(rng, 0.9f, 1.1f), q.droop);
            }
            foreach (var (p, d) in tips)
            {
                var outward = (new Vector3(p.x - cc.x, 0f, p.z - cc.z).normalized + up * 0.2f).normalized;
                Card(p + d * card * 0.3f, outward, card * Range(rng, 0.8f, 1.25f));
                Card(p - d * card * 0.4f + Vector3.Cross(d, up).normalized * card * 0.5f, outward, card * Range(rng, 0.6f, 1f));
            }
            // as many cards whatever the crown's size (they scale with it): the same leafiness, and a
            // tile of seven to nine trees stays near the oak's triangle count (CardFill)
            int fill = Mathf.RoundToInt(CardFill * Mathf.Max(200, Mathf.RoundToInt(Mathf.Clamp(q.clumps, 15, 17) * 32f) + 48 - 2 * tips.Count));
            float inner = Mathf.Lerp(0.6f, 0.3f, Mathf.Clamp01(q.core));       // see-through crowns: cards on the shell only
            for (int i = 0; i < fill; i++)
            {
                float u = Mathf.Pow(Range(rng, 0f, 1f), 0.8f);
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float er = Envelope(q.shape, u) * R * Mathf.Sqrt(Range(rng, inner, 1f));
                var at = cc + up * Mathf.Lerp(c0, c1, u) + o * er;
                if (q.shape == 5 && i % 2 == 0) // open, clumped crowns (eucalypts, coral trees): tufts round the twig ends, sky between
                {
                    var tp = tips[rng.Next(tips.Count)].p;
                    at = tp + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.4f, 0.6f), Range(rng, -1f, 1f)) * R * 0.2f;
                    o = new Vector3(at.x - cc.x, 0f, at.z - cc.z).normalized;
                    u = Mathf.InverseLerp(yLo, yHi, at.y);
                }
                // a twig from the nearest twig end, so no card floats
                var near = tips[0].p;
                foreach (var t in tips) if ((t.p - at).sqrMagnitude < (near - at).sqrMagnitude) near = t.p;
                if (i % 6 == 0 && (near - at).sqrMagnitude > 2.25f * card * card) Stick(b, near, at, rb * 0.05f, bark); // (few: many read as cobweb)
                Card(at, (o + up * (u - 0.3f)).normalized, card * Range(rng, 0.7f, 1.3f));
            }
        }

        // A branch forking in two `depth` more times toward the crown's edge; twig ends into `tips`
        static void CardFork(Builder b, System.Random rng, Vector3 from, Vector3 dir, float len, float r, int depth, Color bark,
                             System.Collections.Generic.List<(Vector3 p, Vector3 d)> tips, Vector3 cc, Vector3 up, float c0, float c1, float R, int shape)
        {
            var (u, v) = Across(dir);
            for (int k = 0; k < 2; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var d = (dir * 1.1f + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * 0.8f + up * 0.15f).normalized;
                var to = from + d * len * Range(rng, 0.8f, 1.1f);
                // keep inside the envelope (a little beyond, for a broken edge)
                float uu = Mathf.Clamp01((to.y - cc.y - c0) / Mathf.Max(1e-4f, c1 - c0));
                var flat = new Vector3(to.x - cc.x, 0f, to.z - cc.z);
                float er = Envelope(shape, uu) * R * 1.05f;
                if (flat.magnitude > er && flat.sqrMagnitude > 1e-8f) to = new Vector3(cc.x, to.y, cc.z) + flat.normalized * er;
                if (to.y > cc.y + c1) to.y = cc.y + c1;
                AddLimb(b, from, to, r, r * 0.65f, bark);
                if (depth > 1) CardFork(b, rng, to, d, len * 0.68f, r * 0.62f, depth - 1, bark, tips, cc, up, c0, c1, R, shape);
                else tips.Add((to, d));
            }
        }

        // A leaf-cluster card: a spray of 7 separate small leaves round `at`, spread in the plane facing
        // `n` (some tipped out of it), each a pointed oval of 2 triangles a side, of varied size, so
        // the cluster has a broken, leafy edge with gaps; the undersides darker; alpha 0 = leaf
        // texture in the shader. 28 triangles.
        static void LeafCard(Builder b, System.Random rng, Vector3 at, Vector3 n, float size, Color c, float droop)
        {
            var (u, v) = Across(n);
            const int leaves = 3;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < leaves; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / leaves + Range(rng, -0.25f, 0.25f);
                var d = (u * Mathf.Cos(a) + v * Mathf.Sin(a) + n * Range(rng, -0.25f, 0.35f)).normalized;
                d = (d + Vector3.down * droop * Mathf.Max(0f, 0.3f - d.y)).normalized;
                float l = size * Range(rng, 0.45f, 0.65f);
                var foot = at + d * size * Range(rng, 0.02f, 0.14f);
                var tip = foot + d * l;
                var side = Vector3.Cross(d, n).normalized * l * 0.3f;
                var mid = foot + d * l * 0.45f;
                var ln = (n + Vector3.up * 0.2f).normalized;
                var col = c * Range(rng, 0.85f, 1.15f); col.a = 0f;
                var under = c * 0.6f; under.a = 0f;
                b.AddTri(foot, mid + side, tip, col, foot - ln * l);
                b.AddTri(foot, tip, mid - side, col * 0.94f, foot - ln * l);
                b.AddTri(foot, tip, mid + side, under, foot + ln * l);
                b.AddTri(foot, mid - side, tip, under, foot + ln * l);
            }
        }
    }
}
