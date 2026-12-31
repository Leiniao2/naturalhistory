using UnityEngine;

namespace NaturalHistory.World
{
    // What a habitat center is built of: not a packed grove but a small camp its builders made.
    // Round the edge a low fence of stones and sticks; in the middle the home of their kind, with
    // its eggs, and beside it what they live on. The home follows the builder (HabitatGrove.CampStyleOf):
    //   birds     Bowl (a cup of twigs), Platform (raptors: a heap of sticks), Scrape (ground nesters)
    //   dinosaurs Mound (a ring of eggs in earth);  crocodiles Heap (rotting leaves);  turtles Pit (sand)
    //   mammals   Den (a rock lair and bones), Bed (trampled grass), Burrow (a mound with holes),
    //             Hearth (apes and humans: a fire ring and a lean-to)
    //   others    Web (spiders), Spawn (frogs), Redd (fish: a gravel pit), Octopus (a den of stones
    //             with strings of eggs), ShellBed (other sea animals), Pebbles (the rest)
    // Everything is drawn big enough to read from the map camera, about 3–6 % of the tile each.
    public enum CampStyle { Pebbles, Bowl, Platform, Scrape, Mound, Heap, Pit, Den, Bed, Burrow, Hearth, Web, Spawn, Redd, Octopus, ShellBed }
    public enum CampFood { None, Plants, Meat, Both, Algae }

    public static partial class MapFeatureMeshes
    {
        static readonly Color[] CampStones =
        {
            new(0.55f, 0.53f, 0.49f), new(0.46f, 0.45f, 0.43f), new(0.62f, 0.57f, 0.48f), new(0.40f, 0.40f, 0.41f),
        };
        static readonly Color CampStick   = new(0.43f, 0.31f, 0.19f);
        static readonly Color CampTwig    = new(0.52f, 0.39f, 0.22f);
        static readonly Color CampLining  = new(0.66f, 0.60f, 0.40f);
        static readonly Color CampMoss    = new(0.30f, 0.44f, 0.16f);
        static readonly Color CampEarth   = new(0.43f, 0.32f, 0.20f);
        static readonly Color CampSand    = new(0.78f, 0.69f, 0.48f);
        static readonly Color CampLeaf    = new(0.30f, 0.50f, 0.20f);
        static readonly Color CampDryLeaf = new(0.56f, 0.46f, 0.20f);
        static readonly Color CampFruit   = new(0.76f, 0.20f, 0.14f);
        static readonly Color CampBone    = new(0.90f, 0.86f, 0.74f);
        static readonly Color CampMeat    = new(0.56f, 0.19f, 0.16f);
        static readonly Color CampAlgae   = new(0.24f, 0.42f, 0.22f);
        static readonly Color CampShell   = new(0.88f, 0.78f, 0.68f);
        static readonly Color CampDark    = new(0.07f, 0.06f, 0.05f);
        static readonly Color CampGrass   = new(0.66f, 0.58f, 0.30f);
        static readonly Color CampWater   = new(0.18f, 0.38f, 0.45f);
        static readonly Color[] CampEggs  =
        {
            new(0.94f, 0.91f, 0.82f), new(0.62f, 0.80f, 0.80f), new(0.80f, 0.72f, 0.55f),
        };

        // style, food: from the builder; wood: sticks grow here (land plants of the period), else
        // the fence is stones alone; sea: on the sea floor
        public static Mesh CreateCamp(System.Random rng, float size, CampStyle style, CampFood food, bool wood, bool sea)
        {
            // draw with round stones and eggs whatever the last forest left set
            var (md, sr, fd) = (maxBlobDetail, smallBlobRadius, fineDetail);
            maxBlobDetail = 1; smallBlobRadius = 0.016f * size; fineDetail = false; // 80 faces for the big ones, 20 for the small
            var b = new Builder();
            float u = size;
            var egg = CampEggs[rng.Next(CampEggs.Length)];
            float reach; // how far the home reaches (the food goes outside that)
            switch (style)
            {
                case CampStyle.Bowl:     CampBowl(b, rng, u, egg); reach = 0.13f; break;
                case CampStyle.Platform: CampPlatform(b, rng, u, egg); reach = 0.19f; break;
                case CampStyle.Mound:    CampMound(b, rng, u, egg, false); reach = 0.16f; break;
                case CampStyle.Heap:     CampMound(b, rng, u, egg, true); reach = 0.17f; break;
                case CampStyle.Pit:      CampPit(b, rng, u); reach = 0.15f; break;
                case CampStyle.Den:      CampDen(b, rng, u); reach = 0.17f; break;
                case CampStyle.Bed:      CampBed(b, rng, u); reach = 0.17f; break;
                case CampStyle.Burrow:   CampBurrow(b, rng, u); reach = 0.14f; break;
                case CampStyle.Hearth:   CampHearth(b, rng, u); reach = 0.18f; break;
                case CampStyle.Web:      CampWeb(b, rng, u); reach = 0.15f; break;
                case CampStyle.Spawn:    CampSpawnPool(b, rng, u); reach = 0.16f; break;
                case CampStyle.Redd:     CampRedd(b, rng, u); reach = 0.16f; break;
                case CampStyle.Octopus:  CampOctopus(b, rng, u); reach = 0.16f; break;
                case CampStyle.ShellBed: CampShellBed(b, rng, u); reach = 0.15f; break;
                default:                 CampScrape(b, rng, u, egg); reach = 0.12f; break;
                case CampStyle.Scrape:   CampScrape(b, rng, u, egg); reach = 0.12f; break;
            }
            float ring = u * Mathf.Max(0.3f, reach + 0.14f);
            CampFence(b, rng, u, ring, wood && !sea, style is CampStyle.Bowl or CampStyle.Platform ? 0.55f : 1f);
            if (food != CampFood.None)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var at = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * u * (reach + 0.08f);
                CampFoodHeap(b, rng, u, at, food, sea, 1f);
                CampFoodHeap(b, rng, u, new Vector3(-at.x, 0f, -at.z) * 0.95f, food, sea, 0.7f);
            }
            var mesh = b.ToMesh("HabitatCamp");
            (maxBlobDetail, smallBlobRadius, fineDetail) = (md, sr, fd);
            return mesh;
        }

