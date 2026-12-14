using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using NaturalHistory.Data;
using NaturalHistory.World;
using Unity.Profiling;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Performance check of the map view: a file Temp/nh_perf.request ("label [animals]") makes the
    // editor enter play mode if needed, put wild groups on the land round the map centre until about
    // `animals` animals stand there (once per play session), then look at the centre from three heights
    // (near 10, mid 30, far 70) and average 180 frames at each: CPU main thread, render thread and GPU
    // times (FrameTimingManager, when the platform gives them), batches, SetPass calls, draw calls,
    // shadow casters and triangles. Results are appended to Temp/nh_perf.txt and each view is saved as
    // Temp/nh_perf_<label>_<view>.png, so a change can be checked for both speed and looks.
    // Editor timings include the editor's own overhead: compare runs with each other, not with a build.
    [InitializeOnLoad]
    public static class PerfOnRequest
    {
        private const string Request = "Temp/nh_perf.request", Log = "Temp/nh_perf.txt";
        private const int Warmup = 40, Samples = 180;
        private static readonly (string name, float height)[] Views = { ("near", 10f), ("mid", 30f), ("far", 70f) };

        private static string label;
        private static int wantAnimals, view = -1, frame;
        private static bool enteredPlay, spawned;
        private static Vector3 centre;
        private static readonly List<double> mainMs = new(), renderMs = new(), gpuMs = new();
        private static readonly List<long> batches = new(), setPass = new(), draws = new(), casters = new(), tris = new();
        private static ProfilerRecorder rBatches, rSetPass, rDraws, rCasters, rTris, rMain;
        private static readonly FrameTiming[] timing = new FrameTiming[1];

        static PerfOnRequest()
        {
            EditorApplication.update += Tick;
            EditorApplication.playModeStateChanged += s => { if (s == PlayModeStateChange.ExitingPlayMode) { spawned = false; view = -1; } };
        }

        private static void Tick()
        {
            if (EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            if (view < 0)
            {
                if (!File.Exists(Request)) return;
                if (!EditorApplication.isPlaying)
                {
                    if (!EditorApplication.isPlayingOrWillChangePlaymode) { enteredPlay = true; EditorApplication.EnterPlaymode(); }
                    return;
                }
                var grid = HexGrid.Instance;
                if (grid == null || !grid.IsGenerated || SpeciesColonies.Instance == null) return; // the map is still being made
                var args = File.ReadAllText(Request).Split((char[])null, System.StringSplitOptions.RemoveEmptyEntries);
                File.Delete(Request);
                label = args.Length > 0 ? args[0] : "run";
                wantAnimals = args.Length > 1 && int.TryParse(args[1], out int n) ? n : 0;
                var mid = grid.GetCell(grid.Width / 2, grid.Height / 2);
                centre = mid != null ? mid.transform.position : Vector3.zero;
                if (!spawned && wantAnimals > 0) { Spawn(grid, mid); spawned = true; }
                StartView(0);
                return;
            }

            frame++;
            if (frame == Warmup) StartRecorders();
            if (frame <= Warmup) return;
            FrameTimingManager.CaptureFrameTimings();
            if (FrameTimingManager.GetLatestTimings(1, timing) > 0)
            {
                renderMs.Add(timing[0].cpuRenderThreadFrameTime);
                gpuMs.Add(timing[0].gpuFrameTime);
            }
            mainMs.Add(rMain.LastValue * 1e-6);
            batches.Add(rBatches.LastValue); setPass.Add(rSetPass.LastValue); draws.Add(rDraws.LastValue);
            casters.Add(rCasters.LastValue); tris.Add(rTris.LastValue);
            if (frame < Warmup + Samples) return;

            Report();
            ScreenCapture.CaptureScreenshot($"Temp/nh_perf_{label}_{Views[view].name}.png");
            if (view + 1 < Views.Length) { StartView(view + 1); return; }
            view = -1;
            File.AppendAllText(Log, $"{label} done\n");
            if (enteredPlay) { enteredPlay = false; EditorApplication.ExitPlaymode(); }
        }

        // Wild groups of land species living now, one to a free land tile, spiralling out from the centre
        private static void Spawn(HexGrid grid, HexCell mid)
        {
            var colonies = SpeciesColonies.Instance;
            var pool = GameDataLoader.Species.Where(d => d != null && SpeciesColonies.HasModel(d) && colonies.IsAliveNow(d)).ToList();
            var rng = new System.Random(7);
            int animals = CountAnimals();
            foreach (var cell in grid.GetCellsInRange(mid, 12).OrderBy(c => Vector3.Distance(c.transform.position, centre)))
            {
                if (animals >= wantAnimals) break;
                if (cell.IsWater || colonies.GroupAt(cell) != null) continue;
                var fits = pool.Where(d => SpeciesColonies.FitsHabitat(d, cell)).ToList();
                if (fits.Count == 0) continue;
                var g = colonies.SpawnColony(fits[rng.Next(fits.Count)], cell, null, rng.Next());
                if (g != null) animals += g.GetComponentsInChildren<MeshRenderer>().Length;
            }
            File.AppendAllText(Log, $"spawned: {CountAnimals()} animal renderers in {Object.FindObjectsByType<ColonyGroup>(FindObjectsSortMode.None).Length} groups\n");
        }

        private static int CountAnimals() =>
            Object.FindObjectsByType<ColonyGroup>(FindObjectsSortMode.None).Sum(g => g.GetComponentsInChildren<MeshRenderer>().Length);

        private static void StartView(int i)
        {
            view = i; frame = 0;
            var cam = Camera.main;
            if (cam != null)
            {
                var ctrl = CameraController.Main;
                if (ctrl != null) ctrl.CenterOn(centre);
                var p = cam.transform.position;
                cam.transform.position = new Vector3(p.x, centre.y + Views[i].height, p.z);
                if (ctrl != null) ctrl.CenterOn(centre);
            }
            foreach (var l in new List<double>[] { mainMs, renderMs, gpuMs }) l.Clear();
            foreach (var l in new List<long>[] { batches, setPass, draws, casters, tris }) l.Clear();
        }

        private static void StartRecorders()
        {
            foreach (var r in new[] { rBatches, rSetPass, rDraws, rCasters, rTris, rMain }) r.Dispose();
            rBatches = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Batches Count");
            rSetPass = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count");
            rDraws = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count");
            rCasters = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Shadow Casters Count");
            rTris = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count");
            rMain = ProfilerRecorder.StartNew(ProfilerCategory.Internal, "Main Thread", 15);
        }

        private static void Report()
        {
            static string Ms(List<double> l) => l.Count == 0 || l.All(v => v <= 0) ? "n/a" : $"{l.Average():F2} (p95 {l.OrderBy(v => v).ElementAt((int)(l.Count * 0.95)):F2})";
            static string Avg(List<long> l) => l.Count == 0 ? "n/a" : $"{l.Average():F0}";
            var cam = Camera.main;
            var sb = new StringBuilder();
            sb.Append($"{label} {Views[view].name,-4} cam y {(cam != null ? cam.transform.position.y : 0):F1}  ");
            sb.Append($"main {Ms(mainMs)} ms  render {Ms(renderMs)} ms  gpu {Ms(gpuMs)} ms  ");
            sb.Append($"batches {Avg(batches)}  setpass {Avg(setPass)}  draws {Avg(draws)}  shadowCasters {Avg(casters)}  tris {Avg(tris)}\n");
            File.AppendAllText(Log, sb.ToString());
        }
    }
}
