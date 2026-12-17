using UnityEngine;

namespace NaturalHistory.World
{
    // Species drawn in more detail than their form's generic shape:
    //   Broom    joint pine (Ephedra): a broom of slender, jointed green stems in upright, arching
    //            tufts from a short woody base, whorls of thinner shoots at the joints, the joints
    //            dark with their tiny scale leaves, and small red fleshy seed cones in pairs
    //   Banyan   a vast, wide crown on heavy limbs, curtains of aerial roots hanging from them, some
    //            grown into pillar trunks that reach the ground and hold the limbs up
    //   Flame    flame tree (Delonix): a very wide, flat umbrella on a short trunk forking low into
    //            long sinuous limbs, feathery green fronds round its edge, masses of scarlet bloom
    //            on top and long dark pods hanging under it
    // Banyans and flame trees grow few to a tile and big (CreatePlantStand: BigTree).
    public static partial class MapFeatureMeshes
    {
        static readonly Color EphedraGreen = new(0.58f, 0.74f, 0.36f);
        static readonly Color EphedraNode  = new(0.36f, 0.30f, 0.20f);
        static readonly Color EphedraCone  = new(0.84f, 0.22f, 0.14f);

        // ---- Thin stems ----

        // A slender stem from `from` to `to` as a three-sided prism (enough at this thickness),
        // its normals round so it shades as a rod. With `joint`, its foot is a dark joint band.
        static void Rod(Builder b, Vector3 from, Vector3 to, float r0, float r1, Color c, Color joint, bool jointed)
        {
            var axis = to - from;
            if (axis.sqrMagnitude < 1e-12f) return;
            var (u, v) = Across(axis.normalized);
            const int sides = 3;
            int Ring(Vector3 at, float r, Color col, int[] into)
            {
                for (int k = 0; k < sides; k++)
                {
                    float a = k * Mathf.PI * 2f / sides;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    into[k] = b.AddVertex(at + d * r, d, col);
                }
                return 0;
            }
            var lo = new int[sides]; var hi = new int[sides];
            var inside = (from + to) * 0.5f;
            if (jointed)
            {
                // the joint: a short dark band, swelling a little, then the green internode
                var mid = Vector3.Lerp(from, to, 0.14f);
                var jl = new int[sides];
                Ring(from, r0 * 1.25f, joint, lo);
                Ring(mid, r0 * 1.05f, joint, jl);
                var jh = new int[sides];
                Ring(mid, r0 * 1.05f, c, jh);
                Ring(to, r1, c, hi);
                for (int k = 0; k < sides; k++)
                {
                    int k1 = (k + 1) % sides;
                    b.AddSharedTri(lo[k], lo[k1], jl[k1], inside); b.AddSharedTri(lo[k], jl[k1], jl[k], inside);
                    b.AddSharedTri(jh[k], jh[k1], hi[k1], inside); b.AddSharedTri(jh[k], hi[k1], hi[k], inside);
                }
                return;
            }
            Ring(from, r0, c, lo);
            Ring(to, r1, c, hi);
            for (int k = 0; k < sides; k++)
            {
                int k1 = (k + 1) % sides;
                b.AddSharedTri(lo[k], lo[k1], hi[k1], inside);
                b.AddSharedTri(lo[k], hi[k1], hi[k], inside);
            }
        }

        // ---- Joint pine ----

