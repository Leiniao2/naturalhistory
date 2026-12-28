using System.Collections.Generic;
using NaturalHistory.Territory;
using UnityEngine;

namespace NaturalHistory.World
{
    // The wall underground between the ground under the land and the beds under the water
    // (UnderView.Walled: no way through, no sight across). In the under view a band of dark rock
    // runs along every edge between a land tile and a water tile, on both sides, drawn like an
    // impassable border. Built when the under view opens, again after the map or its coast
    // changes, and removed when it closes. Each tile's band is a child of the tile, so it follows
    // the east–west wrap and goes with the map.
    public static class UnderShores
    {
        private const float TileRadius = 0.985f; // as HexGrid / TerritoryBorders
        private const float Lift = 0.03f;        // above the floor
        private const float SolidTo = 0.07f, FadeTo = 0.2f; // in cells, inward from the edge
        private const int Steps = 4;             // segments along each edge, to follow the floor
        private static readonly Color Rock = new(0.13f, 0.11f, 0.10f, 1f);

        private static Material material;
        private static readonly List<GameObject> built = new();
        private static HexGrid hookedGrid;
        private static bool hooked, dirty = true;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Init()
        {
            if (hooked) return;
            hooked = true;
            UnderView.Changed += Refresh;
        }

        private static void Dirty()
        {
            dirty = true;
            if (UnderView.On) Refresh();
        }

        private static void Refresh()
        {
            var grid = HexGrid.Instance;
            if (grid != hookedGrid)
            {
                if (grid != null) { grid.Generated += Dirty; grid.TerrainChanged += Dirty; }
                hookedGrid = grid;
                dirty = true;
            }
            bool show = UnderView.On && UnderView.SurfaceOpen && grid != null && grid.IsGenerated;
            if (!show) { Clear(); dirty = true; return; }
            if (!dirty && built.Count > 0 && built.TrueForAll(go => go != null)) return;
            Clear();
            Build(grid);
            dirty = false;
        }

        private static void Clear()
        {
            foreach (var go in built) if (go != null) Object.Destroy(go);
            built.Clear();
        }

        private static void Build(HexGrid grid)
        {
            if (material == null)
            {
                var shader = Resources.Load<Shader>("Shaders/TerritoryBorder");
                if (shader == null) { Debug.LogWarning("[UnderShores] Resources/Shaders/TerritoryBorder not found."); return; }
                material = new Material(shader) { name = "UnderShore" };
            }
            float cellSize = grid.WrapWidth / (Mathf.Sqrt(3f) * grid.Width);
            float radius = cellSize * TileRadius, apothem = radius * 0.8660254f;
            var clear = new Color(Rock.r, Rock.g, Rock.b, 0f);
            var verts = new List<Vector3>(); var colors = new List<Color>(); var tris = new List<int>();
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                if (cell == null || cell.Terrain == null) continue;
                var next = EdgeNeighbors(cell, grid);
                verts.Clear(); colors.Clear(); tris.Clear();
                for (int e = 0; e < 6; e++)
                {
                    if (next[e] == null || !UnderView.Walled(cell, next[e])) continue;
                    Band(grid, cell, e, radius, apothem, 0f, SolidTo * cellSize, Rock, Rock, verts, colors, tris);
                    Band(grid, cell, e, radius, apothem, SolidTo * cellSize, FadeTo * cellSize, Rock, clear, verts, colors, tris);
                }
                if (verts.Count == 0) continue;
                var mesh = new Mesh { name = "UnderShore" };
                mesh.SetVertices(verts);
                mesh.SetColors(colors);
                mesh.SetTriangles(tris, 0);
                mesh.RecalculateBounds();
                var go = new GameObject("UnderShore");
                go.transform.SetParent(cell.transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = mesh;
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = material;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                mr.receiveShadows = false;
                go.AddComponent<DestroyMeshWithObject>();
                built.Add(go);
            }
        }

        // A strip along edge e (corner e to corner e+1, corner i at 60i degrees clockwise from +Z, as
        // in HexMeshGenerator) between d0 and d1 in from the edge, laid on the tile's under floor
        private static void Band(HexGrid grid, HexCell cell, int e, float radius, float apothem, float d0, float d1, Color c0, Color c1,
                                 List<Vector3> verts, List<Color> colors, List<int> tris)
        {
            var a = Corner(e, radius);
            var b = Corner(e + 1, radius);
            int start = verts.Count;
            for (int i = 0; i <= Steps; i++)
            {
                var p = Vector2.Lerp(a, b, i / (float)Steps);
                var p0 = p * (1f - d0 / apothem);
                var p1 = p * (1f - d1 / apothem);
                verts.Add(new Vector3(p0.x, grid.UnderFloorAt(cell, p0) + Lift, p0.y));
                verts.Add(new Vector3(p1.x, grid.UnderFloorAt(cell, p1) + Lift, p1.y));
                colors.Add(c0);
                colors.Add(c1);
            }
            for (int i = 0; i < Steps; i++)
            {
                int o0 = start + 2 * i, i0 = o0 + 1, o1 = o0 + 2, i1 = o0 + 3;
                tris.Add(o0); tris.Add(o1); tris.Add(i1);
                tris.Add(o0); tris.Add(i1); tris.Add(i0);
            }
        }

        private static Vector2 Corner(int i, float radius)
        {
            float angle = Mathf.Deg2Rad * 60f * (i % 6);
            return new Vector2(Mathf.Sin(angle), Mathf.Cos(angle)) * radius;
        }

        // Neighbour across each edge (edge e faces 60e + 30 degrees clockwise from +Z), as TerritoryBorders
        private static HexCell[] EdgeNeighbors(HexCell cell, HexGrid grid)
        {
            var result = new HexCell[6];
            float wrap = Mathf.Sqrt(3f) * grid.Width;
            var here = cell.Coordinates.ToWorldPosition(1f);
            foreach (var n in grid.GetNeighbors(cell))
            {
                if (n == null) continue;
                var d = n.Coordinates.ToWorldPosition(1f) - here;
                d.x -= Mathf.Round(d.x / wrap) * wrap;
                float angle = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
                result[((Mathf.RoundToInt((angle - 30f) / 60f) % 6) + 6) % 6] = n;
            }
            return result;
        }
    }
}
