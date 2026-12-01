using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Flagella and cilia that beat (single-celled life on the map). The models are single static
    // meshes, but their flagella and cilia are built as separate thin tubes (tools/blender), so
    // they can be found as loose parts: every part other than the cell body that is long and thin.
    // A copy of the mesh carries, for those parts, how far along each vertex is from the base on
    // the cell (uv3.z, 0..1), a phase per part (uv3.w) and the side it whips toward times its
    // reach (uv0.xyz); the MapFeature shader (ApplyLash) runs a wave out along them while _Lash is
    // set (SpeciesColonies, for protists). Other meshes are left as they are. The models must be
    // readable (Read/Write in their import settings).
    public static class FlagellaMeshes
    {
        private const float MinSlenderness = 6f;  // length over half the thinnest extent
        private const float Reach          = 0.16f; // sideways swing at the tip, as a share of the part's length

        private static readonly Dictionary<Mesh, Mesh> cache = new();
        private static readonly HashSet<Mesh> lashed = new();

        public static bool Beats(Mesh mesh) => mesh != null && lashed.Contains(mesh);

        // The mesh with its flagella marked, or the mesh itself if it has none (or can't be read)
        public static Mesh For(Mesh source)
        {
            if (source == null) return null;
            if (cache.TryGetValue(source, out var done)) return done;
            var result = Build(source) ?? source;
            cache[source] = result;
            if (result != source) lashed.Add(result);
            return result;
        }

        private static Mesh Build(Mesh source)
        {
            if (!source.isReadable) { Debug.LogWarning($"[FlagellaMeshes] {source.name} isn't readable: its flagella can't beat."); return null; }
            var verts = source.vertices;
            int n = verts.Length;
            if (n == 0) return null;

            // loose parts: vertices joined by triangles, or sharing a position (split for flat shading)
            var parent = new int[n];
            for (int i = 0; i < n; i++) parent[i] = i;
            int Find(int i) { while (parent[i] != i) i = parent[i] = parent[parent[i]]; return i; }
            void Union(int a, int b) { a = Find(a); b = Find(b); if (a != b) parent[a] = b; }
            for (int s = 0; s < source.subMeshCount; s++)
            {
                var tris = source.GetTriangles(s);
                for (int t = 0; t + 2 < tris.Length; t += 3) { Union(tris[t], tris[t + 1]); Union(tris[t], tris[t + 2]); }
            }
            float q = Mathf.Max(source.bounds.size.magnitude, 1e-4f) * 1e-5f;
            var at = new Dictionary<Vector3Int, int>();
            for (int i = 0; i < n; i++)
            {
                var key = new Vector3Int(Mathf.RoundToInt(verts[i].x / q), Mathf.RoundToInt(verts[i].y / q), Mathf.RoundToInt(verts[i].z / q));
                if (at.TryGetValue(key, out var other)) Union(i, other); else at[key] = i;
            }
            var parts = new Dictionary<int, List<int>>();
            for (int i = 0; i < n; i++)
            {
                int r = Find(i);
                if (!parts.TryGetValue(r, out var list)) parts[r] = list = new List<int>();
                list.Add(i);
            }
            if (parts.Count < 2) return null;

            Bounds BoundsOf(List<int> part)
            {
                var b = new Bounds(verts[part[0]], Vector3.zero);
                foreach (var i in part) b.Encapsulate(verts[i]);
                return b;
            }
            // the cell body: the bulkiest part
            List<int> body = null;
            float bulk = -1f;
            foreach (var part in parts.Values)
            {
                var s = BoundsOf(part).size;
                float v = s.x * s.y * s.z;
                if (v > bulk) { bulk = v; body = part; }
            }
            var centre = BoundsOf(body).center;

            var flex = new Vector4[n];
            var side = new Vector3[n];
            int found = 0;
            foreach (var part in parts.Values)
            {
                if (part == body) continue;
                // base: the end nearest the cell; tip: the point farthest from it
                int b = part[0];
                foreach (var i in part) if ((verts[i] - centre).sqrMagnitude < (verts[b] - centre).sqrMagnitude) b = i;
                int tip = b;
                foreach (var i in part) if ((verts[i] - verts[b]).sqrMagnitude > (verts[tip] - verts[b]).sqrMagnitude) tip = i;
                float length = (verts[tip] - verts[b]).magnitude;
                var size = BoundsOf(part).size;
                float thin = Mathf.Max(Mathf.Min(size.x, Mathf.Min(size.y, size.z)) * 0.5f, 1e-5f);
                if (length < MinSlenderness * thin) continue; // a lump, a sheath, a shell: stays still

                var axis = (verts[tip] - verts[b]) / length;
                var across = Vector3.Cross(axis, Vector3.up);
                if (across.sqrMagnitude < 0.01f) across = Vector3.Cross(axis, Vector3.right);
                across = across.normalized * (length * Reach);
                float phase = found * 2.39996f; // the golden angle: neighbouring parts out of step
                foreach (var i in part)
                {
                    flex[i] = new Vector4(0f, 0f, Mathf.Clamp01((verts[i] - verts[b]).magnitude / length), phase);
                    side[i] = across;
                }
                found++;
            }
            if (found == 0) return null;

            var mesh = Object.Instantiate(source);
            mesh.name = source.name + " (beating)";
            mesh.SetUVs(0, side);
            mesh.SetUVs(3, flex); // x (wind) stays 0
            return mesh;
        }
    }
}
