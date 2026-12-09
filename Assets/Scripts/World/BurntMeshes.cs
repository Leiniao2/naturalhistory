using UnityEngine;

namespace NaturalHistory.World
{
    // What a wildfire leaves (BurntLand): two models, each shared by every burnt tile of its kind,
    // flat-shaded and vertex-coloured like the other map props, built round the tile's centre,
    // `size` the tile's radius (centre to corner).
    //   CreateBurntGrass:  open ground burnt black: patches of ash and char, black stubble, a few
    //                      scorched tussocks and grey ash heaps
    //   CreateBurntForest: the same ground under the charred, branchless snags of the trees, some
    //                      snapped off, and burnt logs fallen among them
    public static partial class MapFeatureMeshes
    {
        static readonly Color Char      = new(0.07f, 0.06f, 0.055f);
        static readonly Color CharBrown = new(0.16f, 0.11f, 0.08f);
        static readonly Color BurntAsh       = new(0.46f, 0.44f, 0.42f);
        static readonly Color BurntAshPale   = new(0.62f, 0.60f, 0.57f);
        static readonly Color Ember     = new(0.55f, 0.20f, 0.06f);

        public static Mesh CreateBurntGrass(System.Random rng, float size)
        {
            var b = new Builder();
            BurntGround(b, rng, size, 60);
            return b.ToMesh("BurntGrass");
        }

        public static Mesh CreateBurntForest(System.Random rng, float size)
        {
            var b = new Builder();
            BurntGround(b, rng, size, 30);
            float reach = size * 0.62f;
            // standing snags: black trunks, tapering, a few stubs of branches
            for (int i = 0; i < 16; i++)
            {
                var p = InBurntHex(rng, reach);
                float h = size * Range(rng, 0.22f, 0.55f) * (i % 5 == 0 ? 0.45f : 1f); // some snapped low
                float r = size * Range(rng, 0.016f, 0.03f);
                var top = new Vector3(p.x + Range(rng, -0.03f, 0.03f) * size, h, p.z + Range(rng, -0.03f, 0.03f) * size);
                var color = Shade(rng, rng.NextDouble() < 0.3 ? CharBrown : Char, 0.25f);
                AddLimb(b, new Vector3(p.x, -0.01f * size, p.z), top, r, r * 0.35f, color);
                int stubs = rng.Next(0, 3);
                for (int k = 0; k < stubs; k++)
                {
                    float at = Range(rng, 0.45f, 0.85f);
                    var from = Vector3.Lerp(new Vector3(p.x, 0f, p.z), top, at);
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var dir = new Vector3(Mathf.Cos(a), Range(0.3f, 0.7f, rng), Mathf.Sin(a)).normalized;
                    AddLimb(b, from, from + dir * size * Range(rng, 0.04f, 0.09f), r * 0.45f, r * 0.15f, color);
                }
            }
            // fallen, burnt logs
            for (int i = 0; i < 6; i++)
            {
                var p = InBurntHex(rng, reach);
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                float len = size * Range(rng, 0.12f, 0.24f);
                float r = size * Range(rng, 0.014f, 0.022f);
                AddLimb(b, p - dir * len * 0.5f + Vector3.up * r, p + dir * len * 0.5f + Vector3.up * r * 0.8f, r, r * 0.7f, Shade(rng, Char, 0.3f));
            }
            return b.ToMesh("BurntForest");
        }

        static float Range(float min, float max, System.Random rng) => Range(rng, min, max);

