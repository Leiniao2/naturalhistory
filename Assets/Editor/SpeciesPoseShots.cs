using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Look-dev for the animal models in motion: renders a ground walker with the map's material and
    // the game's walking parameters (SpeciesColonies / ColonyGroup) at four moments of its stride,
    // from the side and three-quarter front, plus a close view of the hips, into one sheet per model.
    // Batch mode:
    //   Unity -batchmode -projectPath . -executeMethod NaturalHistory.EditorTools.SpeciesPoseShots.Run
    //         -poseModels "Models/Species/GastornisGiganteus:0.36:1:1,…"   (path:mapHip:legPairs:feathers)
    //         -poseOut Build/poses
    // The sheet is <out>/<model name>.png: rows side / quarter / hips, columns the stride phases.
    // In the open editor (playing or not), a file Temp/nh_pose.request does the same for species by
    // id, with their species.json walking data (mapHip, mapLegs, mapLegFront / mapLegRear...): one
    // line "<species id>[,<species id>...] [phases, default 6] [stride, radians: default the walk's 0.5;
    // 0 = standing still]". The sheets go to Temp/nh_pose/<id>.png, rows the map's view, straight down
    // and from the side; Temp/nh_pose.txt lists them.
    [InitializeOnLoad]
    public static class SpeciesPoseShots
    {
        private const string Request = "Temp/nh_pose.request";

        static SpeciesPoseShots() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request)) return;
            var args = File.ReadAllText(Request).Trim().Split(' ', System.StringSplitOptions.RemoveEmptyEntries);
            File.Delete(Request);
            try
            {
                var all = JsonUtility.FromJson<NaturalHistory.Data.SpeciesCollection>(Resources.Load<TextAsset>("Data/species").text).species;
                int phases = args.Length > 1 ? int.Parse(args[1]) : 6;
                float stride = args.Length > 2 ? float.Parse(args[2], CultureInfo.InvariantCulture) : 0.5f; // SpeciesColonies.WalkStride
                Directory.CreateDirectory("Temp/nh_pose");
                using var log = new StringWriter();
                foreach (var id in args[0].Split(','))
                {
                    var def = all.Find(s => s.id == id);
                    if (def == null || string.IsNullOrEmpty(def.model)) { log.WriteLine($"{id}: no such species or no model"); continue; }
                    string file = $"Temp/nh_pose/{id}.png";
                    log.WriteLine($"{id}: {file} {ShootSpecies(def, phases, stride, file)}");
                }
                File.WriteAllText("Temp/nh_pose.txt", log.ToString());
            }
            catch (System.Exception e) { File.WriteAllText("Temp/nh_pose.txt", e.ToString()); }
        }

        // as SpeciesColonies sets a ground walker up (its stride, walking, at the given phases)
        private static string ShootSpecies(NaturalHistory.Data.SpeciesDefinition def, int phases, float stride, string file)
        {
            var mesh = NaturalHistory.World.SpeciesColonies.LoadMesh(def); // an insect's with its legs marked (LimbMeshes.ForWalker)
            var material = Resources.Load<Material>("Materials/MapFeatures");
            if (mesh == null || material == null) return $"no mesh or material for {def.model}";
            bool marked = NaturalHistory.World.LimbMeshes.Walks(mesh);
            var source = Resources.Load<GameObject>(def.model)?.GetComponentInChildren<MeshFilter>()?.sharedMesh;
            string note = source != null && NaturalHistory.World.LimbMeshes.Notes.TryGetValue(source, out var n) ? " (" + n + ")" : "";
            string legs = "legs not marked: everything below the hips swings" + note;
            if (marked) // the marked legs' vertices: left / right, in step with the left fore leg or with the other half of the tripod
            {
                var lash = new System.Collections.Generic.List<Vector4>();
                mesh.GetUVs(3, lash);
                var v = mesh.vertices;
                int[] count = new int[4];
                for (int i = 0; i < lash.Count; i++)
                    if (lash[i].y > 1.5f) count[(v[i].x < 0f ? 0 : 2) + (lash[i].w > 1f ? 0 : 1)]++;
                legs = $"legs marked: left {count[0]} / {count[1]}, right {count[2]} / {count[3]} vertices (phase pi / 0)" + note;
            }

            var b = mesh.bounds;
            float length = Mathf.Max(b.size.x, b.size.y, b.size.z, 1e-4f);
            float hipY = b.min.y + (def.mapHip > 0f ? def.mapHip : 0.45f) * b.size.y;
            float pairs = def.mapLegs > 0 ? def.mapLegs : 2;
            var block = new MaterialPropertyBlock();
            block.SetVector("_StrideLegs", new Vector4(hipY, hipY - b.min.y, b.min.z, b.max.z));
            block.SetVector("_StrideLegPos", marked ? new Vector4(0f, 0f, 0f, 2f)
                : def.mapLegFront > 0f && def.mapLegRear > def.mapLegFront
                ? new Vector4(1f - def.mapLegRear, 1f - def.mapLegFront, def.mapLegBand > 0f ? def.mapLegBand : 0.2f, 1f)
                : Vector4.zero);
            block.SetVector("_StrideMode", new Vector4(pairs, 0f, 0f, pairs == 2 ? 0.75f : 0.6f)); // ColonyGroup.Locomote's walk
            block.SetFloat("_Stride", stride);
            block.SetVector("_Creature", NaturalHistory.World.SpeciesColonies.CreatureFlags(mesh));
            var normalMap = Resources.Load<Texture2D>(def.model + "_N");
            if (normalMap != null) block.SetTexture("_DetailNormal", normalMap);
            block.SetFloat("_DetailStrength", normalMap != null ? 1f : 0f);

            var sheet = new Texture2D(Cell * phases, Cell * 3, TextureFormat.RGBA32, false);
            var origin = new Vector3(0f, 0f, -500f);
            var go = new GameObject("PoseShot") { hideFlags = HideFlags.DontSave };
            go.transform.position = origin;
            float scale = MapSize / length;
            go.transform.localScale = Vector3.one * scale;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = material;
            var camGo = new GameObject("PoseCam") { hideFlags = HideFlags.DontSave };
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 30f;
            cam.nearClipPlane = 0.005f;
            cam.farClipPlane = 50f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.14f, 0.3f, 0.36f);
            var rt = new RenderTexture(Cell, Cell, 24) { antiAliasing = 4 };
            cam.targetTexture = rt;
            try
            {
                Vector3 W(Vector3 local) => origin + local * scale;
                var views = new (float yaw, float pitch)[] { (150f, 50f), (0f, 89.9f), (90f, 6f) }; // the map's view, straight down (head up), side
                for (int row = 0; row < views.Length; row++)
                for (int col = 0; col < phases; col++)
                {
                    block.SetFloat("_StridePhase", (float)col / phases * Mathf.PI * 2f);
                    mr.SetPropertyBlock(block);
                    var rot = Quaternion.Euler(views[row].pitch, views[row].yaw, 0f);
                    cam.transform.SetPositionAndRotation(W(b.center) - rot * Vector3.forward * MapSize * 2.2f, rot);
                    cam.Render();
                    RenderTexture.active = rt;
                    sheet.ReadPixels(new Rect(0, 0, Cell, Cell), col * Cell, (2 - row) * Cell);
                    RenderTexture.active = null;
                }
                sheet.Apply();
                File.WriteAllBytes(file, sheet.EncodeToPNG());
                return legs;
            }
            finally
            {
                cam.targetTexture = null;
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(camGo);
                Object.DestroyImmediate(go);
                Object.DestroyImmediate(sheet);
            }
        }

        private const int Cell = 384;
        private const float MapSize = 0.5f; // a big ground animal's length on the map (SpeciesColonies.Layouts, grown by body size)
        private const float WalkStride = 0.42f; // SpeciesColonies.WalkStride
        private static readonly float[] Phases = { 0f, 0.25f, 0.5f, 0.75f };

        public static void Run()
        {
            string models = Arg("-poseModels", "Models/Species/GastornisGiganteus:0.36:1:1");
            string outDir = Arg("-poseOut", "Build/poses");
            Directory.CreateDirectory(outDir);
            UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Scenes/Game.unity");
            DynamicGI.UpdateEnvironment();
            // -poseSsao 0: without the ambient occlusion (this run only)
            if (Arg("-poseSsao", "1") == "0")
            {
                var renderer = AssetDatabase.LoadAssetAtPath<UnityEngine.Rendering.Universal.UniversalRendererData>("Assets/Settings/URP/NH_Renderer.asset");
                if (renderer != null)
                    foreach (var f in renderer.rendererFeatures)
                        if (f is UnityEngine.Rendering.Universal.ScreenSpaceAmbientOcclusion) f.SetActive(false);
            } // the sky's ambient, which batch mode doesn't compute by itself
            foreach (var entry in models.Split(','))
            {
                var parts = entry.Split(':');
                float hip = parts.Length > 1 ? float.Parse(parts[1], CultureInfo.InvariantCulture) : 0.45f;
                float pairs = parts.Length > 2 ? float.Parse(parts[2], CultureInfo.InvariantCulture) : 2f;
                bool feathers = parts.Length > 3 && parts[3] == "1";
                Shoot(parts[0], hip, pairs, feathers, outDir);
            }
            Debug.Log("[PoseShots] done");
            EditorApplication.Exit(0);
        }

        private static string Arg(string name, string fallback)
        {
            var a = System.Environment.GetCommandLineArgs();
            for (int i = 0; i < a.Length - 1; i++) if (a[i] == name) return a[i + 1];
            return fallback;
        }

        private static void Shoot(string path, float mapHip, float pairs, bool feathers, string outDir)
        {
            var model = Resources.Load<GameObject>(path);
            var mesh = model != null ? model.GetComponentInChildren<MeshFilter>()?.sharedMesh : null;
            var material = Resources.Load<Material>("Materials/MapFeatures");
            if (mesh == null || material == null) { Debug.LogError($"[PoseShots] no mesh or material for {path}"); return; }

            var b = mesh.bounds;
            float length = Mathf.Max(b.size.x, b.size.y, b.size.z, 1e-4f);
            float hipY = b.min.y + mapHip * b.size.y;
            var block = new MaterialPropertyBlock();
            block.SetVector("_Fur", feathers ? new Vector4(0f, 0f, 1f, 34f / length) : Vector4.zero);
            block.SetVector("_StrideLegs", new Vector4(hipY, hipY - b.min.y, b.min.z, b.max.z));
            block.SetVector("_StrideMode", new Vector4(pairs, 0f, 0f, pairs == 2 ? 0.75f : 0.6f));
            block.SetFloat("_Stride", WalkStride);
            block.SetVector("_Creature", NaturalHistory.World.SpeciesColonies.CreatureFlags(mesh));
            var normalMap = (Arg("-poseDetail", "1") == "0" || feathers) ? null : Resources.Load<Texture2D>(path + "_N"); // SpeciesDetail.ApplyNormalMap (none on feathered birds); -poseDetail 0: without
            if (normalMap != null) block.SetTexture("_DetailNormal", normalMap);
            block.SetFloat("_DetailStrength", normalMap != null ? 1f : 0f);

            // the game scene's sun, sky and post-processing; the model stands well away from the map
            var sheet = new Texture2D(Cell * Phases.Length, Cell * 3, TextureFormat.RGBA32, false);
            var origin = new Vector3(0f, 0f, -500f);
            var go = new GameObject("PoseShot") { hideFlags = HideFlags.DontSave };
            go.transform.position = origin;
            float scale = MapSize / length; // the size it has on the map
            go.transform.localScale = Vector3.one * scale;
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var mr = go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = material;
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.hideFlags = HideFlags.DontSave;
            ground.transform.position = origin + Vector3.up * (b.min.y * scale);
            ground.GetComponent<Renderer>().sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/Lit")) { color = new Color(0.45f, 0.42f, 0.33f) };
            var camGo = new GameObject("PoseCam") { hideFlags = HideFlags.DontSave };
            var cam = camGo.AddComponent<Camera>();
            cam.fieldOfView = 30f;
            cam.nearClipPlane = 0.005f;
            cam.farClipPlane = 50f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.14f, 0.3f, 0.36f);
            var rt = new RenderTexture(Cell, Cell, 24) { antiAliasing = 4 };
            cam.targetTexture = rt;
            try
            {
                Vector3 W(Vector3 local) => origin + local * scale;
                var hips = new Vector3(b.center.x, hipY, b.center.z);
                var views = new (Vector3 look, float yaw, float pitch, float dist)[]
                {
                    (W(b.center), 90f,  6f,  MapSize * 2.3f),
                    (W(b.center), 150f, 18f, MapSize * 2.3f),
                    (W(hips),     110f, -4f, MapSize * 1.0f),
                };
                for (int row = 0; row < views.Length; row++)
                for (int col = 0; col < Phases.Length; col++)
                {
                    var v = views[row];
                    block.SetFloat("_StridePhase", Phases[col] * Mathf.PI * 2f);
                    mr.SetPropertyBlock(block);
                    var rot = Quaternion.Euler(v.pitch, v.yaw, 0f);
                    cam.transform.SetPositionAndRotation(v.look - rot * Vector3.forward * v.dist, rot);
                    cam.Render();
                    RenderTexture.active = rt;
                    sheet.ReadPixels(new Rect(0, 0, Cell, Cell), col * Cell, (2 - row) * Cell);
                    RenderTexture.active = null;
                }
                sheet.Apply();
                File.WriteAllBytes(Path.Combine(outDir, Path.GetFileName(path) + ".png"), sheet.EncodeToPNG());
            }
            finally
            {
                cam.targetTexture = null;
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(camGo);
                Object.DestroyImmediate(ground);
                Object.DestroyImmediate(go);
                Object.DestroyImmediate(sheet);
            }
        }
    }
}
