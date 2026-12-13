using System.Collections.Generic;
using System.Linq;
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
    // The arms and tentacles of cephalopods (ForArms) are marked the same way and writhe more
    // slowly, each in a plane of its own; there a part counts as an arm if it is long for its
    // girth (measured from its own axis, so arms spread at any angle count, while eyes and flat
    // fins don't).
    // On a coat of them (many beating parts: a ciliate, Trichonympha's rows of flagella) the beat
    // runs down the cell in metachronal waves (the phase follows the place along the body) rather
    // than each part out of step with its neighbours; short cilia (a ciliate's) also row, each
    // swinging fore and aft along the cell's long axis, faster and farther than a flagellum.
    public static class FlagellaMeshes
    {
        private const float MinSlenderness = 6f;  // flagella: length over half the thinnest extent
        private const float Reach          = 0.16f; // sideways swing at the tip, as a share of the part's length
        private const float ArmSlenderness = 4f;  // arms: length over their greatest distance from their axis
        private const float ArmReach       = 0.12f;
        public const float FlagellumBeats  = 1.4f;  // beats per second (the shader's _Lash)
        public const float ArmBeats        = 0.45f;
        private const int CiliaCount       = 100;   // this many beating parts make a coat
        private const float CiliumLength   = 0.12f; // cilia row: typically shorter than this share of the cell
        private const float CiliumReach    = 0.45f;
        public const float CiliumBeats     = 2.2f;
        private const float CiliaWaves     = 3f;    // metachronal waves along the cell at once

        private static readonly Dictionary<Mesh, Mesh> cache = new(), armCache = new();
        private static readonly Dictionary<Mesh, float> rates = new();
        private static readonly Dictionary<Mesh, Vector3> ways = new();
        private static readonly Dictionary<Mesh, Vector3> cells = new();

        public static bool Beats(Mesh mesh) => Rate(mesh) > 0f;

        // Waves per second for the shader's _Lash, 0 for a mesh with nothing marked
        public static float Rate(Mesh mesh) => mesh != null && rates.TryGetValue(mesh, out var r) ? r : 0f;

        // The way the flagella point from the cell body (object space, unit; their lengths added up),
        // or for a coat of cilia the cell's long axis; zero for a mesh with nothing marked. A cell
        // swims along it, flagella first or (pushed, as a choanoflagellate) flagella behind
        // (ColonyGroup.Microbes)
        public static Vector3 Way(Mesh mesh) => mesh != null && ways.TryGetValue(mesh, out var w) ? w : Vector3.zero;

        // How big the cell is without its flagella and cilia (object space; everything but the beating
        // parts), for sizing it on the map by its body (SpeciesColonies.MeshSpan); zero for a mesh
        // with nothing marked, or a cephalopod's
        public static Vector3 CellSize(Mesh mesh) => mesh != null && cells.TryGetValue(mesh, out var s) ? s : Vector3.zero;

        // The mesh with its flagella marked, or the mesh itself if it has none (or can't be read)
        public static Mesh For(Mesh source) => Marked(source, cache, false);

        // The mesh with a cephalopod's arms and tentacles marked, or the mesh itself
        public static Mesh ForArms(Mesh source) => Marked(source, armCache, true);

        private static Mesh Marked(Mesh source, Dictionary<Mesh, Mesh> done, bool arms)
        {
            if (source == null) return null;
            if (done.TryGetValue(source, out var result)) return result;
            result = Build(source, arms) ?? source;
            done[source] = result;
            if (result != source) rates[result] = arms ? ArmBeats : result.name.EndsWith("(rowing)") ? CiliumBeats : FlagellumBeats;
            return result;
        }

        private static Mesh Build(Mesh source, bool arms)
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

            // the long, thin parts: base (the end nearest the body), tip (the point farthest from it)
            var limbs = new List<(List<int> part, int b, int tip, float length, Vector3 axis)>();
            foreach (var part in parts.Values)
            {
                if (part == body) continue;
                int b = part[0];
                foreach (var i in part) if ((verts[i] - centre).sqrMagnitude < (verts[b] - centre).sqrMagnitude) b = i;
                int tip = b;
                foreach (var i in part) if ((verts[i] - verts[b]).sqrMagnitude > (verts[tip] - verts[b]).sqrMagnitude) tip = i;
                float length = (verts[tip] - verts[b]).magnitude;
                if (length < 1e-5f) continue;
                var axis = (verts[tip] - verts[b]) / length;
                if (arms)
                {
                    float girth = 1e-5f; // the farthest any of its points lies from the line base–tip
                    foreach (var i in part) girth = Mathf.Max(girth, Vector3.Cross(verts[i] - verts[b], axis).magnitude);
                    if (length < ArmSlenderness * girth) continue; // an eye, a fin, the mantle: stays still
                }
                else
                {
                    var size = BoundsOf(part).size;
                    float thin = Mathf.Max(Mathf.Min(size.x, Mathf.Min(size.y, size.z)) * 0.5f, 1e-5f);
                    if (length < MinSlenderness * thin) continue; // a lump, a sheath, a shell: stays still
                }
                limbs.Add((part, b, tip, length, axis));
            }
            if (arms)
            {
                // where the arms reach out together (squid, nautiloids, ammonites), a part pointing
                // well the other way (a belemnite's guard, a spike at the back) stays still; arms
                // spread all round (an octopus) are all kept
                var ahead = Vector3.zero;
                foreach (var l in limbs) ahead += (verts[l.tip] - centre).normalized;
                if (limbs.Count > 0 && ahead.magnitude > 0.5f * limbs.Count)
                    limbs.RemoveAll(l => Vector3.Dot((verts[l.tip] - centre).normalized, ahead.normalized) < -0.5f);
            }

            // a coat: waves run along the cell's long axis; cilia (short, half of them at least) row along it
            bool coat = !arms && limbs.Count >= CiliaCount;
            var cell = BoundsOf(body).size;
            var lengthwise = cell.x >= cell.y && cell.x >= cell.z ? Vector3.right : cell.y >= cell.z ? Vector3.up : Vector3.forward;
            float halfCell = Mathf.Max(Vector3.Scale(cell, lengthwise).magnitude * 0.5f, 1e-5f);
            bool cilia = coat && limbs.Count(l => l.length < CiliumLength * 2f * halfCell) * 2 >= limbs.Count;

            var flex = new Vector4[n];
            var side = new Vector3[n];
            int found = 0;
            foreach (var (part, b, tip, length, axis) in limbs)
            {
                var across = Vector3.Cross(axis, Vector3.up);
                if (across.sqrMagnitude < 0.01f) across = Vector3.Cross(axis, Vector3.right);
                float phase = found * 2.39996f; // the golden angle: neighbouring parts out of step
                if (arms) across = Quaternion.AngleAxis(phase * Mathf.Rad2Deg, axis) * across; // each arm writhes in a plane of its own
                if (coat) phase = Vector3.Dot(verts[b] - centre, lengthwise) / halfCell * CiliaWaves * Mathf.PI;
                if (cilia)
                {
                    var row = lengthwise - axis * Vector3.Dot(lengthwise, axis); // fore and aft, square to the cilium
                    if (row.sqrMagnitude > 0.01f) across = row;
                }
                across = across.normalized * (length * (arms ? ArmReach : cilia ? CiliumReach : Reach));
                foreach (var i in part)
                {
                    flex[i] = new Vector4(0f, 0f, Mathf.Clamp01((verts[i] - verts[b]).magnitude / length), phase);
                    side[i] = across;
                }
                found++;
            }
            if (found == 0) return null;

            var mesh = Object.Instantiate(source);
            mesh.name = source.name + (arms ? " (writhing)" : cilia ? " (rowing)" : " (beating)");
            mesh.SetUVs(0, side);
            mesh.SetUVs(3, flex); // x (wind) stays 0
            var way = Vector3.zero;
            if (!coat) foreach (var l in limbs) way += l.axis * l.length;
            ways[mesh] = way.sqrMagnitude > 1e-8f ? way.normalized : lengthwise;
            if (!arms)
            {
                bool any = false;
                var rest = new Bounds();
                for (int i = 0; i < n; i++)
                {
                    if (flex[i].z > 0f || side[i] != Vector3.zero) continue; // a flagellum or cilium
                    if (!any) { rest = new Bounds(verts[i], Vector3.zero); any = true; } else rest.Encapsulate(verts[i]);
                }
                if (any) cells[mesh] = rest.size;
            }
            return mesh;
        }
    }
}
