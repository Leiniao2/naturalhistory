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

        private static float Arg(string[] a, int i, float fallback) =>
            a.Length > i && float.TryParse(a[i], NumberStyles.Float, CultureInfo.InvariantCulture, out var v) ? v : fallback;

        private static void Shoot(string[] args)
        {
            // "volcano <form> [seed]" shoots a freshly built volcano prop instead (MapFeatureMeshes.CreateVolcano)
            // "plant <id> [seed]" shoots a seabed tile planted with that one species (MapFeatureMeshes.CreateUnderDetail)
            bool volcano = args[0] == "volcano", plant = args[0] == "plant";
            var model = volcano ? null : Resources.Load<GameObject>(args[0]);
            var mesh = volcano
                ? MapFeatureMeshes.CreateVolcano(new System.Random(args.Length > 2 ? int.Parse(args[2]) : 1), 1f, 1.4f,
                                                 form: System.Enum.Parse<VolcanoForm>(args[1]))
                : plant
                ? MapFeatureMeshes.CreateUnderDetail(new System.Random(args.Length > 2 ? int.Parse(args[2]) : 1), 1f, UnderKind.Seabed,
                                                     System.Linq.Enumerable.First(PlantCatalog.All, p => p.id == args[1]), null)
                : model != null ? model.GetComponentInChildren<MeshFilter>()?.sharedMesh : null;
            bool built = volcano || plant;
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
