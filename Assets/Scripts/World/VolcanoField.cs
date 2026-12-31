using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // A volcano tile's ground as one smooth-shaded surface over the whole hex, built like the mountain
    // ranges (CreateMassif): a dense lattice whose height is the volcano's cones (their profiles,
    // craters, breached rims) with ridged relief and erosion gullies on their flanks, and lava flows,
    // ash, layered rock and snow painted on smoothly, never a facet at a time. CreateVolcano lays out
    // the cones of each form; the pieces that stand on the surface (spines, spatter, blocks, a rift)
    // are added on top.
    public static partial class MapFeatureMeshes
    {
        // One cone of a volcano field. Everything is in the tile's space (y up from the tile top).
        sealed class Peak
        {
            public Vector2 at;
            public float baseY;                 // height of its foot (a cone on a shoulder or a flank)
            public float radius, height, top;   // foot radius, height above the foot, rim (or summit) radius
            public float profile = 1.7f;        // >1: concave, gentle foot and steep top; <1: a bulging dome
            public float ridge = 0.18f;         // how far the foot wanders in and out round the cone
            public float rough = 1f;            // relief and gullies on the flanks
            public float crown = 0.6f;          // a closed summit's dome, × the summit radius
            public Crater crater = Crater.Lava;
            public float craterDepth = 0.12f;   // × height
            public float craterInset = 0.6f;    // the flat floor's radius, × the rim radius
            public float lakeInset = 1f;        // how much of the floor a crater lake or lava lake covers
            public float breach, breachAt;      // a rim worn away on one side (0..1) and which way (degrees)
            public int gullies;                 // erosion gullies running down from the rim
            public int streams;                 // lava streams running down from the rim
            public float streamReach = 0.4f;    // how far down (0..1)
            public float snowline = 2f;         // height (0..1) above which gentle faces are snow
            public Color ash = Ash, rock = ConeRock;
            internal float seed;
            public float FloorY => baseY + height * (1f - craterDepth);
        }

        // A tongue of lava over the ground: a stream still running (glowing all along, cooling toward
        // its end) or a fresh black flow with a glowing snout
        sealed class Flow
        {
            public Vector2 from, dir;
            public float length, width;
            public bool glowing;
            internal float seed;
        }

        sealed class VolcanoField
        {
            public readonly List<Peak> peaks = new();
            public readonly List<Flow> flows = new();
            readonly System.Random rng;
            readonly float size, apothem, seed;
            readonly System.Func<Vector2, float> groundAt;
            readonly Vector2[] edgeNormals = new Vector2[6];

            public struct Sample { public float y, t, flow, glow; public int peak; public bool floor; }

            public VolcanoField(System.Random rng, float size, System.Func<Vector2, float> groundAt)
            {
                this.rng = rng;
                this.size = size;
                this.groundAt = groundAt;
                apothem = size * 0.8660254f;
                seed = Range(rng, 0f, 100f);
                for (int e = 0; e < 6; e++)
                {
                    float a = (60f * e + 30f) * Mathf.Deg2Rad;
                    edgeNormals[e] = new Vector2(Mathf.Sin(a), Mathf.Cos(a));
                }
            }

            public Peak Add(Peak k)
            {
                k.seed = Range(rng, 0f, 100f);
                peaks.Add(k);
                return k;
            }

            public void AddFlow(Vector2 from, Vector2 dir, float length, float width, bool glowing) =>
                flows.Add(new Flow { from = from, dir = dir.normalized, length = length, width = width, glowing = glowing, seed = Range(rng, 0f, 100f) });

            public float Ground(Vector2 p) => groundAt != null ? groundAt(p) : 0f;

            // The surface's height at a point (tile space)
            public float HeightAt(Vector2 p) => Ground(p) + Mathf.Max(0f, Eval(p).y);

            // Where a cone's vent is: the middle of its crater floor, or its summit
            public Vector3 Vent(Peak k)
            {
                float y = k.crater == Crater.None ? k.baseY + k.height + k.top * k.crown : k.FloorY;
                return new Vector3(k.at.x, Ground(k.at) + y, k.at.y);
            }

            // How far a ray from `from` toward `dir` can go before it leaves the tile's hex boundary
            float HexRayLimit(Vector2 from, Vector2 dir)
            {
                float limit = float.MaxValue;
                foreach (var n in edgeNormals)
                {
                    float denom = Vector2.Dot(dir, n);
                    if (denom <= 1e-5f) continue; // ray runs parallel to, or away from, this edge
                    float t = (apothem - Vector2.Dot(from, n)) / denom;
                    if (t > 0f) limit = Mathf.Min(limit, t);
                }
                return Mathf.Max(limit, 0f);
            }

            // One cone's height above its foot at p (0 outside it); t: 0 at the foot .. 1 at the rim
            float PeakY(Peak k, Vector2 p, out float t, out bool floor)
            {
                floor = false;
                var d = p - k.at;
                float dist = d.magnitude;
                float ang = Mathf.Atan2(d.x, d.y);
                float spoke = 1f + k.ridge * 2f * (Mathf.PerlinNoise(k.seed + Mathf.Cos(ang) * 1.4f, k.seed * 0.7f + Mathf.Sin(ang) * 1.4f) - 0.5f);
                float foot = Mathf.Max(k.radius * spoke, k.top * 1.05f);
                // Ridge jitter can push a cone's own foot out past the tile's edge in some directions
                // (e.g. a wide rim with generous ridge easily overshoots the apothem); left alone, the
                // slope "wants" to keep falling for that extra distance but has to be force-flattened
                // right at the true edge instead, reading as a hard hexagonal cliff round the cone's
                // base. Capping the foot itself to a hair inside the true boundary means the cone's own
                // t^profile taper is what reaches zero at the edge - smoothly, by construction - rather
                // than an unrelated clamp cutting the slope off flat.
                foot = Mathf.Max(Mathf.Min(foot, HexRayLimit(k.at, new Vector2(Mathf.Sin(ang), Mathf.Cos(ang))) * 0.95f), k.top * 1.05f);
                float y;
                if (dist >= k.top)
                {
                    t = 1f - Mathf.Clamp01((dist - k.top) / (foot - k.top));
                    if (t <= 0f) return 0f;
                    y = k.height * Mathf.Pow(t, k.profile);
                }
                else
                {
                    t = 1f;
                    float s = dist / k.top;
                    if (k.crater == Crater.None) y = k.height + k.top * k.crown * (1f - s * s);
                    else
                    {
                        float floorY = k.height * (1f - k.craterDepth);
                        if (s <= k.craterInset) { y = floorY; floor = true; }
                        else y = Mathf.Lerp(floorY, k.height, Mathf.SmoothStep(0f, 1f, (s - k.craterInset) / (1f - k.craterInset)));
                    }
                }
                if (k.breach > 0f)
                {
                    float w = Mathf.Pow(Mathf.Max(0f, Mathf.Cos(Mathf.DeltaAngle(ang * Mathf.Rad2Deg, k.breachAt) * Mathf.Deg2Rad)), 3f);
                    y *= 1f - k.breach * w * t;
                }
                return y;
            }

            public float PeakHeight(Peak k, Vector2 p) => k.baseY + PeakY(k, p, out _, out _);

            // Ridged noise, 0..1: crests and hollows on the flanks, as the ranges' relief
            float Ridged(Vector2 p)
            {
                float v = 0f, amp = 0.5f, freq = 2.6f / size, max = 0f;
                for (int o = 0; o < 5; o++)
                {
                    float r = 1f - Mathf.Abs(Mathf.PerlinNoise(seed + p.x * freq + o * 17.3f, seed * 0.6f + p.y * freq - o * 9.1f) * 2f - 1f);
                    v += r * r * amp; max += amp;
                    amp *= 0.5f; freq *= 2.1f;
                }
                return v / max;
            }

            static float SMax(float a, float b, float k)
            {
                float h = Mathf.Max(k - Mathf.Abs(a - b), 0f) / k;
                return Mathf.Max(a, b) + h * h * k * 0.25f;
            }

            static float FlowMask(Flow f, Vector2 p, out float along)
            {
                var q = p - f.from;
                along = Vector2.Dot(q, f.dir) / f.length;
                if (along < -0.1f || along > 1.1f) return 0f;
                var side = new Vector2(f.dir.y, -f.dir.x);
                float wiggle = (Mathf.PerlinNoise(f.seed, along * 3f) - 0.5f) * 2.4f * f.width;
                float lat = Mathf.Abs(Vector2.Dot(q, side) - wiggle);
                float w = f.width * (0.7f + 0.6f * Mathf.PerlinNoise(f.seed + 5f, along * 6f))
                        * (f.glowing ? Mathf.Lerp(1f, 0.55f, along) : Mathf.Lerp(0.6f, 1.15f, along));
                float m = 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(w * 0.55f, w, lat));
                m *= Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(-0.06f, 0.04f, along))
                   * (1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.92f, 1.04f, along)));
                return m;
            }

            public Sample Eval(Vector2 p)
            {
                var s = new Sample { peak = -1 };
                float h = 0f, best = float.MinValue;
                for (int i = 0; i < peaks.Count; i++)
                {
                    var k = peaks[i];
                    float y = PeakY(k, p, out float t, out bool floor);
                    if (t <= 0f) continue;
                    y += k.baseY;
                    h = s.peak < 0 ? y : SMax(h, y, 0.05f * size);
                    if (y > best) { best = y; s.peak = i; s.t = t; s.floor = floor; }
                }
                if (s.peak >= 0)
                {
                    var k = peaks[s.peak];
                    // relief strongest midway up the flanks, faint on the floor and at the foot
                    float mid = s.floor ? 0.1f : s.t >= 1f ? 0.3f : 0.35f + 0.65f * 4f * s.t * (1f - s.t);
                    float foot = Mathf.SmoothStep(0f, 1f, s.t / 0.2f);
                    h += (Ridged(p) - 0.45f) * 0.24f * k.height * k.rough * mid * foot;
                    if (k.gullies > 0 && s.t < 1f)
                    {
                        var d = p - k.at;
                        float a = Mathf.Atan2(d.x, d.y);
                        float wobble = 2.2f * (Mathf.PerlinNoise(k.seed + Mathf.Cos(a) * 1.5f + s.t * 1.5f, k.seed * 0.4f + Mathf.Sin(a) * 1.5f) - 0.5f);
                        float v = Mathf.Abs(Mathf.Sin(a * k.gullies * 0.5f + wobble)); // 0 in a gully's bed, 1 on the spur between
                        float cut = (1f - v) * (1f - v) - 0.35f;
                        h -= cut * Mathf.Sin(s.t * Mathf.PI) * (0.6f + 0.4f * s.t) * 0.09f * k.height * k.rough;
                    }
                }
                foreach (var f in flows)
                {
                    float m = FlowMask(f, p, out float along);
                    if (m <= s.flow) continue;
                    s.flow = m;
                    s.glow = f.glowing ? 1f - 0.75f * along : Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.82f, 0.98f, along));
                }
                h += s.flow * 0.01f * size; // a flow's thickness
                // The tile's own ground falls away to the rim in a hex-shaped ramp (flat middle, then the slope to
                // the neighbours); with only a cone on it, the ramp stood out as a hexagonal, cliff-rocked flank
                // round the cone. Fill it up to the flat top inside a circle and let the fill die away toward
                // the edge midpoints: the cone then stands on a round mound that meets the rim all round
                float ramp = Ground(p);
                if (ramp < 0f) h += -ramp * (1f - Mathf.SmoothStep(0.55f, 1f, p.magnitude / apothem));
                // down to the tile surface at the hex's edge, where the neighbours' ground carries on.
                // PeakY now caps each cone's own foot inside the boundary, so by here h is already at
                // (or very near) zero this close in; this is just a backstop for relief/gully/flow terms
                // added above, not the main defence against the hex-cliff look any more.
                float edge = float.MaxValue;
                foreach (var n in edgeNormals) edge = Mathf.Min(edge, apothem - Vector2.Dot(p, n));
                h *= Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(edge / (0.1f * apothem)));
                s.y = h;
                return s;
            }

            static float Step(float a, float b, float x) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, x));

            Color ColorAt(Sample s, Vector2 p, float rel, float up, float y, out float bare)
            {
                var k = s.peak >= 0 ? peaks[s.peak] : null;
                Color ash = k?.ash ?? Ash, rock = k?.rock ?? ConeRock;
                float patch = Mathf.PerlinNoise(seed + p.x / size * 6f, seed - p.y / size * 6f);
                float fine  = Mathf.PerlinNoise(seed * 0.6f + p.x / size * 17f, seed + p.y / size * 17f);
                // ash and scree low down and on gentle ground, bare rock on steep faces and up high
                var col = Color.Lerp(ash, rock, Step(0.2f, 0.7f, rel + (patch - 0.5f) * 0.3f));
                col = Color.Lerp(col, rock * 0.85f, Step(0.75f, 0.35f, up));
                col = Color.Lerp(col, ash * 1.15f, 0.5f * Step(0.62f, 0.75f, patch) * Step(0.5f, 0.7f, up));
                // layers of lava and ash laid down eruption after eruption
                float layer = Mathf.Abs(Mathf.Repeat(y / (0.08f * size) + patch * 1.2f, 2f) - 1f);
                col *= Mathf.Lerp(0.86f, 1.06f, Step(0.25f, 0.75f, layer));
                if (s.floor) col = Color.Lerp(col, ash * 0.75f, 0.7f);
                float snow = k == null ? 0f : Step(k.snowline - 0.04f, k.snowline + 0.04f, rel + (patch - 0.5f) * 0.25f) * Step(0.12f, 0.3f, up);
                col = Color.Lerp(col, Color.Lerp(Snow, Snow * 0.88f, patch), snow);
                col *= (0.94f + 0.12f * fine) * Mathf.Lerp(0.82f, 1.04f, up);
                bare = 1f - snow;
                if (s.flow > 0f)
                {
                    // dark crust, glowing where it still runs
                    var crust = Color.Lerp(Basalt, Basalt * 1.25f, fine);
                    var lava = Color.Lerp(crust, Lava * (0.7f + 0.35f * fine), s.glow);
                    col = Color.Lerp(col, lava, s.flow);
                    bare *= 1f - s.flow;
                }
                col.a = 1f;
                return col;
            }

            // The surface over the whole hex, its crater lakes and lava lakes
            public void Build(Builder b)
            {
                // lava streams from the rims of the cones that have them
                foreach (var k in peaks)
                    for (int i = 0; i < k.streams; i++)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        var dir = new Vector2(Mathf.Sin(a), Mathf.Cos(a));
                        AddFlow(k.at + dir * k.top * 0.95f, dir, (k.radius - k.top) * k.streamReach * Range(rng, 0.8f, 1.15f), 0.032f * size, true);
                    }

                const int n = 48; // lattice steps along each edge, as the ranges
                var corners = new Vector2[6];
                for (int i = 0; i < 6; i++)
                {
                    float a = 60f * i * Mathf.Deg2Rad;
                    corners[i] = new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * size;
                }
                float eps = apothem / n * 0.5f;
                float Y(Vector2 p, out Sample s)
                {
                    s = Eval(p);
                    return s.y > 0.0005f * size ? Ground(p) + s.y : Ground(p) - 0.02f * size;
                }
                float tallest = 0f;
                foreach (var k in peaks) tallest = Mathf.Max(tallest, k.baseY + k.height);
                tallest = Mathf.Max(tallest, 0.05f * size);

                var pos = new Vector3[n + 1, n + 1];
                var nrm = new Vector3[n + 1, n + 1];
                var col = new Color[n + 1, n + 1];
                var bare = new float[n + 1, n + 1];
                var index = new int[n + 1, n + 1];
                int Vertex(int u, int v)
                {
                    if (index[u, v] >= 0) return index[u, v];
                    index[u, v] = b.AddVertex(pos[u, v], nrm[u, v], col[u, v]);
                    b.SetBand(index[u, v], bare[u, v], 3f); // palette 3: rock grain per pixel, as the ranges
                    return index[u, v];
                }
                void Tri(int u0, int v0, int u1, int v1, int u2, int v2)
                {
                    var c = (pos[u0, v0] + pos[u1, v1] + pos[u2, v2]) / 3f;
                    if (c.y - Ground(new Vector2(c.x, c.z)) < -0.01f * size) return; // sunk under the tile: never seen
                    b.AddSharedTri(Vertex(u0, v0), Vertex(u1, v1), Vertex(u2, v2), c + Vector3.down * size);
                }
                for (int i = 0; i < 6; i++)
                {
                    var ca = corners[i]; var cb = corners[(i + 1) % 6];
                    for (int u = 0; u <= n; u++)
                    for (int v = 0; v <= n - u; v++)
                    {
                        var at = (ca * u + cb * v) / n;
                        float y = Y(at, out var s);
                        pos[u, v] = new Vector3(at.x, y, at.y);
                        float hx = Y(at + new Vector2(eps, 0f), out _) - y, hz = Y(at + new Vector2(0f, eps), out _) - y;
                        nrm[u, v] = new Vector3(-hx, eps, -hz).normalized;
                        // the colour goes by the slope over a few lattice steps, in broad patches
                        float w = eps * 5f;
                        float wx = Y(at + new Vector2(w, 0f), out _) - Y(at - new Vector2(w, 0f), out _);
                        float wz = Y(at + new Vector2(0f, w), out _) - Y(at - new Vector2(0f, w), out _);
                        float up = new Vector3(-wx, 2f * w, -wz).normalized.y;
                        col[u, v] = ColorAt(s, at, (y - Ground(at)) / tallest, up, y, out bare[u, v]);
                        index[u, v] = -1;
                    }
                    for (int u = 0; u < n; u++)
                    for (int v = 0; v < n - u; v++)
                    {
                        Tri(u, v, u + 1, v, u, v + 1);
                        if (u + v + 2 <= n) Tri(u + 1, v, u + 1, v + 1, u, v + 1);
                    }
                }

                // crater lakes and lava lakes on the floors, with an uneven shore
                foreach (var k in peaks)
                {
                    if (k.crater is not (Crater.Lava or Crater.Water)) continue;
                    float r = k.top * k.craterInset * k.lakeInset;
                    if (r < 0.01f * size) continue;
                    const int sides = 28;
                    var ring = new Vector3[sides];
                    float y = float.MinValue;
                    for (int i = 0; i < sides; i++)
                    {
                        float a = i / (float)sides * Mathf.PI * 2f;
                        float rr = r * (k.lakeInset < 1f ? 1f + (Mathf.PerlinNoise(k.seed * 0.9f + Mathf.Cos(a) * 1.4f, k.seed + Mathf.Sin(a) * 1.4f) - 0.5f) * 0.45f : 0.98f);
                        var p = k.at + new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * rr;
                        ring[i] = new Vector3(p.x, 0f, p.y);
                        y = Mathf.Max(y, HeightAt(p * 0.5f + k.at * 0.5f));
                    }
                    y = Mathf.Max(y, HeightAt(k.at)) + 0.004f * size;
                    var mid = new Vector3(k.at.x, y, k.at.y);
                    var fill = k.crater == Crater.Lava ? Lava : CraterLake;
                    for (int i = 0; i < sides; i++)
                    {
                        var p0 = ring[i]; p0.y = y; var p1 = ring[(i + 1) % sides]; p1.y = y;
                        b.AddTri(mid, p0, p1, fill * Range(rng, 0.92f, 1.05f), mid + Vector3.down);
                    }
                }
            }
        }
    }
}
