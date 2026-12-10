using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using NaturalHistory.World;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace NaturalHistory.EditorTools
{
    // Debugging aid for the wildfire (SpeciesShotOnRequest): "wildfire <u> [tiles] [seed] [forest|grass]"
    // lights a fire (FireFx) of that many tiles on the open scene's map, starting on a forest (or
    // grassland) tile picked by the seed, poses it at u (0..1 through the effect; the tiles the
    // flames have passed are charred as BurntLand does), renders it to Temp/nh_species_<view>.png
    // and puts the map back. u 1..2: just burnt (embers glowing); u >= 2: a few turns later.
    public static class WildfireShot
    {
        private const int Size = 768;

        public static void Shoot(string[] args)
        {
            float u = args.Length > 1 ? float.Parse(args[1], CultureInfo.InvariantCulture) : 0.4f;
            int tiles = args.Length > 2 ? int.Parse(args[2]) : 6;
            int seed = args.Length > 3 ? int.Parse(args[3]) : 1;
            bool forest = !(args.Length > 4 && args[4] == "grass");
            var grid = HexGrid.Instance != null ? HexGrid.Instance : Object.FindAnyObjectByType<HexGrid>();
            if (grid == null || grid.Width == 0) { File.WriteAllText("Temp/nh_species.txt", "no map in the open scene"); return; }

            bool Burns(HexCell c) => c != null && c.Terrain != null && !c.IsWater && !c.IsMountain
                && c.Terrain.kind is not (TerrainKind.Desert or TerrainKind.Barren or TerrainKind.IceSheet or TerrainKind.Wetland);
            bool Forested(HexCell c) => c.Feature is TerrainFeature.BroadleafForest or TerrainFeature.ConiferForest or TerrainFeature.Jungle;
            var all = new List<HexCell>();
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++) { var c = grid.GetCell(q, r); if (Burns(c) && Forested(c) == forest) all.Add(c); }
            var starts = all.Where(c => grid.GetNeighbors(c).Count(n => Burns(n) && Forested(n) == forest) >= 4).ToList();
            if (starts.Count == 0) starts = all;
            if (starts.Count == 0) { File.WriteAllText("Temp/nh_species.txt", "no tile to burn"); return; }
            var start = starts[seed % starts.Count];
            var area = new List<HexCell> { start };
            var rng = new System.Random(seed);
            for (int i = 0; i < area.Count && area.Count < tiles; i++)
                foreach (var n in grid.GetNeighbors(area[i]).OrderBy(_ => rng.Next()))
                    if (area.Count < tiles && Burns(n) && !area.Contains(n)) area.Add(n);

            var charTex = Resources.Load<Texture2D>("TerrainSurfaces/Charred");
            var charred = new List<HexCell>();
            void Char(HexCell c, float embers)
            {
                c.SetCharred(charTex, embers);
                grid.RefreshEdgeBlends(c);
                grid.SetBurnt(c, 1f, embers);
                charred.Add(c);
            }

            var go = new GameObject("WildfireShot") { hideFlags = HideFlags.DontSave };
            go.transform.SetParent(start.transform, false);
            var fx = go.AddComponent<FireFx>();
            fx.area = area;
            fx.wind = new Vector3(1f, 0f, 0.35f).normalized;
            var camGo = new GameObject("WildfireShotCam") { hideFlags = HideFlags.DontSave };
            var cam = camGo.AddComponent<Camera>();
            var rt = new RenderTexture(Size, Size, 24) { antiAliasing = 4 };
            var tex = new Texture2D(Size, Size, TextureFormat.RGBA32, false);
            try
            {
                fx.Begin(grid, start, 16f, seed);
                if (u <= 1f) { fx.PoseAt(u); foreach (var c in fx.Scorched) Char(c, 1f); }
                else { fx.PoseAt(0.999f); foreach (var c in area) Char(c, u < 2f ? 1f : 0f); foreach (var r in go.GetComponentsInChildren<Renderer>()) r.enabled = false; foreach (var l in go.GetComponentsInChildren<Light>()) l.enabled = false; }

                var main = Camera.main;
                if (main != null) cam.CopyFrom(main);
                cam.fieldOfView = 30f;
                cam.nearClipPlane = 0.02f;
                cam.farClipPlane = 200f;
                var data = cam.GetUniversalAdditionalCameraData();
                if (data != null) data.renderPostProcessing = true;
                cam.targetTexture = rt;

                var centre = area.Aggregate(Vector3.zero, (a, c) => a + start.transform.position + PhenomenaUtil.Offset(grid, start, c)) / area.Count
                           + Vector3.up * start.SurfaceHeight;
                float s = grid.CellSize;
                var views = new (string name, float yaw, float pitch, float dist)[]
                {
                    ("top",     20f,  52f, 7f * s),  // as the map camera looks down
                    ("quarter", 145f, 32f, 4.2f * s),
                    ("side",    100f, 14f, 2.6f * s),
                    ("head",    20f,  60f, 13f * s), // the whole fire and the land round it
                };
                using var log = new StringWriter();
                foreach (var v in views)
                {
                    var rot = Quaternion.Euler(v.pitch, v.yaw, 0f);
                    cam.transform.SetPositionAndRotation(centre - rot * Vector3.forward * v.dist, rot);
                    cam.Render();
                    RenderTexture.active = rt;
                    tex.ReadPixels(new Rect(0, 0, Size, Size), 0, 0);
                    RenderTexture.active = null;
                    tex.Apply();
                    File.WriteAllBytes($"Temp/nh_species_{v.name}.png", tex.EncodeToPNG());
                    log.WriteLine($"{v.name}: Temp/nh_species_{v.name}.png");
                }
                foreach (var r in go.GetComponentsInChildren<MeshRenderer>())
                    log.WriteLine($"{r.name} {r.sharedMaterial?.name} q{r.sharedMaterial?.renderQueue} src{r.sharedMaterial?.GetFloat("_SrcBlend")} dst{r.sharedMaterial?.GetFloat("_DstBlend")} on{r.enabled} verts{r.GetComponent<MeshFilter>().sharedMesh.vertexCount} {r.bounds}");
                log.WriteLine($"wildfire u {u} tiles {area.Count} start {start.Coordinates} charred {charred.Count} cell size {s}");
                File.WriteAllText("Temp/nh_species.txt", log.ToString());
            }
            finally
            {
                cam.targetTexture = null;
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(camGo);
                foreach (var f in go.GetComponentsInChildren<MeshFilter>()) Object.DestroyImmediate(f.sharedMesh);
                Object.DestroyImmediate(go);
                Object.DestroyImmediate(tex);
                foreach (var c in charred)
                {
                    c.SetCharred(null, 0f);
                    grid.RefreshEdgeBlends(c);
                    grid.SetBurnt(c, 0f, 0f);
                }
            }
        }
    }
}
