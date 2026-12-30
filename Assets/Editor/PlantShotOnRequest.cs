using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the plant size rescale: a file Temp/nh_plantshot.request lists plant ids
    // (plants.json), one per line, and the editor (playing or not) builds each one's real in-game
    // ground/under tile mesh (as PlantPlanner would, at its own era's AgeBoost) and renders it from
    // the map camera's angle, to Temp/nh_plantshot/<id>.png, with sizes and triangle counts in
    // Temp/nh_plantshot/log.txt. Canopy and climber species aren't supported (no host tree here).
    [InitializeOnLoad]
    public static class PlantShotOnRequest
    {
        private const string Request = "Temp/nh_plantshot.request", Out = "Temp/nh_plantshot";
        private const int Size = 900;
        private static readonly Vector3 Origin = new(0f, -3100f, 0f);
        private const int Layer = 31; // the portrait layer: no other camera draws it (SpeciesPortraits.Layer)
        private static Camera camera;

        private static Camera Camera()
        {
            if (camera != null) return camera;
            var go = new GameObject("PlantShotCamera") { hideFlags = HideFlags.HideAndDontSave };
            camera = go.AddComponent<Camera>();
            camera.enabled = false;
            camera.cullingMask = 1 << Layer;
            camera.clearFlags = CameraClearFlags.SolidColor;
            camera.backgroundColor = new Color(0.62f, 0.72f, 0.82f, 1f);
            camera.fieldOfView = 30f;
            return camera;
        }

        static PlantShotOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var ids = File.ReadAllLines(Request).Select(l => l.Trim()).Where(l => l.Length > 0 && !l.StartsWith("#")).ToList();
            File.Delete(Request);
            Directory.CreateDirectory(Out);
            var log = new List<string>();
            foreach (var id in ids)
            {
                try
                {
                    var plant = PlantCatalog.All.FirstOrDefault(p => p.id == id);
                    if (plant == null) { log.Add($"{id}: not found"); continue; }
                    MapFeatureMeshes.SetAgeBoost(plant.First);
                    var rng = new System.Random(id.GetHashCode());
                    Mesh mesh;
                    Color groundColour;
                    if (plant.layer == "under")
                    {
                        groundColour = new Color(0.2f, 0.45f, 0.5f);
                        mesh = MapFeatureMeshes.CreateUnderDetail(rng, 1f, UnderKind.Seabed, plant, null);
                    }
                    else if (plant.layer == "ground")
                    {
                        var kind = plant.terrains != null && plant.terrains.Contains("Desert") ? TerrainKind.Desert : TerrainKind.Plain;
                        groundColour = kind == TerrainKind.Desert ? new Color(0.76f, 0.68f, 0.5f) : new Color(0.42f, 0.52f, 0.26f);
                        mesh = MapFeatureMeshes.CreatePlantGround(rng, 1f, plant, null, kind);
                    }
                    else { log.Add($"{id}: layer '{plant.layer}' not supported here"); continue; }
                    var tile = HexTile(groundColour);
                    var shot = Render(new List<Mesh> { tile, mesh }, new Vector3(0f, 0.89f, -0.45f));
                    File.WriteAllBytes($"{Out}/{id}.png", shot.EncodeToPNG());
                    log.Add($"{id}: size={plant.size:0.00} age={plant.firstAge} {mesh.triangles.Length / 3} tris");
                    Object.DestroyImmediate(shot);
                    Object.DestroyImmediate(mesh);
                    Object.DestroyImmediate(tile);
                }
                catch (System.Exception e) { log.Add($"{id}: {e}"); }
            }
            File.WriteAllLines($"{Out}/log.txt", log);
        }

        // A flat hex of ground, matching the tile shape CreatePlantGround/CreateUnderDetail fill
        private static Mesh HexTile(Color colour)
        {
            const int N = 24;
            var verts = new List<Vector3>();
            var cols = new List<Color>();
            var tris = new List<int>();
            float R = 0.985f;
            for (int k = 0; k < 6; k++)
            {
                float a0 = 60f * k * Mathf.Deg2Rad, a1 = 60f * (k + 1) * Mathf.Deg2Rad;
                var c0 = new Vector2(Mathf.Sin(a0), Mathf.Cos(a0)) * R;
                var c1 = new Vector2(Mathf.Sin(a1), Mathf.Cos(a1)) * R;
                for (int i = 0; i < N; i++)
                for (int j = 0; j < N - i; j++)
                {
                    Vector2 P(int x, int y) => (c0 * x + c1 * y) / N;
                    void T(Vector2 p, Vector2 q, Vector2 r)
                    {
                        int n = verts.Count;
                        verts.Add(new Vector3(p.x, 0f, p.y));
                        verts.Add(new Vector3(q.x, 0f, q.y));
                        verts.Add(new Vector3(r.x, 0f, r.y));
                        for (int m = 0; m < 3; m++) cols.Add(colour * (0.95f + 0.1f * Mathf.PerlinNoise(p.x * 9f, p.y * 9f)));
                        tris.Add(n); tris.Add(n + 2); tris.Add(n + 1);
                    }
                    T(P(i, j), P(i + 1, j), P(i, j + 1));
                    if (j < N - i - 1) T(P(i + 1, j), P(i + 1, j + 1), P(i, j + 1));
                }
            }
            var mesh = new Mesh { name = "PlantShotTile", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.SetVertices(verts);
            mesh.SetColors(cols);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            var nr = mesh.normals;
            if (nr.Length > 0 && nr[0].y < 0f)
            {
                for (int i = 0; i < tris.Count; i += 3) (tris[i + 1], tris[i + 2]) = (tris[i + 2], tris[i + 1]);
                mesh.SetTriangles(tris, 0);
                mesh.RecalculateNormals();
            }
            return mesh;
        }

        private static Texture2D Render(List<Mesh> meshes, Vector3 view)
        {
            var material = Resources.Load<Material>("Materials/MapFeatures");
            var holder = new GameObject("PlantShot") { hideFlags = HideFlags.HideAndDontSave };
            holder.transform.position = Origin;
            var points = new List<Vector3>();
            var framePoints = new List<Vector3>(); // the tile only: a fixed frame, so sizes compare across shots
            foreach (var mesh in meshes)
            {
                var go = new GameObject(mesh.name) { hideFlags = HideFlags.HideAndDontSave, layer = Layer };
                go.transform.SetParent(holder.transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                go.AddComponent<MeshRenderer>().sharedMaterial = material;
                points.AddRange(mesh.vertices);
                if (mesh.name == "PlantShotTile") framePoints.AddRange(mesh.vertices);
            }
            var cam = Camera();
            var rot = Quaternion.LookRotation(-view.normalized);
            Vector3 right = rot * Vector3.right, up = rot * Vector3.up, fwd = rot * Vector3.forward;
            float x0 = float.MaxValue, x1 = float.MinValue, y0 = float.MaxValue, y1 = float.MinValue, z0 = float.MaxValue, z1 = float.MinValue;
            foreach (var p in framePoints)
            {
                float x = Vector3.Dot(p, right), y = Vector3.Dot(p, up), z = Vector3.Dot(p, fwd);
                x0 = Mathf.Min(x0, x); x1 = Mathf.Max(x1, x); y0 = Mathf.Min(y0, y); y1 = Mathf.Max(y1, y); z0 = Mathf.Min(z0, z); z1 = Mathf.Max(z1, z);
            }
            var centre = right * (x0 + x1) * 0.5f + up * (y0 + y1) * 0.5f + fwd * (z0 + z1) * 0.5f;
            float tan = Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad), distance = 0.001f;
            // framed on the tile alone (fixed across every shot, so sizes compare); a tall or wide
            // plant may run outside the frame or past the near plane instead of always filling it
            var frameOnly = framePoints.Count > 0 ? framePoints : points;
            foreach (var p in frameOnly)
            {
                var v = p - centre;
                distance = Mathf.Max(distance, Mathf.Max(Mathf.Abs(Vector3.Dot(v, right)), Mathf.Abs(Vector3.Dot(v, up))) / tan - Vector3.Dot(v, fwd));
            }
            distance *= 1.8f; // extra room: plants reach well above and past a bare tile's own bounds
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

