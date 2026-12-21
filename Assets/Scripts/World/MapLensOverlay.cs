using System.Collections.Generic;
using NaturalHistory.Territory;
using UnityEngine;

namespace NaturalHistory.World
{
    // The map filter's colours on the map itself (MapLens): a translucent wash over each coloured
    // tile, a little stronger toward its rim so neighbouring tiles read apart, and the filter's
    // status icon lying on the tile where it has one (a leaf for food, a face for upkeep: StatusIcons). Like the territory
    // borders (TerritoryBorders), each tile gets a small mesh as a child of the cell, so it follows
    // the east–west wrap, lies on the ground of the layer in view and is destroyed with the map.
    public static class MapLensOverlay
    {
        // Must match HexGrid.TileRadius / TileSolid
        private const float TileRadius = 0.985f;
        private const float TileSolid  = 0.6f;
        private const float Lift       = 0.03f;  // above the tile surface
        private const float Inset      = 0.96f;  // of the tile's radius: a thin gap between tiles
        private const float InnerAlpha = 0.55f, RimAlpha = 0.78f;
        private const int Steps = 3;             // points along each edge, so the wash follows the tile's slope

        private static Material material;
        private static bool hooked;
        private static readonly Dictionary<HexCell, (GameObject go, Mesh mesh)> drawn = new();
        private static readonly Dictionary<HexCell, (GameObject go, Mesh mesh)> iconDrawn = new();
        private const float IconSize = 0.37f; // half the icon's width, of the cell size
        private static readonly List<HexCell> stale = new();
        private static readonly List<Vector3> verts  = new();
        private static readonly List<Color>   cols   = new();
        private static readonly List<int>     tris   = new();
        private static readonly List<Vector2> uvs    = new();

        // Draws the lens again whenever it changes (call once)
        public static void Hook()
        {
            if (hooked) return;
            hooked = true;
            MapLens.Changed += Rebuild;
        }

        private static void Rebuild()
        {
            var grid = HexGrid.Instance;
            if (grid == null || MapLens.Current == Lens.None) { Clear(); return; }
            if (material == null)
            {
                var shader = Resources.Load<Shader>("Shaders/TerritoryBorder"); // unlit vertex colour with alpha, under the animals
                if (shader == null) return;
                material = new Material(shader) { name = "MapLens", renderQueue = 2990 }; // just before the territory borders
            }
            float cellSize = grid.WrapWidth / (Mathf.Sqrt(3f) * grid.Width);
            foreach (var (cell, color) in MapLens.Colors)
            {
                if (cell == null) continue;
                if (!drawn.TryGetValue(cell, out var d) || d.go == null)
                {
                    d.mesh = new Mesh { name = "MapLens" };
                    d.go = new GameObject("MapLens");
                    d.go.transform.SetParent(cell.transform, false);
                    d.go.AddComponent<MeshFilter>().sharedMesh = d.mesh;
                    var mr = d.go.AddComponent<MeshRenderer>();
                    mr.sharedMaterial = material;
                    mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    mr.receiveShadows = false;
                    d.go.AddComponent<DestroyMeshWithObject>();
                    drawn[cell] = d;
                }
                Fill(cell, cellSize, color, d.mesh);
            }
            foreach (var (cell, icon) in MapLens.Icons)
            {
                if (cell == null) continue;
                if (!iconDrawn.TryGetValue(cell, out var d) || d.go == null)
                {
                    d.mesh = new Mesh { name = "MapLensIcon" };
                    d.go = new GameObject("MapLensIcon");
                    d.go.transform.SetParent(cell.transform, false);
                    d.go.AddComponent<MeshFilter>().sharedMesh = d.mesh;
                    var mr = d.go.AddComponent<MeshRenderer>();
                    mr.sharedMaterial = StatusIcons.OnGround;
                    mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    mr.receiveShadows = false;
                    d.go.AddComponent<DestroyMeshWithObject>();
                    iconDrawn[cell] = d;
                }
                float r = cellSize * IconSize;
                float apothem = cellSize * TileRadius * Inset * 0.8660254f;
                var at = Point(cell, 0, 0f, Vector2.zero, 0f, apothem) + Vector3.up * 0.02f;
                verts.Clear(); uvs.Clear(); cols.Clear(); tris.Clear();
                StatusIcons.AddQuad(verts, uvs, cols, tris, at, Vector3.right * r, Vector3.forward * r, icon); // lying on the tile, north up
                d.mesh.Clear();
                d.mesh.SetVertices(verts); d.mesh.SetUVs(0, uvs); d.mesh.SetColors(cols); d.mesh.SetTriangles(tris, 0);
                d.mesh.RecalculateBounds();
            }
            stale.Clear();
            foreach (var (cell, d) in iconDrawn)
                if (cell == null || d.go == null || !MapLens.Icons.ContainsKey(cell)) stale.Add(cell);
            foreach (var cell in stale)
            {
                if (iconDrawn[cell].go != null) Object.Destroy(iconDrawn[cell].go);
                iconDrawn.Remove(cell);
            }
            stale.Clear();
            foreach (var (cell, d) in drawn)
                if (cell == null || d.go == null || !MapLens.Colors.ContainsKey(cell)) stale.Add(cell);
            foreach (var cell in stale)
            {
                if (drawn[cell].go != null) Object.Destroy(drawn[cell].go);
                drawn.Remove(cell);
            }
        }

