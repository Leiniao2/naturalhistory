using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the bioworks models: a file Temp/nh_bioworks.request makes the editor (playing
    // or not) render every work in bioworks.json (MapFeatureMeshes.CreateBiowork) with the map's
    // material on a tile-sized hexagon of ground or seabed, from the game camera's angle, to
    // Temp/nh_bioworks/<id>.png, and all of them on Temp/nh_bioworks/sheet.png (in the order listed in
    // Temp/nh_bioworks.txt, with each model's vertex count). The request is one line: a seed, then
    // optionally the ids to shoot (all if none); "id:species" shoots the work as that species builds it
    // (BioworkLook), "id:*" once for each of its builders, and "*:*" every work for every builder.
    // Temp/nh_bioworks_<name>.request writes to
    // Temp/nh_bioworks_<name>/ and Temp/nh_bioworks_<name>.txt instead, so several can be asked for at
    // once. Temp/nh_refresh.request makes the editor pick up changed scripts (AssetDatabase.Refresh)
    // without being brought to the front. As SpeciesShotOnRequest, the objects it adds to the open
    // scene are removed again.
    [InitializeOnLoad]
    public static class BioworkShotOnRequest
    {
        private const string Refresh = "Temp/nh_refresh.request";
        private const int Size = 640, SheetCols = 5, Thumb = 320, MaxSheetRows = 6;

        // the works on the sea floor; the others are drawn on land
        private static readonly HashSet<string> Sea = new()
            { "tube_reef", "sponge_reef", "coral_reef", "crinoid_garden", "foram_bank", "brachiopod_bank", "shell_bank", "bioturbated_seabed" };
        private static readonly Color Ground = new(0.50f, 0.44f, 0.32f), Seabed = new(0.42f, 0.46f, 0.44f);

        static BioworkShotOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (File.Exists(Refresh)) { File.Delete(Refresh); AssetDatabase.Refresh(); return; }
            if (EditorApplication.isCompiling || EditorApplication.isUpdating || !Directory.Exists("Temp")) return;
            foreach (var request in Directory.GetFiles("Temp", "nh_bioworks*.request"))
            {
                var name = Path.GetFileNameWithoutExtension(request);
                var args = File.ReadAllText(request).Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries);
                File.Delete(request);
                try { Shoot(args.Length > 0 && int.TryParse(args[0], out int seed) ? seed : 1, new HashSet<string>(args.Skip(1)), $"Temp/{name}", $"Temp/{name}.txt"); }
                catch (System.Exception e) { File.WriteAllText($"Temp/{name}.txt", e.ToString()); }
            }
        }

        private static void Shoot(int seed, HashSet<string> only, string Out, string logPath)
        {
            var material = Resources.Load<Material>("Materials/MapFeatures");
            var json = Resources.Load<TextAsset>("Data/bioworks");
            if (material == null || json == null) { File.WriteAllText(logPath, "no material or bioworks.json"); return; }
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();
            var shots = new List<(string name, string id, GeologicalAge age, SpeciesDefinition builder)>();
            var works = JsonUtility.FromJson<BioworksFile>(json.text).bioworks;
            foreach (var id in Ids(json.text))
            {
                var asked = only.Where(o => o == id || o.StartsWith(id + ":") || o.StartsWith("*:")).ToList();
                if (only.Count > 0 && asked.Count == 0) continue;
                var work = works.FirstOrDefault(w => w.id == id);
                foreach (var o in asked.DefaultIfEmpty(id))
                {
                    string who = o.Contains(':') ? o.Substring(o.IndexOf(':') + 1) : null;
                    var builders = who == null ? new List<SpeciesDefinition> { null }
                        : who == "*" ? GameDataLoader.Species.Where(d => d != null && Bioworks.Builds(work, d)).ToList()
                        : new List<SpeciesDefinition> { GameDataLoader.GetSpecies(who) };
                    foreach (var builder in builders)
                    {
                        // a builder's work in its own period; the generic coral reef also as Paleozoic corals
                        var age = builder != null && System.Enum.TryParse(builder.firstAge, true, out GeologicalAge first) ? first : GeologicalAge.Quaternary;
                        string name = builder != null ? $"{id}__{builder.id}" : id;
                        if (builder == null && id == "coral_reef") shots.Add(("coral_reef_paleozoic", id, GeologicalAge.Permian, null)); // tabulate and rugose corals
                        shots.Add((name, id, age, builder));
                    }
                }
            }
            Directory.CreateDirectory(Out);

            var origin = new Vector3(0f, 0f, -500f);
            var go = new GameObject("BioworkShot") { hideFlags = HideFlags.DontSave };
            go.transform.position = origin;
            var filter = go.AddComponent<MeshFilter>();
            go.AddComponent<MeshRenderer>().sharedMaterial = material;
            var flora = new GameObject("BioworkShotPlants") { hideFlags = HideFlags.DontSave };
            flora.transform.position = origin;
            var floraFilter = flora.AddComponent<MeshFilter>();
            flora.AddComponent<MeshRenderer>().sharedMaterial = material;
            var ground = new GameObject("BioworkShotGround") { hideFlags = HideFlags.DontSave };
            ground.transform.position = origin;
            var groundFilter = ground.AddComponent<MeshFilter>();
            ground.AddComponent<MeshRenderer>().sharedMaterial = material;
            var camGo = new GameObject("BioworkShotCam") { hideFlags = HideFlags.DontSave };
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 30f;
            cam.nearClipPlane = 0.005f;
            cam.farClipPlane = 50f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.14f, 0.3f, 0.36f);
            var rt = new RenderTexture(Size, Size, 24) { antiAliasing = 4 };
            cam.targetTexture = rt;
            var tex = new Texture2D(Size, Size, TextureFormat.RGBA32, false);
            int rows = Mathf.Clamp((shots.Count + SheetCols - 1) / SheetCols, 1, MaxSheetRows); // the sheet shows the first ones only
            var sheet = new Texture2D(SheetCols * Thumb, rows * Thumb, TextureFormat.RGBA32, false);
            var fill = new Color[sheet.width * sheet.height];
            for (int i = 0; i < fill.Length; i++) fill[i] = cam.backgroundColor;
            sheet.SetPixels(fill);
            var hexLand = Hexagon(Ground);
            var hexSea = Hexagon(Seabed);
            var made = new List<Mesh>();
            using var log = new StringWriter();
            try
            {
                for (int i = 0; i < shots.Count; i++)
                {
                    var (name, id, age, builder) = shots[i];
                    bool sea = Sea.Contains(id);
                    var mesh = MapFeatureMeshes.CreateBiowork(id, new System.Random(seed), 1f, age, sea, null,
                                                              BioworkLook.For(works.FirstOrDefault(w => w.id == id), builder));
                    if (mesh == null) { log.WriteLine($"{i}: {name}: no model"); continue; }
                    made.Add(mesh);
                    filter.sharedMesh = mesh;
                    groundFilter.sharedMesh = sea ? hexSea : hexLand;
                    // the sample tile's own plants grown round the work, as Bioworks does in the game
                    var plants = PlantsRound(id, age, mesh, seed);
                    if (plants != null) made.Add(plants);
                    floraFilter.sharedMesh = plants;
                    var b = mesh.bounds;
                    // the same framing for every work (the whole tile, so they compare at one scale), then a close-up
                    var rot = Quaternion.Euler(58f, 0f, 0f); // as the game camera: looking north, from high up
                    var look = origin + new Vector3(0f, b.center.y, 0f);
                    for (int shot = 0; shot < 2; shot++)
                    {
                        float r = shot == 0 ? 1.05f : 0.42f;
                        cam.transform.SetPositionAndRotation(look - rot * Vector3.forward * (r / Mathf.Tan(15f * Mathf.Deg2Rad)), rot);
                        cam.Render();
                        RenderTexture.active = rt;
                        tex.ReadPixels(new Rect(0, 0, Size, Size), 0, 0);
                        RenderTexture.active = null;
                        tex.Apply();
                        File.WriteAllBytes(shot == 0 ? $"{Out}/{name}.png" : $"{Out}/{name}_close.png", tex.EncodeToPNG());
                        if (shot > 0 || i >= rows * SheetCols) continue;
                        int col = i % SheetCols, row = rows - 1 - i / SheetCols;
                        for (int y = 0; y < Thumb; y++)
                        for (int x = 0; x < Thumb; x++)
                            sheet.SetPixel(col * Thumb + x, row * Thumb + y, tex.GetPixelBilinear((x + 0.5f) / Thumb, (y + 0.5f) / Thumb));
                    }
                    log.WriteLine($"{i}: {name} ({age}{(sea ? ", seabed" : "")}) bounds {b.size}, {mesh.vertexCount} vertices");
                }
                sheet.Apply();
                File.WriteAllBytes($"{Out}/sheet.png", sheet.EncodeToPNG());
                File.WriteAllText(logPath, log.ToString());
            }
            finally
            {
                cam.targetTexture = null;
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(camGo);
                Object.DestroyImmediate(go);
                Object.DestroyImmediate(ground);
                Object.DestroyImmediate(flora);
                Object.DestroyImmediate(tex);
                Object.DestroyImmediate(sheet);
                Object.DestroyImmediate(hexLand);
                Object.DestroyImmediate(hexSea);
                foreach (var m in made) Object.DestroyImmediate(m);
            }
        }

        // A sample tile for each work, of the kind it is built on: woodland (oak and beech over meadow
        // grass), grassland or savanna, a reed marsh, a seagrass bed (dasyclad algae before seagrasses)
        private static Mesh PlantsRound(string id, GeologicalAge age, Mesh work, int seed)
        {
            PlantDefinition P(string pid) => PlantCatalog.All.FirstOrDefault(p => p.id == pid);
            var rng = new System.Random(seed + 2);
            MapFeatureMeshes.SetPlantKeepOut(MapFeatureMeshes.BioworkFootprint(work, 1f, 0.04f));
            try
            {
                switch (id)
                {
                    case "ant_nest": case "beehive": case "spider_web": case "bat_roost": case "glowworm_grotto": case "beaver_pond":
                        return MapFeatureMeshes.CreatePlantStand(rng, 1f, P("quercus"), P("fagus"), P("poa"));
                    case "termite_mound": case "wallow":
                        return MapFeatureMeshes.CreatePlantGround(rng, 1f, P("themeda"), P("stipa"), TerrainKind.Savanna);
                    case "gator_hole":
                        return MapFeatureMeshes.CreatePlantGround(rng, 1f, P("typha"), null, TerrainKind.Wetland);
                    case "burrow_warren": case "nesting_ground":
                        return MapFeatureMeshes.CreatePlantGround(rng, 1f, P("poa"), P("festuca"), TerrainKind.Plain, sparse: id == "nesting_ground");
                    default: // the sea
                        bool modern = age >= GeologicalAge.Paleogene; // (red and green algae are painted on the floor, not modelled)
                        return MapFeatureMeshes.CreateUnderDetail(rng, 1f, UnderKind.Seabed, modern ? P("thalassia") : P("rhabdoporella"), modern ? P("posidonia") : P("solenopora"));
                }
            }
            finally { MapFeatureMeshes.SetPlantKeepOut(null); }
        }

        // The "id" values of bioworks.json, in order
        private static IEnumerable<string> Ids(string json)
        {
            const string key = "\"id\"";
            for (int at = json.IndexOf(key); at >= 0; at = json.IndexOf(key, at + 1))
            {
                int q0 = json.IndexOf('"', json.IndexOf(':', at) + 1), q1 = json.IndexOf('"', q0 + 1);
                yield return json.Substring(q0 + 1, q1 - q0 - 1);
            }
        }

        // A flat, pointy-topped hexagon the size of a tile (corner radius 1, as size 1), a little below the work's foot
        private static Mesh Hexagon(Color c)
        {
            var verts = new List<Vector3> { new(0f, -0.01f, 0f) };
            var tris = new List<int>();
            for (int k = 0; k < 6; k++)
            {
                float a = (90f - k * 60f) * Mathf.Deg2Rad;
                verts.Add(new Vector3(Mathf.Cos(a), -0.01f, Mathf.Sin(a)));
                tris.AddRange(new[] { 0, 1 + k, 1 + (k + 1) % 6 });
            }
            var mesh = new Mesh { hideFlags = HideFlags.DontSave };
            mesh.SetVertices(verts);
            mesh.SetTriangles(tris, 0);
            var colors = new Color[verts.Count];
            for (int i = 0; i < colors.Length; i++) colors[i] = c;
            mesh.colors = colors;
            mesh.RecalculateNormals();
            if (mesh.normals[0].y < 0f) { tris.Reverse(); mesh.SetTriangles(tris, 0); mesh.RecalculateNormals(); }
            return mesh;
        }
    }
}
