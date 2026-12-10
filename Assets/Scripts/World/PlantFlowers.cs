using UnityEngine;

namespace NaturalHistory.World
{
    // Flowers and fruit made of smooth, curved parts instead of faceted gems and lumpy blobs: a
    // petal (curved along its length and a little across it, shaded smooth), the small flowers
    // dotted over tree crowns, round beads for berries, nuts and cones, and the big flowers that
    // are a plant's whole look: water lilies, the sacred lotus, magnolias in bloom. Also the
    // plants whose look is made of these parts: Chloranthus (spikes of tiny golden flowers above
    // pairs of toothed leaves) and Azolla (mats of tiny overlapping fronds floating on the water).
    public static partial class MapFeatureMeshes
    {
        static readonly Color GoldenHeart   = new(0.98f, 0.80f, 0.22f);
        static readonly Color MagnoliaBark  = new(0.62f, 0.58f, 0.52f);
        static readonly Color MagnoliaWhite = new(0.98f, 0.96f, 0.95f);
        static readonly Color MagnoliaPink  = new(0.86f, 0.46f, 0.66f);
        static readonly Color LotusPink     = new(0.96f, 0.56f, 0.72f);
        static readonly Color LotusPale     = new(0.99f, 0.90f, 0.93f);
        static readonly Color LotusSeedHead = new(0.80f, 0.78f, 0.34f);
        static readonly Color AzollaGreen   = new(0.34f, 0.52f, 0.24f);
        static readonly Color AzollaRed     = new(0.62f, 0.30f, 0.22f);

