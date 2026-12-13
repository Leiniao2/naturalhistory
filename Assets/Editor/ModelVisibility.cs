using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Measures how much of every species model actually shows, for SpeciesColonies.VisibleBoost: a
    // model sized by its span can still be a speck if it is mostly thin arms, fronds or legs (a
    // brittle star, a sea lily). For each model it fills the triangles' silhouette from above, the
    // side and the front on a grid, and keeps the largest: the side of a square that big over the
    // model's longest dimension (about 0.6 for a compact body, much less for a spidery one). It
    // also measures the body without the thin parts sticking out of it, for SpeciesColonies.MeshSpan
    // (Body): along each axis the middle BodyKeep of the surface area, widened back by 1/BodyKeep
    // (exact for a sphere or a box), so a long antenna, flagellum, tail tip, tentacle or thin legs,
    // with little surface for their length, fall outside it.
    // Writes Resources/Data/model_visibility.json and Temp/nh_visibility.txt, a list of the species
    // drawn too thin before and how much they are enlarged now (smallest first).
    // Natural History > Measure Model Visibility, or a file Temp/nh_visibility.request (any content).
    [InitializeOnLoad]
    public static class ModelVisibility
    {
        private const string Request = "Temp/nh_visibility.request";
        private const string Report  = "Temp/nh_visibility.txt";
        private const string DataPath = "Assets/Resources/Data/model_visibility.json";
        private const int Grid = 96;

        static ModelVisibility() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request)) return;
            File.Delete(Request);
            try { Measure(); }
            catch (System.Exception e) { File.WriteAllText(Report, e.ToString()); }
        }

        [System.Serializable] private class Entry { public string model; public float share; public float body; }
        private const float BodyKeep = 0.8f;
        [System.Serializable] private class FileData { public List<Entry> entries = new(); }

        [MenuItem("Natural History/Measure Model Visibility")]
        public static void Measure()
        {
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();
            var shares = new Dictionary<string, float>();
            var file = new FileData();
            foreach (var model in GameDataLoader.Species.Select(d => d.model).Where(m => !string.IsNullOrEmpty(m)).Distinct().OrderBy(m => m))
            {
                var go = Resources.Load<GameObject>(model);
                var mesh = go != null ? go.GetComponentInChildren<MeshFilter>()?.sharedMesh : null;
                if (mesh == null) continue;
                float share = Share(mesh);
                shares[model] = share;
                file.entries.Add(new Entry { model = model, share = Mathf.Round(share * 1000f) / 1000f, body = Mathf.Round(Body(mesh) * 1000f) / 1000f });
            }
            File.WriteAllText(DataPath, JsonUtility.ToJson(file, true));
            AssetDatabase.ImportAsset(DataPath);
            SpeciesColonies.ForgetVisibility();

            // the species drawn thinner than the minimum, each in the first period it lives in
            var rows = new List<(float visible, string line)>();
            foreach (var def in GameDataLoader.Species)
            {
                if (string.IsNullOrEmpty(def.model) || !shares.ContainsKey(def.model)) continue;
                var go = Resources.Load<GameObject>(def.model);
                var mesh = go.GetComponentInChildren<MeshFilter>().sharedMesh;
                if (!System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style)) style = ColonyStyle.Drift;
                if (!System.Enum.TryParse(def.firstAge, true, out GeologicalAge age)) age = GeologicalAge.Ediacaran;
                int count = 3;
                float span = SpeciesColonies.MemberSpan(def, mesh, style, age, ref count, out float boost);
                var size = mesh.bounds.size;
                float meshSpan = SpeciesColonies.MeshSpan(def, mesh);
                float longest = Mathf.Max(size.x, size.y, size.z);
                float visible = span * shares[def.model] * longest / Mathf.Max(meshSpan, 1e-6f);
                rows.Add((visible / boost, $"{def.id,-36} {style,-6} share {shares[def.model]:0.00}  span {span / boost:0.00} -> {span:0.00}  silhouette {visible / boost:0.00} -> {visible:0.00} cells" + (boost > 1f ? $"  (x{boost:0.0})" : "")));
            }
            var sb = new StringBuilder();
            sb.AppendLine($"Model Visibility: {shares.Count} models measured; {rows.Count(r => r.line.Contains("(x"))} species enlarged. Thinnest silhouettes before (span and silhouette before -> after):");
            foreach (var r in rows.OrderBy(r => r.visible)) sb.AppendLine(r.line);
            File.WriteAllText(Report, sb.ToString());
            Debug.Log($"[ModelVisibility] Measured {shares.Count} models → {DataPath}; report in {Report}");
        }

        // The longest side of the body without thin parts sticking out (see above), over the longest
        // dimension
        public static float Body(Mesh mesh)
        {
            var verts = mesh.vertices;
            var tris = mesh.triangles;
            var size = mesh.bounds.size;
            float longest = Mathf.Max(size.x, size.y, size.z);
            if (longest <= 0f || tris.Length == 0) return 1f;
            var items = new List<(Vector3 c, float a)>(tris.Length / 3);
            float total = 0f;
            for (int t = 0; t < tris.Length; t += 3)
            {
                Vector3 a = verts[tris[t]], b = verts[tris[t + 1]], c = verts[tris[t + 2]];
                float area = Vector3.Cross(b - a, c - a).magnitude * 0.5f;
                if (area <= 0f) continue;
                items.Add(((a + b + c) / 3f, area));
                total += area;
            }
            if (total <= 0f) return 1f;
            float cut = (1f - BodyKeep) * 0.5f * total, best = 0f;
            for (int axis = 0; axis < 3; axis++)
            {
                items.Sort((p, q) => p.c[axis].CompareTo(q.c[axis]));
                float run = 0f, lo = items[0].c[axis], hi = items[^1].c[axis];
                bool loSet = false;
                foreach (var (c, a) in items)
                {
                    run += a;
                    if (!loSet && run >= cut) { lo = c[axis]; loSet = true; }
                    if (run >= total - cut) { hi = c[axis]; break; }
                }
                best = Mathf.Max(best, Mathf.Min((hi - lo) / BodyKeep, size[axis]));
            }
            return Mathf.Clamp01(best / longest);
        }

        // The largest of the three silhouettes, as the side of a square of that area, over the
        // longest dimension
        public static float Share(Mesh mesh)
        {
            var verts = mesh.vertices;
            var tris = mesh.triangles;
            var b = mesh.bounds;
            float longest = Mathf.Max(b.size.x, b.size.y, b.size.z);
            if (longest <= 0f || tris.Length == 0) return 0f;
            float top   = Silhouette(verts, tris, b, longest, v => new Vector2(v.x, v.z));
            float side  = Silhouette(verts, tris, b, longest, v => new Vector2(v.x, v.y));
            float front = Silhouette(verts, tris, b, longest, v => new Vector2(v.z, v.y));
            return Mathf.Sqrt(Mathf.Max(top, side, front)) / longest;
        }

        // Area (mesh units²) covered by the triangles seen along one axis, on a Grid × Grid raster
        // over a square as wide as the longest dimension
        private static float Silhouette(Vector3[] verts, int[] tris, Bounds b, float longest, System.Func<Vector3, Vector2> project)
        {
            var centre = project(b.center);
            var origin = centre - Vector2.one * (longest * 0.5f);
            float cell = longest / Grid;
            var filled = new bool[Grid * Grid];
            for (int t = 0; t < tris.Length; t += 3)
            {
                var a = (project(verts[tris[t]]) - origin) / cell;
                var c = (project(verts[tris[t + 1]]) - origin) / cell;
                var d = (project(verts[tris[t + 2]]) - origin) / cell;
                int x0 = Mathf.Clamp(Mathf.FloorToInt(Mathf.Min(a.x, c.x, d.x)), 0, Grid - 1);
                int x1 = Mathf.Clamp(Mathf.CeilToInt(Mathf.Max(a.x, c.x, d.x)), 0, Grid - 1);
                int y0 = Mathf.Clamp(Mathf.FloorToInt(Mathf.Min(a.y, c.y, d.y)), 0, Grid - 1);
                int y1 = Mathf.Clamp(Mathf.CeilToInt(Mathf.Max(a.y, c.y, d.y)), 0, Grid - 1);
                float area = (c.x - a.x) * (d.y - a.y) - (d.x - a.x) * (c.y - a.y);
                if (Mathf.Abs(area) < 1e-9f)
                {
                    // edge-on: mark the cells it passes through, so thin sheets seen edge-on still count
                    filled[Mathf.Clamp((int)a.y, 0, Grid - 1) * Grid + Mathf.Clamp((int)a.x, 0, Grid - 1)] = true;
                    continue;
                }
                for (int y = y0; y <= y1; y++)
                for (int x = x0; x <= x1; x++)
                {
                    if (filled[y * Grid + x]) continue;
                    var p = new Vector2(x + 0.5f, y + 0.5f);
                    float w0 = ((c.x - p.x) * (d.y - p.y) - (d.x - p.x) * (c.y - p.y)) / area;
                    float w1 = ((d.x - p.x) * (a.y - p.y) - (a.x - p.x) * (d.y - p.y)) / area;
                    float w2 = 1f - w0 - w1;
                    if (w0 >= 0f && w1 >= 0f && w2 >= 0f) filled[y * Grid + x] = true;
                }
            }
            return filled.Count(f => f) * cell * cell;
        }
    }
}
