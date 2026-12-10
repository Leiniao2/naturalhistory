using UnityEngine;

namespace NaturalHistory.World
{
    // Climbers (plants.json layer "climber", form "Liana"): lianas, vines and stranglers grown on a
    // tree of a forest stand after it is built, measured from its mesh (height, crown rim, trunk), so
    // they fit any host form. One look per `shape`:
    //   Twining    stems spiralling up the trunk, strands looping down from the crown (grape-less
    //              lianas, climbing ferns, wisteria, passionflower, gigantopterids)
    //   Climbing   the trunk sheathed in small leaves up to the crown (ivy, pepper)
    //   BigLeaf    big leaves held out from the trunk on a thick stem (monstera, philodendron)
    //   Curtain    a blanket over the crown and leafy drapes hanging from its rim (kudzu, grape,
    //              clematis, bougainvillea)
    //   Strangler  a net of roots down the trunk and a dark crown of its own on top (strangler fig)
    //   Scrambling stems leaning into the crown, fern fronds splayed over its edge (Carboniferous
    //              seed ferns)
    //   Rattan     thin stems through the crown, whip-like palm fronds standing out above it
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

            int from = b.VertexCount;
            leafTint = plant.Tint;
            hasCrown = TryColor(plant.crown, out crownColor);
            var leaf = L(VineLeaf);
            var stem = Shade(rng, VineStem);
            var up   = Vector3.up;
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            Vector3 Around(float a, float r, float y) => new(root.x + Mathf.Cos(a) * r, y, root.z + Mathf.Sin(a) * r);

