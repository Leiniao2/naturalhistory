using System;
using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Parts for the seabed bioworks (BioworkBanks, BioworkReefs) drawn finer than the banks' first
    // shells: a brachiopod of two valves (SeaBrachiopod) on a grid laid round its beak, so its ribs
    // run along the grid's spokes and its growth lines along its rings, each drawn in the geometry
    // (not painted on, where a few vertices would alias them into a fan); its highest point a third of
    // the way to the front, as in the real shells, the beak low over a straight hinge. And the shell
    // hash a bed is strewn with (SeaShellChip).
    public static partial class MapFeatureMeshes
    {
        // A brachiopod's shape, in units of its length (beak to front margin 1)
        sealed class BrachForm
        {
            public float Hinge = 0.7f;      // half the straight hinge line
            public float Width = 0.85f;     // half the body at its widest
            public float Waist = 0.4f;      // where it is widest, beak (0) to front (1)
            public float Wing = 2f;         // how the outline runs from the hinge to the widest part: >2 the hinge corners drawn out into points
            public float Top = 0.26f;       // the upper valve's depth (negative: concave, sitting in the lower)
            public float Bottom = 0.18f;    // the lower valve's
            public float Peak = 0.35f;      // where the upper valve is highest, beak (0) to front (1)
            public float Umbo = 0.55f;      // its height at the beak, of its highest
            public float Round = 0.6f;      // across: lower, flatter on top and steeper at the sides
            public int Ribs;                // radial ribs across the shell (0: smooth)
            public float RibDepth = 0.025f;
            public bool Sharp;              // angular ribs (rhynchonellids), not rounded
            public float Fold;              // a fold down the upper valve's middle (and a sulcus in the lower)
            public float FoldWidth = 0.22f;
            public bool SmoothFold;         // the fold without ribs (Mucrospirifer)
            public float Plica;             // the front of the commissure lifted by this (uniplicate)
            public float Zigzag;            // the commissure zig-zagging with the ribs
            public int Growth = 3;          // growth lines, crowding toward the margin
            public float GrowthStep = 0.012f;
            public float Rugae;             // wrinkles across the ears at the hinge (productids)
            public float Beak = 0.1f;       // the ventral beak, out behind the hinge
            public Color Light = new(0.78f, 0.68f, 0.52f), Dark = new(0.60f, 0.47f, 0.34f), Inside = new(0.86f, 0.82f, 0.74f);
        }

        enum BrachPose { Closed, ValveUp, ValveInside }

        // A brachiopod round its middle `at`, beak toward local -z, the upper valve up (rot); `s` long.
        // detail 0..1: how finely it is drawn (smaller ones coarser). Closed: both valves; ValveUp: a
        // lone valve, its outside up; ValveInside: a lone valve lying open, its hollow and muscle scars up
        static void SeaBrachiopod(Builder b, System.Random rng, Vector3 at, Quaternion rot, float s, BrachForm f,
                                  float detail = 1f, BrachPose pose = BrachPose.Closed)
        {
            detail = Mathf.Clamp01(detail);
            float tone = Range(rng, 0.88f, 1.1f), warm = Range(rng, -0.04f, 0.04f);
            Color Tint(Color c) => new(c.r * tone * (1f + warm), c.g * tone, c.b * tone * (1f - warm), 1f);
            Color light = Tint(f.Light), dark = Tint(f.Dark), inside = Tint(f.Inside);
            var origin = at - rot * new Vector3(0f, 0f, 0.5f * s); // the beak

            // the outline: rays from the beak to the margin over the front half-plane
            float HalfWidth(float z)
            {
                if (z < 0f || z > 1f) return -1f;
                if (z <= f.Waist)
                {
                    float t = 1f - z / Mathf.Max(f.Waist, 1e-3f);
                    return f.Width + (f.Hinge - f.Width) * Mathf.Pow(t, f.Wing);
                }
                float v = (z - f.Waist) / (1f - f.Waist);
                return f.Width * Mathf.Pow(Mathf.Max(0f, 1f - v * v), 0.5f);
            }
            int ribs = f.Ribs;
            int cols = ribs > 0 ? ribs * (f.Sharp ? 2 : 3) : Mathf.RoundToInt(Mathf.Lerp(20f, 44f, detail));
            if (ribs > 0 && detail < 0.5f) cols = ribs * 2;
            if (ribs > 0) while (cols < Mathf.Lerp(16f, 36f, detail)) cols += ribs;
            if (ribs > 0 && cols > 84) cols = ribs * Mathf.Max(2, 84 / ribs); // still a whole number of columns to a rib
            cols = Mathf.Max(cols, 14);
            var edge = new float[cols + 1];
            for (int j = 0; j <= cols; j++)
            {
                float th = (j / (float)cols - 0.5f) * Mathf.PI;
                float sn = Mathf.Sin(th), cs = Mathf.Cos(th), r = 0f;
                if (Mathf.Abs(cs) < 1e-4f) r = f.Hinge;
                else
                {
                    const int steps = 120; float reach = 3f;
                    for (int k = 1; k <= steps; k++)
                    {
                        float rr = reach * k / steps;
                        if (Mathf.Abs(sn) * rr > HalfWidth(cs * rr)) { r = rr - reach / steps; break; }
                        r = rr;
                    }
                    float lo = r, hi = r + reach / steps;
                    for (int k = 0; k < 10; k++) { float m = (lo + hi) * 0.5f; if (Mathf.Abs(sn) * m > HalfWidth(cs * m)) hi = m; else lo = m; }
                    r = lo;
                }
                edge[j] = r;
            }

            // rings out from the beak, closer toward the margin; growth lines on some of them, each
            // a step down over the ring after it (no rings added for them)
            var rings = new List<float>();
            int nr = Mathf.RoundToInt(Mathf.Lerp(4f, 8f, detail));
            for (int i = 1; i <= nr; i++) rings.Add(1f - Mathf.Pow(1f - i / (float)nr, 1.25f));
            var lines = new List<(float at, float to)>();
            int growth = Mathf.Min(detail < 0.35f ? 1 : f.Growth, nr - 2);
            for (int g = 0; g < growth; g++) { int i = nr - 2 - g * Mathf.Max(1, (nr - 2) / Mathf.Max(1, growth)); if (i >= 1) lines.Add((rings[i - 1], rings[i])); }
            float RibWave(float th) // 1 on a crest, 0 in a trough; its crests on the grid's spokes
            {
                if (ribs <= 0) return 0.5f;
                float ph = (th / Mathf.PI + 0.5f) * ribs;
                float k = Mathf.Abs(ph - Mathf.Floor(ph) - 0.5f) * 2f; // 1 on a crest, 0 between
                return f.Sharp ? k : 0.5f - 0.5f * Mathf.Cos(k * Mathf.PI);
            }
            float Steps(float rho) // each growth line a small step down toward the margin
            {
                float d = 0f;
                foreach (var (l, to) in lines) d += Mathf.Clamp01((rho - l) / (to - l));
                return d;
            }
            // the commissure: lifted at the front (plica) and zig-zagging with the ribs
            float Commissure(float x, float z, float th, float rho) =>
                (f.Plica * Mathf.Exp(-x * x / (2f * f.FoldWidth * f.FoldWidth * f.Width * f.Width)) * Mathf.Clamp01((z - 0.3f) / 0.7f)
                 + f.Zigzag * (RibWave(th) - 0.5f) * Mathf.Clamp01(Mathf.Cos(th) + 0.25f)) * rho * rho;
            float FoldMask(float x) => Mathf.Exp(-x * x / (2f * f.FoldWidth * f.FoldWidth * f.Width * f.Width));
            // flat: the plane of the commissure only (under a lone valve's hinge)
            Vector3 Point(float rho, float th, bool top, bool flat = false)
            {
                float r = rho * Edge(th);
                float x = Mathf.Sin(th) * r, z = Mathf.Cos(th) * r;
                float y = Commissure(x, z, th, rho);
                if (flat) return new Vector3(x, y, z);
                float u = Mathf.Clamp(x / Mathf.Max(HalfWidth(Mathf.Clamp01(z)), 1e-3f), -1f, 1f);
                float along = z <= f.Peak ? Mathf.Lerp(f.Umbo, 1f, Mathf.Sin(Mathf.PI * 0.5f * z / f.Peak))
                                          : Mathf.Pow(Mathf.Max(0f, Mathf.Cos(Mathf.PI * 0.5f * Mathf.Clamp01((z - f.Peak) / (1f - f.Peak)))), 0.7f);
                float dome = along * Mathf.Pow(Mathf.Max(0f, 1f - u * u), f.Round); // 0 all round the margin
                // low along the hinge, the ears flat beside the swollen umbo
                float nearHinge = Mathf.Clamp01(1f - z / 0.3f), umboW = 0.24f * f.Width;
                dome *= Mathf.Lerp(1f, Mathf.Lerp(0.12f, 1f, Mathf.Exp(-x * x / (2f * umboW * umboW))), nearHinge * nearHinge);
                float fold = f.Fold * FoldMask(x) * Mathf.Clamp01(z * 1.4f);
                float rib = ribs > 0 ? 0.7f * f.RibDepth * (RibWave(th) - 0.5f) * Mathf.Clamp01((r - 0.06f) * 3f) * (f.SmoothFold ? 1f - FoldMask(x) : 1f) : 0f;
                float step = f.GrowthStep * Steps(rho) * Mathf.Clamp01((1f - rho) * 4f);
                if (top)
                {
                    float rug = f.Rugae > 0f ? f.Rugae * Mathf.Sin(rho * 34f) * Mathf.Clamp01(Mathf.Abs(u) * 1.6f - 0.5f) * Mathf.Clamp01(1f - z * 1.5f) * (1f - rho * rho) : 0f;
                    y += f.Top * dome + (fold + rib) * Mathf.Min(1f, rho * 4f) + rug - step;
                }
                else y += -f.Bottom * dome + (fold + rib) * Mathf.Min(1f, rho * 4f) + step * 0.5f;
                return new Vector3(x, y, z);
            }
            float Edge(float th)
            {
                float t = (th / Mathf.PI + 0.5f) * cols;
                int j = Mathf.Clamp(Mathf.FloorToInt(t), 0, cols - 1);
                return Mathf.Lerp(edge[j], edge[j + 1], t - j);
            }
            Color Colour(float rho, float th, bool top, Vector3 p)
            {
                float crest = ribs > 0 ? RibWave(th) : 0.6f;
                int band = 0; foreach (var (l, _) in lines) if (rho > l + 1e-4f) band++;
                var c = Color.Lerp(dark, light, 0.5f + 0.16f * (crest - 0.5f) * Mathf.Clamp01(rho * 2.5f) + 0.12f + (band % 2 == 0 ? 0.06f : -0.04f));
                c *= Mathf.Lerp(1.08f, 0.92f, rho);                     // the beak worn pale, the margin darker
                if (top) c *= 0.8f + 0.32f * Mathf.Clamp01(p.y / Mathf.Max(f.Top, 0.05f)); // the plump body lit on its crown, darker toward the margin
                c *= 0.94f + 0.12f * Hash01(p * 61f + at);
                if (!top) c *= 0.78f;
                c.a = 1f;
                return c;
            }

            bool lone = pose != BrachPose.Closed;
            bool open = pose == BrachPose.ValveInside;
            // a lone valve: the upper (outside up), or upside down as a dish (its inside up)
            var valveRot = open ? rot * Quaternion.Euler(0f, 0f, 180f) : rot;
            var valveOrigin = open ? origin + rot * Vector3.up * (f.Top * 0.75f * s) : origin;

            var ringsAll = new List<float> { 0f }; ringsAll.AddRange(rings);
            int Surface(bool top, IList<float> rr, int[,] idx)
            {
                var side = top ? Vector3.up : Vector3.down;
                for (int i = 0; i < rr.Count; i++)
                for (int j = 0; j <= cols; j++)
                {
                    if (i == 0 && j > 0) { idx[i, j] = idx[0, 0]; continue; }
                    float rho = rr[i], th = (j / (float)cols - 0.5f) * Mathf.PI;
                    var p = Point(rho, th, top);
                    float er = 0.02f, et = Mathf.PI / cols * 0.5f;
                    var dr = Point(Mathf.Min(rho + er, 1f), th, top) - Point(Mathf.Max(rho - er, 0f), th, top);
                    var dt = Point(Mathf.Max(rho, 0.05f), th + et, top) - Point(Mathf.Max(rho, 0.05f), th - et, top);
                    var n = Vector3.Cross(dr, dt).normalized;
                    if (i == 0) n = side;
                    if (Vector3.Dot(n, side) < 0f) n = -n;
                    Color c;
                    if (open)
                    {   // the inside: smooth and pale, the muscle scars darker near the beak, the outer shell's rim round it
                        float sx = Mathf.Sin(th) * rho, sz = Mathf.Cos(th) * rho;
                        bool scar = (sx * sx) / 0.03f + (sz - 0.3f) * (sz - 0.3f) / 0.04f < 1f;
                        c = rho > 0.93f ? light : inside * (scar ? 0.84f : 1f) * (0.95f + 0.08f * Hash01(p * 41f + at));
                        c.a = 1f;
                    }
                    else c = Colour(rho, th, top, p);
                    var nw = valveRot * (open ? -n : n);
                    idx[i, j] = b.AddVertex(valveOrigin + valveRot * p * s, nw, c);
                }
                var inside0 = valveOrigin + valveRot * new Vector3(0f, 0f, 0.5f) * s;
                for (int i = 0; i + 1 < rr.Count; i++)
                for (int j = 0; j < cols; j++)
                {
                    int a = idx[i, j], c1 = idx[i + 1, j], d = idx[i + 1, j + 1], e = idx[i, j + 1];
                    var mid = (b.Vertex(a) + b.Vertex(d)) * 0.5f;
                    var n = b.Normal(c1) + b.Normal(d);
                    var inner = mid - n.normalized * s; // a point behind the surface
                    if (i == 0) b.AddSharedTri(a, c1, d, inner);
                    else { b.AddSharedTri(a, c1, d, inner); b.AddSharedTri(a, d, e, inner); }
                }
                return rr.Count;
            }

            var topIdx = new int[ringsAll.Count, cols + 1];
            Surface(true, ringsAll, topIdx);
            int last = ringsAll.Count - 1;
            if (lone)
            {
                // the valve's thickness at its rim: a thin band down into the mud
                var rimLow = new int[cols + 1];
                var centre = Vector3.zero;
                for (int j = 0; j <= cols; j++) centre += b.Vertex(topIdx[last, j]) / (cols + 1);
                for (int j = 0; j <= cols; j++)
                {
                    var p = b.Vertex(topIdx[last, j]);
                    var outward = Vector3.ProjectOnPlane(p - centre, rot * Vector3.up).normalized;
                    rimLow[j] = b.AddVertex(p + rot * Vector3.down * (0.035f * s), outward, dark * 0.85f);
                }
                for (int j = 0; j < cols; j++)
                {
                    b.AddSharedTri(topIdx[last, j], rimLow[j], rimLow[j + 1], centre);
                    b.AddSharedTri(topIdx[last, j], rimLow[j + 1], topIdx[last, j + 1], centre);
                }
                if (!open) Hinge(true); // under the hinge, down to the mud
                return;
            }
            // the lower valve, coarser (mostly sunk in the mud)
            var low = new List<float> { 0f, 0.55f, 1f };
            if (detail > 0.5f) low.Insert(2, 0.85f);
            Surface(false, low, new int[low.Count, cols + 1]);
            Hinge(false);
            // the ventral beak, curving up behind the hinge over the interarea
            if (f.Beak > 0f)
            {
                var pTop = Point(0f, 0f, true); var pBot = Point(0f, 0f, false);
                float hw = Mathf.Min(f.Hinge, 0.3f) * 0.5f;
                Vector3 W(float x, float y, float z) => origin + rot * new Vector3(x, y, z) * s;
                var apex = W(0f, Mathf.Lerp(pBot.y, pTop.y, 0.9f), -f.Beak);
                var l = W(-hw, Mathf.Lerp(pBot.y, pTop.y, 0.3f), 0.01f);
                var r = W(hw, Mathf.Lerp(pBot.y, pTop.y, 0.3f), 0.01f);
                var tp = W(0f, pTop.y * 0.9f + pBot.y * 0.1f, 0.05f);
                var bt = W(0f, pBot.y, 0.03f);
                var c = Color.Lerp(dark, light, 0.55f);
                var centre = W(0f, (pTop.y + pBot.y) * 0.5f, 0.12f);
                b.AddTri(apex, l, tp, c, centre); b.AddTri(apex, tp, r, c, centre);
                b.AddTri(apex, r, bt, c * 0.8f, centre); b.AddTri(apex, bt, l, c * 0.8f, centre);
            }

            // the flat interareas along the hinge, beak out to the corners, between the upper valve
            // and the lower (or the plane of the commissure, under a lone valve)
            void Hinge(bool flat)
            {
                var inner = origin + rot * new Vector3(0f, 0f, 0.4f) * s;
                var face = Color.Lerp(dark, light, 0.35f);
                var nrm = rot * new Vector3(0f, 0.25f, -1f).normalized;
                foreach (int j in new[] { 0, cols })
                {
                    const int n = 5;
                    int prevT = -1, prevB = -1;
                    for (int k = 0; k <= n; k++)
                    {
                        float rho = k / (float)n, th = (j / (float)cols - 0.5f) * Mathf.PI;
                        int vt = b.AddVertex(origin + rot * Point(rho, th, true) * s, nrm, face);
                        int vb = b.AddVertex(origin + rot * Point(rho, th, false, flat) * s, nrm, face * 0.8f);
                        if (prevT >= 0) { b.AddSharedTri(prevT, vt, vb, inner); b.AddSharedTri(prevT, vb, prevB, inner); }
                        prevT = vt; prevB = vb;
                    }
                }
            }
        }

        // A chip of broken shell lying on the bottom: a small, irregular, slightly curved piece of a
        // valve, ribbed across, thicker at one end
        static void SeaShellChip(Builder b, System.Random rng, Vector3 at, float s, Color light, Color dark)
        {
            var rot = Quaternion.Euler(Range(rng, -15f, 15f), Range(rng, 0f, 360f), Range(rng, -15f, 15f));
            int corners = rng.Next(4, 7);
            float bend = Range(rng, 0.1f, 0.3f) * (rng.NextDouble() < 0.6 ? 1f : -1f), ribs = Range(rng, 2f, 4f);
            var tone = Color.Lerp(dark, light, Range(rng, 0.35f, 1f)) * Range(rng, 0.9f, 1.1f); tone.a = 1f;
            Vector3 P(float x, float z) => new(x, bend * (0.3f - x * x - z * z), z);
            int mid = b.AddVertex(at + rot * P(0f, 0f) * s, rot * Vector3.up, tone);
            var ring = new int[corners];
            float a0 = Range(rng, 0f, 6.3f);
            for (int k = 0; k < corners; k++)
            {
                float a = a0 + (k + Range(rng, -0.3f, 0.3f)) * Mathf.PI * 2f / corners, r = Range(rng, 0.35f, 0.6f);
                float x = Mathf.Sin(a) * r, z = Mathf.Cos(a) * r * 0.75f;
                var c = tone * (0.8f + 0.3f * (0.5f + 0.5f * Mathf.Cos(x * ribs * Mathf.PI * 2f))); c.a = 1f;
                ring[k] = b.AddVertex(at + rot * P(x, z) * s, rot * new Vector3(2f * bend * x, 1f, 2f * bend * z).normalized, c);
            }
            var below = at - rot * Vector3.up * s;
            for (int k = 0; k < corners; k++) b.AddSharedTri(mid, ring[k], ring[(k + 1) % corners], below);
        }

        // ---------- Shading ----------

        // The seabed's own tone, that a work's ground fades into at its edge (so it rises out of the
        // tile's floor instead of lying on it like a cut-out)
        static readonly Color SeaFloorTone = new(0.42f, 0.46f, 0.44f);

        // A ground colour `c` at height y, faded into the seabed's tone as it sinks to the floor (y 0)
        static Color SeaFade(Color c, float y, float over)
        {
            float t = 1f - Mathf.Clamp01(y / Mathf.Max(over, 1e-5f)); t = Mathf.Min(1f, t * t * 1.3f);
            var f = Color.Lerp(c, SeaFloorTone, t);
            f.a = c.a;
            return f;
        }

        // Light and shade baked into the vertex colours of everything added since `from`, as the map
        // shader casts no shadow into crevices: darker the deeper a point lies below what is round it
        // (between shells, at the foot of a coral head, down a burrow) and the more it faces down,
        // lighter on the tops of the highest parts. Alpha (the shader's flags) is kept.
        static void SeaShade(Builder b, int from, float size, float strength = 1f)
        {
            const int N = 64;
            float extent = 1.1f * size, cell = 2f * extent / N;
            var top = new float[N, N];
            for (int i = 0; i < N; i++) for (int j = 0; j < N; j++) top[i, j] = float.NegativeInfinity;
            (int, int) Cell(Vector3 v) => (Mathf.Clamp((int)((v.x + extent) / cell), 0, N - 1), Mathf.Clamp((int)((v.z + extent) / cell), 0, N - 1));
            for (int k = from; k < b.VertexCount; k++)
            {
                var v = b.Vertex(k); var (i, j) = Cell(v);
                if (v.y > top[i, j]) top[i, j] = v.y;
            }
            // the height of what stands round each cell: the mean of its neighbours' tops, near and farther out
            var near = new float[N, N]; var low = new float[N, N];
            for (int i = 0; i < N; i++)
            for (int j = 0; j < N; j++)
            {
                float sum = 0f, mn = float.PositiveInfinity; int n = 0;
                for (int di = -2; di <= 2; di++)
                for (int dj = -2; dj <= 2; dj++)
                {
                    int a = i + di, c = j + dj;
                    if (a < 0 || c < 0 || a >= N || c >= N || float.IsNegativeInfinity(top[a, c])) continue;
                    sum += top[a, c]; n++; mn = Mathf.Min(mn, top[a, c]);
                }
                near[i, j] = n > 0 ? sum / n : 0f;
                low[i, j] = n > 0 ? mn : 0f;
            }
            float depth = 0.05f * size;
            for (int k = from; k < b.VertexCount; k++)
            {
                var v = b.Vertex(k); var n = b.Normal(k); var (i, j) = Cell(v);
                float occ = Mathf.Clamp01((near[i, j] - v.y) / depth);             // below its surroundings
                float rise = Mathf.Clamp01((v.y - low[i, j]) / depth);              // up off the local floor
                float shade = (1f - 0.42f * strength * occ * occ * (3f - 2f * occ))
                            * Mathf.Lerp(1f - 0.3f * strength, 1f, 0.5f + 0.5f * n.y)  // facing down
                            * (1f + 0.1f * strength * rise * Mathf.Clamp01(n.y));    // lit tops
                var c = b.VertexColor(k);
                b.SetVertexColor(k, new Color(c.r * shade, c.g * shade, c.b * shade, c.a));
            }
        }

        // Spreads a finished work over most of its tile: everything added since `from` scaled up
        // about the tile's middle (heights with it, so nothing is squashed) until its farthest part
        // is `reach` of the tile's radius out, at most `most` times. A reef or bank then fills its
        // tile with outliers toward the edges, instead of sitting in it as a patch. Returns the scale.
        static float SeaSpread(Builder b, int from, float size, float reach = 0.84f, float most = 1.4f)
        {
            float far = 1e-4f;
            for (int k = from; k < b.VertexCount; k++) // what shows: above the tile's floor
            {
                var v = b.Vertex(k);
                if (v.y > 0.004f * size) far = Mathf.Max(far, new Vector2(v.x, v.z).magnitude);
            }
            float g = Mathf.Clamp(reach * size / far, 1f, most);
            for (int k = from; k < b.VertexCount; k++) b.SetVertex(k, b.Vertex(k) * g, b.Normal(k));
            return g;
        }

        // Colour varying gently from place to place over a work (each colony, clump or patch a little
        // warmer or cooler, lighter or darker than the next), for everything added since `from`
        static void SeaVary(Builder b, int from, float size, float amount = 0.1f)
        {
            for (int k = from; k < b.VertexCount; k++)
            {
                var v = b.Vertex(k) / size * 9f;
                float t = BankNoise(v.x + 3.1f, v.z - 1.7f, 501) - 0.5f, w = BankNoise(v.z * 0.8f - 4f, v.x * 0.8f + 2f, 733) - 0.5f;
                var c = b.VertexColor(k);
                float l = 1f + amount * 1.6f * t;
                b.SetVertexColor(k, new Color(c.r * l * (1f + amount * w), c.g * l, c.b * l * (1f - amount * w), c.a));
            }
        }

        // A finished seabed work: spread over its tile, varied in colour and shaded (SeaShade)
        static void SeaFinish(Builder b, float size)
        {
            float g = SeaSpread(b, 0, size);
            SeaVary(b, 0, size * g);
            SeaShade(b, 0, size * g);
        }
    }
}
