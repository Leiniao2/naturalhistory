using System;
using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of the seabed banks among the bioworks (BioworkMeshes.CreateBiowork), each on a
    // patch of its own sediment in the middle of the tile, tapering into the tile's own seabed
    // (a heightfield, BankGround), with its shells built from their real
    // anatomy (BankShell: two valves round a beak, ribs radiating from it, growth lines round it):
    //   ShellBank          an oyster reef: clumps of tall, frilly oysters cemented one on another,
    //                      beds of blue-black mussels tied down by byssus threads, barnacles, loose
    //                      valves and shell hash on dark mud
    //   ForamBank          a nummulite bank: hundreds of lens-shaped Nummulites tests, flat, stacked
    //                      like fallen coins (imbricated) and split open on their spiral, drifted into
    //                      a bank and its ripples on pale carbonate sand
    //   BrachiopodBank     a Palaeozoic shell bed: winged, ribbed spiriferids with fold and sulcus,
    //                      flat strophomenids, spiny productids, small ribbed rhynchonellids, loose
    //                      valves, crinoid stem pieces and bryozoan fronds on grey lime mud
    //   BioturbatedSeabed  mud worked by burrowers: lugworm cast coils beside their feeding funnels,
    //                      ghost-shrimp volcano mounds, burrow openings, crawling trails with levees
    //                      and ripple marks
    public static partial class MapFeatureMeshes
    {
        static readonly Color BankMud        = new(0.34f, 0.31f, 0.26f);
        static readonly Color BankMudDark    = new(0.24f, 0.22f, 0.19f);
        static readonly Color BankHash       = new(0.62f, 0.59f, 0.53f);
        static readonly Color BankOyster     = new(0.74f, 0.71f, 0.66f);
        static readonly Color BankOysterDark = new(0.55f, 0.49f, 0.50f);
        static readonly Color BankOysterIn   = new(0.88f, 0.87f, 0.84f);
        static readonly Color BankMussel     = new(0.13f, 0.15f, 0.23f);
        static readonly Color BankMusselEdge = new(0.30f, 0.24f, 0.16f);
        static readonly Color BankByssus     = new(0.46f, 0.38f, 0.22f);
        static readonly Color BankBarnacle   = new(0.86f, 0.84f, 0.78f);
        static readonly Color BankSand       = new(0.80f, 0.78f, 0.70f);
        static readonly Color BankSandDark   = new(0.70f, 0.64f, 0.52f);
        static readonly Color BankNummulite  = new(0.88f, 0.80f, 0.64f);
        static readonly Color BankNummLine   = new(0.52f, 0.44f, 0.32f);
        static readonly Color BankLimeMud    = new(0.50f, 0.49f, 0.45f);
        static readonly Color BankBrachTan   = new(0.78f, 0.68f, 0.52f);
        static readonly Color BankBrachBrown = new(0.60f, 0.47f, 0.34f);
        static readonly Color BankBrachIn    = new(0.86f, 0.82f, 0.74f);
        static readonly Color BankOssicle    = new(0.82f, 0.76f, 0.70f);
        static readonly Color BankBryozoan   = new(0.80f, 0.70f, 0.54f);
        static readonly Color BankSilt       = new(0.47f, 0.42f, 0.34f);
        static readonly Color BankCast       = new(0.66f, 0.60f, 0.48f);
        static readonly Color BankBurrow     = new(0.10f, 0.09f, 0.08f);

        // ---------- Oyster reef ----------

        static void FineShellBank(Builder b, System.Random rng, float size)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            // a low reef mound of dead shell, ridged by the clumps, on soft mud
            var mounds = new List<(Vector2 p, float r, float h)> { (new Vector2(Range(rng, -0.04f, 0.04f), Range(rng, -0.04f, 0.04f)), 0.32f, 0.07f) };
            for (int i = 0; i < 5; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.1f, 0.28f);
                mounds.Add((new Vector2(Mathf.Sin(a) * d, Mathf.Cos(a) * d), Range(rng, 0.1f, 0.2f), Range(rng, 0.02f, 0.045f)));
            }
            float Reef(float x, float z)
            {
                float h = 0f;
                foreach (var (p, r, mh) in mounds) h += mh * BankBump((new Vector2(x, z) - p).magnitude / r);
                return h;
            }
            float H0(float x, float z) => (Reef(x / size, z / size) + 0.006f * BankFbm(x / size * 18f, z / size * 18f, seed, 3)) * size;
            float H(float x, float z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z))); // (off the patch: on the tile's floor)
            BankGround(b, R * size, 72, H0, (x, z, h) =>
            {
                float reef = Mathf.Clamp01(Reef(x / size, z / size) / 0.03f);
                float hash = BankNoise(x / size * 36f, z / size * 36f, seed + 5); // shell hash: speckled fragments
                var c = Color.Lerp(BankMud, BankHash, reef * 0.8f);
                c = Color.Lerp(c, BankOysterIn, 0.35f * reef * Mathf.Clamp01((hash - 0.6f) / 0.3f));
                return c * (0.86f + 0.24f * BankFbm(x / size * 30f, z / size * 30f, seed + 9, 3));
            }, seed);

            // oyster clumps: shells growing upward on one another, the newest on top (Crassostrea reefs)
            var clumps = Scatter(rng, 8, 0.33f * size, 0.14f * size, new List<Vector2>());
            foreach (var c in clumps)
            {
                var foot = new Vector3(c.x, H(c.x, c.y), c.y);
                for (int k = rng.Next(7, 10); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), lean = Range(rng, 0.4f, 2f), facing = a + Range(rng, -0.9f, 0.9f);
                    // young ones settle on older ones, so the clump grows up as well as out
                    var at = foot + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * Range(rng, 0f, 0.07f) * size + Vector3.up * Range(rng, -0.005f, 0.04f) * size;
                    // the beak down among the others, the shell's growing edge reaching up and out
                    var dir = (Vector3.up + new Vector3(Mathf.Sin(facing), 0f, Mathf.Cos(facing)) * lean).normalized;
                    // the flat upper valve turned to the light, the cupped lower one under it
                    var rot = Quaternion.LookRotation(dir, Vector3.up) * Quaternion.Euler(0f, 0f, Range(rng, -30f, 30f));
                    BankOysterShell(b, rng, at, rot, Range(rng, 0.06f, 0.1f) * size);
                }
            }
            // mussel beds on the reef's flanks and between the clumps
            foreach (var p in Scatter(rng, 4, 0.36f * size, 0.16f * size, clumps))
            {
                for (int k = rng.Next(8, 12); k > 0; k--)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.08f) * size;
                    var q = p + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                    var at = new Vector3(q.x, H(q.x, q.y), q.y);
                    BankMusselShell(b, rng, at, Range(rng, 0f, 360f), Range(rng, 0.035f, 0.055f) * size, H);
                }
            }
            // loose valves on the mud: convex side up, or lying open with the white inside up
            foreach (var p in Scatter(rng, 16, 0.5f * size, 0.05f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, H(p.x, p.y) - 0.002f * size, p.y);
                var rot = Quaternion.Euler(Range(rng, -6f, 6f), Range(rng, 0f, 360f), Range(rng, -6f, 6f));
                float s = Range(rng, 0.03f, 0.07f) * size;
                if (rng.NextDouble() < 0.4) BankLooseValve(b, rng, at, rot, s, BankOysterIn, BankOyster, 0.25f, false);
                else BankLooseValve(b, rng, at, rot, s * 0.8f, BankMussel * 1.4f, BankOysterIn, 0.3f, true);
            }
        }

        // An oyster: an elongate, irregular shell, the lower (left) valve deep and cemented, the upper
        // flat; both rough with foliated growth lamellae whose frilly edges stand out; grey-white with
        // purplish streaks. Built along its local +z from the beak.
        static void BankOysterShell(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s)
        {
            float w = Range(rng, 0.24f, 0.34f), bend = Range(rng, -0.25f, 0.25f);
            float[] wob = { Range(rng, 0f, 6.3f), Range(rng, 0f, 6.3f), Range(rng, 0f, 6.3f) };
            int lam = rng.Next(6, 9);
            float Outline(float th)
            {
                float t = Mathf.Cos(th); // 1 at the growing edge, -1 behind the beak
                float r = t > 0f ? Mathf.Lerp(w, 1f, Mathf.Pow(t, 1.6f)) : Mathf.Lerp(w, 0.12f, Mathf.Pow(-t, 0.7f));
                return r * (1f + 0.12f * Mathf.Sin(th * 3f + wob[0]) + 0.06f * Mathf.Sin(th * 7f + wob[1]));
            }
            float Shingle(float rho) // the growth lamellae: steps whose edges flare out
            {
                float f = rho * lam, k = f - Mathf.Floor(f);
                return Mathf.SmoothStep(0f, 1f, k) * 0.5f + Mathf.Floor(f) * 0.5f;
            }
            BankShell(b, at, rot, s, 9, 18, Outline,
                (rho, th) => 0.06f * (1f - rho * rho) + 0.025f * (1f - rho) * Shingle(rho) / lam + 0.008f * Mathf.Sin(th * 11f + wob[2]) * rho,
                (rho, th) => 0.16f * Mathf.Pow(1f - rho * rho, 0.7f) + 0.03f * (1f - rho) * Shingle(rho) / lam,
                th => 0.045f * Mathf.Sin(th * 9f + wob[1]) + 0.025f * Mathf.Sin(th * 17f + wob[2]) + bend * 0.1f * Mathf.Sin(th), // the frilly, wavy margin
                (rho, th, up) =>
                {
                    float f = rho * lam, edge = f - Mathf.Floor(f);
                    var c = Color.Lerp(BankOyster, BankOysterDark, 0.5f + 0.5f * Mathf.Sin(th * 5f + wob[0] + rho * 3f));
                    if (edge > 0.82f) c = Color.Lerp(c, BankOysterIn, 0.55f); // pale frill edges
                    if (!up) c *= 0.85f;
                    return c;
                });
        }

        // A blue mussel (Mytilus): an elongate wedge, the beaks at the narrow end, smooth with fine
        // growth lines, blue-black with a brown rim; lying on its side or half upright, byssus
        // threads holding it to the bed.
        static void BankMusselShell(Builder b, System.Random rng, Vector3 at, float yaw, float s, Func<float, float, float> ground)
        {
            float up = Range(rng, 10f, 55f); // how far its growing end is raised
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(-up, 0f, 0f) * Quaternion.Euler(0f, 0f, Range(rng, 60f, 90f));
            var foot = at + Vector3.up * 0.005f * s;
            float Outline(float th)
            {
                float t = Mathf.Cos(th), side = Mathf.Sin(th);
                float r = t > 0f ? Mathf.Lerp(0.42f, 1f, Mathf.Pow(t, 2.2f)) : Mathf.Lerp(0.42f, 0.08f, Mathf.Pow(-t, 0.6f));
                return r * (1f + 0.12f * side); // the ventral side straighter, the dorsal side bulging
            }
            BankShell(b, foot, rot, s, 7, 16, Outline,
                (rho, th) => 0.17f * Mathf.Pow(1f - rho * rho, 0.6f) * (1f - 0.3f * rho),
                (rho, th) => 0.17f * Mathf.Pow(1f - rho * rho, 0.6f) * (1f - 0.3f * rho),
                th => 0f,
                (rho, th, side) =>
                {
                    var c = BankMussel * (0.85f + 0.3f * Mathf.Abs(Mathf.Sin(rho * 34f))); // growth lines
                    c = rho > 0.9f ? Color.Lerp(c, BankMusselEdge, (rho - 0.9f) * 8f) : c;
                    c.a = 0.11f; // glossy (MapFeature shader: horn light)
                    return c;
                });
            for (int k = rng.Next(2, 4); k > 0; k--) // byssus threads down to the bed
            {
                var from = foot + rot * new Vector3(0f, 0f, 0.25f * s);
                var to = from + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.45f * s;
                to.y = ground(to.x, to.z);
                AddLimb(b, from, to, 0.012f * s, 0.008f * s, BankByssus);
            }
        }

        // One valve on its own: convex side up (`outside`) or lying open, its smooth inside up
        static void BankLooseValve(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, Color inside, Color outer, float depth, bool outside)
        {
            float w = Range(rng, 0.55f, 0.85f), ph = Range(rng, 0f, 6.3f);
            float Outline(float th)
            {
                float t = Mathf.Cos(th);
                float r = t > 0f ? Mathf.Lerp(w, 1f, t) : Mathf.Lerp(w, 0.15f, Mathf.Pow(-t, 0.8f));
                return r * (1f + 0.08f * Mathf.Sin(th * 4f + ph));
            }
            if (outside)
                BankShell(b, at, rot, s, 8, 20, Outline, (rho, th) => depth * (1f - rho * rho) * 0.7f, null, th => 0f,
                          (rho, th, up) => outer * (0.85f + 0.3f * Mathf.Abs(Mathf.Sin(rho * 20f))));
            else // the hollow inside, a rim of the outer shell round it
                BankShell(b, at + Vector3.up * depth * 0.4f * s, rot, s, 8, 20, Outline, (rho, th) => -depth * (1f - rho * rho) * 0.55f, null, th => 0f,
                          (rho, th, up) => rho > 0.86f ? outer : inside * (0.92f + 0.08f * rho));
        }

        // ---------- Nummulite bank ----------

        static void FineForamBank(Builder b, System.Random rng, float size)
        {
            int seed = rng.Next();
            const float R = 0.62f;
            float crest = Range(rng, 0f, Mathf.PI), ripple = crest + Mathf.PI * 0.5f + Range(rng, -0.3f, 0.3f);
            var along = new Vector2(Mathf.Sin(crest), Mathf.Cos(crest));
            var rip = new Vector2(Mathf.Sin(ripple), Mathf.Cos(ripple));
            float Bank(float x, float z) // a long bank, steeper on its lee side
            {
                var p = new Vector2(x, z);
                float across = Vector2.Dot(p, new Vector2(-along.y, along.x)), len = Vector2.Dot(p, along);
                float prof = across < 0f ? Mathf.Exp(-across * across / 0.032f) : Mathf.Exp(-across * across / 0.011f);
                return 0.085f * prof * BankBump(Mathf.Abs(len) / 0.55f);
            }
            float Ripples(float x, float z)
            {
                float t = Vector2.Dot(new Vector2(x, z), rip) * 26f + 1.2f * BankFbm(x * 4f, z * 4f, seed, 2);
                float k = t - Mathf.Floor(t);
                return 0.007f * (k < 0.7f ? k / 0.7f : (1f - k) / 0.3f); // asymmetric current ripples
            }
            float H0(float x, float z) => (Bank(x / size, z / size) + Ripples(x / size, z / size)) * size;
            float H(float x, float z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z))); // (off the patch: on the tile's floor)
            BankGround(b, R * size, 84, H0, (x, z, h) =>
            {
                float bank = Mathf.Clamp01(Bank(x / size, z / size) / 0.05f);
                float t = Vector2.Dot(new Vector2(x, z) / size, rip) * 26f + 1.2f * BankFbm(x / size * 4f, z / size * 4f, seed, 2);
                float trough = 1f - Mathf.Abs((t - Mathf.Floor(t)) * 2f - 1f);
                var c = Color.Lerp(BankSand, BankSandDark, 0.35f * (1f - trough));
                c = Color.Lerp(c, BankNummulite, bank * 0.5f);
                return c * (0.9f + 0.18f * BankFbm(x / size * 40f, z / size * 40f, seed + 3, 3));
            }, seed);

            // the tests: crowded on the bank, fewer on the sand around; flat, tilted in stacks, or split
            float Density(Vector2 p) => 0.2f + 0.8f * Mathf.Clamp01(Bank(p.x, p.y) / 0.04f);
            int placed = 0;
            for (int tries = 0; tries < 2200 && placed < 230; tries++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt((float)rng.NextDouble()) * 0.5f;
                var p = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                if (rng.NextDouble() > Density(p)) continue;
                placed++;
                var w = p * size;
                float s = Range(rng, 0.024f, 0.042f) * size * (rng.NextDouble() < 0.08 ? 1.6f : 1f);
                double kind = rng.NextDouble();
                if (kind < 0.12 && placed < 210) // a stack of fallen coins, leaning the same way (imbrication)
                {
                    float yaw = Mathf.Atan2(rip.x, rip.y) * Mathf.Rad2Deg + Range(rng, -20f, 20f), tilt = Range(rng, 18f, 35f);
                    var dir = Quaternion.Euler(0f, yaw, 0f) * Vector3.forward;
                    for (int k = 0; k < rng.Next(3, 6); k++)
                    {
                        var q = w + new Vector2(dir.x, dir.z) * k * s * 1.25f;
                        var at = new Vector3(q.x, H(q.x, q.y) + s * 0.25f, q.y);
                        BankNummulite_(b, rng, at, Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(-tilt, 0f, 0f), s, false);
                        placed++;
                    }
                }
                else if (kind < 0.24) // split along its middle, the spiral of chambers face up
                    BankNummulite_(b, rng, new Vector3(w.x, H(w.x, w.y) + 0.002f * size, w.y), Quaternion.Euler(Range(rng, -5f, 5f), Range(rng, 0f, 360f), 0f), s, true);
                else if (kind < 0.26) // on its edge, half sunk in the sand
                    BankNummulite_(b, rng, new Vector3(w.x, H(w.x, w.y) + s * 0.55f, w.y), Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f) * Quaternion.Euler(0f, 0f, Range(rng, 70f, 90f)), s, false);
                else
                    BankNummulite_(b, rng, new Vector3(w.x, H(w.x, w.y) + s * 0.08f, w.y), Quaternion.Euler(Range(rng, -10f, 10f), Range(rng, 0f, 360f), Range(rng, -10f, 10f)), s, false);
            }
        }

        // A Nummulites test: a lens, both faces gently convex round a central boss, with sinuous septal
        // filaments curving out from the middle; split open, the flat inner face shows its spiral of
        // whorls and chambers
        static void BankNummulite_(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, bool split)
        {
            float ph = Range(rng, 0f, 6.3f);
            float Lens(float rho, float th) => 0.12f * (1f - rho * rho) + 0.025f * Mathf.Exp(-rho * rho * 30f); // thin, with a sharp rim
            Color Face(float rho, float th, bool up)
            {
                // septal filaments: radial lines bending as they go out
                float f = Mathf.Abs(Mathf.Sin((th + 0.9f * rho * rho + ph) * 14f));
                var c = Color.Lerp(BankNummulite, BankNummLine, Mathf.Pow(1f - f, 6f) * 0.7f * Mathf.Clamp01(rho * 3f));
                return c * (0.94f + 0.08f * Hash01(new Vector3(rho, th, ph)));
            }
            Color Spiral(float rho, float th, bool up)
            {
                // the equatorial section: whorls coiling out (spacing ~ 1/6 of the radius), cut by septa
                float turn = (th + Mathf.PI) / (Mathf.PI * 2f);
                float whorl = rho * 6f - turn, k = whorl - Mathf.Floor(whorl);
                float septa = Mathf.Abs(Mathf.Sin((th + ph) * (10f + rho * 18f)));
                var c = BankNummulite;
                if (k < 0.16f || septa < 0.12f) c = BankNummLine;
                return rho > 0.94f ? BankNummLine : c;
            }
            float Out(float th) => 1f;
            if (split) BankShell(b, at, rot, s, 9, 28, Out, (rho, th) => 0f, (rho, th) => Lens(rho, th), th => 0f, Spiral);
            else BankShell(b, at, rot, s, 4, 16, Out, Lens, Lens, th => 0f, Face);
        }

        // ---------- Brachiopod bank ----------

        static void FineBrachiopodBank(Builder b, System.Random rng, float size)
        {
            int seed = rng.Next();
            const float R = 0.6f;
            float H0(float x, float z) => (0.035f * BankBump(new Vector2(x, z).magnitude / size / 0.52f) + 0.008f * BankFbm(x / size * 9f, z / size * 9f, seed, 3)) * size;
            float H(float x, float z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z))); // (off the patch: on the tile's floor)
            BankGround(b, R * size, 64, H0, (x, z, h) =>
            {
                float hash = BankNoise(x / size * 260f, z / size * 260f, seed + 2);
                var c = Color.Lerp(BankLimeMud, BankBrachIn, hash > 0.8f ? 0.3f : 0f); // flecks of shell hash in the mud
                return c * (0.86f + 0.22f * BankFbm(x / size * 25f, z / size * 25f, seed + 4, 3));
            }, seed);
            var taken = new List<Vector2>();
            void Place(int count, float gap, Action<Vector3, float> make)
            {
                foreach (var p in Scatter(rng, count, 0.46f * size, gap * 0.85f * size, taken))
                {
                    taken.Add(p);
                    make(new Vector3(p.x, H(p.x, p.y), p.y), Mathf.Atan2(p.x, p.y) * Mathf.Rad2Deg);
                }
            }
            Place(20, 0.1f, (at, yaw) => BankSpiriferid(b, rng, at, Range(rng, 0f, 360f), Range(rng, 0.045f, 0.07f) * size));
            Place(12, 0.09f, (at, yaw) => BankStrophomenid(b, rng, at, Range(rng, 0f, 360f), Range(rng, 0.045f, 0.065f) * size));
            Place(9, 0.1f, (at, yaw) => BankProductid(b, rng, at, Range(rng, 0f, 360f), Range(rng, 0.05f, 0.07f) * size));
            Place(24, 0.045f, (at, yaw) => BankRhynchonellid(b, rng, at, Range(rng, 0f, 360f), Range(rng, 0.026f, 0.036f) * size));
            Place(28, 0.045f, (at, yaw) => // loose valves of all of them, many lying open
                BankLooseValve(b, rng, at, Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f), Range(rng, 0.03f, 0.05f) * size, BankBrachIn, BankBrachTan, 0.22f, rng.NextDouble() < 0.4));
            // crinoid debris: single columnals (discs with a central canal) and stem pieces
            Place(22, 0.035f, (at, yaw) =>
            {
                float r = Range(rng, 0.006f, 0.01f) * size;
                if (rng.NextDouble() < 0.5)
                {
                    var axis = Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f) * Vector3.forward;
                    BankCrinoidStem(b, rng, at + Vector3.up * r * 0.8f, axis, r, rng.Next(4, 12), BankOssicle);
                }
                else BankCrinoidStem(b, rng, at, Vector3.up, r * 1.2f, 1, BankOssicle);
            });
            // bryozoans: lace-like fenestellid fans (branches joined by crossbars) and branching twigs
            Place(6, 0.09f, (at, yaw) =>
            {
                if (rng.NextDouble() < 0.6) BankFenestellid(b, rng, at, Range(rng, 0f, 360f), Range(rng, 0.05f, 0.08f) * size);
                else BankRamose(b, rng, at, Range(rng, 0.04f, 0.06f) * size);
            });
        }

        // Spiriferids (Mucrospirifer and kin): very wide along the straight hinge, drawn out into
        // pointed wings, strong radial ribs, a raised fold down the middle of the dorsal valve and a
        // matching sulcus in the ventral, so the front margin bows up
        static void BankSpiriferid(Builder b, System.Random rng, Vector3 at, float yaw, float s)
        {
            float wing = Range(rng, 0.9f, 1.35f); int ribs = rng.Next(16, 24);
            float Outline(float th)
            {
                float sn = Mathf.Abs(Mathf.Sin(th)), cs = Mathf.Cos(th);
                if (cs < -0.08f) return 0.16f;                                     // the interarea behind the beak
                float p = 1.5f;
                return 1f / Mathf.Pow(Mathf.Pow(sn / wing, p) + Mathf.Pow(Mathf.Max(cs, 0f) / 0.85f, p), 1f / p);
            }
            float Rib(float th) => Mathf.Pow(Mathf.Abs(Mathf.Cos(th * ribs * 0.5f)), 3f);
            var rot = Quaternion.Euler(Range(rng, -4f, 4f), yaw, Range(rng, -4f, 4f));
            float tone = Range(rng, 0.85f, 1.12f);
            BankShell(b, at + Vector3.up * 0.22f * s, rot, s, 7, 32, Outline,
                (rho, th) => 0.3f * Mathf.Pow(1f - rho * rho, 0.6f) + 0.09f * Mathf.Exp(-th * th / 0.06f) * rho * (1f - rho * rho) + 0.03f * Rib(th) * rho * (1f - rho),
                (rho, th) => 0.28f * Mathf.Pow(1f - rho * rho, 0.6f) - 0.06f * Mathf.Exp(-th * th / 0.06f) * rho * (1f - rho * rho) + 0.03f * Rib(th) * rho * (1f - rho),
                th => 0.06f * Mathf.Exp(-th * th / 0.08f) + 0.012f * Rib(th),
                (rho, th, up) =>
                {
                    var c = Color.Lerp(BankBrachTan, BankBrachBrown, 0.6f * (1f - Rib(th)));
                    return c * tone * (0.9f + 0.12f * Mathf.Abs(Mathf.Sin(rho * 26f)));
                });
        }

        // Strophomenids (Rafinesquina, Strophomena): semicircular, almost flat, the dorsal valve gently
        // concave in the convex ventral one, very fine radial ribs
        static void BankStrophomenid(Builder b, System.Random rng, Vector3 at, float yaw, float s)
        {
            float wide = Range(rng, 1.15f, 1.35f); bool showInside = rng.NextDouble() < 0.3;
            float Outline(float th)
            {
                float cs = Mathf.Cos(th);
                if (cs < -0.05f) return 0.08f;
                return Mathf.Lerp(wide, 1f, cs * cs);
            }
            var rot = Quaternion.Euler(Range(rng, -4f, 4f), yaw, Range(rng, -4f, 4f));
            Color Fine(float rho, float th, bool up)
            {
                float c1 = Mathf.Abs(Mathf.Sin(th * 40f)), grow = Mathf.Abs(Mathf.Sin(rho * 18f));
                return Color.Lerp(BankBrachTan, BankBrachBrown, 0.35f * (1f - c1) + 0.2f * (1f - grow));
            }
            if (showInside) // a lone ventral valve lying open: muscle scars in its middle
                BankShell(b, at + Vector3.up * 0.06f * s, rot, s, 7, 32, Outline, (rho, th) => -0.08f * (1f - rho * rho), null, th => 0f,
                          (rho, th, up) => rho > 0.9f ? BankBrachTan : BankBrachIn * (rho < 0.35f && Mathf.Abs(th) < 0.7f ? 0.82f : 1f));
            else
                BankShell(b, at + Vector3.up * 0.06f * s, rot, s, 7, 36, Outline,
                          (rho, th) => 0.07f * Mathf.Pow(1f - rho * rho, 0.8f) + 0.004f * Mathf.Abs(Mathf.Sin(th * 40f)) * rho,
                          (rho, th) => 0.1f * Mathf.Pow(1f - rho * rho, 0.8f), th => 0.01f * Mathf.Sin(th * 2f), Fine);
        }

        // Productids: the ventral valve deeply convex, lying on the mud, the concave dorsal valve set
        // in it; small ears at the hinge, ribs and long hollow spines out over the bottom
        static void BankProductid(Builder b, System.Random rng, Vector3 at, float yaw, float s)
        {
            float Outline(float th)
            {
                float cs = Mathf.Cos(th), sn = Mathf.Abs(Mathf.Sin(th));
                if (cs < -0.1f) return 0.2f;
                return 0.85f + 0.25f * Mathf.Pow(sn, 6f); // the ears at the hinge corners
            }
            var rot = Quaternion.Euler(Range(rng, -5f, 5f), yaw, Range(rng, -5f, 5f));
            var center = at + Vector3.up * 0.25f * s;
            BankShell(b, center, rot, s, 8, 28, Outline,
                (rho, th) => -0.08f * (1f - rho * rho) + 0.06f * (1f - Mathf.Cos(th)) * 0f,
                (rho, th) => 0.42f * Mathf.Pow(1f - rho * rho, 0.55f),
                th => 0.05f + 0.06f * Mathf.Cos(th),                     // the rim raised at the front (the trail)
                (rho, th, up) =>
                {
                    float rib = Mathf.Abs(Mathf.Sin(th * 13f));
                    var c = Color.Lerp(BankBrachBrown, BankBrachTan, 0.55f + 0.45f * rib);
                    return up ? Color.Lerp(c, BankBrachIn, 0.25f) : c;
                });
            for (int k = rng.Next(8, 13); k > 0; k--) // spines: from the ears and the flanks of the ventral valve
            {
                float th = Range(rng, -2.2f, 2.2f), rho = Range(rng, 0.55f, 0.95f);
                var o = rot * new Vector3(Mathf.Sin(th) * rho * Outline(th), -0.1f, Mathf.Cos(th) * rho * Outline(th)) * s + center;
                var dir = (rot * new Vector3(Mathf.Sin(th), Range(rng, -0.35f, 0.05f), Mathf.Cos(th))).normalized;
                AddLimb(b, o, o + dir * Range(rng, 0.5f, 0.9f) * s, 0.025f * s, 0.006f * s, BankBrachTan * 0.95f);
            }
        }

        // Rhynchonellids: small, plump and triangular, the beak pointed, a few strong sharp ribs that
        // meet in a zig-zag commissure lifted into a high fold at the front
        static void BankRhynchonellid(Builder b, System.Random rng, Vector3 at, float yaw, float s)
        {
            int ribs = rng.Next(10, 15);
            float Outline(float th)
            {
                float cs = Mathf.Cos(th), sn = Mathf.Abs(Mathf.Sin(th));
                if (cs < 0f) return Mathf.Lerp(0.85f, 0.08f, Mathf.Pow(-cs, 0.5f));
                return Mathf.Lerp(0.85f, 1f, cs) * (1f - 0.1f * sn);
            }
            float Rib(float th) { float k = Mathf.Abs(((th * ribs / Mathf.PI) % 2f + 2f) % 2f - 1f); return k; } // a triangle wave: sharp ribs
            var rot = Quaternion.Euler(Range(rng, -15f, 15f), yaw, Range(rng, -15f, 15f));
            BankShell(b, at + Vector3.up * 0.32f * s, rot, s, 6, 24, Outline,
                (rho, th) => 0.42f * Mathf.Pow(1f - rho * rho, 0.5f) + 0.1f * Mathf.Exp(-th * th / 0.3f) * rho * (1f - rho * rho),
                (rho, th) => 0.38f * Mathf.Pow(1f - rho * rho, 0.5f) - 0.08f * Mathf.Exp(-th * th / 0.3f) * rho * (1f - rho * rho),
                th => (0.07f * Rib(th) - 0.035f) * Mathf.Clamp01(Mathf.Cos(th) + 0.3f) + 0.16f * Mathf.Exp(-th * th / 0.25f),
                (rho, th, up) => Color.Lerp(BankBrachBrown, BankBrachTan, Rib(th) * 0.6f + 0.4f) * (0.92f + 0.1f * Mathf.Abs(Mathf.Sin(rho * 20f))));
        }

        // A crinoid stem piece: `n` columnals (round discs with a central canal) in a row along `axis`,
        // pinched at each joint; a single one lies flat, its jointed face up
        static void BankCrinoidStem(Builder b, System.Random rng, Vector3 at, Vector3 axis, float r, int n, Color c)
        {
            float t = r * Range(rng, 0.45f, 0.7f);
            var start = at - axis * (n * t * 0.5f);
            var pts = new List<Vector3>();
            for (int i = 0; i <= n * 2; i++) pts.Add(start + axis * (i * t * 0.5f));
            BankTube(b, pts, f => r * (0.84f + 0.16f * Mathf.Abs(Mathf.Sin(f * n * Mathf.PI))), 10, Shade(rng, c, 0.05f), BankBurrow * 2.2f);
        }

        // A fenestellid bryozoan fan: a net of fine branches spreading from a base, joined at regular
        // spaces by crossbars, leaving rows of windows; lying broken on the bottom or still standing
        static void BankFenestellid(Builder b, System.Random rng, Vector3 at, float yaw, float s)
        {
            bool standing = rng.NextDouble() < 0.5;
            var rot = Quaternion.Euler(0f, yaw, 0f) * Quaternion.Euler(standing ? Range(rng, -15f, 15f) : -80f, 0f, 0f);
            int branches = rng.Next(6, 9), rows = 5;
            float spread = Range(rng, 0.9f, 1.3f);
            Vector3 P(int i, float t)
            {
                float a = (i / (branches - 1f) - 0.5f) * spread;
                var local = new Vector3(Mathf.Sin(a) * t, Mathf.Cos(a) * t, 0.06f * Mathf.Sin(t * 3f + i) * t);
                return at + Vector3.up * (standing ? 0f : 0.004f * s / s * s) + rot * local * s;
            }
            var col = Shade(rng, BankBryozoan, 0.06f);
            for (int i = 0; i < branches; i++)
                for (int k = 0; k < rows; k++)
                    BankStrut(b, P(i, (k + 0.15f) / rows), P(i, (k + 1.15f) / rows), 0.012f * s, col);
            for (int i = 0; i < branches - 1; i++)
                for (int k = 1; k < rows; k++)
                    BankStrut(b, P(i, (k + 0.15f + 0.5f * (i % 2)) / rows), P(i + 1, (k + 0.15f + 0.5f * (i % 2)) / rows), 0.007f * s, col * 0.95f);
        }

        // A thin, four-sided rod from a to c (a bryozoan's branch)
        static void BankStrut(Builder b, Vector3 a, Vector3 c, float r, Color col)
        {
            var axis = (c - a).normalized;
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.99f ? Vector3.up : Vector3.right).normalized * r;
            var v = Vector3.Cross(axis, u.normalized) * r;
            var mid = (a + c) * 0.5f;
            var d = new[] { u, v, -u, -v };
            for (int i = 0; i < 4; i++) b.AddQuad(a + d[i], a + d[(i + 1) % 4], c + d[(i + 1) % 4], c + d[i], col, mid);
        }

        // A ramose (branching twig) bryozoan, broken off and lying on the bottom
        static void BankRamose(Builder b, System.Random rng, Vector3 at, float s)
        {
            var col = Shade(rng, BankBryozoan * 0.92f, 0.06f);
            void Branch(Vector3 from, Vector3 dir, float len, float r, int depth)
            {
                var to = from + dir * len;
                to.y = Mathf.Max(to.y, at.y + r);
                AddLimb(b, from, to, r, r * 0.85f, col);
                AddBlob(b, rng, to, r * 0.9f, 1f, 0, col); // the rounded tip
                if (depth == 0) return;
                for (int k = -1; k <= 1; k += 2)
                    Branch(to, Quaternion.Euler(0f, k * Range(rng, 25f, 45f), 0f) * dir, len * Range(rng, 0.6f, 0.8f), r * 0.85f, depth - 1);
            }
            Branch(at + Vector3.up * 0.04f * s, Quaternion.Euler(0f, Range(rng, 0f, 360f), 0f) * Vector3.forward, 0.4f * s, 0.05f * s, 3);
        }

        // ---------- Bioturbated seabed ----------

        static void FineBioturbatedSeabed(Builder b, System.Random rng, float size)
        {
            int seed = rng.Next();
            const float R = 0.62f;
            // lugworm (Arenicola) burrows: a feeding funnel and, a few centimetres off, the coiled cast
            var lugs = new List<(Vector2 funnel, Vector2 cast)>();
            foreach (var p in Scatter(rng, 13, 0.64f * R, 0.1f, new List<Vector2>()))
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                lugs.Add((p, p + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Range(rng, 0.05f, 0.07f)));
            }
            var taken = new List<Vector2>();
            foreach (var l in lugs) { taken.Add(l.funnel); taken.Add(l.cast); }
            // ghost shrimp (Callianassa) mounds: cones of ejected sand round a crater
            var volcanoes = Scatter(rng, 5, 0.6f * R, 0.14f, taken);
            taken.AddRange(volcanoes);
            // burrow openings: single holes (Skolithos-like dwelling tubes) and pairs (U-burrows)
            var holes = new List<(Vector2 p, float r)>();
            foreach (var p in Scatter(rng, 40, 0.7f * R, 0.04f, taken))
            {
                holes.Add((p, Range(rng, 0.008f, 0.014f)));
                if (rng.NextDouble() < 0.35)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    holes.Add((p + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * Range(rng, 0.03f, 0.05f), Range(rng, 0.005f, 0.009f)));
                }
            }
            // crawling trails: meandering grooves with raised levees (snails, heart urchins)
            var trails = new List<List<Vector2>>();
            for (int t = rng.Next(3, 5); t > 0; t--)
            {
                var path = new List<Vector2>();
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.06f, 0.3f);
                var p = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * d;
                float heading = Range(rng, 0f, Mathf.PI * 2f), wander = Range(rng, 2f, 5f);
                for (int k = 0; k < 40; k++)
                {
                    path.Add(p);
                    heading += Mathf.Sin(k * 0.35f * wander / 3f) * 0.18f + Range(rng, -0.1f, 0.1f);
                    p += new Vector2(Mathf.Sin(heading), Mathf.Cos(heading)) * 0.012f;
                    if (p.magnitude > 0.5f) break;
                }
                trails.Add(path);
            }
            float ripAng = Range(rng, 0f, Mathf.PI);
            var rip = new Vector2(Mathf.Sin(ripAng), Mathf.Cos(ripAng));

            float TrailDist(Vector2 q, List<Vector2> path)
            {
                float best = 1f;
                for (int k = 0; k + 1 < path.Count; k++)
                {
                    var a = path[k]; var ab = path[k + 1] - a;
                    float t = Mathf.Clamp01(Vector2.Dot(q - a, ab) / Mathf.Max(ab.sqrMagnitude, 1e-8f));
                    best = Mathf.Min(best, (q - a - ab * t).magnitude);
                }
                return best;
            }
            // the trails' grooves don't change: precompute a coarse bounding test for speed
            float Unit(float x, float z, out float dark, out float thrown)
            {
                var q = new Vector2(x, z);
                dark = 0f; thrown = 0f;
                // faint, half-erased symmetric ripples, broken up by the digging
                float rp = Vector2.Dot(q, rip) * 30f + 1.5f * BankFbm(x * 5f, z * 5f, seed, 2);
                float h = 0.0035f * Mathf.Sin(rp * Mathf.PI * 2f) * (0.4f + 0.6f * BankFbm(x * 3f, z * 3f, seed + 7, 2));
                h += 0.004f * BankFbm(x * 22f, z * 22f, seed + 1, 3); // lumpy, churned mud
                foreach (var (funnel, cast) in lugs)
                {
                    float d = (q - funnel).magnitude;
                    if (d < 0.05f) { h -= 0.012f * BankBump(d / 0.045f); if (d < 0.008f) dark = 1f; }
                }
                foreach (var v in volcanoes)
                {
                    float d = (q - v).magnitude;
                    if (d < 0.13f)
                    {
                        h += 0.05f * BankBump(d / 0.12f) - 0.035f * BankBump(d / 0.028f); // the cone and its crater
                        thrown = Mathf.Max(thrown, BankBump(d / 0.13f));                // of fresh, paler sand from below
                        if (d < 0.009f) dark = 1f;
                        else if (d < 0.1f) dark = Mathf.Max(dark, 0.25f * BankBump(d / 0.1f) * (BankNoise(x * 300f, z * 300f, seed) > 0.6f ? 1f : 0f));
                    }
                }
                foreach (var (p, r) in holes)
                {
                    float d = (q - p).magnitude;
                    if (d < r * 3f)
                    {
                        h += 0.003f * BankBump(d / (r * 3f)) - 0.006f * BankBump(d / (r * 1.1f)); // a little rim round the hole
                        if (d < r) dark = 1f;
                    }
                }
                foreach (var path in trails)
                {
                    float d = TrailDist(q, path);
                    if (d < 0.02f) h += -0.004f * BankBump(d / 0.008f) + 0.0025f * BankBump(Mathf.Abs(d - 0.011f) / 0.006f);
                }
                return h;
            }
            float H0(float x, float z) => Unit(x / size, z / size, out _, out _) * size;
            float H(float x, float z) => Mathf.Max(0f, BankPatchY(x, z, R * size, seed, H0(x, z))); // (off the patch: on the tile's floor)
            BankGround(b, R * size, 150, H0, (x, z, h) =>
            {
                Unit(x / size, z / size, out float dark, out float thrown);
                // oxidised brown surface, darker grey mud thrown up from below
                float churn = BankFbm(x / size * 14f, z / size * 14f, seed + 11, 3);
                var c = Color.Lerp(BankSilt, BankMudDark, 0.45f * Mathf.Clamp01((churn - 0.45f) * 3f));
                c *= 0.9f + 0.15f * BankFbm(x / size * 60f, z / size * 60f, seed + 12, 2);
                c = Color.Lerp(c, BankCast * (0.9f + 0.2f * BankNoise(x / size * 120f, z / size * 120f, seed + 13)), thrown * 0.8f);
                return Color.Lerp(c, BankBurrow, dark);
            }, seed);
            // the casts: a coil of sand string laid in loops on a little heap
            foreach (var (funnel, cast) in lugs)
            {
                var c = cast * size;
                float baseY = H(c.x, c.y);
                var pts = new List<Vector3>();
                // squeezed out as a string of sand that falls into loose, tangled loops piling up
                float a = Range(rng, 0f, Mathf.PI * 2f), turn = (rng.NextDouble() < 0.5 ? 1f : -1f) * Range(rng, 0.35f, 0.55f);
                var head = new Vector2(c.x, c.y) + new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * 0.01f * size;
                int n = rng.Next(80, 110);
                float step = 0.0075f * size, y = baseY + 0.004f * size;
                for (int k = 0; k < n; k++)
                {
                    pts.Add(new Vector3(head.x, y, head.y));
                    a += turn + Range(rng, -0.35f, 0.35f);
                    head += new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * step;
                    var back = new Vector2(c.x, c.y) - head; // kept on its heap
                    if (back.magnitude > 0.03f * size) head += back * 0.25f;
                    y = Mathf.Max(y + 0.00028f * size, H(head.x, head.y) + 0.004f * size);
                }
                BankTube(b, pts, t => Mathf.Lerp(0.0075f, 0.0055f, t) * size, 7, BankCast);
            }
        }

        // ---------- Primitives ----------

        // 1 at the middle, falling smoothly to 0 at d = 1
        static float BankBump(float d) => d >= 1f ? 0f : (1f - d * d) * (1f - d * d);

        static float BankLattice(int x, int z, int seed)
        {
            unchecked
            {
                int h = x * 374761393 + z * 668265263 + seed * 982451653;
                h = (h ^ (h >> 13)) * 1274126177;
                return ((h ^ (h >> 16)) & 0xFFFFFF) / (float)0xFFFFFF;
            }
        }

        // Smooth value noise, 0..1
        static float BankNoise(float x, float z, int seed)
        {
            int ix = Mathf.FloorToInt(x), iz = Mathf.FloorToInt(z);
            float fx = x - ix, fz = z - iz;
            fx = fx * fx * (3f - 2f * fx); fz = fz * fz * (3f - 2f * fz);
            float a = Mathf.Lerp(BankLattice(ix, iz, seed), BankLattice(ix + 1, iz, seed), fx);
            float c = Mathf.Lerp(BankLattice(ix, iz + 1, seed), BankLattice(ix + 1, iz + 1, seed), fx);
            return Mathf.Lerp(a, c, fz);
        }

        static float BankFbm(float x, float z, int seed, int octaves)
        {
            float sum = 0f, amp = 0.5f, norm = 0f;
            for (int o = 0; o < octaves; o++)
            {
                sum += amp * BankNoise(x, z, seed + o * 31);
                norm += amp; amp *= 0.5f; x *= 2.03f; z *= 2.03f;
            }
            return sum / norm;
        }

        // The patch's surface at (x, z) for the work's own height `h` there: `h` (raised a little, so
        // its burrows and hollows stay above the tile's floor) in the middle, tapering with its relief
        // over the outer part of a lobed, irregular outline (smooth noise round the circle) to just
        // under the floor. Shells and casts are set on this too.
        static float BankPatchY(float x, float z, float radius, int seed, float h)
        {
            float ang = Mathf.Atan2(x, z);
            float lobe = BankFbm(Mathf.Sin(ang) * 1.7f + 5f, Mathf.Cos(ang) * 1.7f + 5f, seed + 77, 3);
            float rim = Mathf.Lerp(0.62f, 1f, Mathf.Clamp01((lobe - 0.3f) / 0.45f));
            float rho = Mathf.Sqrt(x * x + z * z) / (radius * rim);
            float w = Mathf.Clamp01((1f - rho) / 0.42f);
            w = w * w * (3f - 2f * w);
            return Mathf.Lerp(-0.045f * radius, (h + 0.02f * radius) * w, w);
        }

        // A patch of the work's own sediment on the tile's seabed, at most `radius` from the middle (a
        // square grid of n×n squares mapped onto a disc): its outline lobed and irregular, its height
        // from `height` tapering over its outer part down to just under the tile's floor, so the
        // tile's own seabed (and its plants, grown round the work's footprint) take over with no rim.
        // Colour from `color`, smooth-shaded. The part sunk under the floor is left out.
        static void BankGround(Builder b, float radius, int n, Func<float, float, float> height, Func<float, float, float, Color> color, int seed = 0)
        {
            float Faded(float x, float z) => BankPatchY(x, z, radius, seed, height(x, z));
            var idx = new int[n + 1, n + 1];
            float e = radius / n * 0.5f;
            for (int i = 0; i <= n; i++)
            for (int j = 0; j <= n; j++)
            {
                float u = i * 2f / n - 1f, v = j * 2f / n - 1f;
                float x = radius * u * Mathf.Sqrt(1f - v * v * 0.5f), z = radius * v * Mathf.Sqrt(1f - u * u * 0.5f);
                float y = Faded(x, z);
                var nrm = new Vector3(Faded(x - e, z) - Faded(x + e, z), 2f * e, Faded(x, z - e) - Faded(x, z + e)).normalized;
                idx[i, j] = b.AddVertex(new Vector3(x, y, z), nrm, color(x, z, y));
            }
            for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
            {
                int a = idx[i, j], c = idx[i + 1, j], d = idx[i + 1, j + 1], f = idx[i, j + 1];
                var below = (b.Vertex(a) + b.Vertex(d)) * 0.5f - Vector3.up * radius;
                float sunk = -0.022f * radius; // wholly under the floor: unseen, and not the work's footprint
                if (b.Vertex(a).y > sunk || b.Vertex(c).y > sunk || b.Vertex(d).y > sunk) b.AddSharedTri(a, c, d, below);
                if (b.Vertex(a).y > sunk || b.Vertex(d).y > sunk || b.Vertex(f).y > sunk) b.AddSharedTri(a, d, f, below);
            }
        }

        // A shell round its beak at `at`: polar about the beak, the margin `outline(θ)` away (θ 0 the
        // front, along local +z, scaled by s), the upper surface `upper(ρ, θ)` above the commissure and
        // the lower `lower` below it (null: no lower surface, a single valve seen from above), the
        // commissure lifted `edge(θ)` at the margin. Both surfaces must come to 0 at ρ = 1.
        static void BankShell(Builder b, Vector3 at, Quaternion rot, float s, int nr, int nt,
                              Func<float, float> outline, Func<float, float, float> upper, Func<float, float, float> lower,
                              Func<float, float> edge, Func<float, float, bool, Color> color)
        {
            var up = rot * Vector3.up;
            Vector3 Local(float rho, float th, bool top)
            {
                float r = outline(th) * rho;
                float y = edge(th) * rho * rho + (top ? upper(rho, th) : -lower(rho, th));
                return new Vector3(Mathf.Sin(th) * r, y, Mathf.Cos(th) * r);
            }
            foreach (bool top in new[] { true, false })
            {
                if (!top && lower == null) continue;
                var side = top ? Vector3.up : Vector3.down;
                var ring = new int[nr + 1, nt];
                int center = b.AddVertex(at + rot * Local(0f, 0f, top) * s, rot * side, color(0f, 0f, top));
                for (int i = 1; i <= nr; i++)
                {
                    float rho = i / (float)nr;
                    for (int j = 0; j < nt; j++)
                    {
                        float th = (j / (float)nt) * Mathf.PI * 2f - Mathf.PI;
                        var p = Local(rho, th, top);
                        float er = 0.5f / nr, et = Mathf.PI / nt;
                        var dr = Local(Mathf.Min(rho + er, 1f), th, top) - Local(rho - er, th, top);
                        var dt = Local(rho, th + et, top) - Local(rho, th - et, top);
                        var n = Vector3.Cross(dt, dr).normalized;
                        if (Vector3.Dot(n, side) < 0f) n = -n;
                        var c = color(rho, th, top) * (0.95f + 0.1f * Hash01(p * 37f + at));
                        ring[i, j] = b.AddVertex(at + rot * p * s, rot * n, c);
                    }
                }
                for (int j = 0; j < nt; j++)
                {
                    int j1 = (j + 1) % nt;
                    var pc = (b.Vertex(center) + b.Vertex(ring[1, j]) + b.Vertex(ring[1, j1])) / 3f;
                    b.AddSharedTri(center, ring[1, j], ring[1, j1], pc - (top ? up : -up) * s);
                    for (int i = 1; i < nr; i++)
                    {
                        int a = ring[i, j], c = ring[i + 1, j], d = ring[i + 1, j1], f = ring[i, j1];
                        var inside = (b.Vertex(a) + b.Vertex(d)) * 0.5f - (top ? up : -up) * s;
                        b.AddSharedTri(a, c, d, inside);
                        b.AddSharedTri(a, d, f, inside);
                    }
                }
            }
        }

        // A smooth tube along `pts`, `sides` round, its radius along it from radius(t), capped at the ends
        // (flat with `canal` the colour at their middle)
        static void BankTube(Builder b, List<Vector3> pts, Func<float, float> radius, int sides, Color color, Color? canal = null)
        {
            int n = pts.Count;
            if (n < 2) return;
            var rings = new int[n, sides];
            var prevU = Vector3.zero;
            for (int k = 0; k < n; k++)
            {
                var tan = (pts[Mathf.Min(k + 1, n - 1)] - pts[Mathf.Max(k - 1, 0)]).normalized;
                var u = k == 0 ? Vector3.Cross(tan, Mathf.Abs(tan.y) < 0.95f ? Vector3.up : Vector3.right).normalized
                               : Vector3.ProjectOnPlane(prevU, tan).normalized; // carried along, so the tube doesn't twist
                var v = Vector3.Cross(tan, u);
                prevU = u;
                float r = radius(k / (n - 1f));
                for (int i = 0; i < sides; i++)
                {
                    float a = Mathf.PI * 2f * i / sides;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var c = color * (0.88f + 0.2f * Hash01(pts[k] * 53f + d)) * (0.8f + 0.2f * (0.5f + 0.5f * d.y));
                    rings[k, i] = b.AddVertex(pts[k] + d * r, d, c);
                }
            }
            for (int k = 0; k + 1 < n; k++)
            {
                var mid = (pts[k] + pts[k + 1]) * 0.5f;
                for (int i = 0; i < sides; i++)
                {
                    int i1 = (i + 1) % sides;
                    b.AddSharedTri(rings[k, i], rings[k + 1, i], rings[k + 1, i1], mid);
                    b.AddSharedTri(rings[k, i], rings[k + 1, i1], rings[k, i1], mid);
                }
            }
            foreach (int k in new[] { 0, n - 1 })
            {
                var dir = (k == 0 ? pts[0] - pts[1] : pts[n - 1] - pts[n - 2]).normalized;
                // rounded ends, or flat ones (a jointed face) darkening to the canal in the middle
                int tip = b.AddVertex(pts[k] + dir * radius(k / (n - 1f)) * (canal.HasValue ? 0f : 0.6f), dir, canal ?? color * 0.95f);
                for (int i = 0; i < sides; i++)
                    b.AddSharedTri(rings[k, i], rings[k, (i + 1) % sides], tip, pts[k] - dir * radius(0f));
            }
        }
    }
}
