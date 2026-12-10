using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // More plants drawn as they really grow, from the smooth parts in PlantFlowers.cs: prickly
    // pears and ribbed columnar cacti, mountain avens, the bromeliad's fruit, the pink silk tree,
    // the redbud in bloom, and the dead tree or boulder a climber is shown on in the encyclopedia.
    public static partial class MapFeatureMeshes
    {
        // A bead turned by `rot` (its radii along the rotated x, y, z): a cactus pad's flat oval
        static void Bead(Builder b, Vector3 center, Vector3 radii, Color c, Quaternion rot, int detail)
        {
            var (dirs, faces) = Icosphere(detail);
            var idx = new int[dirs.Length];
            for (int i = 0; i < dirs.Length; i++)
            {
                var d = dirs[i];
                var n = rot * new Vector3(d.x / radii.x, d.y / radii.y, d.z / radii.z);
                var col = c * Mathf.Lerp(0.85f, 1.06f, 0.5f + 0.5f * (rot * d).y);
                col.a = 1f;
                idx[i] = b.AddVertex(center + rot * Vector3.Scale(d, radii), n.normalized, col);
            }
            for (int f = 0; f < faces.Length; f += 3) b.AddSharedTri(idx[faces[f]], idx[faces[f + 1]], idx[faces[f + 2]], center);
        }

        // ---- Cacti ----

        static readonly Color PadGreen = new(0.42f, 0.58f, 0.32f);
        static readonly Color Areole   = new(0.88f, 0.86f, 0.70f);

        // Prickly pear (Opuntia): flat, oval pads, each budding one to three more from its upper
        // rim, dotted with pale tufts of spines, with yellow cups of flowers and red-purple fruit
        // (tunas) standing on the edges of the top pads
        static void AddPricklyPear(Builder b, System.Random rng, Vector3 root, float h, PlantDefinition plant)
        {
            var flower = TryColor(plant.blossom, out var fl) ? fl : new Color(0.95f, 0.82f, 0.25f);
            var fruit  = TryColor(plant.fruit, out var fr) ? fr : new Color(0.72f, 0.13f, 0.31f);
            flower.a = 1f; fruit.a = 1f;
            for (int i = rng.Next(1, 3); i > 0; i--)
                Pad(b, rng, root + new Vector3(Range(rng, -0.2f, 0.2f), 0f, Range(rng, -0.2f, 0.2f)) * h,
                    (Vector3.up + new Vector3(Range(rng, -0.3f, 0.3f), 0f, Range(rng, -0.3f, 0.3f))).normalized, h * 0.32f, 0, flower, fruit);
        }

        static void Pad(Builder b, System.Random rng, Vector3 foot, Vector3 up, float len, int depth, Color flower, Color fruit)
        {
            var face = Vector3.Cross(up, new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)));
            face = face.sqrMagnitude < 1e-4f ? Vector3.forward : face.normalized; // which way it faces
            var rot = Quaternion.LookRotation(face, up);
            var radii = new Vector3(len * 0.38f, len * 0.5f, len * 0.07f);
            var center = foot + up * len * 0.45f;
            Bead(b, center, radii, Shade(rng, L(PadGreen), 0.07f), rot, 1);
            for (int k = 0; k < 10; k++) // areoles: pale tufts of spines, on both faces
            {
                var d = new Vector3(Range(rng, -0.7f, 0.7f), Range(rng, -0.65f, 0.7f), 0f);
                d.z = (k % 2 == 0 ? 1f : -1f) * Mathf.Sqrt(Mathf.Max(0.05f, 1f - d.x * d.x - d.y * d.y));
                Bead(b, center + rot * Vector3.Scale(d, radii), Vector3.one * len * 0.022f, Areole, Vector3.up);
            }
            bool top = depth >= 2 || (depth > 0 && rng.NextDouble() < 0.25);
            if (!top)
            {
                for (int k = rng.Next(1, 4); k > 0; k--)
                {
                    float x = Range(rng, -0.6f, 0.6f);
                    var rim = center + rot * new Vector3(x * radii.x, radii.y * Mathf.Sqrt(1f - x * x) * 0.9f, 0f);
                    var dir = (up + rot * Vector3.right * x * 1.2f + new Vector3(Range(rng, -0.2f, 0.2f), 0f, Range(rng, -0.2f, 0.2f))).normalized;
                    Pad(b, rng, rim - dir * len * 0.08f, dir, len * Range(rng, 0.75f, 0.92f), depth + 1, flower, fruit);
                }
                return;
            }
            for (int k = rng.Next(1, 5); k > 0; k--) // flowers and fruit along the top edge
            {
                float x = Range(rng, -0.7f, 0.7f);
                var rim = center + rot * new Vector3(x * radii.x, radii.y * Mathf.Sqrt(1f - x * x), 0f);
                var outward = (rim - center).normalized;
                if (rng.NextDouble() < 0.5)
                {
                    var (u, v) = Across(outward);
                    for (int p = 0; p < 8; p++)
                    {
                        float a = p * Mathf.PI * 0.25f;
                        Petal(b, rim + outward * len * 0.05f, u * Mathf.Cos(a) + v * Mathf.Sin(a), outward, len * 0.16f, len * 0.07f, 0.9f, flower * 0.92f, flower, rows: 3);
                    }
                    Bead(b, rim + outward * len * 0.07f, Vector3.one * len * 0.03f, new Color(0.85f, 0.9f, 0.5f), outward);
                }
                else Bead(b, rim + outward * len * 0.07f, new Vector3(0.07f, 0.1f, 0.07f) * len, fruit * Range(rng, 0.9f, 1.05f), outward, 1);
            }
        }

        // Saguaros and candelabra spurges: a ribbed column with a rounded top, and arms that leave
        // it sideways and curve up to stand parallel to it
        static void AddRibbedCactus(Builder b, System.Random rng, Vector3 root, float h)
        {
            var green = Shade(rng, L(CactusGreen), 0.06f);
            float r = 0.08f * h;
            int ribs = rng.Next(11, 15);
            var trunk = new List<Vector3>();
            var radii = new List<float>();
            for (int k = 0; k <= 6; k++) { trunk.Add(root + Vector3.up * (h * k / 6f - 0.01f)); radii.Add(r * (k == 6 ? 0.92f : 1f)); }
            SmoothTube(b, trunk, radii, Gradient(green * 0.9f, green * 1.05f, trunk.Count), true, 24, 0.14f, ribs);
            RibSpines(b, root, h, r * 1.14f, ribs, 9, r * 0.06f);
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var side = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var at = root + Vector3.up * h * Range(rng, 0.3f, 0.6f);
                float out1 = h * Range(rng, 0.16f, 0.24f), rise = h * Range(rng, 0.25f, 0.4f), ra = r * 0.68f;
                var arm = new List<Vector3>
                {
                    at, at + side * out1 * 0.6f + Vector3.up * out1 * 0.05f, at + side * out1 + Vector3.up * out1 * 0.35f,
                    at + side * out1 * 1.05f + Vector3.up * (out1 * 0.35f + rise * 0.5f), at + side * out1 * 1.05f + Vector3.up * (out1 * 0.35f + rise),
                };
                var ar = new List<float> { ra, ra, ra, ra, ra * 0.92f };
                SmoothTube(b, arm, ar, Gradient(green, green * 1.05f, arm.Count), true, 18, 0.14f, ribs - 3);
            }
        }

        // Barrel cacti (Echinocactus): a squat ball of many sharp ribs, a crown of golden flowers on top
        static void AddBarrelCactus(Builder b, System.Random rng, Vector3 root, float h)
        {
            var green = Shade(rng, L(CactusGreen), 0.06f);
            float r = h * 0.55f;
            var pts = new List<Vector3> { root - Vector3.up * 0.01f, root + Vector3.up * h * 0.25f, root + Vector3.up * h * 0.55f, root + Vector3.up * h * 0.75f };
            var radii = new List<float> { r * 0.8f, r, r * 0.98f, r * 0.85f };
            int ribs = rng.Next(18, 24);
            SmoothTube(b, pts, radii, Gradient(green * 0.9f, green * 1.05f, pts.Count), true, 48, 0.16f, ribs);
            RibSpines(b, root + Vector3.up * h * 0.1f, h * 0.6f, r * 1.16f, ribs, 5, r * 0.025f); // golden spines along the ribs
        }

        // Rows of pale spine tufts along the crests of a ribbed column's ribs (the rib at angle 0 is
        // the first crest, as SmoothTube makes them)
        static void RibSpines(Builder b, Vector3 root, float h, float r, int ribs, int rows, float size)
        {
            var spine = new Color(0.92f, 0.84f, 0.55f);
            for (int k = 0; k < ribs; k++)
            {
                float a = k * Mathf.PI * 2f / ribs;
                for (int j = 1; j <= rows; j++)
                {
                    // where SmoothTube puts the crests round an upright column (its rings start
                    // from -z and turn toward -x)
                    var d = new Vector3(-Mathf.Sin(a), 0f, -Mathf.Cos(a));
                    Bead(b, root + Vector3.up * h * j / (rows + 1f) + d * r, Vector3.one * size, spine, d);
                }
            }
        }

        // ---- Herbs ----

        // Mountain avens (Dryas): a low mat of small, dark, scalloped leaves pressed to the ground,
        // white eight-petalled flowers round a golden boss on short stalks, and now and then a
        // feathery, twisted seed head
        static void HerbAvens(Builder b, System.Random rng, Vector3 root, float s)
        {
            for (int i = 0, n = rng.Next(28, 40); i < n; i++)
            {
                var at = Spread(rng, root, 0.05f * s) + Vector3.up * 0.002f * s;
                Blade(b, at, Around(Turn(rng)) + Vector3.up * 0.15f, Range(rng, 0.018f, 0.026f) * s, 0.0075f * s, 0.002f * s, Vary(rng, HerbDark, 0.1f));
            }
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.04f * s), Range(rng, 0.025f, 0.045f) * s, 0.0016f * s, 0.15f, HerbStem);
                if (rng.NextDouble() < 0.75)
                {
                    SmallFlower(b, rng, top, 0.012f * s, (Vector3.up + Around(Turn(rng)) * 0.25f).normalized, new Color(0.98f, 0.97f, 0.94f), GoldHeart, 8);
                    continue;
                }
                for (int k = 0; k < 12; k++) // the seed head: silky plumes twisting up together
                {
                    float a = k * Mathf.PI * 2f / 12f;
                    var p0 = top;
                    for (int j = 1; j <= 3; j++)
                    {
                        var p1 = top + Around(a + j * 0.6f) * 0.0025f * s * j + Vector3.up * 0.004f * s * j;
                        AddLimb(b, p0, p1, 0.0006f * s, 0.0003f * s, new Color(0.95f, 0.94f, 0.9f));
                        p0 = p1;
                    }
                }
            }
        }

        // A bromeliad's fruit, as the pineapple's: an oval head of golden fruitlets set in a spiral,
        // red bracts under it and a tuft of stiff leaves on top, on a stalk from the rosette's heart
        static void BromeliadFruit(Builder b, System.Random rng, Vector3 foot, float s, Color bract)
        {
            var top = Stem(b, rng, foot, 0.05f * s, 0.004f * s, 0.05f, HerbStem);
            float r = 0.018f * s, h = 0.028f * s;
            var center = top + Vector3.up * h * 0.9f;
            for (int k = 0; k < 6; k++)
                Blade(b, top, Around(k * 1.05f) + Vector3.up * 0.4f, 0.022f * s, 0.006f * s, 0.003f * s, Vary(rng, bract, 0.05f));
            Bead(b, center, new Vector3(r, h, r), new Color(0.80f, 0.58f, 0.18f), Vector3.up, 1);
            for (int row = 0; row < 6; row++) // the fruitlets
            {
                float y = Mathf.Lerp(-0.75f, 0.75f, row / 5f), ring = Mathf.Sqrt(1f - y * y);
                for (int k = 0; k < 8; k++)
                {
                    float a = (k + 0.5f * row) * Mathf.PI * 0.25f;
                    var d = new Vector3(Mathf.Cos(a) * ring, y, Mathf.Sin(a) * ring);
                    Bead(b, center + new Vector3(d.x * r, d.y * h, d.z * r), Vector3.one * 0.3f * r,
                         Color.Lerp(new Color(0.92f, 0.70f, 0.22f), new Color(0.55f, 0.62f, 0.25f), Range(rng, 0f, 0.4f)), d);
                }
            }
            var crown = center + Vector3.up * h;
            for (int k = 0; k < 9; k++)
                Blade(b, crown, Around(k * 0.7f) * 0.45f + Vector3.up, Range(rng, 0.02f, 0.03f) * s, 0.004f * s, 0.002f * s, Vary(rng, new Color(0.36f, 0.52f, 0.36f)));
        }

        // ---- Trees ----

        static readonly Color SilkPink   = new(0.97f, 0.58f, 0.74f);
        static readonly Color SilkLeaf   = new(0.34f, 0.56f, 0.24f);
        static readonly Color RedbudBark = new(0.30f, 0.22f, 0.18f);

        // Pink silk tree (Albizia): a short, leaning trunk forking low into limbs that spread wide, a
        // flat umbrella of fine, feathery leaves, and pink powder puffs of long stamens on top
        static void AddSilkTree(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.42f, 0.5f);
            var bark = Shade(rng, Bark * 1.15f);
            var lean = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized * 0.06f * h;
            var fork = root + Vector3.up * 0.4f * h + lean;
            AddLimb(b, root - Vector3.up * 0.01f, fork, 0.03f * s, 0.024f * s, bark);
            var green = L(SilkLeaf);
            int limbs = rng.Next(3, 6);
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            var tips = new List<Vector3>();
            for (int i = 0; i < limbs; i++)
            {
                float a = turn + i * Mathf.PI * 2f / limbs + Range(rng, -0.3f, 0.3f);
                var out1 = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var mid = fork + out1 * 0.12f * s + Vector3.up * 0.3f * h;
                var tip = mid + out1 * 0.14f * s + Vector3.up * 0.18f * h;
                AddLimb(b, fork, mid, 0.016f * s, 0.011f * s, bark);
                AddLimb(b, mid, tip, 0.011f * s, 0.006f * s, bark);
                tips.Add(tip);
                for (int k = 0; k < 3; k++) // side twigs, so the crown spreads into a wide, flat umbrella
                {
                    float b2 = a + (k - 1) * 0.9f;
                    var twigFrom = Vector3.Lerp(mid, tip, 0.3f + 0.3f * k);
                    var twig = twigFrom + new Vector3(Mathf.Cos(b2), 0f, Mathf.Sin(b2)) * 0.08f * s + Vector3.up * 0.03f * h;
                    AddLimb(b, twigFrom, twig, 0.006f * s, 0.003f * s, bark);
                    tips.Add(twig);
                }
            }
            foreach (var t in tips) // sprays of fine, feathery leaves, lying flat
            {
                AddFrondRosette(b, rng, t, rng.Next(9, 13), 0.1f * s, 0.008f * s, 0.02f * s, 0.012f * s, Shade(rng, green, 0.08f));
                AddFrondRosette(b, rng, t + Vector3.up * 0.006f * s, rng.Next(5, 8), 0.07f * s, 0.012f * s, 0.01f * s, 0.01f * s, Shade(rng, green * 1.1f, 0.08f));
            }
            var stamen = Color.Lerp(new Color(0.98f, 0.9f, 0.92f), SilkPink, 0.6f);
            for (int i = 0, n = rng.Next(22, 32); i < n; i++) // the powder puffs
            {
                var t = tips[rng.Next(tips.Count)];
                var at = t + new Vector3(Range(rng, -0.08f, 0.08f) * s, Range(rng, 0.02f, 0.035f) * s, Range(rng, -0.08f, 0.08f) * s);
                float r = Range(rng, 0.022f, 0.03f) * s;
                Bead(b, at, Vector3.one * r * 0.35f, SilkPink * 0.8f, Vector3.up);
                for (int k = 0; k < 14; k++)
                {
                    float a = k * 2.4f, e = Range(rng, 0.1f, 1.2f);
                    var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Sin(a) * Mathf.Cos(e));
                    AddLimb(b, at, at + d * r, 0.0012f * s, 0.0008f * s, stamen);
                    Bead(b, at + d * r, Vector3.one * r * 0.12f, SilkPink, d);
                }
            }
        }

        // Redbud (Cercis) in spring: bare dark branches, and small magenta flowers clustered all
        // along them, even low on the trunk, before the heart-shaped leaves come out
        static void AddBloomingRedbud(Builder b, System.Random rng, Vector3 root, float s, Color bloom)
        {
            bloom.a = 1f;
            float h = s * Range(rng, 0.5f, 0.6f);
            var bark = Shade(rng, RedbudBark);
            var fork = root + Vector3.up * 0.35f * h;
            AddLimb(b, root - Vector3.up * 0.01f, fork, 0.026f * s, 0.019f * s, bark);
            Clusters(b, rng, root + Vector3.up * 0.15f * h, fork, 3, 0.006f * s, bloom);
            int limbs = rng.Next(3, 6);
            float turn = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < limbs; i++)
            {
                float a = turn + i * Mathf.PI * 2f / limbs + Range(rng, -0.3f, 0.3f);
                var dir = (new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Range(rng, 0.7f, 1f) + Vector3.up * 0.8f).normalized;
                RedbudBranch(b, rng, fork, dir, h * Range(rng, 0.3f, 0.38f), 0.014f * s, 2, bark, bloom, s);
            }
        }

        static void RedbudBranch(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, float r, int depth, Color bark, Color bloom, float s)
        {
            var to = from + dir * length;
            AddLimb(b, from, to, r, r * 0.7f, bark);
            Clusters(b, rng, from, to, depth == 0 ? 6 : 4, 0.006f * s, bloom);
            if (depth == 0) return;
            var (u, _) = Across(dir);
            float spin = Range(rng, 0f, 360f);
            for (int k = 0, n = rng.Next(2, 4); k < n; k++)
            {
                var across = Quaternion.AngleAxis(spin + k * 360f / n, dir) * u;
                var d = (Quaternion.AngleAxis(Range(rng, 25f, 45f), across) * dir).normalized;
                RedbudBranch(b, rng, to, d, length * Range(rng, 0.6f, 0.75f), r * 0.7f, depth - 1, bark, bloom, s);
            }
        }

        // Tight little clusters of flowers set along a branch from `from` to `to`
        static void Clusters(Builder b, System.Random rng, Vector3 from, Vector3 to, int count, float r, Color bloom)
        {
            for (int i = 0; i < count; i++)
            {
                var at = Vector3.Lerp(from, to, Range(rng, 0.15f, 1f));
                for (int k = rng.Next(3, 6); k > 0; k--)
                    Bead(b, at + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.5f, 1f), Range(rng, -1f, 1f)) * r * 1.3f,
                         new Vector3(1f, 0.75f, 1f) * r * Range(rng, 0.7f, 1f), bloom * Range(rng, 0.9f, 1.08f), Vector3.up);
            }
        }

        // ---- What a climber grows on in the encyclopedia ----

        static readonly Color DeadWood = new(0.50f, 0.45f, 0.38f);
        static readonly Color Boulder  = new(0.52f, 0.50f, 0.47f);

        // A dead tree for a climber to grow up: a weathered trunk broken off at the top, a few
        // snapped branches, and a fallen log by its foot
        static void AddDeadSnag(Builder b, Vector3 root, float h)
        {
            var top = root + Vector3.up * h + new Vector3(0.02f, 0f, -0.01f);
            AddLimb(b, root - Vector3.up * 0.01f, top, 0.03f, 0.02f, DeadWood);
            Bead(b, top, new Vector3(0.022f, 0.012f, 0.022f), DeadWood * 0.85f, Vector3.up); // the broken end
            for (int k = 0; k < 3; k++)
            {
                float a = k * 2.2f + 0.5f;
                var at = root + Vector3.up * h * (0.55f + 0.15f * k);
                AddLimb(b, at, at + new Vector3(Mathf.Cos(a) * 0.12f, 0.06f, Mathf.Sin(a) * 0.12f), 0.012f, 0.006f, DeadWood * 0.95f);
            }
            AddLimb(b, root + new Vector3(0.06f, 0.012f, 0.05f), root + new Vector3(0.24f, 0.016f, 0.12f), 0.018f, 0.015f, DeadWood * 0.9f);
        }

        // A big rounded boulder, with a smaller one by it, for a climber to blanket
        static void AddBoulder(Builder b, System.Random rng, Vector3 root, float r)
        {
            Bead(b, root + Vector3.up * r * 0.45f, new Vector3(r, r * 0.7f, r * 0.85f), Boulder, Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), 2);
            Bead(b, root + new Vector3(r * 0.9f, r * 0.15f, r * 0.3f), new Vector3(0.45f, 0.3f, 0.4f) * r, Boulder * 0.95f, Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), 1);
        }
    }
}
