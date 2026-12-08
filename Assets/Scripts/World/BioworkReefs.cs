using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // Detailed models of the reef bioworks (BioworkMeshes.CreateBiowork), each a whole patch of reef
    // on its own bed, built from smooth surfaces (ReefGrid) rather than the map's faceted props:
    //   TubeReef      the Ediacaran Nama reefs: thickets of Cloudina, tubes of funnels stacked one in
    //                 another, and goblet-shaped Namacalathus, on clotted microbial mounds and mats
    //   SpongeReef    archaeocyath–calcimicrobe mounds: double-walled porous cups, bushy Epiphyton,
    //                 globular radiocyaths, with vase, glass and encrusting sponges
    //   CoralReef     before the Triassic tabulate heads (honeycomb Favosites, chain Halysites,
    //                 organ-pipe Syringopora), rugose horn corals and colonies, stromatoporoid domes,
    //                 lacy bryozoans, crinoids and brachiopods; after, a scleractinian reef: staghorn
    //                 and table Acropora, brain corals, Porites boulders, pillar coral, sea fans,
    //                 leather and finger soft corals, giant clams, barrel and tube sponges, coralline
    //                 rock, sand channels and rubble
    //   CrinoidGarden stalked sea lilies with jointed stems, cirri and pinnulate arms spread into
    //                 filtering fans across the current, lacy and screw-shaped bryozoans, brachiopods
    //                 and broken stems on a bed of skeletal debris
    public static partial class MapFeatureMeshes
    {
        static void FineTubeReef(Builder b, System.Random rng, float size) => ReefNama(b, rng, size);
        static void FineSpongeReef(Builder b, System.Random rng, float size) => ReefArchaeocyath(b, rng, size);
        static void FineCoralReef(Builder b, System.Random rng, float size, GeologicalAge age)
        {
            if (age >= GeologicalAge.Triassic) ReefScleractinian(b, rng, size);
            else ReefPaleozoic(b, rng, size);
        }
        static void FineCrinoidGarden(Builder b, System.Random rng, float size) => ReefCrinoids(b, rng, size);

        // ---------- Colours ----------

        static readonly Color ReefSand        = new(0.70f, 0.66f, 0.56f);
        static readonly Color ReefRock        = new(0.50f, 0.47f, 0.41f);
        static readonly Color ReefCoralline   = new(0.60f, 0.48f, 0.50f); // crustose coralline algae
        static readonly Color ReefTurf        = new(0.44f, 0.42f, 0.36f); // dead, crusted skeleton
        static readonly Color ReefStaghorn    = new(0.78f, 0.62f, 0.40f);
        static readonly Color ReefStagTip     = new(0.88f, 0.84f, 0.74f); // pale growing tips
        static readonly Color ReefTablePlate  = new(0.46f, 0.44f, 0.28f);
        static readonly Color ReefBrainRidge  = new(0.68f, 0.60f, 0.38f);
        static readonly Color ReefBrainGroove = new(0.34f, 0.40f, 0.26f);
        static readonly Color ReefPorites     = new(0.78f, 0.66f, 0.38f);
        static readonly Color ReefPillar      = new(0.72f, 0.64f, 0.48f);
        static readonly Color ReefFanPurple   = new(0.62f, 0.36f, 0.60f);
        static readonly Color ReefFanOrange   = new(0.78f, 0.42f, 0.22f);
        static readonly Color ReefLeather     = new(0.70f, 0.66f, 0.50f);
        static readonly Color ReefFinger      = new(0.52f, 0.50f, 0.38f);
        static readonly Color ReefClamShell   = new(0.82f, 0.78f, 0.68f);
        static readonly Color ReefClamMantle  = new(0.18f, 0.46f, 0.58f);
        static readonly Color ReefBarrel      = new(0.54f, 0.32f, 0.24f);
        static readonly Color ReefTubePurple  = new(0.50f, 0.32f, 0.52f);
        static readonly Color ReefTubeYellow  = new(0.84f, 0.68f, 0.28f);
        static readonly Color ReefRubble      = new(0.66f, 0.64f, 0.58f);
        // Paleozoic (their living colours are unknown: the muted browns, olives and tans of living reef builders)
        static readonly Color ReefLimeMud     = new(0.50f, 0.47f, 0.40f);
        static readonly Color ReefFavosites   = new(0.80f, 0.68f, 0.48f);
        static readonly Color ReefHalysites   = new(0.86f, 0.78f, 0.60f);
        static readonly Color ReefSyringopora = new(0.94f, 0.82f, 0.62f);
        static readonly Color ReefRugose      = new(0.84f, 0.64f, 0.44f);
        static readonly Color ReefStromato    = new(0.56f, 0.50f, 0.40f);
        static readonly Color ReefBryozoan    = new(0.98f, 0.84f, 0.60f);
        static readonly Color ReefBrachiopod  = new(0.74f, 0.66f, 0.52f);
        // Ediacaran and Cambrian
        static readonly Color ReefMat         = new(0.42f, 0.42f, 0.30f); // microbial mat
        static readonly Color ReefClot        = new(0.36f, 0.34f, 0.28f); // thrombolite clots
        static readonly Color ReefCloudina    = new(1.08f, 1.02f, 0.90f);
        static readonly Color ReefArchaeo     = new(1.0f, 0.92f, 0.74f);
        static readonly Color ReefEpiphyton   = new(0.26f, 0.28f, 0.22f);
        static readonly Color ReefGlassSponge = new(0.80f, 0.80f, 0.74f);
        static readonly Color[] ReefCrinoidColors =
        {
            new(0.94f, 0.82f, 0.60f), new(0.84f, 0.46f, 0.34f), new(0.96f, 0.72f, 0.36f), new(0.62f, 0.42f, 0.46f), new(0.80f, 0.60f, 0.42f),
        };

        // ---------- Surfaces ----------

        // A smooth surface through a grid of points (rows i, columns j; `wrap`: the last column meets the
        // first), normals from the grid and facing away from `inside` (judged on the first rows), so
        // a sweep that folds over a rim into a cup keeps facing out of its solid all the way
        // cutBelow: triangles lying wholly below this height are left out (a bed's edge sunk under the
        // tile's own seabed), their corners with them
        static void ReefGrid(Builder b, Vector3[,] P, Color[,] C, bool wrap, Vector3 inside, float cutBelow = float.NegativeInfinity)
        {
            int R = P.GetLength(0), N = P.GetLength(1);
            var nrm = new Vector3[R, N];
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    int jp = wrap ? (j + 1) % N : Mathf.Min(j + 1, N - 1), jm = wrap ? (j + N - 1) % N : Mathf.Max(j - 1, 0);
                    nrm[i, j] = Vector3.Cross(P[Mathf.Min(i + 1, R - 1), j] - P[Mathf.Max(i - 1, 0), j], P[i, jp] - P[i, jm]);
                }
            for (int i = 0; i < R; i++) // a pole or a tip (a row that is one point): the next row's mean
                for (int j = 0; j < N; j++)
                {
                    if (nrm[i, j].sqrMagnitude > 1e-20f) continue;
                    int k = i + 1 < R ? i + 1 : i - 1;
                    var sum = Vector3.zero;
                    if (k >= 0) for (int l = 0; l < N; l++) sum += nrm[k, l].normalized;
                    nrm[i, j] = sum.sqrMagnitude > 1e-12f ? sum : Vector3.up;
                }
            float vote = 0f;
            for (int i = 0; i < Mathf.Max(1, R / 4); i++)
                for (int j = 0; j < N; j++)
                {
                    nrm[i, j].Normalize();
                    vote += Vector3.Dot(nrm[i, j], P[i, j] - inside);
                }
            float sign = vote >= 0f ? 1f : -1f;
            var idx = new int[R, N];
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    nrm[i, j] = nrm[i, j].normalized * sign;
                    idx[i, j] = -1; // added when a triangle first uses it
                }
            int J = wrap ? N : N - 1;
            for (int i = 0; i < R - 1; i++)
                for (int j = 0; j < J; j++)
                {
                    int j2 = (j + 1) % N;
                    ReefTri(b, P, C, nrm, idx, i, j, i, j2, i + 1, j2, cutBelow);
                    ReefTri(b, P, C, nrm, idx, i, j, i + 1, j2, i + 1, j, cutBelow);
                }
        }

        static void ReefTri(Builder b, Vector3[,] P, Color[,] C, Vector3[,] n, int[,] idx, int i0, int j0, int i1, int j1, int i2, int j2, float cutBelow)
        {
            var a = P[i0, j0]; var c = P[i1, j1]; var d = P[i2, j2];
            if (a.y < cutBelow && c.y < cutBelow && d.y < cutBelow) return;
            if (Vector3.Cross(c - a, d - a).sqrMagnitude < 1e-16f) return; // collapsed at a pole
            var mid = (a + c + d) / 3f - (n[i0, j0] + n[i1, j1] + n[i2, j2]) * 1e-4f;
            int V(int i, int j) => idx[i, j] >= 0 ? idx[i, j] : idx[i, j] = b.AddVertex(P[i, j], n[i, j], C[i, j]);
            b.AddSharedTri(V(i0, j0), V(i1, j1), V(i2, j2), mid);
        }

        // A tube along `path`, radius[i] round it (0: closed there), `sides` round, rmul(i, j) roughening it
        static void ReefTube(Builder b, IList<Vector3> path, IList<float> radius, int sides, System.Func<int, int, Color> col,
                             System.Func<int, int, float> rmul = null)
        {
            int R = path.Count;
            var P = new Vector3[R, sides];
            var C = new Color[R, sides];
            var t0 = (path[1] - path[0]).normalized;
            var u = Vector3.Cross(t0, Mathf.Abs(t0.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            for (int i = 0; i < R; i++)
            {
                var t = (path[Mathf.Min(i + 1, R - 1)] - path[Mathf.Max(i - 1, 0)]).normalized;
                u = (u - Vector3.Dot(u, t) * t).normalized; // carried along without twisting
                var v = Vector3.Cross(t, u);
                for (int j = 0; j < sides; j++)
                {
                    float a = j * Mathf.PI * 2f / sides;
                    float r = radius[i] * (rmul != null ? rmul(i, j) : 1f);
                    P[i, j] = path[i] + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * r;
                    C[i, j] = col(i, j);
                }
            }
            ReefGrid(b, P, C, true, path[0]);
        }

        // A surface of revolution about `axis` through profile points (radius, height): up the outside,
        // over a lip and down the inside for a cup
        static void ReefRevolve(Builder b, Vector3 foot, Vector3 axis, IList<Vector2> profile, int segs,
                                System.Func<int, int, Color> col, System.Func<int, int, float> rmul = null, float phase = 0f)
        {
            axis = axis.normalized;
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) < 0.95f ? Vector3.up : Vector3.right).normalized;
            var v = Vector3.Cross(axis, u);
            int R = profile.Count;
            var P = new Vector3[R, segs];
            var C = new Color[R, segs];
            for (int i = 0; i < R; i++)
                for (int j = 0; j < segs; j++)
                {
                    float a = phase + j * Mathf.PI * 2f / segs;
                    float r = profile[i].x * (rmul != null ? rmul(i, j) : 1f);
                    P[i, j] = foot + axis * profile[i].y + (u * Mathf.Cos(a) + v * Mathf.Sin(a)) * r;
                    C[i, j] = col(i, j);
                }
            ReefGrid(b, P, C, true, foot + axis * profile[0].y - axis * 0.001f);
        }

        // A closed or capped body: from the top pole down to polar angle maxTheta, shape(dir) placing
        // each point (dir: the unit direction from the centre), coloured col(dir, point)
        static void ReefDome(Builder b, Vector3 inside, int rings, int segs, float maxTheta,
                             System.Func<Vector3, Vector3> shape, System.Func<Vector3, Vector3, Color> col)
        {
            var P = new Vector3[rings + 1, segs];
            var C = new Color[rings + 1, segs];
            for (int i = 0; i <= rings; i++)
            {
                float th = maxTheta * i / rings;
                for (int j = 0; j < segs; j++)
                {
                    float ph = j * Mathf.PI * 2f / segs;
                    var dir = new Vector3(Mathf.Sin(th) * Mathf.Cos(ph), Mathf.Cos(th), Mathf.Sin(th) * Mathf.Sin(ph));
                    P[i, j] = shape(dir);
                    C[i, j] = col(dir, P[i, j]);
                }
            }
            ReefGrid(b, P, C, true, inside);
        }

        // A thin sheet (a sea fan, a bryozoan frond) drawn on both sides, `front` its front's direction
        static void ReefSheet(Builder b, Vector3[,] P, Color[,] C, Vector3 front, float thick)
        {
            int R = P.GetLength(0), N = P.GetLength(1);
            var F = new Vector3[R, N]; var K = new Vector3[R, N]; var D = new Color[R, N];
            var mean = Vector3.zero;
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    F[i, j] = P[i, j] + front * thick * 0.5f;
                    K[i, j] = P[i, j] - front * thick * 0.5f;
                    D[i, j] = C[i, j] * 0.85f;
                    mean += P[i, j];
                }
            mean /= R * N;
            ReefGrid(b, F, C, false, mean - front * 100f);
            ReefGrid(b, K, D, false, mean + front * 100f);
        }

        // A bed: a disc of radius `radius` at height h(x, z), sinking under the seabed at its rim. A
        // square grid mapped onto the disc, so there is no pinched centre
        // The ground a work makes, as heights h(x, z) over a square of half-width `radius`: where h
        // falls below the tile's seabed (y 0) the surface is left out, so it shows only as the
        // work's own patch, its edge sinking into the tile's ground (h is to go below 0 outside it)
        static void ReefBed(Builder b, float radius, int n, System.Func<float, float, float> h, System.Func<float, float, float, Color> col)
        {
            var P = new Vector3[n + 1, n + 1];
            var C = new Color[n + 1, n + 1];
            for (int i = 0; i <= n; i++)
                for (int j = 0; j <= n; j++)
                {
                    float x = (-1f + 2f * i / n) * radius, z = (-1f + 2f * j / n) * radius;
                    float y = h(x, z);
                    P[i, j] = new Vector3(x, y, z);
                    C[i, j] = col(x, z, y);
                }
            ReefGrid(b, P, C, false, new Vector3(0f, -10f, 0f), -0.014f * radius);
        }

        // ---------- Patterns ----------

        // Smooth noise in 3D, about 0.25–0.75
        static float ReefNoise(Vector3 p) =>
            (Mathf.PerlinNoise(p.x + 31.7f, p.y + 11.3f) + Mathf.PerlinNoise(p.y + 5.1f, p.z + 71.9f) + Mathf.PerlinNoise(p.z + 47.3f, p.x + 23.9f)) / 3f;

        // 0 below e0, 1 above e1, smooth between (GLSL smoothstep; Mathf.SmoothStep interpolates instead)
        static float ReefStep(float e0, float e1, float x)
        {
            float t = Mathf.Clamp01((x - e0) / (e1 - e0));
            return t * t * (3f - 2f * t);
        }

        static Color ReefMottle(Color c, Vector3 p, float amount) => c * (1f - amount + 2f * amount * Hash01(p * 7.31f));

        // Irregular polygonal cells (jittered Voronoi): 0 on the walls between cells, larger inside
        static float ReefCellWall(Vector2 q, float seed)
        {
            int ix = Mathf.FloorToInt(q.x), iy = Mathf.FloorToInt(q.y);
            float f1 = 9f, f2 = 9f;
            for (int dx = -1; dx <= 1; dx++)
                for (int dy = -1; dy <= 1; dy++)
                {
                    int cx = ix + dx, cy = iy + dy;
                    var pt = new Vector2(cx + 0.15f + 0.7f * Hash01(new Vector3(cx, cy, seed)), cy + 0.15f + 0.7f * Hash01(new Vector3(cy, seed, cx)));
                    float d = (q - pt).magnitude;
                    if (d < f1) { f2 = f1; f1 = d; } else if (d < f2) f2 = d;
                }
            return f2 - f1;
        }

        static Vector3 ReefRandomDir(System.Random rng) =>
            new Vector3(Range(rng, -1f, 1f), Range(rng, -1f, 1f), Range(rng, -1f, 1f)).normalized;

        static Vector3 ReefOffset(System.Random rng) => new(Range(rng, -50f, 50f), Range(rng, -50f, 50f), Range(rng, -50f, 50f));

        // Places up to `count` things inside `radius`, at least `gap` from each other and from `taken` (added to it)
        static List<Vector2> ReefSpots(System.Random rng, int count, float radius, float gap, List<Vector2> taken)
        {
            var spots = Scatter(rng, count, radius, gap, taken);
            taken.AddRange(spots);
            return spots;
        }

        // ---------- Scleractinian reef (Triassic on) ----------

        static void ReefScleractinian(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.58f * s; // a knoll in the tile, the tile's own seabed round it
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            // the reef framework: a lobed knoll of coral rock, cut by sand grooves at its edge
            float Body(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                float body = 1f - ReefStep(0.55f, 0.97f, r + 0.25f * (ReefNoise(new Vector3(x, 0f, z) * 2.4f / s + o) - 0.5f) * 2f);
                float groove = Mathf.Abs(Mathf.Sin(Mathf.Atan2(z, x) * 6f + 3f * ReefNoise(new Vector3(x, 0f, z) * 1.5f / s + o)));
                return body * Mathf.Lerp(Mathf.Lerp(1f, 0.2f, ReefStep(0.45f, 0.8f, r)), 1f, ReefStep(0.15f, 0.6f, groove)); // grooves only toward the edge
            }
            // the apron of coral sand and rubble the reef sheds round itself, sinking into the tile's seabed
            float Halo(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                return 1f - ReefStep(0.85f, 1.15f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 3.1f / s - o) - 0.5f) * 2f);
            }
            float H(float x, float z)
            {
                float body = Body(x, z);
                return 0.07f * s * body + 0.014f * s * (ReefNoise(new Vector3(x, 0f, z) * 9f / s + o) - 0.5f) * body + 0.018f * s * Halo(x, z) - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                float t = ReefStep(0.15f, 0.45f, Body(x, z));
                float patch = ReefNoise(p * 6f / s + o * 1.3f);
                var rock = Color.Lerp(ReefRock * 0.85f, ReefRock, ReefStep(0.35f, 0.6f, patch)); // bare dead coral rock
                rock = Color.Lerp(rock, ReefCoralline, ReefStep(0.58f, 0.72f, ReefNoise(p * 11f / s - o)));
                float crust = ReefNoise(p * 8f / s + o * 0.7f); // encrusting corals between the colonies
                rock = Color.Lerp(rock, crust > 0.5f ? ReefBrainRidge * 0.85f : ReefTablePlate, ReefStep(0.6f, 0.7f, Mathf.Abs(crust - 0.5f) + 0.5f));
                return ReefMottle(Color.Lerp(ReefSand, rock, t), p, t > 0.5f ? 0.14f : 0.06f);
            }
            ReefBed(b, 1.45f * R, 64, H, BedColor);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);

            // colonies crowded over the knoll, each kind where it grows: the big massive heads and
            // tables first, then branching thickets and the rest in the gaps; soft corals, fans and
            // sponges on the flanks; mushroom corals and rubble in the sand
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, 3, 0.32f * s, 0.2f * s, taken))
                ReefPoritesBoulder(b, rng, On(p, 0.02f), Range(rng, 0.1f, 0.14f) * s);
            foreach (var p in ReefSpots(rng, 3, 0.4f * s, 0.18f * s, taken))
                ReefTableCoral(b, rng, On(p), Range(rng, 0.11f, 0.16f) * s);
            foreach (var p in ReefSpots(rng, 64, 0.56f * s, 0.062f * s, taken))
            {
                float body = Body(p.x, p.y), r = p.magnitude / R;
                var at = On(p, 0.008f);
                double roll = rng.NextDouble();
                if (body < 0.2f)
                {
                    if (roll < 0.5 && Halo(p.x, p.y) > 0.5f) ReefMushroom(b, rng, On(p, 0.002f), Range(rng, 0.018f, 0.028f) * s);
                    continue;
                }
                if (r > 0.6f && roll < 0.3)
                {
                    if (roll < 0.1) ReefSeaFan(b, rng, On(p), Range(rng, 0.09f, 0.14f) * s, current, rng.NextDouble() < 0.65 ? ReefFanPurple : ReefFanOrange);
                    else if (roll < 0.2) ReefTubeSponges(b, rng, at, s, rng.NextDouble() < 0.5 ? ReefTubePurple : ReefTubeYellow);
                    else ReefLeatherCoral(b, rng, On(p), Range(rng, 0.04f, 0.06f) * s);
                    continue;
                }
                if (roll < 0.22) ReefStaghornClump(b, rng, at, s);
                else if (roll < 0.40) ReefCorymbose(b, rng, at, Range(rng, 0.045f, 0.065f) * s);
                else if (roll < 0.55) ReefBrain(b, rng, On(p, 0.012f), Range(rng, 0.05f, 0.08f) * s);
                else if (roll < 0.68) ReefFoliaceous(b, rng, at, Range(rng, 0.05f, 0.075f) * s);
                else if (roll < 0.74) ReefFingerCoral(b, rng, at, Range(rng, 0.035f, 0.05f) * s);
                else if (roll < 0.78) ReefLeatherCoral(b, rng, On(p), Range(rng, 0.035f, 0.05f) * s);
                else if (roll < 0.82) ReefGiantClam(b, rng, On(p, 0.01f), Range(rng, 0.03f, 0.042f) * s);
                else if (roll < 0.84) ReefBarrelSponge(b, rng, On(p, 0.01f), Range(rng, 0.045f, 0.06f) * s);
                else if (roll < 0.9) ReefPillarCoral(b, rng, at, s * 0.7f);
                else ReefPoritesBoulder(b, rng, On(p, 0.01f), Range(rng, 0.05f, 0.075f) * s);
            }
            // rubble and broken branches in the sand
            for (int k = 0; k < 70; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Mathf.Sqrt(Range(rng, 0.05f, 1f)) * 1.3f * R;
                var p = new Vector2(Mathf.Cos(a) * d, Mathf.Sin(a) * d);
                if (Body(p.x, p.y) > 0.2f || Halo(p.x, p.y) < 0.45f) continue;
                var at = On(p, 0.002f);
                if (rng.NextDouble() < 0.5)
                    AddBlob(b, rng, at, Range(rng, 0.005f, 0.012f) * s, 0.5f, 0, ReefMottle(ReefRubble, at, 0.1f), true);
                else
                {
                    var dir = new Vector3(Mathf.Cos(a * 3f), Range(rng, -0.05f, 0.15f), Mathf.Sin(a * 3f)).normalized;
                    float len = Range(rng, 0.02f, 0.04f) * s, r = 0.005f * s;
                    ReefTube(b, new[] { at - dir * len * 0.5f, at, at + dir * len * 0.5f, at + dir * (len * 0.5f + r * 0.6f) },
                             new[] { r, r, r * 0.9f, 0f }, 5, (i, j) => ReefMottle(ReefRubble, at + Vector3.one * (i + j), 0.08f));
                }
            }
        }

        // A thicket of staghorn branches from one patch of rock
        static void ReefStaghornClump(Builder b, System.Random rng, Vector3 at, float s)
        {
            var body = ReefStaghorn * Range(rng, 0.85f, 1.1f);
            for (int k = rng.Next(5, 8); k > 0; k--)
            {
                float el = Range(rng, 0.5f, 1.1f), az = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Cos(az) * Mathf.Cos(el), Mathf.Sin(el), Mathf.Sin(az) * Mathf.Cos(el));
                ReefAcropora(b, rng, at + new Vector3(Range(rng, -0.015f, 0.015f), 0f, Range(rng, -0.015f, 0.015f)) * s, dir,
                             Range(rng, 0.08f, 0.12f) * s, 0.0095f * s, 1, body, ReefStagTip);
            }
        }

        // Corymbose Acropora: a low, flat-topped bush of short upright branchlets on a spreading base
        static void ReefCorymbose(Builder b, System.Random rng, Vector3 at, float R)
        {
            var body = Color.Lerp(ReefStaghorn, ReefPorites, Range(rng, 0f, 0.6f)) * Range(rng, 0.8f, 1.05f);
            var tip = Color.Lerp(body, ReefStagTip, 0.6f);
            AddBlob(b, rng, at + Vector3.up * 0.15f * R, R * 0.85f, 0.35f, 1, body * 0.7f);
            float top = R * Range(rng, 0.7f, 0.9f), r = R * 0.075f;
            for (int k = rng.Next(18, 26); k > 0; k--)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * R * 0.9f;
                var foot = at + new Vector3(Mathf.Cos(a) * d * 0.6f, 0.2f * R, Mathf.Sin(a) * d * 0.6f);
                var end = at + new Vector3(Mathf.Cos(a) * d, top * Range(rng, 0.85f, 1f) * (1f - 0.3f * d / R), Mathf.Sin(a) * d);
                var dir = (end - foot).normalized;
                var pts = new[] { foot, Vector3.Lerp(foot, end, 0.5f), end, end + dir * r * 0.6f, end + dir * r };
                ReefTube(b, pts, new[] { r * 1.2f, r, r * 0.95f, r * 0.6f, 0f }, 5, (i, j) => i >= 2 ? tip : ReefMottle(body, pts[i] * 5f + Vector3.one * j, 0.08f));
            }
        }

        // Foliaceous plates (Montipora, Turbinaria): thin leafy plates in an overlapping whorl
        static void ReefFoliaceous(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            var body = Color.Lerp(ReefTablePlate, ReefBrainRidge, Range(rng, 0f, 1f)) * Range(rng, 0.85f, 1.1f);
            float a0 = Range(rng, 0f, 6.28f);
            for (int k = 0, n = rng.Next(4, 7); k < n; k++)
            {
                float a = a0 + k * 6.28f / n + Range(rng, -0.3f, 0.3f), h = Range(rng, 0.1f, 0.8f) * R;
                var c = at + new Vector3(Mathf.Cos(a) * R * 0.45f, h, Mathf.Sin(a) * R * 0.45f);
                var rot = Quaternion.AngleAxis(Range(rng, 25f, 55f), new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a))); // tilted up and out
                float pr = R * Range(rng, 0.5f, 0.75f);
                ReefDome(b, c, 6, 28, Mathf.PI, dir =>
                {
                    var flat = new Vector3(dir.x, 0f, dir.z);
                    float lobe = 1f + 0.25f * (ReefNoise(flat * 2f + o + Vector3.one * k) - 0.5f) * 2f;
                    return c + rot * new Vector3(dir.x * pr * lobe, dir.y * pr * 0.06f, dir.z * pr * lobe);
                }, (dir, pos) => ReefMottle(dir.y >= 0f ? Color.Lerp(body, ReefStagTip, ReefStep(0.85f, 1f, new Vector2(dir.x, dir.z).magnitude) * 0.6f) : body * 0.6f, pos * 4f, 0.08f));
            }
        }

        // A mushroom coral (Fungia): a free-living oval disc lying on the sand, ridged with radial septa
        static void ReefMushroom(Builder b, System.Random rng, Vector3 at, float R)
        {
            var rot = Quaternion.Euler(Range(rng, -6f, 6f), Range(rng, 0f, 360f), 0f);
            var body = Color.Lerp(ReefBrainRidge, ReefCoralline, Range(rng, 0f, 0.5f));
            const int septa = 36;
            ReefDome(b, at, 10, septa * 2, Mathf.PI, dir =>
            {
                float ph = Mathf.Atan2(dir.z, dir.x);
                float ridge = dir.y > 0f ? 0.06f * Mathf.Abs(Mathf.Cos(ph * septa * 0.5f)) : 0f;
                return at + rot * new Vector3(dir.x * R * 1.25f, dir.y * R * 0.3f + ridge * R, dir.z * R * 0.9f);
            }, (dir, pos) =>
            {
                float ph = Mathf.Atan2(dir.z, dir.x);
                float mouth = new Vector2(dir.x, dir.z).magnitude < 0.25f ? 0.6f : 1f;
                return body * mouth * (dir.y > 0f ? Mathf.Lerp(0.8f, 1.1f, Mathf.Abs(Mathf.Cos(ph * septa * 0.5f))) : 0.7f);
            });
        }

        // Staghorn Acropora: round branches of near-even thickness forking at narrow angles, pale at the tips
        static void ReefAcropora(Builder b, System.Random rng, Vector3 at, Vector3 dir, float length, float r, int depth, Color body, Color tip)
        {
            const int steps = 6;
            var pts = new List<Vector3> { at - dir * r };
            var rad = new List<float> { r };
            var p = at; var d = dir.normalized;
            float step = length / steps;
            for (int s = 1; s <= steps; s++)
            {
                d = (d + ReefRandomDir(rng) * 0.16f + Vector3.up * 0.06f).normalized;
                p += d * step;
                pts.Add(p); rad.Add(Mathf.Lerp(r, r * 0.8f, s / (float)steps));
                if (depth < 3 && s >= 2 && s < steps - 1 && rng.NextDouble() < 0.32)
                {
                    var side = Vector3.Cross(d, ReefRandomDir(rng)).normalized;
                    float ang = Range(rng, 0.45f, 0.8f);
                    ReefAcropora(b, rng, p, d * Mathf.Cos(ang) + side * Mathf.Sin(ang), length * Range(rng, 0.45f, 0.65f), r * 0.85f, depth + 1, body, tip);
                }
            }
            pts.Add(p + d * r * 0.6f); rad.Add(r * 0.6f);
            pts.Add(p + d * r * 1.0f); rad.Add(0f);
            int n = pts.Count;
            ReefTube(b, pts, rad, 5,
                     (i, j) => ReefMottle(Color.Lerp(body, tip, Mathf.InverseLerp(n * 0.72f, n - 1, i)), pts[i] + Vector3.one * (j * 0.37f), 0.07f),
                     (i, j) => 1f + 0.22f * (Hash01(pts[i] * 3.7f + Vector3.one * (j * 0.53f)) - 0.5f)); // the bumps of its radial corallites
        }

        // Table Acropora: a thin, lobed, slightly dished plate on a short stalk, rough with upright branchlets, pale at its growing rim
        static void ReefTableCoral(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            var lean = new Vector3(Range(rng, -0.15f, 0.15f), 1f, Range(rng, -0.15f, 0.15f)).normalized;
            float stalkH = R * Range(rng, 0.4f, 0.55f);
            var top = at + lean * stalkH;
            var body = ReefTablePlate * Range(rng, 0.9f, 1.1f);
            ReefTube(b, new[] { at - Vector3.up * 0.01f, at + lean * stalkH * 0.5f, top, top + lean * 0.01f },
                     new[] { R * 0.16f, R * 0.12f, R * 0.18f, R * 0.25f }, 10, (i, j) => ReefMottle(body * 0.8f, at + Vector3.one * (i * 0.3f + j), 0.1f));
            float tilt = Range(rng, -0.08f, 0.08f);
            ReefDome(b, top, 12, 56, Mathf.PI, dir =>
            {
                var flat = new Vector3(dir.x, 0f, dir.z);
                float horiz = flat.magnitude;
                float lobe = 1f + 0.22f * (ReefNoise(flat * 2.4f + o) - 0.5f) * 2.5f;
                float rr = R * lobe;
                float y = dir.y * R * 0.055f + 0.14f * R * horiz * horiz + tilt * dir.x * R;
                if (dir.y > 0f) y += R * 0.025f * (ReefNoise(flat * 16f + o) - 0.3f) * dir.y; // the upright branchlets
                return top + new Vector3(dir.x * rr, y, dir.z * rr);
            }, (dir, pos) =>
            {
                float horiz = new Vector2(dir.x, dir.z).magnitude;
                var c = dir.y >= 0f ? Color.Lerp(body, ReefStagTip, ReefStep(0.9f, 1f, horiz)) : body * 0.62f;
                return ReefMottle(c, pos * 3f, 0.12f);
            });
        }

        // Brain coral (Diploria, Platygyra): a hemisphere of meandering ridges and valleys
        static void ReefBrain(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float k = Range(rng, 22f, 28f);
            var radii = new Vector3(R, R * Range(rng, 0.68f, 0.82f), R * Range(rng, 0.85f, 1.1f));
            var ridge = ReefBrainRidge * Range(rng, 0.9f, 1.1f);
            float Meander(Vector3 dir) => Mathf.Abs(Mathf.Sin(ReefNoise(dir * 2.6f + o) * k * Mathf.PI));
            ReefDome(b, at, 20, 52, 1.85f, dir =>
            {
                float lump = 0.07f * (ReefNoise(dir * 1.1f - o) - 0.5f);
                return at + Vector3.Scale(dir * (1f + lump + 0.06f * (Mathf.Sqrt(Meander(dir)) - 0.7f)), radii);
            }, (dir, pos) =>
            {
                var c = Color.Lerp(ReefBrainGroove * 0.8f, ridge * 1.1f, ReefStep(0.3f, 0.8f, Meander(dir)));
                if (dir.y < 0.1f) c = Color.Lerp(c, ReefTurf, Mathf.InverseLerp(0.1f, -0.3f, dir.y));
                return ReefMottle(c, pos * 2f, 0.05f);
            });
        }

        // Massive Porites: a lumpy, lobed boulder, finely pitted, with dead turf-covered patches low down
        static void ReefPoritesBoulder(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            var radii = new Vector3(R, R * Range(rng, 0.65f, 0.85f), R * Range(rng, 0.8f, 1.05f));
            var body = ReefPorites * Range(rng, 0.88f, 1.08f);
            ReefDome(b, at, 20, 48, 1.9f, dir =>
            {
                float lobes = 0.5f * (ReefNoise(dir * 1.4f + o) - 0.5f) + 0.05f * (ReefNoise(dir * 7f - o) - 0.5f);
                return at + Vector3.Scale(dir * (1f + lobes), radii);
            }, (dir, pos) =>
            {
                float dead = ReefStep(0.6f, 0.75f, ReefNoise(dir * 3f - o)) * Mathf.InverseLerp(0.5f, -0.1f, dir.y);
                var c = Color.Lerp(body, ReefTurf, Mathf.Max(dead, Mathf.InverseLerp(0.05f, -0.3f, dir.y)));
                return ReefMottle(c, pos * 5f, 0.09f);
            });
        }

        // Pillar coral (Dendrogyra): upright round-topped columns from one base, furred with polyps
        static void ReefPillarCoral(Builder b, System.Random rng, Vector3 at, float s)
        {
            for (int k = rng.Next(5, 9); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -0.04f, 0.04f), 0f, Range(rng, -0.04f, 0.04f)) * s;
                float h = Range(rng, 0.1f, 0.24f) * s, r = Range(rng, 0.012f, 0.018f) * s;
                var pts = new List<Vector3>(); var rad = new List<float>();
                var sway = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.015f * s;
                for (int i = 0; i <= 8; i++)
                {
                    float t = i / 8f;
                    pts.Add(foot + Vector3.up * (h * t - 0.01f * s) + sway * Mathf.Sin(t * 2.5f));
                    rad.Add(r * (1f + 0.08f * Mathf.Sin(t * 9f)));
                }
                var top = pts[pts.Count - 1];
                pts.Add(top + Vector3.up * r * 0.6f); rad.Add(r * 0.7f);
                pts.Add(top + Vector3.up * r); rad.Add(0f);
                ReefTube(b, pts, rad, 10, (i, j) => ReefMottle(ReefPillar, pts[i] * 4f + Vector3.one * j, 0.16f),
                         (i, j) => 1f + 0.12f * (Hash01(pts[i] * 9f + Vector3.one * j) - 0.5f));
            }
        }

        // Sea fan (Gorgonia): a broad lacy fan across the current on a short stalk, ribbed by its main branches
        static void ReefSeaFan(Builder b, System.Random rng, Vector3 at, float H, Vector3 current, Color color)
        {
            var o = ReefOffset(rng);
            var side = Vector3.Cross(Vector3.up, current).normalized;
            float W = H * Range(rng, 0.8f, 1.1f), seed = Range(rng, 0f, 100f);
            const int R = 16, N = 22;
            var P = new Vector3[R, N]; var C = new Color[R, N];
            Vector3 Point(float u, float v)
            {
                float rad = u * (0.8f + 0.35f * ReefNoise(new Vector3(v * 1.6f, 0f, 0f) + o));
                return at + Vector3.up * 0.025f * H + (Vector3.up * Mathf.Cos(v) * H + side * Mathf.Sin(v) * W) * rad
                       + current * (0.12f * H * rad * rad * Mathf.Cos(v));
            }
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    float u = (i + 0.6f) / R, v = Mathf.Lerp(-1.15f, 1.15f, j / (N - 1f));
                    P[i, j] = Point(u, v);
                    float wall = ReefCellWall(new Vector2(u * 16f, v * 12f), seed);
                    C[i, j] = ReefMottle(color * Mathf.Lerp(1.25f, 0.55f, ReefStep(0.04f, 0.16f, wall)), P[i, j], 0.05f);
                }
            ReefSheet(b, P, C, current, 0.006f * H);
            for (int k = 0; k < 9; k++) // the main branches, raised on both faces
            {
                float v = Mathf.Lerp(-1f, 1f, k / 8f) + Range(rng, -0.08f, 0.08f);
                var pts = new List<Vector3>(); var rad = new List<float>();
                pts.Add(at - Vector3.up * 0.01f); rad.Add(0.03f * H);
                for (int i = 1; i <= 8; i++) { float u = i / 8f * 0.95f; pts.Add(Point(u, v * Mathf.Min(1f, u * 3f))); rad.Add(Mathf.Lerp(0.022f, 0.006f, u) * H); }
                pts.Add(pts[pts.Count - 1] + (pts[pts.Count - 1] - pts[pts.Count - 2]).normalized * 0.005f * H); rad.Add(0f);
                ReefTube(b, pts, rad, 5, (i, j) => color * 0.9f);
            }
        }

        // Leather coral (Sarcophyton): a smooth stalk and a broad cap folded at its margin, fuzzy with polyps
        static void ReefLeatherCoral(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float h = R * Range(rng, 0.6f, 0.9f);
            var top = at + Vector3.up * h;
            var tone = ReefLeather * Range(rng, 0.9f, 1.08f);
            ReefTube(b, new[] { at - Vector3.up * 0.01f, at + Vector3.up * h * 0.5f, top, top + Vector3.up * 0.002f },
                     new[] { R * 0.45f, R * 0.36f, R * 0.5f, R * 0.7f }, 14, (i, j) => ReefMottle(tone * 1.1f, at + Vector3.one * (i + j * 0.3f), 0.05f));
            float folds = rng.Next(5, 9);
            ReefDome(b, top, 10, 44, Mathf.PI, dir =>
            {
                var flat = new Vector3(dir.x, 0f, dir.z);
                float horiz = flat.magnitude, ph = Mathf.Atan2(dir.z, dir.x);
                float rr = R * (1f + 0.15f * (ReefNoise(flat * 2f + o) - 0.5f) * 2f);
                float fold = 0.22f * R * Mathf.Sin(ph * folds + 4f * ReefNoise(flat + o)) * Mathf.Pow(horiz, 6f);
                return top + new Vector3(dir.x * rr, dir.y * R * 0.12f + 0.12f * R * horiz * horiz + fold, dir.z * rr);
            }, (dir, pos) => ReefMottle(dir.y > 0f ? tone : tone * 0.8f, pos * 6f, dir.y > 0f ? 0.16f : 0.06f));
        }

        // Finger leather coral (Sinularia): blunt finger lobes crowded on a low encrusting base
        static void ReefFingerCoral(Builder b, System.Random rng, Vector3 at, float R)
        {
            var tone = ReefFinger * Range(rng, 0.9f, 1.1f);
            AddBlob(b, rng, at, R * 0.9f, 0.3f, 1, tone * 0.85f);
            for (int k = rng.Next(10, 16); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -0.7f, 0.7f) * R, 0.1f * R, Range(rng, -0.7f, 0.7f) * R);
                var dir = (Vector3.up + new Vector3(Range(rng, -0.5f, 0.5f), 0f, Range(rng, -0.5f, 0.5f))).normalized;
                float len = Range(rng, 0.5f, 1.1f) * R, r = Range(rng, 0.12f, 0.18f) * R;
                var bend = ReefRandomDir(rng) * 0.2f * len;
                var pts = new[] { foot - dir * r, foot + dir * len * 0.4f + bend * 0.3f, foot + dir * len * 0.8f + bend, foot + dir * (len * 0.8f + r * 0.7f) + bend, foot + dir * (len * 0.8f + r) + bend };
                ReefTube(b, pts, new[] { r * 1.1f, r, r * 0.95f, r * 0.6f, 0f }, 8, (i, j) => ReefMottle(tone, pts[i] * 5f + Vector3.one * j, 0.1f));
            }
        }

        // Giant clam (Tridacna): a heavy fluted shell with a wavy gape, its blue-green mantle spread in it
        static void ReefGiantClam(Builder b, System.Random rng, Vector3 at, float L)
        {
            var rot = Quaternion.Euler(Range(rng, -8f, 8f), Range(rng, 0f, 360f), Range(rng, -8f, 8f));
            float Wd = L * 0.55f, Hh = L * 0.5f;
            ReefDome(b, at, 14, 44, Mathf.PI, dir =>
            {
                float ang = Mathf.Atan2(dir.z, dir.x + 1.3f); // ribs fanning from the hinge
                float rib = 0.07f * Mathf.Abs(Mathf.Sin(ang * 7f));
                float gape = 0.22f * Hh * Mathf.Sin(ang * 14f) * Mathf.Pow(1f - Mathf.Abs(dir.y), 4f);
                var local = new Vector3(dir.x * L, dir.y * Hh + gape, dir.z * Wd) * (1f + rib);
                return at + rot * local;
            }, (dir, pos) => ReefMottle(ReefClamShell * (dir.y > 0f ? 1f : 0.8f), pos * 4f, 0.08f));
            var mantle = ReefClamMantle * Range(rng, 0.85f, 1.2f);
            ReefDome(b, at + rot * Vector3.up * Hh * 0.2f, 8, 40, Mathf.PI * 0.55f, dir =>
            {
                float ang = Mathf.Atan2(dir.z, dir.x + 1.3f);
                float edge = 1f + 0.06f * Mathf.Sin(ang * 14f);
                return at + rot * new Vector3(dir.x * L * 0.9f * edge, Hh * 0.2f + dir.y * Hh * 0.35f, dir.z * Wd * 0.45f * edge);
            }, (dir, pos) =>
            {
                float spot = Hash01(pos * 40f) > 0.8f ? 1.5f : 1f; // the iridescent spots
                float rim = new Vector2(dir.x, dir.z).magnitude;
                return Color.Lerp(mantle * spot, mantle * 0.45f + new Color(0.2f, 0.18f, 0.05f), ReefStep(0.75f, 1f, rim));
            });
        }

        // Barrel sponge (Xestospongia): a thick-walled, ridged barrel open at the top
        static void ReefBarrelSponge(Builder b, System.Random rng, Vector3 at, float R)
        {
            float H = R * Range(rng, 1.6f, 2.2f);
            var profile = new List<Vector2>
            {
                new(0f, -0.02f * R), new(0.55f * R, -0.02f * R), new(0.62f * R, 0.12f * H), new(0.78f * R, 0.38f * H), new(0.92f * R, 0.68f * H),
                new(1f * R, 0.95f * H), new(0.94f * R, 1.02f * H), new(0.8f * R, 1.0f * H), new(0.72f * R, 0.85f * H), new(0.6f * R, 0.6f * H),
                new(0.45f * R, 0.42f * H), new(0f, 0.36f * H),
            };
            var tone = ReefBarrel * Range(rng, 0.9f, 1.1f);
            float ridges = rng.Next(9, 13), twist = Range(rng, -1f, 1f);
            ReefRevolve(b, at, Vector3.up + new Vector3(Range(rng, -0.1f, 0.1f), 0f, Range(rng, -0.1f, 0.1f)), profile, 56,
                        (i, j) => i < 7 ? ReefMottle(tone, at + Vector3.one * (i * 0.7f + j * 0.13f), 0.08f) : tone * 1.25f,
                        (i, j) => i is > 1 and < 7 ? 1f + 0.09f * Mathf.Pow(Mathf.Abs(Mathf.Sin(j * Mathf.PI * ridges / 56f + i * 0.25f * twist)), 3f) : 1f);
        }

        // Tube sponges (Aplysina, Callyspongia): a cluster of upright tubes, each open at the top
        static void ReefTubeSponges(Builder b, System.Random rng, Vector3 at, float s, Color color)
        {
            for (int k = rng.Next(4, 8); k > 0; k--)
            {
                float r = Range(rng, 0.012f, 0.018f) * s, h = Range(rng, 0.06f, 0.14f) * s;
                var foot = at + new Vector3(Range(rng, -0.025f, 0.025f), 0f, Range(rng, -0.025f, 0.025f)) * s;
                var axis = (Vector3.up + new Vector3(Range(rng, -0.3f, 0.3f), 0f, Range(rng, -0.3f, 0.3f))).normalized;
                var profile = new List<Vector2>
                {
                    new(0f, -0.01f * s), new(r * 1.1f, -0.01f * s), new(r, 0.3f * h), new(r * 1.05f, 0.7f * h), new(r * 1.15f, h),
                    new(r * 0.95f, h * 1.02f), new(r * 0.72f, h * 0.98f), new(r * 0.66f, h * 0.7f), new(0f, h * 0.62f),
                };
                var c = color * Range(rng, 0.88f, 1.1f);
                ReefRevolve(b, foot, axis, profile, 14, (i, j) => i < 6 ? ReefMottle(c, foot + Vector3.one * (i + j * 0.2f), 0.07f) : c * 0.55f);
            }
        }

        // ---------- Paleozoic reef (Ordovician to Permian) ----------

        static void ReefPaleozoic(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s; // a mound in the tile, the tile's own seabed round it
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            float H(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                float body = 1f - ReefStep(0.3f, 0.95f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 2.2f / s + o) - 0.5f) * 2f);
                float apron = 1f - ReefStep(0.8f, 1.12f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 3.3f / s - o) - 0.5f) * 2f); // its skeletal debris
                return 0.075f * s * body + 0.012f * s * (ReefNoise(new Vector3(x, 0f, z) * 8f / s - o) - 0.5f) * body + 0.018f * s * apron - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(ReefLimeMud, ReefRock * 0.9f, ReefStep(0.0f, 0.03f * s, y));
                c = Color.Lerp(c, ReefRock * 0.8f, 0.45f * ReefStep(0.5f, 0.68f, ReefNoise(p * 7f / s + o)));
                c = Color.Lerp(c, ReefStromato * 1.1f, ReefStep(0.6f, 0.7f, ReefNoise(p * 10f / s - o)) * ReefStep(0.01f, 0.03f * s, y)); // encrusting stromatoporoids and bryozoans
                return ReefMottle(c, p, 0.1f); // speckled with shell and crinoid debris
            }
            ReefBed(b, 1.4f * R, 60, H, BedColor);
            Vector3 On(Vector2 p, float sink = 0.004f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, 5, 0.36f * s, 0.18f * s, taken)) ReefStromatoporoid(b, rng, On(p, 0.02f), Range(rng, 0.1f, 0.15f) * s);
            foreach (var p in ReefSpots(rng, 46, 0.55f * s, 0.066f * s, taken))
            {
                var at = On(p, 0.006f);
                double roll = rng.NextDouble();
                if (roll < 0.17) ReefFavositesHead(b, rng, On(p, 0.01f), Range(rng, 0.05f, 0.08f) * s);
                else if (roll < 0.29) ReefHalysitesChain(b, rng, On(p), s, H);
                else if (roll < 0.4) ReefSyringoporaBundle(b, rng, at, s);
                else if (roll < 0.52) ReefPhaceloid(b, rng, at, s);
                else if (roll < 0.66)
                    for (int k = rng.Next(2, 5); k > 0; k--)
                        ReefHornCoral(b, rng, On(p + new Vector2(Range(rng, -0.03f, 0.03f), Range(rng, -0.03f, 0.03f)) * s, 0.003f), Range(rng, 0.04f, 0.07f) * s, rng.NextDouble() < 0.35);
                else if (roll < 0.76) ReefFenestella(b, rng, On(p), Range(rng, 0.07f, 0.1f) * s, current);
                else if (roll < 0.84) ReefCrinoid(b, rng, On(p, 0.002f), Range(rng, 0.14f, 0.22f) * s, current, ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)]);
                else if (roll < 0.92)
                    for (int k = rng.Next(3, 6); k > 0; k--)
                        ReefBrachiopodShell(b, rng, On(p + new Vector2(Range(rng, -0.03f, 0.03f), Range(rng, -0.03f, 0.03f)) * s, 0.004f), Range(rng, 0.014f, 0.022f) * s);
                else ReefStromatoporoid(b, rng, On(p, 0.01f), Range(rng, 0.04f, 0.06f) * s);
            }
        }

        // Stromatoporoid: a broad, low dome of stacked layers, bumped with mamelons
        static void ReefStromatoporoid(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float seed = Range(rng, 0f, 100f);
            var radii = new Vector3(R, R * Range(rng, 0.35f, 0.5f), R * Range(rng, 0.8f, 1f));
            ReefDome(b, at, 20, 56, 1.8f, dir =>
            {
                float mamelon = 0.06f * ReefStep(0.55f, 0.7f, ReefNoise(dir * 7f + Vector3.one * seed)) * Mathf.Max(0f, dir.y);
                return at + Vector3.Scale(dir * (1f + 0.15f * (ReefNoise(dir * 1.5f + o) - 0.5f) + mamelon), radii);
            }, (dir, pos) =>
            {
                float band = 0.5f + 0.5f * Mathf.Sin((pos.y - at.y) / R * 60f); // the growth layers showing on its flanks
                var c = ReefStromato * Mathf.Lerp(0.82f, 1.05f, band * (1f - Mathf.Max(0f, dir.y)) + Mathf.Max(0f, dir.y) * 0.8f);
                return ReefMottle(c, pos * 3f, 0.06f);
            });
        }

        // Favosites: a head of crowded polygonal corallites, a honeycomb of pale walls round dark pits
        static void ReefFavositesHead(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float seed = Range(rng, 0f, 100f), cells = Range(rng, 5f, 6.5f);
            var radii = new Vector3(R, R * Range(rng, 0.65f, 0.85f), R * Range(rng, 0.85f, 1.05f));
            float Wall(Vector3 dir)
            {
                float th = Mathf.Acos(Mathf.Clamp(dir.y, -1f, 1f)), ph = Mathf.Atan2(dir.z, dir.x);
                return ReefCellWall(new Vector2(Mathf.Cos(ph), Mathf.Sin(ph)) * th * cells, seed);
            }
            ReefDome(b, at, 18, 56, 1.85f, dir =>
            {
                float pit = 0.04f * ReefStep(0.05f, 0.3f, Wall(dir));
                return at + Vector3.Scale(dir * (1f + 0.1f * (ReefNoise(dir * 1.3f + o) - 0.5f) - pit), radii);
            }, (dir, pos) =>
            {
                var c = Color.Lerp(ReefFavosites * 1.15f, ReefFavosites * 0.5f, ReefStep(0.08f, 0.3f, Wall(dir)));
                if (dir.y < 0.05f) c = Color.Lerp(c, ReefTurf, Mathf.InverseLerp(0.05f, -0.3f, dir.y));
                return c;
            });
        }

        // Halysites, chain coral: walls of small oval corallites joined edge to edge, looping into a mesh of open cells
        static void ReefHalysitesChain(Builder b, System.Random rng, Vector3 at, float s, System.Func<float, float, float> H)
        {
            var o = ReefOffset(rng);
            float r = 0.0065f * s, h = Range(rng, 0.03f, 0.045f) * s;
            var tone = ReefHalysites * Range(rng, 0.9f, 1.1f);
            for (int loop = rng.Next(3, 5); loop > 0; loop--)
            {
                var c = at + new Vector3(Range(rng, -0.06f, 0.06f), 0f, Range(rng, -0.06f, 0.06f)) * s;
                float lr = Range(rng, 0.025f, 0.042f) * s, a0 = Range(rng, 0f, 6.28f);
                int n = Mathf.RoundToInt(Mathf.PI * 2f * lr / (r * 1.9f));
                for (int k = 0; k < n; k++)
                {
                    float a = a0 + k * Mathf.PI * 2f / n;
                    float wob = 1f + 0.25f * (ReefNoise(new Vector3(Mathf.Cos(a), Mathf.Sin(a), loop) * 1.5f + o) - 0.5f) * 2f;
                    var p = c + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * lr * wob;
                    p.y = H(p.x, p.z) - 0.004f * s;
                    float hh = h * Range(rng, 0.85f, 1.1f);
                    var tangent = new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a));
                    var pts = new[] { p, p + Vector3.up * hh * 0.5f, p + Vector3.up * hh, p + Vector3.up * hh * 1.02f, p + Vector3.up * hh * 0.9f };
                    var rad = new[] { r, r, r, r * 0.75f, 0f };
                    ReefTube(b, pts, rad, 6, (i, j) => i >= 3 ? tone * 0.45f : ReefMottle(tone, p + Vector3.one * (i + j), 0.08f),
                             (i, j) => 1f + 0.35f * Mathf.Abs(Vector3.Dot(tangent, new Vector3(Mathf.Cos(j * Mathf.PI / 3f), 0f, Mathf.Sin(j * Mathf.PI / 3f))))); // oval, long along the chain
                }
            }
        }

        // Syringopora: a bundle of slender, slightly wavy tubes rising side by side, linked by thin cross-tubules
        static void ReefSyringoporaBundle(Builder b, System.Random rng, Vector3 at, float s)
        {
            var tone = ReefSyringopora * Range(rng, 0.9f, 1.1f);
            var tops = new List<(Vector3 foot, float h)>();
            float h0 = Range(rng, 0.06f, 0.1f) * s, r = 0.0045f * s;
            for (int k = rng.Next(14, 22); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.045f * s;
                float h = h0 * Range(rng, 0.75f, 1.1f), ph = Range(rng, 0f, 6.28f);
                var pts = new List<Vector3>(); var rad = new List<float>();
                for (int i = 0; i <= 7; i++)
                {
                    float t = i / 7f;
                    pts.Add(foot + new Vector3(Mathf.Sin(t * 5f + ph), 0f, Mathf.Cos(t * 4f + ph)) * 0.003f * s + Vector3.up * (h * t - 0.005f * s) + (foot - at) * 0.4f * t);
                    rad.Add(r);
                }
                var top = pts[7];
                pts.Add(top + Vector3.up * 0.001f * s); rad.Add(r * 0.7f);
                pts.Add(top - Vector3.up * 0.002f * s); rad.Add(0f);
                ReefTube(b, pts, rad, 6, (i, j) => i >= 8 ? tone * 0.45f : ReefMottle(tone, pts[i] * 3f + Vector3.one * j, 0.06f));
                tops.Add((foot, h));
            }
            for (int k = 0; k < tops.Count - 1; k++) // the connecting tubules
            {
                float y = Range(rng, 0.3f, 0.8f) * Mathf.Min(tops[k].h, tops[k + 1].h);
                var p0 = tops[k].foot + Vector3.up * y; var p1 = tops[k + 1].foot + Vector3.up * y;
                if ((p1 - p0).magnitude > 0.03f * s) continue;
                ReefTube(b, new[] { p0, (p0 + p1) * 0.5f, p1 }, new[] { r * 0.4f, r * 0.4f, r * 0.4f }, 4, (i, j) => tone);
            }
        }

        // A phaceloid rugose colony (Lithostrotion): parallel round corallites, each with its septate cup at the top
        static void ReefPhaceloid(Builder b, System.Random rng, Vector3 at, float s)
        {
            var tone = ReefRugose * Range(rng, 0.9f, 1.15f);
            float h0 = Range(rng, 0.06f, 0.09f) * s;
            for (int k = rng.Next(10, 16); k > 0; k--)
            {
                var foot = at + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * 0.035f * s;
                float h = h0 * Range(rng, 0.8f, 1.15f), r = Range(rng, 0.006f, 0.009f) * s;
                var axis = (Vector3.up + (foot - at) / s * 3f).normalized;
                var profile = new List<Vector2>
                {
                    new(0f, -0.005f * s), new(r, -0.005f * s), new(r * 0.95f, h * 0.3f), new(r * 1.04f, h * 0.55f), new(r * 0.97f, h * 0.8f),
                    new(r * 1.05f, h), new(r * 0.8f, h * 1.01f), new(r * 0.4f, h * 0.95f), new(0f, h * 0.9f),
                };
                ReefRevolve(b, foot, axis, profile, 10, (i, j) => i >= 6 ? (j % 2 == 0 ? tone * 0.55f : tone * 0.85f) : ReefMottle(tone, foot + Vector3.one * (i + j * 0.3f), 0.07f));
            }
        }

        // A solitary rugose horn coral: a curved, wrinkled horn, its cup lined with radiating septa
        static void ReefHornCoral(Builder b, System.Random rng, Vector3 at, float L, bool lying)
        {
            var tone = ReefRugose * Range(rng, 0.85f, 1.15f);
            float az = Range(rng, 0f, 6.28f);
            var flat = new Vector3(Mathf.Cos(az), 0f, Mathf.Sin(az));
            var pts = new List<Vector3>(); var rad = new List<float>();
            float R = L * Range(rng, 0.22f, 0.3f);
            const int n = 12;
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n;
                // the horn curves from its tip, lying on the bed or standing up out of it
                float ang = lying ? t * 0.5f : 0.2f + t * 1.1f;
                var dir = flat * Mathf.Cos(ang) + Vector3.up * Mathf.Sin(ang);
                pts.Add(i == 0 ? at : pts[i - 1] + dir * L / n);
                rad.Add(R * Mathf.Pow(t, 0.7f) * (1f + 0.06f * Mathf.Sin(t * 40f))); // growth wrinkles
            }
            var tipDir = (pts[n] - pts[n - 1]).normalized;
            ReefTube(b, pts, rad, 10, (i, j) => ReefMottle(tone, pts[i] * 5f + Vector3.one * j, 0.08f));
            // the calyx: down from the rim into a cup, the septa as ridges round it
            var profile = new List<Vector2> { new(R, 0f), new(R * 0.85f, -0.08f * L), new(R * 0.55f, -0.18f * L), new(R * 0.25f, -0.24f * L), new(0f, -0.26f * L) };
            ReefRevolve(b, pts[n], tipDir, profile, 20,
                        (i, j) => j % 2 == 0 ? tone * 1.05f : tone * 0.5f,
                        (i, j) => i == 0 ? 1f : (j % 2 == 0 ? 1f : 1.15f));
        }

        // Fenestella: a bryozoan's erect lacy funnel, a net of fine branches with rows of little windows,
        // open toward the current (the side it faces) and to the water above
        static void ReefFenestella(Builder b, System.Random rng, Vector3 at, float H, Vector3 current)
        {
            const int R = 12, N = 24;
            var P = new Vector3[R, N]; var C = new Color[R, N];
            float arc = Range(rng, 1.6f, 2.4f), flare = Range(rng, 0.5f, 0.75f);
            float face = Mathf.Atan2(current.z, current.x) + Mathf.PI; // the funnel's open side upstream
            var tone = ReefBryozoan * Range(rng, 0.9f, 1.1f);
            for (int i = 0; i < R; i++)
                for (int j = 0; j < N; j++)
                {
                    float u = (i + 0.5f) / R, a = face + Mathf.PI + Mathf.Lerp(-arc, arc, j / (N - 1f));
                    var radial = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    P[i, j] = at + Vector3.up * H * u + radial * H * flare * Mathf.Pow(u, 1.3f) * (1f + 0.1f * Mathf.Sin(u * 9f + j));
                    bool window = (j % 2 == 1) && (i % 2 == 1);
                    C[i, j] = window ? tone * 0.75f : ReefMottle(tone * 1.08f, P[i, j], 0.05f);
                }
            // drawn both ways: a funnel's inside and outside
            var inner = at + Vector3.up * H * 0.7f;
            var Ci = new Color[R, N];
            for (int i = 0; i < R; i++) for (int j = 0; j < N; j++) Ci[i, j] = C[i, j] * 0.9f;
            var Pin = new Vector3[R, N];
            for (int i = 0; i < R; i++) for (int j = 0; j < N; j++) Pin[i, j] = P[i, j] + (inner - P[i, j]).normalized * 0.004f * H;
            ReefGrid(b, P, C, false, inner);
            ReefGrid(b, Pin, Ci, false, at + Vector3.up * H * 0.5f + (P[R - 1, N / 2] - inner) * 3f);
            ReefTube(b, new[] { at - Vector3.up * 0.005f, at + Vector3.up * 0.12f * H }, new[] { 0.04f * H, 0.025f * H }, 6, (i, j) => tone * 0.8f);
        }

        // A spiriferid brachiopod: two ribbed valves, wide along the hinge, half sunk in the mud
        static void ReefBrachiopodShell(Builder b, System.Random rng, Vector3 at, float L)
        {
            var rot = Quaternion.Euler(Range(rng, -20f, 20f), Range(rng, 0f, 360f), Range(rng, -20f, 20f));
            var tone = ReefBrachiopod * Range(rng, 0.85f, 1.12f);
            float ribs = rng.Next(10, 16);
            ReefDome(b, at, 12, 40, Mathf.PI, dir =>
            {
                float ang = Mathf.Atan2(dir.x, dir.z + 1.1f);
                float rib = 0.06f * Mathf.Abs(Mathf.Sin(ang * ribs));
                var local = new Vector3(dir.x * L * 1.3f, dir.y * L * 0.45f, dir.z * L * 0.8f) * (1f + rib);
                return at + rot * local;
            }, (dir, pos) => ReefMottle(tone, pos * 8f, 0.06f));
        }

        // ---------- Crinoid garden ----------

        static void ReefCrinoids(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s; // a meadow in the tile, the tile's own seabed round it
            float a0 = Range(rng, 0f, Mathf.PI * 2f);
            var current = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            // the bank of ossicles and shells the meadow sheds, thinning out into the tile's seabed
            float Bank(float x, float z) =>
                1f - ReefStep(0.75f, 1.2f, Mathf.Sqrt(x * x + z * z) / R + 0.35f * (ReefNoise(new Vector3(x, 0f, z) * 2.8f / s - o) - 0.5f) * 2f);
            float H(float x, float z) => (0.006f * s * (ReefNoise(new Vector3(x, 0f, z) * 3f / s + o) - 0.5f) * 2f + 0.027f * s) * Bank(x, z) - 0.017f * s;
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(ReefLimeMud, ReefSand * 0.9f, ReefStep(0.4f, 0.65f, ReefNoise(p * 5f / s - o)));
                return ReefMottle(c, p, 0.12f); // the debris of ossicles and shells
            }
            ReefBed(b, 1.4f * R, 60, H, BedColor);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            foreach (var p in ReefSpots(rng, 17, 0.5f * s, 0.085f * s, taken))
                ReefCrinoid(b, rng, On(p), Range(rng, 0.12f, 0.34f) * s, current, ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)]);
            foreach (var p in ReefSpots(rng, 8, 0.52f * s, 0.06f * s, taken)) ReefFenestella(b, rng, On(p), Range(rng, 0.07f, 0.11f) * s, current);
            foreach (var p in ReefSpots(rng, 4, 0.52f * s, 0.06f * s, taken)) ReefArchimedes(b, rng, On(p), Range(rng, 0.08f, 0.12f) * s);
            foreach (var p in ReefSpots(rng, 20, 0.56f * s, 0.03f * s, taken)) ReefBrachiopodShell(b, rng, On(p, 0.004f), Range(rng, 0.016f, 0.024f) * s);
            for (int k = 0; k < 10; k++) // broken stems lying on the bed
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0.05f, 1f)) * 0.55f * s;
                var p = On(new Vector2(Mathf.Cos(a) * d, Mathf.Sin(a) * d), 0.001f);
                var dir = new Vector3(Mathf.Cos(a * 2.3f), 0f, Mathf.Sin(a * 2.3f));
                float len = Range(rng, 0.03f, 0.07f) * s, r = 0.004f * s;
                var pts = new List<Vector3>(); var rad = new List<float>();
                int n = Mathf.RoundToInt(len / (r * 0.9f));
                for (int i = 0; i <= n; i++) { pts.Add(p + dir * (len * i / n - len * 0.5f) + Vector3.up * r * 0.6f); rad.Add(i == 0 || i == n ? r * 0.85f : (i % 2 == 0 ? r : r * 0.85f)); }
                var c = ReefCrinoidColors[rng.Next(ReefCrinoidColors.Length)] * 0.9f;
                ReefTube(b, pts, rad, 6, (i, j) => i % 2 == 0 ? c : c * 0.8f);
            }
        }

        // A stalked crinoid: a jointed stem from a rooted holdfast, whorls of cirri, a small cup and ten
        // pinnulate arms spread into a bowl-shaped filtering fan facing downstream, the stem leaning with the current
        static void ReefCrinoid(Builder b, System.Random rng, Vector3 root, float height, Vector3 current, Color color)
        {
            var c = color * Range(rng, 0.92f, 1.08f);
            float r = height * Range(rng, 0.018f, 0.024f);
            var stem = new List<Vector3>(); var stemR = new List<float>();
            float lean = Range(rng, 0.12f, 0.22f);
            int n = Mathf.Clamp(Mathf.RoundToInt(height / (r * 1.6f)), 20, 36);
            for (int i = 0; i <= n; i++)
            {
                float t = i / (float)n;
                stem.Add(root + Vector3.up * height * t + current * height * lean * t * t);
                stemR.Add(r * (i % 2 == 0 ? 1f : 0.82f) * (i < 2 ? 1.3f : 1f)); // the columnals
            }
            ReefTube(b, stem, stemR, 6, (i, j) => i % 2 == 0 ? ReefMottle(c * 1.05f, stem[i] + Vector3.one * j, 0.05f) : c * 0.88f);
            for (int k = 0; k < 5; k++) // the holdfast's rootlets
            {
                float a = k * 1.2566f + Range(rng, -0.3f, 0.3f);
                var d = new Vector3(Mathf.Cos(a), -0.25f, Mathf.Sin(a));
                ReefTube(b, new[] { root + Vector3.up * r, root + d * r * 3f, root + d * r * 6f, root + d * r * 6.5f }, new[] { r * 0.7f, r * 0.5f, r * 0.35f, 0f }, 4, (i, j) => c * 0.8f);
            }
            for (int w = 3; w < n / 4; w += 4) // a few whorls of cirri low on the stem, holding it down
            {
                var at = stem[w];
                var t = (stem[w + 1] - stem[w - 1]).normalized;
                var u = Vector3.Cross(t, Vector3.right).normalized; var v = Vector3.Cross(t, u);
                for (int k = 0; k < 5; k++)
                {
                    float a = k * 1.2566f + w;
                    var d = u * Mathf.Cos(a) + v * Mathf.Sin(a);
                    var p1 = at + d * r * 3.5f - t * r; var p2 = at + d * r * 5f - t * r * 3.5f;
                    ReefTube(b, new[] { at, p1, p2, p2 - t * r * 0.4f }, new[] { r * 0.35f, r * 0.3f, r * 0.2f, 0f }, 3, (i, j) => c * 0.85f);
                }
            }
            // the cup
            var top = stem[n];
            var axis = (stem[n] - stem[n - 1]).normalized;
            float cupR = r * 2.4f;
            ReefRevolve(b, top - axis * r, axis, new List<Vector2> { new(r, 0f), new(cupR * 0.8f, cupR * 0.6f), new(cupR, cupR * 1.2f), new(cupR * 0.6f, cupR * 1.45f), new(0f, cupR * 1.5f) },
                        10, (i, j) => j % 2 == 0 ? c * 1.05f : c * 0.85f); // its pentagonal plates
            var calyx = top + axis * cupR * 1.2f;
            // ten arms forking from five, round a bowl that opens downstream
            var bowl = (current + Vector3.up * 0.35f).normalized;
            var bu = Vector3.Cross(bowl, Vector3.up).normalized; var bv = Vector3.Cross(bowl, bu);
            float armL = height * Range(rng, 0.3f, 0.38f), ar = r * 0.9f;
            float spin = Range(rng, 0f, 6.28f);
            for (int k = 0; k < 10; k++)
            {
                float a = spin + (k / 2) * 1.2566f + (k % 2 == 0 ? -0.22f : 0.22f);
                var radial = bu * Mathf.Cos(a) + bv * Mathf.Sin(a);
                var pts = new List<Vector3>(); var rad = new List<float>();
                const int m = 9;
                for (int i = 0; i <= m; i++)
                {
                    float t = i / (float)m;
                    float curl = t > 0.85f ? (t - 0.85f) * 2.5f : 0f; // the tips curling in
                    pts.Add(calyx + radial * armL * (0.75f * t - curl * 0.3f) + bowl * armL * (0.55f * t * t + 0.1f * t) - radial * 0f);
                    rad.Add(ar * Mathf.Lerp(1f, 0.35f, t));
                }
                pts.Add(pts[m] + (pts[m] - pts[m - 1]).normalized * ar * 0.4f); rad.Add(0f);
                ReefTube(b, pts, rad, 4, (i, j) => ReefMottle(c, pts[i] * 9f + Vector3.one * j, 0.08f));
                // the pinnules: a fine fringe on both sides of each arm, in the fan's surface
                for (int i = 1; i < m; i++)
                {
                    var at = pts[i];
                    var along = (pts[i + 1] - pts[i - 1]).normalized;
                    var normal = Vector3.Cross(along, radial).normalized;
                    var out1 = Vector3.Cross(normal, along).normalized;
                    float len = armL * 0.2f * Mathf.Lerp(1f, 0.55f, i / (float)m);
                    for (int sgn = -1; sgn <= 1; sgn += 2)
                    {
                        var tip = at + (out1 * sgn + along * 0.6f).normalized * len;
                        var wid = along * Mathf.Max(ar * 1.1f, armL * 0.035f);
                        var pc = c * 1.08f;
                        b.AddTri(at - wid, at + wid, tip, pc, at + normal);
                        b.AddTri(at - wid, at + wid, tip, pc * 0.85f, at - normal);
                    }
                }
            }
        }

        // Archimedes: a screw-shaped bryozoan, a lacy flange spiralling round a stout axis
        static void ReefArchimedes(Builder b, System.Random rng, Vector3 at, float H)
        {
            var tone = ReefBryozoan * Range(rng, 0.85f, 1.05f);
            float r = 0.05f * H, wing = 0.32f * H, turns = Range(rng, 4f, 6f);
            var axisPts = new List<Vector3>(); var axisR = new List<float>();
            for (int i = 0; i <= 10; i++) { axisPts.Add(at + Vector3.up * (H * i / 10f - 0.01f * H)); axisR.Add(r * (1.1f - 0.4f * i / 10f)); }
            axisPts.Add(at + Vector3.up * (H + r * 0.5f)); axisR.Add(0f);
            ReefTube(b, axisPts, axisR, 10, (i, j) => ReefMottle(tone * 0.9f, axisPts[i] + Vector3.one * j, 0.06f));
            const int R = 80, N = 4;
            var P = new Vector3[R, N]; var C = new Color[R, N];
            for (int i = 0; i < R; i++)
            {
                float t = i / (R - 1f), a = t * turns * Mathf.PI * 2f;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                for (int j = 0; j < N; j++)
                {
                    float w = Mathf.Lerp(r * 0.9f, wing * (1f - 0.5f * t), j / (N - 1f));
                    P[i, j] = at + Vector3.up * (H * t * 0.95f + 0.05f * H) + d * w + Vector3.down * 0.04f * H * (j / (N - 1f));
                    C[i, j] = (i + j) % 3 == 0 ? tone * 0.5f : ReefMottle(tone, P[i, j], 0.05f);
                }
            }
            // the flange's two faces, up and down
            var mean = at + Vector3.up * H * 0.5f;
            var F = new Vector3[R, N]; var K = new Vector3[R, N];
            for (int i = 0; i < R; i++) for (int j = 0; j < N; j++) { F[i, j] = P[i, j] + Vector3.up * 0.004f * H; K[i, j] = P[i, j] - Vector3.up * 0.004f * H; }
            ReefGrid(b, F, C, false, P[0, 0] - Vector3.up * 100f);
            ReefGrid(b, K, C, false, P[0, 0] + Vector3.up * 100f);
        }

        // ---------- Ediacaran tube reef ----------

        static void ReefNama(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s, seed = Range(rng, 0f, 100f);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, 9, 0.44f * s, 0.15f * s, taken);
            var moundR = new List<float>();
            foreach (var p in mounds) moundR.Add(Range(rng, 0.07f, 0.13f) * s);
            // the microbial mat the reef grows on, wrinkled into a polygonal "elephant skin" texture,
            // round the mounds only, its ragged edge sinking into the tile's seabed
            float Mat(float x, float z)
            {
                float best = 9f;
                for (int m = 0; m < mounds.Count; m++) best = Mathf.Min(best, (new Vector2(x, z) - mounds[m]).magnitude / (moundR[m] * 2.2f));
                return 1f - ReefStep(0.8f, 1.3f, best + 0.4f * (ReefNoise(new Vector3(x, 0f, z) * 4f / s - o) - 0.5f) * 2f);
            }
            float H(float x, float z)
            {
                float wall = ReefCellWall(new Vector2(x, z) * 30f / s, seed);
                return (0.006f * s * (ReefNoise(new Vector3(x, 0f, z) * 3f / s + o) - 0.5f) + 0.003f * s * (1f - ReefStep(0f, 0.12f, wall)) + 0.02f * s) * Mat(x, z) - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(ReefMat, ReefMat * 1.25f, Mathf.InverseLerp(0.002f * s, 0.01f * s, y));
                return ReefMottle(Color.Lerp(c, ReefLimeMud, 0.4f * ReefStep(0.55f, 0.7f, ReefNoise(p * 6f / s - o))), p, 0.06f);
            }
            ReefBed(b, 1.4f * R, 80, H, BedColor);
            Vector3 On(Vector2 p, float sink = 0.002f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            for (int m = 0; m < mounds.Count; m++) ReefThrombolite(b, rng, On(mounds[m], 0.01f), moundR[m]);
            // Cloudina thickets on and round the mounds, a few Namacalathus goblets among them
            for (int k = 0; k < 340; k++)
            {
                int m = rng.Next(mounds.Count);
                float a = Range(rng, 0f, 6.28f), d = moundR[m] * Mathf.Sqrt(Range(rng, 0f, k % 3 == 0 ? 3.5f : 2.2f)); // some out on the mat between the mounds
                var p = mounds[m] + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d;
                float over = Mathf.Max(0f, 1f - d / moundR[m]);
                var foot = On(p) + Vector3.up * moundR[m] * 0.55f * Mathf.Sqrt(over) * 0.85f;
                var outward = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                var dir = (Vector3.up * Range(rng, 0.6f, 1.2f) + outward * (0.3f + over * 0.6f) + ReefRandomDir(rng) * 0.45f).normalized;
                if (rng.NextDouble() < 0.06) ReefNamacalathus(b, rng, foot, dir, Range(rng, 0.03f, 0.05f) * s, s);
                else ReefCloudinaTube(b, rng, foot, dir, Range(rng, 0.04f, 0.09f) * s, Range(rng, 0.005f, 0.007f) * s);
            }
        }

        // A thrombolite: a mound of microbial clots
        static void ReefThrombolite(Builder b, System.Random rng, Vector3 at, float R)
        {
            var o = ReefOffset(rng);
            float seed = Range(rng, 0f, 100f);
            var radii = new Vector3(R, R * Range(rng, 0.45f, 0.65f), R * Range(rng, 0.8f, 1.05f));
            ReefDome(b, at, 16, 44, 1.85f, dir =>
            {
                float clot = 0.12f * ReefStep(0.0f, 0.4f, ReefCellWall(new Vector2(dir.x * 6f + dir.y * 3f, dir.z * 6f - dir.y * 2f), seed));
                return at + Vector3.Scale(dir * (1f + 0.2f * (ReefNoise(dir * 1.6f + o) - 0.5f) + clot), radii);
            }, (dir, pos) => ReefMottle(Color.Lerp(ReefClot, ReefMat * 1.1f, ReefStep(0.3f, 0.7f, ReefNoise(dir * 4f - o))), pos * 3f, 0.1f));
        }

        // Cloudina: a slightly curved tube of funnels, each set in the flared rim of the one before
        static void ReefCloudinaTube(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float length, float r)
        {
            int funnels = Mathf.Clamp(Mathf.RoundToInt(length / (r * 2.2f)), 4, 9);
            var pts = new List<Vector3>(); var rad = new List<float>();
            var bend = ReefRandomDir(rng) * 0.35f;
            var c0 = ReefCloudina * Range(rng, 0.9f, 1.05f);
            var p = foot - dir * r;
            pts.Add(p); rad.Add(r * 0.8f);
            float step = length / funnels;
            var d = dir;
            for (int f = 0; f < funnels; f++)
            {
                d = (d + bend * (1f / funnels)).normalized;
                                pts.Add(p + d * step * 0.8f); rad.Add(r * 1.08f);
                pts.Add(p + d * step * 0.97f); rad.Add(r * 1.24f); // the flared rim
                pts.Add(p + d * step * 1.0f); rad.Add(r * 0.92f);
                p += d * step;
            }
            pts.Add(p - d * r * 0.8f); rad.Add(r * 0.7f); // down into the open end
            pts.Add(p - d * r * 1.6f); rad.Add(0f);
            int n = pts.Count;
            ReefTube(b, pts, rad, 5, (i, j) => i >= n - 2 ? c0 * 0.55f : (rad[i] > r * 1.2f ? c0 * 1.06f : ReefMottle(c0, pts[i] + Vector3.one * j, 0.05f)));
        }

        // Namacalathus: a goblet on a thin stalk, its cup pierced by a ring of side openings
        static void ReefNamacalathus(Builder b, System.Random rng, Vector3 foot, Vector3 dir, float height, float s)
        {
            var c = ReefCloudina * 0.95f;
            float stalkR = 0.0022f * s, R = height * 0.32f;
            var top = foot + dir * height * 0.6f;
            ReefTube(b, new[] { foot - dir * 0.003f * s, foot + dir * height * 0.3f, top }, new[] { stalkR, stalkR, stalkR * 1.3f }, 5, (i, j) => c);
            var profile = new List<Vector2>
            {
                new(stalkR, 0f), new(R * 0.6f, R * 0.25f), new(R * 0.95f, R * 0.65f), new(R, R * 1.0f), new(R * 0.85f, R * 1.35f),
                new(R * 0.55f, R * 1.5f), new(R * 0.45f, R * 1.42f), new(R * 0.5f, R * 1.1f), new(0f, R * 0.8f),
            };
            ReefRevolve(b, top, dir, profile, 21,
                        (i, j) => i is 3 or 4 && j % 3 == 0 ? c * 0.3f : (i >= 6 ? c * 0.45f : ReefMottle(c, top + Vector3.one * (i + j), 0.05f)));
        }

        // ---------- Archaeocyath–calcimicrobe reef (Cambrian) and sponge reefs ----------

        static void ReefArchaeocyath(Builder b, System.Random rng, float s)
        {
            var o = ReefOffset(rng);
            float R = 0.6f * s; // a mound in the tile, the tile's own seabed round it
            float H(float x, float z)
            {
                float r = Mathf.Sqrt(x * x + z * z) / R;
                float body = 1f - ReefStep(0.3f, 0.95f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 2.5f / s + o) - 0.5f) * 2f);
                float apron = 1f - ReefStep(0.8f, 1.12f, r + 0.3f * (ReefNoise(new Vector3(x, 0f, z) * 3.3f / s - o) - 0.5f) * 2f); // lime mud and debris shed round it
                return 0.05f * s * body + 0.01f * s * (ReefNoise(new Vector3(x, 0f, z) * 9f / s - o) - 0.5f) * apron + 0.018f * s * apron - 0.016f * s;
            }
            Color BedColor(float x, float z, float y)
            {
                var p = new Vector3(x, y, z);
                var c = Color.Lerp(ReefLimeMud, ReefClot, Mathf.InverseLerp(0.005f * s, 0.04f * s, y) * ReefStep(0.35f, 0.6f, ReefNoise(p * 7f / s + o)));
                return ReefMottle(c, p, 0.08f);
            }
            ReefBed(b, 1.4f * R, 64, H, BedColor);
            Vector3 On(Vector2 p, float sink = 0.003f) => new(p.x, H(p.x, p.y) - sink * s, p.y);
            var taken = new List<Vector2>();
            var mounds = ReefSpots(rng, 6, 0.36f * s, 0.16f * s, taken);
            foreach (var p in mounds) ReefThrombolite(b, rng, On(p, 0.01f), Range(rng, 0.1f, 0.16f) * s);
            // Epiphyton: dark, bushy calcimicrobes hanging and branching in the framework
            for (int k = 0; k < 26; k++)
            {
                float a = Range(rng, 0f, 6.28f), d = Mathf.Sqrt(Range(rng, 0f, 1f)) * 0.5f * s;
                var at = On(new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * d, 0.002f);
                for (int j = rng.Next(3, 5); j > 0; j--)
                    ReefEpiphytonBranch(b, rng, at, (Vector3.up + ReefRandomDir(rng) * 0.7f).normalized, Range(rng, 0.02f, 0.035f) * s, 0.0022f * s, 0);
            }
            // archaeocyath cups: solitary, leaning, or budded in little clusters
            foreach (var p in ReefSpots(rng, 70, 0.54f * s, 0.036f * s, new List<Vector2>()))
            {
                var foot = On(p, 0.004f);
                int buds = rng.NextDouble() < 0.3 ? rng.Next(2, 4) : 1;
                for (int k = 0; k < buds; k++)
                {
                    var axis = (Vector3.up + ReefRandomDir(rng) * (buds > 1 ? 0.45f : 0.25f)).normalized;
                    ReefArchaeocyathCup(b, rng, foot + new Vector3(Range(rng, -0.01f, 0.01f), 0f, Range(rng, -0.01f, 0.01f)) * s, axis,
                                        Range(rng, 0.045f, 0.11f) * s, Range(rng, 0.012f, 0.022f) * s);
                }
            }
            foreach (var p in ReefSpots(rng, 4, 0.5f * s, 0.06f * s, taken)) ReefRadiocyath(b, rng, On(p, 0.004f), Range(rng, 0.014f, 0.02f) * s);
            // the sponges of sponge reefs: ochre vases and barrels, pale lattice-walled glass sponges, encrusting sheets
            foreach (var p in ReefSpots(rng, 3, 0.5f * s, 0.1f * s, taken))
                ReefVaseSponge(b, rng, On(p, 0.006f), Range(rng, 0.03f, 0.045f) * s, Range(rng, 0.08f, 0.13f) * s, rng.NextDouble() < 0.5 ? SpongeOchre : SpongeTan, false);
            foreach (var p in ReefSpots(rng, 2, 0.5f * s, 0.1f * s, taken))
                ReefVaseSponge(b, rng, On(p, 0.006f), Range(rng, 0.03f, 0.04f) * s, Range(rng, 0.1f, 0.15f) * s, ReefGlassSponge, true);
            foreach (var p in ReefSpots(rng, 3, 0.46f * s, 0.09f * s, taken))
                AddBlob(b, rng, On(p, 0.01f), Range(rng, 0.04f, 0.06f) * s, 0.22f, 2, ReefMottle(SpongeOchre * 0.9f, On(p), 0.1f));
        }

        static void ReefEpiphytonBranch(Builder b, System.Random rng, Vector3 at, Vector3 dir, float len, float r, int depth)
        {
            var mid = at + dir * len * 0.5f + ReefRandomDir(rng) * len * 0.1f;
            var end = at + dir * len;
            ReefTube(b, new[] { at - dir * r, mid, end, end + dir * r * 0.5f }, new[] { r, r * 0.85f, r * 0.7f, 0f }, 4, (i, j) => ReefMottle(ReefEpiphyton, at + Vector3.one * (i + j), 0.1f));
            if (depth >= 2) return;
            for (int k = 0; k < 2; k++)
                ReefEpiphytonBranch(b, rng, k == 0 ? mid : end, (dir + ReefRandomDir(rng) * 0.8f).normalized, len * 0.6f, r * 0.8f, depth + 1);
        }

        // An archaeocyath: a cone of two porous walls joined by radial septa, open at the top
        static void ReefArchaeocyathCup(Builder b, System.Random rng, Vector3 foot, Vector3 axis, float H, float R)
        {
            var c = ReefArchaeo * Range(rng, 0.88f, 1.08f);
            float inner = Range(rng, 0.45f, 0.6f);
            var profile = new List<Vector2>
            {
                new(0f, -0.004f), new(R * 0.2f, -0.002f), new(R * 0.35f, H * 0.1f), new(R * 0.6f, H * 0.35f), new(R * 0.82f, H * 0.65f),
                new(R * 0.97f, H * 0.92f), new(R, H), new(R * 0.97f, H * 1.01f), new(R * (inner + 0.05f), H * 1.01f), new(R * inner, H * 0.99f),
                new(R * inner * 0.8f, H * 0.7f), new(R * inner * 0.45f, H * 0.4f), new(0f, H * 0.25f),
            };
            int segs = 16;
            ReefRevolve(b, foot, axis, profile, segs, (i, j) =>
            {
                if (i >= 7 && i <= 8) return j % 2 == 0 ? c * 1.08f : c * 0.55f; // the septa across the rim
                if (i >= 9) return c * 0.6f;                                         // inside the cup
                bool pore = i >= 2 && (i + j) % 2 == 0;
                return pore ? c * 0.72f : ReefMottle(c, foot + Vector3.one * (i * 0.5f + j * 0.21f), 0.05f);
            }, (i, j) => i is >= 2 and <= 6 ? 1f + 0.04f * Mathf.Sin(j * Mathf.PI * 2f * 11f / segs) : 1f); // the outer wall ribbed by the septa
        }

        // A radiocyath: a ball of a skeleton tiled with star-shaped rosettes
        static void ReefRadiocyath(Builder b, System.Random rng, Vector3 at, float R)
        {
            float seed = Range(rng, 0f, 100f);
            ReefDome(b, at, 14, 32, 2.2f, dir => at + Vector3.up * R * 0.7f + dir * R * (1f - 0.04f * ReefStep(0.1f, 0.3f, ReefCellWall(new Vector2(dir.x + dir.y, dir.z - dir.y) * 4f, seed))),
                     (dir, pos) => Color.Lerp(ReefArchaeo * 1.05f, ReefArchaeo * 0.6f, ReefStep(0.05f, 0.3f, ReefCellWall(new Vector2(dir.x + dir.y, dir.z - dir.y) * 4f, seed))));
        }

        // A vase sponge, thick-walled and open at the top; `lattice`: a glass sponge's chequered wall
        static void ReefVaseSponge(Builder b, System.Random rng, Vector3 foot, float R, float H, Color tone, bool lattice)
        {
            tone *= Range(rng, 0.9f, 1.08f);
            var axis = (Vector3.up + ReefRandomDir(rng) * 0.12f).normalized;
            var profile = new List<Vector2>
            {
                new(0f, -0.004f), new(R * 0.35f, -0.004f), new(R * 0.4f, H * 0.15f), new(R * 0.65f, H * 0.45f), new(R * 0.9f, H * 0.78f),
                new(R, H), new(R * 0.9f, H * 1.02f), new(R * 0.75f, H * 0.98f), new(R * 0.6f, H * 0.7f), new(R * 0.3f, H * 0.4f), new(0f, H * 0.32f),
            };
            ReefRevolve(b, foot, axis, profile, 24, (i, j) =>
            {
                if (i >= 7) return tone * 0.55f;
                if (lattice) return ((i + j / 2) % 2 == 0) ? tone : tone * 0.7f;
                return ReefMottle(tone, foot + Vector3.one * (i * 0.4f + j * 0.17f), 0.09f);
            }, (i, j) => lattice || i < 2 || i > 6 ? 1f : 1f + 0.06f * (Hash01(foot + new Vector3(i, j, 0f)) - 0.5f));
        }
    }
}