        // The patch of ground the camp stands on: a round disc with UVs (CampDecal shader), a few rings
        // so it can follow a sloping floor. radius in tile units; lifted a hair above the ground.
        public static Mesh CreateDecal(float radius)
        {
            const int segs = 32, rings = 4;
            var v = new System.Collections.Generic.List<Vector3> { new(0f, 0.0025f * radius, 0f) };
            var uv = new System.Collections.Generic.List<Vector2> { new(0.5f, 0.5f) };
            var t = new System.Collections.Generic.List<int>();
            for (int r = 1; r <= rings; r++)
                for (int i = 0; i < segs; i++)
                {
                    float a = i * Mathf.PI * 2f / segs, d = radius * r / rings;
                    v.Add(new Vector3(Mathf.Sin(a) * d, 0.0025f * radius, Mathf.Cos(a) * d));
                    uv.Add(new Vector2(0.5f + Mathf.Sin(a) * 0.5f * r / rings, 0.5f + Mathf.Cos(a) * 0.5f * r / rings));
                }
            for (int i = 0; i < segs; i++) { t.Add(0); t.Add(1 + (i + 1) % segs); t.Add(1 + i); }
            for (int r = 1; r < rings; r++)
                for (int i = 0; i < segs; i++)
                {
                    int a = 1 + (r - 1) * segs + i, b = 1 + (r - 1) * segs + (i + 1) % segs, c = 1 + r * segs + i, d = 1 + r * segs + (i + 1) % segs;
                    t.Add(a); t.Add(b); t.Add(c); t.Add(b); t.Add(d); t.Add(c);
                }
            var mesh = new Mesh { name = "CampDecal" };
            mesh.SetVertices(v); mesh.SetUVs(0, uv); mesh.SetTriangles(t, 0);
            mesh.RecalculateNormals(); mesh.RecalculateBounds();
            return mesh;
        }

        // ---------- parts ----------

        static Color CampStoneColor(System.Random rng) => Shade(rng, CampStones[rng.Next(CampStones.Length)], 0.07f);

        // A rounded, flattened boulder with a cap of moss on some
        static void CampStone(Builder b, System.Random rng, Vector3 at, float r, bool moss = true)
        {
            AddBlob(b, rng, at + Vector3.up * r * 0.28f, r, Range(rng, 0.5f, 0.78f), r > 0.02f ? 2 : 1, CampStoneColor(rng), true);
            if (moss && r > 0.02f && rng.NextDouble() < 0.4)
                AddBlob(b, rng, at + new Vector3(Range(rng, -0.3f, 0.3f), 0.52f, Range(rng, -0.3f, 0.3f)) * r, r * 0.5f, 0.35f, 1, Shade(rng, CampMoss, 0.15f));
        }