        // `r` is the size of the clump (as AddShapedShrub's)
        static void AddJointPine(Builder b, System.Random rng, Vector3 root, float r)
        {
            var green = L(EphedraGreen);
            var node = EphedraNode;
            var wood = Shade(rng, Bark * 1.15f);
            bool female = rng.NextDouble() < 0.6; // (male plants: tiny yellow pollen cones, not drawn)
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            int bases = rng.Next(3, 5), cones = 0;
            for (int i = 0; i < bases; i++)
            {
                // a short, gnarled woody base, leaning out
                float a = a0 + i * Mathf.PI * 2f / bases + Range(rng, -0.4f, 0.4f);
                var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var top = root + outward * r * Range(rng, 0.1f, 0.2f) + Vector3.up * r * Range(rng, 0.06f, 0.14f);
                AddLimb(b, root - Vector3.up * 0.02f * r, top, 0.06f * r, 0.04f * r, wood);
                // and from it a tuft of green stems, the middle ones upright, the outer ones arching out
                for (int k = 0, n = rng.Next(5, 8); k < n; k++)
                {
                    float sa = a + Range(rng, -1.1f, 1.1f);
                    var lean = new Vector3(Mathf.Cos(sa), 0f, Mathf.Sin(sa));
                    float tilt = Range(rng, 0.08f, 0.85f), bend = Range(rng, 0.04f, 0.14f) * (0.5f + tilt * 2f);
                    var dir = (Vector3.up * Mathf.Cos(tilt) + lean * Mathf.Sin(tilt)).normalized;
                    int joints = rng.Next(4, 6);
                    float len = r * Range(rng, 1.05f, 1.55f) / joints, rad = 0.045f * r;
                    var p = top;
                    for (int j = 0; j < joints; j++)
                    {
                        var q = p + dir * len * Range(rng, 0.85f, 1.1f);
                        float r1 = rad * Mathf.Lerp(1f, 0.55f, (j + 1f) / joints);
                        Rod(b, p, q, rad * Mathf.Lerp(1f, 0.55f, j / (float)joints), r1, Vary(rng, green, 0.05f), node, j > 0);
                        // a whorl of thinner shoots at the joint, angled up along the stem
                        if (j > 0 && j < joints - 1 && rng.NextDouble() < 0.6)
                        {
                            var (u, v) = Across(dir);
                            float wa = Range(rng, 0f, Mathf.PI * 2f);
                            for (int w = 0, m = rng.Next(2, 4); w < m; w++)
                            {
                                float ang = wa + w * Mathf.PI * 2f / m;
                                var sd = (dir * 1.6f + (u * Mathf.Cos(ang) + v * Mathf.Sin(ang))).normalized;
                                var tip = p + sd * len * Range(rng, 0.9f, 1.5f);
                                Rod(b, p, tip, r1 * 0.75f, r1 * 0.35f, Vary(rng, green * 1.06f, 0.05f), node, true);
                            }
                        }
                        // the female's fleshy red seed cones, in pairs at a joint
                        if (female && j > 0 && cones < 9 && rng.NextDouble() < 0.18)
                        {
                            var (u, _) = Across(dir);
                            for (int c = -1; c <= 1; c += 2)
                                AddGem(b, p + (u * c + dir * 0.6f).normalized * 0.05f * r, new Vector3(0.032f, 0.045f, 0.032f) * r,
                                       EphedraCone * Range(rng, 0.9f, 1.08f), (u * c * 0.6f + dir).normalized);
                            cones++;
                        }
                        dir = (dir + lean * bend).normalized; // arching out as it grows
                        p = q;
                    }
                }
            }
        }

        // ---- Big spreading trees ----

        static readonly Color FigBark   = new(0.56f, 0.52f, 0.44f);
        static readonly Color AerialRoot = new(0.60f, 0.50f, 0.38f);
        static readonly Color FigLeaf   = new(0.22f, 0.44f, 0.16f);
        static readonly Color FlameLeaf = new(0.34f, 0.56f, 0.22f);
        static readonly Color FlameRed  = new(0.90f, 0.20f, 0.10f);

        // Trees grown few to a tile and big, each built in more detail (CreatePlantStand)
        static bool BigTree(PlantDefinition p) => p.form == "Broadleaf" && p.shape is "Banyan" or "Flame" or "BrazilNut" or "Kapok" or "Meranti" or "KapokSeed" or "Bombax" || CardCrown(p); // (CardCrown: PlantShapesSpecies.cs)

