using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace NaturalHistory.World
{
    // A light copy of a mesh for seeing from afar (Bioworks' far version): its corners merged into one
    // per `cell`-wide cube of space (vertex clustering), triangles that come down to a line or a point
    // dropped. Corners facing different ways (by the main axis of their normal) are kept apart, so both
    // faces of a thin wall or a shell stay, each shaded its own way. Positions, normals and colours are
    // the means of the corners merged; the uv2/uv3 channels (bands, flex) are carried over likewise.
    public static class MeshCluster
    {
        public static Mesh Simplify(Mesh mesh, float cell, string name = null)
        {
            if (mesh == null || cell <= 0f) return null;
            var verts = mesh.vertices; var normals = mesh.normals; var colors = mesh.colors;
            var uv2 = new List<Vector2>(); var uv3 = new List<Vector2>();
            mesh.GetUVs(2, uv2); mesh.GetUVs(3, uv3);
            bool hasN = normals.Length == verts.Length, hasC = colors.Length == verts.Length;
            bool has2 = uv2.Count == verts.Length, has3 = uv3.Count == verts.Length;

            var ofKey = new Dictionary<long, int>(verts.Length / 4);
            var remap = new int[verts.Length];
            var pos = new List<Vector3>(); var nrm = new List<Vector3>(); var col = new List<Color>();
            var u2 = new List<Vector2>(); var u3 = new List<Vector2>(); var count = new List<int>();
            float inv = 1f / cell;
            for (int i = 0; i < verts.Length; i++)
            {
                var v = verts[i];
                var n = hasN ? normals[i] : Vector3.up;
                long key = ((long)(Mathf.FloorToInt(v.x * inv) & 0xFFFFF) << 43) | ((long)(Mathf.FloorToInt(v.y * inv) & 0xFFFFF) << 23)
                         | ((long)(Mathf.FloorToInt(v.z * inv) & 0xFFFFF) << 3) | (long)Facing(n);
                if (!ofKey.TryGetValue(key, out int k))
                {
                    k = pos.Count; ofKey[key] = k;
                    pos.Add(Vector3.zero); nrm.Add(Vector3.zero); col.Add(Color.clear); u2.Add(Vector2.zero); u3.Add(Vector2.zero); count.Add(0);
                }
                remap[i] = k;
                pos[k] += v; nrm[k] += n; count[k]++;
                if (hasC) col[k] += colors[i];
                if (has2) u2[k] += uv2[i];
                if (has3) u3[k] += uv3[i];
            }
            for (int k = 0; k < pos.Count; k++)
            {
                float w = 1f / count[k];
                pos[k] *= w; nrm[k] = nrm[k].sqrMagnitude > 1e-12f ? nrm[k].normalized : Vector3.up;
                col[k] *= w; u2[k] *= w; u3[k] *= w;
            }

            var tris = new List<int>();
            var seen = new HashSet<(int, int, int)>();
            for (int s = 0; s < mesh.subMeshCount; s++)
            {
                var t = mesh.GetTriangles(s);
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    int a = remap[t[i]], b = remap[t[i + 1]], c = remap[t[i + 2]];
                    if (a == b || b == c || c == a) continue;
                    // the same triangle twice (with its corners in the same turn) once only
                    var id = a < b && a < c ? (a, b, c) : b < c ? (b, c, a) : (c, a, b);
                    if (seen.Add(id)) { tris.Add(a); tris.Add(b); tris.Add(c); }
                }
            }

            var far = new Mesh { name = name ?? mesh.name + "_Far" };
            if (pos.Count > 65535) far.indexFormat = IndexFormat.UInt32;
            far.SetVertices(pos);
            far.SetNormals(nrm);
            if (hasC) far.SetColors(col);
            if (has2 || has3) { far.SetUVs(2, has2 ? u2 : new List<Vector2>(new Vector2[pos.Count])); far.SetUVs(3, has3 ? u3 : new List<Vector2>(new Vector2[pos.Count])); }
            far.SetTriangles(tris, 0);
            far.bounds = mesh.bounds;
            return far;
        }

        // Which of the six axis directions a normal is nearest
        static int Facing(Vector3 n)
        {
            float ax = Mathf.Abs(n.x), ay = Mathf.Abs(n.y), az = Mathf.Abs(n.z);
            if (ay >= ax && ay >= az) return n.y >= 0f ? 0 : 1;
            if (ax >= az) return n.x >= 0f ? 2 : 3;
            return n.z >= 0f ? 4 : 5;
        }
    }
}
