using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Herbs in flower (plants.json form "Flower"): one look per `shape`, so a meadow of lupins,
    // poppies, yarrow and thistles doesn't read as the same daisy over and over. `s` is the clump's
    // scale (cell size × the species' size, as AddFlowers had it): a flower stem stands ~0.15-0.35 s.
    // The flower colour is the species' blossom (or its tint); white = mixed colours.
    // Petals are two-sided sheets (the map material culls back faces), shaded a little darker behind.
    public static partial class MapFeatureMeshes
    {
        static readonly Color HerbLeaf   = new(0.30f, 0.52f, 0.22f);
        static readonly Color HerbDark   = new(0.20f, 0.40f, 0.17f);
        static readonly Color HerbGrey   = new(0.46f, 0.56f, 0.44f); // grey-green: poppies, thistles, strelitzia
        static readonly Color HerbWoolly = new(0.58f, 0.64f, 0.50f); // mullein, protea
        static readonly Color HerbStem   = new(0.34f, 0.50f, 0.22f);
        static readonly Color DarkHeart  = new(0.14f, 0.10f, 0.08f);
        static readonly Color GoldHeart  = new(0.98f, 0.80f, 0.25f);

        static void AddHerb(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant)
        {
            var petal = TryColor(plant.blossom, out var bl) ? bl : plant.Tint;
            petal.a = 1f;
            bool mixed = petal.r > 0.99f && petal.g > 0.99f && petal.b > 0.99f;
            switch (plant.shape)
            {
                case "Meadow":    HerbMeadow(b, rng, root, s); break;
                case "Sunflower": HerbSunflower(b, rng, root, s, petal); break;
                case "Spike":     HerbSpike(b, rng, root, s, petal); break;
                case "Bells":     HerbBells(b, rng, root, s, petal); break;
                case "Trumpet":   HerbTrumpet(b, rng, root, s, petal); break;
                case "Tulip":     HerbTulip(b, rng, root, s, petal); break;
                case "Poppy":     HerbPoppy(b, rng, root, s, petal); break;
                case "Cushion":   HerbCushion(b, rng, root, s, petal, plant.id == "saxifraga"); break; // (mi-g2)
                case "Mat":       HerbMat(b, rng, root, s, mixed ? new Color(0.97f, 0.96f, 0.9f) : petal); break;
                case "Cotton":    HerbCotton(b, rng, root, s); break;
                case "Heliconia": HerbHeliconia(b, rng, root, s, petal); break;
                case "Strelitzia":HerbStrelitzia(b, rng, root, s, petal); break;
                case "Ginger":    HerbGinger(b, rng, root, s, petal); break;
                case "Arum":      HerbArum(b, rng, root, s, petal); break;
                case "Orchid":    HerbOrchid(b, rng, root, s, petal); break;
                case "Pitcher":   HerbPitcher(b, rng, root, s, petal); break;
                case "Nepenthes": HerbNepenthes(b, rng, root, s, petal); break;
                case "Bromeliad": HerbBromeliad(b, rng, root, s, petal); break;
                case "Tank":      HerbBromeliad(b, rng, root, s, petal, pineapple: false); break;
                case "Rafflesia": HerbRafflesia(b, rng, root, s, petal); break;
                case "Protea":    HerbProtea(b, rng, root, s, petal); break;
                case "Chloranthus": HerbChloranthus(b, rng, root, s, petal); break;
                case "Avens":     HerbAvens(b, rng, root, s); break;
                case "Sprig":     HerbSprig(b, rng, root, s, mixed ? new Color(0.94f, 0.93f, 0.82f) : petal); break;
                case "Buttercup": HerbButtercup(b, rng, root, s, petal); break;
                case "Umbel":     HerbUmbel(b, rng, root, s, petal); break;
                case "Corymb":    HerbCorymb(b, rng, root, s, petal); break;
                case "Clover":    HerbClover(b, rng, root, s, petal); break;
                case "Thistle":   HerbThistle(b, rng, root, s, petal); break;
                case "Allium":    HerbAllium(b, rng, root, s, petal); break;
                case "Lily":      HerbLily(b, rng, root, s, petal); break;
                case "Mullein":   HerbMullein(b, rng, root, s, petal); break;
                case "Plume":     HerbPlume(b, rng, root, s, petal); break;
                case "Dock":      HerbDock(b, rng, root, s, petal); break;
                case "Nettle":    HerbNettle(b, rng, root, s); break;
                case "Torch":     HerbTorch(b, rng, root, s, petal); break;
                case "Tiers":     HerbTiers(b, rng, root, s, petal); break;
                default:          AddFlowers(b, rng, root, s, mixed ? Color.white : petal); break; // daisies
            }
        }

        // ---- Parts ----

        static Color Tone(Color c, float k) => new(c.r * k, c.g * k, c.b * k, 1f);
        static Color Vary(System.Random rng, Color c, float a = 0.06f) => Tone(c, Range(rng, 1f - a, 1f + a));
        static Vector3 Around(float a) => new(Mathf.Sin(a), 0f, Mathf.Cos(a));
        static float Turn(System.Random rng) => Range(rng, 0f, Mathf.PI * 2f);

        // A triangle seen from both sides: the side facing up (or out) as given, the other darker
        static void Sheet(Builder b, Vector3 p0, Vector3 p1, Vector3 p2, Color c)
        {
            var n = Vector3.Cross(p1 - p0, p2 - p0);
            if (n.sqrMagnitude < 1e-14f) return;
            n.Normalize();
            if (n.y < 0f) n = -n;
            var mid = (p0 + p1 + p2) / 3f;
            b.AddTri(p0, p1, p2, c, mid - n);
            b.AddTri(p0, p1, p2, Tone(c, 0.78f), mid + n);
        }

        // Leaf outlines (Blade): where along the midrib the margin's two corners stand and how wide
        // each is (of `width`), so a leaf reads as lanceolate, ovate or strap-shaped, not a wedge
        enum LeafCut { Lance, Ovate, Obovate, Strap }

        static (float t1, float w1, float t2, float w2, float mid) Outline(LeafCut cut) => cut switch
        {
            LeafCut.Ovate   => (0.24f, 1f, 0.6f, 0.78f, 0.42f),   // broad near the foot: docks, foxgloves, sunflowers
            LeafCut.Obovate => (0.36f, 0.8f, 0.72f, 1f, 0.55f),   // broad near the tip: clover leaflets, proteas
            LeafCut.Strap   => (0.16f, 0.9f, 0.76f, 0.78f, 0.48f), // long and even: orchids, bromeliads, tulips, paddles
            _               => (0.3f, 1f, 0.66f, 0.6f, 0.47f),    // lanceolate, tapering to a long point
        };

        // A leaf from `foot` along `dir`, `width` at its widest, its tip dropping `droop` below the
        // straight line. The midrib bends (rising a little, then drooping, and curving to one side),
        // the blade folds along it and twists toward the tip, and the margin runs through two
        // corners a side, so it has an outline rather than being one triangle; `wavy` ripples the
        // margin up and down (docks, nettles, thistles). Each leaf varies a little in size, angle,
        // twist and curl, by where it grows. 12 triangles, both sides (the underside darker).
        static void Blade(Builder b, Vector3 foot, Vector3 dir, float length, float width, float droop, Color c,
                          LeafCut cut = LeafCut.Lance, bool wavy = false)
        {
            dir.Normalize();
            float h1 = Hash01(foot + dir * 0.37f), h2 = Hash01(foot * 1.7f - dir), h3 = Hash01(dir * 3.1f + foot * 0.6f);
            length *= 0.88f + 0.24f * h1;
            width  *= 0.85f + 0.3f * h2;
            droop  *= 0.75f + 0.5f * h3;
            dir = Quaternion.AngleAxis((h3 - 0.5f) * 26f, Vector3.up) * dir; // no two leaves of a whorl quite alike
            var side = Vector3.Cross(Vector3.up, dir);
            side = side.sqrMagnitude < 1e-4f ? Vector3.right : side.normalized;
            var face = Vector3.Cross(dir, side).normalized; // the blade's upper side
            if (face.y < 0f) face = -face;
            float twist = (h2 - 0.5f) * 1.3f, curl = (h1 - 0.5f) * 0.3f * length, fold = width * 0.22f;
            Vector3 Rib(float t) => foot + dir * length * t + Vector3.up * length * 0.06f * Mathf.Sin(t * Mathf.PI)
                                    + Vector3.down * droop * t * t + side * curl * t * t;
            var (t1, w1, t2, w2, tm) = Outline(cut);
            Vector3 Edge(float t, float w, float sgn, float ripple)
            {
                float tw = twist * t;
                var across = side * Mathf.Cos(tw) + face * Mathf.Sin(tw);
                return Rib(t) + across * (w * width * sgn) - face * fold + Vector3.up * ripple;
            }
            float wave = wavy ? width * 0.35f : 0f;
            var mid = Rib(tm);
            var tip = Rib(1f);
            for (int k = -1; k <= 1; k += 2)
            {
                var e1 = Edge(t1, w1, k, wave * k);
                var e2 = Edge(t2, w2, k, -wave * k);
                var col = Tone(c, k < 0 ? 1.04f : 0.97f); // the two halves catch the light differently
                Sheet(b, foot, e1, mid, Tone(col, 0.94f)); // a little darker toward the stalk
                Sheet(b, mid, e1, e2, col);
                Sheet(b, mid, e2, tip, Tone(col, 1.03f));
            }
        }

        // Leaves spreading low around a point, rising `lift` (fraction of their length) toward the tip
        static void LeafRosette(Builder b, System.Random rng, Vector3 root, int count, float length, float width, float lift, float droop, Color c,
                                LeafCut cut = LeafCut.Lance, bool wavy = false)
        {
            float start = Turn(rng);
            for (int i = 0; i < count; i++)
            {
                float a = start + i * Mathf.PI * 2f / count + Range(rng, -0.25f, 0.25f);
                float k = Range(rng, 0.75f, 1.1f);
                Blade(b, root + Vector3.up * 0.002f, Around(a) + Vector3.up * lift * Range(rng, 0.7f, 1.3f), length * k, width * k,
                      droop * k * Range(rng, 0.7f, 1.3f), Vary(rng, c), cut, wavy);
            }
        }

        // A stem bowing a little sideways on its way up; returns its top
        static Vector3 Stem(Builder b, System.Random rng, Vector3 foot, float height, float radius, float lean, Color c)
        {
            var bow = Around(Turn(rng)) * lean * height;
            var mid = foot + Vector3.up * height * 0.5f + bow * 0.35f;
            var top = foot + Vector3.up * height + bow;
            AddLimb(b, foot - Vector3.up * 0.002f, mid, radius, radius * 0.85f, c);
            AddLimb(b, mid, top, radius * 0.85f, radius * 0.6f, c);
            return top;
        }

        static Vector3 Spread(System.Random rng, Vector3 root, float r) => root + new Vector3(Range(rng, -r, r), 0f, Range(rng, -r, r));

        // A cup of `n` petals from `basePt` opening along `axis`: rim radius r at `depth`, petal tips
        // flaring `flare` beyond it. Tulips, poppies, bells (axis down), trumpets, protea heads.
        static void Cup(Builder b, System.Random rng, Vector3 basePt, Vector3 axis, float r, float depth, int n, float flare, Color c)
        {
            axis.Normalize();
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            var v = Vector3.Cross(axis, u);
            Vector3 D(float t) => u * Mathf.Cos(t) + v * Mathf.Sin(t);
            float turn = Turn(rng), half = Mathf.PI / n * 1.15f; // petals overlap a little
            for (int k = 0; k < n; k++)
            {
                float a = turn + k * Mathf.PI * 2f / n;
                var col = Vary(rng, c, 0.05f);
                var foot = basePt + D(a) * r * 0.18f;
                var l    = basePt + axis * depth * 0.85f + D(a - half) * r;
                var rr   = basePt + axis * depth * 0.85f + D(a + half) * r;
                var tip  = basePt + axis * depth * (1f + 0.2f * flare) + D(a) * r * (1f + flare);
                Sheet(b, foot, l, tip, col);
                Sheet(b, foot, tip, rr, Tone(col, 0.95f));
            }
        }

        // Small flowers set round a stem from height h0 to h1, smaller toward the top: lupins,
        // sage, loosestrife, mullein
        static void FlowerSpike(Builder b, System.Random rng, Vector3 foot, Vector3 top, float r, int count, Color c, float budPale)
        {
            float a = Turn(rng);
            for (int i = 0; i < count; i++)
            {
                float t = i / (float)(count - 1);
                var at = Vector3.Lerp(foot, top, t);
                a += 2.4f; // golden angle: an even spiral
                float rr = r * Mathf.Lerp(1f, 0.45f, t);
                var out_ = Around(a);
                var col = Vary(rng, Color.Lerp(c, Color.Lerp(c, Color.white, 0.5f), t * budPale));
                AddGem(b, at + out_ * rr * 0.9f, new Vector3(rr, rr * 0.75f, rr), col, out_ + Vector3.up * 0.6f);
            }
        }

        // Tiny flowers over a ball (alliums, clover heads, leonotis whorls)
        static void FlowerBall(Builder b, System.Random rng, Vector3 centre, float r, int count, float bit, Color c, float upOnly = -1f)
        {
            for (int i = 0; i < count; i++)
            {
                float y = 1f - 2f * (i + 0.5f) / count;
                if (y < upOnly) continue;
                float rad = Mathf.Sqrt(1f - y * y), a = i * 2.39996f;
                var d = new Vector3(Mathf.Cos(a) * rad, y, Mathf.Sin(a) * rad);
                AddGem(b, centre + d * r, Vector3.one * bit, Vary(rng, c, 0.08f), d);
            }
        }

        // ---- Shapes ----

        // Meadow wildflowers: a grass tuft with a few different flowers in it
        static void HerbMeadow(Builder b, System.Random rng, Vector3 root, float s)
        {
            AddTuft(b, rng, root, s * 0.8f, Grass);
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.04f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.1f, 0.18f) * s, 0.004f * s, 0.15f, Vary(rng, HerbStem));
                switch (rng.Next(5))
                {
                    case 0: // ox-eye daisy
                        AddFlowerHead(b, rng, top, Range(rng, 0.03f, 0.04f) * s, new Color(0.97f, 0.96f, 0.92f), GoldHeart, Vector3.up);
                        break;
                    case 1: // clover
                        FlowerBall(b, rng, top, 0.016f * s, 14, 0.007f * s, rng.NextDouble() < 0.5 ? new Color(0.88f, 0.52f, 0.72f) : new Color(0.95f, 0.93f, 0.88f));
                        break;
                    case 2: // a small umbel
                        FlowerBall(b, rng, top, 0.026f * s, 26, 0.006f * s, new Color(0.96f, 0.95f, 0.9f), 0.55f);
                        break;
                    case 3: // a little spike (bugle, speedwell)
                        FlowerSpike(b, rng, top - Vector3.up * 0.05f * s, top + Vector3.up * 0.01f * s, 0.008f * s, 7, new Color(0.45f, 0.45f, 0.88f), 0.6f);
                        break;
                    default: // buttercup
                        Cup(b, rng, top, Vector3.up, 0.018f * s, 0.008f * s, 5, 0.1f, new Color(0.98f, 0.84f, 0.18f));
                        break;
                }
            }
        }

        // Sunflower: one tall stem with big leaves and one or two heavy heads turned to the side
        static void HerbSunflower(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            float h = Range(rng, 0.3f, 0.4f) * s;
            var top = Stem(b, rng, root, h, 0.008f * s, 0.06f, Vary(rng, HerbStem));
            float a = Turn(rng);
            for (int i = 0; i < 4; i++, a += 2.4f)
                Blade(b, Vector3.Lerp(root, top, 0.25f + i * 0.17f), Around(a) + Vector3.up * 0.2f, 0.09f * s, 0.04f * s, 0.03f * s, Vary(rng, HerbLeaf), LeafCut.Ovate);
            var face = (Around(Turn(rng)) + Vector3.up * 0.9f).normalized;
            AddFlowerHead(b, rng, top, Range(rng, 0.075f, 0.09f) * s, Vary(rng, petal, 0.04f), new Color(0.30f, 0.18f, 0.08f), face);
            if (rng.NextDouble() < 0.5)
            {
                var side = Stem(b, rng, Vector3.Lerp(root, top, 0.6f), 0.08f * s, 0.004f * s, 0.6f, HerbStem);
                AddFlowerHead(b, rng, side, 0.045f * s, petal, new Color(0.30f, 0.18f, 0.08f), (side - root).normalized + Vector3.up);
            }
        }

        // Lupins, sage, loosestrife: spires of small flowers over a clump of leaves
        static void HerbSpike(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(6, 9), 0.06f * s, 0.016f * s, 0.5f, 0.01f * s, HerbLeaf);
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.025f * s);
                float h = Range(rng, 0.2f, 0.3f) * s;
                var top = Stem(b, rng, foot, h, 0.005f * s, 0.08f, Vary(rng, HerbStem));
                FlowerSpike(b, rng, Vector3.Lerp(foot, top, 0.45f), top, 0.014f * s, rng.Next(12, 17), Vary(rng, petal), 0.7f);
            }
        }

        // Foxglove: a rosette of broad leaves and a tall stem of bells all on one side
        static void HerbBells(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(5, 8), 0.08f * s, 0.028f * s, 0.25f, 0.015f * s, HerbDark, LeafCut.Ovate);
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.02f * s);
                float h = Range(rng, 0.28f, 0.38f) * s;
                var top = Stem(b, rng, foot, h, 0.005f * s, 0.06f, Vary(rng, HerbStem));
                float face = Turn(rng);
                int n = rng.Next(7, 11);
                for (int k = 0; k < n; k++)
                {
                    float t = Mathf.Lerp(0.4f, 0.95f, k / (float)(n - 1));
                    var at = Vector3.Lerp(foot, top, t);
                    var dir = (Around(face + Range(rng, -0.7f, 0.7f)) * 0.7f + Vector3.down * 0.7f).normalized;
                    float r = Mathf.Lerp(0.016f, 0.008f, t) * s;
                    Cup(b, rng, at, dir, r, r * 2.2f, 5, 0.15f, Vary(rng, petal));
                }
            }
        }

        // Gentians: a low tuft with deep trumpets turned up to the sky
        static void HerbTrumpet(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(6, 9), 0.035f * s, 0.01f * s, 0.6f, 0.004f * s, HerbLeaf);
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.03f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.04f, 0.08f) * s, 0.004f * s, 0.2f, HerbStem);
                var dir = (Vector3.up + Around(Turn(rng)) * 0.3f).normalized;
                Cup(b, rng, top, dir, 0.022f * s, 0.05f * s, 5, 0.35f, Vary(rng, petal));
            }
        }

        // Tulips: broad grey-green leaves and a single closed goblet per stem
        static void HerbTulip(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.03f * s);
                float a = Turn(rng);
                for (int k = rng.Next(2, 4); k > 0; k--, a += 2.3f)
                    Blade(b, foot, Around(a) * 0.5f + Vector3.up, 0.11f * s, 0.022f * s, 0.04f * s, Vary(rng, HerbGrey), LeafCut.Strap);
                var top = Stem(b, rng, foot, Range(rng, 0.16f, 0.22f) * s, 0.005f * s, 0.05f, HerbStem);
                Cup(b, rng, top, Vector3.up, 0.024f * s, 0.05f * s, 6, -0.1f, Vary(rng, petal));
            }
        }

        // Poppies: wiry stems with wide open bowls of four petals round a black heart, and a nodding bud
        static void HerbPoppy(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(4, 7), 0.045f * s, 0.012f * s, 0.4f, 0.006f * s, HerbGrey, LeafCut.Lance, true); // (cut and ruffled)
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.035f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.12f, 0.2f) * s, 0.003f * s, 0.2f, HerbStem);
                var face = (Vector3.up + Around(Turn(rng)) * 0.35f).normalized;
                Cup(b, rng, top, face, Range(rng, 0.04f, 0.055f) * s, 0.018f * s, 4, 0.25f, Vary(rng, petal, 0.04f));
                AddGem(b, top + face * 0.006f * s, Vector3.one * 0.009f * s, DarkHeart, face);
            }
            var bud = Stem(b, rng, Spread(rng, root, 0.03f * s), 0.12f * s, 0.003f * s, 0.25f, HerbStem);
            AddGem(b, bud - Vector3.up * 0.01f * s, new Vector3(0.008f, 0.014f, 0.008f) * s, HerbGrey, Vector3.down);
        }

        // Moss campion, purple saxifrage: a tight green cushion studded with small flowers
        static void HerbCushion(Builder b, System.Random rng, Vector3 root, float s, Color petal, bool mat = false)
        {
            // Arctic-alpine cushion plants (mi-g2; Silene acaulis, Saxifraga oppositifolia photos):
            // a cushion of tightly packed leafy shoots whose tips stud the surface, covered in
            // small five-petalled flowers sitting on it. Moss campion (default) is one firm dome;
            // purple saxifrage (`mat`) is a looser, lower, irregular mat of trailing shoots, its
            // flowers larger and cup-shaped.
            float r = Range(rng, 0.055f, 0.075f) * s;
            var lumps = new List<(Vector3 c, float r, float h)>();
            if (mat)
            {
                float a0 = Turn(rng);
                for (int i = 0, n = rng.Next(3, 6); i < n; i++)
                {
                    float lr = r * Range(rng, 0.45f, 0.7f);
                    var c = root + Around(a0 + i * 2.39996f) * r * (i == 0 ? 0f : Range(rng, 0.45f, 0.8f)) + Vector3.up * lr * 0.05f;
                    lumps.Add((c, lr, 0.32f));
                }
            }
            else lumps.Add((root + Vector3.up * r * 0.15f, r, 0.45f));
            foreach (var (c, lr, h) in lumps) AddBlob(b, rng, c, lr, h, 1, Vary(rng, HerbDark));
            // the shoot tips: little crosses of leaves standing out of the surface
            var tip = Color.Lerp(HerbDark, HerbLeaf, 0.6f);
            Vector3 OnLump(out Vector3 n)
            {
                var (c, lr, h) = lumps[rng.Next(lumps.Count)];
                float a = Turn(rng), t = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.9f;
                var d = Around(a) * t;
                float y = Mathf.Sqrt(1f - t * t);
                n = new Vector3(d.x, y / h, d.z).normalized;
                return c + new Vector3(d.x * lr, y * lr * h, d.z * lr);
            }
            for (int i = mat ? 40 : 46; i > 0; i--)
            {
                var at = OnLump(out var n);
                float l = 0.007f * s * Range(rng, 0.8f, 1.2f), turn = Turn(rng);
                for (int k = 0; k < 4; k++)
                {
                    var d = (Around(turn + k * Mathf.PI * 0.5f) + n * 0.8f).normalized;
                    var side = Vector3.Cross(d, n).normalized * l * 0.3f;
                    Sheet(b, at - side, at + side, at + d * l, Vary(rng, tip, 0.1f));
                }
            }
            // the flowers: five broad petals round a darker eye
            float pr = (mat ? 0.015f : 0.013f) * s;
            for (int i = rng.Next(mat ? 20 : 44, mat ? 28 : 54); i > 0; i--)
            {
                var at = OnLump(out var n) + Vector3.up * 0.002f * s;
                var face = (n + Vector3.up).normalized;
                var (u, v) = Across(face);
                float turn = Turn(rng), cup = mat ? 0.45f : 0.15f;
                var col = Vary(rng, petal, 0.07f);
                for (int k = 0; k < 5; k++)
                {
                    float a = turn + k * Mathf.PI * 0.4f;
                    var o = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var w = (u * Mathf.Cos(a + 1.5708f) + v * Mathf.Sin(a + 1.5708f)) * pr * 0.42f;
                    var dir = (o + face * cup).normalized;
                    var mid = at + dir * pr * 0.6f;
                    var end = at + dir * pr;
                    Sheet(b, at, mid - w, end, Tone(col, 0.97f));
                    Sheet(b, at, end, mid + w, col);
                }
                Bead(b, at + face * pr * 0.08f, new Vector3(pr * 0.18f, pr * 0.1f, pr * 0.18f), Tone(petal, 0.55f), face, 0);
            }
        }

        // Mountain avens: a low mat of small leaves with white flowers on short stalks, and silky seed plumes
        static void HerbMat(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(9, 13), 0.045f * s, 0.012f * s, 0.05f, 0.002f * s, HerbDark, LeafCut.Strap, true); // (scalloped)
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.035f * s), Range(rng, 0.03f, 0.06f) * s, 0.003f * s, 0.2f, HerbStem);
                if (rng.NextDouble() < 0.75) AddFlowerHead(b, rng, top, 0.022f * s, Vary(rng, petal, 0.03f), GoldHeart, Vector3.up);
                else FlowerBall(b, rng, top + Vector3.up * 0.01f * s, 0.008f * s, 10, 0.006f * s, new Color(0.92f, 0.90f, 0.84f)); // seed plume
            }
        }

        // Cottongrass: a sedge tuft with white cotton balls nodding on thin stems
        static void HerbCotton(Builder b, System.Random rng, Vector3 root, float s)
        {
            AddTuft(b, rng, root, s * 1.1f, HerbLeaf);
            AddTuft(b, rng, Spread(rng, root, 0.02f * s), s * 0.9f, HerbLeaf);
            for (int i = rng.Next(4, 8); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.03f * s), Range(rng, 0.11f, 0.17f) * s, 0.0025f * s, 0.15f, HerbStem);
                FlowerBall(b, rng, top + Vector3.up * 0.012f * s, Range(rng, 0.01f, 0.014f) * s, 16, 0.0085f * s, new Color(0.98f, 0.98f, 0.96f));
            }
        }

        // A tall leaf on a long stalk, held up and out: heliconia, strelitzia, ginger, banana kin
        static void Paddle(Builder b, System.Random rng, Vector3 foot, float stalk, float length, float width, Color c)
        {
            float a = Turn(rng);
            var top = foot + Vector3.up * stalk + Around(a) * stalk * 0.25f;
            AddLimb(b, foot, top, 0.004f * length * 3f, 0.0025f * length * 3f, Tone(c, 0.85f));
            Blade(b, top, Around(a) * 0.55f + Vector3.up, length, width, length * 0.25f, Vary(rng, c), LeafCut.Strap);
        }

        // Heliconia (mi-g2; H. bihai, H. psittacorum, H. rostrata photos): a clump of banana-like
        // pseudostems, each carrying a few big oblong paddle leaves on long stalks in one plane;
        // the inflorescence is a zigzag of boat-shaped bracts set alternately in two ranks, red with
        // a yellow-green lip, either held erect or hanging (lobster-claw) from an arching stalk.
        static void HerbHeliconia(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            float plane = Turn(rng);
            var sheath = Tone(HerbStem, 0.9f);
            for (int i = 0, n = rng.Next(3, 6); i < n; i++)
            {
                var foot = Spread(rng, root, 0.035f * s);
                float H = Range(rng, 0.09f, 0.15f) * s;
                var top = foot + Vector3.up * H + Around(Turn(rng)) * H * 0.06f;
                AddLimb(b, foot - Vector3.up * 0.002f * s, top, 0.006f * s, 0.0045f * s, sheath);
                float pa = plane + Range(rng, -0.4f, 0.4f);
                for (int k = 0, m = rng.Next(2, 4); k < m; k++)
                {
                    var at = Vector3.Lerp(foot, top, 0.65f + 0.35f * k / Mathf.Max(1, m - 1));
                    var side = Around(pa + (k % 2 == 0 ? 0f : Mathf.PI));
                    var stalkTop = at + (side * 0.35f + Vector3.up).normalized * Range(rng, 0.05f, 0.08f) * s;
                    AddLimb(b, at, stalkTop, 0.0025f * s, 0.002f * s, sheath);
                    Blade(b, stalkTop, side * 0.8f + Vector3.up * 0.8f, Range(rng, 0.13f, 0.17f) * s, 0.05f * s, 0.04f * s,
                          Vary(rng, HerbLeaf, 0.07f), LeafCut.Strap);
                }
            }
            var lip = new Color(0.95f, 0.82f, 0.25f);
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.025f * s);
                bool hanging = rng.NextDouble() < 0.4;
                float H = Range(rng, 0.26f, 0.33f) * s;
                var top = Stem(b, rng, foot, H, 0.004f * s, 0.05f, HerbStem);
                float a = Turn(rng);
                Vector3 axis = Vector3.up, start = top;
                if (hanging)
                {
                    var over = top + Around(a) * 0.03f * s + Vector3.up * 0.01f * s;
                    AddLimb(b, top, over, 0.003f * s, 0.0025f * s, Tone(petal, 0.6f));
                    start = over; axis = Vector3.down;
                }
                int nb = rng.Next(5, 8);
                float len = 0.15f * s, step = len / nb;
                var side0 = Around(a + Mathf.PI * 0.5f);
                var prev = start;
                for (int k = 0; k < nb; k++)
                {
                    float sg = k % 2 == 0 ? 1f : -1f;
                    var at = start + axis * step * (k + 0.5f) + side0 * sg * step * 0.25f;
                    AddLimb(b, prev, at, 0.0022f * s, 0.002f * s, Tone(petal, 0.85f)); // the zigzag rachis
                    prev = at;
                    float bl = Mathf.Lerp(0.075f, 0.045f, k / (float)nb) * s;
                    // the bract points out to its side and opens upward, whichever way the spike hangs
                    var d = (side0 * sg + Vector3.up * (hanging ? 0.25f : 0.7f)).normalized;
                    var w = Vector3.Cross(Vector3.up, d).normalized * bl * 0.3f;
                    var keel = at + d * bl * 0.45f - Vector3.up * bl * 0.24f;
                    var rimMid = at + d * bl * 0.5f + Vector3.up * bl * 0.06f;
                    var tip = at + d * bl;
                    var col = Vary(rng, Tone(petal, 1.15f), 0.05f);
                    var lc = Color.Lerp(col, lip, 0.5f);
                    Sheet(b, at, rimMid + w, keel, col);
                    Sheet(b, at, keel, rimMid - w, Tone(col, 0.92f));
                    Sheet(b, rimMid + w, tip, keel, lc);
                    Sheet(b, keel, tip, rimMid - w, Tone(lc, 0.92f));
                    if (k % 2 == 0) Sliver(b, at + d * bl * 0.3f + Vector3.up * bl * 0.05f, at + d * bl * 0.55f + Vector3.up * bl * 0.25f, bl * 0.08f, lip);
                }
            }
        }

        // Bird of paradise: stiff grey-green paddles; each flower a beak held sideways under an orange crest
        static void HerbStrelitzia(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(4, 7); i > 0; i--)
                Paddle(b, rng, Spread(rng, root, 0.025f * s), Range(rng, 0.09f, 0.14f) * s, 0.1f * s, 0.026f * s, HerbGrey);
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.02f * s), Range(rng, 0.18f, 0.24f) * s, 0.004f * s, 0.04f, HerbGrey);
                var dir = Around(Turn(rng));
                AddGem(b, top + dir * 0.02f * s, new Vector3(0.007f, 0.026f, 0.007f) * s, new Color(0.36f, 0.42f, 0.30f), dir + Vector3.up * 0.15f); // the beak
                for (int k = 0; k < 3; k++)
                {
                    var crest = top + dir * (0.012f + 0.008f * k) * s + Vector3.up * 0.008f * s;
                    AddGem(b, crest + Vector3.up * 0.012f * s, new Vector3(0.004f, 0.016f, 0.004f) * s, Vary(rng, petal), Vector3.up + dir * (0.6f - 0.3f * k));
                }
                AddGem(b, top + dir * 0.03f * s + Vector3.up * 0.01f * s, new Vector3(0.004f, 0.01f, 0.004f) * s, new Color(0.25f, 0.30f, 0.80f), Vector3.up + dir); // blue tongue
            }
        }

        // Gingers: leafy canes with red flower cones pushing up at their feet
        static void HerbGinger(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(3, 5); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.035f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.12f, 0.18f) * s, 0.0035f * s, 0.12f, HerbLeaf);
                float a = Turn(rng);
                for (int k = 0; k < 5; k++, a += Mathf.PI)
                    Blade(b, Vector3.Lerp(foot, top, 0.35f + k * 0.15f), Around(a) + Vector3.up * 0.25f, 0.05f * s, 0.011f * s, 0.015f * s, Vary(rng, HerbLeaf));
            }
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var at = Spread(rng, root, 0.045f * s);
                AddGem(b, at + Vector3.up * 0.02f * s, new Vector3(0.012f, 0.024f, 0.012f) * s, Vary(rng, petal), Vector3.up);
                AddGem(b, at + Vector3.up * 0.042f * s, new Vector3(0.006f, 0.008f, 0.006f) * s, GoldHeart, Vector3.up);
            }
        }

        // Giant arums: thick stalks under big arrowhead leaves, and a pale hooded spathe
        static void HerbArum(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(3, 5); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.03f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.12f, 0.2f) * s, 0.005f * s, 0.1f, HerbStem);
                var dir = Around(Turn(rng));
                var side = Vector3.Cross(Vector3.up, dir) * 0.03f * s;
                var c = Vary(rng, HerbLeaf);
                // an arrowhead: the point drooping, broad shoulders, and two back lobes flaring
                // either side of the stalk, the blade folded a little along its midrib
                var mid = top + dir * 0.032f * s + Vector3.up * 0.003f * s;
                var tip = top + dir * 0.075f * s + Vector3.down * 0.026f * s;
                for (int k = -1; k <= 1; k += 2)
                {
                    var shoulder = top + dir * 0.022f * s + side * k * Range(rng, 0.9f, 1.1f) + Vector3.down * 0.007f * s;
                    var lobe = top - dir * 0.03f * s + side * k * 0.75f + Vector3.down * 0.012f * s;
                    var col = Tone(c, k < 0 ? 1.04f : 0.96f);
                    Sheet(b, top, lobe, shoulder, Tone(col, 0.92f));
                    Sheet(b, top, shoulder, mid, col);
                    Sheet(b, mid, shoulder, tip, Tone(col, 1.03f));
                }
            }
            var at = Spread(rng, root, 0.02f * s);
            var head = Stem(b, rng, at, 0.1f * s, 0.005f * s, 0.1f, HerbStem);
            Cup(b, rng, head, Vector3.up + Around(Turn(rng)) * 0.3f, 0.016f * s, 0.05f * s, 3, -0.2f, Vary(rng, petal));
            AddLimb(b, head, head + Vector3.up * 0.04f * s, 0.005f * s, 0.003f * s, new Color(0.95f, 0.85f, 0.55f));
        }

        // Orchids: strap leaves and an arching spray of flowers, each with a darker lip
        static void HerbOrchid(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            float a = Turn(rng);
            for (int k = rng.Next(2, 4); k > 0; k--, a += 2.2f)
                Blade(b, root, Around(a) + Vector3.up * 0.3f, 0.07f * s, 0.016f * s, 0.02f * s, Vary(rng, HerbDark), LeafCut.Strap);
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var dir = Around(Turn(rng));
                var top = root + Vector3.up * 0.15f * s + dir * 0.04f * s;
                var end = top + dir * 0.07f * s - Vector3.up * 0.03f * s;
                AddLimb(b, root, top, 0.003f * s, 0.0025f * s, HerbStem);
                AddLimb(b, top, end, 0.0025f * s, 0.0015f * s, HerbStem);
                for (int k = 0, n = rng.Next(4, 7); k < n; k++)
                {
                    float t = k / (float)(n - 1);
                    var at = t < 0.4f ? Vector3.Lerp(Vector3.Lerp(root, top, 0.75f), top, t / 0.4f) : Vector3.Lerp(top, end, (t - 0.4f) / 0.6f);
                    var face = (dir + Vector3.up * 0.6f + Around(Turn(rng)) * 0.2f).normalized;
                    var c = Vary(rng, petal, 0.05f);
                    AddFlowerHead(b, rng, at - Vector3.up * 0.008f * s, 0.02f * s, c, Color.Lerp(c, Color.white, 0.5f), face);
                    AddGem(b, at - Vector3.up * 0.014f * s + dir * 0.006f * s, new Vector3(0.008f, 0.005f, 0.008f) * s, Tone(c, 0.65f), face);
                }
            }
        }

        // Trumpet pitchers: upright green funnels flushed red at the mouth, each under a little hood
        static void HerbPitcher(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(4, 8); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.035f * s);
                float h = Range(rng, 0.12f, 0.22f) * s;
                var lean = Around(Turn(rng)) * h * 0.12f;
                var mid = foot + Vector3.up * h * 0.55f + lean * 0.5f;
                var top = foot + Vector3.up * h + lean;
                var green = Vary(rng, new Color(0.50f, 0.62f, 0.26f));
                AddLimb(b, foot, mid, 0.004f * s, 0.008f * s, green);
                AddLimb(b, mid, top, 0.008f * s, 0.014f * s, Color.Lerp(green, petal, 0.65f));
                var hood = top + lean.normalized * 0.012f * s + Vector3.up * 0.016f * s;
                var side = Vector3.Cross(Vector3.up, lean.normalized) * 0.014f * s;
                Sheet(b, top + side, top - side, hood, Vary(rng, petal)); // the lid
            }
            var flower = Stem(b, rng, Spread(rng, root, 0.02f * s), 0.12f * s, 0.003f * s, 0.2f, HerbStem);
            Cup(b, rng, flower, Vector3.down, 0.02f * s, 0.016f * s, 5, 0.1f, Vary(rng, petal));
        }

        // Monkey cups: a scrambling leafy stem with pitchers hanging from tendrils
        static void HerbNepenthes(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root + Vector3.up * 0.03f * s, rng.Next(6, 9), 0.07f * s, 0.018f * s, 0.15f, 0.02f * s, HerbLeaf, LeafCut.Strap);
            AddLimb(b, root, root + Vector3.up * 0.04f * s, 0.005f * s, 0.004f * s, HerbStem);
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var dir = Around(Turn(rng));
                var hang = root + dir * Range(rng, 0.05f, 0.08f) * s + Vector3.up * Range(rng, 0.005f, 0.03f) * s;
                AddLimb(b, root + Vector3.up * 0.03f * s + dir * 0.03f * s, hang + Vector3.up * 0.03f * s, 0.0015f * s, 0.0015f * s, HerbStem); // tendril
                var c = Vary(rng, Color.Lerp(new Color(0.55f, 0.62f, 0.28f), petal, Range(rng, 0.4f, 0.9f)));
                AddLimb(b, hang, hang + Vector3.up * 0.014f * s, 0.009f * s, 0.012f * s, c);
                AddLimb(b, hang + Vector3.up * 0.014f * s, hang + Vector3.up * 0.03f * s, 0.012f * s, 0.008f * s, c);
                Sheet(b, hang + Vector3.up * 0.03f * s + dir * 0.008f * s, hang + Vector3.up * 0.03f * s - dir * 0.008f * s,
                      hang + Vector3.up * 0.04f * s - dir * 0.012f * s, Tone(c, 1.1f)); // lid
            }
        }

        // Bromeliads: a stiff star of strap leaves, the inner ones blushing, round the pineapple's fruit
        // or (tank bromeliads: Guzmania, Aechmea, Vriesea) a spike of bright bracts
        static void HerbBromeliad(Builder b, System.Random rng, Vector3 root, float s, Color petal, bool pineapple = true)
        {
            int n = rng.Next(10, 15);
            float start = Turn(rng);
            for (int k = 0; k < n; k++)
            {
                float a = start + k * 2.4f;
                bool inner = k >= n - 4;
                var c = inner ? Color.Lerp(HerbLeaf, petal, 0.6f) : HerbLeaf;
                Blade(b, root + Vector3.up * 0.004f * s, Around(a) * (inner ? 0.5f : 1f) + Vector3.up * (inner ? 1f : 0.55f),
                      (inner ? 0.06f : 0.085f) * s, 0.013f * s, 0.012f * s, Vary(rng, c), LeafCut.Strap);
            }
            if (pineapple) { BromeliadFruit(b, rng, root + Vector3.up * 0.01f * s, s, petal); return; } // the fruit on its stalk above red bracts
            var foot = root + Vector3.up * 0.01f * s;
            var top = Stem(b, rng, foot, 0.075f * s, 0.004f * s, 0.03f, HerbStem);
            for (int k = 0; k < 12; k++) // bracts overlapping up the spike, smaller toward the top
            {
                float t = k / 11f;
                Blade(b, Vector3.Lerp(foot + Vector3.up * 0.02f * s, top, t), Around(start + k * 2.4f) * 0.55f + Vector3.up,
                      Mathf.Lerp(0.034f, 0.012f, t) * s, 0.009f * s, 0.002f * s, Vary(rng, petal, 0.05f));
            }
        }

        // Corpse lily: one enormous five-lobed flower on the forest floor, warted white, among vines
        static void HerbRafflesia(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            var centre = root + Vector3.up * 0.012f * s;
            float r = Range(rng, 0.08f, 0.1f) * s, turn = Turn(rng);
            for (int k = 0; k < 5; k++)
            {
                float a = turn + k * Mathf.PI * 0.4f;
                var c = Vary(rng, petal, 0.05f);
                var l = centre + Around(a - 0.55f) * r * 0.6f;
                var rr = centre + Around(a + 0.55f) * r * 0.6f;
                var tip = centre + Around(a) * r - Vector3.up * 0.006f * s;
                var tl = centre + Around(a - 0.35f) * r * 0.95f - Vector3.up * 0.004f * s;
                var tr = centre + Around(a + 0.35f) * r * 0.95f - Vector3.up * 0.004f * s;
                Sheet(b, centre, l, tl, c); Sheet(b, centre, tl, tip, c);
                Sheet(b, centre, tip, tr, Tone(c, 0.96f)); Sheet(b, centre, tr, rr, Tone(c, 0.96f));
                for (int w = 0; w < 4; w++)
                {
                    var at = centre + Around(a + Range(rng, -0.4f, 0.4f)) * r * Range(rng, 0.45f, 0.85f) + Vector3.up * 0.002f * s;
                    AddGem(b, at, new Vector3(0.006f, 0.003f, 0.006f) * s, new Color(0.95f, 0.88f, 0.84f), Vector3.up);
                }
            }
            Cup(b, rng, centre - Vector3.up * 0.004f * s, Vector3.up, r * 0.32f, 0.018f * s, 8, -0.15f, Tone(petal, 0.8f)); // the central well
            AddGem(b, centre + Vector3.up * 0.012f * s, new Vector3(r * 0.22f, 0.002f * s, r * 0.22f), new Color(0.25f, 0.10f, 0.08f), Vector3.up);
            for (int i = rng.Next(2, 4); i > 0; i--) // the host vine
            {
                var a = Spread(rng, root, 0.1f * s);
                AddLimb(b, a, Spread(rng, root, 0.1f * s) + Vector3.up * 0.004f * s, 0.004f * s, 0.003f * s, new Color(0.36f, 0.28f, 0.20f));
            }
        }

        // King protea: a few woody stems with grey leaves, each crowned by a huge cup of pink bracts
        static void HerbProtea(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.03f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.13f, 0.2f) * s, 0.006f * s, 0.15f, new Color(0.40f, 0.30f, 0.24f));
                float a = Turn(rng);
                for (int k = 0; k < 5; k++, a += 2.4f)
                    Blade(b, Vector3.Lerp(foot, top, 0.3f + k * 0.13f), Around(a) + Vector3.up * 0.8f, 0.045f * s, 0.014f * s, 0.005f * s, Vary(rng, HerbWoolly), LeafCut.Obovate);
                var face = (Vector3.up + Around(Turn(rng)) * 0.4f).normalized;
                Cup(b, rng, top, face, 0.045f * s, 0.03f * s, 12, 0.45f, Tone(Vary(rng, petal), 1.15f)); // wide open, so the pink inside shows
                FlowerBall(b, rng, top + face * 0.014f * s, 0.016f * s, 26, 0.0075f * s, new Color(0.97f, 0.93f, 0.86f), -0.2f);
            }
        }

        // The first flowering herbs (and chloranthoids): leafy sprigs with tiny petal-less flowers in clusters
        static void HerbSprig(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.03f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.08f, 0.13f) * s, 0.003f * s, 0.2f, HerbStem);
                float a = Turn(rng);
                for (int k = 0; k < 3; k++, a += 1.6f)
                {
                    var at = Vector3.Lerp(foot, top, 0.3f + k * 0.22f);
                    Blade(b, at, Around(a) + Vector3.up * 0.3f, 0.04f * s, 0.012f * s, 0.006f * s, Vary(rng, HerbLeaf), LeafCut.Ovate);
                    Blade(b, at, Around(a + Mathf.PI) + Vector3.up * 0.3f, 0.04f * s, 0.012f * s, 0.006f * s, Vary(rng, HerbLeaf), LeafCut.Ovate);
                }
                for (int k = rng.Next(4, 7); k > 0; k--)
                    AddGem(b, top + new Vector3(Range(rng, -1f, 1f), Range(rng, -0.3f, 0.8f), Range(rng, -1f, 1f)) * 0.012f * s,
                           Vector3.one * 0.0065f * s, Vary(rng, petal, 0.08f), Vector3.up);
            }
        }

        // Buttercups and marsh marigolds: lobed leaves low, glossy open cups of five petals on thin stems
        static void HerbButtercup(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(5, 8), 0.04f * s, 0.02f * s, 0.25f, 0.006f * s, HerbLeaf, LeafCut.Obovate, true); // (lobed)
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.03f * s), Range(rng, 0.07f, 0.14f) * s, 0.0028f * s, 0.25f, HerbStem);
                var face = (Vector3.up + Around(Turn(rng)) * 0.3f).normalized;
                Cup(b, rng, top, face, Range(rng, 0.022f, 0.03f) * s, 0.01f * s, 5, 0.12f, Vary(rng, petal, 0.04f));
                AddGem(b, top + face * 0.006f * s, Vector3.one * 0.006f * s, Color.Lerp(petal, new Color(0.6f, 0.7f, 0.2f), 0.5f), face);
            }
        }

        // Feathery leaves: a midrib with small leaflets in pairs along it (yarrow, angelica, carrot kin)
        static void FeatheryLeaf(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float length, Color c)
        {
            dir = (dir.normalized + Vector3.up * 0.35f).normalized;
            var tip = foot + dir * length + Vector3.down * length * 0.2f;
            AddLimb(b, foot, tip, 0.0012f * length * 20f, 0.0006f * length * 20f, c);
            var side = Vector3.Cross(Vector3.up, dir).normalized;
            for (int k = 1; k <= 4; k++)
            {
                float t = k / 5f, len = length * 0.32f * (1f - t * 0.6f);
                var at = Vector3.Lerp(foot, tip, t);
                Blade(b, at, side + dir * 0.6f, len, len * 0.22f, len * 0.15f, Vary(rng, c, 0.05f));
                Blade(b, at, -side + dir * 0.6f, len, len * 0.22f, len * 0.15f, Vary(rng, c, 0.05f));
            }
        }

        // Angelica and other umbellifers: a domed umbrella of fine rays, each ending in a small
        // rounded cluster of tiny flowers, so the head reads as one lacy dome rather than spokes
        static void HerbUmbel(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            float a0 = Turn(rng);
            for (int k = rng.Next(4, 7); k > 0; k--, a0 += 2.4f)
                FeatheryLeaf(b, rng, root, Around(a0), Range(rng, 0.05f, 0.07f) * s, Vary(rng, HerbDark));
            for (int i = rng.Next(1, 4); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.025f * s), Range(rng, 0.16f, 0.26f) * s, 0.0035f * s, 0.08f, HerbStem);
                FeatheryLeaf(b, rng, Vector3.Lerp(root, top, 0.5f), Around(Turn(rng)), 0.035f * s, HerbLeaf);
                float r = Range(rng, 0.026f, 0.034f) * s;
                int rays = rng.Next(11, 16);
                for (int k = 0; k < rays; k++)
                {
                    // ray ends spread over a shallow dome: the inner rays shorter and steeper
                    float t = Mathf.Sqrt((k + 0.5f) / rays), a = k * 2.39996f;
                    var end = top + Around(a) * r * t + Vector3.up * (0.022f * s - r * 0.45f * t * t) * Range(rng, 0.95f, 1.05f);
                    AddLimb(b, top, end, 0.0009f * s, 0.0007f * s, HerbStem);
                    int n = rng.Next(7, 11);
                    for (int f = 0; f < n; f++) // the umbellet: tiny florets in a little dome
                    {
                        float fa = f * 2.39996f + a, fr = Mathf.Sqrt((f + 0.5f) / n) * 0.0075f * s;
                        var at = end + Around(fa) * fr + Vector3.up * (0.004f * s - fr * 0.35f);
                        AddGem(b, at, new Vector3(0.0034f, 0.0022f, 0.0034f) * s, Vary(rng, Color.Lerp(petal, new Color(0.9f, 0.92f, 0.78f), Range(rng, 0f, 0.25f)), 0.04f), Vector3.up);
                    }
                }
            }
        }

        // Yarrow: a stem forking near the top into short stalks that all end at one height,
        // carrying a dense, nearly flat cap of tiny florets
        static void HerbCorymb(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            float a0 = Turn(rng);
            for (int k = rng.Next(5, 8); k > 0; k--, a0 += 2.4f)
                FeatheryLeaf(b, rng, root, Around(a0), Range(rng, 0.035f, 0.05f) * s, Vary(rng, HerbDark));
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.03f * s);
                float h = Range(rng, 0.12f, 0.18f) * s;
                var fork = Stem(b, rng, foot, h * 0.82f, 0.003f * s, 0.06f, HerbStem);
                FeatheryLeaf(b, rng, Vector3.Lerp(foot, fork, 0.45f), Around(Turn(rng)), 0.03f * s, HerbLeaf);
                var cap = new Vector3(fork.x, foot.y + h, fork.z);
                float r = Range(rng, 0.02f, 0.028f) * s;
                for (int k = 0, n = rng.Next(4, 6); k < n; k++)
                    AddLimb(b, fork, cap + Around(k * 2.39996f) * r * 0.55f - Vector3.up * 0.004f * s, 0.0012f * s, 0.0009f * s, HerbStem);
                int florets = rng.Next(34, 46);
                for (int f = 0; f < florets; f++)
                {
                    float t = Mathf.Sqrt((f + 0.5f) / florets), fa = f * 2.39996f;
                    var at = cap + Around(fa) * r * t * Range(rng, 0.9f, 1.05f) + Vector3.up * (-r * 0.18f * t * t + Range(rng, -0.001f, 0.001f) * s);
                    AddGem(b, at, new Vector3(0.0036f, 0.0024f, 0.0036f) * s, Vary(rng, Color.Lerp(petal, new Color(0.92f, 0.88f, 0.78f), Range(rng, 0f, 0.3f)), 0.04f), Vector3.up);
                }
            }
        }

        // Clover: a low mat of three-part leaves and round pink (or white) flower heads
        static void HerbClover(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(6, 10); i > 0; i--)
            {
                var at = Spread(rng, root, 0.05f * s) + Vector3.up * Range(rng, 0.01f, 0.03f) * s;
                float a = Turn(rng);
                var c = Vary(rng, HerbLeaf);
                for (int k = 0; k < 3; k++, a += Mathf.PI * 2f / 3f) // trefoil
                    Blade(b, at, Around(a) + Vector3.up * 0.1f, 0.018f * s, 0.009f * s, 0.002f * s, c, LeafCut.Obovate);
            }
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.04f * s), Range(rng, 0.04f, 0.08f) * s, 0.0025f * s, 0.2f, HerbStem);
                FlowerBall(b, rng, top + Vector3.up * 0.008f * s, 0.013f * s, 16, 0.0065f * s, petal, -0.3f);
            }
        }

        // Thistles: spiny grey leaves and branched stems topped by purple brushes on green bulbs
        static void HerbThistle(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(6, 9), 0.07f * s, 0.016f * s, 0.3f, 0.012f * s, HerbGrey, LeafCut.Lance, true); // (spiny-lobed)
            var top = Stem(b, rng, root, Range(rng, 0.18f, 0.26f) * s, 0.006f * s, 0.06f, HerbGrey);
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var from = Vector3.Lerp(root, top, Range(rng, 0.55f, 0.9f));
                var head = i == 1 ? top : from + Around(Turn(rng)) * 0.04f * s + Vector3.up * 0.05f * s;
                if (i != 1) AddLimb(b, from, head, 0.003f * s, 0.0025f * s, HerbGrey);
                AddGem(b, head, new Vector3(0.012f, 0.012f, 0.012f) * s, Vary(rng, new Color(0.42f, 0.52f, 0.32f)), Vector3.up); // the spiny bulb
                for (int k = 0; k < 9; k++)
                {
                    var d = (Vector3.up * 1.6f + Around(k * 0.7f) * Range(rng, 0.2f, 0.8f)).normalized;
                    AddLimb(b, head, head + d * 0.018f * s, 0.004f * s, 0.0015f * s, Vary(rng, petal, 0.06f));
                }
            }
        }

        // Wild onions: thin leaves and straight stems carrying globes of small flowers
        static void HerbAllium(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            AddTuft(b, rng, root, s * 0.9f, HerbGrey);
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var top = Stem(b, rng, Spread(rng, root, 0.03f * s), Range(rng, 0.14f, 0.22f) * s, 0.0028f * s, 0.05f, HerbStem);
                FlowerBall(b, rng, top + Vector3.up * 0.018f * s, Range(rng, 0.018f, 0.026f) * s, 30, 0.006f * s, petal);
            }
        }

        // Lilies: a tall stem in whorls of narrow leaves, the big flowers at the top facing out and down
        static void HerbLily(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.025f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.24f, 0.32f) * s, 0.005f * s, 0.05f, HerbStem);
                for (int w = 0; w < 4; w++)
                {
                    float a = Turn(rng);
                    for (int k = 0; k < 4; k++, a += Mathf.PI * 0.5f)
                        Blade(b, Vector3.Lerp(foot, top, 0.2f + w * 0.15f), Around(a) + Vector3.up * 0.6f, 0.045f * s, 0.008f * s, 0.006f * s, Vary(rng, HerbLeaf));
                }
                float f = Turn(rng);
                for (int k = rng.Next(2, 4); k > 0; k--, f += 2.2f)
                {
                    var at = top + Around(f) * 0.025f * s;
                    AddLimb(b, top, at, 0.002f * s, 0.002f * s, HerbStem);
                    var dir = (Around(f) + Vector3.down * 0.3f).normalized;
                    var c = Vary(rng, petal, 0.04f);
                    Cup(b, rng, at, dir, 0.03f * s, 0.035f * s, 6, 0.5f, c); // the recurved petals
                    for (int d = 0; d < 3; d++)
                        AddGem(b, at + dir * 0.02f * s + Around(Turn(rng)) * 0.008f * s, Vector3.one * 0.003f * s, Tone(c, 0.35f), dir);
                }
            }
        }

        // Mullein: a big woolly rosette and a single stout spike packed with yellow flowers
        static void HerbMullein(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(6, 9), 0.08f * s, 0.032f * s, 0.15f, 0.006f * s, HerbWoolly, LeafCut.Ovate);
            float h = Range(rng, 0.28f, 0.38f) * s;
            var top = Stem(b, rng, root, h, 0.008f * s, 0.04f, HerbWoolly);
            FlowerSpike(b, rng, Vector3.Lerp(root, top, 0.4f), top, 0.014f * s, 22, petal, 0.2f);
        }

        // Goldenrod: leafy stems ending in arching plumes of tiny yellow flowers
        static void HerbPlume(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(2, 5); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.035f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.16f, 0.24f) * s, 0.004f * s, 0.08f, HerbStem);
                float a = Turn(rng);
                for (int k = 0; k < 4; k++, a += 2.4f)
                    Blade(b, Vector3.Lerp(foot, top, 0.2f + k * 0.15f), Around(a) + Vector3.up * 0.5f, 0.04f * s, 0.008f * s, 0.006f * s, Vary(rng, HerbLeaf));
                for (int br = rng.Next(3, 5); br > 0; br--, a += 1.9f)
                {
                    var start = top - Vector3.up * Range(rng, 0f, 0.03f) * s;
                    var mid = start + (Around(a) * 0.6f + Vector3.up) .normalized * 0.03f * s;
                    var end = mid + Around(a) * 0.03f * s - Vector3.up * 0.012f * s;
                    for (int k = 0; k < 7; k++)
                    {
                        float t = k / 6f;
                        var at = t < 0.5f ? Vector3.Lerp(start, mid, t * 2f) : Vector3.Lerp(mid, end, t * 2f - 1f);
                        AddGem(b, at + Vector3.up * 0.004f * s, Vector3.one * 0.0055f * s, Vary(rng, petal, 0.08f), Vector3.up);
                    }
                }
            }
        }

        // Docks and sorrels: broad leaves and branched spikes of rusty seed clusters
        static void HerbDock(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            LeafRosette(b, rng, root, rng.Next(5, 8), 0.07f * s, 0.022f * s, 0.35f, 0.01f * s, HerbLeaf, LeafCut.Strap, true); // (wavy-edged)
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.02f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.18f, 0.26f) * s, 0.004f * s, 0.06f, Color.Lerp(HerbStem, petal, 0.4f));
                FlowerSpike(b, rng, Vector3.Lerp(foot, top, 0.5f), top, 0.008f * s, 16, petal, 0f);
                for (int k = rng.Next(1, 3); k > 0; k--)
                {
                    var from = Vector3.Lerp(foot, top, Range(rng, 0.5f, 0.7f));
                    var end = from + (Around(Turn(rng)) * 0.5f + Vector3.up).normalized * 0.06f * s;
                    AddLimb(b, from, end, 0.0025f * s, 0.0015f * s, HerbStem);
                    FlowerSpike(b, rng, Vector3.Lerp(from, end, 0.3f), end, 0.006f * s, 7, petal, 0f);
                }
            }
        }

        // Nettles: upright stems in pairs of toothed leaves, no flowers to speak of
        static void HerbNettle(Builder b, System.Random rng, Vector3 root, float s)
        {
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.035f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.12f, 0.2f) * s, 0.003f * s, 0.1f, HerbDark);
                float a = Turn(rng);
                for (int k = 0; k < 4; k++, a += Mathf.PI * 0.5f)
                {
                    var at = Vector3.Lerp(foot, top, 0.25f + k * 0.22f);
                    float len = Mathf.Lerp(0.045f, 0.025f, k / 3f) * s;
                    var c = Vary(rng, k == 3 ? HerbLeaf : HerbDark);
                    Blade(b, at, Around(a) + Vector3.up * 0.2f, len, len * 0.35f, len * 0.25f, c, LeafCut.Ovate, true); // (toothed)
                    Blade(b, at, Around(a + Mathf.PI) + Vector3.up * 0.2f, len, len * 0.35f, len * 0.25f, c, LeafCut.Ovate, true);
                }
            }
        }

        // Red-hot pokers: grassy leaves and torches of hanging tubes, red at the top and yellow below
        static void HerbTorch(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            AddTuft(b, rng, root, s * 1.2f, HerbGrey);
            AddTuft(b, rng, Spread(rng, root, 0.02f * s), s, HerbGrey);
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.025f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.2f, 0.28f) * s, 0.004f * s, 0.04f, HerbStem);
                var low = top - Vector3.up * 0.06f * s;
                float a = Turn(rng);
                for (int k = 0; k < 18; k++, a += 2.4f)
                {
                    float t = k / 17f;
                    var c = Color.Lerp(new Color(0.98f, 0.86f, 0.30f), petal, Mathf.SmoothStep(0.2f, 0.8f, t));
                    var at = Vector3.Lerp(low, top, t) + Around(a) * 0.008f * s * (1f - 0.4f * t);
                    AddGem(b, at, new Vector3(0.004f, 0.011f, 0.004f) * s, Vary(rng, c, 0.05f), Around(a) * 0.4f + Vector3.down);
                }
            }
        }

        // Lion's ear: a tall square stem threaded with round whorls of orange flowers
        static void HerbTiers(Builder b, System.Random rng, Vector3 root, float s, Color petal)
        {
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = Spread(rng, root, 0.025f * s);
                var top = Stem(b, rng, foot, Range(rng, 0.26f, 0.34f) * s, 0.004f * s, 0.05f, HerbStem);
                int tiers = rng.Next(2, 5);
                for (int k = 0; k < tiers; k++)
                {
                    var at = Vector3.Lerp(foot, top, 0.45f + 0.55f * k / Mathf.Max(1, tiers - 1));
                    float r = Mathf.Lerp(0.022f, 0.015f, k / (float)tiers) * s;
                    AddBlob(b, rng, at, r * 0.5f, 1f, 0, HerbDark);
                    FlowerBall(b, rng, at, r, 20, 0.007f * s, petal);
                    float a = Turn(rng);
                    Blade(b, at - Vector3.up * 0.02f * s, Around(a) + Vector3.up * 0.2f, 0.035f * s, 0.01f * s, 0.006f * s, HerbLeaf);
                    Blade(b, at - Vector3.up * 0.02f * s, Around(a + Mathf.PI) + Vector3.up * 0.2f, 0.035f * s, 0.01f * s, 0.006f * s, HerbLeaf);
                }
            }
        }
    }
}
