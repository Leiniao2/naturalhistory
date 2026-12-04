using System.Globalization;
using System.IO;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the animal models: a file Temp/nh_species.request makes the editor (playing
    // or not) render one model with the map's material, the way the game draws it, to
    // Temp/nh_species_<view>.png: side, three-quarter and a close-up of the head. The request is
    // one line: "<model path under Resources> [fur amount] [feathers 0/1] [jaw open, radians]",
    // e.g. "Models/Species/DinornisRobustus 1.25 0 0.5". Nothing in the open scene is touched.
    [InitializeOnLoad]
    public static class SpeciesShotOnRequest
    {
        private const string Request = "Temp/nh_species.request";
        private const int Size = 768;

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
            var model = Resources.Load<GameObject>(args[0]);
            var mesh = model != null ? model.GetComponentInChildren<MeshFilter>()?.sharedMesh : null;
            var material = Resources.Load<Material>("Materials/MapFeatures");
            if (mesh == null || material == null) { File.WriteAllText("Temp/nh_species.txt", $"no mesh or material for {args[0]}"); return; }

            float fur = Arg(args, 1, 0f), feathers = Arg(args, 2, 0f), jaw = Arg(args, 3, 0f);
            var b = mesh.bounds;
            float length = Mathf.Max(b.size.x, b.size.y, b.size.z, 1e-4f);
            var block = new MaterialPropertyBlock();
            block.SetVector("_Fur", feathers > 0.5f ? new Vector4(0f, 0f, 1f, 34f / length) : new Vector4(fur, fur > 0f ? 70f / length : 0f, 0f, 0f));
            block.SetVector("_JawBounds", ColonyGroup.JawBounds(mesh));
            block.SetFloat("_Jaw", jaw);

            var preview = new PreviewRenderUtility();
            try
            {
                var cam = preview.camera;
                cam.fieldOfView = 30f;
                cam.nearClipPlane = 0.01f;
                cam.farClipPlane = length * 20f;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = new Color(0.14f, 0.3f, 0.36f);
                preview.lights[0].intensity = 1.2f;
                preview.lights[0].transform.rotation = Quaternion.Euler(40f, -30f, 0f);
                preview.lights[1].intensity = 0.5f;
                preview.ambientColor = new Color(0.35f, 0.35f, 0.38f);

                // the head: the front quarter of the model, near the top (models face +z)
                var head = new Vector3(b.center.x, b.min.y + b.size.y * 0.85f, b.max.z - b.size.z * 0.12f);
                var views = new (string name, Vector3 look, float yaw, float pitch, float dist)[]
                {
                    ("side",    b.center, 90f,  8f, length * 2.4f),
                    ("quarter", b.center, 145f, 15f, length * 2.4f),
                    ("head",    head,     100f, 6f, length * 0.75f),
                };
                using var log = new StringWriter();
                foreach (var v in views)
                {
                    var rot = Quaternion.Euler(v.pitch, v.yaw, 0f);
                    cam.transform.position = v.look - rot * Vector3.forward * v.dist;
                    cam.transform.rotation = rot;
                    preview.BeginStaticPreview(new Rect(0, 0, Size, Size));
                    preview.DrawMesh(mesh, Matrix4x4.identity, material, 0, block);
                    preview.Render(true);
                    var tex = preview.EndStaticPreview();
                    File.WriteAllBytes($"Temp/nh_species_{v.name}.png", tex.EncodeToPNG());
                    Object.DestroyImmediate(tex);
                    log.WriteLine($"{v.name}: Temp/nh_species_{v.name}.png");
                }
                log.WriteLine($"bounds {b}, uv0 {mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0)}");
                File.WriteAllText("Temp/nh_species.txt", log.ToString());
            }
            finally { preview.Cleanup(); }
        }
    }
}
