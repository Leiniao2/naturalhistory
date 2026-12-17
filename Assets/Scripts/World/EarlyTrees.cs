using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // The first forests' trees, built in detail: a forest tile holds only a handful of them
    // (CreatePlantStand), so each carries its own bark, branching and spore-bearing parts.
    //   Archaeopteris  a straight conifer-like trunk, spiralled branches holding flat, fern-like
    //                  sprays of small leaves, the inner sprays of some branches fertile (rows of
    //                  spore sacs)
    //   Wattieza       (cladoxylopsids) a pole swelling to a bulbous, many-rooted base, crowned with
    //                  leafless branches that split into fans of twigs, their tips paired spore sacs;
    //                  a shed branch or two hanging below the crown
    //   Lycopsid       (Lepidodendron and kin) a tall pole patterned with rows of leaf cushions on
    //                  spreading rooting arms, forking again and again at the top into grassy-leaved
    //                  shoots tipped with spore cones
    //   Sigillaria     a ribbed column with rows of leaf scars, a brush of long grassy leaves on top
    //                  and a ring of stalked cones just below it
    //   Calamites      a ribbed, jointed stem with whorls of branches, each in turn ringed with
    //                  needle leaves at its joints and tipped with a spore cone
    // The spore sacs and cones take the species' own colour (plants.json fruit, sporeColor).
    public static partial class MapFeatureMeshes
    {
        static readonly Color SporangiumBase = new(0.88f, 0.62f, 0.18f);
        static readonly Color ArchaeopterisBark = new(0.40f, 0.33f, 0.26f);
        static readonly Color CladoxylBark      = new(0.42f, 0.36f, 0.24f);
        static readonly Color DeadBranch        = new(0.46f, 0.36f, 0.24f);

        // The spore sacs' and spore cones' colour while a plant is built: its own (plants.json
        // fruit, for spore-bearing fruit forms) or a ripe golden brown
        static Color sporeColor = SporangiumBase;
        static Color Sporangium => sporeColor;
        // whether the plant being built shows spore cones (plants.json fruit) where its form has them
        static bool showCones;

        static void SetSpores(PlantDefinition plant)
        {
            bool own = plant != null && plant.fruitForm is "Strobilus" or "Sporangia" && TryColor(plant.fruit, out _);
            sporeColor = own && TryColor(plant.fruit, out var c) ? c : SporangiumBase;
            showCones = own;
        }

        static void ClearSpores() { sporeColor = SporangiumBase; showCones = false; }

        // Forms that draw the plant's spore sacs or cones themselves, where they really grow, rather
        // than having them dotted over the leaves (AddFruitAndBlossom)
        static bool DrawsOwnSpores(PlantDefinition p) =>
            GroundDrawsOwn.Contains(p.id) || // ground species with their own (PlantShapesGround.cs)
            CanopyDrawsOwn.Contains(p.id) || // canopy species with their own (PlantShapesSpecies.cs)
            p.fruitForm is "Sporangia" or "Strobilus" && p.form switch
            {
                "Lycopsid" or "Sigillaria" or "Calamites" or "Archaeopteris" or "Wattieza" => true,
                "Cooksonia" => p.shape is not ("Cup" or "Horn"),
                "Clubmoss"  => p.shape is "Lateral" or "Pole" or "Leafy" or "" or null,
                "Horsetail" => p.shape is "Branching" or "Jointed" or "Whorled" or "" or null,
                "Moss"      => p.shape == "Capsule",
                "Cycad"     => p.shape is "Bjuvia" or "Cycas" or "Ctenis", // one cone or seed tuft in the middle (PlantShapesSpecies.cs)
                _ => false,
            };

        // ---- Archaeopteris ----

        static void AddArchaeopteris(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.66f, 0.8f);
            var bark = Shade(rng, ArchaeopterisBark);
            var up = Vector3.up;
            float la = Range(rng, 0f, Mathf.PI * 2f);
            var lean = new Vector3(Mathf.Cos(la), 0f, Mathf.Sin(la)) * 0.03f * h;
            Vector3 Trunk(float t) => root + up * h * 0.96f * t + lean * t * t;

            var pts = new List<Vector3>(); var radii = new List<float>();
            for (int i = 0; i <= 7; i++)
            {
                float t = i / 7f;
                pts.Add(Trunk(t) - (i == 0 ? up * 0.01f * s : Vector3.zero));
                radii.Add(Mathf.Lerp(0.03f, 0.006f, t) * s * (1f + 0.9f * Mathf.Pow(1f - t, 6f)));
            }
            Tube(b, pts, radii, bark, 8, ring => 0.9f + 0.2f * (ring % 2));
            AddRootFlare(b, rng, root, 0.032f * s, rng.Next(4, 6), bark * 0.95f);

            var dark = L(FernDark); var green = L(FernGreen); var light = L(FernLight);
            int n = rng.Next(16, 21);
            float yaw0 = Range(rng, 0f, Mathf.PI * 2f);
            for (int j = 0; j < n; j++)
            {
                float t = j / (float)(n - 1);
                var at = Trunk(Mathf.Lerp(0.3f, 0.94f, t));
                float yaw = yaw0 + j * 2.39996f + Range(rng, -0.25f, 0.25f); // the golden angle: a spiral
                var dir = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
                var side = new Vector3(-dir.z, 0f, dir.x);
                float len = Mathf.Lerp(0.25f, 0.07f, Mathf.Pow(t, 0.85f)) * s * Range(rng, 0.85f, 1.12f);
                float droop = Mathf.Lerp(-0.16f, 0.12f, t) * len;
                var p1 = at + dir * len * 0.45f + up * len * 0.14f;
                var p2 = at + dir * len + up * droop;
                var branch = Curve(at, p1, p2, 3);
                Tube(b, branch, new[] { Mathf.Lerp(0.008f, 0.004f, t) * s, 0.004f * s, 0.0025f * s, 0.0015f * s }, bark * 0.92f, 4);

                // flat sprays (ultimate branches with their leaves) alternating along the branch
                var spray = Color.Lerp(dark, green, Range(rng, 0.2f, 0.8f));
                bool fertile = t < 0.8f && rng.NextDouble() < 0.4;
                int m = rng.Next(6, 9);
                for (int k = 0; k < m; k++)
                {
                    float u = Mathf.Lerp(0.2f, 0.92f, k / (float)(m - 1));
                    var q = Bezier2(at, p1, p2, u);
                    var tangent = (Bezier2(at, p1, p2, Mathf.Min(u + 0.05f, 1f)) - Bezier2(at, p1, p2, Mathf.Max(u - 0.05f, 0f))).normalized;
                    float sgn = k % 2 == 0 ? 1f : -1f;
                    var pd = (tangent * 0.55f + side * sgn * 0.85f).normalized;
                    float pl = len * 0.46f * (1f - 0.5f * u) * Range(rng, 0.85f, 1.1f);
                    if (fertile && k < 2) FertileSpray(b, rng, q, pd, pl, spray * 0.9f);
                    else LeafSpray(b, rng, q, pd, pl, pl * 0.42f, rng.Next(5, 8), spray, Color.Lerp(spray, light, 0.5f));
                }
                LeafSpray(b, rng, p2, (p2 - p1).normalized, len * 0.28f, len * 0.12f, 5, spray, Color.Lerp(spray, light, 0.6f));
            }
            // the leader
            var top = Trunk(1f);
            LeafSpray(b, rng, top - up * 0.02f * s, (up * 2f + lean.normalized).normalized, 0.05f * s, 0.015f * s, 4, green, light);
        }

        // A flat spray of small fan-shaped leaves in two rows along a midrib, lying roughly level
        // (the plane the branch holds it in), paler toward its tip: Archaeopteris' "fronds"
        static void LeafSpray(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, float width, int pairs, Color c, Color tip)
        {
            dir.Normalize();
            var side = Vector3.Cross(Vector3.up, dir);
            if (side.sqrMagnitude < 1e-6f) side = Vector3.right;
            side.Normalize();
            var n = Vector3.Cross(dir, side).normalized;
            if (n.y < 0f) n = -n;
            var below = from - n * length;
            for (int i = 0; i < pairs; i++)
            {
                float t = (i + 0.5f) / pairs;
                var at = from + dir * length * t - n * length * 0.08f * t * t; // its tip bending down a little
                float w = width * (1f - 0.55f * t) * Range(rng, 0.85f, 1.1f);
                var col = Color.Lerp(c, tip, t) * Range(rng, 0.92f, 1.08f); col.a = 1f;
                for (int k = -1; k <= 1; k += 2)
                {
                    var o = (side * k * 0.8f + dir * 0.6f).normalized;
                    var outer = at + o * w;  // a broad, fan-shaped leaf
                    var l = outer - o * w * 0.5f + Vector3.Cross(n, o) * w * 0.55f;
                    var r = outer - o * w * 0.5f - Vector3.Cross(n, o) * w * 0.55f;
                    b.AddTri(at, l, outer, col, below);
                    b.AddTri(at, outer, r, col * 0.93f, below);
                }
            }
            var end = from + dir * length * 1.06f - n * length * 0.08f;
            var ec = tip; ec.a = 1f;
            b.AddTri(from + dir * length * (pairs - 0.5f) / pairs + side * width * 0.2f, end, from + dir * length * (pairs - 0.5f) / pairs - side * width * 0.2f, ec, below);
        }

        // A fertile spray: a bare midrib with two rows of spore sacs along it
        static void FertileSpray(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, Color stalk)
        {
            dir.Normalize();
            var side = Vector3.Cross(Vector3.up, dir).normalized;
            var end = from + dir * length;
            Stick(b, from, end, 0.0018f * length / 0.05f, stalk);
            int pairs = rng.Next(5, 8);
            for (int i = 0; i < pairs; i++)
            {
                var at = Vector3.Lerp(from, end, (i + 0.7f) / (pairs + 0.5f));
                for (int k = -1; k <= 1; k += 2)
                    SporeSac(b, at + side * k * 0.12f * length + Vector3.up * 0.05f * length, 0.1f * length, 0.2f * length,
                             Shade(rng, Sporangium, 0.08f), (Vector3.up + side * k * 0.6f).normalized);
            }
        }

        // ---- Wattieza and the other cladoxylopsids ----

        static void AddWattieza(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.48f, 0.6f);
            var bark = Shade(rng, CladoxylBark);
            var up = Vector3.up;
            float la = Range(rng, 0f, Mathf.PI * 2f);
            var lean = new Vector3(Mathf.Cos(la), 0f, Mathf.Sin(la)) * 0.04f * h;
            var pts = new List<Vector3>(); var radii = new List<float>();
            for (int i = 0; i <= 6; i++)
            {
                float t = i / 6f;
                pts.Add(root + up * h * t + lean * t * t - (i == 0 ? up * 0.01f * s : Vector3.zero));
                radii.Add(Mathf.Lerp(0.028f, 0.02f, t) * s * (1f + 1.5f * Mathf.Pow(1f - t, 4f))); // the swollen base
            }
            // fine lengthwise striations, darker at the scars of shed branches near the top
            Tube(b, pts, radii, bark, 10, ring => ring >= 5 ? 0.8f : 1f, side => side % 2 == 0 ? 1.06f : 0.9f);
            var top = pts[pts.Count - 1];
            // a skirt of many fine roots
            for (int i = 0, n = rng.Next(8, 12); i < n; i++)
            {
                float a = (i + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / n;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var foot = root + d * 0.045f * s + up * 0.025f * s;
                var end = root + d * Range(rng, 0.075f, 0.1f) * s - up * 0.005f * s;
                Tube(b, Curve(foot, foot + d * 0.02f * s - up * 0.005f * s, end, 2), new[] { 0.007f * s, 0.005f * s, 0.003f * s }, bark * 0.85f, 3);
            }

            var twig = Color.Lerp(L(FernGreen), L(Rhynia), 0.5f);
            int branches = rng.Next(9, 13);
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            for (int k = 0; k < branches; k++)
            {
                float a = rot + k * 2.39996f;
                float e = Mathf.Lerp(1.25f, 0.45f, (k + Range(rng, 0f, 0.8f)) / branches); // the inner ones steeper
                var out_ = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = out_ * Mathf.Cos(e) + up * Mathf.Sin(e);
                float L_ = Range(rng, 0.15f, 0.21f) * s;
                var p1 = top + dir * L_ * 0.45f;
                var p2 = p1 + out_ * L_ * 0.35f + up * L_ * 0.12f;
                var p3 = p2 + out_ * L_ * 0.28f - up * L_ * 0.12f;
                var line = new List<Vector3> { top, p1, p2, p3 };
                var col = Shade(rng, twig * 0.85f);
                Tube(b, line, new[] { 0.006f * s, 0.0045f * s, 0.003f * s, 0.0015f * s }, col, 4);
                // fans of fine twigs along the branch, splitting again at their ends
                for (int f = 0; f < 5; f++)
                {
                    float u = 0.25f + f * 0.18f;
                    var q = u < 0.5f ? Vector3.Lerp(top, p1, u / 0.5f) : u < 0.78f ? Vector3.Lerp(p1, p2, (u - 0.5f) / 0.28f) : Vector3.Lerp(p2, p3, (u - 0.78f) / 0.22f);
                    TwigFan(b, rng, q, (out_ + up * 0.5f).normalized, 0.045f * s * (1.1f - 0.3f * u), rng.Next(5, 7), col * 1.12f, rng.NextDouble() < 0.6);
                }
                TwigFan(b, rng, p3, (p3 - p2).normalized, 0.04f * s, 6, col * 1.15f, true);
            }
            // a shed branch or two hanging dead below the crown
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = top - up * 0.03f * s;
                Tube(b, Curve(from, from + d * 0.04f * s, from + d * 0.06f * s - up * 0.09f * s, 2),
                     new[] { 0.005f * s, 0.004f * s, 0.002f * s }, Shade(rng, DeadBranch), 3);
            }
        }

        // A fan of fine twigs from one point, each forking once at its end; fertile fans end in
        // pairs of hanging spore sacs
        static void TwigFan(Builder b, System.Random rng, Vector3 at, Vector3 dir, float length, int twigs, Color c, bool fertile)
        {
            var side = Vector3.Cross(Vector3.up, dir);
            if (side.sqrMagnitude < 1e-6f) side = Vector3.right;
            side.Normalize();
            for (int i = 0; i < twigs; i++)
            {
                float a = Mathf.Lerp(-0.8f, 0.8f, (i + 0.5f) / twigs) + Range(rng, -0.15f, 0.15f);
                var d = (dir * Mathf.Cos(a) + side * Mathf.Sin(a) + Vector3.up * Range(rng, -0.1f, 0.3f)).normalized;
                var mid = at + d * length * 0.6f;
                Sliver(b, at, mid, 0.16f * length, c);
                for (int k = -1; k <= 1; k += 2)
                {
                    var d2 = (d + side * k * 0.45f - Vector3.up * 0.25f).normalized;
                    var tip = mid + d2 * length * 0.45f;
                    Sliver(b, mid, tip, 0.13f * length, c * 1.05f);
                    if (fertile && k == 1 && rng.NextDouble() < 0.7)
                        SporeSac(b, tip - Vector3.up * 0.12f * length, 0.11f * length, 0.24f * length, Shade(rng, Sporangium, 0.08f), Vector3.down);
                }
            }
        }

        // ---- Lycopsids ----

        static readonly Color CushionLight = new(1.18f, 1.14f, 1.02f);

        static void AddLepidodendron(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.72f, 0.95f);
            var bark = Shade(rng, LycopsidBark);
            var up = Vector3.up;
            var top = root + new Vector3(Range(rng, -0.02f, 0.02f) * h, h, Range(rng, -0.02f, 0.02f) * h);
            bool young = rng.NextDouble() < 0.2; // not yet branched: a pole with a tuft of leaves
            if (young) top = Vector3.Lerp(root, top, 0.7f);
            // leaf cushions: rings offset by half a step, alternately light and dark, in a lattice
            int rings = 16;
            var pts = new List<Vector3>(); var radii = new List<float>();
            for (int i = 0; i <= rings; i++)
            {
                float t = i / (float)rings;
                pts.Add(Vector3.Lerp(root - up * 0.01f * s, top, t));
                radii.Add(Mathf.Lerp(0.034f, 0.02f, t) * s * (1f + 0.7f * Mathf.Pow(1f - t, 8f)));
            }
            Tube(b, pts, radii, bark, 8, ring => ring % 2 == 0 ? 1.15f : 0.72f, null, halfTwist: true);
            // stigmarian rooting arms, spreading flat and forking
            for (int i = 0, n = rng.Next(4, 6); i < n; i++)
            {
                float a = (i + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / n;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var p0 = root + d * 0.02f * s + up * 0.012f * s;
                var p1 = root + d * 0.06f * s + up * 0.004f * s;
                Tube(b, new List<Vector3> { p0, p1 }, new[] { 0.012f * s, 0.008f * s }, bark * 0.9f, 4);
                for (int k = -1; k <= 1; k += 2)
                {
                    var d2 = (d + new Vector3(-d.z, 0f, d.x) * k * 0.5f).normalized;
                    Tube(b, new List<Vector3> { p1, p1 + d2 * 0.04f * s - up * 0.006f * s }, new[] { 0.007f * s, 0.003f * s }, bark * 0.9f, 3);
                }
            }
            var leaf = L(LycopsidLeaf);
            if (young) { LeafyShoot(b, rng, top - up * 0.03f * s, up, 0.09f * s, leaf, 1.6f); return; }
            LycopsidForks(b, rng, top, up, 0.12f * s, 0.02f * s, 4, Range(rng, 0f, Mathf.PI * 2f), bark, leaf, s);
        }

        // Forks in two again and again, each pair at right angles to the last, the last ends leafy
        // shoots, many tipped with a spore cone
        static void LycopsidForks(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, float radius, int depth, float yaw, Color bark, Color leaf, float s)
        {
            var axis = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
            for (int k = -1; k <= 1; k += 2)
            {
                float angle = Range(rng, 26f, 38f) * Mathf.Deg2Rad;
                var d = (dir * Mathf.Cos(angle) + axis * (k * Mathf.Sin(angle))).normalized;
                if (depth <= 2) d = (d + Vector3.down * 0.15f * (3 - depth)).normalized; // the outer shoots arch over
                var to = from + d * length * Range(rng, 0.85f, 1.1f);
                Tube(b, new List<Vector3> { from, to }, new[] { radius, radius * 0.75f }, bark, depth >= 3 ? 6 : 4);
                if (depth > 1) LycopsidForks(b, rng, to, d, length * 0.78f, radius * 0.72f, depth - 1, yaw + Mathf.PI * 0.5f, bark, leaf, s);
                else
                {
                    LeafyShoot(b, rng, from + (to - from) * 0.4f, d, 0.075f * s, Shade(rng, leaf), 1.1f);
                    if (rng.NextDouble() < (showCones ? 0.6 : 0.3))
                        Strobilus(b, rng, to + d * 0.05f * s, (d + Vector3.down * 0.9f).normalized, 0.06f * s, 0.012f * s, Shade(rng, Sporangium, 0.08f));
                }
            }
        }

        // A shoot clad in long, narrow leaves standing out all round it (a bottle brush)
        static void LeafyShoot(Builder b, System.Random rng, Vector3 from, Vector3 dir, float length, Color c, float spread)
        {
            var (u, v) = Across(dir);
            int n = rng.Next(16, 21);
            for (int i = 0; i < n; i++)
            {
                float t = (i + 0.5f) / n;
                float a = i * 2.39996f;
                var at = from + dir * length * t;
                var o = (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * spread + dir * 0.9f;
                var col = c * Mathf.Lerp(0.85f, 1.15f, t) * Range(rng, 0.92f, 1.08f);
                Sliver(b, at, at + o.normalized * length * Range(rng, 0.85f, 1.15f), 0.15f * length, col);
            }
        }

        // ---- Sigillaria ----

        static void AddSigillaria(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.52f, 0.7f);
            var bark = Shade(rng, LycopsidBark * 1.08f);
            var up = Vector3.up;
            var top = root + up * h;
            var pts = new List<Vector3>(); var radii = new List<float>();
            for (int i = 0; i <= 10; i++)
            {
                float t = i / 10f;
                pts.Add(Vector3.Lerp(root - up * 0.01f * s, top, t));
                radii.Add(Mathf.Lerp(0.04f, 0.03f, t) * s * (1f + 0.6f * Mathf.Pow(1f - t, 8f)));
            }
            // vertical ribs, a row of leaf scars along each ridge
            Tube(b, pts, radii, bark, 14, ring => ring % 2 == 0 ? 1f : 0.86f, side => side % 2 == 0 ? 1.07f : 0.9f,
                 paint: (ring, side) => side % 2 == 1 ? 0.7f : (ring % 2 == 0 ? 0.62f : 1.12f));
            AddRootFlare(b, rng, root, 0.04f * s, 5, bark * 0.9f);
            var leaf = L(LycopsidLeaf);
            if (rng.NextDouble() < 0.4)
            {
                float yaw = Range(rng, 0f, Mathf.PI * 2f);
                var axis = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
                for (int k = -1; k <= 1; k += 2)
                {
                    var tip = top + up * 0.12f * s + axis * (k * 0.07f * s);
                    Tube(b, Curve(top, top + up * 0.05f * s + axis * k * 0.02f * s, tip, 2), new[] { 0.028f * s, 0.026f * s, 0.024f * s }, bark, 8);
                    SigillariaCrown(b, rng, tip, 0.85f * s, leaf);
                }
            }
            else SigillariaCrown(b, rng, top, s, leaf);
        }

        // A brush of long grassy leaves, a ring of stalked spore cones just below it
        static void SigillariaCrown(Builder b, System.Random rng, Vector3 top, float s, Color leaf)
        {
            int n = rng.Next(34, 44);
            for (int i = 0; i < n; i++)
            {
                float a = i * 2.39996f, e = Mathf.Lerp(1.35f, 0.15f, (i + 0.5f) / n);
                var d = new Vector3(Mathf.Cos(a) * Mathf.Cos(e), Mathf.Sin(e), Mathf.Sin(a) * Mathf.Cos(e));
                float len = Range(rng, 0.13f, 0.18f) * s;
                var mid = top + d * len * 0.55f;
                var tip = mid + (d - Vector3.up * 0.5f).normalized * len * 0.5f; // drooping at the end
                var col = Shade(rng, Color.Lerp(leaf, leaf * 1.25f, e / 1.35f));
                Sliver(b, top, mid, 0.016f * s, col);
                Sliver(b, mid, tip, 0.012f * s, col * 1.06f);
            }
            for (int i = 0, m = rng.Next(8, 12); i < m; i++)
            {
                float a = (i + Range(rng, -0.2f, 0.2f)) * Mathf.PI * 2f / m;
                var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var at = top - Vector3.up * 0.035f * s + o * 0.028f * s;
                var stalkEnd = at + (o - Vector3.up * 0.3f).normalized * 0.018f * s;
                Stick(b, at, stalkEnd, 0.0015f * s, LycopsidBark);
                Strobilus(b, rng, stalkEnd, (o - Vector3.up * 0.8f).normalized, 0.042f * s, 0.01f * s, Shade(rng, Sporangium, 0.08f));
            }
        }

        // ---- Calamites ----

        static void AddCalamites(Builder b, System.Random rng, Vector3 root, float s)
        {
            float h = s * Range(rng, 0.5f, 0.72f);
            int nodes = rng.Next(7, 10);
            var stem = Shade(rng, CalamitesStem);
            var up = Vector3.up;
            var pts = new List<Vector3>(); var radii = new List<float>();
            for (int i = 0; i <= nodes * 2; i++) // a ring at each joint and one between
            {
                float t = i / (float)(nodes * 2);
                pts.Add(root + up * h * t - (i == 0 ? up * 0.01f * s : Vector3.zero));
                radii.Add(Mathf.Lerp(0.022f, 0.008f, t) * s * (i % 2 == 0 ? 1.12f : 1f) * (1f + 0.5f * Mathf.Pow(1f - t, 6f)));
            }
            // ribbed internodes, pale joints
            Tube(b, pts, radii, stem, 10, ring => ring % 2 == 0 ? 1.25f : 0.92f, side => side % 2 == 0 ? 1.06f : 0.92f);
            var leaf = L(Horsetail);
            for (int i = 3; i <= nodes; i++)
            {
                float t = i / (float)nodes;
                var at = root + up * h * t;
                int whorl = rng.Next(5, 7);
                float rot = Range(rng, 0f, Mathf.PI * 2f), len = Mathf.Lerp(0.13f, 0.05f, t) * s;
                for (int k = 0; k < whorl; k++)
                {
                    float a = rot + k * Mathf.PI * 2f / whorl;
                    var o = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var p1 = at + o * len * 0.45f + up * len * 0.25f;
                    var p2 = p1 + (o * 0.5f + up).normalized * len * 0.6f; // turning upward
                    Tube(b, new List<Vector3> { at, p1, p2 }, new[] { 0.005f * s, 0.0035f * s, 0.002f * s }, stem * 1.05f, 3);
                    for (int w = 1; w <= 2; w++)
                        LeafWhorl(b, rng, Vector3.Lerp(at, p1, 0.5f * w) + (w == 2 ? (p2 - p1) * 0.5f : Vector3.zero), w == 1 ? o : (p2 - p1).normalized,
                                  0.035f * s, rng.Next(7, 9), Shade(rng, leaf));
                    if (rng.NextDouble() < (showCones ? 0.6 : 0.35))
                        Strobilus(b, rng, p2, (p2 - p1).normalized, 0.036f * s, 0.009f * s, Shade(rng, Sporangium, 0.08f));
                    else LeafWhorl(b, rng, p2, (p2 - p1).normalized, 0.02f * s, 6, Shade(rng, leaf) * 1.08f);
                }
            }
            Strobilus(b, rng, root + up * h, up, 0.035f * s, 0.007f * s, Shade(rng, Sporangium, 0.08f));
        }

        // A ring of needle leaves round a stem pointing along `axis`, angled up and out
        static void LeafWhorl(Builder b, System.Random rng, Vector3 at, Vector3 axis, float length, int n, Color c)
        {
            var (u, v) = Across(axis);
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float a = rot + i * Mathf.PI * 2f / n;
                var d = ((u * Mathf.Cos(a) + v * Mathf.Sin(a)) + axis * 0.5f + Vector3.up * 0.3f).normalized;
                Sliver(b, at, at + d * length, 0.16f * length, c * Range(rng, 0.92f, 1.08f));
            }
        }

        // ---- Parts ----

        // A spore cone: a spindle of overlapping sporophylls (rings alternately light and dark),
        // from its foot `at` along `axis`
        static void Strobilus(Builder b, System.Random rng, Vector3 at, Vector3 axis, float length, float radius, Color c)
        {
            axis.Normalize();
            var pts = new List<Vector3>(); var radii = new List<float>();
            const int rings = 6;
            for (int i = 0; i <= rings; i++)
            {
                float t = i / (float)rings;
                pts.Add(at + axis * length * t);
                radii.Add(radius * Mathf.Max(0.15f, Mathf.Sin(Mathf.PI * Mathf.Lerp(0.12f, 1f, t)) * (i % 2 == 0 ? 1f : 1.1f)));
            }
            Tube(b, pts, radii, c, 5, ring => ring % 2 == 0 ? 0.82f : 1.1f, null, halfTwist: true, mottle: 0.1f);
        }

        // A spore sac: a small smooth spindle (8 faces) with its long axis along `axis`
        static void SporeSac(Builder b, Vector3 center, float r, float len, Color c, Vector3 axis)
        {
            var (u, v) = Across(axis);
            axis.Normalize();
            c.a = 1f;
            int top = b.AddVertex(center + axis * len * 0.5f, axis, c * 1.1f);
            int bottom = b.AddVertex(center - axis * len * 0.5f, -axis, c * 0.8f);
            var ring = new int[4];
            for (int k = 0; k < 4; k++)
            {
                float a = k * Mathf.PI * 0.5f;
                var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                var col = c * (0.9f + 0.15f * Vector3.Dot(d, Vector3.up)); col.a = 1f;
                ring[k] = b.AddVertex(center + d * r, d, col);
            }
            for (int k = 0; k < 4; k++)
            {
                b.AddSharedTri(top, ring[k], ring[(k + 1) % 4], center);
                b.AddSharedTri(bottom, ring[(k + 1) % 4], ring[k], center);
            }
        }

        // A round or egg-shaped spore sac (the first land plants' capsules), `squash` times taller than wide
        static void SporeBall(Builder b, System.Random rng, Vector3 center, float r, float squash) =>
            Bead(b, center, new Vector3(r, r * squash, r), Shade(rng, Sporangium, 0.08f), Vector3.up);

        // A thin leaf or twig from `from` to `to`: a narrow diamond, both faces drawn, turned to
        // show its breadth to the sky
        static void Sliver(Builder b, Vector3 from, Vector3 to, float width, Color c)
        {
            var d = to - from;
            var side = Vector3.Cross(d, Vector3.up);
            if (side.sqrMagnitude < 1e-10f) side = Vector3.Cross(d, Vector3.right);
            side = side.normalized * width * 0.5f;
            var mid = Vector3.Lerp(from, to, 0.35f);
            var n = Vector3.Cross(d, side).normalized;
            if (n.y < 0f) n = -n;
            c.a = 1f;
            b.AddTri(from, mid + side, to, c, mid - n);
            b.AddTri(from, to, mid - side, c * 0.94f, mid - n);
            var back = c * 0.8f; back.a = 1f;
            b.AddTri(from, mid + side, to, back, mid + n);
            b.AddTri(from, to, mid - side, back, mid + n);
        }

        // A thin three-sided stalk
        static void Stick(Builder b, Vector3 from, Vector3 to, float r, Color c) =>
            Tube(b, new List<Vector3> { from, to }, new[] { r, r * 0.8f }, c, 3);

        // Buttress roots flaring out from a trunk's foot
        static void AddRootFlare(Builder b, System.Random rng, Vector3 root, float r, int n, Color c)
        {
            float rot = Range(rng, 0f, Mathf.PI * 2f);
            for (int i = 0; i < n; i++)
            {
                float a = rot + (i + Range(rng, -0.25f, 0.25f)) * Mathf.PI * 2f / n;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var from = root + Vector3.up * r * 1.4f;
                Tube(b, Curve(from, root + d * r * 0.9f + Vector3.up * r * 0.4f, root + d * r * Range(rng, 1.8f, 2.4f) - Vector3.up * r * 0.2f, 2),
                     new[] { r * 0.45f, r * 0.35f, r * 0.12f }, c, 4);
            }
        }

        // Points along a quadratic curve from p0 through (toward) p1 to p2, `segments` steps
        static List<Vector3> Curve(Vector3 p0, Vector3 p1, Vector3 p2, int segments)
        {
            var pts = new List<Vector3>(segments + 1);
            for (int i = 0; i <= segments; i++) pts.Add(Bezier2(p0, p1, p2, i / (float)segments));
            return pts;
        }

        static Vector3 Bezier2(Vector3 p0, Vector3 p1, Vector3 p2, float t) =>
            (1f - t) * (1f - t) * p0 + 2f * (1f - t) * t * p1 + t * t * p2;

        // A smooth tube through `pts` (rings sharing their corners), radius per point, `sides` round.
        // ringShade / sideScale / paint vary its colour by ring and its radius by side (ribs, nodes,
        // leaf cushions); halfTwist turns every other ring half a side, so the faces form a lattice
        // of diamonds instead of stacked squares. Bark is mottled corner by corner.
        static void Tube(Builder b, IReadOnlyList<Vector3> pts, IReadOnlyList<float> radii, Color c, int sides,
                         System.Func<int, float> ringShade = null, System.Func<int, float> sideScale = null,
                         System.Func<int, int, float> paint = null, bool halfTwist = false, float mottle = 0.25f)
        {
            int n = pts.Count;
            if (n < 2) return;
            var idx = new int[n * sides];
            var t0 = (pts[1] - pts[0]).normalized;
            var u = Vector3.Cross(t0, Mathf.Abs(t0.y) < 0.99f ? Vector3.up : Vector3.right).normalized;
            for (int i = 0; i < n; i++)
            {
                var t = (i == 0 ? pts[1] - pts[0] : i == n - 1 ? pts[n - 1] - pts[n - 2] : pts[i + 1] - pts[i - 1]).normalized;
                u = (u - t * Vector3.Dot(u, t)).normalized; // carried along the curve without twisting
                var v = Vector3.Cross(t, u);
                float shade = ringShade?.Invoke(i) ?? 1f;
                for (int k = 0; k < sides; k++)
                {
                    float a = (k + (halfTwist && i % 2 == 1 ? 0.5f : 0f)) * Mathf.PI * 2f / sides;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    float r = radii[i] * (sideScale?.Invoke(k) ?? 1f);
                    var p = pts[i] + d * r;
                    var col = c * shade * (paint?.Invoke(i, k) ?? 1f) * (1f - mottle * 0.5f + mottle * Hash01(p * 7f));
                    col.a = 1f;
                    idx[i * sides + k] = b.AddVertex(p, d, col);
                }
            }
            for (int i = 0; i < n - 1; i++)
            {
                var inside = (pts[i] + pts[i + 1]) * 0.5f;
                for (int k = 0; k < sides; k++)
                {
                    int k1 = (k + 1) % sides;
                    b.AddSharedTri(idx[i * sides + k], idx[i * sides + k1], idx[(i + 1) * sides + k1], inside);
                    b.AddSharedTri(idx[i * sides + k], idx[(i + 1) * sides + k1], idx[(i + 1) * sides + k], inside);
                }
            }
        }
    }
}
