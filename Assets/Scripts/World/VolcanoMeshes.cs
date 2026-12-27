using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // The shapes a volcano prop can take, so no two volcanic peaks look alike
    public enum VolcanoForm
    {
        Strato,       // steep concave cone, lava lake, lava down the gullies, a side cone
        Snowcapped,   // tall, smooth and symmetrical with a snowy summit (Fuji); a quiet crater
        Shield,       // stepped lava shield: a broad apron of old flows, a summit shield with a glowing pit crater, rift spatter cones (Hawaii)
        CinderField,  // a steep scoria cone with a deep bowl, little cones beside it, black lava field
        Caldera,      // a collapsed summit: jagged ring of cliffs round a crater lake with an island cone
        Twin,         // two cones grown together, one active, one dormant
        Somma,        // a young cone inside the breached rim of an older, bigger one (Vesuvius)
        LavaDome,     // a cluster of bulging domes of stiff lava bristling with spines, no crater
        Fissure,      // a row of spatter cones along a glowing rift (Iceland)
    }

    public static partial class MapFeatureMeshes
    {
        static readonly Color Scoria     = new(0.40f, 0.21f, 0.16f); // cinder oxidised red by the vent's hot gas
        static readonly Color Cinder     = new(0.25f, 0.24f, 0.24f); // fresh basaltic cinder: dark grey
        static readonly Color Dacite     = new(0.50f, 0.45f, 0.43f);
        static readonly Color CraterLake = new(0.16f, 0.50f, 0.60f);
        static readonly Color OldSlope   = new(0.40f, 0.42f, 0.30f); // an old, weathered rim, part grown over
        static readonly Color ConeRock   = new(0.33f, 0.30f, 0.28f); // weathered lava: darker than the ranges' rock, not black

        // Where each volcano mesh's active vent is (in the mesh's space), for its smoke and eruptions
        static readonly Dictionary<Mesh, Vector3> vents = new();

        public static bool TryGetVent(Mesh mesh, out Vector3 vent)
        {
            vent = default;
            return mesh != null && vents.TryGetValue(mesh, out vent);
        }

        static void RegisterVent(Mesh mesh, Vector3 vent)
        {
            if (vents.Count > 512)
            {
                var gone = new List<Mesh>();
                foreach (var m in vents.Keys) if (m == null) gone.Add(m);
                foreach (var m in gone) vents.Remove(m);
            }
            vents[mesh] = vent;
        }

        // A random form; snowy cones where it is cold, none under the sea. inRange: the volcano's tile
        // is joined to mountains, so only the tall forms (a low field of cones would be lost among the peaks)
        public static VolcanoForm PickVolcanoForm(System.Random rng, bool cold, bool underwater, bool inRange = false)
        {
            var forms = new List<(VolcanoForm form, float weight)>
            {
                (VolcanoForm.Strato, 1.2f), (VolcanoForm.Shield, 1f), (VolcanoForm.CinderField, 0.9f),
                (VolcanoForm.Caldera, 0.8f), (VolcanoForm.Twin, 0.9f), (VolcanoForm.Somma, 0.7f),
                (VolcanoForm.LavaDome, 0.7f), (VolcanoForm.Fissure, 0.7f),
            };
            if (!underwater) forms.Add((VolcanoForm.Snowcapped, cold ? 3f : 0.7f));
            if (inRange) forms.RemoveAll(f => f.form is VolcanoForm.Shield or VolcanoForm.CinderField or VolcanoForm.LavaDome or VolcanoForm.Fissure);
            float total = 0f;
            foreach (var f in forms) total += f.weight;
            float pick = Range(rng, 0f, total);
            foreach (var f in forms) { pick -= f.weight; if (pick <= 0f) return f.form; }
            return VolcanoForm.Strato;
        }

        enum Crater { Lava, Water, Dry, None }

        // One cone of a volcano. Everything is in the volcano mesh's space.
        sealed class Cone
        {
            public Vector3 at;
            public float radius, height, top;
            public int sides = 40, rings = 14;
            public float ridge = 0.22f, jitter = 0.05f, profile = 1.7f, rough = 1f;
            public Crater crater = Crater.Lava;
            public float craterDepth = 0.12f, craterInset = 0.6f;
            public float lakeInset = 1f;        // how much of a crater lake's floor the water covers (1: all; less leaves a rocky shore)
            public int streams;
            public float streamReach = 0.4f;    // how far down the slope lava streams run (0..1)
            public float snowline = 2f;         // height (0..1) above which steep-enough faces are snow
            public bool parasite;
            public Color ash = Ash, rock = ConeRock;
            public int blocks = 12;
            public float breach, breachAt;      // how much of the rim one side has lost (0..1), and which way (degrees)
            public Color? cover;                // if set, what grows on every gentle face (karst towers' jungle)
            public int gullies;                 // erosion gullies (barrancos) running down from the summit, as the ranges' valleys
        }

        // Builds a cone; returns its vent (the middle of its crater floor, or its summit).
        static Vector3 AddVolcanoCone(Builder b, System.Random rng, float size, Cone c, System.Func<Vector2, float> groundAt)
        {
            int sides = c.sides, rings = c.rings;
            float h = c.height;
            var below = c.at + Vector3.down * Mathf.Max(h, 0.2f * size);
            var g = ConeGrid(rng, c.at, c.radius, h, c.top, sides, rings, c.ridge, c.jitter, c.profile, out var spokes);

            // a breached rim: one side worn or blown away, lower the further up the slope
            if (c.breach > 0f)
                for (int k = 1; k <= rings; k++)
                for (int i = 0; i < sides; i++)
                {
                    var p = g[k, i];
                    float a = Mathf.Atan2(p.x - c.at.x, p.z - c.at.z) * Mathf.Rad2Deg;
                    float w = Mathf.Pow(Mathf.Max(0f, Mathf.Cos(Mathf.DeltaAngle(a, c.breachAt) * Mathf.Deg2Rad)), 3f);
                    p.y = c.at.y + (p.y - c.at.y) * (1f - c.breach * w * (k / (float)rings));
                    g[k, i] = p;
                }
            if (groundAt != null)
                for (int i = 0; i < sides; i++)
                    g[0, i].y = Mathf.Min(g[0, i].y, groundAt(new Vector2(g[0, i].x, g[0, i].z)) - 0.01f);

            // rough, faceted slopes: two octaves of noise push the flanks in and out and lift or sink
            // them, strongest low down; the rim stays fairly true for the crater
            float seed = Range(rng, 0f, 100f);
            for (int k = 1; k <= rings; k++)
            {
                float t = k / (float)rings;
                float rough = Mathf.Lerp(1f, 0.35f, t) * c.rough;
                for (int i = 0; i < sides; i++)
                {
                    float a  = i / (float)sides * Mathf.PI * 2f;
                    float ca = Mathf.Cos(a), sa = Mathf.Sin(a);
                    float n1 = Mathf.PerlinNoise(seed + ca * 2.2f + t * 2.5f, seed * 0.7f + sa * 2.2f) - 0.5f;
                    float n2 = Mathf.PerlinNoise(seed * 1.3f + ca * 6.5f + t * 8f, seed + sa * 6.5f + t * 5f) - 0.5f;
                    var p = g[k, i];
                    var radial = new Vector3(p.x - c.at.x, 0f, p.z - c.at.z);
                    if (radial.sqrMagnitude > 1e-8f)
                        p += radial.normalized * (n1 * 0.09f + n2 * 0.05f) * c.radius * 1.7f * rough;
                    p.y += (n1 * 0.03f + n2 * 0.045f) * h * rough;
                    g[k, i] = p;
                }
            }

            // ease out the point-to-point jitter (twice over, ring by ring), keeping the broad ridges,
            // gullies and noise above: otherwise each bump shows as a facet even when smooth-shaded
            var smooth = new Vector3[sides];
            for (int pass = 0; pass < 2; pass++)
            for (int k = 1; k < rings; k++)
            {
                for (int i = 0; i < sides; i++)
                    smooth[i] = (g[k, (i + sides - 1) % sides] + 2f * g[k, i] + g[k, (i + 1) % sides]
                                 + g[k - 1, i] * 0.5f + g[k + 1, i] * 0.5f) / 5f;
                for (int i = 0; i < sides; i++)
                {
                    // keep the ring's height (its profile), smooth its outline and its bumps
                    var q = g[k, i];
                    g[k, i] = new Vector3(Mathf.Lerp(q.x, smooth[i].x, 0.7f), Mathf.Lerp(q.y, smooth[i].y, 0.5f), Mathf.Lerp(q.z, smooth[i].z, 0.7f));
                }
            }

            // gullies cut down the slopes, deepest midway, fading out at the rim and the foot
            if (c.gullies > 0)
                for (int k = 1; k < rings; k++)
                {
                    float t = k / (float)rings;
                    float depth = Mathf.Sin(t * Mathf.PI) * (0.6f + 0.4f * t);
                    for (int i = 0; i < sides; i++)
                    {
                        float a = i / (float)sides * Mathf.PI * 2f;
                        float wobble = 2.2f * (Mathf.PerlinNoise(seed + Mathf.Cos(a) * 1.5f + t * 1.5f, seed * 0.4f + Mathf.Sin(a) * 1.5f) - 0.5f);
                        float v = Mathf.Abs(Mathf.Sin(a * c.gullies * 0.5f + wobble)); // 0 in a gully's bed, 1 on the spur between
                        float cut = (1f - v) * (1f - v) - 0.35f;
                        var p = g[k, i];
                        var radial = new Vector3(p.x - c.at.x, 0f, p.z - c.at.z);
                        if (radial.sqrMagnitude < 1e-8f) continue;
                        p -= radial.normalized * cut * depth * 0.07f * c.radius;
                        p.y -= cut * depth * 0.03f * h;
                        g[k, i] = p;
                    }
                }

            // smooth-shaded slopes (as the mountain ranges, CreateMassif): each grid point gets the
            // normal of the surface around it and a colour from smooth noise, never a random shade
            // per triangle, so the cone reads as one landform rather than a mosaic of facets. Ash and
            // scree on gentle ground, bare rock on steep faces and toward the summit, in soft
            // patches; snow above the snowline on all but the steepest faces
            var nrm = new Vector3[rings + 1, sides];
            for (int k = 0; k < rings; k++)
            for (int i = 0; i < sides; i++)
            {
                int j = (i + 1) % sides;
                void Accumulate(Vector3 p0, Vector3 p1, Vector3 p2, int k0, int i0, int k1, int i1, int k2, int i2)
                {
                    var fn = Vector3.Cross(p1 - p0, p2 - p0);
                    if (Vector3.Dot(fn, (p0 + p1 + p2) / 3f - below) < 0f) fn = -fn;
                    nrm[k0, i0] += fn; nrm[k1, i1] += fn; nrm[k2, i2] += fn;
                }
                Accumulate(g[k, i], g[k, j], g[k + 1, j], k, i, k, j, k + 1, j);
                Accumulate(g[k, i], g[k + 1, j], g[k + 1, i], k, i, k + 1, j, k + 1, i);
            }
            static float Step(float a, float b, float x) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, x));
            Color ColorAt(Vector3 p, float up, out float bare)
            {
                float t  = Mathf.Clamp01((p.y - c.at.y) / Mathf.Max(h, 1e-4f));
                float patch = Mathf.PerlinNoise(seed + p.x / size * 6f, seed - p.z / size * 6f);
                float fine  = Mathf.PerlinNoise(seed * 0.6f + p.x / size * 17f, seed + p.z / size * 17f);
                var ground = Color.Lerp(c.ash, c.rock, Step(0.2f, 0.7f, t + (patch - 0.5f) * 0.3f));
                var col = Color.Lerp(ground, c.rock * 0.85f, Step(0.75f, 0.35f, up));
                col = Color.Lerp(col, c.ash * 1.15f, 0.5f * Step(0.62f, 0.75f, patch) * Step(0.5f, 0.7f, up));
                // layers of lava and ash laid down eruption after eruption, wavering round the cone
                float layer = Mathf.Abs(Mathf.Repeat((p.y - c.at.y) / Mathf.Max(0.08f * size, 1e-4f) + patch * 1.2f, 2f) - 1f);
                col *= Mathf.Lerp(0.86f, 1.06f, Step(0.25f, 0.75f, layer));
                float snow = Step(c.snowline - 0.04f, c.snowline + 0.04f, t + (patch - 0.5f) * 0.25f)
                           * Step(0.12f, 0.3f, up);
                col = Color.Lerp(col, Color.Lerp(Snow, Snow * 0.88f, patch), snow);
                bare = 1f - snow;
                if (c.cover is Color cov)
                {
                    float covered = Step(0.55f, 0.7f, up);
                    col = Color.Lerp(col, Color.Lerp(cov, cov * 0.8f, patch), covered);
                    bare *= 1f - covered;
                }
                col *= (0.94f + 0.12f * fine) * Mathf.Lerp(0.82f, 1.04f, up);
                col.a = 1f;
                return col;
            }
            // (the colour goes by the slope over a few grid steps, so it changes in broad patches
            // rather than flickering from point to point)
            var idx = new int[rings + 1, sides];
            for (int k = 0; k <= rings; k++)
            for (int i = 0; i < sides; i++)
            {
                var n = nrm[k, i].sqrMagnitude > 1e-12f ? nrm[k, i].normalized : Vector3.up;
                var wide = Vector3.zero;
                for (int dk = -1; dk <= 1; dk++)
                for (int di = -2; di <= 2; di++)
                {
                    int kk = Mathf.Clamp(k + dk, 0, rings);
                    var m = nrm[kk, (i + di + sides) % sides];
                    if (m.sqrMagnitude > 1e-12f) wide += m.normalized;
                }
                float up = wide.sqrMagnitude > 1e-12f ? wide.normalized.y : n.y;
                idx[k, i] = b.AddVertex(g[k, i], n, ColorAt(g[k, i], up, out float bare));
                b.SetBand(idx[k, i], bare, 3f); // palette 3: rock grain per pixel, as on the mountains (CreateMassif)
            }
            for (int k = 0; k < rings; k++)
            for (int i = 0; i < sides; i++)
            {
                int j = (i + 1) % sides;
                b.AddSharedTri(idx[k, i], idx[k, j], idx[k + 1, j], below);
                b.AddSharedTri(idx[k, i], idx[k + 1, j], idx[k + 1, i], below);
            }

            // blocks of lava and tephra strewn over the flanks
            for (int n = c.blocks; n > 0; n--)
            {
                int k = rng.Next(1, Mathf.Max(2, rings * 3 / 4));
                int i = rng.Next(sides);
                var at = Vector3.Lerp(g[k, i], g[k, (i + 1) % sides], Range(rng, 0f, 1f));
                AddRock(b, rng, at, c.radius * Range(rng, 0.02f, 0.05f), rng.NextDouble() < 0.6 ? c.rock : c.ash);
            }

            float rimY = 0f;
            for (int i = 0; i < sides; i++) rimY += g[rings, i].y / sides;
            var centre = new Vector3(c.at.x, rimY, c.at.z);
            if (c.crater == Crater.None)
            {
                // a closed, lumpy summit
                var apex = centre + Vector3.up * c.top * 0.6f;
                for (int i = 0; i < sides; i++)
                    b.AddTri(g[rings, i], g[rings, (i + 1) % sides], apex, Shade(rng, c.rock, 0.08f), below);
                return apex;
            }

            // crater: an inner wall down to a lava lake, a crater lake or a dry floor
            float floorY = rimY - c.craterDepth * h;
            var floor = new Vector3[sides];
            for (int i = 0; i < sides; i++)
            {
                var p = g[rings, i];
                floor[i] = new Vector3(c.at.x + (p.x - c.at.x) * c.craterInset, floorY, c.at.z + (p.z - c.at.z) * c.craterInset);
            }
            var fill = c.crater switch { Crater.Lava => Lava, Crater.Water => CraterLake, _ => c.ash * 0.75f };
            var mid = new Vector3(c.at.x, floorY, c.at.z);
            // a lake smaller than the floor: an uneven shoreline, the water a little below a shelf
            // of scree and rock that slopes gently down to it
            bool shore = c.crater == Crater.Water && c.lakeInset < 1f;
            var water = floor;
            if (shore)
            {
                water = new Vector3[sides];
                float waterY = floorY - 0.03f * c.craterDepth * h;
                for (int i = 0; i < sides; i++)
                {
                    float a = i / (float)sides * Mathf.PI * 2f;
                    float k = c.lakeInset * (1f + (Mathf.PerlinNoise(seed * 0.9f + Mathf.Cos(a) * 1.4f, seed + Mathf.Sin(a) * 1.4f) - 0.5f) * 0.45f);
                    water[i] = new Vector3(c.at.x + (floor[i].x - c.at.x) * k, waterY, c.at.z + (floor[i].z - c.at.z) * k);
                }
                mid.y = waterY;
            }
            for (int i = 0; i < sides; i++)
            {
                int j = (i + 1) % sides;
                var outside = (g[rings, i] + g[rings, j]) * 0.5f;
                outside = new Vector3(c.at.x + (outside.x - c.at.x) * 3f, floorY, c.at.z + (outside.z - c.at.z) * 3f);
                b.AddQuad(g[rings, i], g[rings, j], floor[j], floor[i], Shade(rng, c.rock * 0.7f, 0.04f), outside);
                if (shore)
                    b.AddQuad(floor[i], floor[j], water[j], water[i],
                              Shade(rng, Color.Lerp(c.rock, c.ash, Mathf.PerlinNoise(seed + i * 0.3f, seed * 0.5f)) * 0.85f, 0.05f), mid + Vector3.down);
                b.AddTri(mid, water[i], water[j], fill * Range(rng, 0.9f, 1.08f), mid + Vector3.down);
            }

            // lava streams follow the deepest gullies from the rim partway down the slope
            if (c.crater == Crater.Lava && c.streams > 0)
            {
                var order = new List<int>();
                for (int i = 0; i < sides; i++) order.Add(i);
                order.Sort((x, y) => spokes[x].CompareTo(spokes[y]));
                for (int n = 0; n < c.streams; n++)
                {
                    int end = Mathf.Clamp(Mathf.RoundToInt(rings * (1f - c.streamReach * Range(rng, 0.7f, 1.15f))), 0, rings - 1);
                    AddLavaStream(b, rng, g, order[n * sides / (c.streams + 1)], rings, end, size, below);
                }
            }

            // a parasitic cone low on a flank
            if (c.parasite)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                var pc  = c.at + dir * c.radius * 0.72f + Vector3.up * h * Mathf.Pow(0.25f, c.profile);
                AddVolcanoCone(b, rng, size, new Cone
                {
                    at = pc, radius = 0.2f * c.radius, height = 0.22f * c.radius, top = 0.07f * c.radius, sides = 10, rings = 3,
                    ridge = 0.1f, jitter = 0.06f, profile = 1.2f, rough = 0.4f, crater = Crater.Dry, craterDepth = 0.4f,
                    ash = c.ash, rock = c.rock, blocks = 0,
                }, null);
            }
            return mid;
        }

        // A volcano of the given form (or a random one) filling the tile: its cones laid out on one
        // smooth surface over the hex (VolcanoField), as finely built as the mountain ranges, with
        // what stands on it added on top. heightScale scales its height; groundAt gives the tile
        // surface height at a point, so the foot follows it. Its active vent is registered for the
        // smoke and eruptions (TryGetVent).
        public static Mesh CreateVolcano(System.Random rng, float size, float heightScale, System.Func<Vector2, float> groundAt = null,
                                         VolcanoForm? form = null, bool underwater = false)
        {
            var f = form ?? PickVolcanoForm(rng, false, underwater);
            if (underwater && f == VolcanoForm.Snowcapped) f = VolcanoForm.Strato;
            var b = new Builder();
            float h = size * Range(rng, 0.8f, 1.0f) * heightScale;
            float turn = Range(rng, 0f, 360f);
            Vector2 Along(float x, float z) { var v = Quaternion.Euler(0f, turn, 0f) * new Vector3(x, 0f, z) * size; return new Vector2(v.x, v.z); }
            static Vector2 Dir(float a) => new(Mathf.Sin(a), Mathf.Cos(a));
            var field = new VolcanoField(rng, size, groundAt);
            var lake = underwater ? Crater.Dry : Crater.Water;
            Peak main;
            var after = new List<System.Action>(); // what stands on the surface, once it is there
            bool boulders = true;

            switch (f)
            {
                case VolcanoForm.Snowcapped:
                    main = field.Add(new Peak
                    {
                        radius = 0.8f * size, height = h * 1.15f, top = 0.09f * size, profile = 2.1f, ridge = 0.14f, rough = 0.8f,
                        crater = Crater.Dry, craterDepth = 0.05f, snowline = 0.55f, gullies = rng.Next(18, 26),
                    });
                    break;

                case VolcanoForm.Shield:
                {
                    // a broad apron of old flows ending in a shoulder, a steeper summit shield with a
                    // glowing pit crater, spatter cones along a rift, a tongue of fresh black lava
                    float shoulder = h * 0.3f;
                    var apron = field.Add(new Peak
                    {
                        radius = 0.82f * size, height = shoulder, top = 0.42f * size, profile = 0.9f, ridge = 0.16f,
                        crater = Crater.None, crown = 0.03f, gullies = rng.Next(14, 20), rough = 0.8f,
                    });
                    main = field.Add(new Peak
                    {
                        baseY = shoulder - 0.012f * size, radius = 0.46f * size, height = h * 0.34f, top = 0.15f * size, profile = 1.3f,
                        ridge = 0.16f, crater = Crater.Lava, craterDepth = 0.35f, craterInset = 0.7f, streams = rng.Next(2, 4), streamReach = 0.85f,
                    });
                    float riftAt = Range(rng, 0f, Mathf.PI * 2f);
                    for (int i = rng.Next(2, 4); i > 0; i--)
                    {
                        var p = Dir(riftAt + (i - 1.5f) * 0.32f) * Range(rng, 0.5f, 0.62f) * size;
                        field.Add(new Peak
                        {
                            at = p, baseY = field.PeakHeight(apron, p) - 0.005f * size, radius = Range(rng, 0.07f, 0.11f) * size,
                            height = h * Range(rng, 0.08f, 0.14f), top = 0.03f * size, profile = 1.1f, ridge = 0.1f, rough = 0.5f,
                            crater = Crater.Lava, craterDepth = 0.25f,
                        });
                    }
                    float away = riftAt + Mathf.PI * Range(rng, 0.6f, 1.4f);
                    field.AddFlow(Dir(away) * 0.42f * size, Dir(away + Range(rng, -0.2f, 0.2f)), 0.42f * size, 0.07f * size, false);
                    boulders = false;
                    break;
                }

                case VolcanoForm.CinderField:
                {
                    // a scoria cone: a broad, truncated cone of loose cinder with a wide shallow bowl, dark
                    // grey low down, rusty red toward the rim; little cones beside it; a black lava field
                    var at = Along(Range(rng, -0.08f, 0.08f), Range(rng, -0.08f, 0.08f));
                    main = field.Add(new Peak
                    {
                        at = at, radius = 0.44f * size, height = Mathf.Min(h * 0.26f, 0.3f * size), top = 0.15f * size, profile = 1.3f,
                        ridge = 0.05f, rough = 0.3f, crater = Crater.Dry, craterDepth = 0.16f, craterInset = 0.62f, ash = Cinder, rock = Scoria,
                    });
                    for (int i = rng.Next(1, 3); i > 0; i--)
                    {
                        var p = Along(Mathf.Sin(i * 2.3f + turn) * 0.62f, Mathf.Cos(i * 2.3f + turn) * 0.62f);
                        float r = Range(rng, 0.1f, 0.14f) * size;
                        field.Add(new Peak
                        {
                            at = p, radius = r, height = r * Range(rng, 0.45f, 0.6f), top = 0.4f * r, profile = 1.2f, ridge = 0.06f, rough = 0.25f,
                            crater = Crater.Dry, craterDepth = 0.2f, craterInset = 0.55f, ash = Cinder, rock = Scoria * 0.9f,
                        });
                    }
                    float away = Range(rng, 0f, Mathf.PI * 2f);
                    field.AddFlow(at + Dir(away) * 0.36f * size, Dir(away), 0.45f * size, 0.1f * size, false);
                    var cone = main;
                    after.Add(() =>
                    {
                        // scree and spatter bombs fallen back into the bowl
                        for (int i = rng.Next(5, 8); i > 0; i--)
                        {
                            var p = cone.at + Dir(Range(rng, 0f, Mathf.PI * 2f)) * Range(rng, 0.01f, 0.08f) * size;
                            AddRock(b, rng, new Vector3(p.x, field.HeightAt(p), p.y), size * Range(rng, 0.012f, 0.026f),
                                    Shade(rng, rng.NextDouble() < 0.5 ? Scoria * 0.8f : Cinder, 0.08f));
                        }
                    });
                    break;
                }

                case VolcanoForm.Caldera:
                {
                    // a broad, jagged rim round a collapsed summit, its walls down to a rocky floor with a
                    // lake well inside the rim, and a young cone rising out of the lake
                    var rim = field.Add(new Peak
                    {
                        radius = 0.8f * size, height = h * 0.5f, top = 0.36f * size, profile = 1.25f, ridge = 0.28f, gullies = rng.Next(16, 24),
                        crater = lake, craterDepth = 0.4f, craterInset = 0.78f, lakeInset = 0.62f,
                        ash = Color.Lerp(Ash, OldSlope, underwater ? 0f : 0.35f),
                    });
                    main = field.Add(new Peak
                    {
                        at = Along(Range(rng, -0.04f, 0.04f), Range(rng, -0.04f, 0.04f)), baseY = rim.FloorY - 0.01f * size,
                        radius = 0.085f * size, height = h * 0.15f, top = 0.03f * size, profile = 1.2f, ridge = 0.1f, rough = 0.5f,
                        crater = Crater.Dry, craterDepth = 0.15f,
                    });
                    boulders = false;
                    break;
                }

                case VolcanoForm.Twin:
                {
                    // two cones whose flanks merge in a saddle: the taller one active
                    main = field.Add(new Peak
                    {
                        at = Along(-0.18f, Range(rng, -0.06f, 0.06f)), radius = 0.64f * size, height = h * 0.85f, top = 0.11f * size,
                        gullies = rng.Next(12, 18), crater = Crater.Lava, streams = 1,
                    });
                    bool snowy = !underwater && rng.NextDouble() < 0.5;
                    field.Add(new Peak
                    {
                        at = Along(0.26f, Range(rng, -0.06f, 0.06f)), radius = 0.56f * size, height = h * Range(rng, 0.55f, 0.68f),
                        top = 0.08f * size, profile = 1.9f, ridge = 0.16f, gullies = rng.Next(10, 16), crater = Crater.Dry, craterDepth = 0.06f,
                        snowline = snowy ? 0.6f : 2f,
                    });
                    break;
                }

                case VolcanoForm.Somma:
                {
                    // the old volcano's rim, half blown away and part grown over, a young cone inside
                    float breachAt = Range(rng, 0f, 360f);
                    field.Add(new Peak
                    {
                        radius = 0.8f * size, height = h * 0.55f, top = 0.44f * size, profile = 1.3f, ridge = 0.2f, gullies = rng.Next(16, 24),
                        crater = Crater.Dry, craterDepth = 0.3f, craterInset = 0.92f, breach = 0.8f, breachAt = breachAt,
                        ash = Color.Lerp(Ash, OldSlope, underwater ? 0f : 0.5f),
                    });
                    var lean = Dir(breachAt * Mathf.Deg2Rad) * 0.08f * size;
                    main = field.Add(new Peak
                    {
                        at = lean, radius = 0.5f * size, height = h * 0.9f, top = 0.08f * size, gullies = rng.Next(10, 16),
                        crater = Crater.Lava, streams = 1, streamReach = 0.5f,
                    });
                    break;
                }

                case VolcanoForm.LavaDome:
                {
                    // bulging domes of stiff lava crowded together, the biggest in the middle, spines of
                    // lava pushed up out of them
                    main = null;
                    int domes = rng.Next(3, 6);
                    for (int i = 0; i < domes; i++)
                    {
                        var at = i == 0 ? Vector2.zero : Along(Mathf.Sin(i * 2.4f) * Range(rng, 0.25f, 0.4f), Mathf.Cos(i * 2.4f) * Range(rng, 0.25f, 0.4f));
                        float r = (i == 0 ? 0.36f : Range(rng, 0.16f, 0.25f)) * size;
                        var dome = field.Add(new Peak
                        {
                            at = at, radius = r, height = h * (i == 0 ? 0.5f : Range(rng, 0.18f, 0.32f)), top = 0.3f * r,
                            profile = 0.45f, ridge = 0.14f, rough = 1.3f, crown = 0.5f, crater = Crater.None, ash = Dacite, rock = Dacite * 0.78f,
                        });
                        main ??= dome;
                        int spines = i == 0 ? rng.Next(2, 4) : rng.Next(0, 2);
                        after.Add(() =>
                        {
                            for (int k = spines; k > 0; k--)
                            {
                                var p = dome.at + new Vector2(Range(rng, -0.4f, 0.4f), Range(rng, -0.4f, 0.4f)) * dome.top;
                                AddCone(b, rng, new Vector3(p.x, field.HeightAt(p) - 0.04f * r, p.y), 0.12f * r, Range(rng, 0.3f, 0.6f) * r,
                                        Shade(rng, Dacite * 0.65f, 0.06f));
                            }
                        });
                    }
                    break;
                }

                case VolcanoForm.Fissure:
                {
                    // a row of spatter cones along a rift that glows between them, fresh lava spread out on both sides
                    int cones = rng.Next(4, 7);
                    main = null;
                    var rift = new List<Vector2>();
                    for (int i = 0; i < cones; i++)
                    {
                        float x = Mathf.Lerp(-0.55f, 0.55f, i / (float)(cones - 1));
                        var at = Along(x, Mathf.Sin(x * 3f + turn) * 0.06f);
                        var cone = field.Add(new Peak
                        {
                            at = at, radius = Range(rng, 0.09f, 0.14f) * size, height = h * Range(rng, 0.1f, 0.2f), top = 0.035f * size,
                            profile = 1.1f, ridge = 0.1f, rough = 0.4f, crater = Crater.Lava, craterDepth = 0.2f,
                        });
                        if (i == cones / 2) main = cone;
                        rift.Add(at);
                    }
                    var side = Dir(turn * Mathf.Deg2Rad);
                    var length = Along(1f, 0f).normalized;
                    for (int i = rng.Next(3, 5); i > 0; i--)
                    {
                        var from = rift[rng.Next(rift.Count)] + side * Range(rng, -0.02f, 0.02f) * size;
                        var dir = side * (rng.NextDouble() < 0.5 ? -1f : 1f) + length * Range(rng, -0.5f, 0.5f);
                        field.AddFlow(from, dir, Range(rng, 0.16f, 0.32f) * size, Range(rng, 0.05f, 0.08f) * size, false);
                    }
                    after.Add(() =>
                    {
                        // the rift between the cones: a crooked crack of uneven width, mostly dark crust
                        // with lava glowing in a few gaps, spatter heaped along its lips
                        var side3 = new Vector3(side.x, 0f, side.y);
                        Vector3 On(Vector2 p) => new(p.x, field.HeightAt(p), p.y);
                        for (int i = 0; i + 1 < rift.Count; i++)
                        {
                            const int steps = 6;
                            var prev = rift[i];
                            float prevW = 0.006f * size;
                            for (int k = 1; k <= steps; k++)
                            {
                                float t = k / (float)steps;
                                var next = Vector2.Lerp(rift[i], rift[i + 1], t);
                                if (k < steps) next += side * Range(rng, -0.025f, 0.025f) * size;
                                float w = k < steps ? Range(rng, 0.004f, 0.016f) * size : 0.006f * size;
                                var lift = Vector3.up * 0.005f * size;
                                bool glowing = rng.NextDouble() < 0.35;
                                var color = glowing ? Lava * Range(rng, 0.8f, 1.05f) : Color.Lerp(LavaCool, Basalt, Range(rng, 0.5f, 0.9f));
                                Vector3 a = On(prev), c = On(next);
                                b.AddQuad(a - side3 * prevW + lift, a + side3 * prevW + lift, c + side3 * w + lift, c - side3 * w + lift,
                                          color, (a + c) * 0.5f - Vector3.up);
                                if (rng.NextDouble() < 0.4)
                                {
                                    var lip = (prev + next) * 0.5f + side * (w + 0.012f * size) * (rng.NextDouble() < 0.5 ? -1f : 1f);
                                    AddBlob(b, rng, On(lip), size * Range(rng, 0.01f, 0.018f), 0.5f, 0, Shade(rng, Scoria * 0.7f, 0.1f), angular: true);
                                }
                                prev = next;
                                prevW = w;
                            }
                        }
                    });
                    break;
                }

                default: // Strato: a steep concave cone, lava lake, lava down the gullies, a side cone
                {
                    main = field.Add(new Peak
                    {
                        radius = 0.78f * size, height = h, top = 0.12f * size, profile = 1.7f, ridge = 0.2f, gullies = rng.Next(16, 24),
                        crater = Crater.Lava, craterDepth = 0.12f, craterInset = 0.6f, streams = rng.Next(1, 3), streamReach = 0.45f,
                    });
                    var pc = main.at + Dir(Range(rng, 0f, Mathf.PI * 2f)) * main.radius * 0.6f;
                    field.Add(new Peak
                    {
                        at = pc, baseY = field.PeakHeight(main, pc) - 0.01f * size, radius = 0.13f * size, height = 0.12f * size, top = 0.035f * size,
                        profile = 1.2f, ridge = 0.1f, rough = 0.4f, crater = Crater.Dry, craterDepth = 0.35f,
                    });
                    break;
                }
            }

            field.Build(b);
            foreach (var add in after) add();
            if (boulders)
                foreach (var p in Scatter(rng, rng.Next(3, 6), 0.7f * size, 0.08f * size, new List<Vector2>()))
                    if (p.magnitude > 0.55f * size)
                        AddRock(b, rng, new Vector3(p.x, field.HeightAt(p), p.y), size * Range(rng, 0.025f, 0.04f), ConeRock);

            var mesh = b.ToMesh("Volcano");
            RegisterVent(mesh, field.Vent(main));
            return mesh;
        }
    }
}
