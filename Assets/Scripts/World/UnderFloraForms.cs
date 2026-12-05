using UnityEngine;

namespace NaturalHistory.World
{
    // More forms of the layer under sea level (plants.json layer "under"), for organisms none of
    // the older forms drew truly. As in UnderFlora.cs, `c` is the species' actual colour and `s` a
    // typical clump size.
    //   Stinkhorn   Aseroe: a white stalk rising from an egg-like cup, a dark slimy disc and a star
    //               of red arms forked at their tips
    //   Pondweed    Potamogeton: sinuous stems from the lakebed with narrow submerged leaves and
    //               flat oval leaves floating at the top
    //   StemPlant   Ludwigia, Alternanthera: upright stems set with pairs of small oval leaves
    //   Streamer    Fontinalis: long leafy strands from a holdfast, all streaming one way
    //   Thrombolite clotted microbial mounds: domes built of lumps, not layers
    //   Submerged   Montsechia: rootless, branching stems densely set with small narrow leaves
    //   Plankton    drifting single cells and colonies, specks suspended in the water above the floor
    public static partial class MapFeatureMeshes
    {
        static readonly Color StinkGleba = new(0.22f, 0.17f, 0.10f);
        static readonly Color FloatLeaf  = new(0.36f, 0.56f, 0.22f);

        static bool AddMoreUnderFlora(Builder b, System.Random rng, Vector3 root, float s, PlantDefinition plant, Color c)
        {
            switch (plant.form)
            {
                case "Stinkhorn": AddStinkhorns(b, rng, root, s, c); break;
                case "Pondweed":  AddPondweed(b, rng, root, s * 3f, c); break;
                case "StemPlant": AddStemPlants(b, rng, root, s * 2f, c); break;
                case "Streamer":  AddStreamers(b, rng, root, s * 2.4f, c); break;
                case "Thrombolite": AddThrombolites(b, rng, root, s * 1.2f, c); break;
                case "Submerged": AddSubmerged(b, rng, root, s * 2.2f, c); break;
                case "Plankton":  AddPlankton(b, rng, root, s * 2.5f, c); break;
                default: return false;
            }
            return true;
        }

        static void AddStinkhorns(Builder b, System.Random rng, Vector3 root, float s, Color red)
        {
            for (int i = rng.Next(1, 3); i > 0; i--)
            {
                var foot = root + Jitter(rng, s * 0.6f);
                float h = s * Range(rng, 0.5f, 0.8f);
                AddBlob(b, rng, foot + Vector3.up * 0.1f * s, 0.2f * s, 0.7f, 0, FungusStem * 0.92f); // the egg's cup (volva)
                var top = foot + Vector3.up * h;
                AddLimb(b, foot, top, 0.11f * s, 0.13f * s, Shade(rng, Color.Lerp(FungusStem, red, 0.15f), 0.05f));
                AddBlob(b, rng, top + Vector3.up * 0.02f * s, 0.14f * s, 0.35f, 0, StinkGleba); // the slimy, smelly disc
                float a0 = Range(rng, 0f, Mathf.PI * 2f);
                for (int k = 0, n = rng.Next(6, 10); k < n; k++)
                {
                    float a = a0 + k * Mathf.PI * 2f / n;
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var fork = top + dir * 0.32f * s + Vector3.up * 0.04f * s;
                    AddLimb(b, top, fork, 0.045f * s, 0.035f * s, Shade(rng, red, 0.05f));
                    var side = new Vector3(-dir.z, 0f, dir.x) * 0.1f * s;
                    for (int t = -1; t <= 1; t += 2) // each arm splits in two, the tips curling down
                        AddLimb(b, fork, fork + dir * 0.18f * s + side * t - Vector3.up * 0.05f * s, 0.032f * s, 0.012f * s, Shade(rng, red, 0.05f));
                }
            }
        }

