using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Landform tiles: mesas, canyons, white chalk cliffs, salt lakes and Danxia rainbow
    // hills (karst: KarstMeshes.cs). Most are a height field over the hex (a triangular lattice, flat-shaded and
    // painted by height and slope) raised above the tile's own ground; where it stands above the
    // ground at the hex rim, a wall drops down to the ground (or the sea). Built per tile (unique),
    // so they follow its slopes.
    public static partial class MapFeatureMeshes
    {
        static readonly Color MesaCap     = Muted(new Color(0.46f, 0.30f, 0.22f));
        static readonly Color RedRock     = Muted(new Color(0.66f, 0.34f, 0.22f));
        static readonly Color OrangeRock  = Muted(new Color(0.78f, 0.50f, 0.30f));
        static readonly Color CreamRock   = Muted(new Color(0.84f, 0.74f, 0.58f));
        static readonly Color Scree       = Muted(new Color(0.74f, 0.52f, 0.36f));
        static readonly Color ChalkWhite  = new(0.93f, 0.92f, 0.87f);
        static readonly Color Flint       = new(0.62f, 0.62f, 0.60f);
        static readonly Color Downland    = new(0.44f, 0.56f, 0.28f);
        static readonly Color SaltWhite   = new(0.93f, 0.92f, 0.90f);
        static readonly Color BrinePink   = new(0.90f, 0.52f, 0.62f);
        static readonly Color BrineTeal   = new(0.42f, 0.72f, 0.74f);
        static readonly Color GorgeRiver  = new(0.26f, 0.50f, 0.56f);
        static readonly Color[] DanxiaBands = System.Array.ConvertAll(new Color[]
        {
            new(0.74f, 0.30f, 0.22f), new(0.86f, 0.56f, 0.30f), new(0.90f, 0.80f, 0.56f), new(0.82f, 0.46f, 0.40f),
            new(0.92f, 0.70f, 0.36f), new(0.62f, 0.36f, 0.40f), new(0.80f, 0.40f, 0.26f), new(0.88f, 0.86f, 0.70f),
        }, c => Muted(c));

        // Red-rock landforms (Danxia, mesas, canyons) were too saturated: their colours are pulled
        // this far toward grey of the same brightness
        const float RockMuting = 0.4f;
        static Color Muted(Color c)
        {
            float grey = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f;
            return Color.Lerp(c, new Color(grey, grey, grey, c.a), RockMuting);
        }

        // Height field over the hex. height(p) is metres above the ground at p; ground(p) the
        // tile's surface height; paint(point, height above ground, normal) the facet's colour.
        // wallBottom(p) is how far down rim walls go (defaults to the ground).
        // band(vertex, height above ground) gives a vertex's band coordinate for facets that paint
        // returns with alpha 0 (their rgb is then only shading): the shader colours them per pixel,
        // so stripes follow smooth lines instead of the triangles. bandPalette: 1 Danxia, 2 strata.
        static void AddHeightField(Builder b, float size, int n, System.Func<Vector2, float> height, System.Func<Vector2, float> ground,
                                   System.Func<Vector3, float, Vector3, Color> paint, System.Func<Vector2, float> wallBottom = null,
                                   System.Func<Vector3, float, float> band = null, float bandPalette = 0f)
        {
            SetBandPalettes();
            float R = size * 0.985f;
            var e1 = new Vector2(0f, 1f) * R / n;
            var e2 = new Vector2(0.8660254f, 0.5f) * R / n;
            int span = 2 * n + 1;
            var pos = new Vector3[span, span];
            var hgt = new float[span, span];
            bool In(int i, int j) => Mathf.Abs(i) <= n && Mathf.Abs(j) <= n && Mathf.Abs(i + j) <= n;
            for (int i = -n; i <= n; i++)
            for (int j = -n; j <= n; j++)
            {
                if (!In(i, j)) continue;
                var p = e1 * i + e2 * j;
                float h = Mathf.Max(0f, height(p));
                hgt[i + n, j + n] = h;
                pos[i + n, j + n] = new Vector3(p.x, ground(p) + h, p.y);
            }
            void Tri(int ai, int aj, int bi, int bj, int ci, int cj)
            {
                float ha = hgt[ai + n, aj + n], hb = hgt[bi + n, bj + n], hc = hgt[ci + n, cj + n];
                float flat = 0.004f * size; // the foot of the landform: let the shared ground show instead
                if (ha < flat && hb < flat && hc < flat) return; // the tile's own ground shows
                Vector3 a = pos[ai + n, aj + n], bb = pos[bi + n, bj + n], c = pos[ci + n, cj + n];
                var m = (a + bb + c) / 3f;
                var nrm = Vector3.Cross(bb - a, c - a).normalized;
                if (nrm.y < 0f) nrm = -nrm;
                var col = paint(m, (ha + hb + hc) / 3f, nrm);
                bool banded = band != null && col.a < 0.5f;
                col.a = 1f;
                b.AddTri(a, bb, c, col, m - nrm);
                if (banded)
                    for (int v = b.VertexCount - 3; v < b.VertexCount; v++)
                    {
                        var p = b.Vertex(v);
                        b.SetBand(v, band(p, p.y - ground(new Vector2(p.x, p.z))), bandPalette);
                    }
            }
            for (int i = -n; i < n; i++)
            for (int j = -n; j < n; j++)
            {
                if (In(i, j) && In(i + 1, j) && In(i, j + 1)) Tri(i, j, i + 1, j, i, j + 1);
                if (In(i + 1, j) && In(i + 1, j + 1) && In(i, j + 1)) Tri(i + 1, j, i + 1, j + 1, i, j + 1);
            }
            // walls round the rim wherever the field stands above the ground
            var rim = new List<(int, int)>();
            for (int k = 0; k < 6; k++)
            {
                // walk the rim edge by edge: corners at n·e1, n·e2, n·(e2 - e1), -n·e1, -n·e2, n·(e1 - e2)
                (int, int) c0 = Corner(k, n), c1 = Corner(k + 1, n);
                for (int s = 0; s < n; s++)
                    rim.Add((c0.Item1 + (c1.Item1 - c0.Item1) * s / n, c0.Item2 + (c1.Item2 - c0.Item2) * s / n));
            }
            for (int k = 0; k < rim.Count; k++)
            {
                var (ai, aj) = rim[k];
                var (bi, bj) = rim[(k + 1) % rim.Count];
                float ha = hgt[ai + n, aj + n], hb = hgt[bi + n, bj + n];
                if (ha < 1e-4f && hb < 1e-4f) continue;
                Vector3 a = pos[ai + n, aj + n], c = pos[bi + n, bj + n];
                var pa = new Vector2(a.x, a.z); var pc = new Vector2(c.x, c.z);
                float ya = (wallBottom ?? ground)(pa) - 0.02f * size, yc = (wallBottom ?? ground)(pc) - 0.02f * size;
                var da = new Vector3(a.x, ya, a.z); var dc = new Vector3(c.x, yc, c.z);
                var mid = (a + c + da + dc) / 4f;
                var outward = new Vector3(mid.x, 0f, mid.z).normalized;
                b.AddQuad(a, c, dc, da, paint(mid, (ha + hb) * 0.25f, outward), mid - outward);
            }
        }

        static (int, int) Corner(int k, int n) => (k % 6) switch
        {
            0 => (n, 0), 1 => (0, n), 2 => (-n, n), 3 => (-n, 0), 4 => (0, -n), _ => (n, -n),
        };

        static float Hash01(float x, float y, float seed) => Mathf.PerlinNoise(x * 3.1f + seed, y * 3.1f - seed * 0.7f);

        // Smooth 0..1 step that is flat on both sides (terrace risers)
        static float Terrace(float s, int steps)
        {
            s = Mathf.Clamp01(s) * steps;
            int k = Mathf.Min((int)s, steps - 1);
            float f = s - k;
            return (k + Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.4f, 1f, f))) / steps; // a softer riser
        }

        // Band palettes for MapFeature.shader (Danxia: A, sedimentary strata: B). Set on every build
        // (cheap) so they survive a domain reload.
        static readonly Color[] StrataBands = { RedRock, OrangeRock, CreamRock, OrangeRock, RedRock * 0.9f };
        static void SetBandPalettes()
        {
            static Vector4[] Pad(Color[] c) { var v = new Vector4[8]; for (int i = 0; i < 8; i++) v[i] = c[Mathf.Min(i, c.Length - 1)]; return v; }
            Shader.SetGlobalVectorArray("_NHBandsA", Pad(DanxiaBands));
            Shader.SetGlobalVectorArray("_NHBandsB", Pad(StrataBands));
            Shader.SetGlobalVector("_NHBandCounts", new Vector4(DanxiaBands.Length, StrataBands.Length, 0f, 0f));
        }

        // Shading-only colour for a banded facet (alpha 0 = take the band colour per pixel)
        static Color Banded(float shade) => new(shade, shade, shade, 0f);

        // Band coordinate of sedimentary strata at a point: by height, with a little wobble
        static float StrataBand(Vector3 p, float size, float wobbleScale) =>
            p.y / size * 28f + Mathf.PerlinNoise(p.x * wobbleScale, p.z * wobbleScale) * 0.5f;

        // Banded sedimentary rock, by height: red, orange and cream layers
        static Color Strata(float y, float size, float seed, float wobble)
        {
            float band = y / size * 28f + wobble;
            int k = Mathf.FloorToInt(band);
            var palette = new[] { RedRock, OrangeRock, CreamRock, OrangeRock, RedRock * 0.9f };
            return palette[((k % palette.Length) + palette.Length) % palette.Length];
        }

        // ---- Canyon: a layered plateau cut by a gorge that steps down in cliff bands to the river
        //      at the bottom. riverLines: the tile's river channels (HexGrid.RiverCenterlines), so the
        //      gorge follows the river the map draws and it runs on into the neighbouring tiles'
        //      rivers; the water itself is the river system's. Without them, a dry gorge crosses
        //      the tile from one edge to another.

        // fades a field out toward the hex rim, so it meets the neighbours at ground level
        static float RimFade(Vector2 p, float size)
        {
            float a = size * 0.8660254f;
            float d = 0f;
            for (int e = 0; e < 3; e++)
            {
                float ang = (60f * e + 30f) * Mathf.Deg2Rad;
                d = Mathf.Max(d, Mathf.Abs(p.x * Mathf.Sin(ang) + p.y * Mathf.Cos(ang)));
            }
            // settles into the ground well before the tile's edge, so the neighbours' ground runs on
            // to its foot without a seam
            return 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a * 0.62f, a * 0.92f, d));
        }

        public static Mesh CreateCanyon(System.Random rng, float size, System.Func<Vector2, float> ground,
                                        IReadOnlyList<List<Vector2>> riverLines = null, float riverHalfWidth = 0f)
        {
            var b = new Builder();
            float seed = Range(rng, 0f, 100f);
            float a = size * 0.8660254f;
            var lines = new List<List<Vector2>>();
            if (riverLines != null) foreach (var l in riverLines) if (l != null && l.Count >= 2) lines.Add(l);
            if (lines.Count == 0)
            {
                int eIn = rng.Next(6), eOut = (eIn + 3 + rng.Next(-1, 2) + 6) % 6;
                Vector2 Edge(int e) { float ang = (60f * e + 30f) * Mathf.Deg2Rad; return new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * a * 1.02f; }
                var p0 = Edge(eIn); var p1 = Edge(eOut);
                var sd = new Vector2((p1 - p0).y, -(p1 - p0).x).normalized;
                float wig = Range(rng, 0.12f, 0.2f) * size, phase = Range(rng, 0f, 6f);
                var line = new List<Vector2>();
                for (int k = 0; k <= 24; k++)
                {
                    float t = k / 24f;
                    line.Add(Vector2.Lerp(p0, p1, t) + sd * Mathf.Sin(t * Mathf.PI * 2.2f + phase) * wig * Mathf.Sin(t * Mathf.PI));
                }
                lines.Add(line);
            }
            float Dist(Vector2 p)
            {
                float best = float.MaxValue;
                foreach (var line in lines)
                for (int k = 0; k + 1 < line.Count; k++)
                {
                    var ab = line[k + 1] - line[k];
                    float t = ab.sqrMagnitude > 1e-10f ? Mathf.Clamp01(Vector2.Dot(p - line[k], ab) / ab.sqrMagnitude) : 0f;
                    best = Mathf.Min(best, (p - (line[k] + ab * t)).magnitude);
                }
                return best;
            }

            float H     = size * Range(rng, 0.24f, 0.32f);
            float floor = Mathf.Max(0.045f * size, riverHalfWidth * 1.8f); // the gorge floor holds the river with a little beach
            float reach = Range(rng, 0.26f, 0.34f) * size;                 // how far the gorge opens out at the top
            // Jagged rims and side gullies: noise in the distance to the river (a fine ridged part
            // cuts gullies into the walls)
            float Rough(Vector2 p)
            {
                float n1 = Mathf.PerlinNoise(seed + p.x / size * 4.5f, seed + p.y / size * 4.5f) - 0.5f;
                float n2 = 1f - Mathf.Abs(Mathf.PerlinNoise(seed * 1.7f + p.x / size * 13f, seed * 0.6f + p.y / size * 13f) * 2f - 1f);
                return n1 * 0.08f * size - n2 * n2 * 0.035f * size;
            }
            // The plateau steps down in cliff bands toward the gorge and, round the tile's edge, to the
            // land outside, instead of melting into a dome
            float Height(Vector2 p)
            {
                float d     = Dist(p) + Rough(p);
                float gorge = Mathf.Clamp01((d - floor) / reach);
                float rim   = RimFade(p, size);
                return H * Terrace(Mathf.Min(gorge, rim), 3);
            }
            AddHeightField(b, size, 54, Height, ground, (m, h, nrm) =>
            {
                if (nrm.y > 0.85f && h > H * 0.9f) return Shade(rng, Scree * 0.95f, 0.05f);   // the rim and plateau top
                if (nrm.y > 0.8f) return Shade(rng, Scree, 0.06f);                            // terrace treads
                return Banded(Range(rng, 0.94f, 1.05f));                                      // layered walls, per pixel
            }, band: (p, h) => StrataBand(p, size, 3f), bandPalette: 2f);

            // Fallen rock at the feet of the cliffs, and a few dry shrubs on the plateau and ledges
            Vector3 On(Vector2 p) => new(p.x, ground(p) + Height(p), p.y);
            for (int i = 0; i < 40; i++)
            {
                var p = new Vector2(Range(rng, -a, a), Range(rng, -a, a));
                float d = Dist(p);
                if (d < floor * 1.05f || d > floor + reach * 1.1f || RimFade(p, size) < 0.5f) continue;
                AddRock(b, rng, On(p), size * Range(rng, 0.01f, 0.024f), Scree * Range(rng, 0.75f, 0.95f));
            }
            for (int i = 0; i < 24; i++)
            {
                var p = new Vector2(Range(rng, -a, a), Range(rng, -a, a));
                if (Dist(p) < floor + reach * 0.5f || RimFade(p, size) < 0.6f || rng.NextDouble() < 0.5) continue;
                AddBlob(b, rng, On(p) + Vector3.up * 0.006f * size, size * Range(rng, 0.012f, 0.022f), 0.7f, 0, Shade(rng, DryShrub, 0.1f));
            }

            // a dry gorge (no river given) still has its stream at the bottom
            if (riverLines == null || riverLines.Count == 0)
                foreach (var line in lines)
                for (int k = 0; k + 1 < line.Count; k++)
                {
                    Vector2 q0 = line[k], q1 = line[k + 1];
                    var sd = new Vector2((q1 - q0).y, -(q1 - q0).x).normalized * 0.028f * size;
                    Vector3 V(Vector2 q) => new(q.x, ground(q) + 0.004f * size, q.y);
                    b.AddQuad(V(q0 + sd), V(q1 + sd), V(q1 - sd), V(q0 - sd), Shade(rng, GorgeRiver, 0.04f), V((q0 + q1) * 0.5f) - Vector3.up);
                }
            return b.ToMesh("Canyon");
        }

        static readonly Color DryShrub = new(0.42f, 0.44f, 0.26f);

        // ---- White cliffs, after Dover: gently rolling green downland ending in sheer white chalk
        //      faces, fluted with gullies and banded with thin dark flint; the line of the cliffs
        //      bends into bays and round headlands and is notched where dry valleys reach it. At the
        //      foot a strip of shingle with fallen blocks, then the milky turquoise of chalk-laden
        //      shallows. Built on a polar grid round the tile's centre, so the clifftop is one crisp
        //      edge (a lattice would zigzag); the cliffs run down into the corners where the coast
        //      meets land, and the downs fade into the ground inland.

        public static Mesh CreateWhiteCliffs(System.Random rng, float size, bool[] seaEdges, float seaY, System.Func<Vector2, float> ground)
        {
            var b = new Builder();
            float a = size * 0.8660254f;
            float H = size * Range(rng, 0.24f, 0.29f);
            float seed = Range(rng, 0f, 100f);
            var sea = new bool[6];
            bool any = false;
            for (int e = 0; e < 6; e++) any |= sea[e] = seaEdges != null && e < seaEdges.Length && seaEdges[e];
            if (!any) sea[3] = true; // (no sea next to it: face south, as the encyclopedia shows it)

            Color chalk = ChalkWhite * 1.04f, flint = Flint * 0.62f, talus = new(0.84f, 0.84f, 0.80f);
            Color grass = Downland, grassDry = new(0.56f, 0.60f, 0.34f), drape = Downland * 0.85f;
            Color shingle = new(0.70f, 0.68f, 0.62f), shallows = new(0.56f, 0.82f, 0.78f);

            const int N = 120; // columns round the centre (3° each)
            const float step = 360f / N;
            // rings of the downland out to the cliff edge, fewer points round the inner ones so the
            // triangles stay about as wide as they are long (no starburst round the centre)
            var radii  = new[] { 0f, 0.22f, 0.44f, 0.62f, 0.78f, 0.92f, 1f };
            var counts = new[] { 1, 15, 30, 60, N, N, N };
            int last = radii.Length - 1;
            static Vector2 Dir(float deg) => new(Mathf.Sin(deg * Mathf.Deg2Rad), Mathf.Cos(deg * Mathf.Deg2Rad));
            int EdgeAt(float deg) => Mathf.Min(5, Mathf.FloorToInt(Mathf.Repeat(deg, 360f) / 60f));
            float Rim(float deg) => 0.985f * a / Mathf.Cos((Mathf.Repeat(deg, 360f) - (60f * EdgeAt(deg) + 30f)) * Mathf.Deg2Rad);
            float De(Vector2 p, int e) => a - Vector2.Dot(p, Dir(60f * e + 30f)); // distance in from edge e's line

            // The downs: rising toward the sea in a gently rolling plateau behind the cliffs, sinking
            // into the ground inland and toward the land at either end of the coast
            float Seaward(Vector2 p)
            {
                float notS = 1f, l = 1f; // (a smooth union over the sea edges: no crease where two meet)
                for (int e = 0; e < 6; e++)
                    if (sea[e]) notS *= Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.3f * a, 1.35f * a, De(p, e)));
                    else        l = Mathf.Min(l, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0f, 0.6f * a, De(p, e))));
                return (1f - notS) * l;
            }
            // Which columns face the sea, and how far each column boundary is from where the coast
            // meets land (the cliffs run into the tile's corner there)
            var colSea = new bool[N];
            for (int c = 0; c < N; c++) colSea[c] = sea[EdgeAt((c + 0.5f) * step)];
            var turns = new List<int>();
            for (int i = 0; i < N; i++) if (colSea[(i + N - 1) % N] != colSea[i]) turns.Add(i);
            var bSea = new bool[N];
            var w = new float[N];  // 1 at a turn to land: the cliff line meets the rim
            var rc = new float[N]; // radius of the cliff edge (the rim where there is no cliff)
            var rcBase = new float[N]; // the same without the fluting, for the rings inside
            for (int i = 0; i < N; i++)
            {
                float deg = i * step;
                bSea[i] = colSea[(i + N - 1) % N] || colSea[i];
                float near = 999f;
                foreach (int t in turns) { int d = Mathf.Abs(i - t); near = Mathf.Min(near, Mathf.Min(d, N - d) * step); }
                w[i] = 1f - Mathf.SmoothStep(0f, 1f, near / 20f);
                if (!bSea[i]) { rc[i] = rcBase[i] = Rim(deg); continue; }
                // bays and headlands, buttresses, and the vertical fluting: the boundaries stand
                // irregularly in and out, with now and then a deeper gully
                float k = 0.845f + 0.15f * (Mathf.PerlinNoise(seed + deg / 360f * 5f, seed * 0.3f) - 0.5f)
                                 + 0.06f * (Mathf.PerlinNoise(seed * 1.9f + deg / 360f * 22f, 0.5f) - 0.5f);
                float flute = ((i % 2 == 0 ? 0.4f : -0.4f) + 1.6f * (Mathf.PerlinNoise(seed * 3f + i * 0.9f, 0.2f) - 0.5f)) * 0.006f * size;
                if (rng.NextDouble() < 0.12) flute -= 0.008f * size;
                float tall = Seaward(Dir(deg) * Rim(deg) * k); // (none where the cliff dwindles: it would saw the slope)
                flute *= tall * tall;
                rc[i]     = Mathf.Lerp(Rim(deg) * k + flute, Rim(deg), w[i]);
                rcBase[i] = Mathf.Lerp(Rim(deg) * k, Rim(deg), w[i]);
            }

            // Dry valleys running down to the cliffs, notching the clifftop
            var valleys = new List<(Vector2 dir, float reach, float depth, float width)>();
            int seaCols = 0; foreach (bool s in colSea) if (s) seaCols++;
            for (int v = 0, tries = 0; v < seaCols / 22 && tries < 40; tries++)
            {
                int i = rng.Next(N);
                if (!colSea[i] || w[i] > 0.05f) continue;
                valleys.Add((Dir(i * step), rc[i], Range(rng, 0.3f, 0.42f), Range(rng, 0.08f, 0.12f) * size));
                v++;
            }

            float Valley(Vector2 p)
            {
                float v = 1f;
                foreach (var (d, reach, depth, width) in valleys)
                {
                    float along = Vector2.Dot(p, d);
                    if (along <= 0f) continue;
                    float perp = Mathf.Abs(p.x * d.y - p.y * d.x) / width;
                    v *= 1f - depth * Mathf.Exp(-perp * perp) * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.5f, 1f, along / reach));
                }
                return v;
            }
            float Roll(Vector2 p) => 0.88f + 0.16f * Mathf.PerlinNoise(seed + p.x / size * 2.4f, seed + p.y / size * 2.4f);
            // lip: how far the ground rounds off over the cliff edge. Where the downs die away they
            // sink just under the ground, so they meet it along a smooth line, not the grid's steps.
            float Top(Vector2 p, float lip)
            {
                float g = ground(p), s = Seaward(p);
                return (1f - s) * (g - 0.006f * size) + s * Mathf.Max(g, H * Roll(p) * Valley(p) - lip);
            }

            var ring  = new Vector3[radii.Length][];
            var ringH = new float[radii.Length][];
            for (int j = 0; j < radii.Length; j++)
            {
                int n = counts[j];
                ring[j] = new Vector3[n]; ringH[j] = new float[n];
                for (int k = 0; k < n; k++)
                {
                    int i = k * (N / n);
                    var p = Dir(i * step) * radii[j] * (j == last ? rc[i] : rcBase[i]);
                    float lip = bSea[i] ? (1f - w[i]) * (j == last ? 0.014f : j == last - 1 ? 0.004f : 0f) * size : 0f;
                    float y = Top(p, lip);
                    ring[j][k] = new Vector3(p.x, y, p.y);
                    ringH[j][k] = y - ground(p);
                }
            }

            // the downland top (where it stands above the tile's own ground)
            void TopTri(int ja, int ka, int jb, int kb, int jc, int kc)
            {
                float under = -0.001f * size; // (wholly under the ground)
                if (ringH[ja][ka] < under && ringH[jb][kb] < under && ringH[jc][kc] < under) return;
                Vector3 p0 = ring[ja][ka], p1 = ring[jb][kb], p2 = ring[jc][kc];
                var m = (p0 + p1 + p2) / 3f;
                float dry = Mathf.PerlinNoise(seed * 1.3f + m.x / size * 5f, seed * 0.4f + m.z / size * 5f);
                b.AddTri(p0, p1, p2, Shade(rng, Color.Lerp(grass, grassDry, Mathf.Clamp01(dry * 1.4f - 0.55f)), 0.015f), m - Vector3.up * size);
            }
            for (int j = 0; j < last; j++)
            {
                int n0 = counts[j], n1 = counts[j + 1], ratio = n1 / n0, half = ratio / 2;
                if (n0 == 1) { for (int q = 0; q < n1; q++) TopTri(0, 0, 1, q, 1, (q + 1) % n1); continue; }
                for (int k = 0; k < n0; k++)
                {
                    // each segment of the inner ring fans out to the `ratio` segments outside it
                    int kn = (k + 1) % n0, o = k * ratio;
                    if (ratio == 1 && k % 2 == 1) // (quads split alternately, so slopes don't come out sawtoothed)
                    {
                        TopTri(j, k, j + 1, o, j + 1, (o + 1) % n1);
                        TopTri(j, k, j + 1, (o + 1) % n1, j, kn);
                        continue;
                    }
                    for (int q = 0; q < half; q++) TopTri(j, k, j + 1, o + q, j + 1, o + q + 1);
                    TopTri(j, k, j + 1, (o + half) % n1, j, kn);
                    for (int q = half; q < ratio; q++) TopTri(j, kn, j + 1, o + q, j + 1, (o + q + 1) % n1);
                }
            }

            // The chalk faces: each column from the clifftop down through the grass draped over the lip,
            // two thin flint bands (level, as the beds lie) and a short apron of fallen chalk at the foot
            float refFoot = 0f; int footCount = 0;
            for (int i = 0; i < N; i++) if (bSea[i] && w[i] < 0.5f) { refFoot += ground(Dir(i * step) * rc[i]); footCount++; }
            refFoot = footCount > 0 ? refFoot / footCount : 0f;
            float[] outset = { 0f, 0.001f, 0.002f, 0.002f, 0.003f, 0.003f, 0.004f, 0.028f };
            Vector3[] Levels(int i)
            {
                float deg = i * step;
                var d = Dir(deg);
                float rim = Rim(deg), top = ring[last][i].y;
                float foot = ground(d * Mathf.Min(rc[i] + 0.028f * size, rim)) - 0.01f * size;
                float h = Mathf.Max(0f, top - foot);
                float wob = (Mathf.PerlinNoise(seed * 0.7f + deg / 360f * 8f, 3.3f) - 0.5f) * 0.012f * size;
                var y = new float[8];
                // the grass's lip: a thin crisp edge, here and there hanging down in a tongue
                float drapeDepth = Mathf.Max(0.003f, 0.032f * (Mathf.PerlinNoise(seed * 2.1f + deg / 360f * 16f, 1.7f) * 1.8f - 0.75f)) * size;
                y[0] = top; y[1] = top - Mathf.Min(drapeDepth * (1f - w[i]) + 0.001f * size, 0.3f * h);
                y[2] = refFoot + 0.6f * H + wob; y[3] = y[2] - 0.0045f * size;
                y[4] = refFoot + 0.34f * H + wob; y[5] = y[4] - 0.0045f * size;
                y[6] = foot + 0.12f * h; y[7] = foot;
                for (int k = 2; k <= 5; k++) y[k] = Mathf.Max(Mathf.Min(y[k], y[k - 1]), y[6]);
                y[6] = Mathf.Min(y[6], y[5]);
                var v = new Vector3[8];
                for (int k = 0; k < 8; k++)
                {
                    var q = d * Mathf.Min(rc[i] + outset[k] * size, rim);
                    v[k] = new Vector3(q.x, y[k], q.y);
                }
                return v;
            }
            var levels = new Vector3[N][];
            for (int i = 0; i < N; i++) if (bSea[i]) levels[i] = Levels(i);
            for (int c = 0; c < N; c++)
            {
                if (!colSea[c]) continue;
                int i0 = c, i1 = (c + 1) % N;
                Vector3[] l0 = levels[i0], l1 = levels[i1];
                var mid = Dir((c + 0.5f) * step) * (0.5f * (rc[i0] + rc[i1]) - 0.2f * size);
                var inside = new Vector3(mid.x, 0.5f * (l0[0].y + l0[7].y), mid.y);
                float tone = Range(rng, 0.96f, 1.03f);
                for (int k = 0; k < 7; k++)
                {
                    if (l0[k].y - l0[k + 1].y < 1e-4f && l1[k].y - l1[k + 1].y < 1e-4f) continue;
                    Color col = k switch
                    {
                        0 => Shade(rng, drape, 0.05f),
                        2 or 4 => rng.NextDouble() < 0.25 ? chalk * tone * 0.97f : Shade(rng, flint, 0.08f), // nodules in broken lines
                        6 => Shade(rng, talus, 0.03f),
                        _ => Shade(rng, chalk * tone, 0.02f),
                    };
                    b.AddQuad(l0[k], l1[k], l1[k + 1], l0[k + 1], col, inside);
                }
            }

            // Shingle at the foot, then the milky shallows out to the tile's edge
            Vector3 Shore(int i, float r)
            {
                var q = Dir(i * step) * Mathf.Min(r, Rim(i * step));
                return new Vector3(q.x, Mathf.Max(ground(q), seaY) + 0.002f * size, q.y);
            }
            for (int c = 0; c < N; c++)
            {
                if (!colSea[c]) continue;
                int i0 = c, i1 = (c + 1) % N;
                float[] at = { 0.026f * size, 0.065f * size, 99f };
                for (int s = 0; s < 2; s++)
                {
                    Vector3 a0 = Shore(i0, rc[i0] + at[s]), a1 = Shore(i1, rc[i1] + at[s]);
                    Vector3 c0 = Shore(i0, rc[i0] + at[s + 1]), c1 = Shore(i1, rc[i1] + at[s + 1]);
                    if ((c0 - a0).sqrMagnitude < 1e-8f && (c1 - a1).sqrMagnitude < 1e-8f) continue;
                    var m = (a0 + a1 + c0 + c1) / 4f;
                    b.AddQuad(a0, a1, c1, c0, Shade(rng, s == 0 ? shingle : shallows, 0.04f), m - Vector3.up * size);
                }
                // fallen chalk blocks on the shingle and in the shallows
                float rim = Rim((c + 0.5f) * step), r0 = 0.5f * (rc[i0] + rc[i1]);
                if (w[i0] < 0.3f && rng.NextDouble() < 0.14)
                {
                    float rad = size * Range(rng, 0.014f, 0.028f);
                    float r = Mathf.Min(r0 + Range(rng, 0.035f, 0.08f) * size, rim - rad * 1.2f);
                    var q = Dir((c + Range(rng, 0.2f, 0.8f)) * step) * r;
                    if (r > r0 + rad * 0.5f)
                        AddRock(b, rng, new Vector3(q.x, Mathf.Max(ground(q), seaY), q.y), rad, chalk * 0.95f);
                }
            }
            return b.ToMesh("WhiteCliffs");
        }

        // ---- Salt lake: a glaring white salt pan crazed into polygons, a shallow pool of brine in
        //      the middle (pink with salt-loving microbes, or milky turquoise) and crusted islets

        public static Mesh CreateSaltLake(System.Random rng, float size, bool pink, System.Func<Vector2, float> ground)
        {
            var b = new Builder();
            float a = size * 0.8660254f;
            Vector3 On(Vector2 p, float lift) => new(p.x, ground(p) + lift * size, p.y);
            // (the salt pan round it is the tile's ground: the SaltFlat surface, see HexGrid.SetGroundLook)
            // the brine pool, its shore shading from salt-white into the brine so it has no hard rim
            var brine = pink ? BrinePink : BrineTeal;
            var mid = On(new Vector2(Range(rng, -0.08f, 0.08f), Range(rng, -0.08f, 0.08f)) * size, 0.003f);
            float rot = Range(rng, 0f, 360f), seed = Range(rng, 0f, 100f);
            const int steps = 9, sides = 28;
            for (int k = 0; k < steps; k++)
            {
                float t = k / (float)(steps - 1);                       // 0 at the shore, 1 in the middle
                float r = size * Mathf.Lerp(0.4f, 0.12f, t);
                var col = t < 0.3f ? Color.Lerp(SaltWhite * 0.97f, brine, t / 0.3f)
                                   : Color.Lerp(brine, brine * (pink ? new Color(0.92f, 0.8f, 0.88f) : new Color(0.82f, 0.92f, 0.95f)), (t - 0.3f) / 0.7f);
                var c = mid + Vector3.up * 0.0006f * size * k;
                for (int i = 0; i < sides; i++)
                {
                    float a0 = (rot + i * 360f / sides) * Mathf.Deg2Rad, a1 = (rot + (i + 1) * 360f / sides) * Mathf.Deg2Rad;
                    float w0 = 1f + 0.18f * (Mathf.PerlinNoise(seed + Mathf.Cos(a0) * 1.5f, seed + Mathf.Sin(a0) * 1.5f) - 0.5f);
                    float w1 = 1f + 0.18f * (Mathf.PerlinNoise(seed + Mathf.Cos(a1) * 1.5f, seed + Mathf.Sin(a1) * 1.5f) - 0.5f);
                    b.AddTri(c, c + new Vector3(Mathf.Sin(a0), 0f, Mathf.Cos(a0)) * r * w0, c + new Vector3(Mathf.Sin(a1), 0f, Mathf.Cos(a1)) * r * w1,
                             col, c - Vector3.up);
                }
            }
            // salt islets and crust ridges in the pool
            for (int i = rng.Next(3, 6); i > 0; i--)
            {
                float ang = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.05f, 0.28f) * size;
                AddBlob(b, rng, mid + new Vector3(Mathf.Sin(ang) * d, 0.002f * size, Mathf.Cos(ang) * d), size * Range(rng, 0.012f, 0.03f), 0.25f, 0, SaltWhite);
            }
            return b.ToMesh(pink ? "PinkSaltLake" : "SaltLake");
        }

        // ---- Danxia: rounded ridges of sandstone striped in bands of red, orange, cream and
        //      lilac, the stripes tilted with the beds (Zhangye's rainbow mountains)

        public static Mesh CreateDanxia(System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            var b = new Builder();
            float seed = Range(rng, 0f, 100f);
            float dirA = Range(rng, 0f, Mathf.PI);
            var along = new Vector2(Mathf.Sin(dirA), Mathf.Cos(dirA));
            var across = new Vector2(along.y, -along.x);
            int ridges = rng.Next(4, 7);
            var offsets = new float[ridges]; var heights = new float[ridges]; var widths = new float[ridges];
            for (int i = 0; i < ridges; i++)
            {
                offsets[i] = Mathf.Lerp(-0.62f, 0.62f, (i + Range(rng, 0.2f, 0.8f)) / ridges) * size;
                heights[i] = size * Range(rng, 0.1f, 0.2f);
                widths[i]  = size * Range(rng, 0.1f, 0.15f);
            }
            float Height(Vector2 p)
            {
                float x = Vector2.Dot(p, across), y = Vector2.Dot(p, along);
                float h = 0f;
                for (int i = 0; i < ridges; i++)
                {
                    float off = offsets[i] + Mathf.Sin(y / size * 4f + i * 1.7f + seed) * 0.05f * size;
                    float d = (x - off) / widths[i];
                    float crest = heights[i] * (0.75f + 0.25f * Mathf.Sin(y / size * 6f + i));
                    h = Mathf.Max(h, crest * Mathf.Exp(-d * d * 1.6f));
                }
                return h * RimFade(p, size);
            }
            float tilt = Range(rng, -0.35f, 0.35f);
            // stripes follow the tilted beds; coloured per pixel by the shader (BandColor), so their
            // edges are smooth curves over the ridges rather than following the triangles
            AddHeightField(b, size, 32, Height, ground, (m, h, nrm) => Banded(Range(rng, 0.97f, 1.03f) * Mathf.Lerp(0.88f, 1.04f, nrm.y)),
                band: (p, h) => (h + Vector2.Dot(new Vector2(p.x, p.z), along) * tilt) / size * 34f + Mathf.PerlinNoise(p.x * 3f, p.z * 3f) * 0.8f,
                bandPalette: 1f);
            return b.ToMesh("Danxia");
        }
    }
}
