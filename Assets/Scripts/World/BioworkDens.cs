using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of bioworks (BioworkMeshes.CreateBiowork): BeaverPond, GatorHole, Wallow, BatRoost, BurrowWarren, NestingGround
    //   BeaverPond     a stream dammed by a curved dam of sticks laid with the flow and packed with mud on
    //                  its upstream face, the pond behind it with the domed stick-and-mud lodge and its
    //                  winter food cache, drowned dead trees standing in the water, gnawed stumps with
    //                  their pointed tops and wood chips, felled trunks
    //   GatorHole      a deep pool kept open in the marsh, its muddy banks scored with slide marks, an
    //                  alligator basking on the bank and one afloat
    //                  with only eyes, nostrils and back above water, turtles on a log
    //   Wallow         a pan of churned wet mud with puddles and body-shaped hollows, the ground round
    //                  it trampled bare and printed with round (elephant) and cloven (bison) tracks,
    //                  trails leading in, and a dead rubbing tree caked with mud to the height of a back
    //   BatRoost       a limestone outcrop with a deep cave mouth, bats hanging in clusters under its
    //                  lip with their wings folded, a stream of bats flying out, guano streaking the
    //                  rock and whitening the ground below
    //   BurrowWarren   burrow mouths, each in its crater or fan of dug earth, bare runways worn
    //                  between them
    //   NestingGround  a mudflat colony of mud-cone nests set evenly a neck's length apart, an egg in
    //                  the crater of most, the ground whitened with droppings, shallow puddles
    // `DenFacing` turns the front (the dam, the cave mouth) to -z, toward the game camera.
    public static partial class MapFeatureMeshes
    {
        const float DenFacing = -1f;

        static readonly Color DenPeeled    = new(0.80f, 0.70f, 0.50f); // wood a beaver has stripped of bark
        static readonly Color DenStickBark = new(0.36f, 0.29f, 0.22f);
        static readonly Color DenGreyWood  = new(0.55f, 0.53f, 0.50f); // long dead, weathered
        static readonly Color DenWetMud    = new(0.20f, 0.16f, 0.11f);
        static readonly Color DenMud       = new(0.34f, 0.27f, 0.19f);
        static readonly Color DenDryMud    = new(0.52f, 0.44f, 0.33f);
        static readonly Color DenEarth     = new(0.44f, 0.34f, 0.23f);
        static readonly Color DenShallow   = new(0.30f, 0.33f, 0.22f); // water over mud
        static readonly Color DenDeep      = new(0.06f, 0.13f, 0.14f);
        static readonly Color DenGator     = new(0.15f, 0.16f, 0.12f);
        static readonly Color DenLimestone = new(0.66f, 0.63f, 0.57f);
        static readonly Color DenGuano     = new(0.80f, 0.78f, 0.70f);
        static readonly Color DenBatWing   = new(0.10f, 0.08f, 0.07f);
        static readonly Color DenBatFur    = new(0.30f, 0.22f, 0.15f);
        static readonly Color DenAspenBark = new(0.82f, 0.82f, 0.74f);
        static readonly Color DenNestMud   = new(0.64f, 0.58f, 0.48f);

        // ---------- The works ----------

        // (each through DenOpaque: the map shader reads vertex alpha as a flag, horn, jaw or leaf)
        static void FineBeaverPond(Builder b, System.Random rng, float size, bool sea) { int f = b.VertexCount; DenBeaverPond(b, rng, size, sea); DenOpaque(b, f); }
        static void FineGatorHole(Builder b, System.Random rng, float size, bool sea) { int f = b.VertexCount; DenGatorHole(b, rng, size, sea); DenOpaque(b, f); }
        static void FineWallow(Builder b, System.Random rng, float size, bool sea) { int f = b.VertexCount; DenWallow(b, rng, size, sea); DenOpaque(b, f); }
        static void FineBatRoost(Builder b, System.Random rng, float size) { int f = b.VertexCount; DenBatRoost(b, rng, size); DenOpaque(b, f); }
        static void FineBurrowWarren(Builder b, System.Random rng, float size) { int f = b.VertexCount; DenBurrowWarren(b, rng, size); DenOpaque(b, f); }
        static void FineNestingGround(Builder b, System.Random rng, float size) { int f = b.VertexCount; DenNestingGround(b, rng, size); DenOpaque(b, f); }

        static void DenOpaque(Builder b, int from)
        {
            for (int i = from; i < b.VertexCount; i++) { var c = b.VertexColor(i); if (c.a != 1f) { c.a = 1f; b.SetVertexColor(i, c); } }
        }

        // Each work brings only the ground it makes (a pond and its banks, a mud pan, runways, a
        // whitened colony): a patch whose edge sinks just under the tile's own surface (DenEdge), so
        // the tile's ground shows round it, and no plants of its own: the tile's own plants are grown
        // round its footprint (Bioworks). The model is laid on the tile's ground, y 0 its surface,
        // which hides anything below it (so a pool can't be dug into it: the work's ground stands a
        // little above the tile, its water just under that).

        static void DenBeaverPond(Builder b, System.Random rng, float size, bool sea)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            // local frame: x across the valley, u downstream (toward the camera)
            Vector3 P(float x, float u, float y) => new Vector3(x, y, u * DenFacing);
            float B = 0.01f * s; // the banks stand this high, so the pond and stream can be sunk into them above the tile
            float damU = 0.24f * s, pondLevel = B - 0.004f * s, lowLevel = B - 0.007f * s;
            float DamAt(float x) => damU - 0.07f * s * (1f - Mathf.Clamp01((x / (0.4f * s)) * (x / (0.4f * s)))); // bowed upstream
            float Shore(float x, float u) => 0.34f * s * (0.85f + 0.3f * Mathf.PerlinNoise(seed + x * 3f, seed + u * 3f));
            float PondD(float x, float u) => Mathf.Sqrt(x * x * 0.8f + (u + 0.06f * s) * (u + 0.06f * s));
            float Meander(float u) => 0.025f * s * Mathf.Sin(u * 9f / s);
            // how much of the ground here is the beavers' (1) rather than the tile's (0): the pond and its
            // banks, the dam, the stream below it
            float M(float x, float u)
            {
                float wob = 0.18f * (DenNoise(seed + 30f, x * 6f / s, u * 6f / s) - 0.5f);
                float pond = u < DamAt(x) + 0.05f * s ? Mathf.InverseLerp(1.42f, 1.08f, PondD(x, u) / Shore(x, u) + wob) : 0f;
                float dam = Mathf.InverseLerp(0.09f * s, 0.05f * s, Mathf.Abs(u - DamAt(x))) * Mathf.InverseLerp(0.5f * s, 0.42f * s, Mathf.Abs(x));
                float stream = u > DamAt(x) ? Mathf.InverseLerp(0.1f * s, 0.045f * s, Mathf.Abs(x - Meander(u)) + wob * 0.05f * s) * Mathf.InverseLerp(0.62f * s, 0.5f * s, u) : 0f;
                return Mathf.Max(pond, Mathf.Max(dam, stream));
            }
            float H(float x, float u)
            {
                float h = B + 0.003f * s * DenNoise(seed, x * 4f / s, u * 4f / s);
                if (u < DamAt(x)) // the pond basin above the dam
                {
                    float bowl = Mathf.Clamp01(1f - PondD(x, u) / Shore(x, u));
                    h = Mathf.Lerp(h, B - 0.009f * s, Mathf.SmoothStep(0f, 1f, bowl * 1.6f));
                }
                else // the stream's bed below it
                {
                    float d = x - Meander(u);
                    h = Mathf.Lerp(h, B - 0.0095f * s, Mathf.Exp(-d * d / (0.0016f * s * s)));
                }
                return DenEdge(h, M(x, u), s);
            }
            Color C(float x, float u, float y)
            {
                float n = DenNoise(seed + 9f, x * 14f / s, u * 14f / s);
                if (u > DamAt(x) + 0.02f * s) return y < lowLevel + 0.002f * s ? Color.Lerp(DenWetMud, DenMud, n) : Color.Lerp(DenMud, DenDryMud, 0.5f * n + 0.5f * Mathf.Clamp01(1f - M(x, u) * 2f));
                if (y < pondLevel + 0.002f * s) return Color.Lerp(DenWetMud, DenMud, n);
                // the banks: trodden mud, drier up the slope and out to where they meet the tile's ground
                var bank = Color.Lerp(Color.Lerp(DenMud, DenEarth, n), DenDryMud, Mathf.InverseLerp(pondLevel, B + 0.003f * s, y) * 0.5f);
                return Color.Lerp(DenDryMud, bank, Mathf.Clamp01(M(x, u) * 2f));
            }
            float Gy(float x, float u) => Mathf.Max(H(x, u), 0f); // on the work's ground or the tile's
            if (!sea)
            {
                DenGround(b, 0.75f * s, 80, 200, (x, z) => H(x, z * DenFacing), (x, z, y) => C(x, z * DenFacing, y));
                DenWater(b, 0.75f * s, pondLevel, (x, z) => H(x, z * DenFacing), (x, z) => z * DenFacing < DamAt(x) + 0.03f * s && PondD(x, z * DenFacing) < Shore(x, z * DenFacing));
                DenWater(b, 0.75f * s, lowLevel, (x, z) => H(x, z * DenFacing), (x, z) => z * DenFacing > DamAt(x) - 0.03f * s && Mathf.Abs(x - Meander(z * DenFacing)) < 0.035f * s && M(x, z * DenFacing) > 0.9f);
                // the dam: a mud bank along the curve, faced with sticks
                var line = new List<Vector3>();
                for (int i = 0; i <= 24; i++)
                {
                    float x = Mathf.Lerp(-0.42f, 0.42f, i / 24f) * s;
                    line.Add(P(x, DamAt(x), 0f));
                }
                DenRidge(b, rng, line, 0.045f * s, pondLevel + 0.011f * s, -0.004f * s, seed, DenMud, DenWetMud);
                for (int k = 0; k < 280; k++)
                {
                    float x = Range(rng, -0.39f, 0.39f) * s, along = Range(rng, -0.03f, 0.045f) * s;
                    float u = DamAt(x) + along;
                    float y = pondLevel + 0.011f * s - 0.5f * Mathf.Max(0f, along) + Range(rng, -0.005f, 0.003f) * s;
                    // most sticks lie with the flow, butt end upstream; some across, piled on top
                    bool across = rng.NextDouble() < 0.35;
                    float len = Range(rng, 0.04f, 0.1f) * s;
                    var dir = across ? new Vector3(1f, Range(rng, -0.1f, 0.1f), Range(rng, -0.3f, 0.3f))
                                     : new Vector3(Range(rng, -0.4f, 0.4f), Range(rng, -0.3f, -0.05f), DenFacing);
                    dir = dir.normalized * len;
                    var mid = P(x, u, y);
                    bool peeled = rng.NextDouble() < 0.55;
                    DenStick(b, rng, mid - dir * 0.5f, mid + dir * 0.5f, Range(rng, 0.0025f, 0.005f) * s, peeled ? DenPeeled : DenStickBark);
                }
            }
            // the lodge: a dome of mud and sticks out in the pond, a little off centre
            float lr = 0.12f * s, lh = 0.085f * s;
            var lodge = P(0.08f * s, -0.12f * s, sea ? -0.02f * s : B - 0.009f * s);
            DenDome(b, rng, lodge, lr, lh, 28, 18, seed + 20f, DenMud, DenStickBark);
            for (int k = 0; k < 200; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), up = Mathf.Sqrt(Range(rng, 0.05f, 1f));
                float ring = Mathf.Sqrt(1f - up * up);
                var n = new Vector3(Mathf.Cos(a) * ring, up, Mathf.Sin(a) * ring);
                var on = lodge + new Vector3(n.x * lr, n.y * lh, n.z * lr) * 1.01f;
                if (on.y < (sea ? 0f : pondLevel) - 0.003f * s) continue;
                var tangent = Vector3.Cross(n, Random3Den(rng)).normalized * Range(rng, 0.035f, 0.09f) * s;
                DenStick(b, rng, on - tangent * 0.5f, on + tangent * 0.5f + n * Range(rng, -0.004f, 0.01f) * s,
                         Range(rng, 0.0025f, 0.005f) * s, rng.NextDouble() < 0.4 ? DenPeeled : DenStickBark);
            }
            // the food cache: branches pushed into the pond bed beside the lodge, their tops out of the water
            var cache = lodge + P(-0.13f * s, 0.02f * s, 0f) - new Vector3(0f, lodge.y, 0f);
            for (int k = 0; k < 40; k++)
            {
                var foot = cache + new Vector3(Range(rng, -0.045f, 0.045f) * s, (sea ? 0f : pondLevel) - 0.012f * s, Range(rng, -0.035f, 0.035f) * s);
                var tip = foot + new Vector3(Range(rng, -0.6f, 0.6f), Range(rng, 0.3f, 0.8f), Range(rng, -0.6f, 0.6f)).normalized * Range(rng, 0.05f, 0.1f) * s;
                DenStick(b, rng, foot, tip, 0.003f * s, DenStickBark);
                DenStick(b, rng, Vector3.Lerp(foot, tip, 0.6f), tip + new Vector3(Range(rng, -0.03f, 0.03f), 0.01f, Range(rng, -0.03f, 0.03f)) * s, 0.0015f * s, DenStickBark * 1.1f);
            }
            // drowned trees: grey snags standing in the flooded ground (the pond killed them)
            for (int k = 0, placed = 0; k < 40 && placed < 4; k++)
            {
                float x = Range(rng, -0.28f, 0.26f) * s, u = Range(rng, -0.34f, 0.08f) * s;
                if (!sea && (u > DamAt(x) - 0.04f * s || M(x, u) < 0.8f)) continue;
                var at = P(x, u, 0f);
                if ((at - new Vector3(lodge.x, 0f, lodge.z)).magnitude < 0.17f * s) continue;
                DenSnag(b, rng, at + Vector3.up * ((sea ? 0f : pondLevel) - 0.01f * s), Range(rng, 0.2f, 0.32f) * s, DenGreyWood);
                placed++;
            }
            if (sea) return;
            // the beavers' felling round the shore: gnawed stumps with chips, trunks felled toward the water
            int stumps = 0, felled = 0;
            for (int k = 0; k < 600 && (stumps < 9 || felled < 3); k++)
            {
                float x = Range(rng, -0.6f, 0.6f) * s, u = Range(rng, -0.6f, 0.3f) * s;
                float shore = PondD(x, u) / Shore(x, u);
                if (u > DamAt(x) - 0.07f * s || shore < 1.0f || shore > 1.55f || x * x + u * u > 0.36f * s * s) continue;
                var at = P(x, u, Gy(x, u));
                if (stumps < 9) { DenStump(b, rng, at, Range(rng, 0.014f, 0.022f) * s, s); stumps++; }
                else
                {
                    // felled toward the water, the chewed point at the stump end
                    var toward = new Vector3(-x, 0f, -(u + 0.06f * s) * DenFacing).normalized;
                    DenLog(b, rng, at, toward, Range(rng, 0.16f, 0.24f) * s, Range(rng, 0.011f, 0.016f) * s, DenAspenBark, true);
                    felled++;
                }
            }
        }

        static void DenGatorHole(Builder b, System.Random rng, float size, bool sea)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.012f * s, level = B - 0.004f * s;
            float poolR(float a) => 0.25f * s * (0.85f + 0.3f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.5f, seed + Mathf.Sin(a) * 1.5f));
            var slides = new List<float>();
            for (int k = rng.Next(3, 5); k > 0; k--) slides.Add(Range(rng, 0f, Mathf.PI * 2f));
            float SlideAt(float a)
            {
                float best = 0f;
                foreach (var sa in slides) best = Mathf.Max(best, Mathf.Exp(-Mathf.Pow(Mathf.DeltaAngle(a * Mathf.Rad2Deg, sa * Mathf.Rad2Deg) / 6f, 2f)));
                return best;
            }
            // 0 at the waterline, 1 up the bank
            float T(float x, float z) => (Mathf.Sqrt(x * x + z * z) - poolR(Mathf.Atan2(z, x))) / (0.09f * s);
            // the gator's own ground: the hole and its banks, worn bare where it slides in
            float M(float x, float z)
            {
                float t = T(x, z) + 0.5f * (DenNoise(seed + 30f, x * 7f / s, z * 7f / s) - 0.5f);
                return Mathf.Max(Mathf.InverseLerp(1.9f, 1.3f, t), SlideAt(Mathf.Atan2(z, x)) * Mathf.InverseLerp(3f, 2.2f, t));
            }
            float H(float x, float z)
            {
                float a = Mathf.Atan2(z, x), t = T(x, z);
                float h = B + 0.002f * s * DenNoise(seed, x * 6f / s, z * 6f / s);
                if (t < 0f) h = Mathf.Lerp(level, 0.001f * s, Mathf.SmoothStep(0f, 1f, -t * 1.5f)); // the deep hole
                else if (t < 1f) h = Mathf.Lerp(level, h + 0.002f * s, Mathf.SmoothStep(0f, 1f, t)) - 0.002f * s * SlideAt(a) * (1f - t);
                else h += 0.002f * s - 0.0015f * s * SlideAt(a) * Mathf.Clamp01(2f - t);
                return DenEdge(h, M(x, z) * 1.5f, s);
            }
            Color C(float x, float z, float y)
            {
                float a = Mathf.Atan2(z, x), t = T(x, z);
                float n = DenNoise(seed + 5f, x * 16f / s, z * 16f / s);
                if (t < 1.1f || SlideAt(a) > 0.5f && t < 2f) return Color.Lerp(DenWetMud, DenMud, Mathf.Clamp01(t) * 0.8f + 0.2f * n);
                return Color.Lerp(DenMud, DenEarth, 0.3f + 0.5f * n); // the trampled bank above
            }
            if (!sea)
            {
                DenGround(b, 0.6f * s, 48, 140, H, C);
                DenWater(b, 0.6f * s, level, H, (x, z) => M(x, z) > 0.5f && T(x, z) < 0.6f);
            }
            float Gy(float x, float z) => sea ? 0.002f * s : Mathf.Max(H(x, z), 0f);
            // one alligator hauled out on a slide, its tail toward the water; one afloat
            float sa0 = slides[0], br = poolR(sa0) + 0.05f * s;
            var bank = new Vector3(Mathf.Cos(sa0) * br, 0f, Mathf.Sin(sa0) * br);
            bank.y = Gy(bank.x, bank.z);
            DenAlligator(b, rng, bank, new Vector3(Mathf.Cos(sa0), 0f, Mathf.Sin(sa0)), 0.3f * s, -1f);
            float fa = sa0 + Range(rng, 1.8f, 3.2f);
            var afloat = new Vector3(Mathf.Cos(fa), 0f, Mathf.Sin(fa)) * 0.1f * s;
            DenAlligator(b, rng, afloat + Vector3.up * level, new Vector3(Mathf.Cos(fa + 1.4f), 0f, Mathf.Sin(fa + 1.4f)), 0.27f * s, level);
            // a half-sunk log with turtles basking on it
            float la = sa0 + Mathf.PI * Range(rng, 0.7f, 1.3f);
            var logAt = new Vector3(Mathf.Cos(la), 0f, Mathf.Sin(la)) * (poolR(la) - 0.03f * s) + Vector3.up * (level - 0.003f * s);
            var logDir = new Vector3(-Mathf.Sin(la), 0f, Mathf.Cos(la));
            DenLog(b, rng, logAt - logDir * 0.07f * s, logDir, 0.15f * s, 0.011f * s, DenGreyWood * 0.8f, false);
            for (int k = 0; k < 3; k++)
                DenTurtle(b, rng, logAt + logDir * Range(rng, -0.05f, 0.06f) * s + Vector3.up * 0.009f * s, 0.016f * s);
        }

        static void DenWallow(Builder b, System.Random rng, float size, bool sea)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = sea ? 0f : 0.012f * s, level = B - 0.007f * s;
            float panR(float a) => 0.3f * s * (0.8f + 0.35f * Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.3f, seed + Mathf.Sin(a) * 1.3f));
            var hollows = new List<(Vector2 c, Vector2 dir, float len)>();
            for (int k = rng.Next(3, 6); k > 0; k--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.17f) * s, o = Range(rng, 0f, Mathf.PI);
                hollows.Add((new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, new Vector2(Mathf.Cos(o), Mathf.Sin(o)), Range(rng, 0.07f, 0.11f) * s));
            }
            var trails = new List<float>();
            for (int k = rng.Next(3, 6); k > 0; k--) trails.Add(Range(rng, 0f, 360f));
            float TrailAt(float a, float r)
            {
                float best = 0f;
                foreach (var t in trails) best = Mathf.Max(best, Mathf.Exp(-Mathf.Pow(Mathf.DeltaAngle(a * Mathf.Rad2Deg, t + 8f * Mathf.Sin(r * 9f / s)) * r / (0.03f * s * Mathf.Rad2Deg), 2f)));
                return best;
            }
            // the wallowers' ground: the pan, the trampled ring round it and the trails leading in
            float M(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z), a = Mathf.Atan2(z, x), t = r / panR(a);
                float wob = 0.3f * (DenNoise(seed + 30f, x * 7f / s, z * 7f / s) - 0.5f);
                return Mathf.Max(Mathf.InverseLerp(1.65f, 1.35f, t + wob), TrailAt(a, r) * Mathf.InverseLerp(0.66f * s, 0.56f * s, r));
            }
            float H(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z), a = Mathf.Atan2(z, x), t = r / panR(a);
                float churn = 0.002f * s * (DenNoise(seed + 1f, x * 30f / s, z * 30f / s) - 0.5f);
                float h = B + 0.002f * s * DenNoise(seed, x * 5f / s, z * 5f / s);
                if (t < 1f)
                {
                    h = Mathf.Lerp(B - 0.011f * s, h, Mathf.SmoothStep(0f, 1f, Mathf.Pow(t, 2.2f))) + churn * (1.2f - t)
                        - 0.003f * s * Mathf.Max(0f, DenNoise(seed + 2f, x * 7f / s, z * 7f / s) - 0.4f);
                    foreach (var (c, dir, len) in hollows) // where a body lay in the mud
                    {
                        var p = new Vector2(x, z) - c;
                        float along = Vector2.Dot(p, dir) / len, across = (p.x * dir.y - p.y * dir.x) / (len * 0.45f);
                        h -= 0.004f * s * Mathf.Exp(-(along * along + across * across) * 2.5f);
                    }
                }
                else if (t < 1.25f) h += 0.003f * s * Mathf.Sin((t - 1f) * Mathf.PI * 4f); // the lip of thrown-out mud
                else h = Mathf.Lerp(h, 0.004f * s, Mathf.Clamp01(t - 1.25f) * 2f); // the trampled ground and trails, barely above the tile
                return DenEdge(h, M(x, z) * 1.6f, s);
            }
            Color C(float x, float z, float y)
            {
                float r = Mathf.Sqrt(x * x + z * z), a = Mathf.Atan2(z, x), t = r / panR(a);
                float n = DenNoise(seed + 6f, x * 20f / s, z * 20f / s);
                if (t < 0.85f) return Color.Lerp(DenWetMud, DenMud, 0.4f * n);
                if (t < 1.3f) // drying mud, cracked at the edge
                {
                    float crack = Mathf.Abs(DenNoise(seed + 8f, x * 40f / s, z * 40f / s) - 0.5f) < 0.04f ? 0.7f : 1f;
                    return Color.Lerp(DenMud, DenDryMud, Mathf.InverseLerp(0.85f, 1.3f, t)) * crack;
                }
                return Color.Lerp(DenEarth, DenDryMud, n); // trodden bare
            }
            if (!sea) DenGround(b, 0.7f * s, 60, 160, H, C);
            DenWater(b, 0.7f * s, level, H, (x, z) => sea || M(x, z) > 0.5f && Mathf.Sqrt(x * x + z * z) < panR(Mathf.Atan2(z, x)),
                     new Color(0.36f, 0.31f, 0.22f), new Color(0.30f, 0.30f, 0.27f)); // muddy water, the sky in it
            // tracks: round elephant prints and cloven bison prints, thick on the lip and along the trails
            for (int k = 0; k < 260; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), t = Range(rng, 0.75f, 1.9f), r = t * panR(a);
                if (r > 0.62f * s) continue;
                float x = Mathf.Cos(a) * r, z = Mathf.Sin(a) * r;
                if (!sea && M(x, z) < 0.4f) continue;
                float facing = a + Mathf.PI + Range(rng, -0.6f, 0.6f);
                var at = new Vector3(x, Mathf.Max(sea ? 0f : H(x, z), level) + 0.0008f * s, z);
                if (rng.NextDouble() < 0.5) DenPrint(b, rng, at, Range(rng, 0.012f, 0.017f) * s, 1f, facing, false);
                else DenPrint(b, rng, at, Range(rng, 0.007f, 0.009f) * s, 1.3f, facing, true);
            }
            if (sea) return;
            // the rubbing post: a dead tree by the pan, its bark worn and caked with mud to the height of a back
            float ra = Range(rng, 0f, Mathf.PI * 2f), rr = Mathf.Min(1.3f * panR(ra), 0.5f * s);
            var root = new Vector3(Mathf.Cos(ra) * rr, 0f, Mathf.Sin(ra) * rr);
            root.y = Mathf.Max(H(root.x, root.z), 0f);
            int from = b.VertexCount;
            DenSnag(b, rng, root, 0.36f * s, DenGreyWood * 0.85f);
            for (int i = from; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i);
                if (v.y - root.y < 0.1f * s)
                    b.SetVertexColor(i, Color.Lerp(DenDryMud, DenMud, Hash01(v)) * (0.85f + 0.3f * (v.y - root.y) / (0.1f * s)));
            }
        }

        static void DenBatRoost(Builder b, System.Random rng, float size)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            // the azimuth the cave mouth faces (toward the camera)
            float mouthAz = DenFacing > 0f ? Mathf.PI * 0.5f : -Mathf.PI * 0.5f;
            var front = new Vector3(Mathf.Cos(mouthAz), 0f, Mathf.Sin(mouthAz));
            var center = -front * 0.08f * s;
            const float mouthW = 0.55f; // half-width of the mouth, radians round the outcrop
            // limestone beds stacked in steps, each set back a little from the one below; the lowest two
            // cut back deep into the rock at the mouth, so the third spans over it as the cave's roof
            float[] thick = { 0.12f, 0.1f, 0.11f, 0.09f, 0.08f };
            float[] reach = { 0.54f, 0.53f, 0.52f, 0.5f, 0.46f };
            const int segs = 84;
            float y0 = -0.02f * s, roofY = 0f;
            var roofAt = center;
            var beds = new List<System.Func<float, float>>();
            var drifts = new List<Vector3>();
            for (int k = 0; k < thick.Length; k++)
            {
                int kk = k;
                float bs = seed + k * 17f, shift = 0.015f * k;
                var drift = new Vector3(Range(rng, -0.02f, 0.02f), 0f, Range(rng, -0.02f, 0.02f)) * s * k; // the beds don't sit square
                float R(float a)
                {
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    float r = reach[kk] * s * (0.78f + 0.4f * DenNoise(bs, Mathf.Cos(a) * 1.4f + 3f, Mathf.Sin(a) * 1.4f + 3f))
                            * (0.95f + 0.1f * DenNoise(bs + 1f, Mathf.Cos(a) * 5f, Mathf.Sin(a) * 5f)); // weathered outline
                    r -= Vector3.Dot(dir, front) * shift * s;                 // each bed set back from the front
                    if (kk < 3)
                    {
                        float off = Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, mouthAz * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                        float cut = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((mouthW * (kk == 0 ? 1f : kk == 1 ? 0.85f : 0.6f) - off) / 0.18f));
                        r *= 1f - 0.62f * cut; // the cave runs back into the rock, an arch narrowing upward
                    }
                    return r;
                }
                beds.Add(R);
                drifts.Add(drift);
                float top = y0 + thick[k] * s;
                DenSlab(b, center + drift, R, y0, top, segs, (a, y, up, depthIn, p) =>
                {
                    var c = up ? Color.Lerp(DenLimestone * 1.05f, DenLimestone * 0.8f, DenNoise(bs + 3f, p.x * 12f / s, p.z * 12f / s))
                               : Color.Lerp(DenLimestone * 1.15f, DenLimestone * 0.88f, DenNoise(bs + 3f, a * 6f, y * 40f / s));
                    if (!up)
                    {
                        c *= 0.86f + 0.14f * Mathf.Sin(y * 260f / s + DenNoise(bs + 4f, a * 3f, 0f) * 5f); // fine bedding lines
                        c *= 1f - 0.3f * Mathf.Pow(DenNoise(bs + 5f, a * 16f, 0f), 3f) * 2f;             // dark streaks where water runs
                    }
                    if (up) // weathered tops: grey lichen crusts and darker solution pits
                        c *= 0.66f + 0.24f * DenNoise(bs + 6f, p.x * 20f / s, p.z * 20f / s) - 0.15f * Mathf.Clamp01(DenNoise(bs + 8f, p.x * 50f / s, p.z * 50f / s) * 2f - 1.2f);
                    return Color.Lerp(c, new Color(0.035f, 0.03f, 0.028f), depthIn); // dark deep in the cave
                }, kk < 3 ? mouthAz : float.NaN, mouthW);
                if (k == 3) { roofY = y0; roofAt = center + drift; }
                y0 = top;
            }
            var roof = beds[3];
            var floor0 = beds[0];
            // the cave floor: guano piled deep inside, the litter spilling out of the mouth
            var apron = center + front * 0.5f * s;
            // (a thin, ragged spill, longer out from the mouth than across it)
            float Spill(float x, float z)
            {
                float along = Vector3.Dot(new Vector3(x, 0f, z), front), across = Vector3.Dot(new Vector3(x, 0f, z), Vector3.Cross(front, Vector3.up));
                float d = Mathf.Sqrt(across * across + (along + 0.05f * s) * (along + 0.05f * s) * 0.45f) / (0.15f * s);
                return Mathf.InverseLerp(1.15f, 0.8f, d + 0.35f * (DenNoise(seed + 52f, x * 12f / s, z * 12f / s) - 0.5f));
            }
            DenGround(b, 0.24f * s, 30, 90, (x, z) => DenEdge(0.0025f * s + 0.002f * s * DenNoise(seed + 50f, x * 25f / s, z * 25f / s), Spill(x, z) * 1.5f, s),
                      (x, z, y) => Color.Lerp(DenEarth, DenGuano * 0.85f, Mathf.Clamp01(Spill(x, z) * 1.2f) * (0.4f + 0.6f * DenNoise(seed + 51f, x * 40f / s, z * 40f / s))),
                      new Vector3(apron.x, 0f, apron.z));
            // bats hanging in packed clusters from the roof just inside the mouth, heads down, wings folded
            int hung = 0;
            for (int tries = 0; tries < 6000 && hung < 170; tries++)
            {
                float a = mouthAz + Range(rng, -mouthW, mouthW) * 0.85f;
                if (DenNoise(seed + 40f, a * 5f, 0f) < 0.4f) continue; // in clusters
                float rOut = roof(a) - 0.015f * s, rIn = Mathf.Max(floor0(a) * 1.05f, rOut - 0.2f * s);
                float r = Mathf.Lerp(rOut, rIn, Mathf.Pow(Range(rng, 0f, 1f), 1.5f));
                var at = roofAt + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * r + Vector3.up * (roofY - 0.002f * s);
                DenHangingBat(b, rng, at, Range(rng, 0.028f, 0.034f) * s);
                hung++;
            }
            // scree and boulders fallen from the beds round the foot
            for (int k = 0; k < 46; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                if (Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, mouthAz * Mathf.Rad2Deg)) < 25f) continue;
                float r = floor0(a) + Range(rng, 0.01f, 0.12f) * s;
                var at = center + new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                if (at.magnitude > 0.7f * s) continue;
                AddRock(b, rng, at, Range(rng, 0.01f, 0.04f) * s, DenLimestone * Range(rng, 0.75f, 0.95f));
            }
            // and a stream of them flying out at dusk, spiralling up and away
            var outAt = center + front * 0.42f * s + Vector3.up * roofY * 0.6f;
            for (int k = 0; k < 60; k++)
            {
                float t = Mathf.Pow(Range(rng, 0f, 1f), 0.7f);
                var p = outAt + front * t * 0.3f * s + Vector3.up * (0.04f + t * t * 0.55f) * s
                      + new Vector3(Mathf.Cos(t * 9f + seed), 0f, Mathf.Sin(t * 9f + seed)) * t * 0.14f * s
                      + Random3Den(rng) * (0.02f + 0.06f * t) * s;
                DenFlyingBat(b, rng, p, Range(rng, 0.035f, 0.045f) * s, Range(rng, 0f, Mathf.PI * 2f));
            }
        }

        // A bed of rock: an outline `R(angle)` round `at` from `y0` up to `y1`, sides slightly bulging,
        // a flat top and an underside (seen under overhangs). `color(angle, y, top?, deepIn)`; deepIn
        // (0..1) is how far a side lies back inside the cave mouth at `mouthAz` (NaN: none)
        static void DenSlab(Builder b, Vector3 at, System.Func<float, float> R, float y0, float y1, int segs,
                            System.Func<float, float, bool, float, Vector3, Color> color, float mouthAz, float mouthW)
        {
            var side = new DenMesh();
            float[] ys = { y0, Mathf.Lerp(y0, y1, 0.35f), Mathf.Lerp(y0, y1, 0.8f), y1 };
            float[] bulge = { 0.985f, 1.015f, 1.01f, 0.975f };
            float Deep(float a)
            {
                if (float.IsNaN(mouthAz)) return 0f;
                float off = Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, mouthAz * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                return Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((mouthW * 0.85f - off) / 0.25f));
            }
            for (int i = 0; i < ys.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                float a = j * Mathf.PI * 2f / segs, r = R(a) * bulge[i];
                float wob = (y1 - y0) * 0.35f * (Mathf.PerlinNoise(at.x * 40f + Mathf.Cos(a) * 2.5f + i * 0.3f, at.z * 40f + Mathf.Sin(a) * 2.5f) - 0.5f);
                float yy = ys[i] + (i == 0 || i == ys.Length - 1 ? wob * 0.3f : wob);
                var p = at + new Vector3(Mathf.Cos(a) * r, yy, Mathf.Sin(a) * r);
                side.Add(p, color(a, yy, false, Deep(a), p));
            }
            for (int i = 0; i + 1 < ys.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                int p = i * segs + j, q = i * segs + (j + 1) % segs, u = (i + 1) * segs + j, v = (i + 1) * segs + (j + 1) % segs;
                var inside = at + Vector3.up * (ys[i] + ys[i + 1]) * 0.5f;
                side.Tri(p, q, v, inside); side.Tri(p, v, u, inside);
            }
            side.Flush(b);
            // top and underside: discs on a polar grid, each its own vertices (a hard edge at the rim)
            const int capRings = 16;
            for (int face = 0; face < 2; face++)
            {
                var cap = new DenMesh();
                float y = face == 0 ? y1 : y0;
                cap.Add(at + Vector3.up * y, color(0f, y, face == 0, 0f, at + Vector3.up * y));
                for (int i = 1; i <= capRings; i++)
                for (int j = 0; j < segs; j++)
                {
                    float a = j * Mathf.PI * 2f / segs, r = R(a) * (face == 0 ? 0.975f : 0.985f) * i / capRings;
                    var p = at + new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r);
                    if (face == 0 && i < capRings) // a weathered top: uneven, pitted
                        p.y += (y1 - y0) * 0.12f * (DenNoise(at.x * 7f + 3f, p.x * 30f, p.z * 30f) - 0.5f) * Mathf.Clamp01(2f * (capRings - i) / capRings);
                    cap.Add(p, color(a, y, face == 0, face == 1 ? 0.6f : 0f, p));
                }
                var inside = at + Vector3.up * (face == 0 ? y - 1f : y + 1f);
                for (int j = 0; j < segs; j++) cap.Tri(0, 1 + j, 1 + (j + 1) % segs, inside);
                for (int i = 1; i < capRings; i++)
                for (int j = 0; j < segs; j++)
                {
                    int p0 = 1 + (i - 1) * segs + j, q0 = 1 + (i - 1) * segs + (j + 1) % segs, p1 = 1 + i * segs + j, q1 = 1 + i * segs + (j + 1) % segs;
                    cap.Tri(p0, p1, q1, inside); cap.Tri(p0, q1, q0, inside);
                }
                cap.Flush(b);
            }
        }

        static void DenBurrowWarren(Builder b, System.Random rng, float size)
        {
            float s = size, seed = Range(rng, 0f, 100f);
            var holes = Scatter(rng, 14, 0.45f * s, 0.13f * s, new List<Vector2>());
            // runways: each burrow joined to its two nearest
            var runs = new List<(Vector2, Vector2)>();
            foreach (var p in holes)
            {
                var near = new List<Vector2>(holes);
                near.Sort((a, c) => (a - p).sqrMagnitude.CompareTo((c - p).sqrMagnitude));
                for (int k = 1; k < Mathf.Min(3, near.Count); k++) runs.Add((p, near[k]));
            }
            float RunAt(float x, float z)
            {
                var q = new Vector2(x, z);
                float best = 0f;
                foreach (var (a, c) in runs)
                {
                    var ab = c - a;
                    float t = Mathf.Clamp01(Vector2.Dot(q - a, ab) / ab.sqrMagnitude);
                    // the path wanders a little
                    var on = a + ab * t + new Vector2(-ab.y, ab.x).normalized * 0.012f * s * Mathf.Sin(t * 7f + a.x * 20f);
                    best = Mathf.Max(best, Mathf.Exp(-(q - on).sqrMagnitude / (0.0001f * s * s)));
                }
                return best;
            }
            // the runways worn bare between the mounds, just over the tile's grass
            float H(float x, float z) => DenEdge(0.0015f * s + 0.001f * s * DenNoise(seed, x * 9f / s, z * 9f / s), RunAt(x, z) * 2.2f - 0.4f, s);
            Color C(float x, float z, float y) => Color.Lerp(DenEarth, DenDryMud, DenNoise(seed + 2f, x * 22f / s, z * 22f / s)) * (0.9f + 0.2f * DenNoise(seed + 9f, x * 60f / s, z * 60f / s));
            DenGround(b, 0.6f * s, 50, 150, H, C);
            foreach (var p in holes)
            {
                var at = new Vector3(p.x, 0f, p.y);
                if (rng.NextDouble() < 0.5) DenCraterMound(b, rng, at, Range(rng, 0.055f, 0.08f) * s, s); // a raised rim round the mouth
                else DenSpoilFan(b, rng, at, Range(rng, 0.06f, 0.09f) * s, Range(rng, 0f, Mathf.PI * 2f), s); // a fan of earth kicked out
            }
        }

        static void DenNestingGround(Builder b, System.Random rng, float size)
        {
            float s = size, seed = Range(rng, 0f, 100f), B = 0.008f * s, level = B - 0.0015f * s;
            float Outline(float x, float z) => 0.6f * s * (0.85f + 0.3f * Mathf.PerlinNoise(seed + x * 3f, seed + z * 3f));
            // the colony's ground, whitened by its droppings, out to its irregular edge
            float M(float x, float z) => Mathf.InverseLerp(1.1f, 0.96f, Mathf.Sqrt(x * x + z * z) / Outline(x, z));
            float H(float x, float z) => DenEdge(B + 0.006f * s * (DenNoise(seed, x * 4f / s, z * 4f / s) - 0.5f), M(x, z) * 1.5f, s);
            Color C(float x, float z, float y)
            {
                float r = Mathf.Sqrt(x * x + z * z), n = DenNoise(seed + 2f, x * 30f / s, z * 30f / s);
                var mud = Color.Lerp(DenMud, DenDryMud, DenNoise(seed + 3f, x * 8f / s, z * 8f / s));
                // droppings whiten the ground, thickest among the nests
                float white = Mathf.Clamp01(1.2f - r / Outline(x, z)) * (0.3f + 0.7f * n);
                return Color.Lerp(mud, DenGuano, white * 0.55f);
            }
            DenGround(b, 0.75f * s, 60, 160, H, C);
            DenWater(b, 0.75f * s, level, H, (x, z) => M(x, z) > 0.7f, new Color(0.40f, 0.38f, 0.30f), new Color(0.30f, 0.32f, 0.28f));
            // the nests on a jittered hex lattice, a neck's reach apart
            float gap = 0.068f * s;
            for (int row = -10; row <= 10; row++)
            for (int col = -10; col <= 10; col++)
            {
                float x = (col + 0.5f * (row & 1)) * gap + Range(rng, -0.2f, 0.2f) * gap, z = row * gap * 0.866f + Range(rng, -0.2f, 0.2f) * gap;
                if (M(x, z) < 0.9f || rng.NextDouble() < 0.08) continue;
                float y = H(x, z);
                if (y < level - 0.001f * s) continue; // none in the puddles
                DenMudNest(b, rng, new Vector3(x, y, z), Range(rng, 0.018f, 0.022f) * s, s);
            }
            // pebbles, broken shell and moulted feathers about the colony
            for (int k = 0; k < 160; k++)
            {
                float x = Range(rng, -0.7f, 0.7f) * s, z = Range(rng, -0.7f, 0.7f) * s;
                if (M(x, z) < 0.6f) continue;
                var at = new Vector3(x, H(x, z), z);
                if (rng.NextDouble() < 0.5) AddRock(b, rng, at, Range(rng, 0.002f, 0.005f) * s, Color.Lerp(DenDryMud, ShellGrey, Range(rng, 0f, 1f)));
                else DenFeather(b, rng, at + Vector3.up * 0.0008f * s, Range(rng, 0.008f, 0.014f) * s);
            }
        }

        // ---------- Ground and water ----------

        // A work's ground fading into the tile's: `m` 1 where it is the work's (height h), eased down to
        // just under the tile's surface where it is 0, so the work's patch ends in an irregular edge
        static float DenEdge(float h, float m, float s) => Mathf.Lerp(-0.006f * s, h, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(m)));

        // Fractal value noise 0..1 (Perlin, three octaves)
        static float DenNoise(float seed, float x, float z) =>
            (Mathf.PerlinNoise(seed + x, seed * 1.7f + z) * 0.57f + Mathf.PerlinNoise(seed + 31f + x * 2.1f, seed + z * 2.1f) * 0.29f +
             Mathf.PerlinNoise(seed + 77f + x * 4.3f, seed + 13f + z * 4.3f) * 0.14f);

        static float DenNoise3(float seed, Vector3 p) =>
            (DenNoise(seed, p.x, p.y) + DenNoise(seed + 11f, p.y, p.z) + DenNoise(seed + 23f, p.z, p.x)) / 3f * 1.3f - 0.15f;

        static Vector3 Random3Den(System.Random rng) => new(Range(rng, -1f, 1f), Range(rng, -1f, 1f), Range(rng, -1f, 1f));

        // A smooth-shaded mesh of shared vertices: normals summed from the faces round each vertex.
        // Each triangle is wound to face away from its `inside` point.
        sealed class DenMesh
        {
            readonly List<Vector3> v = new();
            readonly List<Color> c = new();
            readonly List<int> t = new();
            readonly List<Vector3> ins = new();
            public int Count => v.Count;
            public Vector3 this[int i] => v[i];
            public int Add(Vector3 p, Color col) { v.Add(p); c.Add(col); return v.Count - 1; }
            public void Tri(int a, int b, int d, Vector3 inside) { t.Add(a); t.Add(b); t.Add(d); ins.Add(inside); }
            public void TriUp(int a, int b, int d) => Tri(a, b, d, (v[a] + v[b] + v[d]) / 3f - Vector3.up);
            public void Flush(Builder b)
            {
                var n = new Vector3[v.Count];
                for (int i = 0, f = 0; i < t.Count; i += 3, f++)
                {
                    int a = t[i], bb = t[i + 1], cc = t[i + 2];
                    var fn = Vector3.Cross(v[bb] - v[a], v[cc] - v[a]);
                    if (Vector3.Dot(fn, (v[a] + v[bb] + v[cc]) / 3f - ins[f]) < 0f) { t[i + 1] = cc; t[i + 2] = bb; fn = -fn; }
                    n[a] += fn; n[bb] += fn; n[cc] += fn;
                }
                int o = b.VertexCount;
                for (int i = 0; i < v.Count; i++) b.AddVertex(v[i], n[i].sqrMagnitude > 1e-12f ? n[i].normalized : Vector3.up, c[i]);
                for (int i = 0; i < t.Count; i += 3)
                {
                    var fn = Vector3.Cross(v[t[i + 1]] - v[t[i]], v[t[i + 2]] - v[t[i]]);
                    var cen = (v[t[i]] + v[t[i + 1]] + v[t[i + 2]]) / 3f;
                    b.AddSharedTri(o + t[i], o + t[i + 1], o + t[i + 2], cen - fn.normalized);
                }
            }
        }

        // A disc of ground of `radius` on a polar grid, heights and colours from the functions
        static void DenGround(Builder b, float radius, int rings, int segs, System.Func<float, float, float> height,
                              System.Func<float, float, float, Color> color, Vector3 offset = default)
        {
            var m = new DenMesh();
            float h0 = height(0f, 0f);
            m.Add(offset + new Vector3(0f, h0, 0f), color(0f, 0f, h0));
            for (int i = 1; i <= rings; i++)
            {
                float r = radius * i / rings;
                for (int j = 0; j < segs; j++)
                {
                    float a = (j + 0.5f * (i & 1)) * Mathf.PI * 2f / segs;
                    float x = Mathf.Cos(a) * r, z = Mathf.Sin(a) * r, y = height(x, z);
                    m.Add(offset + new Vector3(x, y, z), color(x, z, y) * (0.96f + 0.08f * Hash01(new Vector3(x, 0f, z))));
                }
            }
            // (none where the patch has sunk under the tile's surface)
            float under = offset.y - 0.003f * radius;
            DenPolarTris(m, rings, segs, (a, c, d) => m[a].y > under || m[c].y > under || m[d].y > under);
            m.Flush(b);
        }

        // Triangles of a polar grid (centre 0, then `segs` a ring); `keep` drops triangles
        static void DenPolarTris(DenMesh m, int rings, int segs, System.Func<int, int, int, bool> keep)
        {
            int R(int i, int j) => 1 + (i - 1) * segs + ((j % segs) + segs) % segs;
            void T(int a, int c, int d) { if (keep == null || keep(a, c, d)) m.TriUp(a, c, d); }
            for (int j = 0; j < segs; j++) T(0, R(1, j), R(1, j + 1));
            for (int i = 1; i < rings; i++)
            for (int j = 0; j < segs; j++)
            {
                // (ring i+1 is turned half a step from ring i: the quad's diagonal is close enough)
                int a = R(i, j), c = R(i, j + 1), d = R(i + 1, j), e = R(i + 1, j + 1);
                T(a, d, e); T(a, e, c);
            }
        }

        // Still water at `level` over the ground (shown where the ground is lower), dark where deep;
        // `where` keeps part of it (x, z)
        static void DenWater(Builder b, float radius, float level, System.Func<float, float, float> ground,
                             System.Func<float, float, bool> where, Color? shallow = null, Color? deep = null)
        {
            const int rings = 40, segs = 110;
            var m = new DenMesh();
            var wet = new List<bool>();
            Color sh = shallow ?? DenShallow, dp = deep ?? DenDeep;
            void Add(float x, float z)
            {
                float depth = level - ground(x, z);
                wet.Add(depth > -0.01f * radius && x * x + z * z < 0.6f * radius * radius && (where == null || where(x, z)));
                var c = Color.Lerp(sh, dp, Mathf.SmoothStep(0f, 1f, depth / (0.008f * radius)));
                c *= 0.94f + 0.12f * Mathf.PerlinNoise(x * 9f / radius + 5f, z * 3f / radius); // ripples of light
                m.Add(new Vector3(x, level, z), c);
            }
            Add(0f, 0f);
            for (int i = 1; i <= rings; i++)
            for (int j = 0; j < segs; j++)
            {
                float a = (j + 0.5f * (i & 1)) * Mathf.PI * 2f / segs, r = radius * 0.97f * i / rings;
                Add(Mathf.Cos(a) * r, Mathf.Sin(a) * r);
            }
            DenPolarTris(m, rings, segs, (a, c, d) => wet[a] || wet[c] || wet[d]);
            m.Flush(b);
        }

        // ---------- Shapes ----------

        // A surface of revolution round `at`: profile points (radius, height, colour) from the outside in;
        // `stretch` (0..1) pushes it out on one side, toward `toward`
        static void DenLathe(Builder b, System.Random rng, Vector3 at, (float r, float y, Color c)[] profile, int segs,
                             float jitter, float stretch = 0f, float toward = 0f)
        {
            var m = new DenMesh();
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            var wob = new float[segs];
            for (int j = 0; j < segs; j++) wob[j] = 1f + Range(rng, -jitter, jitter);
            for (int i = 0; i < profile.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                float a = rot + j * Mathf.PI * 2f / segs;
                float k = (1f + stretch * Mathf.Max(0f, Mathf.Cos(a - toward)) * (i < profile.Length - 2 ? 1f : 0.3f)) * Mathf.Lerp(1f, wob[j], 0.7f + 0.3f * Mathf.Sin(i * 1.7f));
                var p = at + new Vector3(Mathf.Cos(a) * profile[i].r * k, profile[i].y, Mathf.Sin(a) * profile[i].r * k);
                m.Add(p, profile[i].c * (0.92f + 0.16f * Hash01(p)));
            }
            for (int i = 0; i + 1 < profile.Length; i++)
            for (int j = 0; j < segs; j++)
            {
                int a = i * segs + j, c = i * segs + (j + 1) % segs, d = (i + 1) * segs + j, e = (i + 1) * segs + (j + 1) % segs;
                // outward and upward: away from a point below on the axis
                var inside = at + Vector3.up * (Mathf.Min(profile[i].y, profile[i + 1].y) - 0.05f);
                bool hollow = profile[i + 1].y < profile[i].y && profile[i + 1].r < profile[i].r; // going down into a crater: faces up and in
                if (hollow) { var cen = (m[a] + m[e]) * 0.5f; inside = cen - Vector3.up * 0.01f + (cen - new Vector3(at.x, cen.y, at.z)) * 0.5f; }
                m.Tri(a, c, e, inside); m.Tri(a, e, d, inside);
            }
            m.Flush(b);
        }

        // A bent stick from a to b (two six-sided lengths), a pale cut end
        static void DenStick(Builder b, System.Random rng, Vector3 a, Vector3 c, float r, Color color)
        {
            var mid = (a + c) * 0.5f + Random3Den(rng) * (c - a).magnitude * 0.04f;
            var col = Shade(rng, color, 0.12f);
            DenRod(b, a, mid, r, r * 0.92f, col, Range(rng, 0f, 1f));
            DenRod(b, mid, c, r * 0.92f, r * 0.75f, col * 0.95f, Range(rng, 0f, 1f));
        }

        // A four-sided rod (a stick seen from afar), each side its own shade
        static void DenRod(Builder b, Vector3 from, Vector3 to, float r0, float r1, Color color, float turn)
        {
            var axis = (to - from).normalized;
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.99f ? Vector3.up : Vector3.right).normalized;
            var v = Vector3.Cross(axis, u);
            var inside = (from + to) * 0.5f;
            for (int i = 0; i < 4; i++)
            {
                float a0 = (i + turn) * Mathf.PI * 0.5f, a1 = (i + 1 + turn) * Mathf.PI * 0.5f;
                var d0 = u * Mathf.Cos(a0) + v * Mathf.Sin(a0);
                var d1 = u * Mathf.Cos(a1) + v * Mathf.Sin(a1);
                b.AddQuad(from + d0 * r0, from + d1 * r0, to + d1 * r1, to + d0 * r1, color * (0.88f + 0.08f * i), inside);
            }
        }

        // A grey dead tree standing in the water, a few bare broken branches
        static void DenSnag(Builder b, System.Random rng, Vector3 root, float h, Color color)
        {
            var lean = new Vector3(Range(rng, -0.05f, 0.05f), 0f, Range(rng, -0.05f, 0.05f)) * h;
            var top = root + Vector3.up * h + lean;
            AddLimb(b, root, Vector3.Lerp(root, top, 0.5f), 0.022f * h, 0.017f * h, Shade(rng, color, 0.1f));
            AddLimb(b, Vector3.Lerp(root, top, 0.5f), top, 0.017f * h, 0.006f * h, Shade(rng, color, 0.1f));
            for (int k = rng.Next(3, 6); k > 0; k--)
            {
                var fork = Vector3.Lerp(root, top, Range(rng, 0.45f, 0.9f));
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var tip = fork + new Vector3(Mathf.Cos(a), Range(rng, 0.3f, 0.9f), Mathf.Sin(a)) * Range(rng, 0.12f, 0.3f) * h;
                AddLimb(b, fork, tip, 0.009f * h, 0.003f * h, Shade(rng, color, 0.1f));
            }
        }

        // A gnawed stump: bark below, the beaver's hourglass cut tapering to a pale point, chips round it
        static void DenStump(Builder b, System.Random rng, Vector3 root, float r, float s)
        {
            float h = Range(rng, 0.025f, 0.04f) * s;
            AddLimb(b, root - Vector3.up * 0.005f * s, root + Vector3.up * h, r * 1.1f, r, Shade(rng, DenAspenBark * 0.85f, 0.08f));
            var top = root + Vector3.up * h;
            AddLimb(b, top, top + Vector3.up * r * 1.6f + Random3Den(rng) * r * 0.3f, r, r * 0.08f, Shade(rng, new Color(0.92f, 0.74f, 0.48f), 0.05f));
            for (int k = 0; k < 14; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 1.3f, 3.5f) * r;
                var at = root + new Vector3(Mathf.Cos(a) * d, 0.001f * s, Mathf.Sin(a) * d);
                DenFlake(b, rng, at, Range(rng, 0.003f, 0.006f) * s, DenPeeled);
            }
        }

        // A fallen trunk lying from `foot` along `dir`, branches on the far end; `chewed`: the cut end
        // is a point, the bark gnawed off in patches
        static void DenLog(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float len, float r, Color bark, bool chewed)
        {
            dir = dir.normalized;
            var end = foot + dir * len;
            int n = 5;
            var prev = foot + Vector3.up * r * 0.7f;
            for (int k = 1; k <= n; k++)
            {
                var p = foot + dir * len * k / n + Vector3.up * r * 0.7f;
                var col = chewed && rng.NextDouble() < 0.35 ? DenPeeled : bark;
                AddLimb(b, prev, p, r * (1f - 0.08f * (k - 1)), r * (1f - 0.08f * k), Shade(rng, col, 0.08f));
                prev = p;
            }
            if (chewed) AddLimb(b, foot + Vector3.up * r * 0.7f, foot - dir * r * 1.6f + Vector3.up * r * 0.7f, r, r * 0.1f, Shade(rng, DenPeeled, 0.05f));
            for (int k = rng.Next(3, 6); k > 0; k--)
            {
                var fork = foot + dir * len * Range(rng, 0.5f, 1f) + Vector3.up * r * 0.7f;
                var side = Vector3.Cross(dir, Vector3.up) * (rng.NextDouble() < 0.5 ? 1f : -1f);
                var tip = fork + (dir * 0.6f + side * Range(rng, 0.3f, 0.9f) + Vector3.up * Range(rng, 0f, 0.4f)).normalized * len * Range(rng, 0.25f, 0.45f);
                AddLimb(b, fork, tip, r * 0.35f, r * 0.12f, Shade(rng, bark, 0.08f));
            }
        }

        // A small flat flake (a wood chip, a feather's vane) lying on the ground
        static void DenFlake(Builder b, System.Random rng, Vector3 at, float len, Color color)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * len * 0.5f;
            var w = new Vector3(-d.z, 0f, d.x) * 0.45f;
            var lift = Vector3.up * len * 0.15f;
            b.AddTri(at - d, at + w + lift, at + d, Shade(rng, color, 0.1f), at - Vector3.up);
            b.AddTri(at - d, at + d, at - w, Shade(rng, color, 0.1f) * 0.9f, at - Vector3.up);
        }

        static void DenFeather(Builder b, System.Random rng, Vector3 at, float len)
        {
            var col = rng.NextDouble() < 0.5 ? new Color(0.95f, 0.78f, 0.78f) : new Color(0.96f, 0.94f, 0.92f);
            DenFlake(b, rng, at, len, col);
        }







        // A dome (half an ellipsoid) of mud with sticks' colour worked through it, lumpy
        static void DenDome(Builder b, System.Random rng, Vector3 at, float r, float h, int segs, int rings, float seed, Color mud, Color sticks)
        {
            var m = new DenMesh();
            for (int i = 0; i <= rings; i++)
            for (int j = 0; j < segs; j++)
            {
                float lat = i / (float)rings * Mathf.PI * 0.5f, a = j * Mathf.PI * 2f / segs;
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(lat), Mathf.Sin(lat), Mathf.Sin(a) * Mathf.Cos(lat));
                float k = 1f + 0.12f * (DenNoise3(seed, d * 3f) - 0.5f) + 0.06f * (DenNoise3(seed + 4f, d * 9f) - 0.5f);
                var p = at + new Vector3(d.x * r, d.y * h, d.z * r) * k;
                var c = Color.Lerp(mud, sticks, DenNoise3(seed + 9f, d * 12f)) * (0.85f + 0.15f * d.y);
                m.Add(p, c);
            }
            int top = m.Add(at + Vector3.up * h * 1.02f, mud);
            for (int i = 0; i < rings; i++)
            for (int j = 0; j < segs; j++)
            {
                int a = i * segs + j, c = i * segs + (j + 1) % segs, d = (i + 1) * segs + j, e = (i + 1) * segs + (j + 1) % segs;
                m.Tri(a, c, e, at); m.Tri(a, e, d, at);
            }
            for (int j = 0; j < segs; j++) m.Tri(rings * segs + j, rings * segs + (j + 1) % segs, top, at);
            m.Flush(b);
        }

        // A ridge along `line`: a rounded bank `width` across rising to `top`, its foot at `foot`
        static void DenRidge(Builder b, System.Random rng, List<Vector3> line, float width, float top, float foot, float seed, Color c0, Color c1)
        {
            var m = new DenMesh();
            const int across = 9;
            for (int i = 0; i < line.Count; i++)
            {
                var t = (line[Mathf.Min(i + 1, line.Count - 1)] - line[Mathf.Max(i - 1, 0)]).normalized;
                var side = new Vector3(-t.z, 0f, t.x);
                float end = Mathf.Min(i, line.Count - 1 - i) < 2 ? 0.6f : 1f;
                for (int k = 0; k < across; k++)
                {
                    float u = k / (float)(across - 1) * 2f - 1f;
                    float y = Mathf.Lerp(foot, top * end + foot * (1f - end), Mathf.Pow(Mathf.Max(0f, Mathf.Cos(u * Mathf.PI * 0.5f)), 0.6f));
                    y += 0.006f * width / 0.05f * (DenNoise(seed, i * 0.7f, k * 0.9f) - 0.5f);
                    var p = line[i] + side * u * width * (1.3f - 0.3f * Mathf.Abs(u)) + Vector3.up * y;
                    m.Add(p, Color.Lerp(c0, c1, DenNoise(seed + 5f, i * 1.3f, k * 1.7f)));
                }
            }
            for (int i = 0; i + 1 < line.Count; i++)
            for (int k = 0; k + 1 < across; k++)
            {
                int a = i * across + k, c = i * across + k + 1, d = (i + 1) * across + k, e = (i + 1) * across + k + 1;
                var inside = (line[i] + line[i + 1]) * 0.5f + Vector3.up * (foot - 0.05f);
                m.Tri(a, c, e, inside); m.Tri(a, e, d, inside);
            }
            m.Flush(b);
        }

        // A rock mass: an ellipsoid whose radius each way is scaled by `shape(direction)` and coloured by `color`
        static void DenRockMass(Builder b, Vector3 at, Vector3 radii, int rings, int segs, System.Func<Vector3, float> shape,
                                System.Func<Vector3, Vector3, Color> color)
        {
            var m = new DenMesh();
            for (int i = 0; i <= rings; i++)
            for (int j = 0; j < segs; j++)
            {
                // from a little below the ground to the top
                float lat = Mathf.Lerp(-0.15f, 1f, i / (float)rings) * Mathf.PI * 0.5f, a = j * Mathf.PI * 2f / segs;
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(lat), Mathf.Sin(lat), Mathf.Sin(a) * Mathf.Cos(lat));
                var p = at + Vector3.Scale(d, radii) * shape(d);
                m.Add(p, color(d, p));
            }
            int top = m.Add(at + Vector3.up * radii.y * shape(Vector3.up), color(Vector3.up, at + Vector3.up * radii.y));
            for (int i = 0; i < rings; i++)
            for (int j = 0; j < segs; j++)
            {
                int a = i * segs + j, c = i * segs + (j + 1) % segs, d = (i + 1) * segs + j, e = (i + 1) * segs + (j + 1) % segs;
                // outward from the axis at this height (the cave mouth's recess still faces out of the rock)
                var cen = (m[a] + m[e]) * 0.5f;
                float latMid = Mathf.Lerp(-0.15f, 1f, (i + 0.5f) / rings) * Mathf.PI * 0.5f, aMid = (j + 0.5f) * Mathf.PI * 2f / segs;
                var dir = new Vector3(Mathf.Cos(aMid) * Mathf.Cos(latMid), Mathf.Sin(latMid), Mathf.Sin(aMid) * Mathf.Cos(latMid));
                m.Tri(a, c, e, cen - dir); m.Tri(a, e, d, cen - dir);
            }
            for (int j = 0; j < segs; j++) m.Tri(rings * segs + j, rings * segs + (j + 1) % segs, top, at);
            m.Flush(b);
        }

        // A lofted body: rings of ellipses (half-width, half-height) along a spine, closed at both ends
        static void DenLoft(Builder b, Vector3[] spine, float[] w, float[] h, int sides, System.Func<int, float, Color> color, float flatBelly = 0f)
        {
            var m = new DenMesh();
            int n = spine.Length;
            for (int i = 0; i < n; i++)
            {
                var t = (spine[Mathf.Min(i + 1, n - 1)] - spine[Mathf.Max(i - 1, 0)]).normalized;
                var side = Vector3.Cross(Vector3.up, t);
                if (side.sqrMagnitude < 1e-6f) side = Vector3.right;
                side.Normalize();
                var up = Vector3.Cross(t, side);
                for (int k = 0; k < sides; k++)
                {
                    float a = k * Mathf.PI * 2f / sides, sn = Mathf.Sin(a);
                    if (sn < 0f) sn *= 1f - flatBelly;
                    m.Add(spine[i] + side * Mathf.Cos(a) * w[i] + up * sn * h[i], color(i, Mathf.Sin(a)));
                }
            }
            int c0 = m.Add(spine[0] - (spine[1] - spine[0]).normalized * Mathf.Min(w[0], h[0]) * 0.5f, color(0, 0f));
            int c1 = m.Add(spine[n - 1] + (spine[n - 1] - spine[n - 2]).normalized * Mathf.Min(w[n - 1], h[n - 1]) * 0.5f, color(n - 1, 0f));
            for (int i = 0; i + 1 < n; i++)
            for (int k = 0; k < sides; k++)
            {
                int a = i * sides + k, c = i * sides + (k + 1) % sides, d = (i + 1) * sides + k, e = (i + 1) * sides + (k + 1) % sides;
                var inside = (spine[i] + spine[i + 1]) * 0.5f;
                m.Tri(a, c, e, inside); m.Tri(a, e, d, inside);
            }
            for (int k = 0; k < sides; k++)
            {
                m.Tri(k, (k + 1) % sides, c0, spine[0] + (spine[1] - spine[0]) * 0.5f);
                m.Tri((n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides, c1, spine[n - 1] + (spine[n - 2] - spine[n - 1]) * 0.5f);
            }
            m.Flush(b);
        }

        // ---------- Animals ----------

        // An alligator `len` long lying with its head toward `facing`; `water` above the ground: afloat,
        // with only its eyes, nostrils and the ridge of its back clear of the water
        static void DenAlligator(Builder b, System.Random rng, Vector3 at, Vector3 facing, float len, float water)
        {
            facing = new Vector3(facing.x, 0f, facing.z).normalized;
            var side = Vector3.Cross(Vector3.up, facing);
            bool afloat = water > -0.5f;
            // along the body from the tail tip (0) to the snout (1): half-width, half-height
            float[] u  = { 0.00f, 0.10f, 0.22f, 0.34f, 0.44f, 0.52f, 0.60f, 0.68f, 0.75f, 0.80f, 0.84f, 0.88f, 0.92f, 0.96f, 1.00f };
            float[] hw = { 0.004f, 0.010f, 0.018f, 0.028f, 0.040f, 0.056f, 0.064f, 0.062f, 0.052f, 0.040f, 0.040f, 0.034f, 0.028f, 0.025f, 0.018f };
            float[] hh = { 0.006f, 0.014f, 0.022f, 0.028f, 0.030f, 0.032f, 0.034f, 0.033f, 0.030f, 0.024f, 0.022f, 0.016f, 0.011f, 0.010f, 0.007f };
            int n = u.Length;
            var spine = new Vector3[n];
            var w = new float[n];
            var h = new float[n];
            float wave = Range(rng, 0.3f, 0.7f) * (rng.NextDouble() < 0.5 ? 1f : -1f);
            for (int i = 0; i < n; i++)
            {
                float along = (u[i] - 0.55f) * len;
                // the tail curves to one side as it lies
                float sway = wave * 0.08f * len * Mathf.Pow(Mathf.Max(0f, 0.5f - u[i]) * 2f, 2f);
                w[i] = hw[i] * len; h[i] = hh[i] * len;
                float y = afloat ? water - h[i] * 0.55f : at.y + h[i] * 0.85f;
                spine[i] = new Vector3(at.x, 0f, at.z) + facing * along + side * sway + Vector3.up * y;
            }
            var top = DenGator;
            DenLoft(b, spine, w, h, 12, (i, up) => Color.Lerp(new Color(0.42f, 0.40f, 0.30f), top, Mathf.Clamp01(up * 2f + 0.6f)) * (0.9f + 0.2f * Hash01(spine[i] * 50f + Vector3.one * up)), 0.5f);
            // the bony scutes: rows of keeled plates down the back, two crests along the tail
            for (int i = 2; i < n - 5; i++)
            for (int k = 0; k < 3; k++)
            {
                var p = Vector3.Lerp(spine[i], spine[i + 1], k / 3f);
                float hp = Mathf.Lerp(h[i], h[i + 1], k / 3f), wp = Mathf.Lerp(w[i], w[i + 1], k / 3f);
                int rows = u[i] < 0.45f ? 2 : 4;
                for (int r = 0; r < rows; r++)
                {
                    float off = rows == 2 ? (r == 0 ? -0.35f : 0.35f) : (r - 1.5f) * 0.32f;
                    var q = p + side * off * wp + Vector3.up * hp * (0.92f - 0.25f * off * off);
                    if (afloat && q.y < water) continue;
                    AddCone(b, rng, q - Vector3.up * 0.003f * len, 0.012f * len, (u[i] < 0.45f ? 0.022f : 0.012f) * len, Shade(rng, top * 0.85f, 0.08f));
                }
            }
            // eyes on their bumps, nostrils on the snout tip
            var head = spine[n - 4];
            for (int k = -1; k <= 1; k += 2)
            {
                var eye = head + side * k * w[n - 4] * 0.55f + Vector3.up * h[n - 4] * 0.9f;
                AddBlob(b, rng, eye, 0.009f * len, 0.7f, 0, top * 0.9f, true);
                AddBlob(b, rng, eye + facing * 0.002f * len + side * k * 0.004f * len + Vector3.up * 0.003f * len, 0.004f * len, 0.8f, 0, new Color(0.55f, 0.48f, 0.18f), true);
            }
            AddBlob(b, rng, spine[n - 1] + Vector3.up * h[n - 1] * 0.8f - facing * 0.01f * len, 0.008f * len, 0.5f, 0, top * 0.85f, true);
            if (afloat) return;
            // four short sprawling legs, the hind ones the bigger
            for (int k = -1; k <= 1; k += 2)
            for (int leg = 0; leg < 2; leg++)
            {
                int i = leg == 0 ? 5 : 8;
                var hip = spine[i] + side * k * w[i] * 0.75f;
                float l = (leg == 0 ? 0.11f : 0.09f) * len;
                var knee = hip + side * k * l * 0.6f + facing * (leg == 0 ? -0.2f : 0.25f) * l + Vector3.up * 0.1f * l;
                var foot = knee + side * k * l * 0.15f + facing * (leg == 0 ? -0.25f : 0.2f) * l;
                foot.y = at.y + 0.004f * len;
                AddLimb(b, hip, knee, 0.022f * len, 0.014f * len, top);
                AddLimb(b, knee, foot, 0.014f * len, 0.01f * len, top);
                for (int t = -2; t <= 2; t++) // splayed toes
                {
                    var toe = foot + (facing * (leg == 0 ? -0.2f : 1f) + side * k * 0.5f).normalized * 0.03f * len + Vector3.Cross(Vector3.up, facing) * t * 0.008f * len;
                    toe.y = foot.y;
                    AddLimb(b, foot, toe, 0.004f * len, 0.002f * len, top);
                }
            }
        }

        // A turtle: a domed, keeled shell, head stretched out to bask
        static void DenTurtle(Builder b, System.Random rng, Vector3 at, float r)
        {
            float a = Range(rng, 0f, Mathf.PI * 2f);
            var f = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            DenDome(b, rng, at, r, r * 0.55f, 14, 6, Range(rng, 0f, 50f), new Color(0.20f, 0.20f, 0.14f), new Color(0.30f, 0.27f, 0.16f));
            AddLimb(b, at + f * r * 0.9f + Vector3.up * r * 0.15f, at + f * r * 1.5f + Vector3.up * r * 0.35f, r * 0.2f, r * 0.17f, new Color(0.25f, 0.24f, 0.15f));
            AddBlob(b, rng, at + f * r * 1.55f + Vector3.up * r * 0.38f, r * 0.2f, 0.8f, 0, new Color(0.22f, 0.22f, 0.13f));
        }

        // A bat hanging head down from `at`, wings folded round it like a cloak
        static void DenHangingBat(Builder b, System.Random rng, Vector3 at, float len)
        {
            var tilt = new Vector3(Range(rng, -0.15f, 0.15f), 0f, Range(rng, -0.15f, 0.15f));
            var down = (Vector3.down + tilt).normalized;
            float[] t = { 0f, 0.1f, 0.35f, 0.62f, 0.78f, 0.9f, 1f };
            float[] wr = { 0.06f, 0.16f, 0.2f, 0.17f, 0.11f, 0.12f, 0.06f };
            var spine = new Vector3[t.Length];
            var w = new float[t.Length];
            var h = new float[t.Length];
            for (int i = 0; i < t.Length; i++)
            {
                spine[i] = at + down * t[i] * len;
                w[i] = wr[i] * len; h[i] = wr[i] * len * (i < 4 ? 0.8f : 1f);
            }
            var fur = Shade(rng, DenBatFur, 0.15f);
            DenLoft(b, spine, w, h, 7, (i, up) => i >= 5 ? fur : Color.Lerp(DenBatWing, fur * 0.8f, Mathf.Clamp01(up) * 0.4f));
            // ears pointing down (the feet, gripping the rock, are hidden in the fur)
            var headAt = spine[5];
            var side = Vector3.Cross(down, Vector3.forward).normalized;
            for (int k = -1; k <= 1; k += 2)
                DenRod(b, headAt + side * k * 0.06f * len, headAt + down * 0.22f * len + side * k * 0.1f * len, 0.04f * len, 0.004f * len, DenBatWing, 0f);
        }

        // A bat on the wing: body, and two membranes stretched over the arm and fingers, scalloped
        static void DenFlyingBat(Builder b, System.Random rng, Vector3 at, float span, float heading)
        {
            var f = new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading));
            var side = new Vector3(-f.z, 0f, f.x);
            float beat = Range(rng, -0.6f, 0.6f); // wings caught at different points of the beat
            AddBlob(b, rng, at, span * 0.08f, 1f, 0, DenBatFur * 0.8f);
            AddBlob(b, rng, at + f * span * 0.09f, span * 0.05f, 1f, 0, DenBatFur * 0.7f);
            for (int k = -1; k <= 1; k += 2)
            {
                var sd = side * k;
                var lift = Vector3.up * beat * span * 0.25f;
                var wrist = at + sd * span * 0.24f + f * span * 0.08f + lift * 0.6f;
                var tip = at + sd * span * 0.5f - f * span * 0.05f + lift;
                var f4 = at + sd * span * 0.42f - f * span * 0.18f + lift * 0.8f;
                var f5 = at + sd * span * 0.26f - f * span * 0.2f + lift * 0.5f;
                var hip = at - f * span * 0.1f + sd * span * 0.03f;
                var col = Shade(rng, DenBatWing, 0.15f);
                // the membrane in panels between the fingers, each edge sagging toward the body
                var mid1 = (tip + f4) * 0.5f + f * span * 0.04f;
                var mid2 = (f4 + f5) * 0.5f + f * span * 0.04f;
                var mid3 = (f5 + hip) * 0.5f + f * span * 0.04f;
                foreach (var (p, q, r) in new[] { (at, wrist, tip), (at, tip, mid1), (at, mid1, f4), (at, f4, mid2), (at, mid2, f5), (at, f5, mid3), (at, mid3, hip) })
                {
                    b.AddTri(p, q, r, col, (p + q + r) / 3f - Vector3.up * 0.01f);
                    b.AddTri(p, q, r, col * 0.8f, (p + q + r) / 3f + Vector3.up * 0.01f);
                }
            }
        }

        // ---------- Burrows, prints and nests ----------

        // A burrow mouth at the top of a crater of packed dug earth (prairie dog style)
        static void DenCraterMound(Builder b, System.Random rng, Vector3 at, float r, float s)
        {
            Color earth = Shade(rng, DenEarth, 0.08f), dry = Shade(rng, DenDryMud, 0.08f), dark = new Color(0.07f, 0.05f, 0.04f);
            float hole = 0.018f * s;
            var profile = new (float, float, Color)[]
            {
                (r * 1.15f, -0.002f * s, earth * 0.9f), (r * 0.9f, 0.006f * s, earth), (r * 0.6f, 0.016f * s, dry), (r * 0.42f, 0.022f * s, dry),
                (hole * 1.4f, 0.024f * s, dry * 0.95f), (hole * 1.05f, 0.018f * s, earth * 0.7f), (hole * 0.9f, 0.008f * s, dark * 2f),
                (hole * 0.75f, 0.003f * s, dark), (0.001f, 0.0025f * s, dark), // (its floor above the tile, which hides what is below)
            };
            DenLathe(b, rng, at, profile, 22, 0.08f);
        }

        // A burrow mouth with a fan of loose earth thrown out downhill of it (rabbit style)
        static void DenSpoilFan(Builder b, System.Random rng, Vector3 at, float r, float toward, float s)
        {
            Color earth = Shade(rng, DenEarth, 0.08f), dark = new Color(0.07f, 0.05f, 0.04f);
            float hole = 0.016f * s;
            var profile = new (float, float, Color)[]
            {
                (r * 1.1f, -0.002f * s, earth * 0.95f), (r * 0.75f, 0.006f * s, earth * 1.1f), (r * 0.4f, 0.01f * s, earth * 1.05f),
                (hole * 1.3f, 0.008f * s, earth * 0.8f), (hole, 0.0045f * s, dark * 2f), (hole * 0.8f, 0.0025f * s, dark), (0.001f, 0.002f * s, dark),
            };
            DenLathe(b, rng, at, profile, 22, 0.12f, 1.6f, toward);
        }

        // A footprint pressed in mud: a dark hollow and its squeezed-up rim; `cloven`: two halves
        static void DenPrint(Builder b, System.Random rng, Vector3 at, float r, float elong, float heading, bool cloven)
        {
            var f = new Vector3(Mathf.Cos(heading), 0f, Mathf.Sin(heading));
            var side = new Vector3(-f.z, 0f, f.x);
            int halves = cloven ? 2 : 1;
            for (int hv = 0; hv < halves; hv++)
            {
                var c = cloven ? at + side * (hv == 0 ? -0.55f : 0.55f) * r : at;
                float rr = cloven ? r * 0.55f : r;
                var m = new DenMesh();
                const int segs = 12;
                int c0 = m.Add(c - Vector3.up * 0.25f * r, Shade(rng, DenWetMud * 0.75f, 0.05f));
                for (int j = 0; j < segs; j++)
                {
                    float a = j * Mathf.PI * 2f / segs;
                    var dir = f * Mathf.Cos(a) * elong + side * Mathf.Sin(a);
                    m.Add(c + dir * rr * 0.8f - Vector3.up * 0.15f * r, DenWetMud * 0.85f);
                }
                for (int j = 0; j < segs; j++)
                {
                    float a = j * Mathf.PI * 2f / segs;
                    var dir = f * Mathf.Cos(a) * elong + side * Mathf.Sin(a);
                    m.Add(c + dir * rr * 1.15f + Vector3.up * 0.12f * r, DenMud * 1.1f);
                }
                for (int j = 0; j < segs; j++)
                {
                    int k = (j + 1) % segs;
                    m.TriUp(c0, 1 + j, 1 + k);
                    m.TriUp(1 + j, 1 + segs + j, 1 + segs + k);
                    m.TriUp(1 + j, 1 + segs + k, 1 + k);
                }
                m.Flush(b);
            }
        }

        // A truncated cone of mud with a shallow crater on top, an egg in most
        static void DenMudNest(Builder b, System.Random rng, Vector3 at, float r, float s)
        {
            float h = r * Range(rng, 0.55f, 0.8f);
            Color mud = Shade(rng, DenNestMud, 0.08f), top = Color.Lerp(mud, DenGuano, 0.3f);
            var profile = new (float, float, Color)[]
            {
                (r * 1.25f, -0.002f * s, mud * 0.85f), (r * 1.05f, h * 0.3f, mud * 0.95f), (r * 0.8f, h * 0.75f, mud),
                (r * 0.62f, h, top), (r * 0.45f, h * 0.97f, top * 0.95f), (r * 0.25f, h * 0.85f, mud * 0.8f), (0.001f, h * 0.82f, mud * 0.75f),
            };
            DenLathe(b, rng, at, profile, 12, 0.06f);
            if (rng.NextDouble() < 0.2) return;
            // the single chalky egg (a flamingo's), lying on its side
            var egg = at + Vector3.up * (h * 0.82f + 0.3f * r) + new Vector3(Range(rng, -0.1f, 0.1f), 0f, Range(rng, -0.1f, 0.1f)) * r;
            float ea = Range(rng, 0f, Mathf.PI);
            var axis = new Vector3(Mathf.Cos(ea), 0f, Mathf.Sin(ea));
            float el = 0.6f * r;
            DenLoft(b, new[] { egg - axis * el * 0.5f, egg - axis * el * 0.2f, egg + axis * el * 0.15f, egg + axis * el * 0.5f },
                    new[] { 0.16f * r, 0.36f * r, 0.36f * r, 0.2f * r }, new[] { 0.16f * r, 0.34f * r, 0.34f * r, 0.18f * r }, 8,
                    (i, up) => EggShell * (0.85f + 0.15f * up));
        }
    }
}