        // An egg, with speckles on those that have them. len: its length.
        static void CampEgg(Builder b, System.Random rng, Vector3 at, float len, Color col, bool speckled = true)
        {
            float r = len * 0.36f;
            var c = at + Vector3.up * len * 0.46f;
            AddBlob(b, rng, c, r, 1.35f, 2, Shade(rng, col, 0.04f));
            if (!speckled) return;
            for (int i = 0; i < 2; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), t = Range(rng, 0.3f, 0.85f);
                var d = new Vector3(Mathf.Sin(a) * Mathf.Sqrt(1f - t * t), t * 1.35f, Mathf.Cos(a) * Mathf.Sqrt(1f - t * t)) * r;
                AddBlob(b, rng, c + d * 0.98f, r * 0.13f, 0.6f, 0, col * 0.55f);
            }
        }

        static void CampStickAt(Builder b, System.Random rng, Vector3 a, Vector3 z, float r, Color col) =>
            AddLimb(b, a, z, r, r * 0.8f, Shade(rng, col, 0.15f));

        // Stones (and sticks lying crossed where wood grows) in a broken ring, with gaps to walk in by
        static void CampFence(Builder b, System.Random rng, float u, float ring, bool wood, float keep)
        {
            int n = 22;
            int gap1 = rng.Next(n), gap2 = (gap1 + n / 2 + rng.Next(-2, 3) + n) % n;
            for (int i = 0; i < n; i++)
            {
                if (i == gap1 || i == gap2 || i == (gap1 + 1) % n || rng.NextDouble() > keep) continue;
                float a = (i + Range(rng, -0.25f, 0.25f)) * Mathf.PI * 2f / n;
                float r = ring * Range(rng, 0.94f, 1.06f);
                var at = new Vector3(Mathf.Sin(a) * r, 0f, Mathf.Cos(a) * r);
                if (wood && rng.NextDouble() < 0.4)
                {
                    // sticks lying on the ground along the ring, two crossed and a short twig over them
                    var t = new Vector3(Mathf.Cos(a), 0f, -Mathf.Sin(a));
                    var n2 = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                    float hl = u * Range(rng, 0.035f, 0.05f), sr = u * 0.0075f;
                    var d1 = (t + n2 * Range(rng, 0.1f, 0.3f)).normalized * hl;
                    var d2 = (t - n2 * Range(rng, 0.1f, 0.3f)).normalized * hl * 0.9f;
                    CampStickAt(b, rng, at - d1 + Vector3.up * sr, at + d1 + Vector3.up * sr, sr, CampStick);
                    CampStickAt(b, rng, at - d2 + n2 * u * 0.006f + Vector3.up * sr * 2.4f, at + d2 + n2 * u * 0.006f + Vector3.up * sr * 2.4f, sr, CampStick);
                    if (rng.NextDouble() < 0.5) CampStickAt(b, rng, at - n2 * hl * 0.5f + Vector3.up * sr * 3.8f, at + n2 * hl * 0.5f + Vector3.up * sr * 3.8f, sr * 0.7f, CampStick);
                }
                else
                {
                    float sr = u * Range(rng, 0.022f, 0.04f);
                    CampStone(b, rng, at, sr);
                    if (rng.NextDouble() < 0.45) CampStone(b, rng, at + new Vector3(Mathf.Sin(a + 1.4f), 0f, Mathf.Cos(a + 1.4f)) * sr * 1.5f, sr * 0.6f, false);
                }
            }
        }

        // ---------- the homes ----------

        // A cup of twigs laid round and round, a lining of grass and moss, eggs in it
        static void CampBowl(Builder b, System.Random rng, float u, Color egg)
        {
            float R = u * 0.1f;
            AddBlob(b, rng, Vector3.up * R * 0.15f, R * 1.0f, 0.32f, 2, Shade(rng, CampMoss, 0.1f));
            AddBlob(b, rng, Vector3.up * R * 0.3f, R * 0.82f, 0.2f, 2, Shade(rng, CampLining, 0.05f));
            for (int i = 0; i < 70; i++)
            {
                float a0 = Range(rng, 0f, Mathf.PI * 2f), da = Range(rng, 0.6f, 1.2f);
                float lift = Range(rng, 0.0f, 0.55f) * R;
                float r0 = R * (1.08f - 0.18f * (0.55f * R - lift) / (0.55f * R + 1e-4f)) * Range(rng, 0.92f, 1.1f);
                var p0 = new Vector3(Mathf.Sin(a0) * r0, lift, Mathf.Cos(a0) * r0);
                var p1 = new Vector3(Mathf.Sin(a0 + da) * r0 * 1.03f, lift + Range(rng, -0.03f, 0.1f) * R, Mathf.Cos(a0 + da) * r0 * 1.03f);
                AddLimb(b, p0, p1, u * 0.0045f, u * 0.0035f, Shade(rng, CampTwig, 0.2f));
            }
            for (int i = 0; i < 8; i++) // loose ends sticking out of the rim
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var o = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 1.05f + Vector3.up * R * 0.45f;
                AddLimb(b, o, o + new Vector3(Mathf.Sin(a), Range(rng, 0.1f, 0.6f), Mathf.Cos(a)) * R * 0.55f, u * 0.0035f, u * 0.002f, Shade(rng, CampTwig, 0.2f));
            }
            int n = 3 + rng.Next(2);
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2f / n + Range(rng, -0.3f, 0.3f);
                CampEgg(b, rng, new Vector3(Mathf.Sin(a), 0.35f, Mathf.Cos(a)) * R * 0.32f, u * 0.055f, egg);
            }
        }

        // Raptors: a broad platform of crossed branches with a hollow of leaves, one or two big eggs
        static void CampPlatform(Builder b, System.Random rng, float u, Color egg)
        {
            float R = u * 0.15f;
            for (int layer = 0; layer < 4; layer++)
                for (int i = 0; i < 14; i++)
                {
                    float a = Range(rng, 0f, Mathf.PI), len = R * Range(rng, 0.9f, 1.8f);
                    var d = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a));
                    var c = new Vector3(Range(rng, -0.35f, 0.35f), 0f, Range(rng, -0.35f, 0.35f)) * R + Vector3.up * (u * 0.012f * layer + u * 0.006f);
                    float fall = 1f - Mathf.Min(1f, c.magnitude / R);
                    float half = len * 0.5f * Mathf.Max(0.45f, fall + 0.3f);
                    CampStickAt(b, rng, c - d * half, c + d * half, u * Range(rng, 0.005f, 0.009f), CampTwig);
                }
            AddBlob(b, rng, Vector3.up * u * 0.05f, R * 0.5f, 0.2f, 2, Shade(rng, CampLining, 0.06f));
            int n = 1 + rng.Next(2);
            for (int i = 0; i < n; i++) CampEgg(b, rng, new Vector3(Mathf.Sin(i * 2.6f), 0f, Mathf.Cos(i * 2.6f)) * R * 0.2f + Vector3.up * u * 0.05f, u * 0.07f, egg);
        }

        // Ground nesters: a hollow scraped bare and ringed with pebbles, big eggs in it
        static void CampScrape(Builder b, System.Random rng, float u, Color egg)
        {
            float R = u * 0.1f;
            AddBlob(b, rng, Vector3.up * u * 0.004f, R, 0.1f, 2, Shade(rng, CampEarth, 0.1f) * 0.85f);
            int n = 14;
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2f / n + Range(rng, -0.1f, 0.1f);
                CampStone(b, rng, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 1.05f, u * Range(rng, 0.014f, 0.022f), false);
            }
            int k = 2 + rng.Next(3);
            for (int i = 0; i < k; i++)
            {
                float a = i * Mathf.PI * 2f / k + Range(rng, -0.3f, 0.3f);
                CampEgg(b, rng, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 0.35f + Vector3.up * u * 0.004f, u * 0.075f, egg);
            }
        }

        // Dinosaurs: a mound of earth, hollowed, with a ring of eggs; (crocodiles: the mound is a heap of
        // leaves and rotting plants, the eggs under it showing)
        static void CampMound(Builder b, System.Random rng, float u, Color egg, bool leaves)
        {
            float R = u * 0.12f;
            if (!leaves)
            {
                AddBlob(b, rng, Vector3.up * R * 0.1f, R, 0.36f, 2, Shade(rng, CampEarth, 0.08f));
                AddBlob(b, rng, Vector3.up * R * 0.3f, R * 0.55f, 0.18f, 2, Shade(rng, CampEarth, 0.05f) * 0.65f);
                int n = 6 + rng.Next(3);
                for (int i = 0; i < n; i++)
                {
                    float a = i * Mathf.PI * 2f / n + Range(rng, -0.15f, 0.15f);
                    CampEgg(b, rng, new Vector3(Mathf.Sin(a), 0.28f, Mathf.Cos(a)) * R * 0.34f + Vector3.up * R * 0.04f, u * 0.055f, egg, true);
                }
                for (int i = 0; i < 4; i++) // a few plants it was lined with
                    AddBlob(b, rng, new Vector3(Mathf.Sin(i * 1.7f), 0f, Mathf.Cos(i * 1.7f)) * R * 0.9f + Vector3.up * R * 0.1f, R * 0.22f, 0.3f, 1, Shade(rng, CampDryLeaf, 0.15f));
            }
            else
            {
                for (int i = 0; i < 26; i++)
                {
                    float a = Range(rng, 0f, Mathf.PI * 2f), d = R * Mathf.Sqrt((float)rng.NextDouble());
                    float h = R * 0.55f * (1f - d / R * 0.8f);
                    AddBlob(b, rng, new Vector3(Mathf.Sin(a) * d, h * Range(rng, 0.2f, 1f), Mathf.Cos(a) * d), R * Range(rng, 0.22f, 0.36f), 0.4f, 1,
                            Shade(rng, rng.NextDouble() < 0.5 ? CampDryLeaf : CampLeaf, 0.18f));
                }
                for (int i = 0; i < 3; i++)
                    CampEgg(b, rng, new Vector3(Mathf.Sin(i * 2.2f), 0f, Mathf.Cos(i * 2.2f)) * R * 0.42f + Vector3.up * R * 0.32f, u * 0.05f, egg, false);
            }
        }

        // Turtles: a pale scoop of sand with round white eggs in it and the flipper tracks leading away
        static void CampPit(Builder b, System.Random rng, float u)
        {
            float R = u * 0.12f;
            AddBlob(b, rng, Vector3.up * R * 0.04f, R * 1.1f, 0.12f, 2, Shade(rng, CampSand, 0.05f));
            AddBlob(b, rng, Vector3.up * R * 0.14f, R * 0.45f, 0.14f, 2, Shade(rng, CampSand, 0.05f) * 0.72f);
            for (int i = 0; i < 7; i++)
            {
                float a = i * Mathf.PI * 2f / 7f + Range(rng, -0.4f, 0.4f), d = R * Range(rng, 0.0f, 0.3f);
                AddBlob(b, rng, new Vector3(Mathf.Sin(a) * d, R * 0.22f, Mathf.Cos(a) * d), u * 0.02f, 1f, 2, Shade(rng, CampEggs[0], 0.03f));
            }
            for (int s = -1; s <= 1; s += 2) // two lines of flipper marks heading off
                for (int i = 0; i < 5; i++)
                    AddBlob(b, rng, new Vector3(s * R * 0.35f, R * 0.04f, R * (1.2f + 0.3f * i)), u * 0.012f, 0.25f, 1, Shade(rng, CampSand, 0.04f) * 0.8f);
        }

        // Mammals' lair: a horseshoe of boulders piled two high round a dark hollow open to the front,
        // grass bedding in it and bones at the door
        static void CampDen(Builder b, System.Random rng, float u)
        {
            float R = u * 0.1f;
            AddBlob(b, rng, Vector3.up * u * 0.003f, R * 1.0f, 0.04f, 2, CampDark * 1.4f); // the dark floor
            for (int i = 0; i < 7; i++) // the lower boulders, round the back
            {
                float a = Mathf.Lerp(-1.25f, 1.25f, i / 6f);
                var at = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 1.15f;
                CampStoneBig(b, rng, at, R * Range(rng, 0.42f, 0.55f), Range(rng, 0.8f, 1.0f));
            }
            for (int i = 0; i < 4; i++) // the upper ones, roofing the back
            {
                float a = Mathf.Lerp(-0.7f, 0.7f, i / 3f);
                var at = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 0.95f + Vector3.up * R * 0.62f;
                CampStoneBig(b, rng, at, R * Range(rng, 0.42f, 0.5f), 0.8f);
            }
            for (int i = 0; i < 14; i++) // bedding
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = R * 0.7f * Mathf.Sqrt((float)rng.NextDouble());
                var c = new Vector3(Mathf.Sin(a) * d, u * 0.008f, Mathf.Cos(a) * d);
                float t = Range(rng, 0f, Mathf.PI);
                var dir = new Vector3(Mathf.Sin(t), 0f, Mathf.Cos(t)) * u * 0.03f;
                AddLimb(b, c - dir, c + dir, u * 0.0045f, u * 0.0035f, Shade(rng, CampGrass, 0.2f));
            }
            var sk = new Vector3(R * 0.55f, R * 0.1f, -R * 1.45f); // a skull and bones at the door
            AddBlob(b, rng, sk, R * 0.2f, 0.85f, 2, CampBone);
            AddBlob(b, rng, sk + new Vector3(R * 0.1f, R * 0.04f, -R * 0.14f), R * 0.1f, 0.8f, 2, CampBone);
            AddBlob(b, rng, sk + new Vector3(-R * 0.06f, R * 0.09f, -R * 0.14f), R * 0.045f, 1f, 1, CampDark);
            AddBlob(b, rng, sk + new Vector3(R * 0.18f, R * 0.09f, -R * 0.14f), R * 0.045f, 1f, 1, CampDark);
            CampStickAt(b, rng, new Vector3(-R * 0.5f, R * 0.06f, -R * 1.5f), new Vector3(R * 0.2f, R * 0.06f, -R * 1.25f), R * 0.07f, CampBone);
            CampStickAt(b, rng, new Vector3(-R * 0.4f, R * 0.06f, -R * 1.7f), new Vector3(R * 0.1f, R * 0.06f, -R * 1.7f), R * 0.06f, CampBone);
        }

        static void CampStoneBig(Builder b, System.Random rng, Vector3 at, float r, float height)
        {
            AddBlob(b, rng, at + Vector3.up * r * height * 0.5f, r, height, 2, CampStoneColor(rng), true);
            if (rng.NextDouble() < 0.5)
                AddBlob(b, rng, at + new Vector3(Range(rng, -0.2f, 0.2f) * r, r * height, Range(rng, -0.2f, 0.2f) * r), r * 0.45f, 0.3f, 1, Shade(rng, CampMoss, 0.15f));
        }

        // Grazers: an oval bed of trampled, flattened grass, tufts round its rim
        static void CampBed(Builder b, System.Random rng, float u)
        {
            float R = u * 0.13f;
            AddBlob(b, rng, Vector3.up * u * 0.004f, R, 0.07f, 2, Shade(rng, CampGrass, 0.05f));
            for (int i = 0; i < 34; i++) // flattened blades laid across it
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = R * 0.85f * Mathf.Sqrt((float)rng.NextDouble());
                var c = new Vector3(Mathf.Sin(a) * d, u * 0.006f, Mathf.Cos(a) * d);
                float t = Range(rng, 0f, Mathf.PI);
                var dir = new Vector3(Mathf.Sin(t), 0f, Mathf.Cos(t)) * u * 0.03f;
                AddLimb(b, c - dir, c + dir, u * 0.0035f, u * 0.0025f, Shade(rng, CampGrass, 0.2f));
            }
            for (int i = 0; i < 10; i++)
            {
                float a = i * Mathf.PI * 2f / 10f + Range(rng, -0.15f, 0.15f);
                AddTuft(b, rng, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 1.05f, u * 1.3f, CampGrass);
            }
        }

        // Burrowers and insects: a dome of spoil with dark holes, pebbles on it
        static void CampBurrow(Builder b, System.Random rng, float u)
        {
            float R = u * 0.1f;
            AddBlob(b, rng, Vector3.up * R * 0.1f, R, 0.45f, 2, Shade(rng, CampEarth, 0.08f));
            AddBlob(b, rng, new Vector3(R * 0.5f, R * 0.08f, R * 0.35f), R * 0.55f, 0.35f, 2, Shade(rng, CampEarth, 0.08f));
            int holes = 3 + rng.Next(3);
            for (int i = 0; i < holes; i++)
            {
                float a = i * Mathf.PI * 2f / holes + Range(rng, -0.4f, 0.4f), d = R * Range(rng, 0.45f, 0.65f);
                float y = R * 0.45f * Mathf.Sqrt(Mathf.Max(0f, 1f - d * d / (R * R)));
                var hole = new Vector3(Mathf.Sin(a) * d, y + R * 0.1f, Mathf.Cos(a) * d);
                AddBlob(b, rng, hole, R * Range(rng, 0.2f, 0.28f), 0.8f, 2, CampDark);
                AddBlob(b, rng, hole + new Vector3(Mathf.Sin(a), 0.15f, Mathf.Cos(a)) * R * 0.1f, R * 0.34f, 0.35f, 2, Shade(rng, CampEarth, 0.1f) * 1.15f); // the rim of spoil round it
            }
            for (int i = 0; i < 6; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = R * Range(rng, 0.2f, 0.95f);
                CampStone(b, rng, new Vector3(Mathf.Sin(a) * d, R * 0.36f * (1f - d / R * 0.8f), Mathf.Cos(a) * d), u * Range(rng, 0.01f, 0.016f), false);
            }
        }

        // Apes and people: a ring of stones round a fire (crossed logs, embers), a lean-to of poles and leaves
        static void CampHearth(Builder b, System.Random rng, float u)
        {
            var fire = new Vector3(0.025f * u, 0f, 0.035f * u);
            for (int i = 0; i < 9; i++)
            {
                float a = i * Mathf.PI * 2f / 9f;
                CampStone(b, rng, fire + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * u * 0.05f, u * Range(rng, 0.016f, 0.022f), false);
            }
            AddBlob(b, rng, fire + Vector3.up * u * 0.004f, u * 0.04f, 0.15f, 1, CampDark * 2f);
            for (int i = 0; i < 4; i++)
            {
                float a = i * 0.9f + Range(rng, -0.1f, 0.1f);
                var d = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * u * 0.04f;
                AddLimb(b, fire - d + Vector3.up * u * 0.006f, fire + d + Vector3.up * u * 0.016f, u * 0.011f, u * 0.009f, Shade(rng, CampStick) * 0.6f);
            }
            AddBlob(b, rng, fire + Vector3.up * u * 0.016f, u * 0.024f, 0.7f, 2, new Color(1.7f, 0.62f, 0.12f)); // the embers
            // the lean-to behind: a ridge pole on two forks, poles leaning on it, leaves over them
            var back = new Vector3(-0.07f * u, 0f, -0.07f * u);
            float h = u * 0.075f;
            var r0 = back + new Vector3(-0.07f * u, h, 0f);
            var r1 = back + new Vector3(0.07f * u, h, 0f);
            AddLimb(b, back + new Vector3(-0.07f * u, 0f, 0f), r0, u * 0.006f, u * 0.005f, CampStick);
            AddLimb(b, back + new Vector3(0.07f * u, 0f, 0f), r1, u * 0.006f, u * 0.005f, CampStick);
            AddLimb(b, r0 - Vector3.right * u * 0.015f, r1 + Vector3.right * u * 0.015f, u * 0.0065f, u * 0.0065f, CampStick);
            for (int i = 0; i < 4; i++) // the poles, behind the leaves
            {
                float x = Mathf.Lerp(-0.075f, 0.075f, i / 3f) * u;
                AddLimb(b, back + new Vector3(x, 0f, -u * 0.09f), back + new Vector3(x, h * 0.98f, 0f), u * 0.0055f, u * 0.0045f, Shade(rng, CampStick));
            }
            for (int row = 0; row < 4; row++) // overlapping leaves, thatched from the ground up
                for (int i = 0; i < 6; i++)
                {
                    float t = (row + 0.5f) / 4f;
                    float x = Mathf.Lerp(-0.085f, 0.085f, i / 5f) * u + Range(rng, -0.006f, 0.006f) * u;
                    var c = back + new Vector3(x, h * t, -u * 0.09f * (1f - t)) + new Vector3(0f, 0.006f * u, 0.008f * u);
                    AddBlob(b, rng, c, u * 0.03f, 0.3f, 2, Shade(rng, rng.NextDouble() < 0.5 ? CampLeaf : CampDryLeaf, 0.2f));
                }
            CampStone(b, rng, new Vector3(0.07f * u, 0f, 0.09f * u), u * 0.014f, false); // a worked stone beside the fire
        }

        // Spiders: a few poles with a web strung between them, the egg sac below
        static void CampWeb(Builder b, System.Random rng, float u)
        {
            var tops = new Vector3[4];
            for (int i = 0; i < 4; i++)
            {
                float a = i * Mathf.PI * 0.5f + 0.4f, r = u * 0.1f;
                var foot = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * r;
                tops[i] = foot + Vector3.up * u * Range(rng, 0.09f, 0.12f) + new Vector3(-Mathf.Sin(a), 0f, -Mathf.Cos(a)) * u * 0.02f;
                AddLimb(b, foot, tops[i], u * 0.0075f, u * 0.005f, Shade(rng, CampStick));
            }
            var web = new Color(0.92f, 0.94f, 0.96f);
            var mid = (tops[0] + tops[1] + tops[2] + tops[3]) * 0.25f;
            for (int i = 0; i < 4; i++) AddLimb(b, tops[i], mid, u * 0.0014f, u * 0.0012f, web);
            for (int ring = 1; ring <= 4; ring++)
                for (int i = 0; i < 4; i++)
                {
                    var a = Vector3.Lerp(mid, tops[i], ring * 0.23f);
                    var c = Vector3.Lerp(mid, tops[(i + 1) % 4], ring * 0.23f);
                    AddLimb(b, a, c, u * 0.0012f, u * 0.0012f, web);
                }
            AddBlob(b, rng, new Vector3(0f, u * 0.012f, 0f), u * 0.026f, 1f, 2, new Color(0.93f, 0.91f, 0.84f));
        }

        // Frogs: a little pool with reeds and clumps of jelly spawn dotted with black eggs
        static void CampSpawnPool(Builder b, System.Random rng, float u)
        {
            float R = u * 0.13f;
            AddBlob(b, rng, Vector3.up * u * 0.003f, R, 0.05f, 2, CampWater);
            for (int i = 0; i < 14; i++)
            {
                float a = i * Mathf.PI * 2f / 14f + Range(rng, -0.1f, 0.1f);
                CampStone(b, rng, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 1.05f, u * Range(rng, 0.014f, 0.022f), false);
            }
            for (int i = 0; i < 4; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f);
                var p = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 0.95f;
                for (int k = 0; k < 4; k++)
                    CampStickAt(b, rng, p + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * u * 0.008f,
                                p + new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * u * 0.014f + Vector3.up * u * Range(rng, 0.06f, 0.1f), u * 0.0035f, CampLeaf);
            }
            for (int i = 0; i < 3; i++)
            {
                float a = i * 2.1f + Range(rng, -0.4f, 0.4f), d = R * Range(rng, 0.15f, 0.55f);
                var c = new Vector3(Mathf.Sin(a) * d, u * 0.006f, Mathf.Cos(a) * d);
                AddBlob(b, rng, c, u * 0.032f, 0.5f, 2, new Color(0.78f, 0.88f, 0.82f));
                for (int k = 0; k < 7; k++)
                    AddBlob(b, rng, c + new Vector3(Range(rng, -1f, 1f), 0.45f, Range(rng, -1f, 1f)) * u * 0.02f, u * 0.0055f, 1f, 1, CampDark * 2f);
            }
        }

        // Fish: a pit in the gravel with a ring of cobbles, gravel heaped on its far side, eggs like orange beads in it
        static void CampRedd(Builder b, System.Random rng, float u)
        {
            float R = u * 0.1f;
            AddBlob(b, rng, Vector3.up * u * 0.003f, R * 1.35f, 0.06f, 2, Shade(rng, CampSand, 0.05f) * 0.9f);
            AddBlob(b, rng, Vector3.up * u * 0.01f, R * 0.5f, 0.1f, 2, Shade(rng, CampSand, 0.05f) * 0.6f);
            for (int i = 0; i < 40; i++) // gravel, more on one side
            {
                float a = Range(rng, -1.1f, 1.1f) + Mathf.PI, d = R * Range(rng, 0.7f, 1.35f);
                AddBlob(b, rng, new Vector3(Mathf.Sin(a) * d, u * 0.006f, Mathf.Cos(a) * d), u * Range(rng, 0.007f, 0.014f), 0.7f, 1, CampStoneColor(rng), true);
            }
            for (int i = 0; i < 9; i++)
            {
                float a = i * Mathf.PI * 2f / 9f;
                CampStone(b, rng, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 0.72f, u * Range(rng, 0.012f, 0.018f), false);
            }
            for (int i = 0; i < 8; i++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = R * Range(rng, 0f, 0.32f);
                AddBlob(b, rng, new Vector3(Mathf.Sin(a) * d, u * 0.014f, Mathf.Cos(a) * d), u * 0.0085f, 1f, 1, Shade(rng, new Color(0.95f, 0.55f, 0.22f), 0.08f));
            }
        }

        // Octopuses and squid: a horseshoe of rocks round a dark hollow, strings of eggs hung like grapes
        // from the roof (the animal itself is never drawn in a camp)
        static void CampOctopus(Builder b, System.Random rng, float u)
        {
            float R = u * 0.1f;
            AddBlob(b, rng, Vector3.up * u * 0.003f, R * 0.95f, 0.04f, 2, new Color(0.15f, 0.14f, 0.13f));
            for (int i = 0; i < 7; i++)
            {
                float a = Mathf.Lerp(-1.3f, 1.3f, i / 6f);
                CampStoneBig(b, rng, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 1.15f, R * Range(rng, 0.42f, 0.55f), Range(rng, 0.8f, 1.0f));
            }
            for (int i = 0; i < 4; i++)
            {
                float a = Mathf.Lerp(-0.7f, 0.7f, i / 3f);
                CampStoneBig(b, rng, new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * R * 0.95f + Vector3.up * R * 0.6f, R * Range(rng, 0.42f, 0.5f), 0.8f);
            }
            foreach (float sx in new[] { -0.95f, -0.55f, -0.15f, 0.25f, 0.65f, 0.98f }) // strings of eggs hanging from the roof
            {
                var p = new Vector3(sx * R, R * 1.1f, -R * Range(rng, 0.2f, 0.6f));
                for (int i = 0; i < 8; i++)
                {
                    var q = p + new Vector3(Range(rng, -0.05f, 0.05f), -0.15f, -Range(rng, 0f, 0.05f)) * R;
                    AddBlob(b, rng, q, u * 0.013f, 1.4f, 2, new Color(0.96f, 0.94f, 0.86f));
                    p = q;
                }
            }
            for (int i = 0; i < 5; i++) // shells of what it ate
                AddBlob(b, rng, new Vector3(Range(rng, -1.3f, 1.3f) * R, 0f, -R * Range(rng, 1.0f, 1.6f)), u * Range(rng, 0.012f, 0.018f), 0.5f, 2, Shade(rng, CampShell, 0.1f));
        }

        // The rest of the sea: a bed of empty scallop and snail shells among pebbles
        static void CampShellBed(Builder b, System.Random rng, float u)
        {
            float R = u * 0.11f;
            AddBlob(b, rng, Vector3.up * u * 0.003f, R * 1.15f, 0.05f, 2, Shade(rng, CampSand, 0.05f) * 0.85f);
            for (int i = 0; i < 4; i++) // scallops: a fan with ribs and a hinge
            {
                float a = i * 1.7f + Range(rng, -0.3f, 0.3f), d = R * Range(rng, 0.2f, 0.75f), yaw = Range(rng, 0f, Mathf.PI * 2f);
                var c = new Vector3(Mathf.Sin(a) * d, u * 0.004f, Mathf.Cos(a) * d);
                var col = Shade(rng, i % 2 == 0 ? new Color(0.93f, 0.68f, 0.45f) : new Color(0.90f, 0.55f, 0.50f), 0.08f);
                float r = u * Range(rng, 0.03f, 0.04f);
                AddBlob(b, rng, c + Vector3.up * r * 0.15f, r, 0.28f, 2, col);
                for (int k = 0; k < 7; k++)
                {
                    float f = yaw + Mathf.Lerp(-1.1f, 1.1f, k / 6f);
                    var dir = new Vector3(Mathf.Sin(f), 0f, Mathf.Cos(f));
                    AddLimb(b, c + dir * r * 0.15f + Vector3.up * r * 0.33f, c + dir * r * 0.95f + Vector3.up * r * 0.18f, r * 0.045f, r * 0.04f, col * 0.72f);
                }
                var hinge = c - new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw)) * r * 0.1f;
                AddBlob(b, rng, hinge + Vector3.up * r * 0.18f, r * 0.2f, 0.8f, 1, col * 0.8f);
            }
            for (int i = 0; i < 3; i++) // snails: a spiral of shrinking whorls with a pale mouth
            {
                float a = i * 2.3f + 0.6f, d = R * Range(rng, 0.3f, 0.8f);
                var c = new Vector3(Mathf.Sin(a) * d, 0f, Mathf.Cos(a) * d);
                var col = Shade(rng, new Color(0.86f, 0.80f, 0.62f), 0.08f);
                float r = u * 0.022f;
                AddBlob(b, rng, c + Vector3.up * r * 0.9f, r, 0.9f, 2, col);
                AddBlob(b, rng, c + new Vector3(r * 0.2f, r * 1.7f, 0f), r * 0.72f, 0.9f, 2, col * 0.95f);
                AddBlob(b, rng, c + new Vector3(r * 0.35f, r * 2.35f, 0f), r * 0.5f, 0.9f, 2, col * 0.9f);
                AddBlob(b, rng, c + new Vector3(-r * 0.7f, r * 0.55f, r * 0.55f), r * 0.55f, 0.6f, 2, new Color(0.95f, 0.78f, 0.7f));
            }
            for (int i = 0; i < 8; i++)
                CampStone(b, rng, new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * R * 0.95f, u * Range(rng, 0.008f, 0.013f), false);
            for (int i = 0; i < 4; i++) // egg capsules
                AddBlob(b, rng, new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)) * R * 0.5f + Vector3.up * u * 0.008f, u * 0.0095f, 1.4f, 2, new Color(0.9f, 0.86f, 0.62f));
        }

        // ---------- food ----------

        // What the builders live on, piled up: apples and pine cones on leaves, a haunch with loose
        // bones, a whole fish and a fish's bones, algae. Each item is built to be recognised close up.
        static void CampFoodHeap(Builder b, System.Random rng, float u, Vector3 at, CampFood food, bool sea, float scale)
        {
            float q = u * 0.05f * scale;
            bool plants = food is CampFood.Plants or CampFood.Both;
            bool meat   = food is CampFood.Meat or CampFood.Both;
            if (food == CampFood.Algae || (sea && plants))
            {
                for (int i = 0; i < 6; i++)
                    AddSmall(b, rng, at + new Vector3(Range(rng, -1f, 1f), 0.15f * i, Range(rng, -1f, 1f)) * q * 0.8f, q * Range(rng, 0.5f, 0.8f), 0.4f, 2, Shade(rng, CampAlgae, 0.18f));
                if (!meat) return;
            }
            else if (plants)
            {
                for (int i = 0; i < 3; i++) // a mat of broad leaves
                {
                    float a = i * 1.7f;
                    AddSmall(b, rng, at + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * q * 0.55f + Vector3.up * q * 0.05f * i, q * Range(rng, 0.8f, 1.0f), 0.1f, 2, Shade(rng, CampLeaf, 0.2f));
                }
                var cols = new[] { new Color(0.78f, 0.14f, 0.10f), new Color(0.62f, 0.72f, 0.20f), new Color(0.86f, 0.62f, 0.14f) };
                for (int i = 0; i < 2; i++)
                {
                    float a = i * 2.1f + 0.4f;
                    CampApple(b, rng, at + new Vector3(Mathf.Sin(a), 0.5f, Mathf.Cos(a)) * q * 0.5f + Vector3.up * q * 0.18f, q * 0.42f, Shade(rng, cols[i % 3], 0.05f));
                }
                for (int i = 0; i < 1; i++)
                    CampPineCone(b, rng, at + new Vector3(Mathf.Sin(i * 3.1f + 1.4f), 0f, Mathf.Cos(i * 3.1f + 1.4f)) * q * 1.25f, q * 1.1f, Range(rng, 0f, Mathf.PI * 2f));
            }
            if (!meat) return;
            var m = plants || food == CampFood.Algae ? at + new Vector3(q * 2.6f, 0f, q * 0.5f) : at;
            if (sea)
            {
                CampFish(b, rng, m, q * 2.0f, Range(rng, 0f, 0.6f));
                CampFishBones(b, rng, m + new Vector3(q * 1.4f, 0f, -q * 2.3f), q * 2.0f, Range(rng, -0.4f, 0.4f));
            }
            else
            {
                CampHaunch(b, rng, m, q * 0.7f, 1.45f);
                CampBoneLong(b, rng, m + new Vector3(-q * 1.5f, 0f, -q * 1.0f), q * 1.8f, 2.2f);
                CampBoneLong(b, rng, m + new Vector3(q * 0.4f, 0f, -q * 1.9f), q * 1.4f, 0.5f);
                CampRibs(b, rng, m + new Vector3(-q * 1.8f, 0f, q * 0.9f), q * 1.4f, -0.3f);
            }
        }

        // A small ball: always the 20-face shape, however fine the rest of the camp is drawn
        static void AddSmall(Builder b, System.Random rng, Vector3 c, float r, float squash, int detail, Color col)
        {
            var md = maxBlobDetail; maxBlobDetail = 0;
            AddBlob(b, rng, c, r, squash, detail, col);
            maxBlobDetail = md;
        }

        // The mesh of one heap alone, big, for the preview tool
        public static Mesh CreateCampFood(System.Random rng, float size, CampFood food, bool sea)
        {
            var (md, sr, fd) = (maxBlobDetail, smallBlobRadius, fineDetail);
            maxBlobDetail = 1; smallBlobRadius = 0.004f * size; fineDetail = false;
            var b = new Builder();
            CampFoodHeap(b, rng, size, Vector3.zero, food, sea, 1f);
            var mesh = b.ToMesh("CampFood");
            (maxBlobDetail, smallBlobRadius, fineDetail) = (md, sr, fd);
            return mesh;
        }

        // An apple: round, wider at the shoulders, a dimple on top with a stem and one leaf
        static void CampApple(Builder b, System.Random rng, Vector3 c, float r, Color col)
        {
            AddBlob(b, rng, c + Vector3.up * r * 1.05f, r, 0.9f, 1, col);
            AddSmall(b, rng, c + Vector3.up * r * 0.5f, r * 0.7f, 0.8f, 1, Color.Lerp(col, new Color(0.95f, 0.85f, 0.4f), 0.2f)); // the paler cheek underneath
            AddSmall(b, rng, c + Vector3.up * r * 1.9f, r * 0.34f, 0.3f, 1, col * 0.45f);                                          // dimple
            var top = c + Vector3.up * r * 1.8f;
            AddLimb(b, top, top + new Vector3(r * 0.12f, r * 0.55f, 0f), r * 0.07f, r * 0.05f, CampStick);                          // stem
            AddSmall(b, rng, top + new Vector3(r * 0.55f, r * 0.42f, 0f), r * 0.4f, 0.14f, 1, new Color(0.30f, 0.55f, 0.18f));      // leaf
        }

        // A pine cone: a core and rings of woody scales, thick in the middle and pointed at the tip,
        // lying on its side
        static void CampPineCone(Builder b, System.Random rng, Vector3 c, float len, float yaw)
        {
            var rot = Quaternion.AngleAxis(yaw, Vector3.up) * Quaternion.AngleAxis(80f, Vector3.right);
            float rm = len * 0.33f;
            var origin = c + Vector3.up * rm;
            Vector3 P(Vector3 local) => origin + rot * local;
            AddLimb(b, P(Vector3.zero), P(Vector3.up * len), rm * 0.5f, rm * 0.2f, CampStick * 0.7f);
            const int rows = 5;
            for (int k = 0; k < rows; k++)
            {
                float t = k / (rows - 1f), y = len * (0.04f + 0.9f * t);
                float rho = rm * Mathf.Sqrt(Mathf.Max(0.04f, 1f - Mathf.Pow((t - 0.38f) / 0.66f, 2f)));
                int n = 5;
                for (int i = 0; i < n; i++)
                {
                    float a = (i + (k % 2) * 0.5f) * Mathf.PI * 2f / n;
                    var dir = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                    var col = Shade(rng, (i + k) % 2 == 0 ? new Color(0.50f, 0.34f, 0.18f) : new Color(0.40f, 0.26f, 0.14f), 0.06f);
                    AddLimb(b, P(new Vector3(0f, y, 0f) + dir * rho * 0.5f), P(new Vector3(0f, y + len * 0.05f, 0f) + dir * rho * 1.12f), rho * 0.36f, rho * 0.22f, col);
                }
            }
            AddCone(b, rng, P(Vector3.up * len * 0.94f), rm * 0.2f, len * 0.08f, CampStick * 0.8f);
        }

        // A haunch of meat: a plump joint with a pale fat cap and the bone sticking out of it, a knob on the end
        static void CampHaunch(Builder b, System.Random rng, Vector3 c, float r, float yaw)
        {
            var d = new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw));
            var side = new Vector3(d.z, 0f, -d.x);
            var m = c + Vector3.up * r * 0.7f;
            AddBlob(b, rng, m, r * 1.05f, 0.85f, 1, Shade(rng, CampMeat, 0.05f));
            AddBlob(b, rng, m + d * r * 0.55f + Vector3.up * r * 0.08f, r * 0.7f, 0.8f, 1, Shade(rng, CampMeat, 0.05f));
            AddSmall(b, rng, m - d * r * 0.25f + Vector3.up * r * 0.62f, r * 0.55f, 0.5f, 1, new Color(0.88f, 0.72f, 0.60f));       // fat on top
            AddSmall(b, rng, m + side * r * 0.4f + Vector3.up * r * 0.5f, r * 0.35f, 0.5f, 1, CampMeat * 1.25f);                      // lighter muscle
            var from = m + d * r * 1.1f + Vector3.up * r * 0.05f;
            var to = from + d * r * 1.7f;
            AddSmall(b, rng, from, r * 0.3f, 0.9f, 1, new Color(0.96f, 0.80f, 0.74f));                                                // cut end ring
            AddLimb(b, from, to, r * 0.17f, r * 0.15f, CampBone);
            AddSmall(b, rng, to + side * r * 0.14f, r * 0.23f, 0.9f, 1, CampBone);
            AddSmall(b, rng, to - side * r * 0.14f, r * 0.23f, 0.9f, 1, CampBone);
        }

        // A long bone lying down: a shaft with two knobs at each end
        static void CampBoneLong(Builder b, System.Random rng, Vector3 c, float len, float yaw)
        {
            var d = new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw)) * len * 0.5f;
            var side = new Vector3(d.z, 0f, -d.x).normalized;
            float r = len * 0.07f, kn = len * 0.11f;
            var y = Vector3.up * kn * 0.9f;
            AddLimb(b, c - d + y, c + d + y, r, r, CampBone);
            foreach (float sgn in new[] { -1f, 1f })
            {
                var e = c + d * sgn + y;
                AddSmall(b, rng, e + side * kn * 0.7f, kn, 0.9f, 1, CampBone);
                AddSmall(b, rng, e - side * kn * 0.7f, kn, 0.9f, 1, CampBone);
            }
        }

        // A rib cage: a spine with curved ribs that arch over and come back down
        static void CampRibs(Builder b, System.Random rng, Vector3 c, float len, float yaw)
        {
            var d = new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw));
            var side = new Vector3(d.z, 0f, -d.x);
            float r = len * 0.05f;
            AddLimb(b, c - d * len * 0.5f + Vector3.up * len * 0.45f, c + d * len * 0.5f + Vector3.up * len * 0.45f, r * 1.3f, r * 1.3f, CampBone);
            for (int i = 0; i < 4; i++)
            {
                var o = c + d * Mathf.Lerp(-0.4f, 0.4f, i / 3f) * len;
                float h = len * Mathf.Lerp(0.55f, 0.75f, 1f - Mathf.Abs(i - 1.5f) / 1.5f);
                for (int sgn = -1; sgn <= 1; sgn += 2)
                {
                    var p0 = o + Vector3.up * len * 0.45f;
                    var p1 = o + side * sgn * h * 0.42f + Vector3.up * len * 0.55f;
                    var p2 = o + side * sgn * h * 0.62f + Vector3.up * len * 0.28f;
                    var p3 = o + side * sgn * h * 0.62f + Vector3.up * r;
                    AddLimb(b, p0, p1, r, r, CampBone);
                    AddLimb(b, p1, p3, r, r * 0.8f, CampBone);
                }
            }
        }

        // A whole fish lying on its side: a tapering body, a forked tail, a fin on its back, a belly and an eye
        static void CampFish(Builder b, System.Random rng, Vector3 c, float len, float yaw)
        {
            var d = new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw));
            var side = new Vector3(d.z, 0f, -d.x);
            var back = new Color(0.30f, 0.42f, 0.56f);
            var flank = new Color(0.62f, 0.72f, 0.78f);
            float h = len * 0.22f;
            for (int i = 0; i < 5; i++)
            {
                float t = i / 4f;
                float r = h * Mathf.Sqrt(Mathf.Max(0.16f, 1f - Mathf.Pow((t - 0.3f) / 0.8f, 2f)));
                var pos = c + d * Mathf.Lerp(0.42f, -0.34f, t) * len + Vector3.up * h * 0.35f;
                AddBlob(b, rng, pos, r, 0.55f, 1, flank);                                       // the silvery flank faces up
                AddSmall(b, rng, pos + side * r * 0.55f + Vector3.up * r * 0.1f, r * 0.55f, 0.5f, 1, back);  // darker back along one edge
            }
            var tail = c - d * len * 0.36f + Vector3.up * h * 0.2f;
            var pt = tail - d * len * 0.02f;
            AddLimb(b, pt, pt - d * len * 0.2f + side * len * 0.15f, h * 0.5f, h * 0.06f, back * 0.9f);   // the forked tail: two pointed lobes
            AddLimb(b, pt, pt - d * len * 0.2f - side * len * 0.15f, h * 0.5f, h * 0.06f, back * 0.9f);
            AddLimb(b, c + d * len * 0.12f + side * h * 0.4f + Vector3.up * h * 0.3f, c - d * len * 0.12f + side * h * 1.5f + Vector3.up * h * 0.2f, h * 0.2f, h * 0.08f, back * 0.8f); // dorsal fin
            AddSmall(b, rng, c + d * len * 0.18f - side * h * 0.9f + Vector3.up * h * 0.2f, h * 0.4f, 0.2f, 1, back * 0.9f);                                                              // pectoral fin
            var eye = c + d * len * 0.34f + side * h * 0.2f + Vector3.up * h * 0.78f;
            AddSmall(b, rng, eye, h * 0.28f, 1f, 1, Color.white);
            AddSmall(b, rng, eye + Vector3.up * h * 0.14f, h * 0.15f, 1f, 1, CampDark);
        }

        // A fish's bones left over: skull, spine, rows of fine ribs and the tail fan
        static void CampFishBones(Builder b, System.Random rng, Vector3 c, float len, float yaw)
        {
            var d = new Vector3(Mathf.Sin(yaw), 0f, Mathf.Cos(yaw));
            var side = new Vector3(d.z, 0f, -d.x);
            float r = len * 0.018f, y = r * 1.2f;
            var head = c + d * len * 0.45f;
            var tail = c - d * len * 0.45f;
            AddLimb(b, head + Vector3.up * y, tail + Vector3.up * y, r * 1.2f, r * 0.7f, CampBone);
            for (int i = 0; i < 7; i++)
            {
                float t = i / 6f;
                var o = Vector3.Lerp(head - d * len * 0.12f, tail + d * len * 0.18f, t) + Vector3.up * y;
                float rib = len * 0.11f * Mathf.Sin(Mathf.PI * Mathf.Clamp01(0.15f + 0.85f * t)) ;
                for (int sgn = -1; sgn <= 1; sgn += 2)
                    AddLimb(b, o, o + side * sgn * rib - d * len * 0.03f, r * 0.7f, r * 0.35f, CampBone);
            }
            AddSmall(b, rng, head + d * len * 0.03f + Vector3.up * len * 0.035f, len * 0.07f, 0.8f, 1, CampBone);                      // skull
            AddCone(b, rng, head + d * len * 0.09f + Vector3.up * len * 0.012f, len * 0.025f, len * 0.012f, CampBone);
            AddLimb(b, head + Vector3.up * y, head + d * len * 0.12f + Vector3.up * y, len * 0.035f, len * 0.015f, CampBone);         // jaw
            AddSmall(b, rng, head + d * len * 0.06f + side * len * 0.03f + Vector3.up * len * 0.07f, len * 0.014f, 1f, 1, CampDark);   // eye socket
            AddLimb(b, tail + Vector3.up * y, tail - d * len * 0.1f + side * len * 0.06f + Vector3.up * y, r * 0.6f, r * 0.3f, CampBone);
            AddLimb(b, tail + Vector3.up * y, tail - d * len * 0.1f - side * len * 0.06f + Vector3.up * y, r * 0.6f, r * 0.3f, CampBone);
        }
    }
}