        // The burnt ground both share: a charred cover over the whole tile (a hex of jittered rings,
        // black and brown-black with grey drifts of ash), black stubble, scorched tussocks and small
        // ash heaps (`stubble` tufts of stubble)
        static void BurntGround(Builder b, System.Random rng, float size, int stubble)
        {
            float reach = size * 0.72f;
            const int rings = 5, sides = 6, perSide = 4; // ring r has 6 * perSide points
            float lift = size * 0.006f;
            int n = sides * perSide;
            var pts = new Vector3[rings + 1][];
            var cols = new Color[rings + 1][];
            var ashAt = new Vector2[5];
            for (int i = 0; i < ashAt.Length; i++) { var a = InBurntHex(rng, reach * 0.8f); ashAt[i] = new Vector2(a.x, a.z); }
            Color Tone(Vector3 p)
            {
                float ash = 0f;
                foreach (var a in ashAt) ash = Mathf.Max(ash, 1f - Vector2.Distance(a, new Vector2(p.x, p.z)) / (size * 0.16f));
                var c = Color.Lerp(Shade(rng, rng.NextDouble() < 0.25 ? CharBrown : Char, 0.2f), Shade(rng, BurntAsh, 0.1f), Mathf.Clamp01(ash) * 0.8f);
                return c;
            }
            pts[0] = new[] { new Vector3(0f, lift, 0f) };
            cols[0] = new[] { Tone(Vector3.zero) };
            for (int r = 1; r <= rings; r++)
            {
                pts[r] = new Vector3[n];
                cols[r] = new Color[n];
                float k = size * 0.93f * r / rings; // out to the tile's flat top (HexGrid: TileRadius, TileBevel)
                for (int i = 0; i < n; i++)
                {
                    // round the hex's outline: corner c to corner c+1
                    int c = i / perSide; float f = (i % perSide) / (float)perSide;
                    float a0 = Mathf.Deg2Rad * (60f * c), a1 = Mathf.Deg2Rad * (60f * (c + 1)); // pointy-top: a corner at +Z
                    var p = Vector3.Lerp(new Vector3(Mathf.Sin(a0), 0f, Mathf.Cos(a0)), new Vector3(Mathf.Sin(a1), 0f, Mathf.Cos(a1)), f) * k;
                    float jitter = r == rings ? 0f : 0.04f;
                    p += new Vector3(Range(rng, -jitter, jitter), 0f, Range(rng, -jitter, jitter)) * size;
                    p.y = lift;
                    pts[r][i] = p;
                    cols[r][i] = Tone(p);
                }
            }
            var below = Vector3.down * size;
            for (int i = 0; i < n; i++) b.AddTri(pts[0][0], pts[1][i], pts[1][(i + 1) % n], cols[1][i], below);
            for (int r = 1; r < rings; r++)
                for (int i = 0; i < n; i++)
                {
                    int j = (i + 1) % n;
                    b.AddTri(pts[r][i], pts[r + 1][i], pts[r + 1][j], cols[r + 1][i], below);
                    b.AddTri(pts[r][i], pts[r + 1][j], pts[r][j], cols[r][i], below);
                }
            for (int i = 0; i < stubble; i++)
            {
                var p = InBurntHex(rng, reach) + Vector3.up * lift;
                int blades = rng.Next(3, 6);
                for (int k = 0; k < blades; k++)
                {
                    var q = p + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * size * 0.015f;
                    var tip = q + new Vector3(Range(rng, -0.01f, 0.01f) * size, size * Range(rng, 0.02f, 0.05f), Range(rng, -0.01f, 0.01f) * size);
                    AddLimb(b, q, tip, size * 0.004f, size * 0.001f, Shade(rng, k == 0 && rng.NextDouble() < 0.15 ? Ember : Char, 0.3f));
                }
            }
            for (int i = 0; i < 7; i++) // scorched tussocks and grey ash heaps
            {
                var p = InBurntHex(rng, reach);
                bool heap = i % 2 == 0;
                AddBlob(b, rng, p + Vector3.up * lift, size * Range(rng, 0.03f, 0.055f), heap ? 0.35f : 0.6f, 1,
                        Shade(rng, heap ? BurntAshPale : CharBrown, 0.15f), angular: true);
            }
        }

        // A random point inside the hex (radius `reach` across the flats), on the ground
        static Vector3 InBurntHex(System.Random rng, float reach)
        {
            for (int tries = 0; ; tries++)
            {
                var p = new Vector3(Range(rng, -reach, reach), 0f, Range(rng, -reach, reach));
                if (tries > 20 || HexContains(p, reach)) return p;
            }
        }

        static bool HexContains(Vector3 p, float reach)
        {
            float x = Mathf.Abs(p.x), z = Mathf.Abs(p.z);
            return x <= reach * 0.866f && x * 0.5f + z * 0.866f <= reach * 0.866f; // pointy-top
        }
    }
}