        static void AddPondweed(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.15f);
                float phase = Range(rng, 0f, Mathf.PI * 2f);
                var dir = new Vector3(Mathf.Sin(phase), 0f, Mathf.Cos(phase));
                var prev = foot;
                for (int k = 1; k <= 5; k++)
                {
                    float t = k / 5f;
                    var p = foot + Vector3.up * h * t + dir * Mathf.Sin(t * 3f + phase) * 0.07f * h;
                    AddLimb(b, prev, p, 0.008f * h, 0.006f * h, Shade(rng, c * 0.85f, 0.05f));
                    if (k < 5) // narrow submerged leaves
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        AddLimb(b, p, p + new Vector3(Mathf.Cos(a) * 0.12f, 0.05f, Mathf.Sin(a) * 0.12f) * h, 0.012f * h, 0.002f * h, Shade(rng, c, 0.06f));
                    }
                    prev = p;
                }
                for (int k = 0, n = rng.Next(2, 4); k < n; k++) // flat oval leaves floating at the top
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f);
                    var at = prev + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * Range(rng, 0.05f, 0.12f) * h;
                    AddLimb(b, prev, at, 0.004f * h, 0.004f * h, c * 0.85f);
                    AddBlob(b, rng, at, 0.07f * h, 0.12f, 0, Shade(rng, L(FloatLeaf), 0.06f));
                }
            }
        }

        static void AddStemPlants(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            for (int i = rng.Next(4, 7); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.25f);
                var tip  = foot + new Vector3(Range(rng, -0.08f, 0.08f), Range(rng, 0.7f, 1f), Range(rng, -0.08f, 0.08f)) * h;
                AddLimb(b, foot, tip, 0.012f * h, 0.008f * h, Shade(rng, c * 0.8f, 0.05f));
                for (int k = 1; k <= 5; k++) // opposite pairs, each pair turned a quarter from the last
                {
                    var at = Vector3.Lerp(foot, tip, k / 5.5f);
                    float a = k * Mathf.PI * 0.5f;
                    var d = new Vector3(Mathf.Cos(a), 0.15f, Mathf.Sin(a)) * 0.07f * h;
                    AddBlob(b, rng, at + d, 0.045f * h, 0.45f, 0, Shade(rng, c, 0.06f));
                    AddBlob(b, rng, at - new Vector3(d.x, -d.y, d.z), 0.045f * h, 0.45f, 0, Shade(rng, c, 0.06f));
                }
                AddBlob(b, rng, tip, 0.05f * h, 0.8f, 0, Shade(rng, c * 1.1f, 0.05f)); // the crowded leaves at the tip
            }
        }

        static void AddStreamers(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            float a0 = Range(rng, 0f, Mathf.PI * 2f); // the current's direction
            var flow = new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0));
            AddBlob(b, rng, root + Vector3.up * 0.02f * h, 0.06f * h, 0.6f, 0, c * 0.8f); // holdfast on the stone
            for (int i = rng.Next(5, 9); i > 0; i--)
            {
                var dir = (flow + new Vector3(Range(rng, -0.35f, 0.35f), 0f, Range(rng, -0.35f, 0.35f))).normalized;
                var prev = root + Vector3.up * 0.03f * h;
                float len = Range(rng, 0.7f, 1.1f) * h;
                for (int k = 1; k <= 5; k++)
                {
                    float t = k / 5f;
                    var p = root + dir * len * t + Vector3.up * (0.03f + 0.12f * Mathf.Sin(t * Mathf.PI * 0.8f)) * h;
                    AddLimb(b, prev, p, 0.012f * h, 0.01f * h, Shade(rng, c, 0.06f));
                    AddBlob(b, rng, p, 0.028f * h, 0.6f, 0, Shade(rng, c * 1.05f, 0.06f)); // the leafy shoot
                    prev = p;
                }
            }
        }

        static void AddThrombolites(Builder b, System.Random rng, Vector3 root, float r, Color c)
        {
            for (int i = rng.Next(2, 4); i > 0; i--)
            {
                var at = root + Jitter(rng, r);
                float R = r * Range(rng, 0.5f, 0.9f);
                AddBlob(b, rng, at, R * 0.8f, 0.6f, 0, Shade(rng, c * 0.9f, 0.05f));
                for (int k = 0, n = rng.Next(9, 14); k < n; k++) // the clots: lumps all over the dome
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), y = Range(rng, 0f, 0.9f), q = Mathf.Sqrt(1f - y * y);
                    AddBlob(b, rng, at + new Vector3(Mathf.Cos(a) * q * R, y * R * 0.6f, Mathf.Sin(a) * q * R) * 0.85f,
                            R * Range(rng, 0.18f, 0.3f), 0.8f, 0, Shade(rng, c, 0.1f), angular: true);
                }
            }
        }

        static void AddSubmerged(Builder b, System.Random rng, Vector3 root, float h, Color c)
        {
            for (int i = rng.Next(3, 5); i > 0; i--)
            {
                var foot = root + Jitter(rng, h * 0.2f);
                var mid  = foot + new Vector3(Range(rng, -0.12f, 0.12f), Range(rng, 0.4f, 0.55f), Range(rng, -0.12f, 0.12f)) * h;
                AddLimb(b, foot, mid, 0.01f * h, 0.008f * h, Shade(rng, c * 0.85f, 0.05f));
                for (int k = -1; k <= 1; k += 2) // forking stems
                {
                    var tip = mid + new Vector3(k * Range(rng, 0.1f, 0.2f), Range(rng, 0.3f, 0.45f), Range(rng, -0.1f, 0.1f)) * h;
                    AddLimb(b, mid, tip, 0.008f * h, 0.005f * h, Shade(rng, c * 0.85f, 0.05f));
                    for (int l = 0; l < 6; l++) // small, narrow leaves all along
                    {
                        var at = Vector3.Lerp(foot, tip, Range(rng, 0.2f, 1f));
                        float a = Range(rng, 0f, Mathf.PI * 2f);
                        AddLimb(b, at, at + new Vector3(Mathf.Cos(a), 0.6f, Mathf.Sin(a)) * 0.06f * h, 0.005f * h, 0.001f * h, Shade(rng, c, 0.06f));
                    }
                }
            }
        }

        // Specks of a drifting cell or colony at different depths over the floor (and none on it)
        static void AddPlankton(Builder b, System.Random rng, Vector3 root, float r, Color c)
        {
            for (int i = rng.Next(14, 22); i > 0; i--)
            {
                var at = root + Jitter(rng, r) + Vector3.up * Range(rng, 0.15f, 1f) * r;
                AddGem(b, at, Vector3.one * Range(rng, 0.03f, 0.05f) * r, Shade(rng, c, 0.08f), Random3(rng));
            }
        }

        static Vector3 Random3(System.Random rng) => new(Range(rng, -1f, 1f), Range(rng, -1f, 1f), Range(rng, -1f, 1f));
    }
}
