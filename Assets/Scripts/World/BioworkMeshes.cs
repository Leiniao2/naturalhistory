using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // The models of bioworks (Bioworks), flat-shaded and vertex-coloured like the other map props,
    // built round the tile's centre, `size` the tile's radius (centre to corner). Each is bigger and
    // denser than the tile's own plants and reefs, so a work stands out as something built: every
    // model is made wider (Wide) and above all taller (Tall) than drawn, as far as the tile allows,
    // and each builder's looks its own (BioworkLook: its forms, colours and size).
    public static partial class MapFeatureMeshes
    {
        static readonly Color TubeWhite   = new(0.88f, 0.86f, 0.78f);
        static readonly Color SpongeTan   = new(0.82f, 0.66f, 0.42f);
        static readonly Color SpongeOchre = new(0.90f, 0.56f, 0.24f);
        static readonly Color CrinoidRed  = new(0.72f, 0.36f, 0.30f);
        static readonly Color Bryozoan    = new(0.86f, 0.74f, 0.52f);
        static readonly Color ShellGrey   = new(0.70f, 0.68f, 0.64f);
        static readonly Color ShellCream  = new(0.90f, 0.84f, 0.70f);
        static readonly Color MoundEarth  = new(0.66f, 0.42f, 0.24f);
        static readonly Color MoundDark   = new(0.50f, 0.32f, 0.20f);
        static readonly Color WorkedSoil  = new(0.46f, 0.33f, 0.22f);
        static readonly Color LeafBit     = new(0.40f, 0.62f, 0.22f);
        static readonly Color Comb        = new(0.95f, 0.72f, 0.20f);
        static readonly Color Hollow      = new(0.12f, 0.09f, 0.07f);
        static readonly Color Driftwood   = new(0.48f, 0.36f, 0.24f);
        static readonly Color Mud         = new(0.38f, 0.30f, 0.22f);
        static readonly Color NestStraw   = new(0.72f, 0.60f, 0.36f);
        static readonly Color EggShell    = new(0.92f, 0.88f, 0.78f);
        static readonly Color SeabedMud   = new(0.52f, 0.46f, 0.36f);
        static readonly Color WormCast    = new(0.62f, 0.56f, 0.44f);
        static readonly Color ForamCoin   = new(0.90f, 0.86f, 0.74f);
        static readonly Color LampShell   = new(0.78f, 0.70f, 0.56f);
        static readonly Color Silk        = new(1.15f, 1.15f, 1.12f); // >1: stays bright under shading
        static readonly Color Twig        = new(0.42f, 0.32f, 0.22f);
        static readonly Color GrottoRock  = new(0.50f, 0.48f, 0.46f);
        static readonly Color BatDark     = new(0.16f, 0.13f, 0.12f);
        static readonly Color Glow        = new(0.45f, 1.30f, 1.60f); // glowworm blue, bright

        // sea: on a water tile (a reef's part on the surface and on the seabed is the same model)
        // ground: the tile's ground height at a point (HexGrid.GroundAt), which the model is laid
        // over, so it sits on the tile's own surface (its slope to the rim) with no ground of its own
        public static Mesh CreateBiowork(string id, System.Random rng, float size, GeologicalAge age, bool sea,
                                         System.Func<Vector2, float> ground = null, BioworkLook look = null)
        {
            look ??= BioworkLook.None;
            var b = new Builder();
            switch (id)
            {
                case "tube_reef":      FineTubeReef(b, rng, size, look); break;
                case "sponge_reef":    FineSpongeReef(b, rng, size, look); break;
                case "coral_reef":     FineCoralReef(b, rng, size, age, look); break;
                case "crinoid_garden": FineCrinoidGarden(b, rng, size, look); break;
                case "shell_bank":     FineShellBank(b, rng, size, look); break;
                case "termite_mound":  FineTermiteMound(b, rng, size, look); break;
                case "ant_nest":       FineAntNest(b, rng, size, look); break;
                case "beehive":        FineBeehive(b, rng, size, age, look); break;
                case "beaver_pond":    FineBeaverPond(b, rng, size, sea, look); break;
                case "burrow_warren":  FineBurrowWarren(b, rng, size, look); break;
                case "nesting_ground": FineNestingGround(b, rng, size, look); break;
                case "bioturbated_seabed": FineBioturbatedSeabed(b, rng, size, look); break;
                case "foram_bank":     FineForamBank(b, rng, size, look); break;
                case "brachiopod_bank": FineBrachiopodBank(b, rng, size, look); break;
                case "spider_web":     FineSpiderWeb(b, rng, size, look); break;
                case "gator_hole":     FineGatorHole(b, rng, size, sea, look); break;
                case "bat_roost":      FineBatRoost(b, rng, size, look); break;
                case "wallow":         FineWallow(b, rng, size, sea, look); break;
                case "glowworm_grotto": FineGlowwormGrotto(b, rng, size, look); break;
                default: return null;
            }
            Enlarge(b, size, look.Scale);
            if (ground != null)
                for (int i = 0; i < b.VertexCount; i++)
                {
                    var v = b.Vertex(i);
                    b.SetVertex(i, v + Vector3.up * ground(new Vector2(v.x, v.z)), b.Normal(i));
                }
            return b.ToMesh("Biowork_" + id);
        }

        const float Wide = 1.12f, Tall = 1.6f; // how much bigger than drawn every work is, across and up
        const float MaxReach = 0.86f;          // of the tile's radius: no wider than its inner circle

        // Wider by Wide and the builder's scale (no farther out than MaxReach, unless drawn so), taller by Tall
        static void Enlarge(Builder b, float size, float scale)
        {
            float reach = 1e-4f;
            for (int i = 0; i < b.VertexCount; i++) { var v = b.Vertex(i); reach = Mathf.Max(reach, new Vector2(v.x, v.z).magnitude); }
            float w = Mathf.Max(1f, Mathf.Min(Wide * scale, MaxReach * size / reach));
            float h = Tall * Mathf.Sqrt(scale);
            for (int i = 0; i < b.VertexCount; i++)
            {
                var v = b.Vertex(i); var n = b.Normal(i);
                b.SetVertex(i, new Vector3(v.x * w, v.y * h, v.z * w), new Vector3(n.x / w, n.y / h, n.z / w).normalized);
            }
        }

        // ---------- The builder itself ----------

        // A copy of the builder's own map model (species.json model, its lightest LOD) standing at
        // `foot`, `height` tall (its largest extent if `byLongest`), turned `yaw` and leaning `tilt`
        // (radians, toward `yaw`), its colours darkened or bleached by `shade` (1: as modelled). For
        // the works made of their builders (reefs and banks: a coral's reef is mostly that coral).
        // False if the builder has no readable model, so the caller can draw its own.
        static bool AddBuilderModel(Builder b, BioworkLook look, Vector3 foot, float height, float yaw,
                                           float tilt = 0f, float shade = 1f, bool byLongest = false)
        {
            var m = BuilderMesh(look);
            if (m == null || height <= 0f) return false;
            var bounds = m.bounds;
            float extent = byLongest ? Mathf.Max(bounds.size.x, Mathf.Max(bounds.size.y, bounds.size.z)) : bounds.size.y;
            if (extent <= 1e-5f) return false;
            float k = height / extent;
            var rot = Quaternion.AngleAxis(yaw * Mathf.Rad2Deg, Vector3.up) * Quaternion.AngleAxis(tilt * Mathf.Rad2Deg, Vector3.right);
            var pivot = new Vector3(bounds.center.x, bounds.min.y, bounds.center.z);
            var verts = m.vertices; var normals = m.normals; var colors = m.colors;
            int first = b.VertexCount;
            for (int i = 0; i < verts.Length; i++)
            {
                var c = colors.Length == verts.Length ? colors[i] : Color.white;
                c = new Color(c.r * shade, c.g * shade, c.b * shade, 1f); // alpha is a flag to the map shader: none here
                b.AddVertex(foot + rot * ((verts[i] - pivot) * k), normals.Length == verts.Length ? rot * normals[i] : Vector3.up, c);
            }
            for (int s = 0; s < m.subMeshCount; s++)
            {
                var tris = m.GetTriangles(s);
                for (int t = 0; t + 2 < tris.Length; t += 3) b.AddRawTri(first + tris[t], first + tris[t + 1], first + tris[t + 2]);
            }
            return true;
        }

        // The builder's model mesh, the lightest of its levels of detail (Model_LOD2, _LOD1, the model),
        // without the round plinth of ground the species models stand on (Plinthless)
        static readonly Dictionary<string, Mesh> builderMeshes = new();
        static Mesh BuilderMesh(BioworkLook look)
        {
            var path = look?.Builder?.model;
            if (string.IsNullOrEmpty(path)) return null;
            if (builderMeshes.TryGetValue(path, out var mesh)) return mesh;
            foreach (var p in new[] { path + "_LOD2", path + "_LOD1", path })
            {
                var model = NaturalHistory.Data.ContentPacks.Load<GameObject>(p);
                var filter = model != null ? model.GetComponentInChildren<MeshFilter>() : null;
                if (filter != null && filter.sharedMesh != null && filter.sharedMesh.isReadable) { mesh = Plinthless(filter.sharedMesh); break; }
            }
            builderMeshes[path] = mesh;
            return mesh;
        }

        // The mesh without its plinth: a loose part low in the model, nearly as wide as all of it and
        // flat, holding less than half its vertices (the mesh itself if it has none)
        static Mesh Plinthless(Mesh m)
        {
            var verts = m.vertices;
            var tris = new List<int>();
            for (int s = 0; s < m.subMeshCount; s++) tris.AddRange(m.GetTriangles(s));
            // loose parts: vertices joined by triangles or sharing a position
            var weld = new Dictionary<Vector3Int, int>();
            var part = new int[verts.Length];
            for (int i = 0; i < verts.Length; i++)
            {
                var key = Vector3Int.RoundToInt(verts[i] * 2000f);
                if (!weld.TryGetValue(key, out int w)) weld[key] = w = weld.Count;
                part[i] = w;
            }
            var parent = new int[weld.Count];
            for (int i = 0; i < parent.Length; i++) parent[i] = i;
            int Root(int x) { while (parent[x] != x) x = parent[x] = parent[parent[x]]; return x; }
            for (int t = 0; t + 2 < tris.Count; t += 3)
            {
                int a = Root(part[tris[t]]);
                parent[Root(part[tris[t + 1]])] = a;
                parent[Root(part[tris[t + 2]])] = a;
            }
            var all = m.bounds;
            float wide = Mathf.Max(all.size.x, all.size.z);
            var boxes = new Dictionary<int, Bounds>();
            var counts = new Dictionary<int, int>();
            for (int i = 0; i < verts.Length; i++)
            {
                int r = Root(part[i]);
                if (boxes.TryGetValue(r, out var bb)) { bb.Encapsulate(verts[i]); boxes[r] = bb; counts[r]++; }
                else { boxes[r] = new Bounds(verts[i], Vector3.zero); counts[r] = 1; }
            }
            var plinth = new HashSet<int>();
            foreach (var (r, bb) in boxes)
                if (bb.min.y <= all.min.y + 0.3f * all.size.y + 1e-4f && Mathf.Max(bb.size.x, bb.size.z) > 0.85f * wide &&
                    bb.size.y < 0.25f * Mathf.Max(bb.size.x, bb.size.z) && counts[r] < verts.Length / 2)
                    plinth.Add(r);
            if (plinth.Count == 0) return m;
            var normals = m.normals; var colors = m.colors;
            var map = new int[verts.Length];
            var bv = new List<Vector3>(); var bn = new List<Vector3>(); var bc = new List<Color>();
            for (int i = 0; i < verts.Length; i++)
            {
                if (plinth.Contains(Root(part[i]))) { map[i] = -1; continue; }
                map[i] = bv.Count;
                bv.Add(verts[i]);
                bn.Add(normals.Length == verts.Length ? normals[i] : Vector3.up);
                bc.Add(colors.Length == verts.Length ? colors[i] : Color.white);
            }
            var bt = new List<int>();
            for (int t = 0; t + 2 < tris.Count; t += 3)
                if (map[tris[t]] >= 0 && map[tris[t + 1]] >= 0 && map[tris[t + 2]] >= 0) { bt.Add(map[tris[t]]); bt.Add(map[tris[t + 1]]); bt.Add(map[tris[t + 2]]); }
            if (bt.Count == 0) return m;
            var body = new Mesh { name = m.name + " (no plinth)", hideFlags = HideFlags.DontSave };
            if (bv.Count > 65535) body.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            body.SetVertices(bv); body.SetNormals(bn); body.SetColors(bc); body.SetTriangles(bt, 0);
            body.RecalculateBounds();
            return body;
        }

        // The builder model's vertex count (0: none), to budget how many copies a work can take
        public static int BuilderModelVertices(BioworkLook look) => BuilderMesh(look)?.vertexCount ?? 0;

        // Where a work stands on its tile, from its model: the ground its triangles cover (seen from
        // above, on a grid of FootprintCells across the tile), widened by `margin`. The tile's plants
        // are grown again round it, not through it (Bioworks).
        const int FootprintCells = 40;

        public static System.Func<Vector2, bool> BioworkFootprint(Mesh mesh, float size, float margin)
        {
            var cover = new bool[FootprintCells, FootprintCells];
            float cell = 2f * size / FootprintCells;
            int Index(float x) => Mathf.FloorToInt((x + size) / cell);
            void Mark(Vector3 p)
            {
                int i = Index(p.x), j = Index(p.z);
                if (i >= 0 && j >= 0 && i < FootprintCells && j < FootprintCells) cover[i, j] = true;
            }
            var verts = mesh.vertices;
            var tris = mesh.triangles;
            for (int t = 0; t < tris.Length; t += 3)
            {
                Vector3 a = verts[tris[t]], b = verts[tris[t + 1]], c = verts[tris[t + 2]];
                float longest = Mathf.Max(Vector2.Distance(new(a.x, a.z), new(b.x, b.z)), Vector2.Distance(new(b.x, b.z), new(c.x, c.z)),
                                          Vector2.Distance(new(c.x, c.z), new(a.x, a.z)));
                int n = Mathf.Clamp(Mathf.CeilToInt(longest / cell), 1, FootprintCells);
                for (int i = 0; i <= n; i++)
                for (int j = 0; j <= n - i; j++)
                    Mark(a + (b - a) * (i / (float)n) + (c - a) * (j / (float)n));
            }
            int grow = Mathf.CeilToInt(margin / cell);
            var wide = new bool[FootprintCells, FootprintCells];
            for (int i = 0; i < FootprintCells; i++)
            for (int j = 0; j < FootprintCells; j++)
            {
                if (!cover[i, j]) continue;
                for (int di = -grow; di <= grow; di++)
                for (int dj = -grow; dj <= grow; dj++)
                {
                    int x = i + di, z = j + dj;
                    if (x >= 0 && z >= 0 && x < FootprintCells && z < FootprintCells && di * di + dj * dj <= grow * grow) wide[x, z] = true;
                }
            }
            return p =>
            {
                int i = Index(p.x), j = Index(p.y);
                return i >= 0 && j >= 0 && i < FootprintCells && j < FootprintCells && wide[i, j];
            };
        }

        // Clusters of thin chalky tubes, like Cloudina: stacked funnels, many leaning together
        static void TubeReef(Builder b, System.Random rng, float size)
        {
            foreach (var p in Scatter(rng, 14, 0.55f * size, 0.08f * size, new List<Vector2>()))
            {
                var root = new Vector3(p.x, -0.02f, p.y);
                for (int k = rng.Next(3, 7); k > 0; k--)
                {
                    float h = size * Range(rng, 0.07f, 0.14f);
                    var tip = root + new Vector3(Range(rng, -0.35f, 0.35f) * h, h, Range(rng, -0.35f, 0.35f) * h);
                    var c = Shade(rng, TubeWhite, 0.08f);
                    AddLimb(b, root, Vector3.Lerp(root, tip, 0.5f), 0.12f * h, 0.16f * h, c);   // funnels stacked one in another
                    AddLimb(b, Vector3.Lerp(root, tip, 0.5f), tip, 0.14f * h, 0.19f * h, c * 1.04f);
                }
            }
        }

        // Vase and barrel sponges round a mound of sponge rock
        static void SpongeReef(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, new Vector3(0f, 0f, 0f), 0.32f * size, 0.35f, 1, Shade(rng, Stromatolite), true);
            foreach (var p in Scatter(rng, 13, 0.6f * size, 0.1f * size, new List<Vector2>()))
            {
                float lift = Mathf.Max(0f, 0.11f * size * (1f - p.magnitude / (0.34f * size)));
                var root = new Vector3(p.x, lift - 0.02f, p.y);
                var color = Shade(rng, rng.NextDouble() < 0.5 ? SpongeTan : SpongeOchre);
                float h = size * Range(rng, 0.12f, 0.24f);
                if (rng.NextDouble() < 0.65) AddLimb(b, root, root + Vector3.up * h, 0.14f * h, 0.3f * h, color); // vase
                else AddBlob(b, rng, root + Vector3.up * 0.3f * h, 0.4f * h, 0.8f, 0, color);                      // barrel
            }
        }

        // The period's reef, twice over and denser, round a rocky reef crest
        static void CoralReef(Builder b, System.Random rng, float size, GeologicalAge age)
        {
            AddBlob(b, rng, Vector3.zero, 0.36f * size, 0.3f, 1, Shade(rng, Stromatolite) * 1.1f, true);
            bool modern = age >= GeologicalAge.Triassic;
            foreach (var p in Scatter(rng, 22, 0.66f * size, 0.08f * size, new List<Vector2>()))
            {
                float lift = Mathf.Max(0f, 0.1f * size * (1f - p.magnitude / (0.38f * size)));
                var root = new Vector3(p.x, lift - 0.02f, p.y);
                float r = size * Range(rng, 0.05f, 0.1f);
                var color = Shade(rng, modern ? CoralColors[rng.Next(CoralColors.Length)] : PaleozoicReefColors[rng.Next(PaleozoicReefColors.Length)]);
                switch (rng.Next(modern ? 3 : 4))
                {
                    case 0: AddBlob(b, rng, root + Vector3.up * r * 0.3f, r * 1.2f, 0.55f, 0, color); break; // brain / tabulate head
                    case 1:
                        for (int k = rng.Next(3, 6); k > 0; k--) // branching
                            AddLimb(b, root, root + new Vector3(Range(rng, -1f, 1f) * r, Range(rng, 1.4f, 2.6f) * r, Range(rng, -1f, 1f) * r), 0.25f * r, 0.12f * r, color);
                        break;
                    case 2: // table coral on a stalk
                        AddLimb(b, root, root + Vector3.up * r * 1.2f, 0.2f * r, 0.2f * r, color * 0.9f);
                        AddBlob(b, rng, root + Vector3.up * r * 1.3f, r * 1.4f, 0.18f, 0, color);
                        break;
                    default: for (int k = rng.Next(2, 5); k > 0; k--) AddCup(b, rng, root, r * 1.5f, color); break; // rugose horns
                }
            }
        }

        // A meadow of sea lilies on long stalks, with fans of bryozoans between
        static void CrinoidGarden(Builder b, System.Random rng, float size)
        {
            foreach (var p in Scatter(rng, 18, 0.65f * size, 0.09f * size, new List<Vector2>()))
            {
                var root = new Vector3(p.x, -0.02f, p.y);
                if (rng.NextDouble() < 0.7) AddCrinoid(b, rng, root, size * Range(rng, 0.22f, 0.38f), Shade(rng, CrinoidRed, 0.15f));
                else
                {
                    float h = size * Range(rng, 0.08f, 0.14f);
                    var c = Shade(rng, Bryozoan);
                    for (int k = 0; k < 4; k++) // a lacy fan
                        AddLimb(b, root, root + new Vector3(Range(rng, -0.6f, 0.6f) * h, h * Range(rng, 0.8f, 1.1f), Range(rng, -0.15f, 0.15f) * h), 0.06f * h, 0.03f * h, c);
                }
            }
        }

        // Shells cemented in heaps: oysters lying flat, rudists standing like horns
        static void ShellBank(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, Vector3.zero, 0.4f * size, 0.18f, 1, Shade(rng, ShellGrey) * 0.85f, true);
            foreach (var p in Scatter(rng, 28, 0.62f * size, 0.06f * size, new List<Vector2>()))
            {
                float lift = Mathf.Max(0f, 0.07f * size * (1f - p.magnitude / (0.42f * size)));
                var root = new Vector3(p.x, lift - 0.01f, p.y);
                float r = size * Range(rng, 0.035f, 0.06f);
                var color = Shade(rng, rng.NextDouble() < 0.5 ? ShellGrey : ShellCream);
                if (rng.NextDouble() < 0.7) AddBlob(b, rng, root + Vector3.up * r * 0.25f, r, 0.35f, 0, color, true); // flat shell
                else AddCone(b, rng, root, r * 0.7f, r * 2.4f, color);                                               // rudist horn
            }
        }

        // A tall mound of earth with spires, chimneys at the top, and smaller mounds round it
        static void TermiteMound(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, Vector3.zero, 0.24f * size, 0.45f, 1, Shade(rng, MoundDark), true);
            AddCone(b, rng, Vector3.zero, 0.17f * size, 0.62f * size, Shade(rng, MoundEarth));
            for (int k = rng.Next(3, 6); k > 0; k--)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.06f, 0.14f) * size;
                AddCone(b, rng, new Vector3(Mathf.Sin(a) * d, 0f, Mathf.Cos(a) * d), Range(rng, 0.05f, 0.09f) * size, Range(rng, 0.3f, 0.48f) * size, Shade(rng, MoundEarth));
            }
            foreach (var p in Scatter(rng, 4, 0.55f * size, 0.18f * size, new List<Vector2> { Vector2.zero }))
                AddCone(b, rng, new Vector3(p.x, 0f, p.y), Range(rng, 0.06f, 0.1f) * size, Range(rng, 0.12f, 0.24f) * size, Shade(rng, MoundEarth));
        }

        // A low dome of worked soil with dark entrances, and a trail of leaf bits to it
        static void AntNest(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, Vector3.zero, 0.36f * size, 0.28f, 1, Shade(rng, WorkedSoil), true);
            for (int k = 0; k < 6; k++)
            {
                float a = k * Mathf.PI / 3f + Range(rng, -0.3f, 0.3f), d = Range(rng, 0.12f, 0.26f) * size;
                float y = 0.1f * size * Mathf.Sqrt(Mathf.Max(0f, 1f - (d / (0.36f * size)) * (d / (0.36f * size))));
                var at = new Vector3(Mathf.Sin(a) * d, y, Mathf.Cos(a) * d);
                AddBlob(b, rng, at, 0.06f * size, 0.4f, 0, Shade(rng, WorkedSoil) * 1.15f, true);  // a crater of dug-out soil
                AddBlob(b, rng, at + Vector3.up * 0.018f * size, 0.032f * size, 0.5f, 0, Hollow, true); // its entrance
            }
            for (int k = 0; k < 14; k++) // leaf bits carried in
            {
                float t = k / 14f;
                var at = new Vector3(0.38f * size + t * 0.25f * size, 0.005f, Mathf.Sin(t * 5f) * 0.05f * size);
                AddBlob(b, rng, at, 0.018f * size, 0.25f, 0, Shade(rng, LeafBit, 0.2f), true);
            }
        }

        // An old hollow tree with honeycomb hanging from its branch
        static void Beehive(Builder b, System.Random rng, float size, GeologicalAge age)
        {
            var root = Vector3.zero;
            float s = size * 0.9f;
            AddLimb(b, root, root + Vector3.up * 0.45f * s, 0.09f * s, 0.07f * s, Shade(rng, Bark));
            AddBlob(b, rng, root + new Vector3(0.02f * s, 0.2f * s, 0.075f * s), 0.03f * s, 1.4f, 0, Hollow, true); // the hollow
            var branch = root + Vector3.up * 0.42f * s;
            var arm = branch + new Vector3(0.28f * s, 0.06f * s, 0f);
            AddLimb(b, branch, arm, 0.045f * s, 0.03f * s, Shade(rng, Bark));
            b.Foliage = true;
            AddBlob(b, rng, root + Vector3.up * 0.62f * s, 0.3f * s, 0.6f, 1, Shade(rng, Leaf));
            AddBlob(b, rng, arm + Vector3.up * 0.12f * s, 0.18f * s, 0.6f, 1, Shade(rng, LeafLight));
            b.Foliage = false;
            for (int k = 0; k < 3; k++) // combs hanging from the branch
            {
                var top = Vector3.Lerp(branch, arm, 0.45f + 0.18f * k) - Vector3.up * 0.02f * s;
                AddBlob(b, rng, top - Vector3.up * 0.09f * s, 0.07f * s, 1.5f, 0, Shade(rng, Comb, 0.08f), true);
            }
        }

        // A pond held back by a dam of sticks, the family's lodge out in the water
        static void BeaverPond(Builder b, System.Random rng, float size, bool sea)
        {
            if (!sea) AddOasisShore(b, rng, new Vector3(0f, 0.004f, 0f), 0.4f * size, size, true);
            // the dam: logs laid across the outflow
            for (int k = 0; k < 16; k++)
            {
                float t = Range(rng, -1f, 1f);
                var mid = new Vector3(t * 0.42f * size, 0.02f * size + Range(rng, 0f, 0.04f) * size, -0.46f * size + Range(rng, -0.03f, 0.03f) * size);
                var dir = new Vector3(Range(rng, 0.6f, 1f), Range(rng, -0.15f, 0.15f), Range(rng, -0.5f, 0.5f)).normalized * Range(rng, 0.08f, 0.14f) * size;
                AddLimb(b, mid - dir, mid + dir, 0.012f * size, 0.01f * size, Shade(rng, Driftwood, 0.15f));
            }
            AddBlob(b, rng, new Vector3(0f, 0f, -0.46f * size), 0.12f * size, 0.25f, 0, Shade(rng, Mud), true);
            // the lodge: a dome of mud and sticks
            var lodge = new Vector3(0.08f * size, 0f, 0.06f * size);
            AddBlob(b, rng, lodge, 0.17f * size, 0.6f, 1, Shade(rng, Mud), true);
            for (int k = 0; k < 18; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), up = Range(rng, 0.2f, 0.9f);
                var foot = lodge + new Vector3(Mathf.Sin(a) * 0.17f * size * (1f - 0.5f * up), up * 0.09f * size, Mathf.Cos(a) * 0.17f * size * (1f - 0.5f * up));
                var tip = foot + new Vector3(Range(rng, -1f, 1f), Range(rng, 0.2f, 0.8f), Range(rng, -1f, 1f)).normalized * 0.08f * size;
                AddLimb(b, foot, tip, 0.008f * size, 0.006f * size, Shade(rng, Driftwood, 0.15f));
            }
        }

        // Burrow mouths in low spoil heaps, scattered over the tile
        static void BurrowWarren(Builder b, System.Random rng, float size)
        {
            foreach (var p in Scatter(rng, 9, 0.6f * size, 0.16f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, 0f, p.y);
                float r = size * Range(rng, 0.06f, 0.09f);
                AddBlob(b, rng, at, r * 1.4f, 0.32f, 0, Shade(rng, WorkedSoil), true);                        // the spoil heap
                AddBlob(b, rng, at + new Vector3(0.4f * r, 0.25f * r, 0.4f * r), r * 0.42f, 0.7f, 0, Hollow, true); // the mouth
            }
        }

        // Bowl nests of earth and plants side by side, eggs in some of them
        static void NestingGround(Builder b, System.Random rng, float size)
        {
            foreach (var p in Scatter(rng, 9, 0.6f * size, 0.24f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, 0f, p.y);
                float r = size * Range(rng, 0.1f, 0.13f);
                AddBlob(b, rng, at, r, 0.32f, 0, Shade(rng, NestStraw), true);              // the mound of the nest
                AddBlob(b, rng, at + Vector3.up * 0.2f * r, r * 0.62f, 0.2f, 0, Shade(rng, Mud), true); // its hollow
                if (rng.NextDouble() < 0.75)
                    for (int k = rng.Next(3, 7); k > 0; k--)
                    {
                        float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0f, 0.35f) * r;
                        AddBlob(b, rng, at + new Vector3(Mathf.Sin(a) * d, 0.32f * r, Mathf.Cos(a) * d), 0.17f * r, 1.3f, 0, Shade(rng, EggShell, 0.05f));
                    }
            }
        }
        // Mud dug through: worm-cast coils and burrow mouths, mounds of turned sediment
        static void BioturbatedSeabed(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, Vector3.zero, 0.5f * size, 0.08f, 1, Shade(rng, SeabedMud), true);
            foreach (var p in Scatter(rng, 16, 0.6f * size, 0.12f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, 0.01f * size, p.y);
                if (rng.NextDouble() < 0.5)
                {
                    // a coiled cast: blobs along a small spiral
                    float a0 = Range(rng, 0f, Mathf.PI * 2f);
                    for (int k = 0; k < 7; k++)
                    {
                        float t = k / 7f, a = a0 + t * 4f, r = (0.012f + 0.03f * t) * size;
                        AddBlob(b, rng, at + new Vector3(Mathf.Sin(a) * r, 0.012f * size * (1f - t), Mathf.Cos(a) * r), 0.014f * size, 0.7f, 0, Shade(rng, WormCast), true);
                    }
                }
                else
                {
                    AddBlob(b, rng, at, 0.045f * size, 0.35f, 0, Shade(rng, WormCast), true);           // a mound
                    AddBlob(b, rng, at + Vector3.up * 0.012f * size, 0.018f * size, 0.5f, 0, Hollow, true); // its burrow
                }
            }
        }

        // Heaps of coin-shaped shells
        static void ForamBank(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, Vector3.zero, 0.42f * size, 0.16f, 1, Shade(rng, ForamCoin) * 0.85f, true);
            foreach (var p in Scatter(rng, 40, 0.6f * size, 0.045f * size, new List<Vector2>()))
            {
                float lift = Mathf.Max(0f, 0.065f * size * (1f - p.magnitude / (0.44f * size)));
                var at = new Vector3(p.x, lift, p.y);
                AddBlob(b, rng, at, Range(rng, 0.02f, 0.035f) * size, 0.3f, 0, Shade(rng, ForamCoin, 0.08f), true);
            }
        }

        // Lamp shells crowded on the bottom, ribbed spiriferids and a few on stalks
        static void BrachiopodBank(Builder b, System.Random rng, float size)
        {
            foreach (var p in Scatter(rng, 26, 0.62f * size, 0.08f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, 0f, p.y);
                float r = size * Range(rng, 0.03f, 0.05f);
                var c = Shade(rng, LampShell);
                if (rng.NextDouble() < 0.3) // standing on its stalk
                {
                    var top = at + new Vector3(Range(rng, -0.4f, 0.4f) * r, 2.2f * r, Range(rng, -0.4f, 0.4f) * r);
                    AddLimb(b, at, top, 0.12f * r, 0.1f * r, c * 0.8f);
                    AddBlob(b, rng, top, r, 0.55f, 0, c, true);
                    continue;
                }
                AddBlob(b, rng, at + Vector3.up * 0.3f * r, r, 0.45f, 0, c, true);       // the lower valve
                AddBlob(b, rng, at + Vector3.up * 0.65f * r, r * 0.8f, 0.4f, 0, c * 1.08f, true); // the upper
                var wing = new Vector3(Range(rng, -1f, 1f), 0f, Range(rng, -1f, 1f)).normalized * 1.4f * r; // the spiriferid's wings
                AddLimb(b, at + Vector3.up * 0.4f * r - wing, at + Vector3.up * 0.4f * r + wing, 0.12f * r, 0.12f * r, c * 0.95f);
            }
        }

        // Orb webs strung between shrubs: spokes and a spiral of bright silk
        static void SpiderWeb(Builder b, System.Random rng, float size)
        {
            foreach (var p in Scatter(rng, 2, 0.3f * size, 0.4f * size, new List<Vector2>()))
            {
                var at = new Vector3(p.x, 0f, p.y);
                float h = size * Range(rng, 0.22f, 0.28f), r = size * Range(rng, 0.15f, 0.18f);
                float yaw = Range(rng, 0f, Mathf.PI);
                var right = new Vector3(Mathf.Cos(yaw), 0f, Mathf.Sin(yaw));
                // the twigs it hangs from
                var left = at - right * r * 1.15f;
                var rightPost = at + right * r * 1.15f;
                // the shrubs it hangs between
                AddLimb(b, left, left + Vector3.up * h * 1.2f, 0.014f * size, 0.007f * size, Shade(rng, Twig));
                AddLimb(b, rightPost, rightPost + Vector3.up * h * 1.1f, 0.014f * size, 0.007f * size, Shade(rng, Twig));
                b.Foliage = true;
                AddBlob(b, rng, left + Vector3.up * h * 1.1f, 0.09f * size, 0.9f, 0, Shade(rng, Leaf));
                AddBlob(b, rng, rightPost + Vector3.up * h * 1.0f, 0.08f * size, 0.9f, 0, Shade(rng, LeafLight));
                b.Foliage = false;
                var hub = at + Vector3.up * h * 0.75f;
                Vector3 On(float a, float d) => hub + (right * Mathf.Cos(a) + Vector3.up * Mathf.Sin(a)) * d;
                const int spokes = 10;
                float w = 0.0025f * size;
                for (int k = 0; k < spokes; k++) AddLimb(b, hub, On(k * Mathf.PI * 2f / spokes, r), w, w, Silk);
                for (int k = 0; k < spokes * 4; k++) // the spiral
                {
                    float a0 = k * Mathf.PI * 2f / spokes, a1 = (k + 1) * Mathf.PI * 2f / spokes;
                    float d0 = r * (0.18f + 0.8f * k / (spokes * 4f)), d1 = r * (0.18f + 0.8f * (k + 1) / (spokes * 4f));
                    AddLimb(b, On(a0, d0), On(a1, d1), w * 0.8f, w * 0.8f, Silk);
                }
                AddLimb(b, left + Vector3.up * h, On(Mathf.PI * 0.85f, r), w, w, Silk); // anchor threads
                AddLimb(b, rightPost + Vector3.up * h, On(Mathf.PI * 0.15f, r), w, w, Silk);
                AddBlob(b, rng, hub, 0.012f * size, 1f, 0, BatDark, true); // the spider
            }
        }

        // A pool held open by a crocodilian, reeds round it, the croc's back breaking the water
        static void GatorHole(Builder b, System.Random rng, float size, bool sea)
        {
            if (!sea) AddOasisShore(b, rng, new Vector3(0f, 0.004f, 0f), 0.36f * size, size, true);
            foreach (var p in Scatter(rng, 14, 0.55f * size, 0.06f * size, new List<Vector2>()))
            {
                if (p.magnitude < 0.38f * size) continue;
                var at = new Vector3(p.x, 0f, p.y);
                for (int k = rng.Next(3, 6); k > 0; k--)
                    AddLimb(b, at, at + new Vector3(Range(rng, -0.02f, 0.02f), Range(rng, 0.08f, 0.15f), Range(rng, -0.02f, 0.02f)) * size, 0.006f * size, 0.002f * size, Shade(rng, Reed));
            }
            // the crocodile: a low knobbly back and a snout
            var back = new Vector3(0.04f * size, 0.005f * size, 0f);
            for (int k = 0; k < 5; k++)
                AddBlob(b, rng, back + new Vector3(k * 0.035f * size, 0f, 0f), 0.028f * size * (k == 4 ? 0.8f : 1f), 0.35f, 0, Shade(rng, Mud) * 0.9f, true);
            AddBlob(b, rng, back - new Vector3(0.04f * size, 0f, 0f), 0.022f * size, 0.3f, 0, Shade(rng, Mud) * 0.85f, true);
        }

        // A rocky outcrop with a cave mouth, a cloud of bats over it
        static void BatRoost(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, Vector3.zero, 0.3f * size, 0.75f, 1, Shade(rng, GrottoRock), true);
            AddBlob(b, rng, new Vector3(0.18f * size, 0f, -0.08f * size), 0.18f * size, 0.6f, 0, Shade(rng, GrottoRock) * 0.9f, true);
            AddBlob(b, rng, new Vector3(0f, 0.07f * size, -0.26f * size), 0.09f * size, 0.9f, 0, Hollow, true); // the mouth
            for (int k = 0; k < 26; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.05f, 0.3f) * size;
                var at = new Vector3(Mathf.Sin(a) * d, Range(rng, 0.32f, 0.62f) * size, Mathf.Cos(a) * d - 0.12f * size);
                var span = new Vector3(Mathf.Cos(a), Range(rng, -0.3f, 0.3f), -Mathf.Sin(a)) * 0.022f * size;
                AddLimb(b, at - span, at + span, 0.004f * size, 0.004f * size, BatDark); // wings
            }
        }

        // A muddy waterhole, trampled round, with deep footprints
        static void Wallow(Builder b, System.Random rng, float size, bool sea)
        {
            AddBlob(b, rng, Vector3.zero, 0.42f * size, 0.06f, 1, Shade(rng, Mud), true);
            if (!sea) AddOasisShore(b, rng, new Vector3(0f, 0.032f * size, 0f), 0.22f * size, size, false);
            for (int k = 0; k < 22; k++)
            {
                float a = Range(rng, 0f, Mathf.PI * 2f), d = Range(rng, 0.27f, 0.5f) * size;
                var at = new Vector3(Mathf.Sin(a) * d, 0.012f * size, Mathf.Cos(a) * d);
                AddBlob(b, rng, at, 0.025f * size, 0.3f, 0, Shade(rng, Mud) * 0.7f, true); // a footprint
            }
        }

        // A cave under an overhang, its roof hung with glowing threads
        static void GlowwormGrotto(Builder b, System.Random rng, float size)
        {
            AddBlob(b, rng, new Vector3(-0.2f * size, 0f, 0.05f * size), 0.22f * size, 0.9f, 1, Shade(rng, GrottoRock) * 0.8f, true);
            AddBlob(b, rng, new Vector3(0.2f * size, 0f, 0.05f * size), 0.22f * size, 0.9f, 1, Shade(rng, GrottoRock) * 0.8f, true);
            AddBlob(b, rng, new Vector3(0f, 0.3f * size, 0.08f * size), 0.32f * size, 0.35f, 1, Shade(rng, GrottoRock) * 0.75f, true); // the roof
            b.Foliage = true;
            AddBlob(b, rng, new Vector3(0f, 0.4f * size, 0.12f * size), 0.22f * size, 0.4f, 0, Shade(rng, Leaf) * 0.8f); // moss and ferns on top
            b.Foliage = false;
            for (int k = 0; k < 40; k++)
            {
                var top = new Vector3(Range(rng, -0.2f, 0.2f) * size, Range(rng, 0.17f, 0.21f) * size, Range(rng, -0.12f, 0.16f) * size);
                float len = Range(rng, 0.02f, 0.08f) * size;
                AddLimb(b, top, top - Vector3.up * len, 0.0015f * size, 0.0015f * size, Silk * 0.8f);
                AddBlob(b, rng, top - Vector3.up * len, 0.006f * size, 1f, 0, Glow, true);
            }
        }
    }
}