            switch (plant.shape)
            {
                case "Climbing":
                {
                    Helix(b, rng, root, trunk * 1.1f, root.y, crownBase, 2.5f, a0, 0.006f * s, stem, leaf, 0f);
                    for (int i = 0, n = rng.Next(14, 20); i < n; i++)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f), y = Mathf.Lerp(root.y + 0.03f * h, crownBase, Range(rng, 0f, 1f));
                        LeafSprig(b, rng, Around(a, trunk * 1.1f, y), new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)), Range(rng, 0.018f, 0.026f) * s, leaf);
                    }
                    break;
                }
                case "BigLeaf":
                {
                    Helix(b, rng, root, trunk * 1.1f, root.y, crownBase, 1.5f, a0, 0.009f * s, stem, leaf, 0f);
                    for (int i = 0, n = rng.Next(6, 9); i < n; i++)
                    {
                        float a = a0 + i * 2.4f + Range(rng, -0.3f, 0.3f), y = Mathf.Lerp(root.y + 0.12f * h, crownBase, i / (float)n);
                        var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                        AddFrond(b, Around(a, trunk, y), dir, 0.09f * s, 0.01f * s, 0.04f * s, 0.045f * s, L(VineDark) * Range(rng, 0.9f, 1.15f), FrondCut.Pinnate); // (split, as a grown monstera's)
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
                    var bark = Shade(rng, PlaneBark);
                    for (int i = 0, n = rng.Next(5, 7); i < n; i++) // roots wrapping down the trunk, flaring at the foot
                    {
                        float a = a0 + i * Mathf.PI * 2f / n, turn = Range(rng, 0.5f, 1.1f);
                        var prev = Around(a, trunk * 1.15f, crownBase);
                        for (int k = 1; k <= 5; k++)
                        {
                            float t = k / 5f;
                            var p = Around(a + turn * t, trunk * Mathf.Lerp(1.15f, 1.9f, t * t), Mathf.Lerp(crownBase, root.y - 0.01f, t));
                            AddLimb(b, prev, p, 0.008f * s, 0.009f * s, bark);
                            prev = p;
                        }
                    }
                    AddCrown(b, rng, new Vector3(root.x, top - 0.02f * h, root.z), new Vector3(rim * 0.7f, 0.1f * s, rim * 0.7f), 7, 0.06f * s, L(VineDark));
                    break;
                }
                case "Scrambling":
                case "Rattan":
                {
                    bool rattan = plant.shape == "Rattan";
                    for (int i = 0, n = rng.Next(2, 4); i < n; i++)
                    {
                        float a = a0 + i * Mathf.PI * 2f / n;
                        var foot = Around(a, trunk * 2.2f, root.y - 0.01f);
                        var edge = Around(a + Range(rng, -0.4f, 0.4f), rim * 0.85f, Mathf.Lerp(crownBase, top, rattan ? 1.05f : 0.45f));
                        AddLimb(b, foot, edge, (rattan ? 0.005f : 0.008f) * s, 0.004f * s, stem);
                        if (rattan) AddFrondRosette(b, rng, edge + up * 0.06f * h, rng.Next(5, 8), 0.14f * s, 0.05f * s, 0.06f * s, 0.012f * s, L(RattanLeaf), FrondCut.Pinnate);
                        else        AddFrondRosette(b, rng, edge, rng.Next(4, 6), 0.1f * s, 0.0f, 0.07f * s, 0.022f * s, L(FernGreen) * Range(rng, 0.95f, 1.1f), FrondCut.Pinnate);
                    }
                    break;
                }
                default: // "Twining"
                {
                    for (int i = 0, n = rng.Next(1, 3); i < n; i++)
                        Helix(b, rng, root, trunk * 1.1f, root.y, crownBase, Range(rng, 2f, 3f), a0 + i * Mathf.PI, 0.007f * s, stem, leaf, 0.02f * s);
                    for (int i = 0, n = rng.Next(4, 7); i < n; i++) // loops hanging from the crown
                    {
                        float a = a0 + i * Mathf.PI * 2f / n + Range(rng, -0.25f, 0.25f);
                        var hang = Around(a, rim * Range(rng, 0.7f, 0.95f), Mathf.Lerp(crownBase, top, Range(rng, 0.1f, 0.45f)));
                        Strand(b, rng, hang, Range(rng, 0.2f, 0.4f) * h, 0.005f * s, stem, leaf, 0.018f * s);
                    }
                    break;
                }
            }
            ApplyAccent(b, from, plant); // the species' own look (PlantLooks.cs)
            PaintCrown(b, from);
            AddFruitAndBlossom(b, rng, from, s, plant);
            ApplyShape(b, rng, from, root, plant, posed: false);
            hasCrown = false;
            leafTint = Color.white;
        }

        static bool IsGreen(Color c) => c.g > c.r * 1.02f && c.g > c.b * 0.95f;

        // A stem winding `turns` times round a trunk of radius r from y0 up to y1, with a leaf every
        // couple of turns' eighths (leafR 0 = bare)
        static void Helix(Builder b, System.Random rng, Vector3 root, float r, float y0, float y1, float turns, float phase,
                          float thick, Color stem, Color leaf, float leafR)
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
                if (leafR > 0f && k % 2 == 0)
                {
                    var outward = new Vector3(p.x - root.x, 0f, p.z - root.z).normalized;
                    LeafSprig(b, rng, p, outward, leafR * Range(rng, 0.9f, 1.25f), leaf);
                }
                prev = p;
            }
        }

        // A strand hanging `length` down from `top`, swaying a little, with leaves along it
        static void Strand(Builder b, System.Random rng, Vector3 top, float length, float thick, Color stem, Color leaf, float leafR)
        {
            var sway = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.15f * length;
            var mid  = top + Vector3.down * length * 0.5f + sway * 0.6f;
            var end  = top + Vector3.down * length + sway;
            AddLimb(b, top, mid, thick, thick * 0.8f, stem);
            AddLimb(b, mid, end, thick * 0.8f, thick * 0.5f, stem);
            for (int k = 1; k <= 3; k++)
            {
                var at = k < 2 ? Vector3.Lerp(top, mid, k * 0.5f + 0.25f) : Vector3.Lerp(mid, end, (k - 1) * 0.5f);
                LeafSprig(b, rng, at, new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized, leafR * Range(rng, 0.9f, 1.25f), leaf);
            }
        }

        // A few leaves fanning out from one point of a vine's stem, facing `outward` (once a leafy blob)
        static void LeafSprig(Builder b, System.Random rng, Vector3 at, Vector3 outward, float size, Color leaf)
        {
            if (outward.sqrMagnitude < 1e-6f) outward = Vector3.forward;
            var side = Vector3.Cross(Vector3.up, outward).normalized;
            for (int k = -1; k <= 1; k++)
            {
                var dir = (outward + side * k * 0.7f + Vector3.down * 0.25f + Vector3.up * (k == 0 ? 0.3f : 0f)).normalized;
                float len = size * Range(rng, 1.1f, 1.5f);
                Blade(b, at, dir, len, len * 0.5f, size * 0.15f, Vary(rng, leaf, 0.1f));
            }
        }
    }
}
