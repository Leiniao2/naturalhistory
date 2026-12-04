using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.World;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace NaturalHistory.EditorTools
{
    // Look-dev screenshots: the same map (fixed seed), the same periods and the same camera spots
    // every run, so a change to terrain, mountains, plants or lighting can be judged before/after.
    //
    // For each period it picks the most typical mountain range, forest, open ground, coast and desert
    // tile (the one with the most like neighbours), shoots each from the game camera's angle at a
    // close and a middle distance, plus one overview. Writes <out>/<Period>_<shot>.png and a contact
    // sheet <out>/sheet.png. With -lookdevBefore <dir> it also writes <out>/compare/<name>.png,
    // the earlier shot on the left and this one on the right.
    //
    // Batch:  Unity -batchmode -projectPath . -executeMethod NaturalHistory.EditorTools.LookDevShots.Run
    //               -lookdevOut Build/lookdev/<name> [-lookdevBefore Build/lookdev/<earlier>] [-lookdevSeed 20261203]
    //               -logFile Build/lookdev/<name>.log
    // (no -quit: the method exits Unity itself; not -nographics, it needs the GPU)
    // Editor: menu Natural History/Look-dev Shots (writes Build/lookdev/editor).
    public static class LookDevShots
    {
        private const string Scene = "Assets/Scenes/Game.unity";
        private const int DefaultSeed = 20261203;
        private const int Cols = 50, Rows = 30; // the Medium map
        private const int ShotW = 1280, ShotH = 720;

        private static readonly GeologicalAge[] Ages =
            { GeologicalAge.Cambrian, GeologicalAge.Carboniferous, GeologicalAge.Cretaceous, GeologicalAge.Quaternary };

        // Camera heights above the target tile (map units; the game allows 4–70)
        private const float Near = 6f, Mid = 14f, Overview = 34f;
        private const float EdgeX = 14f, EdgeZ = 9f; // keep picked tiles this far inside the map (see Pick)

        private delegate bool Kind(HexCell c);

        private static readonly (string name, Kind kind)[] Subjects =
        {
            ("mountains", c => c.IsMountain && c.Feature != TerrainFeature.Volcano),
            ("forest",    c => !c.IsWater && !c.IsMountain && (c.IsForest || c.Feature == TerrainFeature.Jungle)),
            ("open",      c => !c.IsWater && !c.IsMountain && c.Feature == TerrainFeature.None && c.Terrain.kind != TerrainKind.Desert
                               && c.Terrain.kind != TerrainKind.IceSheet),
            ("coast",     c => !c.IsWater && !c.IsMountain), // scored by the sea round it, see Score
            ("desert",    c => !c.IsMountain && c.Terrain.kind == TerrainKind.Desert),
        };

        [MenuItem("Natural History/Look-dev Shots")]
        private static void RunFromMenu()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Shoot("Build/lookdev/editor", null, DefaultSeed);
            EditorUtility.RevealInFinder("Build/lookdev/editor/sheet.png");
        }

        public static void Run()
        {
            int code = 0;
            try
            {
                string outDir = Arg("-lookdevOut") ?? "Build/lookdev/latest";
                string before = Arg("-lookdevBefore");
                int seed = int.TryParse(Arg("-lookdevSeed"), out var s) ? s : DefaultSeed;
                Shoot(outDir, before, seed);
            }
            catch (System.Exception e) { Debug.LogException(e); code = 1; }
            EditorApplication.Exit(code);
        }

        private static string Arg(string name)
        {
            var a = System.Environment.GetCommandLineArgs();
            int i = System.Array.IndexOf(a, name);
            return i >= 0 && i + 1 < a.Length ? a[i + 1] : null;
        }

        private static void Shoot(string outDir, string beforeDir, int seed)
        {
            Directory.CreateDirectory(outDir);
            foreach (var f in Directory.GetFiles(outDir, "*.png")) File.Delete(f);

            EditorSceneManager.OpenScene(Scene, OpenSceneMode.Single);
            var grid = Object.FindAnyObjectByType<HexGrid>();
            var cam = Camera.main;
            if (grid == null || cam == null) throw new System.Exception("Game scene has no HexGrid or Main Camera");
            DynamicGI.UpdateEnvironment(); // ambient light from the sky, as at run time
            // Debugging the look: -lookdevPost 0 turns post-processing off, -lookdevSsao 0 the ambient
            // occlusion (for this run only: nothing is saved)
            if (Arg("-lookdevPost") == "0" && cam.TryGetComponent<UniversalAdditionalCameraData>(out var camData)) camData.renderPostProcessing = false;
            if (Arg("-lookdevSsao") == "0")
            {
                var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>("Assets/Settings/URP/NH_Renderer.asset");
                if (renderer != null)
                    foreach (var f in renderer.rendererFeatures)
                        if (f is ScreenSpaceAmbientOcclusion) f.SetActive(false);
            }

            grid.Generate(Cols, Rows, seed);
            var cells = new List<HexCell>();
            for (int r = 0; r < grid.Height; r++)
                for (int q = 0; q < grid.Width; q++)
                    if (grid.GetCell(q, r) != null) cells.Add(grid.GetCell(q, r));

            // -lookdevFog 1: a made-up fog of war over the overviews (columns: the west third in sight,
            // the middle explored but out of sight, the east unexplored), to check FogOfWarFeature
            if (Arg("-lookdevFog") == "1") FakeFog(grid, cam);

            var rt = new RenderTexture(ShotW, ShotH, 24, RenderTextureFormat.ARGB32)
                { antiAliasing = Mathf.Max(1, QualitySettings.antiAliasing), name = "LookDev" };
            var shots = new List<string>();
            var log = new List<string> { $"seed {seed}, map {Cols}x{Rows}, quality {QualitySettings.names[QualitySettings.GetQualityLevel()]}" };
            try
            {
                foreach (var age in Ages)
                {
                    grid.SetAge(age);
                    var centre = cells.OrderBy(c => (c.transform.position - MapCentre(cells)).sqrMagnitude).First();
                    shots.Add(Capture(cam, rt, centre.SurfacePosition, Overview, outDir, $"{age}_overview"));
                    foreach (var (name, kind) in Subjects)
                    {
                        var best = Pick(grid, cells, name, kind);
                        if (best == null) { log.Add($"{age} {name}: none on this map"); continue; }
                        log.Add($"{age} {name}: cell {best.Coordinates} {best.Terrain.kind} {best.Feature}");
                        shots.Add(Capture(cam, rt, best.SurfacePosition, Mid, outDir, $"{age}_{name}_mid"));
                        shots.Add(Capture(cam, rt, best.SurfacePosition, Near, outDir, $"{age}_{name}_near"));
                    }
                }
            }
            finally { Object.DestroyImmediate(rt); }

            File.WriteAllLines(Path.Combine(outDir, "shots.txt"), log);
            Sheet(outDir, shots);
            if (!string.IsNullOrEmpty(beforeDir)) Compare(beforeDir, outDir, shots);
            Debug.Log($"[LookDev] {shots.Count} shots in {outDir}");
        }

        private static void FakeFog(HexGrid grid, Camera cam)
        {
            int w = grid.Width, h = grid.Height;
            var tex = new Texture2D(w, h, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp };
            var px = new Color32[w * h];
            for (int r = 0; r < h; r++)
                for (int q = 0; q < w; q++)
                    px[r * w + q] = new Color32(q < w / 3 ? (byte)255 : (byte)0, q < 2 * w / 3 ? (byte)255 : (byte)0, 0, 255);
            tex.SetPixels32(px);
            tex.Apply(false);
            Shader.SetGlobalTexture("_NHFogTex", tex);
            Shader.SetGlobalVector("_NHFogParams", new Vector4(1f, grid.CellSize, w, h));
            var origin = grid.transform.position;
            Shader.SetGlobalVector("_NHFogOrigin", new Vector4(origin.x, origin.z, 0f, 0f));
            if (!cam.TryGetComponent<FogOfWarEffect>(out var effect)) effect = cam.gameObject.AddComponent<FogOfWarEffect>();
            effect.enabled = true;
        }

        private static Vector3 MapCentre(List<HexCell> cells)
        {
            var sum = Vector3.zero;
            foreach (var c in cells) sum += c.transform.position;
            return sum / cells.Count;
        }

        // The tile of this kind with the most like neighbours (two rings), away from the map's edges
        private static HexCell Pick(HexGrid grid, List<HexCell> cells, string name, Kind kind)
        {
            HexCell best = null;
            float bestScore = 0f;
            var centre = MapCentre(cells);
            float minX = cells.Min(c => c.transform.position.x), maxX = cells.Max(c => c.transform.position.x);
            float minZ = cells.Min(c => c.transform.position.z), maxZ = cells.Max(c => c.transform.position.z);
            foreach (var c in cells)
            {
                if (c.Terrain == null || !kind(c)) continue;
                // The mid shot spans about ±13 units across and ±8 deep; the map doesn't wrap in Edit
                // mode, so a tile nearer the edge than that shows empty space beside the map
                var p = c.transform.position;
                if (p.x < minX + EdgeX || p.x > maxX - EdgeX || p.z < minZ + EdgeZ || p.z > maxZ - EdgeZ) continue;
                var ring1 = grid.GetNeighbors(c);
                if (ring1.Count < 6) continue;
                float score;
                if (name == "coast")
                {
                    // Land with sea on two to three sides: a real shoreline, not a lone island or a cove
                    int sea = ring1.Count(n => n.Terrain != null && n.Terrain.kind == TerrainKind.SaltWater);
                    if (sea < 2 || sea > 3) continue;
                    score = 1f + ring1.Count(n => n.Terrain != null && !n.IsWater && !n.IsMountain);
                }
                else
                {
                    score = 0f;
                    foreach (var n in ring1)
                    {
                        if (n.Terrain != null && kind(n)) score += 2f;
                        foreach (var m in grid.GetNeighbors(n))
                            if (m != c && m.Terrain != null && kind(m)) score += 0.25f;
                    }
                }
                // Prefer the middle rows (the camera looks north, so a tile near the top shows the map's edge)
                float rowMid = Mathf.Abs(p.z - centre.z);
                score -= rowMid * 0.01f;
                if (score > bestScore) { bestScore = score; best = c; }
            }
            return best;
        }

        // From the game camera's angle, `height` above the target, looking at it
        private static string Capture(Camera cam, RenderTexture rt, Vector3 target, float height, string outDir, string name)
        {
            var fwd = cam.transform.forward;
            cam.transform.position = target - fwd * (height / -fwd.y);
            var old = cam.targetTexture;
            cam.targetTexture = rt;
            cam.aspect = ShotW / (float)ShotH;
            cam.Render();
            cam.targetTexture = old;

            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            var tex = new Texture2D(ShotW, ShotH, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, ShotW, ShotH), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            string path = Path.Combine(outDir, name + ".png");
            File.WriteAllBytes(path, tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
            return name;
        }

        // All shots at quarter size: one row per period (overview, then each subject mid and near)
        private static void Sheet(string outDir, List<string> shots)
        {
            const int w = ShotW / 4, h = ShotH / 4;
            var rows = shots.GroupBy(s => s.Split('_')[0]).ToList();
            int cols = rows.Max(g => g.Count());
            var sheet = new Texture2D(w * cols, h * rows.Count, TextureFormat.RGB24, false);
            var fill = Enumerable.Repeat(new Color32(30, 30, 30, 255), sheet.width * sheet.height).ToArray();
            sheet.SetPixels32(fill);
            for (int r = 0; r < rows.Count; r++)
            {
                int c = 0;
                foreach (var name in rows[r])
                {
                    var small = Load(Path.Combine(outDir, name + ".png"), w, h);
                    if (small != null) sheet.SetPixels(c * w, (rows.Count - 1 - r) * h, w, h, small.GetPixels());
                    Object.DestroyImmediate(small);
                    c++;
                }
            }
            sheet.Apply();
            File.WriteAllBytes(Path.Combine(outDir, "sheet.png"), sheet.EncodeToPNG());
            Object.DestroyImmediate(sheet);
        }

        // Earlier shot on the left, this one on the right, each at half size
        private static void Compare(string beforeDir, string outDir, List<string> shots)
        {
            const int w = ShotW / 2, h = ShotH / 2;
            string dir = Path.Combine(outDir, "compare");
            Directory.CreateDirectory(dir);
            foreach (var name in shots)
            {
                var a = Load(Path.Combine(beforeDir, name + ".png"), w, h);
                var b = Load(Path.Combine(outDir, name + ".png"), w, h);
                if (a == null || b == null) { Object.DestroyImmediate(a); Object.DestroyImmediate(b); continue; }
                var pair = new Texture2D(w * 2 + 4, h, TextureFormat.RGB24, false);
                pair.SetPixels32(Enumerable.Repeat(new Color32(255, 255, 255, 255), pair.width * h).ToArray());
                pair.SetPixels(0, 0, w, h, a.GetPixels());
                pair.SetPixels(w + 4, 0, w, h, b.GetPixels());
                pair.Apply();
                File.WriteAllBytes(Path.Combine(dir, name + ".png"), pair.EncodeToPNG());
                Object.DestroyImmediate(a); Object.DestroyImmediate(b); Object.DestroyImmediate(pair);
            }
        }

        // A PNG scaled to w × h (on the GPU), or null if missing
        private static Texture2D Load(string path, int w, int h)
        {
            if (!File.Exists(path)) return null;
            var src = new Texture2D(2, 2);
            src.LoadImage(File.ReadAllBytes(path));
            var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32);
            Graphics.Blit(src, rt);
            var prev = RenderTexture.active;
            RenderTexture.active = rt;
            var dst = new Texture2D(w, h, TextureFormat.RGB24, false);
            dst.ReadPixels(new Rect(0, 0, w, h), 0, 0);
            dst.Apply();
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            Object.DestroyImmediate(src);
            return dst;
        }
    }
}
