using System.IO;
using System.Linq;
using System.Text;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid: while playing, a file Temp/nh_cellinfo.request makes the editor find the tile
    // at the centre of the game view and write what it is made of to Temp/nh_cellinfo.txt: its
    // terrain and neighbours (HexGrid.DescribeMassif), and for every mesh on it, the near-white
    // vertices (where they are and their band channel: palette 3 + ground cover, bare share).
    [InitializeOnLoad]
    public static class CellInfoOnRequest
    {
        private const string Request = "Temp/nh_cellinfo.request", Out = "Temp/nh_cellinfo.txt";

        static CellInfoOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!EditorApplication.isPlaying || !File.Exists(Request)) return;
            File.Delete(Request);
            var sb = new StringBuilder();
            var grid = HexGrid.Instance != null ? HexGrid.Instance : Object.FindFirstObjectByType<HexGrid>();
            var cam = Camera.main;
            if (cam == null) cam = Camera.allCameras.Where(c => c.enabled && c.targetTexture == null).OrderByDescending(c => c.depth).FirstOrDefault();
            if (grid == null || cam == null) { File.WriteAllText(Out, $"grid {grid != null} camera {cam != null}"); return; }
            sb.AppendLine($"camera {cam.name} at {cam.transform.position}");

            HexCell cell = null;
            var ray = cam.ViewportPointToRay(new Vector3(0.5f, 0.5f, 0f));
            foreach (var hit in Physics.RaycastAll(ray, 500f).OrderBy(h => h.distance))
                if ((cell = hit.collider.GetComponentInParent<HexCell>()) != null) break;
            if (cell == null) { File.WriteAllText(Out, "no cell at the view centre"); return; }

            sb.Append(grid.DescribeMassif(cell));
            foreach (var mf in cell.GetComponentsInChildren<MeshFilter>(true))
            {
                var mesh = mf.sharedMesh;
                if (mesh == null || !mesh.isReadable) continue;
                var cols = mesh.colors;
                var verts = mesh.vertices;
                var band = new System.Collections.Generic.List<Vector2>();
                mesh.GetUVs(2, band);
                int white = 0; Vector3 sum = Vector3.zero; float minY = float.MaxValue, maxY = float.MinValue;
                var bands = new System.Collections.Generic.Dictionary<string, int>();
                for (int i = 0; i < cols.Length; i++)
                {
                    var c = cols[i];
                    if (Mathf.Min(c.r, Mathf.Min(c.g, c.b)) < 0.75f) continue;
                    white++; sum += verts[i];
                    minY = Mathf.Min(minY, verts[i].y); maxY = Mathf.Max(maxY, verts[i].y);
                    string key = i < band.Count ? $"{band[i].y:F1}/bare{band[i].x:F1}" : "noband";
                    bands[key] = bands.TryGetValue(key, out int k) ? k + 1 : 1;
                }
                float meshMaxY = verts.Length > 0 ? verts.Max(v => v.y) : 0f;
                sb.AppendLine($"mesh {mesh.name} ({mf.gameObject.name}) verts {verts.Length} top {meshMaxY:F3} white {white}" +
                              (white > 0 ? $" centre {sum / white} y {minY:F3}..{maxY:F3} bands {string.Join(", ", bands.OrderByDescending(p => p.Value).Take(6).Select(p => $"{p.Key}x{p.Value}"))}" : ""));
            }
            foreach (var go in Object.FindObjectsByType<Transform>(FindObjectsSortMode.None))
                if (go.name == "Waterfall" && Vector3.Distance(go.position, cell.transform.position) < 1.6f)
                    sb.AppendLine($"waterfall at {go.position} (cell {cell.transform.position}) active {go.gameObject.activeInHierarchy}");
            File.WriteAllText(Out, sb.ToString());
        }
    }
}
