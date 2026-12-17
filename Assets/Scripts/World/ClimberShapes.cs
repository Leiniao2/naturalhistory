using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Climbers (plants.json layer "climber", form "Liana"): lianas, vines and stranglers grown on a
    // tree of a forest stand after it is built, measured from its mesh (height, crown rim, trunk), so
    // they fit any host form. All are built the grape's (Curtain's) way: real leaves along every
    // stretch of stem, strands that hang in steps with a pair of leaves at each, and leaves laid on
    // the host crown's own surface. One look per `shape`:
    //   Twining    leafy stems twining up the trunk, a patch of leaves over the crown, loops slung
    //              from its edge and leafy strands hanging (lianas, climbing ferns, wisteria,
    //              passionflower, gigantopterids)
    //   Climbing   the trunk sheathed in leaves pressed to the bark, spilling into the lower crown
    //              and hanging in short tails (ivy, pepper)
    //   BigLeaf    a thick stem zigzagging up the trunk with big split leaves on long stalks, aerial
    //              roots dropping from it (monstera, philodendron)
    //   Curtain    a blanket over the crown and leafy drapes hanging from its rim (kudzu, grape,
    //              clematis, bougainvillea)
    //   Strangler  a lattice of roots fusing down the trunk and a dark, glossy crown of its own on
    //              top (strangler fig)
    //   Scrambling stems leaning into the crown with fronds all along them, sprawling over its top
    //              and hanging over its edge (Carboniferous seed ferns)
    //   Rattan     jointed canes through the crown with fronds along them, a crown of fronds above
    //              it and whip-like tendrils arching out
    public static partial class MapFeatureMeshes
    {
        static readonly Color VineStem   = new(0.40f, 0.34f, 0.20f);
        static readonly Color VineLeaf   = new(0.28f, 0.50f, 0.18f);
        static readonly Color VineDark   = new(0.17f, 0.36f, 0.15f);
        static readonly Color RattanLeaf = new(0.36f, 0.54f, 0.22f);

        // Grows `plant` on the tree built from vertex `host` on (rooted at `root`, scale `s`)
        static void AddClimber(Builder b, System.Random rng, Vector3 root, int host, float s, PlantDefinition plant)
        {
            // the host's height, the reach of its crown and the girth of its trunk
            float top = root.y;
            for (int i = host; i < b.VertexCount; i++) top = Mathf.Max(top, b.Vertex(i).y);
            float h = top - root.y;
            if (h < 0.05f * s) return;
            float rim = 0f, trunk = 0f;
            for (int i = host; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i);
                float y = (v.y - root.y) / h, d = new Vector2(v.x - root.x, v.z - root.z).magnitude;
                if (y > 0.5f) rim = Mathf.Max(rim, d);
                else if (y > 0.15f && y < 0.3f && !IsGreen(b.VertexColor(i))) trunk = Mathf.Max(trunk, d);
            }
            rim   = Mathf.Clamp(rim, 0.08f * s, 0.4f * s);
            trunk = trunk > 0f ? Mathf.Clamp(trunk, 0.015f * s, 0.07f * s) : 0.035f * s;
            float crownBase = root.y + 0.55f * h;
            // the outside of the host's crown, so leaves and strands sit on it whatever its shape
            crownSkin.Clear();
            for (int i = host; i < b.VertexCount; i += 3)
            {
                var v = b.Vertex(i);
                if (v.y < crownBase || b.Normal(i).y < -0.35f) continue;
                if (new Vector2(v.x - root.x, v.z - root.z).magnitude > rim * 0.45f) crownSkin.Add(i);
            }

            int from = b.VertexCount;
            leafTint = plant.Tint;
            hasCrown = TryColor(plant.crown, out crownColor);
            var leaf = L(VineLeaf);
            var stem = Shade(rng, VineStem);
            var up   = Vector3.up;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            Vector3 Around(float a, float r, float y) => new(root.x + Mathf.Cos(a) * r, y, root.z + Mathf.Sin(a) * r);

            if (!AddSpeciesClimber(b, rng, root, h, top, rim, trunk, crownBase, s, plant, a0)) switch (plant.shape) // species with their own habit, leaves, flowers and fruit first (PlantShapesSpecies.cs)
            {
                case "Climbing":
                {
                    // ivy, pepper: the trunk sheathed in leaves pressed flat to the bark, on two or
                    // three stems winding up it, spilling over into the lower crown and hanging in
                    // short tails from its underside
                    var dark = L(VineDark);
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                        LeafyHelix(b, rng, root, trunk * 1.08f, root.y + 0.01f * h, crownBase + 0.05f * h, Range(rng, 1.6f, 2.6f), a0 + i * Mathf.PI * 2f / n,
                                    0.005f * s, stem, Color.Lerp(leaf, dark, Range(rng, 0.2f, 0.6f)), 0.032f * s, 2, LeafCut.Ovate, pressed: true);
                    CrownLeaves(b, rng, root, crownBase, top, rim, rng.Next(18, 26), s, dark, Range(rng, 0f, 6.3f), Mathf.PI * 1.2f, -0.3f, 0.3f, 0.024f, LeafCut.Ovate);
                    for (int i = 0, n = rng.Next(3, 5); i < n; i++)
                    {
                        var (a, d, y) = CrownEdge(b, rng, root, a0 + Range(rng, 0f, Mathf.PI * 2f), rim * Range(rng, 0.45f, 0.8f), crownBase + 0.05f * h);
                        VineStrand(b, rng, root, a, d, y, Range(rng, 0.08f, 0.2f) * h, s, stem, dark, 0.024f, LeafCut.Ovate);
                    }
                    break;
                }
                case "BigLeaf":
                {
                    // monstera, philodendron: a thick stem zigzagging up the trunk, holding out big
                    // split leaves on long stalks (bigger toward the light), and aerial roots
                    // dropping from it to the ground
                    var dark = L(VineDark);
                    var cord = Shade(rng, new Color(0.45f, 0.36f, 0.24f));
                    int n = rng.Next(7, 10);
                    var prev = Around(a0, trunk * 1.15f, root.y);
                    for (int i = 0; i < n; i++)
                    {
                        float t = (i + 1f) / n, a = a0 + t * Mathf.PI * 1.6f + (i % 2 == 0 ? 0.35f : -0.35f);
                        var node = Around(a, trunk * 1.15f, Mathf.Lerp(root.y + 0.08f * h, crownBase + 0.05f * h, t));
                        AddLimb(b, prev, node, 0.011f * s, 0.01f * s, stem);
                        var outward = new Vector3(node.x - root.x, 0f, node.z - root.z).normalized;
                        var side = Vector3.Cross(Vector3.up, outward);
                        var dir = (outward + side * Range(rng, -0.7f, 0.7f) + Vector3.up * Range(rng, 0.2f, 0.6f)).normalized;
                        float size = Mathf.Lerp(0.07f, 0.11f, t) * s * Range(rng, 0.9f, 1.1f);
                        var stalkEnd = node + dir * size * 0.9f;
                        AddLimb(b, node, stalkEnd, 0.004f * s, 0.003f * s, Vary(rng, leaf, 0.08f));
                        SplitLeaf(b, rng, stalkEnd, (new Vector3(dir.x, 0f, dir.z).normalized + Vector3.down * 0.35f).normalized, size, Color.Lerp(dark, leaf, Range(rng, 0f, 0.35f)));
                        if (i % 2 == 1 && i < n - 1) // an aerial root dropping to the ground
                        {
                            var foot = new Vector3(node.x, root.y - 0.01f, node.z) + outward * Range(rng, 0.01f, 0.03f) * s;
                            var mid = Vector3.Lerp(node, foot, 0.5f) + outward * 0.01f * s;
                            Rod(b, node, mid, 0.0035f * s, 0.003f * s, cord, cord, false);
                            Rod(b, mid, foot, 0.003f * s, 0.003f * s, cord * 1.05f, cord, false);
                        }
                        prev = node;
                    }
                    break;
                }
                case "Curtain":
                {
                    // a blanket of leaves laid over the outside of the crown, each pointing out and a
                    // little down, and leafy strands hanging from its rim (kudzu, grape, clematis)
                    var c = new Vector3(root.x, (crownBase + top) * 0.5f, root.z);
                    var radii = new Vector3(rim, (top - crownBase) * 0.55f, rim);
                    for (int i = 0, n = rng.Next(70, 100); i < n; i++)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f), y = Range(rng, -0.15f, 0.95f), k = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
                        var dir = new Vector3(Mathf.Cos(a) * k, y, Mathf.Sin(a) * k);
                        var at = c + Vector3.Scale(dir, radii) * Range(rng, 0.98f, 1.08f);
                        var point = (new Vector3(dir.x, 0f, dir.z).normalized * 0.8f + Vector3.down * 0.5f + Vector3.up * Mathf.Max(0f, y) * 0.9f).normalized;
                        Blade(b, at, point, Range(rng, 0.03f, 0.042f) * s, Range(rng, 0.016f, 0.022f) * s, 0.006f * s, Vary(rng, leaf, 0.1f));
                    }
                    for (int i = 0, n = rng.Next(5, 9); i < n; i++) // strands hanging from the rim
                    {
                        float a = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                        float y0 = c.y - radii.y * 0.1f, y1 = Mathf.Max(root.y + 0.08f * h, crownBase - Range(rng, 0.15f, 0.45f) * h);
                        var prev = Around(a, rim * 0.97f, y0);
                        int steps = Mathf.Max(2, Mathf.RoundToInt((y0 - y1) / (0.03f * s)));
                        for (int k = 1; k <= steps; k++)
                        {
                            float t = k / (float)steps;
                            var p = Around(a + Mathf.Sin(t * 3f + a) * 0.06f, rim * Mathf.Lerp(0.97f, 0.9f, t), Mathf.Lerp(y0, y1, t));
                            AddLimb(b, prev, p, 0.0025f * s, 0.002f * s, stem);
                            var outward = new Vector3(p.x - root.x, 0f, p.z - root.z).normalized;
                            var side = Vector3.Cross(Vector3.up, outward);
                            float leafLen = Mathf.Lerp(0.034f, 0.024f, t) * s;
                            Blade(b, p, (outward + side * 0.8f + Vector3.down * 0.4f).normalized, leafLen, leafLen * 0.55f, 0.004f * s, Vary(rng, leaf, 0.1f));
                            Blade(b, p, (outward - side * 0.8f + Vector3.down * 0.4f).normalized, leafLen, leafLen * 0.55f, 0.004f * s, Vary(rng, leaf, 0.1f));
                            prev = p;
                        }
                    }
                    break;
                }
                case "Strangler":
                {
                    // strangler fig: roots wrapping down the host from a crown of its own, crossing
                    // and fusing into a lattice round the trunk and flaring at the foot; its own
                    // dense, dark, glossy crown sits on top of the host's
                    var bark = Shade(rng, PlaneBark);
                    var dark = L(VineDark);
                    int n = rng.Next(7, 10);
                    var roots = new Vector3[n, 7];
                    for (int i = 0; i < n; i++)
                    {
                        float a = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.2f, 0.2f), turn = Range(rng, 0.4f, 1.1f) * (i % 2 == 0 ? 1f : -1f);
                        for (int k = 0; k < 7; k++)
                        {
                            float t = k / 6f;
                            roots[i, k] = Around(a + turn * t + Mathf.Sin(t * 5f + i) * 0.12f, trunk * Mathf.Lerp(1.1f, 2.1f, t * t * t), Mathf.Lerp(crownBase + 0.04f * h, root.y - 0.01f, t));
                            if (k > 0) AddLimb(b, roots[i, k - 1], roots[i, k], Mathf.Lerp(0.004f, 0.009f, t) * s, Mathf.Lerp(0.005f, 0.01f, t) * s, bark);
                        }
                    }
                    for (int i = 0; i < n; i++) // the lattice: roots meeting and fusing with their neighbours
                        for (int k = 1; k < 6; k++)
                            if (rng.NextDouble() < 0.45)
                                AddLimb(b, roots[i, k], roots[(i + 1) % n, k + (rng.NextDouble() < 0.5 ? 0 : 1)], 0.005f * s, 0.005f * s, bark);
                    var crown = new Vector3(root.x, top - 0.03f * h, root.z);
                    AddCrown(b, rng, crown, new Vector3(rim * 0.75f, 0.11f * s, rim * 0.75f), 9, 0.06f * s, dark);
                    for (int i = 0, m = rng.Next(28, 36); i < m; i++) // glossy leaves round its edge
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f), y = Range(rng, -0.2f, 0.9f), k = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
                        var d = new Vector3(Mathf.Cos(a) * k, y, Mathf.Sin(a) * k);
                        var at = crown + Vector3.Scale(d, new Vector3(rim * 0.78f, 0.12f * s, rim * 0.78f));
                        Blade(b, at, (new Vector3(d.x, 0f, d.z).normalized + Vector3.up * Mathf.Max(0f, y) * 0.6f + Vector3.down * 0.3f).normalized,
                              Range(rng, 0.03f, 0.04f) * s, 0.016f * s, 0.006f * s, Vary(rng, dark, 0.1f), LeafCut.Ovate);
                    }
                    break;
                }
                case "Scrambling":
                {
                    // Carboniferous seed ferns: thin stems leaning up into the crown with fronds all
                    // along them, then sprawling over its top and hanging over its edge, the frond
                    // tips hooking on
                    var fern = L(FernGreen) * Range(rng, 0.95f, 1.1f);
                    for (int i = 0, n = rng.Next(3, 6); i < n; i++)
                    {
                        float a = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                        var foot = Around(a, trunk * Range(rng, 1.8f, 2.8f), root.y - 0.01f);
                        var edge = Around(a + Range(rng, -0.4f, 0.4f), rim * Range(rng, 0.7f, 0.9f), Mathf.Lerp(crownBase, top, Range(rng, 0.35f, 0.6f)));
                        var mid = Vector3.Lerp(foot, edge, 0.5f) + new Vector3(foot.x - root.x, 0f, foot.z - root.z).normalized * 0.03f * s;
                        AddLimb(b, foot, mid, 0.007f * s, 0.006f * s, stem);
                        AddLimb(b, mid, edge, 0.006f * s, 0.004f * s, stem);
                        for (int k = 1; k <= 4; k++) // fronds along the stem
                        {
                            var at = k <= 2 ? Vector3.Lerp(foot, mid, 0.35f + k * 0.3f) : Vector3.Lerp(mid, edge, (k - 2) * 0.45f);
                            var outward = new Vector3(at.x - root.x, 0f, at.z - root.z).normalized;
                            var side = Vector3.Cross(Vector3.up, outward) * (k % 2 == 0 ? 1f : -1f);
                            AddFrond(b, at, (outward + side * 0.8f).normalized, Range(rng, 0.08f, 0.11f) * s, 0.01f * s, 0.035f * s, 0.026f * s, fern * Range(rng, 0.9f, 1.08f), FrondCut.Pinnate);
                        }
                        AddFrondRosette(b, rng, edge, rng.Next(4, 6), 0.12f * s, 0.01f * s, 0.06f * s, 0.028f * s, fern, FrondCut.Pinnate);
                    }
                    for (int i = 0, n = rng.Next(5, 8); i < n; i++) // fronds sprawled over the top of the crown
                        if (SkinPoint(b, rng, root, a0 + Range(rng, 0f, Mathf.PI * 2f), 0.8f, out var on, out var nn))
                            AddFrond(b, on + nn * 0.005f * s, new Vector3(on.x - root.x + Range(rng, -0.05f, 0.05f), 0f, on.z - root.z).normalized,
                                     Range(rng, 0.1f, 0.13f) * s, 0.01f * s, 0.03f * s, 0.028f * s, fern * Range(rng, 0.92f, 1.1f), FrondCut.Pinnate);
                    for (int i = 0, n = rng.Next(5, 8); i < n; i++) // fronds draped over the rim, hanging
                    {
                        var (a, d, y) = CrownEdge(b, rng, root, a0 + Range(rng, 0f, Mathf.PI * 2f), rim * 0.92f, Mathf.Lerp(crownBase, top, 0.4f));
                        var at = Around(a, d, y);
                        var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                        AddFrond(b, at, outward, Range(rng, 0.1f, 0.13f) * s, 0f, 0.1f * s, 0.026f * s, fern * Range(rng, 0.88f, 1.05f), FrondCut.Pinnate);
                    }
                    break;
                }
                case "Rattan":
                {
                    // climbing palm: two or three thin stems ringed with leaf-sheath scars, climbing
                    // through the crown with feathery fronds along their upper part, a crown of fronds
                    // standing out above the host, and long whip-like hooked tendrils arching out
                    var palm = L(RattanLeaf);
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                    {
                        float a = a0 + i * Mathf.PI * 2f / n;
                        var foot = Around(a, trunk * 2.2f, root.y - 0.01f);
                        var edge = Around(a + Range(rng, -0.4f, 0.4f), rim * 0.8f, top + 0.06f * h);
                        var prev = foot;
                        for (int k = 1; k <= 6; k++) // a cane in joints
                        {
                            float t = k / 6f;
                            var p = Vector3.Lerp(foot, edge, t) + new Vector3(foot.x - root.x, 0f, foot.z - root.z).normalized * Mathf.Sin(t * Mathf.PI) * 0.03f * s;
                            Rod(b, prev, p, 0.006f * s, 0.0055f * s, stem, stem * 0.7f, true);
                            if (k >= 3 && k < 6) // fronds along the upper cane
                            {
                                var outward = new Vector3(p.x - root.x, 0f, p.z - root.z).normalized;
                                var side = Vector3.Cross(Vector3.up, outward) * (k % 2 == 0 ? 1f : -1f);
                                AddFrond(b, p, (outward + side).normalized, 0.14f * s, 0.02f * s, 0.06f * s, 0.016f * s, palm * Range(rng, 0.9f, 1.08f), FrondCut.Pinnate);
                            }
                            prev = p;
                        }
                        AddFrondRosette(b, rng, edge + Vector3.up * 0.03f * h, rng.Next(5, 8), 0.14f * s, 0.05f * s, 0.06f * s, 0.012f * s, palm, FrondCut.Pinnate);
                        for (int k = 0; k < 2; k++) // whips (cirri) arching out beyond the crown
                        {
                            float wa = a + Range(rng, -0.8f, 0.8f);
                            var dir = new Vector3(Mathf.Cos(wa), 0f, Mathf.Sin(wa));
                            var w0 = edge;
                            for (int j = 1; j <= 4; j++)
                            {
                                float t = j / 4f;
                                var w1 = edge + dir * 0.22f * s * t + Vector3.up * (0.06f * Mathf.Sin(t * Mathf.PI * 0.8f) - 0.05f * t * t) * s;
                                Rod(b, w0, w1, 0.0035f * s, 0.0025f * s, palm * 0.85f, palm, false);
                                w0 = w1;
                            }
                        }
                    }
                    break;
                }
                default: // "Twining"
                {
                    // lianas, wisteria, climbing ferns: stems twining up the trunk with a leaf at
                    // every turn, a patch of leaves over the crown where they reach the light,
                    // loops slung between its limbs and leafy strands hanging from its edge
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                        LeafyHelix(b, rng, root, trunk * 1.1f, root.y, crownBase, Range(rng, 2f, 3f), a0 + i * Mathf.PI * 2f / n,
                                   0.007f * s, stem, leaf, 0.03f * s, 1, LeafCut.Ovate, pressed: false);
                    float face = Range(rng, 0f, 6.3f);
                    CrownLeaves(b, rng, root, crownBase, top, rim, rng.Next(26, 36), s, leaf, face, Mathf.PI * 1.1f, 0.1f, 0.95f, 0.034f, LeafCut.Ovate);
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++) // loops (swags) slung from the crown's edge
                    {
                        var (a, d, y) = CrownEdge(b, rng, root, face + Range(rng, -1.5f, 1.5f), rim * 0.9f, crownBase + 0.05f * h);
                        float span = Range(rng, 0.5f, 0.9f), r1 = Mathf.Min(d, rim * 0.9f);
                        var p0 = Around(a, r1, Mathf.Min(y, crownBase + 0.1f * h));
                        var p1 = Around(a + span, r1, crownBase + Range(rng, 0f, 0.1f) * h);
                        float sag = Range(rng, 0.12f, 0.25f) * h;
                        var prev = p0;
                        for (int k = 1; k <= 6; k++)
                        {
                            float t = k / 6f;
                            var p = Around(a + span * t, r1 * Mathf.Lerp(1f, 1.12f, Mathf.Sin(t * Mathf.PI)), Mathf.Lerp(p0.y, p1.y, t) - sag * Mathf.Sin(t * Mathf.PI));
                            AddLimb(b, prev, p, 0.005f * s, 0.005f * s, stem);
                            if (k % 2 == 1) Blade(b, p, (new Vector3(p.x - root.x, 0f, p.z - root.z).normalized + Vector3.down * 0.5f).normalized,
                                                  0.03f * s, 0.017f * s, 0.005f * s, Vary(rng, leaf, 0.1f), LeafCut.Ovate);
                            prev = p;
                        }
                    }
                    for (int i = 0, n = rng.Next(4, 7); i < n; i++) // strands hanging from the rim
                    {
                        var (a, d, y) = CrownEdge(b, rng, root, face + Range(rng, -2f, 2f), rim * Range(rng, 0.8f, 0.97f), Mathf.Lerp(crownBase, top, Range(rng, 0.15f, 0.4f)));
                        VineStrand(b, rng, root, a, d, y, Range(rng, 0.2f, 0.4f) * h, s, stem, leaf, 0.03f, LeafCut.Ovate);
                    }
                    break;
                }
            }
            ApplyAccent(b, from, plant); // the species' own look (PlantLooks.cs)
            PaintCrown(b, from);
            ApplyShape(b, rng, from, root, plant, posed: false);
            if (!CanopyDrawsOwn.Contains(plant.id)) AddFruitAndBlossom(b, rng, from, s, plant); // (after the shape, so the fruit isn't stretched with it; species that draw their own skip it)
            hasCrown = false;
            leafTint = Color.white;
        }

        static bool IsGreen(Color c) => c.g > c.r * 1.02f && c.g > c.b * 0.95f;

        // ---- The grape's recipe, for every climber: real leaves (Blade: shaped, both sides drawn) all
        // along every stretch of stem, stems that hang in steps and sway, and leaves laid over the
        // crown pointing out and down, instead of a few leaf blobs on sparse stems ----

        // The host crown's outer leaf corners (AddClimber), and the one nearest a wanted direction:
        // azimuth `a`, height on the crown's sphere `y` (-1 under .. 1 on top)
        static readonly List<int> crownSkin = new();

        static bool SkinPoint(Builder b, System.Random rng, Vector3 root, float a, float y, out Vector3 at, out Vector3 n)
        {
            at = n = default;
            if (crownSkin.Count == 0) return false;
            var want = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            float best = float.MinValue;
            for (int k = 0; k < 16; k++) // the best of a few picks: close in direction and slope
            {
                int i = crownSkin[rng.Next(crownSkin.Count)];
                var v = b.Vertex(i); var nn = b.Normal(i);
                var flat = new Vector3(v.x - root.x, 0f, v.z - root.z).normalized;
                float score = Vector3.Dot(flat, want) - Mathf.Abs(nn.y - y) * 0.5f;
                if (score > best) { best = score; at = v; n = nn; }
            }
            return best > -0.2f;
        }

        // Where a strand can hang from the crown's edge near azimuth a: its angle, distance out and
        // height, on the host's leaves if they're there (else at d, y as given)
        static (float a, float d, float y) CrownEdge(Builder b, System.Random rng, Vector3 root, float a, float d, float y)
        {
            if (!SkinPoint(b, rng, root, a, -0.1f, out var at, out _)) return (a, d, y);
            return (Mathf.Atan2(at.z - root.z, at.x - root.x), new Vector2(at.x - root.x, at.z - root.z).magnitude * 0.97f, at.y);
        }

        // A stem winding `turns` times round a trunk of radius r from y0 up to y1, with `perStep`
        // leaves at every step: pressed flat to the bark and pointing up (ivy), or standing out
        static void LeafyHelix(Builder b, System.Random rng, Vector3 root, float r, float y0, float y1, float turns, float phase,
                               float thick, Color stem, Color leaf, float leafLen, int perStep, LeafCut cut, bool pressed)
        {
            int n = Mathf.Max(6, Mathf.RoundToInt(turns * 8f));
            Vector3 At(float t)
            {
                float a = phase + t * turns * Mathf.PI * 2f;
                return new Vector3(root.x + Mathf.Cos(a) * r, Mathf.Lerp(y0, y1, t), root.z + Mathf.Sin(a) * r);
            }
            var prev = At(0f);
            for (int k = 1; k <= n; k++)
            {
                var p = At(k / (float)n);
                AddLimb(b, prev, p, thick, thick * 0.9f, stem);
                var outward = new Vector3(p.x - root.x, 0f, p.z - root.z).normalized;
                var along = (p - prev).normalized;
                for (int j = 0; j < perStep; j++)
                {
                    float sgn = (k + j) % 2 == 0 ? 1f : -1f;
                    var dir = pressed ? (outward * 0.35f + Vector3.up * 0.8f + along * sgn * 0.6f).normalized       // flat on the bark
                                      : (outward * 0.9f + along * sgn * 0.5f + Vector3.down * 0.25f).normalized;  // held out, drooping
                    float len = leafLen * Range(rng, 0.8f, 1.15f);
                    Blade(b, p + outward * thick, dir, len, len * 0.6f, len * (pressed ? 0.05f : 0.2f), Vary(rng, leaf, 0.1f), cut);
                }
                prev = p;
            }
        }

        // A leafy strand hanging `length` from the crown's edge at angle a, distance d, height y0,
        // swaying as it goes, a pair of leaves at every step (as the grape's)
        static void VineStrand(Builder b, System.Random rng, Vector3 root, float a, float d, float y0, float length, float s,
                               Color stem, Color leaf, float leafLen, LeafCut cut)
        {
            Vector3 Around(float ang, float r, float y) => new(root.x + Mathf.Cos(ang) * r, y, root.z + Mathf.Sin(ang) * r);
            float y1 = Mathf.Max(root.y + 0.02f * s, y0 - length);
            int steps = Mathf.Max(2, Mathf.RoundToInt((y0 - y1) / (0.03f * s)));
            var prev = Around(a, d, y0);
            float ph = Range(rng, 0f, 6.3f);
            for (int k = 1; k <= steps; k++)
            {
                float t = k / (float)steps;
                var p = Around(a + Mathf.Sin(t * 3f + ph) * 0.06f, d * Mathf.Lerp(1f, 0.93f, t), Mathf.Lerp(y0, y1, t));
                AddLimb(b, prev, p, 0.0025f * s, 0.002f * s, stem);
                var outward = new Vector3(p.x - root.x, 0f, p.z - root.z).normalized;
                var side = Vector3.Cross(Vector3.up, outward);
                float len = Mathf.Lerp(1f, 0.7f, t) * leafLen * s;
                Blade(b, p, (outward + side * 0.8f + Vector3.down * 0.4f).normalized, len, len * 0.55f, 0.004f * s, Vary(rng, leaf, 0.1f), cut);
                Blade(b, p, (outward - side * 0.8f + Vector3.down * 0.4f).normalized, len, len * 0.55f, 0.004f * s, Vary(rng, leaf, 0.1f), cut);
                prev = p;
            }
        }

        // `count` leaves laid over part of the outside of the host's crown (from angle `from`, `span`
        // radians round; heights y from yMin to yMax of its half-height), each pointing out and a
        // little down, as the grape's blanket
        static void CrownLeaves(Builder b, System.Random rng, Vector3 root, float crownBase, float top, float rim, int count, float s,
                                Color leaf, float from, float span, float yMin, float yMax, float leafLen, LeafCut cut)
        {
            var c = new Vector3(root.x, (crownBase + top) * 0.5f, root.z);
            var radii = new Vector3(rim, (top - crownBase) * 0.55f, rim);
            for (int i = 0; i < count; i++)
            {
                float a = from + Range(rng, 0f, span), y = Range(rng, yMin, yMax), k = Mathf.Sqrt(Mathf.Max(0f, 1f - y * y));
                var dir = new Vector3(Mathf.Cos(a) * k, y, Mathf.Sin(a) * k);
                var at = c + Vector3.Scale(dir, radii) * Range(rng, 0.98f, 1.08f);
                if (SkinPoint(b, rng, root, a, y, out var onSkin, out var n)) // on the host's own leaves
                {
                    at = onSkin + n * 0.004f * s;
                    dir = new Vector3(n.x, Mathf.Clamp(n.y, yMin, yMax), n.z).normalized;
                }
                var point = (new Vector3(dir.x, 0f, dir.z).normalized * 0.8f + Vector3.down * 0.5f + Vector3.up * Mathf.Max(0f, y) * 0.9f).normalized;
                float len = Range(rng, 0.85f, 1.15f) * leafLen * s;
                Blade(b, at, point, len, len * 0.5f, 0.006f * s, Vary(rng, leaf, 0.1f), cut);
            }
        }

        // A monstera leaf from `at` along `dir`: a broad heart cut by deep slits into strips either
        // side of the midrib, the strips shortening toward the tip
        static void SplitLeaf(Builder b, System.Random rng, Vector3 at, Vector3 dir, float size, Color c)
        {
            var side = Vector3.Cross(Vector3.up, dir).normalized;
            float droop = size * 0.25f;
            Vector3 Rib(float t) => at + dir * size * t + Vector3.down * droop * t * t;
            const int strips = 4;
            for (int k = 0; k < strips; k++)
            {
                float t = 0.08f + k * 0.22f;
                float len = size * (0.62f - 0.11f * k) * Range(rng, 0.92f, 1.08f);
                for (int sgn = -1; sgn <= 1; sgn += 2)
                {
                    // each strip leaves the midrib at a slant toward the tip, the lowest ones swept back (the heart's lobes)
                    var d = (side * sgn * 1f + dir * (k == 0 ? -0.35f : 0.25f + 0.15f * k) + Vector3.down * 0.05f).normalized;
                    Blade(b, Rib(t), d, len, size * 0.3f, len * 0.1f, Vary(rng, c, 0.06f), LeafCut.Strap);
                }
            }
            Blade(b, Rib(0.82f), (dir + Vector3.down * 0.3f).normalized, size * 0.32f, size * 0.2f, size * 0.05f, c * 1.03f, LeafCut.Ovate); // the tip
            AddLimb(b, at, Rib(0.9f), 0.003f * size, 0.002f * size, c * 1.1f); // the midrib
        }
    }
}
