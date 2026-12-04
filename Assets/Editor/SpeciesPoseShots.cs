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
    public static class SpeciesPoseShots
    {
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
