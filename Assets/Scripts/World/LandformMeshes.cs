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
            // Zhangye's beds: brick red, orange, salmon, cream, rust, ochre, red and grey-green
            new(0.74f, 0.28f, 0.17f), new(0.88f, 0.48f, 0.24f), new(0.82f, 0.42f, 0.26f), new(0.82f, 0.71f, 0.52f),
            new(0.62f, 0.25f, 0.17f), new(0.86f, 0.62f, 0.32f), new(0.80f, 0.34f, 0.20f), new(0.58f, 0.55f, 0.40f),
        }, c => Color.Lerp(c, Muted(c), 0.5f)); // half the muting: the beds are bare and vivid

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
            // Each facet is painted as before (one paint call per facet, so the same random draws),
            // then the surface is drawn smooth, as the mountains are (CreateMassif): vertices shared
            // between facets of the same kind (banded or not, which the shader colours differently),
            // each taking the average of its facets' colours and the normal of the continuous height
            // field, and the grain and small cracks of rock per pixel (MapFeature.shader: band 5+)
            int Key(int i, int j) => (i + n) * span + (j + n);
            var facets = new List<(int a, int b, int c, bool banded, Vector3 inside)>();
            var colours = new Dictionary<(int, bool), (Color sum, int count)>();
            void Gather(int key, bool banded, Color col)
            {
                colours.TryGetValue((key, banded), out var acc);
                colours[(key, banded)] = (acc.sum + col, acc.count + 1);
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
                int ka = Key(ai, aj), kb = Key(bi, bj), kc = Key(ci, cj);
                Gather(ka, banded, col); Gather(kb, banded, col); Gather(kc, banded, col);
                facets.Add((ka, kb, kc, banded, m - nrm));
            }
            for (int i = -n; i < n; i++)
            for (int j = -n; j < n; j++)
            {
                if (In(i, j) && In(i + 1, j) && In(i, j + 1)) Tri(i, j, i + 1, j, i, j + 1);
                if (In(i + 1, j) && In(i + 1, j + 1) && In(i, j + 1)) Tri(i + 1, j, i + 1, j + 1, i, j + 1);
            }
            Vector3 GridNormal(int i, int j)
            {
                Vector3 P(int u, int v) => pos[u + n, v + n];
                Vector3 Along(int di, int dj)
                {
                    bool fwd = In(i + di, j + dj), back = In(i - di, j - dj);
                    return fwd && back ? P(i + di, j + dj) - P(i - di, j - dj) : fwd ? P(i + di, j + dj) - P(i, j) : P(i, j) - P(i - di, j - dj);
                }
                var nr = Vector3.Cross(Along(1, 0), Along(0, 1)).normalized;
                return nr.y < 0f ? -nr : nr;
            }
            var vertexOf = new Dictionary<(int, bool), int>();
            int Vertex(int key, bool banded)
            {
                if (vertexOf.TryGetValue((key, banded), out int v)) return v;
                int i = key / span - n, j = key % span - n;
                var p = pos[i + n, j + n];
                var (sum, count) = colours[(key, banded)];
                var col = sum / count; col.a = 1f;
                var nr = GridNormal(i, j);
                v = b.AddVertex(p, nr, col);
                if (banded) b.SetBand(v, band(p, p.y - ground(new Vector2(p.x, p.z))), bandPalette > 2.5f ? bandPalette : bandPalette + 5f);
                else b.SetBand(v, 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.6f, 0.88f, nr.y)), 5f); // grain on the bare, steeper faces
                return vertexOf[(key, banded)] = v;
            }
            foreach (var f in facets) b.AddSharedTri(Vertex(f.a, f.banded), Vertex(f.b, f.banded), Vertex(f.c, f.banded), f.inside);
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
                var wall = paint(mid, (ha + hb) * 0.25f, outward);
                bool bandedWall = band != null && wall.a < 0.5f;
                wall.a = 1f;
                int first = b.VertexCount;
                b.AddQuad(a, c, dc, da, wall, mid - outward);
                for (int v = first; v < b.VertexCount; v++)
                {
                    var p = b.Vertex(v);
                    if (bandedWall) b.SetBand(v, band(p, p.y - ground(new Vector2(p.x, p.z))), bandPalette > 2.5f ? bandPalette : bandPalette + 5f);
                    else b.SetBand(v, 1f, 5f);
                }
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

        // axisEdge: for a canyon with no river (HexGrid: cut by rivers, or between two highlands
        // facing each other), which edge the gorge runs in from; null picks one at random, as a dry
        // gorge with no particular reason to favour a side.
        public static Mesh CreateCanyon(System.Random rng, float size, System.Func<Vector2, float> ground,
                                        IReadOnlyList<List<Vector2>> riverLines = null, float riverHalfWidth = 0f, int? axisEdge = null)
        {
            var b = new Builder();
            float seed = Range(rng, 0f, 100f);
            float a = size * 0.8660254f;
            var lines = new List<List<Vector2>>();
            if (riverLines != null) foreach (var l in riverLines) if (l != null && l.Count >= 2) lines.Add(l);
            if (lines.Count == 0)
            {
                int eIn = axisEdge ?? rng.Next(6), eOut = (eIn + 3 + rng.Next(-1, 2) + 6) % 6;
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

        public static Mesh CreateWhiteCliffs(System.Random rng, float size, bool[] seaEdges, float seaY, System.Func<Vector2, float> ground,
                                             Color? groundColour = null)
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
            // the downs are the tile's own ground as the terrain draws it (HexGrid passes its colour, and
            // its texture shows through, MapFeature.shader GroundDetail), so they run on into the grass round them
            Color grass = groundColour ?? Downland, drape = grass * 0.85f;
            Color shingle = new(0.70f, 0.68f, 0.62f), shallows = new(0.56f, 0.82f, 0.78f);

            const int N = 120; // columns round the centre (3° each)
            const float step = 360f / N;
            // rings of the downland out to the cliff edge, fewer points round the inner ones so the
            // triangles stay about as wide as they are long (no starburst round the centre)
            var radii  = new[] { 0f, 0.1f, 0.2f, 0.3f, 0.4f, 0.5f, 0.6f, 0.69f, 0.77f, 0.84f, 0.9f, 0.95f, 1f };
            var counts = new[] { 1, 15, 30, 30, 60, 60, N, N, N, N, N, N, N };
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

            // the downland top (where it stands above the tile's own ground): smooth, as the mountains
            // are, vertices shared round the rings, the normal of the surface itself, and one continuous
            // colour - the tile's grass, gently varied - instead of facets each shaded at random
            var topIndex = new int[radii.Length][];
            for (int j = 0; j < radii.Length; j++) { topIndex[j] = new int[counts[j]]; System.Array.Fill(topIndex[j], -1); }
            float slopeStep = 0.004f * size;
            int TopVertex(int j, int k)
            {
                if (topIndex[j][k] >= 0) return topIndex[j][k];
                var p = ring[j][k];
                var at = new Vector2(p.x, p.z);
                int i = k * (N / counts[j]);
                float lip = bSea[i] ? (1f - w[i]) * (j == last ? 0.014f : j == last - 1 ? 0.004f : 0f) * size : 0f;
                float hx = Top(at + new Vector2(slopeStep, 0f), lip) - p.y, hz = Top(at + new Vector2(0f, slopeStep), lip) - p.y;
                var nrm = new Vector3(-hx, slopeStep, -hz).normalized;
                float dry = Mathf.PerlinNoise(seed * 1.3f + p.x / size * 5f, seed * 0.4f + p.z / size * 5f);
                var col = grass * Mathf.Lerp(0.92f, 1.06f, dry);
                col.a = 1f;
                int v = topIndex[j][k] = b.AddVertex(p, nrm, col);
                b.SetBand(v, 0f, 3.9f); // the ground's own texture (GroundDetail), soft rock grain
                return v;
            }
            void TopTri(int ja, int ka, int jb, int kb, int jc, int kc)
            {
                float under = -0.001f * size; // (wholly under the ground)
                if (ringH[ja][ka] < under && ringH[jb][kb] < under && ringH[jc][kc] < under) return;
                var m = (ring[ja][ka] + ring[jb][kb] + ring[jc][kc]) / 3f;
                b.AddSharedTri(TopVertex(ja, ka), TopVertex(jb, kb), TopVertex(jc, kc), m - Vector3.up * size);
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

        // ---- Danxia: red beds of sandstone and conglomerate, carved into one of four forms picked
        //      by the country (PickDanxiaForm). Wet: forested red cliffs and mesas cut by a gorge
        //      (Danxiashan), lone red towers and pillars (Langshan) or bald bee-hive domes
        //      (Longhushan, the Bungle Bungle). Dry: Zhangye's bare rainbow ridges, or bare towers
        //      and domes (Binggou).

        public enum DanxiaForm { RainbowRidges, RedCliffs, RedTowers, BeehiveDomes }

        static readonly Color DanxiaForest = new(0.24f, 0.37f, 0.17f);
        static readonly Color DanxiaScrub  = new(0.47f, 0.48f, 0.32f);
        static readonly Color DanxiaCap    = Muted(new Color(0.40f, 0.35f, 0.27f)); // the dark grit capping Zhangye's highest hills
        // Bare red-brown rock of cliffs, towers and wet domes; the dry domes' orange beds and the
        // dark crust of cyanobacteria between them (the Bungle Bungle)
        static readonly Color DanxiaRock = Color.Lerp(new Color(0.60f, 0.27f, 0.17f), Muted(new Color(0.60f, 0.27f, 0.17f)), 0.5f);
        static readonly Color DomeOrange = Color.Lerp(new Color(0.84f, 0.50f, 0.26f), Muted(new Color(0.84f, 0.50f, 0.26f)), 0.5f);
        static readonly Color DomeCrust  = new(0.30f, 0.29f, 0.27f);

        // moisture 0..1 and kind: the tile's (wet country gets forested cliffs, towers and domes, dry
        // country bare ridges, towers and domes). form: this one, not a random one.
        public static Mesh CreateDanxia(System.Random rng, float size, System.Func<Vector2, float> ground,
                                        float moisture = 0.1f, TerrainKind kind = TerrainKind.Desert, DanxiaForm? form = null)
        {
            var b = new Builder();
            bool dry = kind is TerrainKind.Desert or TerrainKind.Steppe or TerrainKind.Barren || moisture < 0.3f;
            var f = form ?? PickDanxiaForm(rng, dry);
            // the rock's foot lies a little below the ground, so it rises out of it along a natural
            // contour instead of ending in a ragged rim on top of it
            float sink = 0.015f * size;
            float Sunk(Vector2 p) => ground(p) - sink;
            switch (f)
            {
                case DanxiaForm.RedCliffs:    AddRedCliffs(b, rng, size, Sunk); break;
                case DanxiaForm.RedTowers:    AddRedTowers(b, rng, size, ground, dry); break;
                case DanxiaForm.BeehiveDomes: AddBeehiveDomes(b, rng, size, ground, dry); break;
                default:                      AddRainbowRidges(b, rng, size, Sunk); break;
            }
            return b.ToMesh("Danxia" + f);
        }

        static DanxiaForm PickDanxiaForm(System.Random rng, bool dry)
        {
            float[] w = dry ? new[] { 0.65f, 0f, 0.15f, 0.2f } : new[] { 0f, 0.45f, 0.3f, 0.25f }; // in DanxiaForm order
            float roll = Range(rng, 0f, 1f);
            for (int i = 0; i < w.Length; i++) { roll -= w[i]; if (roll < 0f) return (DanxiaForm)i; }
            return dry ? DanxiaForm.RainbowRidges : DanxiaForm.RedCliffs;
        }

        // Zhangye: a crowd of steep, sharp-crested hills drawn out along the strike, their flanks
        // fluted into spurs and V-gullies running down from the crests, bare and striped in red,
        // orange, cream, ochre and grey-green along beds tilted across them; the highest sometimes
        // capped in dark grit. Flat floors of the tile's own ground between them.
        static void AddRainbowRidges(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float seed = Range(rng, 0f, 100f), a = size * 0.8660254f;
            float dirA = Range(rng, 0f, Mathf.PI);
            var along = new Vector2(Mathf.Sin(dirA), Mathf.Cos(dirA));
            var across = new Vector2(along.y, -along.x);
            var hills = new List<(Vector2 c, float h, float r, float stretch, int gullies, float phase)>();
            foreach (var c in HexScatter(rng, rng.Next(12, 16), a * 0.7f, 0.14f * size, new List<Vector2>()))
            {
                float central = 1f - c.magnitude / a; // taller toward the middle
                hills.Add((c, size * Range(rng, 0.23f, 0.36f) * (0.7f + 0.6f * central), size * Range(rng, 0.22f, 0.32f),
                           Range(rng, 1.4f, 2.1f), rng.Next(7, 11), Range(rng, 0f, 1f)));
            }
            float top = 0f;
            foreach (var hill in hills) top = Mathf.Max(top, hill.h);
            float Height(Vector2 p)
            {
                float best = 0f;
                foreach (var (c, h, r, stretch, gullies, phase) in hills)
                {
                    var d = p - c;
                    float x = Vector2.Dot(d, across), y = Vector2.Dot(d, along) / stretch;
                    float dist = Mathf.Sqrt(x * x + y * y) / r;
                    if (dist >= 1.4f) continue;
                    // spurs and gullies: a triangle wave round the hill, wandering a little, cutting
                    // V-shaped channels that deepen downhill from just below the crest
                    float th = Mathf.Atan2(x, y);
                    float wander = (Mathf.PerlinNoise(seed + c.x * 5f + Mathf.Cos(th) * 1.1f + dist * 1.5f, c.y * 5f + Mathf.Sin(th) * 1.1f) - 0.5f) * 1.3f;
                    float s = th / (Mathf.PI * 2f) * gullies + phase + wander;
                    float gully = Mathf.Abs((s - Mathf.Floor(s)) * 2f - 1f); // 1 in a gully's axis, 0 on a spur's
                    float t = 1f - dist * (1f + 0.4f * gully * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.06f, 0.4f, dist)));
                    if (t > 0f) best = Mathf.Max(best, h * Mathf.Pow(t, 1.15f));
                }
                return best * RimFade(p, size);
            }
            // the beds dip at an angle to the ridges, so their stripes cross the flanks slantwise
            float dipA = dirA + Range(rng, 0.3f, 0.7f) * (rng.NextDouble() < 0.5 ? -1f : 1f);
            var dip = new Vector2(Mathf.Sin(dipA), Mathf.Cos(dipA));
            float tilt = Range(rng, 0.45f, 0.75f) * (rng.NextDouble() < 0.5 ? -1f : 1f);
            bool capped = rng.NextDouble() < 0.6;
            float capAt = top * 0.8f;
            // the stripes are coloured per pixel by the shader (BandColor), so their edges are smooth
            // curves over the hills rather than following the triangles
            AddHeightField(b, size, 36, Height, ground,
                (m, h, nrm) => capped && h > capAt ? Shade(rng, DanxiaCap, 0.06f) * Mathf.Lerp(0.8f, 1.05f, nrm.y)
                                                   : Banded(Range(rng, 0.95f, 1.04f) * Mathf.Lerp(0.84f, 1.04f, nrm.y)),
                band: (p, h) =>
                {
                    float k = (h + Vector2.Dot(new Vector2(p.x, p.z), dip) * tilt) / size * 52f + Mathf.PerlinNoise(p.x * 4f + seed, p.z * 4f) * 1.2f;
                    return k + 0.45f * Mathf.Sin(k * 1.3f + seed); // beds of uneven thickness
                },
                bandPalette: 1f);
        }

        // Danxiashan: flat-topped blocks of red conglomerate with sheer walls taller than the blocks
        // are wide in places, split by a narrow gorge, a ledge part way up the broader walls; forest
        // on the tops, the ledges and the scree at the foot. The walls are bare rock of one deep
        // red-brown (grain and joints from the shader's rock detail), darker toward the foot and in
        // the streaks where water runs down.
        static void AddRedCliffs(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            float seed = Range(rng, 0f, 100f), a = size * 0.8660254f;
            float tall = size * Range(rng, 0.42f, 0.54f), ledge = Range(rng, 0.5f, 0.7f);
            float gAng = Range(rng, 0f, Mathf.PI);
            var gDir = new Vector2(Mathf.Sin(gAng), Mathf.Cos(gAng));
            var gSide = new Vector2(gDir.y, -gDir.x);
            float gOff = Range(rng, -0.15f, 0.15f) * size, gWide = Range(rng, 0.035f, 0.05f) * size;
            float Block(Vector2 p) // > 0 inside the rock, rising inward
            {
                float m = Mathf.PerlinNoise(seed + p.x * 2.2f, seed * 0.7f + p.y * 2.2f) * 0.75f
                        + Mathf.PerlinNoise(seed + p.x * 6f, p.y * 6f - seed) * 0.25f
                        + 0.32f * (1f - p.magnitude / a); // gathered toward the middle
                // the gorge: a gently winding slot across the tile
                float side = Vector2.Dot(p, gSide) - gOff - Mathf.Sin(Vector2.Dot(p, gDir) / size * 5f + seed) * 0.06f * size;
                m -= 0.6f * (1f - Mathf.SmoothStep(0f, 1f, Mathf.Abs(side) / (gWide * 2.2f)));
                return m - 0.57f;
            }
            static Vector2 Ring6(int k) => new(Mathf.Sin(k * 1.0471976f), Mathf.Cos(k * 1.0471976f));
            float Height(Vector2 p)
            {
                // opened (the most round about of the least round about): slivers and knobs too
                // narrow to stand as a block, which would come out as spikes at this resolution, are
                // worn away, while broad blocks keep their outline
                float e = 0.04f * size;
                float Worn(Vector2 q)
                {
                    float w = Block(q);
                    for (int k = 0; k < 6; k++) w = Mathf.Min(w, Block(q + Ring6(k) * e));
                    return w;
                }
                float m = Worn(p);
                for (int k = 0; k < 6; k++) m = Mathf.Max(m, Worn(p + Ring6(k) * e));
                // a sheer wall within a few hundredths of the edge, a second one further in (the ledge
                // between), a slightly domed top, and a scree slope round the foot
                float wall = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0f, 0.012f, m));
                float upper = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.07f, 0.085f, m));
                float h = tall * (wall * ledge + upper * (1f - ledge)) + tall * 0.08f * Mathf.Clamp01(m * 3f)
                        + size * 0.045f * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(-0.1f, 0f, m));
                return h * RimFade(p, size);
            }
            int from = b.VertexCount;
            AddHeightField(b, size, 34, Height, ground, (m, h, nrm) =>
            {
                if (nrm.y > 0.62f) return Shade(rng, DanxiaForest * Mathf.Lerp(0.8f, 1.15f, Mathf.PerlinNoise(m.x * 14f + seed, m.z * 14f)), 0.1f);
                float streak = Mathf.PerlinNoise(m.x * 30f + seed, m.z * 30f) > 0.6f ? Range(rng, 0.62f, 0.75f) : 1f;
                var c = DanxiaRock * (Range(rng, 0.95f, 1.04f) * streak);
                c.a = 0f; // bare rock: grain per pixel (palette 3)
                return c;
            }, band: (p, h) => 1f, bandPalette: 3f);
            // the walls darken toward their foot (damp, in the shade of the gorge and the forest)
            for (int v = from; v < b.VertexCount; v++)
                if (b.Normal(v).y < 0.62f)
                {
                    var q = b.Vertex(v);
                    b.SetVertexColor(v, b.VertexColor(v) * Mathf.Lerp(0.72f, 1.04f, Mathf.Clamp01((q.y - ground(new Vector2(q.x, q.z))) / tall)));
                }
            // tree crowns on the tops, the ledges and the foot slopes
            int crowns = 0;
            foreach (var p in HexScatter(rng, 140, a * 0.86f, 0.03f * size, new List<Vector2>()))
            {
                float h = Height(p), e = 0.02f * size;
                bool top = h > tall * 0.4f, foot = h > 0.012f * size && h < 0.055f * size;
                if (!top && !foot) continue;
                if (Mathf.Abs(Height(p + new Vector2(e, 0f)) - h) + Mathf.Abs(Height(p + new Vector2(0f, e)) - h) > 0.03f * size) continue; // the walls
                float r = size * Range(rng, 0.018f, 0.028f);
                AddBlob(b, rng, new Vector3(p.x, ground(p) + h + r * 0.3f, p.y), r, 0.7f, 0, Shade(rng, DanxiaForest * 0.8f, 0.15f));
                if (++crowns >= 60) break;
            }
        }

        // Langshan, Binggou: towers and pillars of red sandstone strung along a low ridge of their
        // own scree: tapering, leaning a little, blocky and fluted down their joints, some grown
        // together at the foot, flat-topped or rounded, of all heights. Bare red-brown rock; in wet
        // country tufts of trees on their tops and forest on the ridge, in dry country bare grit.
        static void AddRedTowers(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground, bool dry)
        {
            float seed = Range(rng, 0f, 100f), a = size * 0.8660254f;
            float ang = Range(rng, 0f, Mathf.PI);
            var dir = new Vector2(Mathf.Sin(ang), Mathf.Cos(ang));
            var side = new Vector2(dir.y, -dir.x);
            float off = Range(rng, -0.12f, 0.12f) * size, wide = size * Range(rng, 0.15f, 0.2f), reach = a * 0.72f;
            float Across(Vector2 p) => Vector2.Dot(p, side) - off - Mathf.Sin(Vector2.Dot(p, dir) / size * 4f + seed) * 0.08f * size;
            float Ridge(Vector2 p)
            {
                float d = Mathf.Abs(Across(p)) / wide, u = Mathf.Abs(Vector2.Dot(p, dir));
                if (d >= 1f) return 0f;
                return size * 0.085f * Mathf.SmoothStep(0f, 1f, 1f - d) * Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(reach, reach * 0.6f, u))
                       * (0.75f + 0.5f * Mathf.PerlinNoise(p.x * 8f + seed, p.y * 8f)) * RimFade(p, size);
            }
            float sink = 0.015f * size;
            var feet = new List<(Vector2 p, float r)>();
            float tallest = size * Range(rng, 0.55f, 0.7f);
            for (float u = -reach * 0.85f; u < reach * 0.85f && feet.Count < 18; u += size * Range(rng, 0.05f, 0.09f))
            {
                // the tallest toward the ridge's middle
                float mid = 1f - Mathf.Abs(u) / reach;
                var along = dir * u;
                var p = along + side * (off + Mathf.Sin(u / size * 4f + seed) * 0.08f * size + Range(rng, -0.6f, 0.6f) * wide);
                int group = rng.NextDouble() < 0.35 ? 2 : 1; // now and then two grown together at the foot
                for (int g = 0; g < group; g++)
                {
                    float r = size * Range(rng, 0.028f, 0.05f);
                    var q = g == 0 ? p : p + new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)).normalized * r * 1.3f;
                    if (!InHex(q, a * 0.82f) || feet.Exists(f => (f.p - q).magnitude < (f.r + r) * (g == 0 ? 1.15f : 0.6f))) continue;
                    float h = Mathf.Max(tallest * Mathf.Lerp(0.35f, 1f, mid) * Range(rng, 0.55f, 1.05f), r * 3f);
                    bool round = rng.NextDouble() < 0.5;
                    float taper = Range(rng, 0.2f, 0.45f), dome = round ? Range(rng, 0.12f, 0.22f) : 0.05f;
                    float Profile(float t)
                    {
                        float w = 1f - taper * t;
                        if (t < 1f - dome) return w;
                        float s = (t - (1f - dome)) / dome;
                        return w * Mathf.Sqrt(Mathf.Max(0f, 1f - s * s * (round ? 0.9f : 0.3f)));
                    }
                    float la = Range(rng, 0f, Mathf.PI * 2f);
                    var lean = new Vector2(Mathf.Sin(la), Mathf.Cos(la)) * h * Range(rng, 0f, 0.1f);
                    float foot = FootY(ground, q, r) + Ridge(q) - sink;
                    var rock = DanxiaRock * Range(rng, 0.92f, 1.06f);
                    var top = AddDanxiaLathe(b, rng, size, q, foot, h, r, Profile, 7, 7, (ring, t) => rock, seed + feet.Count * 3.1f,
                                             steps: 0.14f, lean: lean, squeeze: Range(rng, 0f, 0.35f));
                    feet.Add((q, r));
                    if (!dry) // a tuft of trees on the top
                        for (int k = rng.Next(1, 4); k > 0; k--)
                        {
                            float s = r * Range(rng, 0.3f, 0.45f) * (1f - taper * 0.5f);
                            var at = top + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * r * 0.35f;
                            AddBlob(b, rng, at + Vector3.up * s * 0.2f, s, 0.8f, 0, Shade(rng, DanxiaForest * 0.85f, 0.12f));
                        }
                }
            }
            var screeColour = Muted(new Color(0.74f, 0.46f, 0.30f));
            AddHeightField(b, size, 22, Ridge, p => ground(p) - sink,
                (m, h, nrm) => Shade(rng, dry ? screeColour : DanxiaForest * Mathf.Lerp(0.8f, 1.1f, Mathf.PerlinNoise(m.x * 14f + seed, m.z * 14f)), 0.08f)
                               * Mathf.Lerp(0.85f, 1.03f, nrm.y));
            AddFootPlants(b, rng, size, p => ground(p) + Ridge(p) - sink, feet, dry, 3);
        }

        // Bee-hive domes (the Bungle Bungle's banded sandstone; Danxia's bald domes): rounded domes
        // of all sizes, steep-sided, strung in rows that merge into lumpy ridges, deep narrow clefts
        // between the rows. Dry: banded in orange and the dark grey-black of a crust of
        // cyanobacteria, level all round; wet: plain red rock, green in the clefts and at the feet.
        static void AddBeehiveDomes(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground, bool dry)
        {
            float seed = Range(rng, 0f, 100f), a = size * 0.8660254f;
            var feet = new List<(Vector2 p, float r)>();
            float bandOffset = Range(rng, 0f, 1f);
            // dry: beds two or three rings thick, alternately orange and crusted dark
            Color Ring(int ring, float t) => !dry ? DanxiaRock * (1.02f - 0.1f * t)
                : (Mathf.FloorToInt(t * 5.5f + bandOffset) % 2 == 0 ? DomeOrange : DomeCrust);
            foreach (var start in HexScatter(rng, rng.Next(4, 7), a * 0.55f, 0.17f * size, new List<Vector2>()))
            {
                float ang = Range(rng, 0f, Mathf.PI * 2f), turn = Range(rng, -0.6f, 0.6f);
                var p = start;
                float r = size * Range(rng, 0.06f, 0.12f);
                for (int k = rng.Next(3, 7); k > 0 && feet.Count < 26; k--)
                {
                    var dir = new Vector2(Mathf.Sin(ang), Mathf.Cos(ang));
                    if (InHex(p, a * 0.74f) && !feet.Exists(f => (f.p - p).magnitude < (f.r + r) * 0.55f))
                    {
                        float h = r * Range(rng, 1.6f, 2.6f), round = Range(rng, 2f, 3.2f);
                        AddDanxiaLathe(b, rng, size, p, FootY(ground, p, r), h, r, t => Mathf.Pow(Mathf.Max(0f, 1f - Mathf.Pow(t, round)), 0.5f),
                                       10, 11, Ring, seed + feet.Count * 2.3f, steps: 0.05f,
                                       lean: new Vector2(Range(rng, -1f, 1f), Range(rng, -1f, 1f)) * r * 0.15f, squeeze: Range(rng, 0.05f, 0.3f), squeezeDir: new Vector2(dir.y, -dir.x));
                        feet.Add((p, r));
                    }
                    // the next one along the row, close enough that they grow together
                    float next = size * Range(rng, 0.05f, 0.12f);
                    p += dir * (r + next) * Range(rng, 0.6f, 0.8f);
                    r = next;
                    ang += turn * Range(rng, 0.3f, 1f);
                }
            }
            AddFootPlants(b, rng, size, ground, feet, dry, 4);
        }

        // Trees (or, dry, scrub) round the feet of towers and domes, clear of the rock
        static void AddFootPlants(Builder b, System.Random rng, float size, System.Func<Vector2, float> ground, List<(Vector2 p, float r)> feet, bool dry, int most = 5)
        {
            float a = size * 0.8660254f;
            foreach (var (p, r) in feet)
                for (int k = dry ? rng.Next(0, 3) : rng.Next(most - 2, most + 1); k > 0; k--)
                {
                    float ang = Range(rng, 0f, Mathf.PI * 2f);
                    var q = p + new Vector2(Mathf.Sin(ang), Mathf.Cos(ang)) * r * Range(rng, 1.1f, 1.5f);
                    if (!InHex(q, a * 0.85f) || feet.Exists(f => (f.p - q).magnitude < f.r * 1.05f)) continue;
                    float s = size * (dry ? Range(rng, 0.01f, 0.016f) : Range(rng, 0.018f, 0.028f));
                    AddBlob(b, rng, new Vector3(q.x, ground(q) + s * 0.4f, q.y), s, dry ? 0.6f : 0.8f, 0, Shade(rng, dry ? DanxiaScrub : DanxiaForest, 0.14f));
                }
        }

        // A lathe of red rock round an axis rising from p: rings from below the ground (footY) to the
        // top, radius r × profile(t) for t 0..1 up its height (0 at the top closes it in a point);
        // the axis leans by `lean` at the top and the section is squeezed by `squeeze` across
        // squeezeDir (random if zero). Each side's radius wobbles the same way all the way up, so
        // joints run down it as flutes, and some sides are darker where water streaks down; steps:
        // how far a ring may be hollowed in (beds of differing hardness). colour(ring, t) per ring
        // row, so beds show as level bands. Bare rock: grain per pixel (palette 3). Returns the
        // middle of the top.
        static Vector3 AddDanxiaLathe(Builder b, System.Random rng, float size, Vector2 p, float footY, float height, float r,
                                      System.Func<float, float> profile, int sides, int rings, System.Func<int, float, Color> colour, float seed,
                                      float steps = 0f, Vector2 lean = default, float squeeze = 0f, Vector2 squeezeDir = default)
        {
            float bottom = footY - 0.03f * size, turn = Range(rng, 0f, Mathf.PI * 2f);
            if (squeezeDir == Vector2.zero) { float sa = Range(rng, 0f, Mathf.PI); squeezeDir = new Vector2(Mathf.Sin(sa), Mathf.Cos(sa)); }
            var wobble = new float[sides]; var shade = new float[sides];
            for (int s = 0; s < sides; s++)
            {
                wobble[s] = Range(rng, 0.8f, 1.12f);
                shade[s] = rng.NextDouble() < 0.25 ? Range(rng, 0.7f, 0.82f) : Range(rng, 0.95f, 1.04f);
            }
            var pts = new Vector3[rings + 1, sides];
            var axis = new Vector3[rings + 1];
            var bed = new float[rings];
            for (int i = 0; i < rings; i++) bed[i] = Range(rng, 0.94f, 1.05f); // faint bedding
            for (int i = 0; i <= rings; i++)
            {
                float t = 1f - Mathf.Pow(1f - (float)i / rings, 1.3f), y = Mathf.Lerp(bottom, footY + height, t);
                float w = profile(t) * (i == 0 || i == rings ? 1f : 1f - steps * (float)rng.NextDouble()); // harder beds stand out, softer ones are hollowed
                var c = p + lean * Mathf.Pow(Mathf.Max(0f, t), 1.5f);
                axis[i] = new Vector3(c.x, y, c.y);
                for (int s = 0; s < sides; s++)
                {
                    float ang = turn + s * Mathf.PI * 2f / sides;
                    var d = new Vector2(Mathf.Sin(ang), Mathf.Cos(ang));
                    float along = Vector2.Dot(d, squeezeDir);
                    float rr = r * w * wobble[s] * (1f - squeeze * along * along) * (1f + 0.1f * (Mathf.PerlinNoise(seed + s * 0.9f, t * 3f) - 0.5f));
                    pts[i, s] = new Vector3(c.x + d.x * rr, y, c.y + d.y * rr);
                }
            }
            void Bare(int from) { for (int v = from; v < b.VertexCount; v++) b.SetBand(v, 1f, 3f); }
            for (int i = 0; i < rings; i++)
            {
                var ringCol = colour(i, (float)i / rings) * bed[i];
                for (int s = 0; s < sides; s++)
                {
                    int s1 = (s + 1) % sides;
                    Vector3 a0 = pts[i, s], a1 = pts[i, s1], c0 = pts[i + 1, s], c1 = pts[i + 1, s1];
                    var inside = (axis[i] + axis[i + 1]) * 0.5f;
                    var col = ringCol * (shade[s] * Range(rng, 0.97f, 1.03f));
                    col.a = 1f;
                    int from = b.VertexCount;
                    if ((c0 - c1).sqrMagnitude < 1e-12f) b.AddTri(a0, a1, c0, col, inside);
                    else b.AddQuad(a0, a1, c1, c0, col, inside);
                    Bare(from);
                }
            }
            if (profile(1f) > 0.01f) // a flat top
            {
                var centre = axis[rings];
                var col = colour(rings - 1, 1f) * Range(rng, 1f, 1.06f);
                col.a = 1f;
                for (int s = 0; s < sides; s++)
                {
                    int from = b.VertexCount;
                    b.AddTri(centre, pts[rings, s], pts[rings, (s + 1) % sides], col, centre - Vector3.up * r);
                    Bare(from);
                }
            }
            return axis[rings];
        }

        // ---- Yardang: streamlined ridges the wind has carved out of soft desert beds, all facing the
        //      one way it blows: a blunt, undercut nose into the wind, tapering low and smooth downwind
        //      (a boat's hull in plan), their flanks fluted but not gullied the way Danxia's are, in
        //      pale wind-polished desert rock. Pebbles and ventifacts litter the pavement between them.

        static readonly Color YardangRock = Muted(new Color(0.76f, 0.66f, 0.50f));
        static readonly Color YardangDark = Muted(new Color(0.58f, 0.49f, 0.36f));

        public static Mesh CreateYardang(System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            var b = new Builder();
            float seed = Range(rng, 0f, 100f), a = size * 0.8660254f;
            float windA = Range(rng, 0f, Mathf.PI);
            var wind = new Vector2(Mathf.Sin(windA), Mathf.Cos(windA)); // the way it blows, nose to tail
            var cross = new Vector2(wind.y, -wind.x);
            var ridges = new List<(Vector2 c, float h, float len, float wid)>();
            foreach (var c in HexScatter(rng, rng.Next(5, 8), a * 0.68f, 0.22f * size, new List<Vector2>()))
                ridges.Add((c, size * Range(rng, 0.1f, 0.17f), size * Range(rng, 0.42f, 0.62f), size * Range(rng, 0.1f, 0.16f)));
            float Height(Vector2 p)
            {
                float best = 0f;
                foreach (var (c, h, len, wid) in ridges)
                {
                    var d = p - c;
                    float along = Vector2.Dot(d, wind), across = Vector2.Dot(d, cross);
                    // negative (into the wind) is the blunt nose, positive the long tapering tail
                    float t = along < 0f ? along / (len * 0.35f) : along / len;
                    float profile = Mathf.Clamp01(1f - t * t) * (along < 0f ? 1f : Mathf.Pow(1f - Mathf.Clamp01(t), 0.6f));
                    float wobble = 1f + 0.12f * (Mathf.PerlinNoise(seed + c.x * 3f + along * 0.1f, c.y * 3f) - 0.5f);
                    float w = wid * wobble * Mathf.Lerp(1f, 0.4f, Mathf.Clamp01(t));
                    float side = Mathf.Clamp01(1f - (across / w) * (across / w));
                    if (side <= 0f || profile <= 0f) continue;
                    best = Mathf.Max(best, h * profile * Mathf.Pow(side, 0.7f));
                }
                return best * RimFade(p, size);
            }
            // bare desert rock, wind-polished: grain and cracks come per pixel from the shader's rock
            // detail (bandPalette 3, as the Massif's bare rock and the Danxia cliffs' walls use), not
            // baked into each facet - a flat-shaded field this coarse, coloured by a hard light/dark
            // switch on slope alone, read as a mosaic of flat tiles rather than one weathered ridge
            AddHeightField(b, size, 40, Height, ground, (m, h, nrm) =>
            {
                float flank = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.45f, 0.85f, nrm.y)); // 0 in the undercut, 1 on the crest
                var c = Color.Lerp(YardangDark, YardangRock, flank) * Range(rng, 0.97f, 1.03f);
                c.a = 0f;
                return c;
            }, band: (p, h) => 1f, bandPalette: 3f);
            Vector3 On(Vector2 p) => new(p.x, ground(p) + Height(p), p.y);
            for (int i = 0; i < 46; i++) // pebbles and ventifacts on the pavement between the ridges
            {
                var p = new Vector2(Range(rng, -a, a), Range(rng, -a, a));
                if (Height(p) > 0.01f * size || RimFade(p, size) < 0.5f) continue;
                AddRock(b, rng, On(p), size * Range(rng, 0.008f, 0.02f), Shade(rng, YardangRock, 0.1f));
            }
            return b.ToMesh("Yardang");
        }

        // ---- Glacial: a cirque's steep, striated headwall facing the pole, carved by a glacier that
        //      has since melted back, its crescent moraine of dumped rubble down-valley from it and a
        //      pale meltwater tarn pooled in the hollow between; erratic boulders scattered around.

        static readonly Color GlacialRock   = Muted(new Color(0.55f, 0.56f, 0.58f));
        static readonly Color MoraineRubble = Muted(new Color(0.48f, 0.44f, 0.40f));
        static readonly Color TarnWater     = new(0.55f, 0.78f, 0.80f);

        public static Mesh CreateGlacial(System.Random rng, float size, System.Func<Vector2, float> ground)
        {
            var b = new Builder();
            float seed = Range(rng, 0f, 100f), a = size * 0.8660254f;
            float poleA = Range(rng, 0f, Mathf.PI * 2f); // the headwall faces this way, the moraine the opposite
            var pole = new Vector2(Mathf.Sin(poleA), Mathf.Cos(poleA));
            var wallC  = pole * a * 0.55f;
            var tarnC  = pole * a * 0.08f;
            var morC   = -pole * a * 0.5f;
            float wallH = size * Range(rng, 0.3f, 0.42f), morH = size * Range(rng, 0.06f, 0.1f);
            float Height(Vector2 p)
            {
                // the headwall: a tall arc facing the pole, striated by scour marks running down its face
                var dWall = p - wallC;
                float wallDist = dWall.magnitude / (a * 0.62f);
                float wallArc = Mathf.Clamp01(Vector2.Dot(dWall.normalized, -pole) + 0.15f);
                float wall = Mathf.Clamp01(1f - wallDist) * wallArc;
                wall = wallH * Mathf.Pow(wall, 0.8f);
                // the moraine: a low, lumpy crescent ridge where the ice once stopped
                var dMor = p - morC;
                float morDist = dMor.magnitude / (a * 0.4f);
                float morArc = Mathf.Clamp01(Vector2.Dot(dMor.normalized, pole) + 0.1f);
                float bump = 0.7f + 0.3f * Mathf.PerlinNoise(seed + p.x * 6f / size, seed + p.y * 6f / size);
                float mor = Mathf.Clamp01(1f - Mathf.Abs(morDist - 0.6f) * 3f) * morArc * bump;
                mor = morH * mor;
                return Mathf.Max(wall, mor) * RimFade(p, size);
            }
            AddHeightField(b, size, 32, Height, ground, (m, h, nrm) =>
            {
                if (h > wallH * 0.15f) // the headwall: bare striated rock, paler and bluer high up (old ice polish)
                {
                    float stripe = Mathf.PerlinNoise((m.x - wallC.x) * 14f / size + seed, (m.y - wallC.y) * 1.5f / size);
                    return Color.Lerp(GlacialRock, GlacialRock * 1.2f, Mathf.SmoothStep(0.3f, 0.7f, stripe)) * Mathf.Lerp(0.85f, 1.05f, nrm.y);
                }
                return Shade(rng, MoraineRubble, 0.12f); // the moraine: tumbled rubble, every shade of grey-brown
            });
            // the tarn: a small cold pool cupped between the headwall and the moraine
            Vector3 On(Vector2 p, float lift) => new(p.x, ground(p) + lift * size, p.y);
            var mid = On(tarnC, 0.003f);
            const int steps = 6, sides = 24;
            for (int k = 0; k < steps; k++)
            {
                float t = k / (float)(steps - 1);
                float r = size * Mathf.Lerp(0.16f, 0.05f, t);
                var col = Color.Lerp(TarnWater * 0.92f, TarnWater * 1.08f, t);
                var c = mid + Vector3.up * 0.0006f * size * k;
                for (int i = 0; i < sides; i++)
                {
                    float a0 = i * 360f / sides * Mathf.Deg2Rad, a1 = (i + 1) * 360f / sides * Mathf.Deg2Rad;
                    b.AddTri(c, c + new Vector3(Mathf.Sin(a0), 0f, Mathf.Cos(a0)) * r, c + new Vector3(Mathf.Sin(a1), 0f, Mathf.Cos(a1)) * r, col, c - Vector3.up);
                }
            }
            // erratic boulders, dropped wherever the ice let go of them
            Vector3 OnGround(Vector2 p) => new(p.x, ground(p) + Height(p), p.y);
            for (int i = 0; i < 10; i++)
            {
                var p = new Vector2(Range(rng, -a, a), Range(rng, -a, a));
                if ((p - tarnC).magnitude < a * 0.2f || RimFade(p, size) < 0.4f) continue;
                AddRock(b, rng, OnGround(p), size * Range(rng, 0.015f, 0.032f), Shade(rng, GlacialRock, 0.1f));
            }
            return b.ToMesh("Glacial");
        }
    }
}
