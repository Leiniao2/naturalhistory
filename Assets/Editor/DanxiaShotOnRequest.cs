using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the Danxia tiles (MapFeatureMeshes.CreateDanxia): a file Temp/nh_danxia.request
    // makes the editor (playing or not) build Danxia hills on a gently rolling desert hex and render
    // each from the map camera's angle and from low down, side by side, to
    // Temp/nh_danxia/<form>_<seed>.png, with the vertex counts in Temp/nh_danxia/tris.txt. The request
    // may hold "seeds=N" (default 3), "zoom=Z" (closer), "old" (the default call, no form: the form
    // before there were several), DanxiaForm names (default: all; dry ones on desert, the rest wet)
    // and "dry" (every form on desert).
    [InitializeOnLoad]
    public static class DanxiaShotOnRequest
    {
        private const string Request = "Temp/nh_danxia.request", Out = "Temp/nh_danxia";
        private const int Size = 800;
        private static readonly Vector3 Origin = new(0f, -3600f, 0f);
        private const int Layer = 31; // the portrait layer: no other camera draws it (SpeciesPortraits.Layer)
        private static Camera camera;
        private static float zoom = 1f;

        private static Camera Camera()
        {
            if (camera != null) return camera;
            var go = new GameObject("DanxiaShotCamera") { hideFlags = HideFlags.HideAndDontSave };
            camera = go.AddComponent<Camera>();
            camera.enabled = false;
            camera.cullingMask = 1 << Layer;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.62f, 0.72f, 0.82f, 1f);
            camera.fieldOfView = 30f;
            return camera;
        }

        static DanxiaShotOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var args = File.ReadAllText(Request).Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries).ToList();
            File.Delete(Request);
            Directory.CreateDirectory(Out);
            var log = new List<string>();
            try
            {
                int seeds = 3;
                zoom = 1f;
                foreach (var s in args)
                {
                    if (s.StartsWith("seeds=")) seeds = int.Parse(s.Substring(6));
                    if (s.StartsWith("zoom=")) zoom = float.Parse(s.Substring(5), System.Globalization.CultureInfo.InvariantCulture);
                }
                var forms = System.Enum.GetNames(typeof(MapFeatureMeshes.DanxiaForm)).Where(f => args.Contains(f)).ToList();
                if (args.Contains("old")) forms.Add("old");
                if (forms.Count == 0) forms = System.Enum.GetNames(typeof(MapFeatureMeshes.DanxiaForm)).ToList();
                foreach (var name in forms)
                for (int seed = 1; seed <= seeds; seed++)
                {
                    var rng = new System.Random(seed * 7919 + 13);
                    float Ground(Vector2 p) => 0.035f * (Mathf.PerlinNoise(p.x * 2.2f + seed, p.y * 2.2f + 3f) - 0.5f);
                    bool dry = name is "old" or "RainbowRidges" || args.Contains("dry");
                    var groundColour = dry ? new Color(0.78f, 0.66f, 0.48f) : new Color(0.40f, 0.52f, 0.26f);
                    var mesh = name == "old" ? MapFeatureMeshes.CreateDanxia(rng, 1f, Ground)
                             : MapFeatureMeshes.CreateDanxia(rng, 1f, Ground, dry ? 0.1f : 0.8f, dry ? TerrainKind.Desert : TerrainKind.Hill,
                                                             System.Enum.Parse<MapFeatureMeshes.DanxiaForm>(name));
                    var tile = HexTile(Ground, groundColour);
                    var a = Render(new List<Mesh> { tile, mesh }, new Vector3(0f, 0.89f, -0.45f)); // the map camera: due north, 63° down
                    var b = Render(new List<Mesh> { tile, mesh }, new Vector3(0.3f, 0.25f, -1f));     // low, from the south-east
                    var sheet = new Texture2D(Size * 2, Size, TextureFormat.RGBA32, false);
                    sheet.SetPixels(0, 0, Size, Size, a.GetPixels());
                    sheet.SetPixels(Size, 0, Size, Size, b.GetPixels());
                    sheet.Apply();
                    File.WriteAllBytes($"{Out}/{name}_{seed}.png", sheet.EncodeToPNG());
                    log.Add($"{name} {seed}: {mesh.triangles.Length / 3} tris, {mesh.vertexCount} verts");
                    Object.DestroyImmediate(sheet); Object.DestroyImmediate(a); Object.DestroyImmediate(b);
                    Object.DestroyImmediate(mesh); Object.DestroyImmediate(tile);
                }
            }
            catch (System.Exception e) { log.Add(e.ToString()); }
            File.WriteAllLines($"{Out}/tris.txt", log);
        }

        // a hex of ground following the same relief as the hills are built on
        private static Mesh HexTile(System.Func<Vector2, float> ground, Color colour)
        {
            const int N = 24;
            var verts = new List<Vector3>(); var cols = new List<Color>(); var tris = new List<int>();
            float R = 0.985f;
            for (int k = 0; k < 6; k++)
            {
                float a0 = (60f * k) * Mathf.Deg2Rad, a1 = (60f * (k + 1)) * Mathf.Deg2Rad;
                var c0 = new Vector2(Mathf.Sin(a0), Mathf.Cos(a0)) * R; var c1 = new Vector2(Mathf.Sin(a1), Mathf.Cos(a1)) * R;
                for (int i = 0; i < N; i++)
                for (int j = 0; j < N - i; j++)
                {
                    Vector2 P(int x, int y) => (c0 * x + c1 * y) / N;
                    void T(Vector2 p, Vector2 q, Vector2 r)
                    {
                        int n = verts.Count;
                        verts.Add(new Vector3(p.x, ground(p), p.y)); verts.Add(new Vector3(q.x, ground(q), q.y)); verts.Add(new Vector3(r.x, ground(r), r.y));
                        for (int m = 0; m < 3; m++) cols.Add(colour * (0.95f + 0.1f * Mathf.PerlinNoise(p.x * 9f, p.y * 9f)));
                        tris.Add(n); tris.Add(n + 2); tris.Add(n + 1);
                    }
                    T(P(i, j), P(i + 1, j), P(i, j + 1));
                    if (j < N - i - 1) T(P(i + 1, j), P(i + 1, j + 1), P(i, j + 1));
                }
            }
            var mesh = new Mesh { name = "DanxiaShotTile", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.SetVertices(verts); mesh.SetColors(cols); mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            var nr = mesh.normals;
            if (nr.Length > 0 && nr[0].y < 0f) { for (int i = 0; i < tris.Count; i += 3) (tris[i + 1], tris[i + 2]) = (tris[i + 2], tris[i + 1]); mesh.SetTriangles(tris, 0); mesh.RecalculateNormals(); }
            return mesh;
        }

        private static Texture2D Render(List<Mesh> meshes, Vector3 view)
        {
            var material = Resources.Load<Material>("Materials/MapFeatures");
            var holder = new GameObject("DanxiaShot") { hideFlags = HideFlags.HideAndDontSave };
            holder.transform.position = Origin;
            var points = new List<Vector3>();
            foreach (var mesh in meshes)
            {
                var go = new GameObject(mesh.name) { hideFlags = HideFlags.HideAndDontSave, layer = Layer };
                go.transform.SetParent(holder.transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial = material;
                points.AddRange(mesh.vertices);
            }
            var cam = Camera();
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
            distance *= 1.04f / zoom;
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
