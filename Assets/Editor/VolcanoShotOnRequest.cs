using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the volcano tiles (VolcanoMeshes): a file Temp/nh_volcano.request makes the
    // editor (playing or not) build a volcano tile among mountain tiles, as on the map (three of its
    // neighbours a range joined to it, the rest flat ground), and render it from the map camera's angle
    // and from low down, side by side, to Temp/nh_volcano/<form>_<seed>.png. The request lists forms
    // (VolcanoForm names, default all) and optionally "seeds=N" (default 1) and "snow=S" (the range's
    // snow line, default 0.35).
    [InitializeOnLoad]
    public static class VolcanoShotOnRequest
    {
        private const string Request = "Temp/nh_volcano.request", Out = "Temp/nh_volcano";
        private const int Size = 900;
        private static readonly Vector3 Origin = new(0f, -3000f, 0f);
        private const int Layer = 31;
        private const float Apothem = 0.8660254f;
        private static Camera camera;

        static VolcanoShotOnRequest() => EditorApplication.update += Tick;

        private static Vector2 Dir(int e) { float a = (60f * e + 30f) * Mathf.Deg2Rad; return new Vector2(Mathf.Sin(a), Mathf.Cos(a)); }

        private static float Relief(Vector2 p)
        {
            float v = 0f, amp = 0.5f, freq = 1.3f, max = 0f;
            for (int o = 0; o < 5; o++)
            {
                float r = 1f - Mathf.Abs(Mathf.PerlinNoise(p.x * freq + 31.7f, p.y * freq + 11.3f) * 2f - 1f);
                v += r * r * amp; max += amp; amp *= 0.5f; freq *= 2.1f;
            }
            return Mathf.Clamp01((v / max - 0.3f) / 0.65f) * 0.9f;
        }
        private static float Detail(Vector2 p) => Mathf.Clamp01(0.5f + 0.6f * (Mathf.PerlinNoise(p.x * 3f + 5f, p.y * 3f + 7f) - 0.5f) * 2f * 0.5f);

        private static void Tick()
        {
            if (!File.Exists(Request) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var args = File.ReadAllText(Request).Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries).ToList();
            File.Delete(Request);
            Directory.CreateDirectory(Out);
            var log = new List<string>();
            try
            {
                int seeds = 1; float snow = 0.35f;
                foreach (var s in args.Where(x => x.StartsWith("seeds=")).ToList()) { seeds = int.Parse(s.Substring(6)); args.Remove(s); }
                foreach (var s in args.Where(x => x.StartsWith("snow=")).ToList()) { snow = float.Parse(s.Substring(5), System.Globalization.CultureInfo.InvariantCulture); args.Remove(s); }
                var all = System.Enum.GetValues(typeof(VolcanoForm)).Cast<VolcanoForm>().ToList();
                var forms = args.Count == 0 || args.Contains("all") ? all : all.Where(f => args.Contains(f.ToString())).ToList();

                // the tiles: the volcano in the middle, a range on its north-east side (edges 0..2)
                var tiles = new List<(Vector2 at, bool mountain)> { (Vector2.zero, true) };
                for (int e = 0; e < 6; e++) tiles.Add((Dir(e) * 2f * Apothem, e <= 2));
                tiles.Add((Dir(0) * 4f * Apothem, true));
                tiles.Add(((Dir(0) + Dir(1)) * 2f * Apothem, true));
                tiles.Add((Dir(1) * 4f * Apothem, true));
                bool MountainAt(Vector2 p) => tiles.Any(t => t.mountain && (t.at - p).sqrMagnitude < 0.01f);

                foreach (var form in forms)
                for (int seed = 1; seed <= seeds; seed++)
                {
                    var meshes = new List<(Mesh mesh, Vector2 at)>();
                    var rng = new System.Random(seed * 7919 + (int)form);
                    foreach (var (at, mountain) in tiles)
                    {
                        if (!mountain) { meshes.Add((HexTile(new Color(0.42f, 0.52f, 0.26f)), at)); continue; }
                        bool volcano = at == Vector2.zero;
                        var site = new MapFeatureMeshes.MassifSite
                        {
                            Apothem = Apothem, BaseY = 0f, Joined = new bool[6], Rock = Color.white, EdgeRock = new Color[6],
                            Snow = snow, EdgeSnow = new float[6], EdgeFoot = new Color[6], EdgeReach = new float[6],
                            Period = Core.GeologicalAge.Neogene,
                            GroundAt = _ => 0f, Saddle = volcano, Height = 1f,
                        };
                        var origin = at;
                        site.Relief = p => Relief(origin + p);
                        site.Detail = p => Detail(origin + p);
                        for (int e = 0; e < 6; e++)
                        {
                            site.Joined[e] = MountainAt(at + Dir(e) * 2f * Apothem);
                            site.EdgeRock[e] = Color.white; site.EdgeSnow[e] = snow;
                            site.EdgeFoot[e] = new Color(0.38f, 0.40f, 0.27f); site.EdgeReach[e] = 0.13f;
                        }
                        meshes.Add((HexTile(new Color(0.42f, 0.52f, 0.26f)), at));
                        meshes.Add((MapFeatureMeshes.CreateMassif(rng, 1f, site), at));
                        if (volcano)
                            meshes.Add((MapFeatureMeshes.CreateVolcano(rng, 1f, 1.3f + 0.35f * (float)rng.NextDouble(), _ => 0f, form), at));
                    }
                    var a = Render(meshes, new Vector3(0f, 0.89f, -0.45f));
                    var b = Render(meshes, new Vector3(0.3f, 0.3f, -1f));
                    var sheet = new Texture2D(Size * 2, Size, TextureFormat.RGBA32, false);
                    sheet.SetPixels(0, 0, Size, Size, a.GetPixels());
                    sheet.SetPixels(Size, 0, Size, Size, b.GetPixels());
                    sheet.Apply();
                    File.WriteAllBytes($"{Out}/{form}_{seed}.png", sheet.EncodeToPNG());
                    log.Add($"{form} {seed}: ok");
                    Object.DestroyImmediate(sheet); Object.DestroyImmediate(a); Object.DestroyImmediate(b);
                    foreach (var (m, _) in meshes) Object.DestroyImmediate(m);
                }
            }
            catch (System.Exception e) { log.Add(e.ToString()); }
            File.WriteAllLines($"{Out}/log.txt", log);
        }

        private static Mesh HexTile(Color colour)
        {
            var verts = new List<Vector3> { Vector3.zero };
            for (int k = 0; k < 6; k++) { float a = 60f * k * Mathf.Deg2Rad; verts.Add(new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a))); }
            var tris = new List<int>();
            for (int k = 0; k < 6; k++) { tris.Add(0); tris.Add(1 + k); tris.Add(1 + (k + 1) % 6); }
            var mesh = new Mesh { name = "VolcanoShotTile" };
            mesh.SetVertices(verts); mesh.SetColors(Enumerable.Repeat(colour, verts.Count).ToList()); mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            return mesh;
        }

        private static Camera Camera()
        {
            if (camera != null) return camera;
            var go = new GameObject("VolcanoShotCamera") { hideFlags = HideFlags.HideAndDontSave };
            camera = go.AddComponent<Camera>();
            camera.enabled = false;
            camera.cullingMask = 1 << Layer;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.62f, 0.72f, 0.82f, 1f);
            camera.fieldOfView = 30f;
            return camera;
        }

        private static Texture2D Render(List<(Mesh mesh, Vector2 at)> meshes, Vector3 view)
        {
            var material = Resources.Load<Material>("Materials/MapFeatures");
            var holder = new GameObject("VolcanoShot") { hideFlags = HideFlags.HideAndDontSave };
            holder.transform.position = Origin;
            var points = new List<Vector3>();
            foreach (var (mesh, at) in meshes)
            {
                var go = new GameObject(mesh.name) { hideFlags = HideFlags.HideAndDontSave, layer = Layer };
                go.transform.SetParent(holder.transform, false);
                go.transform.localPosition = new Vector3(at.x, 0f, at.y);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial = material;
                if (at.magnitude < 2.1f) foreach (var v in mesh.vertices) points.Add(v + new Vector3(at.x, 0f, at.y));
            }
            var cam = Camera();
            var rot = Quaternion.LookRotation(-view.normalized);
            Vector3 right = rot * Vector3.right, up = rot * Vector3.up, fwd = rot * Vector3.forward;
            var centre = Vector3.zero;
            foreach (var p in points) centre += p;
            centre /= Mathf.Max(1, points.Count);
            centre.y *= 0.5f;
            float tan = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad), distance = 0.001f;
            foreach (var p in points)
            {
                var v = p - centre;
                distance = Mathf.Max(distance, Mathf.Max(Mathf.Abs(Vector3.Dot(v, right)), Mathf.Abs(Vector3.Dot(v, up))) / tan - Vector3.Dot(v, fwd));
            }
            distance *= 1.04f;
            cam.transform.SetPositionAndRotation(Origin + centre - fwd * distance, rot);
            cam.nearClipPlane = distance * 0.05f;
            cam.farClipPlane = distance * 10f;
            var rt = RenderTexture.GetTemporary(Size, Size, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default, 4);
            cam.targetTexture = rt;
            cam.Render();
            cam.targetTexture = null;
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            var tex = new Texture2D(Size, Size, TextureFormat.RGBA32, false);
            tex.ReadPixels(new Rect(0, 0, Size, Size), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            Object.DestroyImmediate(holder);
            return tex;
        }
    }
}