        // A limb from `from` reaching out along `dir` (horizontal) by `reach`, rising `rise`, in
        // `segs` bends, sagging or lifting a little between them: the points along it
        static Vector3[] Bough(System.Random rng, Vector3 from, Vector3 dir, float reach, float rise, int segs, float wander)
        {
            var pts = new Vector3[segs + 1];
            pts[0] = from;
            var side = Vector3.Cross(Vector3.up, dir);
            for (int k = 1; k <= segs; k++)
            {
                float t = k / (float)segs;
                pts[k] = from + dir * reach * t + Vector3.up * rise * Mathf.Sin(t * Mathf.PI * 0.5f)
                       + side * reach * wander * Mathf.Sin(t * 3.1f + k) + Vector3.up * Range(rng, -0.04f, 0.04f) * reach;
            }
            return pts;
        }

        // Banyan: a vast, wide crown held out on heavy limbs from a fluted trunk; curtains of thin
        // aerial roots hang from the limbs, and some have thickened into pillar trunks standing on
        // the ground, so the tree walks outward. `s` ≈ cell size × the species' size.
        static void AddBanyan(Builder b, System.Random rng, Vector3 root, float s)
        {
            var bark = Shade(rng, FigBark);
            var leaf = L(Color.Lerp(FigLeaf, LeafLight, Range(rng, 0f, 0.25f)));
            var up = Vector3.up;
            float h = s * Range(rng, 0.5f, 0.58f), R = s * Range(rng, 0.32f, 0.38f);
            float fork = 0.42f * h;
            // the trunk: several stems fused into one fluted column, flaring at the foot
            for (int i = 0, n = rng.Next(4, 6); i < n; i++)
            {
                float a = i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                AddLimb(b, root + o * 0.05f * s - up * 0.01f * s, root + o * 0.018f * s + up * fork, 0.026f * s, 0.022f * s, bark * Range(rng, 0.92f, 1.06f));
            }
            Buttresses(b, rng, root, 0.08f * s, 0.07f * h, 0.018f * s, bark);
            // the limbs, spreading nearly level, each forking once toward its end
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            int limbs = rng.Next(6, 9);
            var hang = new System.Collections.Generic.List<Vector3>();  // where roots hang from
            var cover = new System.Collections.Generic.List<Vector3>(); // and the clumps over the outer limbs
            for (int i = 0; i < limbs; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / limbs + Range(rng, -0.2f, 0.2f);
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float reach = R * Range(rng, 0.7f, 0.95f);
                var pts = Bough(rng, root + up * fork * Range(rng, 0.92f, 1.08f), dir, reach, h * Range(rng, 0.12f, 0.22f), 3, 0.08f);
                for (int k = 0; k < pts.Length - 1; k++)
                {
                    float t0 = k / 3f, t1 = (k + 1) / 3f;
                    AddLimb(b, pts[k], pts[k + 1], Mathf.Lerp(0.022f, 0.007f, t0) * s, Mathf.Lerp(0.022f, 0.007f, t1) * s, bark);
                    hang.Add(Vector3.Lerp(pts[k], pts[k + 1], 0.5f));
                    if (k > 0) cover.Add(hang[hang.Count - 1]);
                }
                var end = pts[pts.Length - 1];
                for (int k = -1; k <= 1; k += 2) // a fork into two twigs under the crown's rim
                {
                    var twig = end + (dir + Vector3.Cross(up, dir) * k * 0.7f).normalized * R * 0.2f + up * h * 0.08f;
                    AddLimb(b, end, twig, 0.007f * s, 0.004f * s, bark);
                    hang.Add(Vector3.Lerp(end, twig, 0.5f));
                    cover.Add(twig);
                }
                hang.Add(end);
            }
            // the crown: a broad, low dome of clumps over the limbs, lighter on top
            var c = root + up * (fork + h * 0.26f);
            var radii = new Vector3(R * 1.1f, h * 0.2f, R * 1.1f);
            AddBlob(b, rng, c, R * 0.6f, 0.45f, 1, leaf * 0.85f);
            foreach (var at in cover) // a clump over the outer limbs and twigs, so none shows bare at the rim
                AddBlob(b, rng, at + up * h * Range(rng, 0.08f, 0.14f), R * Range(rng, 0.2f, 0.26f), 0.6f, 1, leaf * Range(rng, 0.9f, 1.04f));
            for (int i = 0, n = rng.Next(9, 13); i < n; i++) // and the dome over them, lighter on top
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), y = Range(rng, 0f, 1f), k = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y)) * Range(rng, 0.4f, 0.9f);
                var p = c + Vector3.Scale(new Vector3(Mathf.Cos(a) * k, y, Mathf.Sin(a) * k), radii) * 0.85f;
                AddBlob(b, rng, p, R * Range(rng, 0.22f, 0.3f), 0.65f, 1, leaf * (1f + 0.14f * y) * Range(rng, 0.92f, 1.05f));
            }
            // aerial roots: thin cords hanging from the limbs, some short, some down to the ground,
            // in curtains; and a few grown into pillar trunks that stand on the ground
            var cord = Shade(rng, AerialRoot);
            int pillars = rng.Next(5, 9), cords = rng.Next(36, 50);
            var at0 = hang[0];
            for (int i = 0; i < pillars + cords; i++)
            {
                bool pillar = i < pillars;
                if (pillar || (i - pillars) % 3 == 0) at0 = hang[rng.Next(hang.Count)]; // cords hang in bunches of three
                var top = at0 + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.02f * s;
                if (pillar)
                {
                    var foot = new Vector3(top.x, root.y - 0.01f * s, top.z) + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.015f * s;
                    var mid = Vector3.Lerp(top, foot, 0.5f) + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.008f * s;
                    float r = Range(rng, 0.008f, 0.014f) * s;
                    AddLimb(b, top, mid, r * 0.8f, r, bark * 1.05f);
                    AddLimb(b, mid, foot, r, r * 1.3f, bark * 1.05f);
                    AddLimb(b, foot + up * 0.03f * h, foot + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.02f * s, r * 0.7f, r * 0.4f, bark); // a prop at its foot
                    continue;
                }
                bool ground = rng.NextDouble() < 0.4;
                float len = ground ? top.y - root.y : (top.y - root.y) * Range(rng, 0.25f, 0.7f);
                var sway = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.012f * s;
                var m1 = top + Vector3.down * len * 0.5f + sway;
                var end = top + Vector3.down * len + sway * 0.4f;
                float rr = Range(rng, 0.0035f, 0.0055f) * s;
                Rod(b, top, m1, rr, rr * 0.9f, cord * Range(rng, 0.9f, 1.1f), cord, false);
                Rod(b, m1, end, rr * 0.9f, ground ? rr : rr * 0.5f, cord * Range(rng, 0.95f, 1.15f), cord, false);
            }
        }

        // Flame tree (Delonix regia): a short trunk forking low into long, sinuous limbs that spread
        // out and up to a very wide, flat umbrella of feathery leaves, its top heaped with scarlet
        // flowers (the species' crown colour) and long dark pods hanging under it.
        static void AddFlameTree(Builder b, System.Random rng, Vector3 root, float s)
        {
            var bark = Shade(rng, PlaneBark * 0.85f);
            var leaf = L(Color.Lerp(FlameLeaf, LeafLight, Range(rng, 0f, 0.3f)));
            var bloom = hasCrown ? crownColor : FlameRed;
            var up = Vector3.up;
            float h = s * Range(rng, 0.5f, 0.58f), R = s * Range(rng, 0.36f, 0.42f);
            float fork = h * Range(rng, 0.2f, 0.3f), canopy = h * 0.84f;
            Trunk(b, root, root + up * fork, 0.034f * s, 0.028f * s, bark);
            Buttresses(b, rng, root, 0.05f * s, 0.06f * h, 0.012f * s, bark);
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var tips = new System.Collections.Generic.List<Vector3>();
            for (int i = 0, n = rng.Next(4, 6); i < n; i++)
            {
                float a = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.25f, 0.25f);
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = root + up * fork;
                var pts = Bough(rng, from, dir, R * Range(rng, 0.6f, 0.78f), canopy - fork - h * Range(rng, 0.02f, 0.08f), 3, 0.12f);
                for (int k = 0; k < pts.Length - 1; k++)
                    AddLimb(b, pts[k], pts[k + 1], Mathf.Lerp(0.02f, 0.008f, k / 3f) * s, Mathf.Lerp(0.02f, 0.008f, (k + 1) / 3f) * s, bark);
                var end = pts[pts.Length - 1];
                tips.Add(end);
                for (int k = -1; k <= 1; k += 2) // forking into the canopy
                {
                    var twig = end + (dir * 0.8f + Vector3.Cross(up, dir) * k).normalized * R * Range(rng, 0.18f, 0.28f) + up * h * 0.05f;
                    AddLimb(b, end, twig, 0.007f * s, 0.004f * s, bark);
                    tips.Add(twig);
                }
            }
            // the umbrella: a wide, thin layer of feathery foliage, flat on top and fraying at the rim
            var c = root + up * (canopy + h * 0.06f);
            AddBlob(b, rng, c, R * 0.6f, 0.25f, 1, leaf * 0.85f);
            for (int i = 0, n = rng.Next(24, 30); i < n; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0.05f, 1f)) * R * 0.95f;
                var p = c + new Vector3(Mathf.Cos(a) * d, Range(rng, -0.03f, 0.04f) * h - 0.05f * h * (d / R) * (d / R), Mathf.Sin(a) * d);
                AddBlob(b, rng, p, R * Range(rng, 0.17f, 0.24f), 0.38f, 1, leaf * Range(rng, 0.9f, 1.06f));
            }
            for (int i = 0, n = rng.Next(16, 22); i < n; i++) // fern-like fronds splaying out round the rim
            {
                float a = i * Mathf.PI * 2f / n + Range(rng, -0.12f, 0.12f);
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                AddFrond(b, c + dir * R * Range(rng, 0.8f, 0.95f) - up * h * 0.04f, dir, R * Range(rng, 0.28f, 0.38f), h * 0.02f, h * 0.08f,
                         R * 0.08f, leaf * Range(rng, 0.95f, 1.1f), FrondCut.Pinnate);
            }
            // the bloom: scarlet masses heaped over the top, a few bright sprays among them
            for (int i = 0, n = rng.Next(26, 34); i < n; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * R * 0.9f;
                var p = c + new Vector3(Mathf.Cos(a) * d, h * (0.07f - 0.06f * (d / R) * (d / R)), Mathf.Sin(a) * d);
                AddBlob(b, rng, p, R * Range(rng, 0.12f, 0.19f), 0.5f, 1, bloom * Range(rng, 0.88f, 1.08f));
            }
            Dots(b, rng, c + up * h * 0.06f, new Vector3(R * 0.85f, h * 0.05f, R * 0.85f), rng.Next(10, 16), R * 0.05f, Color.Lerp(bloom, new Color(1f, 0.6f, 0.2f), 0.45f));
            // the pods: long, flat, dark and woody, hanging in numbers under the crown
            var pod = new Color(0.30f, 0.20f, 0.13f);
            for (int i = 0, n = rng.Next(14, 20); i < n; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.45f, 0.95f) * R;
                var top = c + new Vector3(Mathf.Cos(a) * d, -h * (0.04f + 0.06f * (d / R) * (d / R)), Mathf.Sin(a) * d);
                var swing = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.025f * s;
                float len = Range(rng, 0.07f, 0.11f) * s;
                var mid = top + Vector3.down * len * 0.5f + swing;
                Rod(b, top, mid, 0.006f * s, 0.007f * s, pod * Range(rng, 0.85f, 1.15f), pod, false);
                Rod(b, mid, mid + Vector3.down * len * 0.5f + swing * 1.4f, 0.007f * s, 0.004f * s, pod * Range(rng, 0.85f, 1.15f), pod, false);
            }
            // painted here, so the foliage stays green under the bloom
            hasCrown = false;
        }
    }
}
