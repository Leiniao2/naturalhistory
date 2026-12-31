using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.UI
{
    // Pictures for the encyclopedia's entries that have no species model: a plant species alone on
    // a patch of its ground (MapFeatureMeshes.CreateSpecimen), a biowork's painting
    // (Resources/UI/Bioworks/<id>), else its model on a tile of ground or sea bed, a tile of each kind of ground with its usual plants or props, the
    // landforms and sea-floor features on a tile, and the natural disasters' paintings
    // (Resources/UI/Disasters/<name>), else the tile they usually strike. Rendered as
    // SpeciesPortraits renders the animals (its camera and layer, the map's material, transparent
    // background), framed to the model's bounds, only when an entry or row is first shown: Soon
    // queues them for Pump to render a few a frame. The last MaxCached are kept.
    public static class EncyclopediaPictures
    {
        private const int Size = 320;
        private const int MaxCached = 160;
        private const long BudgetMs = 6; // rendering time a frame for queued pictures (at least one)
        private const float TileRadius = 0.985f, TileBevel = 0.06f; // as HexGrid's tiles
        private static readonly Vector3 Origin = new(0f, -2000f, 0f); // below the map and the animals' portraits

        // plants from the front right, as the animals; tiles from the south and above, as the map camera
        private static readonly Vector3 PlantView = new(0.75f, 0.45f, 1f), TileView = new(0.45f, 0.75f, -1f);

        private static readonly Color Seabed = new(0.42f, 0.46f, 0.44f), DeepSeabed = new(0.22f, 0.24f, 0.27f);
        private static readonly Color LandGround = new(0.50f, 0.44f, 0.32f);

        // One entry's picture: built and rendered on first use
        public sealed class Picture
        {
            private readonly string key, painting;
            private readonly Func<List<Mesh>> build;
            private readonly Vector3 view;

            internal Picture(string key, Vector3 view, Func<List<Mesh>> build, string painting = null)
            { this.key = key; this.view = view; this.build = build; this.painting = painting; }

            internal string Key => key;
            internal Vector3 View => view;
            internal List<Mesh> Build() => build();

            // a painted scene (filling the frame), not a model
            public Texture2D Painting => painting == null ? null : LoadPainting(painting);
            public bool Painted => Painting != null;
            // a map (2:1), fitted whole into the frame, not cropped
            public bool Map { get; internal set; }

            // rendered now if need be; null if none can be made
            public Texture Now() => Painting != null ? Painting : Get(this);

            // at once if there is one already, else null and `ready` once Pump has rendered it (if
            // `wanted` still holds then); ready(null) if none can be made
            public Texture Soon(Action<Texture> ready, Func<bool> wanted = null)
            {
                if (Painting is Texture2D p) return p;
                if (Cached(key) is RenderTexture rt) return rt;
                if (failed.Contains(key)) { ready(null); return null; }
                queue.Add((this, ready, wanted));
                return null;
            }
        }

        private static readonly Dictionary<string, RenderTexture> cache = new();
        private static readonly Dictionary<string, int> used = new(); // when each was last asked for
        private static readonly HashSet<string> failed = new();
        private static readonly Dictionary<string, Texture2D> paintings = new();
        private static readonly List<(Picture picture, Action<Texture> ready, Func<bool> wanted)> queue = new();
        private static int clock;
        private static Material material;
        private static Dictionary<TerrainKind, TerrainType> types;

        // ---------- The entries' pictures ----------

        public static Picture Plant(PlantDefinition p) =>
            new($"plant|{p.id}", PlantView, () => One(MapFeatureMeshes.CreateSpecimen(p, Rng(p.id))), $"Portraits/Plants/{p.id}"); // its painting, if there is one

        // A forest tile of one canopy species over its period's commonest understory, as the map
        // builds it in the species' first period (the encyclopedia render tool's "stand:<id>")
        public static Picture Stand(PlantDefinition p) => new($"stand|{p.id}", TileView, () =>
        {
            var age = p.First;
            var under = Typical(age, q => q.layer == "ground" && q.terrains.Exists(t => p.terrains.Contains(t))).FirstOrDefault();
            var stand = InAge(age, () => MapFeatureMeshes.CreatePlantStand(Rng(p.id), 1f, p, null, under));
            return new List<Mesh> { Tile(LandGround, 0.08f, -0.005f), stand };
        });

        public static Picture Biowork(BioworkDefinition w) => new($"work|{w.id}", TileView, () =>
        {
            // sea works on a tile of sea bed, the rest (and the beaver pond's and gator hole's
            // wetland) on ground
            bool sea = w.terrains.Count > 0 && w.terrains.TrueForAll(t => t is "SaltWater" or "FreshWater");
            var work = MapFeatureMeshes.CreateBiowork(w.id, Rng(w.id), 1f, GeologicalAge.Quaternary, sea);
            return work == null ? null : new List<Mesh> { Tile(sea ? Seabed : LandGround, 0.08f, -0.005f), work };
        }, $"UI/Bioworks/{w.id}"); // its painting, if there is one

        public static Picture Ground(TerrainKind kind) => new($"ground|{kind}", TileView, () =>
        {
            var rng = Rng(kind.ToString());
            switch (kind)
            {
                case TerrainKind.SaltWater: case TerrainKind.FreshWater:
                    return new List<Mesh> { Tile(Colour(kind), 0.06f) };
                case TerrainKind.Mountain:
                    return new List<Mesh> { Tile(Colour(kind)), Massif(rng, false) };
                case TerrainKind.Hill:
                    return new List<Mesh> { Tile(Colour(kind)), Hillock(rng, Colour(kind)), MapFeatureMeshes.CreateDetail(rng, 1f, kind) };
                case TerrainKind.IceSheet:
                    return new List<Mesh> { Tile(Colour(kind)), MapFeatureMeshes.CreateDetail(rng, 1f, kind) };
            }
            // the ground's own period for the older kinds, as the map shows them then
            var age = kind switch
            {
                TerrainKind.Barren       => GeologicalAge.Ordovician,
                TerrainKind.MicrobialMat => GeologicalAge.Cambrian,
                TerrainKind.Mossland     => GeologicalAge.Devonian,
                TerrainKind.FernPrairie  => GeologicalAge.Jurassic,
                TerrainKind.CoalSwamp    => GeologicalAge.Carboniferous,
                _                        => GeologicalAge.Quaternary,
            };
            var plants = Typical(age, p => p.layer == "ground" && p.terrains.Contains(kind.ToString()));
            var cover = InAge(age, () => plants.Count > 0
                ? MapFeatureMeshes.CreatePlantGround(rng, 1f, plants[0], plants.ElementAtOrDefault(1), kind)
                : MapFeatureMeshes.CreateEraDetail(rng, 1f, kind, age));
            return new List<Mesh> { Tile(Colour(kind)), cover };
        });

        public static Picture Feature(TerrainFeature f) => new($"feature|{f}", TileView, () =>
        {
            var rng = Rng(f.ToString());
            float Flat(Vector2 _) => 0f;
            var age = GeologicalAge.Quaternary;
            return f switch
            {
                TerrainFeature.Oasis        => Two(TerrainKind.Desert, MapFeatureMeshes.CreateEraOasis(rng, 1f, age)),
                TerrainFeature.Volcano      => Two(TerrainKind.Mountain, MapFeatureMeshes.CreateVolcano(rng, 1f, 1.4f, Flat, VolcanoForm.Strato)),
                TerrainFeature.Geothermal   => Two(TerrainKind.Plain, MapFeatureMeshes.CreateGeothermalField(rng, 1f, Flat)),
                TerrainFeature.Mesa         => Two(TerrainKind.Desert, Massif(rng, true)),
                // the cliffs facing the camera, down to the sea
                TerrainFeature.WhiteCliffs  => Two(TerrainKind.Plain, MapFeatureMeshes.CreateWhiteCliffs(rng, 1f, new[] { false, false, true, true, false, false }, -0.06f, Flat)),
                TerrainFeature.SaltLake     => Two(TerrainKind.Desert, MapFeatureMeshes.CreateSaltLake(rng, 1f, false, Flat)),
                TerrainFeature.PinkSaltLake => Two(TerrainKind.Desert, MapFeatureMeshes.CreateSaltLake(rng, 1f, true, Flat)),
                TerrainFeature.Danxia       => Two(TerrainKind.Savanna, MapFeatureMeshes.CreateDanxia(rng, 1f, Flat)),
                TerrainFeature.Yardang      => Two(TerrainKind.Desert, MapFeatureMeshes.CreateYardang(rng, 1f, Flat)),
                TerrainFeature.Glacial      => Two(TerrainKind.Tundra, MapFeatureMeshes.CreateGlacial(rng, 1f, Flat)),
                TerrainFeature.Karst        => Two(TerrainKind.Rainforest, MapFeatureMeshes.CreateKarst(rng, 1f, Flat, false, 0.8f)),
                TerrainFeature.Jungle       => Two(TerrainKind.Rainforest, Forest(rng, f, "Jungle", TerrainKind.Rainforest)),
                TerrainFeature.BroadleafForest => Two(TerrainKind.Plain, Forest(rng, f, "Broadleaf", TerrainKind.Plain)),
                TerrainFeature.ConiferForest   => Two(TerrainKind.Plain, Forest(rng, f, "Conifer", TerrainKind.Plain)),
                _ => null,
            };
        });

        public static Picture Under(UnderFeature f) => new($"under|{f}", TileView, () =>
        {
            var rng = Rng(f.ToString());
            return f switch
            {
                UnderFeature.Volcano    => new List<Mesh> { Tile(Seabed), MapFeatureMeshes.CreateVolcano(rng, 1f, 0.65f, null, VolcanoForm.Strato, true) },
                UnderFeature.Vents      => new List<Mesh> { Tile(DeepSeabed), MapFeatureMeshes.CreateVents(rng, 1f) },
                UnderFeature.Geothermal => new List<Mesh> { Tile(Seabed), MapFeatureMeshes.CreateShallowVents(rng, 1f) },
                UnderFeature.Trench     => new List<Mesh> { Tile(DeepSeabed), MapFeatureMeshes.CreateTrench(rng, 1f, 1 << 0 | 1 << 3) }, // running straight through
                _ => null,
            };
        });

        // Its painting, else the ground it usually strikes
        public static Picture Disaster(Phenomenon k)
        {
            var tile = k switch
            {
                Phenomenon.Eruption => Feature(TerrainFeature.Volcano),
                Phenomenon.Sandstorm => Ground(TerrainKind.Desert),
                Phenomenon.Blizzard or Phenomenon.GlacierCalving => Ground(TerrainKind.IceSheet),
                Phenomenon.Rockslide or Phenomenon.Avalanche => Ground(TerrainKind.Mountain),
                Phenomenon.Earthquake => Ground(TerrainKind.Hill),
                Phenomenon.Tsunami => Ground(TerrainKind.SaltWater),
                _ => Ground(TerrainKind.Plain), // meteor fall, tornado, flood
            };
            string name = (int)k < NaturalEvents.Names.Length ? NaturalEvents.Names[(int)k].ToLowerInvariant().Replace(' ', '_') : null;
            return new Picture(tile.Key, tile.View, tile.Build, name == null ? null : $"UI/Disasters/{name}");
        }

        // A realm's range map (Resources/UI/Realms/<id>, made by tools/realm_maps), shown whole; none if missing
        // A biological wonder's painting (Resources/UI/Wonders, as on its screen)
        public static Picture Wonder(string id) => new($"wonder|{id}", TileView, () => null, $"UI/Wonders/{id}");

        public static Picture Realm(string id) => new($"realm|{id}", TileView, () => null, $"UI/Realms/{id}") { Map = true };

        // ---------- Rendering ----------

        // Renders the queued pictures still wanted, as many as fit in the frame's budget
        public static void Pump()
        {
            if (queue.Count == 0) return;
            var time = Stopwatch.StartNew();
            bool rendered = false;
            while (queue.Count > 0 && (!rendered || time.ElapsedMilliseconds < BudgetMs))
            {
                var (picture, ready, wanted) = queue[0];
                queue.RemoveAt(0);
                if (wanted != null && !wanted()) continue;
                rendered |= Cached(picture.Key) == null && !failed.Contains(picture.Key); // (cached ones cost nothing)
                ready(Get(picture));
            }
        }

        private static RenderTexture Cached(string key)
        {
            if (!cache.TryGetValue(key, out var rt)) return null;
            if (rt == null) { cache.Remove(key); return null; }
            used[key] = ++clock;
            return rt;
        }

        private static Texture Get(Picture picture)
        {
            if (Cached(picture.Key) is RenderTexture cached) return cached;
            if (failed.Contains(picture.Key)) return null;
            List<Mesh> meshes = null;
            try { meshes = picture.Build(); }
            catch (Exception e) { UnityEngine.Debug.LogWarning($"[EncyclopediaPictures] {picture.Key}: {e.Message}"); }
            meshes?.RemoveAll(m => m == null);
            var texture = meshes is { Count: > 0 } ? Render(picture.Key, meshes, picture.View) : null;
            if (meshes != null) foreach (var m in meshes) UnityEngine.Object.DestroyImmediate(m);
            if (texture == null) { failed.Add(picture.Key); return null; }
            while (cache.Count >= MaxCached) // the one asked for longest ago gives way
            {
                var oldest = cache.Keys.OrderBy(k => used.TryGetValue(k, out int t) ? t : 0).First();
                if (cache[oldest] != null) UnityEngine.Object.DestroyImmediate(cache[oldest]);
                cache.Remove(oldest); used.Remove(oldest);
            }
            cache[picture.Key] = texture;
            used[picture.Key] = ++clock;
            return texture;
        }

        private static RenderTexture Render(string key, List<Mesh> meshes, Vector3 view)
        {
            if (material == null) material = Resources.Load<Material>("Materials/MapFeatures");
            var holder = new GameObject("EncyclopediaPicture") { hideFlags = HideFlags.HideAndDontSave };
            holder.transform.position = Origin;
            var points = new List<Vector3>();
            foreach (var mesh in meshes)
            {
                var go = new GameObject(mesh.name) { hideFlags = HideFlags.HideAndDontSave, layer = SpeciesPortraits.Layer };
                go.transform.SetParent(holder.transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial = material;
                points.AddRange(mesh.vertices);
            }

            // framed to the vertices: centred on their outline as the camera sees it, all of it in view
            var cam = SpeciesPortraits.PortraitCamera();
            var rot = Quaternion.LookRotation(-view.normalized);
            Vector3 right = rot * Vector3.right, up = rot * Vector3.up, fwd = rot * Vector3.forward;
            float x0 = float.MaxValue, x1 = float.MinValue, y0 = float.MaxValue, y1 = float.MinValue, z0 = float.MaxValue, z1 = float.MinValue;
            foreach (var p in points)
            {
                float x = Vector3.Dot(p, right), y = Vector3.Dot(p, up), z = Vector3.Dot(p, fwd);
                x0 = Mathf.Min(x0, x); x1 = Mathf.Max(x1, x); y0 = Mathf.Min(y0, y); y1 = Mathf.Max(y1, y); z0 = Mathf.Min(z0, z); z1 = Mathf.Max(z1, z);
            }
            var centre = right * (x0 + x1) * 0.5f + up * (y0 + y1) * 0.5f + fwd * (z0 + z1) * 0.5f;
            float tan = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad), distance = 0.001f;
            foreach (var p in points)
            {
                var v = p - centre;
                distance = Mathf.Max(distance, Mathf.Max(Mathf.Abs(Vector3.Dot(v, right)), Mathf.Abs(Vector3.Dot(v, up))) / tan - Vector3.Dot(v, fwd));
            }
            distance *= 1.06f;
            float depth = Mathf.Max(z1 - z0, 0.001f);
            cam.transform.SetPositionAndRotation(Origin + centre - fwd * distance, rot);
            cam.nearClipPlane = distance * 0.05f;
            cam.farClipPlane  = distance * 10f;

            var msaa = RenderTexture.GetTemporary(Size, Size, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default, 4);
            cam.targetTexture = msaa;
            cam.Render();
            cam.targetTexture = null;
            var texture = new RenderTexture(Size, Size, 0, RenderTextureFormat.ARGB32) { name = $"Encyclopedia_{key}" };
            Graphics.Blit(msaa, texture);
            RenderTexture.ReleaseTemporary(msaa);
            UnityEngine.Object.DestroyImmediate(holder);
            return texture;
        }

        // ---------- Building ----------

        private static System.Random Rng(string key)
        {
            unchecked
            {
                int h = 17;
                foreach (char c in key) h = h * 31 + c; // the same picture every time
                return new System.Random(h);
            }
        }

        private static List<Mesh> One(Mesh m) => m == null ? null : new List<Mesh> { m };
        private static List<Mesh> Two(TerrainKind ground, Mesh m, float height = 0.1f) => m == null ? null : new List<Mesh> { Tile(Colour(ground), height), m };

        private static Color Colour(TerrainKind kind)
        {
            if (types == null)
            {
                types = new Dictionary<TerrainKind, TerrainType>();
                foreach (var t in Resources.LoadAll<TerrainType>("Terrains"))
                    if (!types.ContainsKey(t.kind) || t.name == t.kind.ToString()) types[t.kind] = t; // (Plains has no colour of its own)
            }
            return types.TryGetValue(kind, out var type) ? type.color : LandGround;
        }

        // A tile of the map, its top at `top`, its sides shaded darker toward the foot
        private static Mesh Tile(Color c, float height = 0.1f, float top = 0f)
        {
            var mesh = HexMeshGenerator.Create(TileRadius, height, TileBevel);
            var verts = mesh.vertices;
            var colours = new Color[verts.Length];
            for (int i = 0; i < verts.Length; i++)
            {
                var shade = Color.Lerp(c * 0.6f, c, height > 0f ? verts[i].y / height : 1f);
                colours[i] = new Color(shade.r, shade.g, shade.b, 1f); // (alpha 0 would be leaves to the shader)
                verts[i].y += top - height;
            }
            mesh.vertices = verts;
            mesh.colors = colours;
            mesh.uv = null; // (the map's material reads uv0 as a jaw hinge: half the top came out unlit)
            mesh.RecalculateBounds();
            return mesh;
        }

        // The commonest species alive in `age` that pass `which`, least rare first
        private static List<PlantDefinition> Typical(GeologicalAge age, Func<PlantDefinition, bool> which) =>
            PlantCatalog.AliveIn(age).Where(which).OrderBy(p => p.rarity).ThenBy(p => p.id, StringComparer.Ordinal).ToList();

        // Built with the period's plant sizes and density, as PlantPlanner builds them
        private static Mesh InAge(GeologicalAge age, Func<Mesh> build)
        {
            MapFeatureMeshes.SetAgeBoost(age);
            try { return build(); }
            finally { MapFeatureMeshes.SetAgeBoost(GeologicalAge.Quaternary); }
        }

        // A stand of today's trees of that forest type over a ground plant (lianas in the jungle), as on the map
        private static Mesh Forest(System.Random rng, TerrainFeature f, string type, TerrainKind ground)
        {
            var age = GeologicalAge.Quaternary;
            var trees = Typical(age, p => p.IsCanopy && p.forests.Contains(type));
            if (trees.Count == 0) return MapFeatureMeshes.CreateEraForest(rng, 1f, age, f);
            var under = Typical(age, p => p.layer == "ground" && p.terrains.Contains(ground.ToString())).FirstOrDefault();
            var climber = type == "Jungle" ? Typical(age, p => p.layer == "climber" && p.forests.Contains(type)).FirstOrDefault() : null;
            return MapFeatureMeshes.CreatePlantStand(rng, 1f, trees[0], trees.ElementAtOrDefault(1), under, null, climber);
        }

        // A gentle, rounded mound covering the whole tile, low beside Massif's mountain: Hill's own
        // picture (the map's Hill tiles are flat, raised only a terrace step above their neighbours,
        // which an isolated preview tile can't show, so this gives it a shape of its own)
        private static Mesh Hillock(System.Random rng, Color ground)
        {
            var grass = Color.Lerp(ground, new Color(0.38f, 0.40f, 0.27f), 0.5f); // a grassy green-brown, as the map's hillsides (MapFeatureMeshes.Foothill)
            return MapFeatureMeshes.CreateMassif(rng, 0.3f, new MapFeatureMeshes.MassifSite
            {
                Apothem = 0.8660254f, BaseY = 0f, Joined = new bool[6],
                Rock = grass, EdgeRock = Enumerable.Repeat(grass, 6).ToArray(),
                Snow = 0f, EdgeSnow = new float[6],
                EdgeFoot = Enumerable.Repeat(grass, 6).ToArray(), EdgeReach = Enumerable.Repeat(0.13f, 6).ToArray(),
                Period = GeologicalAge.Quaternary,
                Table = false, TableTop = 0f, Height = 1f,
                GroundAt = _ => 0f,
                Relief = p => // smooth, rounded dome: no sharp ridges, unlike a mountain's
                {
                    float v = 0f, amp = 0.5f, freq = 1f, max = 0f;
                    for (int o = 0; o < 3; o++)
                    {
                        v += (0.5f + 0.5f * PerlinNoise3D.Sample(p.x * freq + 71f, p.y * freq, 11f * freq)) * amp;
                        max += amp; amp *= 0.5f; freq *= 2f;
                    }
                    return Mathf.Clamp01(v / max);
                },
                Detail = p => Mathf.Clamp01(0.5f + 0.6f * PerlinNoise3D.Sample(p.x * 3f, p.y * 3f, 53f)),
            });
        }

        // A lone mountain (or a mesa's table) on its tile: the map's massif with no neighbours in the range
        private static Mesh Massif(System.Random rng, bool table)
        {
            var rock = table ? new Color(1.3f, 0.95f, 0.72f) : Color.white; // a mesa's dry-country sandstone
            float snow = table ? 0f : 0.3f;
            return MapFeatureMeshes.CreateMassif(rng, 1f, new MapFeatureMeshes.MassifSite
            {
                Apothem = 0.8660254f, BaseY = 0f, Joined = new bool[6],
                Rock = rock, EdgeRock = Enumerable.Repeat(rock, 6).ToArray(),
                Snow = snow, EdgeSnow = Enumerable.Repeat(snow, 6).ToArray(),
                EdgeFoot = Enumerable.Repeat(new Color(0.30f, 0.38f, 0.20f), 6).ToArray(),
                EdgeReach = Enumerable.Repeat(0.2f, 6).ToArray(), Period = GeologicalAge.Quaternary,
                Table = table, TableTop = table ? MapFeatureMeshes.MassifHeight * 0.3f : 0f, Height = 1f,
                GroundAt = _ => 0f,
                Relief = p => // ridged noise, as HexGrid.MountainRelief
                {
                    float v = 0f, amp = 0.5f, freq = 1.3f, max = 0f;
                    for (int o = 0; o < 5; o++)
                    {
                        float r = 1f - Mathf.Abs(PerlinNoise3D.Sample(p.x * freq + 17f, p.y * freq, 3f * freq));
                        v += r * r * amp; max += amp;
                        amp *= 0.5f; freq *= 2.1f;
                    }
                    return Mathf.Clamp01((v / max - 0.3f) / 0.65f);
                },
                Detail = p => Mathf.Clamp01(0.5f + 0.6f * PerlinNoise3D.Sample(p.x * 3f, p.y * 3f, 37f)),
            });
        }

        private static Texture2D LoadPainting(string path)
        {
            if (!paintings.TryGetValue(path, out var painting))
                paintings[path] = painting = Resources.Load<Texture2D>(path);
            return painting;
        }
    }
}
