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
        private const float InnerAlpha = 0.90f, RimAlpha = 0.97f; // near-opaque: legible against the ground under it
        private const int Steps = 3;             // points along each edge, so the wash follows the tile's slope

        private static Material material;
        private static bool hooked;
        private static readonly Dictionary<HexCell, (GameObject go, Mesh mesh)> drawn = new();
        private static readonly Dictionary<HexCell, (GameObject go, Mesh mesh)> iconDrawn = new();
        private static readonly Dictionary<HexCell, (GameObject go, Mesh mesh)> labelDrawn = new();
        private const float IconSize = 0.37f; // half the icon's width, of the cell size
        private const float LabelHeight = 0.25f; // of a line of numbers (MapGlyphs), of the cell size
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
            // one legend entry singled out: pulse the tiles it left coloured, so they draw the eye
            material.SetFloat("_Flash", MapLens.Highlight != null ? 1f : 0f);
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
            foreach (var (cell, shown) in MapLens.Icons)
            {
                if (cell == null) continue;
                var d = MeshOf(iconDrawn, cell, "MapLensIcon", StatusIcons.OnGround);
                float apothem = cellSize * TileRadius * Inset * 0.8660254f;
                float r = cellSize * IconSize * (shown.Length > 1 ? 0.85f : 1f);
                verts.Clear(); uvs.Clear(); cols.Clear(); tris.Clear();
                for (int i = 0; i < shown.Length; i++) // side by side, centred
                {
                    var at = Point(cell, 0, 0f, new Vector2((i - (shown.Length - 1) * 0.5f) * 2f * r, 0f), 0f, apothem) + Vector3.up * 0.02f;
                    StatusIcons.AddQuad(verts, uvs, cols, tris, at, Vector3.right * r, Vector3.forward * r, shown[i]); // lying on the tile, north up
                }
                Apply(d.mesh);
            }
            foreach (var (cell, label) in MapLens.Labels)
            {
                if (cell == null) continue;
                var d = MeshOf(labelDrawn, cell, "MapLensLabel", MapGlyphs.OnGround);
                float apothem = cellSize * TileRadius * Inset * 0.8660254f;
                float h = cellSize * LabelHeight;
                verts.Clear(); uvs.Clear(); cols.Clear(); tris.Clear();
                var ep = MapGlyphs.Line(label.ep, false, new[] { MapGlyphs.E, MapGlyphs.P }, MapGlyphs.Dna);
                if (label.healPercent > 0)
                {
                    var hp = MapGlyphs.Line(label.healPercent, true, new[] { MapGlyphs.H, MapGlyphs.P }, MapGlyphs.Heart);
                    AddLabelLine(cell, apothem, h, h * 0.55f, ep);
                    AddLabelLine(cell, apothem, h, -h * 0.55f, hp);
                }
                else AddLabelLine(cell, apothem, h, 0f, ep);
                Apply(d.mesh);
            }
            Sweep(labelDrawn, MapLens.Labels.ContainsKey);
            Sweep(iconDrawn, MapLens.Icons.ContainsKey);
            stale.Clear();
            foreach (var (cell, d) in drawn)
                if (cell == null || d.go == null || !MapLens.Colors.ContainsKey(cell)) stale.Add(cell);
            foreach (var cell in stale)
            {
                if (drawn[cell].go != null) Object.Destroy(drawn[cell].go);
                drawn.Remove(cell);
            }
        }

        // The tile's mesh in `set` (made, as a child of the cell, if it has none), drawn with `mat`
        private static (GameObject go, Mesh mesh) MeshOf(Dictionary<HexCell, (GameObject go, Mesh mesh)> set, HexCell cell, string name, Material mat)
        {
            if (set.TryGetValue(cell, out var d) && d.go != null) return d;
            d.mesh = new Mesh { name = name };
            d.go = new GameObject(name);
            d.go.transform.SetParent(cell.transform, false);
            d.go.AddComponent<MeshFilter>().sharedMesh = d.mesh;
            var mr = d.go.AddComponent<MeshRenderer>();
            mr.sharedMaterial = mat;
            mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            mr.receiveShadows = false;
            d.go.AddComponent<DestroyMeshWithObject>();
            return set[cell] = d;
        }

        // The scratch lists, into `mesh`
        private static void Apply(Mesh mesh)
        {
            mesh.Clear();
            mesh.SetVertices(verts); mesh.SetUVs(0, uvs); mesh.SetColors(cols); mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
        }

        // Removes the meshes of tiles that `keep` no longer has
        private static void Sweep(Dictionary<HexCell, (GameObject go, Mesh mesh)> set, System.Func<HexCell, bool> keep)
        {
            stale.Clear();
            foreach (var (cell, d) in set)
                if (cell == null || d.go == null || !keep(cell)) stale.Add(cell);
            foreach (var cell in stale)
            {
                if (set[cell].go != null) Object.Destroy(set[cell].go);
                set.Remove(cell);
            }
            stale.Clear();
        }

        // One line of numbers `dz` north of the tile's middle, lying on the tile, north up
        private static void AddLabelLine(HexCell cell, float apothem, float h, float dz, List<int> glyphs)
        {
            var at = Point(cell, 0, 0f, new Vector2(0f, dz), 0f, apothem) + Vector3.up * 0.02f;
            MapGlyphs.AddLine(verts, uvs, cols, tris, at, Vector3.right * h, Vector3.forward * h, glyphs);
        }

        public static void Clear()
        {
            foreach (var d in drawn.Values) if (d.go != null) Object.Destroy(d.go);
            drawn.Clear();
            foreach (var d in iconDrawn.Values) if (d.go != null) Object.Destroy(d.go);
            iconDrawn.Clear();
            foreach (var d in labelDrawn.Values) if (d.go != null) Object.Destroy(d.go);
            labelDrawn.Clear();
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
