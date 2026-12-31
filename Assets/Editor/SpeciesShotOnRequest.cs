using System.Globalization;
using System.IO;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the animal models: a file Temp/nh_species.request makes the editor (playing
    // or not) render one model with the map's material, the way the game draws it, to
    // Temp/nh_species_<view>.png: side, three-quarter and a close-up of the head, lit by the open
    // scene's sun and sky (as SpeciesPoseShots). The request is
    // one line: "<model path under Resources> [fur amount] [feathers 0/1] [jaw open, radians] [amoeba
    // shape: the shader's _Ooze seed, a moment of its crawl (ColonyGroup.Microbes)]",
    // e.g. "Models/Species/DinornisRobustus 1.25 0 0.5". The objects it adds to the open scene for the shot are removed again.
    [InitializeOnLoad]
    public static class SpeciesShotOnRequest
    {
        private const string Request = "Temp/nh_species.request";
        private const int Size = 768;
        private const float MapSize = 0.5f; // a big animal's length on the map (SpeciesPoseShots)

        static SpeciesShotOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request)) return;
            var args = File.ReadAllText(Request).Trim().Split(' ', System.StringSplitOptions.RemoveEmptyEntries);
            File.Delete(Request);
            try { Shoot(args); }
            catch (System.Exception e) { File.WriteAllText("Temp/nh_species.txt", e.ToString()); }
        }

        private static Mesh PlantTile(string[] args)
        {
            var rng = new System.Random(args.Length > 2 ? int.Parse(args[2]) : 1);
            var p = System.Linq.Enumerable.First(PlantCatalog.All, x => x.id == args[1]);
            if (args.Length > 3 && args[3] == "specimen") return MapFeatureMeshes.CreateSpecimen(p, rng); // the encyclopedia's picture
            string where = p.terrains != null && p.terrains.Count > 0 ? p.terrains[0] : "";
            switch (p.layer)
            {
                case "under":
                    var kind = where switch { "Lakebed" => UnderKind.Lakebed, "Cave" => UnderKind.Cave, "Rock" => UnderKind.Rock, "DeepSeabed" => UnderKind.DeepSeabed, _ => UnderKind.Seabed };
                    return MapFeatureMeshes.CreateUnderDetail(rng, 1f, kind, p, null);
                case "canopy":
                    return MapFeatureMeshes.CreatePlantStand(rng, 1f, p, null, null);
                case "climber":
                    var host = System.Linq.Enumerable.FirstOrDefault(PlantCatalog.All, x => x.layer == "canopy" && x.form == "Broadleaf" && x != p);
                    return MapFeatureMeshes.CreatePlantStand(rng, 1f, host, null, null, climber: p);
                default:
                    return MapFeatureMeshes.CreatePlantGround(rng, 1f, p, null, System.Enum.TryParse(where, out TerrainKind t) ? t : TerrainKind.Plain);
            }
        }

        // "feature Karst <terrain> [seed] [form]": a karst tile on a bare hex top of that terrain (Hill: sloping
        // down to its rim, as a hill tile standing above its neighbours). With a form (TowerForest, PeakCluster,
        // StoneForest, Haystacks, Sinkhole) seeds from [seed] on are tried until CreateKarst picks that form.
        private static Mesh FeatureTile(string[] args)
        {
            bool hill = args.Length > 2 && args[2] == "Hill";
            int seed = args.Length > 3 ? int.Parse(args[3]) : 1;
            string form = args.Length > 4 ? "Karst" + args[4] : null;
            const float size = 1f, apothem = size * 0.8660254f * 0.985f, drop = 0.07f * size;
            float Ground(Vector2 p)
            {
                if (!hill) return 0f;
                float d = 0f;
                for (int e = 0; e < 3; e++)
                {
                    float ang = (60f * e + 30f) * Mathf.Deg2Rad;
                    d = Mathf.Max(d, Mathf.Abs(p.x * Mathf.Sin(ang) + p.y * Mathf.Cos(ang)));
                }
                return -drop * Mathf.Clamp01(Mathf.InverseLerp(apothem * 0.6f, apothem, d));
            }
            Mesh feature = null;
            for (int tries = 0; tries < 200; tries++, seed++)
            {
                if (feature != null) Object.DestroyImmediate(feature);
                feature = MapFeatureMeshes.CreateKarst(new System.Random(seed), size, Ground, false, 0.8f);
                if (form == null || feature.name == form) break;
            }
            // the tile top: a hex lattice, painted as hill grass
            var verts = new System.Collections.Generic.List<Vector3>();
            var cols = new System.Collections.Generic.List<Color>();
            var tris = new System.Collections.Generic.List<int>();
            const int n = 24;
            float R = apothem / 0.8660254f;
            for (int sx = 0; sx < 6; sx++)
            {
                float a0 = sx * Mathf.PI / 3f, a1 = (sx + 1) * Mathf.PI / 3f;
                var c0 = new Vector2(Mathf.Sin(a0), Mathf.Cos(a0)) * R; var c1 = new Vector2(Mathf.Sin(a1), Mathf.Cos(a1)) * R;
                for (int i = 0; i < n; i++)
                for (int j = 0; j < n - i; j++)
                {
                    Vector2 P(int u, int v) => (c0 * u + c1 * v) / n;
                    void Tri(Vector2 x, Vector2 y, Vector2 z)
                    {
                        foreach (var q in new[] { x, y, z }) { verts.Add(new Vector3(q.x, Ground(q), q.y)); cols.Add(new Color(0.42f, 0.55f, 0.27f)); tris.Add(verts.Count - 1); }
                    }
                    Tri(P(i, j), P(i + 1, j), P(i, j + 1));
                    if (j < n - i - 1) Tri(P(i + 1, j), P(i + 1, j + 1), P(i, j + 1));
                }
            }
            var top = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            top.SetVertices(verts); top.SetColors(cols); top.SetTriangles(tris, 0); top.RecalculateNormals();
            var mesh = new Mesh { name = feature.name, indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.CombineMeshes(new[] { new CombineInstance { mesh = feature, transform = Matrix4x4.identity }, new CombineInstance { mesh = top, transform = Matrix4x4.identity } });
            File.WriteAllText("Temp/nh_feature.txt", $"{feature.name} seed {seed} tris {feature.triangles.Length / 3}");
            Object.DestroyImmediate(feature); Object.DestroyImmediate(top);
            return mesh;
        }

        // A volcano tile whose first two edges join mountain tiles (MassifSite.Saddle, as HexGrid builds
        // it), and those two mountain tiles (joined to each other too), on flat ground
        private static Mesh VolcanoSaddle(string[] args)
        {
            int seed = int.Parse(args[2]);
            const float apothem = 0.8660254f;
            Vector2 Off(int e) { float a = (60f * e + 30f) * Mathf.Deg2Rad; return new Vector2(Mathf.Sin(a), Mathf.Cos(a)) * 2f * apothem; }
            float Relief(Vector2 w) => Mathf.Clamp01(Mathf.PerlinNoise(seed + w.x * 1.3f, w.y * 1.3f) * 0.7f + Mathf.PerlinNoise(w.x * 5f, seed + w.y * 5f) * 0.4f);
            MapFeatureMeshes.MassifSite Site(Vector2 origin, bool[] joined, bool saddle) => new()
            {
                Apothem = apothem, Joined = joined, Rock = Color.white, EdgeRock = new[] { Color.white, Color.white, Color.white, Color.white, Color.white, Color.white },
                Snow = 0.3f, EdgeSnow = new[] { 0.3f, 0.3f, 0.3f, 0.3f, 0.3f, 0.3f }, Saddle = saddle, GroundAt = _ => 0f, Height = 1f,
                Relief = p => Relief(origin + p), Detail = p => Mathf.PerlinNoise((origin.x + p.x) * 4f, (origin.y + p.y) * 4f),
            };
            var parts = new System.Collections.Generic.List<CombineInstance>
            {
                new() { mesh = MapFeatureMeshes.CreateVolcano(new System.Random(seed), 1f, 1.4f, form: System.Enum.Parse<VolcanoForm>(args[1])), transform = Matrix4x4.identity },
                new() { mesh = MapFeatureMeshes.CreateMassif(new System.Random(seed), 1f, Site(Vector2.zero, new[] { true, true, false, false, false, false }, true)), transform = Matrix4x4.identity },
            };
            for (int e = 0; e < 2; e++) // the mountain beyond edge e: joined back across its edge e + 3
            {
                var o = Off(e);
                var joined = new bool[6]; joined[e + 3] = true; joined[e == 0 ? 2 : 5] = true; // and to each other
                parts.Add(new() { mesh = MapFeatureMeshes.CreateMassif(new System.Random(seed + e), 1f, Site(o, joined, false)),
                                  transform = Matrix4x4.Translate(new Vector3(o.x, 0f, o.y)) });
            }
            var mesh = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.CombineMeshes(parts.ToArray(), true, true);
            return mesh;
        }

        private static float Arg(string[] a, int i, float fallback) =>
            a.Length > i && float.TryParse(a[i], NumberStyles.Float, CultureInfo.InvariantCulture, out var v) ? v : fallback;

        private static void Shoot(string[] args)
        {
            // "volcano <form> [seed]" shoots a freshly built volcano prop instead (MapFeatureMeshes.CreateVolcano)
            // "volcano <form> <seed> saddle": the volcano on a tile joined to the range on two sides, with
            // the mountain tiles beyond those edges (VolcanoSaddle)
            // "plant <id> [seed]" shoots a tile planted with that one species, the way its layer is built:
            // under-layer plants on their bed (MapFeatureMeshes.CreateUnderDetail), trees as a stand
            // (CreatePlantStand), climbers on a stand of broadleaf trees, the rest as ground cover (CreatePlantGround);
            // "plant <id> <seed> specimen" the encyclopedia's picture of one plant (CreateSpecimen)
            // "feature Karst <terrain> [seed] [form]" shoots a karst tile on a bare hex top (FeatureTile)
            // "wildfire <u> [tiles] [seed] [forest|grass]" shoots a wildfire on the open scene's map (WildfireShot)
            if (args[0] == "wildfire") { WildfireShot.Shoot(args); return; }
            bool volcano = args[0] == "volcano", plant = args[0] == "plant", feature = args[0] == "feature";
            var model = volcano ? null : Resources.Load<GameObject>(args[0]);
            var mesh = volcano
                ? (args.Length > 3 && args[3] == "saddle" ? VolcanoSaddle(args)
                   : MapFeatureMeshes.CreateVolcano(new System.Random(args.Length > 2 ? int.Parse(args[2]) : 1), 1f, 1.4f,
                                                    form: System.Enum.Parse<VolcanoForm>(args[1])))
                : plant ? PlantTile(args)
                : feature ? FeatureTile(args)
                : model != null ? model.GetComponentInChildren<MeshFilter>()?.sharedMesh : null;
            bool built = volcano || plant || feature;
            if (built) args = new[] { args[0] };
            var material = Resources.Load<Material>("Materials/MapFeatures");
            if (mesh == null || material == null) { File.WriteAllText("Temp/nh_species.txt", $"no mesh or material for {args[0]}"); return; }

            float fur = Arg(args, 1, 0f), feathers = Arg(args, 2, 0f), jaw = Arg(args, 3, 0f);
            var b = mesh.bounds;
            float length = Mathf.Max(b.size.x, b.size.y, b.size.z, 1e-4f);
            var block = new MaterialPropertyBlock();
            block.SetVector("_Fur", feathers > 0.5f ? new Vector4(0f, 0f, 1f, 34f / length) : new Vector4(fur, fur > 0f ? 70f / length : 0f, 0f, 0f));
            block.SetVector("_JawBounds", ColonyGroup.JawBounds(mesh));
            block.SetFloat("_Jaw", jaw);
            if (args.Length > 4)
            {
                block.SetVector("_Ooze", new Vector4(ColonyGroup.OozeAmount, Arg(args, 4, 0f), 0f, 1f));
                block.SetVector("_OozeBody", new Vector4(b.center.x, b.center.y, b.center.z, Mathf.Max(b.extents.x, b.extents.z)));
            }

            block.SetVector("_Creature", SpeciesColonies.CreatureFlags(mesh));
            var normalMap = feathers > 0.5f ? null : Resources.Load<Texture2D>(args[0] + "_N"); // SpeciesDetail.ApplyNormalMap
            if (normalMap != null) block.SetTexture("_DetailNormal", normalMap);
            block.SetFloat("_DetailStrength", normalMap != null ? 1f : 0f);

            // as SpeciesPoseShots: the open scene's sun and sky, the model at its map size well away from the map
            var origin = new Vector3(0f, 0f, -500f);
            float scale = MapSize / length;
            var go = new GameObject("SpeciesShot") { hideFlags = HideFlags.DontSave };
            go.transform.position = origin;
            go.transform.localScale = Vector3.one * scale;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = material;
            mr.SetPropertyBlock(block);
            var camGo = new GameObject("SpeciesShotCam") { hideFlags = HideFlags.DontSave };
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 30f;
            cam.nearClipPlane = 0.005f;
            cam.farClipPlane = 50f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.14f, 0.3f, 0.36f);
            var rt = new RenderTexture(Size, Size, 24) { antiAliasing = 4 };
            cam.targetTexture = rt;
            var tex = new Texture2D(Size, Size, TextureFormat.RGBA32, false);
            try
            {
                Vector3 W(Vector3 local) => origin + local * scale;
                // the head: the front quarter of the model, near the top (models face +z)
                var head = new Vector3(b.center.x, b.min.y + b.size.y * 0.85f, b.max.z - b.size.z * 0.12f);
                var views = new (string name, Vector3 look, float yaw, float pitch, float dist)[]
                {
                    ("side",    W(b.center), 90f,  8f, MapSize * 2.4f),
                    ("quarter", W(b.center), 145f, 15f, MapSize * 2.4f),
                    ("head",    W(head),     120f, 10f, MapSize * 0.8f),
                    ("top",     W(b.center), 150f, 50f, MapSize * (built ? 0.9f : 2.4f)), // as the map camera looks down
                };
                using var log = new StringWriter();
                foreach (var v in views)
                {
                    var rot = Quaternion.Euler(v.pitch, v.yaw, 0f);
                    cam.transform.SetPositionAndRotation(v.look - rot * Vector3.forward * v.dist, rot);
                    cam.Render();
                    RenderTexture.active = rt;
                    tex.ReadPixels(new Rect(0, 0, Size, Size), 0, 0);
                    RenderTexture.active = null;
                    tex.Apply();
                    File.WriteAllBytes($"Temp/nh_species_{v.name}.png", tex.EncodeToPNG());
                    log.WriteLine($"{v.name}: Temp/nh_species_{v.name}.png");
                }
                log.WriteLine($"bounds {b}, uv0 {mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0)}, normal map {normalMap != null}");
                File.WriteAllText("Temp/nh_species.txt", log.ToString());
            }
            finally
            {
                cam.targetTexture = null;
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(camGo);
                Object.DestroyImmediate(go);
                Object.DestroyImmediate(tex);
                if (built) Object.DestroyImmediate(mesh);
            }
        }
    }
}