        public static void Clear()
        {
            foreach (var d in drawn.Values) if (d.go != null) Object.Destroy(d.go);
            drawn.Clear();
            foreach (var d in iconDrawn.Values) if (d.go != null) Object.Destroy(d.go);
            iconDrawn.Clear();
        }

        // A fan from the centre: the flat middle, then out over the sloping rim to the edge
        private static void Fill(HexCell cell, float cellSize, Color color, Mesh mesh)
        {
            verts.Clear(); cols.Clear(); tris.Clear();
            float radius  = cellSize * TileRadius * Inset;
            float apothem = radius * 0.8660254f;
            var inner = new Color(color.r, color.g, color.b, InnerAlpha);
            var rim   = new Color(color.r, color.g, color.b, RimAlpha);
            verts.Add(Point(cell, 0, 0f, Vector2.zero, 0f, apothem)); cols.Add(inner);
            int ring = 6 * Steps;
            for (int e = 0; e < 6; e++)
            {
                var a = Corner(e, radius);
                var b = Corner(e + 1, radius);
                for (int i = 0; i < Steps; i++)
                {
                    float f = i / (float)Steps;
                    var p = Vector2.Lerp(a, b, f);
                    verts.Add(Point(cell, e, f, p * TileSolid, apothem * TileSolid, apothem)); cols.Add(inner); // the flat middle's edge
                    verts.Add(Point(cell, e, f, p, apothem, apothem)); cols.Add(rim); // on the edge: all the way down the rim
                }
            }
            for (int k = 0; k < ring; k++)
            {
                int m0 = 1 + 2 * k, o0 = m0 + 1;
                int m1 = 1 + 2 * ((k + 1) % ring), o1 = m1 + 1;
                tris.Add(0); tris.Add(m0); tris.Add(m1);
                tris.Add(m0); tris.Add(o0); tris.Add(o1);
                tris.Add(m0); tris.Add(o1); tris.Add(m1);
            }
            mesh.Clear();
            mesh.SetVertices(verts);
            mesh.SetColors(cols);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
        }

        private static Vector2 Corner(int i, float radius)
        {
            float angle = Mathf.Deg2Rad * 60f * (i % 6);
            return new Vector2(Mathf.Sin(angle), Mathf.Cos(angle)) * radius;
        }

        // A point on the ground shown (cell-local), as TerritoryBorders.Point: the tile's top with its
        // slope toward the rim, the floor in the underground view, the cloud deck in the sky view
        private static Vector3 Point(HexCell cell, int e, float f, Vector2 p, float dist, float apothem)
        {
            if (UnderView.Layer == MapLayer.Under && HexGrid.Instance != null)
                return new Vector3(p.x, HexGrid.Instance.UnderFloorAt(cell, p) + Lift, p.y);
            if (UnderView.Layer == MapLayer.Sky)
                return new Vector3(p.x, SkyLayer.DeckHeight + 0.05f - cell.transform.position.y, p.y);
            float y = cell.SurfaceHeight;
            var rimHeights = cell.RimHeights;
            if (rimHeights != null)
            {
                float edgeY = f < 0.5f ? Mathf.Lerp(rimHeights[2 * e], rimHeights[2 * e + 1], f * 2f)
                                       : Mathf.Lerp(rimHeights[2 * e + 1], rimHeights[(2 * e + 2) % 12], f * 2f - 1f);
                float s = Mathf.Clamp01(Mathf.InverseLerp(apothem * TileSolid, apothem, dist));
                y += (edgeY - cell.SurfaceHeight) * s;
            }
            return new Vector3(p.x, y + Lift, p.y);
        }
    }
}