        // A petal from `basePt` along `outward`, `length` long and `width` at its widest, curving
        // toward `normal` by `lift` (0 flat, 1 a deep cup, more closes it into a bud), its edges
        // raised a little (it is hollow, as petals are). Coloured `c` at the base to `tip` at the
        // end; seen from both sides unless `oneSided` (small flowers seen only from above).
        static void Petal(Builder b, Vector3 basePt, Vector3 outward, Vector3 normal, float length, float width, float lift,
                          Color c, Color tip, bool oneSided = false, int rows = 5)
        {
            normal.Normalize();
            outward = outward - normal * Vector3.Dot(outward, normal);
            if (outward.sqrMagnitude < 1e-8f) return;
            outward.Normalize();
            var side = Vector3.Cross(normal, outward);
            Vector3 Axis(float t) => basePt + outward * length * t * (1f - 0.3f * Mathf.Min(lift, 1.5f) * t) + normal * length * lift * t * t * 0.9f;
            float W(float t) => width * (t <= 0f ? 0.18f : Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.PI * Mathf.Lerp(0.08f, 1f, t))), 0.65f));
            const int cols = 3;
            var front = new int[rows + 1, cols];
            var back  = oneSided ? null : new int[rows + 1, cols];
            for (int r = 0; r <= rows; r++)
            {
                float t = r / (float)rows;
                var at = Axis(t);
                var along = Axis(Mathf.Min(1f, t + 0.05f)) - Axis(Mathf.Max(0f, t - 0.05f));
                var n = Vector3.Cross(along, side).normalized;
                if (Vector3.Dot(n, normal) < 0f) n = -n;
                var col = Color.Lerp(c, tip, t);
                col.a = 1f;
                for (int k = 0; k < cols; k++)
                {
                    float x = k - 1f; // -1 left edge, 0 midrib, 1 right edge
                    var p = at + side * W(t) * x + n * (0.22f * W(t) * x * x);
                    var vn = (n - side * x * 0.35f).normalized;
                    // petals let light through: both sides lean toward the sky, so the outside of
                    // a cup (facing down and out) still glows instead of going black
                    front[r, k] = b.AddVertex(p, (vn + Vector3.up * 0.6f).normalized, col);
                    if (back != null) { var under = col * 0.92f; under.a = 1f; back[r, k] = b.AddVertex(p, (-vn + Vector3.up * 1.4f).normalized, under); } // (alpha 1: the shader reads it as a flag)
                }
            }
            for (int r = 0; r < rows; r++)
                for (int k = 0; k < cols - 1; k++)
                {
                    var mid = Axis((r + 0.5f) / rows);
                    var nm  = Vector3.Cross(Axis(Mathf.Min(1f, (r + 1f) / rows)) - Axis(r / (float)rows), side).normalized;
                    if (Vector3.Dot(nm, normal) < 0f) nm = -nm;
                    var under = mid - nm * width;
                    b.AddSharedTri(front[r, k], front[r, k + 1], front[r + 1, k + 1], under);
                    b.AddSharedTri(front[r, k], front[r + 1, k + 1], front[r + 1, k], under);
                    if (back == null) continue;
                    var over = mid + nm * width;
                    b.AddSharedTri(back[r, k], back[r, k + 1], back[r + 1, k + 1], over);
                    b.AddSharedTri(back[r, k], back[r + 1, k + 1], back[r + 1, k], over);
                }
        }

        // A round bead (berries, nuts, buds, the hearts of flowers): an ellipsoid with radii
        // `radii` along (side, `up`, side), shaded smooth
        static void Bead(Builder b, Vector3 center, Vector3 radii, Color c, Vector3 up, int detail = 0)
        {
            var (dirs, faces) = Icosphere(detail);
            var rot = Quaternion.FromToRotation(Vector3.up, up.sqrMagnitude > 1e-6f ? up.normalized : Vector3.up);
            var idx = new int[dirs.Length];
            for (int i = 0; i < dirs.Length; i++)
            {
                var d = dirs[i];
                var p = rot * new Vector3(d.x * radii.x, d.y * radii.y, d.z * radii.z);
                var n = rot * new Vector3(d.x / Mathf.Max(radii.x, 1e-6f), d.y / Mathf.Max(radii.y, 1e-6f), d.z / Mathf.Max(radii.z, 1e-6f));
                var col = c * Mathf.Lerp(0.82f, 1.06f, 0.5f + 0.5f * d.y); // lit above, shaded below
                col.a = 1f;
                idx[i] = b.AddVertex(center + p, n.normalized, col);
            }
            for (int f = 0; f < faces.Length; f += 3) b.AddSharedTri(idx[faces[f]], idx[faces[f + 1]], idx[faces[f + 2]], center);
        }

        static void Bead(Builder b, Vector3 center, float r, Color c) => Bead(b, center, Vector3.one * r, c, Vector3.up);

        // A small round leaf lying flat (Azolla's leaflets): a disc of ten segments, its middle
        // raised a little, seen from above
        static void Disc(Builder b, Vector3 center, float r, Color c)
        {
            c.a = 1f;
            const int segs = 10;
            int mid = b.AddVertex(center + Vector3.up * r * 0.25f, Vector3.up, c * 1.05f);
            var rim = new int[segs];
            for (int k = 0; k < segs; k++)
            {
                float a = k * Mathf.PI * 2f / segs;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var rc = c * 0.9f; rc.a = 1f;
                rim[k] = b.AddVertex(center + d * r, (Vector3.up + d * 0.5f).normalized, rc);
            }
            for (int k = 0; k < segs; k++) b.AddSharedTri(mid, rim[k], rim[(k + 1) % segs], center - Vector3.up * r);
        }

        // Two directions across `axis`
        static (Vector3 u, Vector3 v) Across(Vector3 axis)
        {
            axis.Normalize();
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            return (u, Vector3.Cross(axis, u));
        }

        // A small open flower of five petals round a golden or pale heart, facing `facing`: the
        // blossom dotted over a tree's crown (cherries, apples, hawthorn, magnolia-likes)
        static void SmallFlower(Builder b, System.Random rng, Vector3 center, float r, Vector3 facing, Color petal, Color heart, int petals = 5)
        {
            var (u, v) = Across(facing);
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < petals; k++)
            {
                float a = turn + k * Mathf.PI * 2f / petals;
                var dir = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                Petal(b, center + dir * r * 0.12f, dir, facing, r, r * (petals > 5 ? 0.34f : 0.42f), 0.25f, petal * Range(rng, 0.95f, 1.04f), petal, oneSided: true, rows: 3);
            }
            Bead(b, center + facing.normalized * r * 0.12f, new Vector3(0.28f, 0.16f, 0.28f) * r, heart, facing);
        }

        // Water lily (Nymphaea): a star of pointed petals lying open on the water, the outer ones
        // flatter, the inner ones rising into a cup round a golden heart, with green sepals under
        static void WaterLilyFlower(Builder b, System.Random rng, Vector3 center, float r, Color petal)
        {
            var up = Vector3.up;
            var tip = Color.Lerp(petal, Color.white, 0.35f);
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < 4; k++) // sepals
            {
                float a = turn + k * Mathf.PI * 0.5f + 0.3f;
                Petal(b, center, new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)), up, r * 0.95f, r * 0.26f, 0.1f, L(LilyPad) * 0.9f, L(LilyPad), rows: 4);
            }
            int n = rng.Next(10, 13);
            for (int k = 0; k < n; k++)
            {
                float a = turn + k * Mathf.PI * 2f / n;
                Petal(b, center + up * r * 0.03f, new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)), up, r, r * 0.24f, 0.3f, petal * 0.95f, tip);
            }
            for (int k = 0; k < n - 2; k++)
            {
                float a = turn + (k + 0.5f) * Mathf.PI * 2f / (n - 2);
                Petal(b, center + up * r * 0.06f, new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)), up, r * 0.72f, r * 0.2f, 0.7f, petal, tip);
            }
            Bead(b, center + up * r * 0.12f, new Vector3(0.26f, 0.12f, 0.26f) * r, GoldenHeart, up, 1);
            for (int k = 0; k < 10; k++) // stamens round the heart
            {
                float a = turn + k * Mathf.PI * 0.2f;
                Bead(b, center + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r * 0.2f + up * r * 0.2f, Vector3.one * r * 0.045f, GoldenHeart * 1.05f, up);
            }
        }

        // Sacred lotus (Nelumbo): broad, deeply cupped petals, pink toward their tips, in two rings
        // round a flat-topped seed head ringed with golden stamens
        static void LotusFlower(Builder b, System.Random rng, Vector3 center, float r)
        {
            var up = Vector3.up;
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            for (int ring = 0; ring < 2; ring++)
            {
                int n = ring == 0 ? 9 : 8;
                for (int k = 0; k < n; k++)
                {
                    float a = turn + (k + ring * 0.5f) * Mathf.PI * 2f / n;
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    Petal(b, center + dir * r * 0.1f, dir, up, r * (ring == 0 ? 1f : 0.85f), r * 0.42f, ring == 0 ? 0.9f : 1.35f,
                          LotusPale, LotusPink * Range(rng, 0.95f, 1.05f));
                }
            }
            // the seed head: a short, flat-topped cone, and the stamens round its foot
            var head = center + up * r * 0.28f;
            AddLimb(b, center + up * r * 0.08f, head, r * 0.14f, r * 0.24f, LotusSeedHead);
            Bead(b, head, new Vector3(0.24f, 0.04f, 0.24f) * r, LotusSeedHead * 1.05f, up, 1);
            for (int k = 0; k < 14; k++)
            {
                float a = turn + k * Mathf.PI * 2f / 14f;
                Bead(b, center + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r * 0.3f + up * r * 0.18f, new Vector3(0.03f, 0.08f, 0.03f) * r, GoldenHeart, up);
            }
        }

        // A lotus bud: the petals closed into a pointed, pink-tipped teardrop
        static void LotusBud(Builder b, System.Random rng, Vector3 center, float r)
        {
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < 6; k++)
            {
                float a = turn + k * Mathf.PI / 3f;
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                Petal(b, center, dir, Vector3.up, r, r * 0.55f, 3.2f, LotusPale, LotusPink);
            }
        }

        // Magnolia: a goblet of six to nine broad tepals held upright at the tip of a bare twig,
        // white or flushed pink toward the base
        static void MagnoliaFlower(Builder b, System.Random rng, Vector3 center, float r, Vector3 facing, bool pink)
        {
            facing = (facing.normalized + Vector3.up).normalized;
            var (u, v) = Across(facing);
            var tipC  = pink ? Color.Lerp(MagnoliaWhite, MagnoliaPink, 0.25f) : MagnoliaWhite;
            var baseC = pink ? MagnoliaPink : Color.Lerp(MagnoliaWhite, MagnoliaPink, 0.3f);
            int n = rng.Next(6, 10);
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < n; k++)
            {
                float a = turn + k * Mathf.PI * 2f / n;
                var dir = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                bool inner = k % 2 == 1;
                Petal(b, center + dir * r * 0.08f, dir, facing, r * (inner ? 0.9f : 1f), r * 0.46f, inner ? 1.2f : 0.8f, baseC, tipC, rows: 4);
            }
            Bead(b, center + facing * r * 0.25f, new Vector3(0.1f, 0.3f, 0.1f) * r, new Color(0.86f, 0.80f, 0.55f), facing);
        }

        // Magnolias in spring: bare grey branches lifting a cloud of big goblet flowers, before
        // any leaf has opened (Magnolia denudata, M. × soulangeana)
        static void AddBloomingMagnolia(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.62f, 0.72f);
            var bark = Shade(rng, MagnoliaBark);
            var fork = root + Vector3.up * 0.3f * h;
            bool pink = rng.NextDouble() < 0.4;
            AddLimb(b, root - Vector3.up * 0.01f, fork, 0.03f * s, 0.022f * s, bark);
            int limbs = rng.Next(3, 6);
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < limbs; i++)
            {
                float a = turn + i * Mathf.PI * 2f / limbs + Range(rng, -0.3f, 0.3f);
                var dir = (new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Range(rng, 0.45f, 0.7f) + Vector3.up).normalized;
                BareBranch(b, rng, fork, dir, h * Range(rng, 0.3f, 0.38f), 0.017f * s, 2, bark, 0.042f * s, pink);
            }
        }

        static void BareBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, float r, int depth, Color bark, float flower, bool pink)
        {
            var to = from + dir * length;
            AddLimb(b, from, to, r, r * 0.7f, bark);
            if (depth == 0)
            {
                MagnoliaFlower(b, rng, to + dir * flower * 0.2f, flower * Range(rng, 0.85f, 1.15f), dir, pink);
                return;
            }
            var (u, _) = Across(dir);
            float spin = Range(rng, 0f, 360f);
            int n = depth == 2 ? 2 : rng.Next(2, 4);
            for (int k = 0; k < n; k++)
            {
                var across = Quaternion.AngleAxis(spin + k * 360f / n, dir) * u;
                var d = (Quaternion.AngleAxis(Range(rng, 22f, 38f), across) * dir + Vector3.up * 0.25f).normalized;
                BareBranch(b, rng, to, d, length * Range(rng, 0.6f, 0.75f), r * 0.7f, depth - 1, bark, flower, pink);
            }
            if (depth == 1 && rng.NextDouble() < 0.6) // a flower on the branch itself too
                MagnoliaFlower(b, rng, Vector3.Lerp(from, to, 0.7f) + Vector3.up * flower * 0.3f, flower * 0.8f, Vector3.up, pink);
        }

        // Chloranthus (金粟兰, Chloranthaceae, one of the oldest flowering families): a few upright
        // stems, each with pairs of toothed, oval leaves set crosswise, and at the top slender
        // branching spikes covered in tiny golden flowers like grains of millet (they have no petals)
        static void HerbChloranthus(Builder b, System.Random rng, Vector3 root, float s, Color grain)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.035f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.1f, 0.14f) * s, 0.0032f * s, 0.12f, HerbStem);
                float a = Turn(rng);
                for (int k = 0; k < 3; k++, a += Mathf.PI * 0.5f) // opposite pairs, each crosswise to the last
                {
                    var at = Vector3.Lerp(foot, top, 0.45f + k * 0.2f);
                    float len = (0.045f + 0.008f * k) * s;
                    Blade(b, at, Around(a) + Vector3.up * 0.2f, len, 0.02f * s, 0.008f * s, Vary(rng, HerbLeaf));
                    Blade(b, at, Around(a + Mathf.PI) + Vector3.up * 0.2f, len, 0.02f * s, 0.008f * s, Vary(rng, HerbLeaf));
                }
                for (int k = rng.Next(2, 4); k > 0; k--) // the spikes
                {
                    var dir = (Vector3.up + Around(Turn(rng)) * Range(rng, 0.15f, 0.45f)).normalized;
                    var end = top + dir * Range(rng, 0.03f, 0.05f) * s;
                    AddLimb(b, top, end, 0.0014f * s, 0.0008f * s, HerbStem);
                    for (int g = 0; g < 9; g++)
                    {
                        var at = Vector3.Lerp(top, end, 0.25f + 0.75f * g / 8f);
                        var off = Around(g * 2.4f) * 0.0035f * s;
                        Bead(b, at + off, Vector3.one * Range(rng, 0.0026f, 0.0034f) * s, Vary(rng, grain, 0.08f), Vector3.up);
                    }
                }
            }
        }

        // Azolla (mosquito fern): tiny floating ferns, each a branched frond of overlapping round
        // leaflets, growing into close mats on still water, green, turning red in sun and cold
        static void AddAzolla(Builder b, System.Random rng, Vector3 root, float size, Color tint)
        {
            var red = Color.Lerp(AzollaRed, tint, 0.4f);
            for (int p = rng.Next(3, 5); p > 0; p--)
            {
                var patch = root + new Vector3(Range(rng, -0.05f, 0.05f), 0f, Range(rng, -0.05f, 0.05f)) * size;
                float spread = Range(rng, 0.025f, 0.04f) * size;
                for (int f = rng.Next(14, 20); f > 0; f--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * spread;
                    var at = patch + new Vector3(Mathf.Cos(a) * d, 0.003f * size, Mathf.Sin(a) * d);
                    var col = Color.Lerp(L(AzollaGreen), red, Mathf.Clamp01(Range(rng, -0.7f, 1.0f))); // mostly green, some reddening
                    float dirA = Range(rng, 0f, Mathf.PI * 2f);
                    var axis = new Vector3(Mathf.Cos(dirA), 0f, Mathf.Sin(dirA));
                    var across = Vector3.Cross(Vector3.up, axis);
                    for (int k = 0; k < 6; k++) // leaflets in two rows along the frond, smaller toward its tip
                    {
                        float t = k / 5f;
                        var leaf = at + axis * (t * 0.012f * size) + across * ((k % 2 == 0 ? 1f : -1f) * 0.0025f * size);
                        float r = Mathf.Lerp(0.0042f, 0.0026f, t) * size;
                        Disc(b, leaf + Vector3.up * 0.0004f * size * k, r, col * Range(rng, 0.92f, 1.06f)); // (each a hair above the last: they overlap like scales)
                    }
                }
            }
        }
    }
}
