using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // Water spreading over the land (floods, tsunami surges) and the lumpy dust clouds, for the
    // effects in EventEffects.
    public abstract partial class PhenomenonFx
    {
        private readonly List<Mesh> ownMeshes = new(); // built for this effect alone: freed with it

        protected virtual void OnDestroy()
        {
            foreach (var m in ownMeshes) if (m != null) Destroy(m);
        }

        // A sheet of water over the ground of some tiles, on a fine triangular lattice so its edge
        // can take any shape: each frame the effect gives every lattice point a depth (in cells; 0 or
        // less is dry) and the sheet thins out smoothly to nothing where the depth runs out, with a
        // band of foam just inside the edge, so the water's edge is a soft, ragged curve rather than
        // the outline of a few big polygons. It lies on the ground (the slopes and the tiles' steps)
        // and keeps to the tiles given, its edge wandering a little where they meet the dry ones.
        // Where the water has been and gone it leaves wet silt (siltLeft of it shows).
        protected sealed class WaterSheet
        {
            public Part part;
            public Vector3[] at;      // lattice points on the ground (tile space)
            public float[] inside;    // how far inside the flooded tiles' edge, in cells (< 0 beyond it)
            public float[] noise;     // smooth noise, about -1..1, for ragged, rounded edges
            public int[] tile;        // the flooded tile each lies over (index into the list given)
            public float[] fromTile;  // distance from that tile's centre, in cells
            public Color water, foam, silt;
            public float siltLeft;
            internal Mesh mesh;
            internal float[] wet;
            internal Color[] colors;

            public int Count => at.Length;

            // depth(i): how deep the water stands at point i now, in cells
            public void Apply(System.Func<int, float> depth)
            {
                bool any = false;
                for (int i = 0; i < at.Length; i++)
                {
                    float d = Mathf.Min(depth(i), (inside[i] + 0.08f * noise[i]) * 4f);
                    float a = Mathf.SmoothStep(0f, 1f, d / 0.1f);
                    if (a > wet[i]) wet[i] = a;
                    float foamK = a * (1f - Mathf.SmoothStep(0f, 1f, (d - 0.05f) / 0.16f));
                    var col = Color.Lerp(water, foam, foamK * 0.85f);
                    float alpha = a * Mathf.Lerp(water.a, foam.a, foamK);
                    float stain = wet[i] * siltLeft * silt.a;
                    if (stain > alpha)
                    {
                        col = Color.Lerp(silt, col, alpha / stain);
                        alpha = stain;
                    }
                    col.a = alpha;
                    colors[i] = col;
                    any |= alpha > 0.004f;
                }
                mesh.colors = colors;
                part.renderer.enabled = any;
            }
        }

        // The sheet over `tiles`; flow: the way the water runs (its ripples drift along it);
        // lift: how far above the ground it lies, in cells
        protected WaterSheet AddWaterSheet(IList<HexCell> tiles, Vector3 flow, float lift = 0.012f)
        {
            var ins  = new List<Vector3>();
            var outs = new List<Vector3>();
            var set  = new HashSet<HexCell>(tiles);
            foreach (var c in tiles) ins.Add(Toward(c));
            foreach (var c in tiles)
                foreach (var n in grid.GetNeighbors(c))
                {
                    if (set.Contains(n)) continue;
                    var o = Toward(n);
                    if (!outs.Exists(x => (x - o).sqrMagnitude < 0.01f * s * s)) outs.Add(o);
                }
            Vector3 min = ins[0], max = ins[0];
            foreach (var c in ins) { min = Vector3.Min(min, c); max = Vector3.Max(max, c); }
            min -= new Vector3(1.05f, 0f, 1.05f) * s;
            max += new Vector3(1.05f, 0f, 1.05f) * s;

            flow.y = 0f;
            flow = flow.sqrMagnitude > 1e-6f ? flow.normalized : Vector3.forward;
            var across = Vector3.Cross(Vector3.up, flow);
            float h = s / 10f, rowH = h * 0.8660254f;
            int cols = Mathf.CeilToInt((max.x - min.x) / h) + 2, rows = Mathf.CeilToInt((max.z - min.z) / rowH) + 1;
            var index = new int[rows, cols];
            var pos = new List<Vector3>();
            var uv = new List<Vector2>();
            var inside = new List<float>();
            var noise = new List<float>();
            var tile = new List<int>();
            var from = new List<float>();
            float o1 = R(0f, 100f), o2 = R(0f, 100f);
            for (int r = 0; r < rows; r++)
            for (int c = 0; c < cols; c++)
            {
                index[r, c] = -1;
                var p = new Vector3(min.x + c * h + ((r & 1) == 1 ? h * 0.5f : 0f), 0f, min.z + r * rowH);
                int k = 0;
                float dIn = float.MaxValue, dOut = float.MaxValue;
                for (int i = 0; i < ins.Count; i++)
                {
                    float d = Vector3.Distance(p, ins[i]);
                    if (d < dIn) { dIn = d; k = i; }
                }
                foreach (var q in outs) dOut = Mathf.Min(dOut, Vector3.Distance(p, q));
                // a tile's points are those nearer its centre than any dry tile's (and within its
                // corners where the map ends)
                float edge = Mathf.Min((dOut - dIn) * 0.5f, 0.98f * s - dIn) / s;
                if (edge < -0.25f) continue;
                index[r, c] = pos.Count;
                pos.Add(OnGround(p, lift * s));
                uv.Add(new Vector2(Vector3.Dot(p, across) / s, Vector3.Dot(p, flow) / s));
                inside.Add(edge);
                noise.Add((Mathf.PerlinNoise(p.x / s * 1.6f + o1, p.z / s * 1.6f + o1) * 2f - 1f) * 1.4f
                        + (Mathf.PerlinNoise(p.x / s * 4.3f + o2, p.z / s * 4.3f + o2) * 2f - 1f) * 0.6f);
                tile.Add(k);
                from.Add(dIn / s);
            }
            var tris = new List<int>();
            void Tri(int a, int b, int c) { if (a >= 0 && b >= 0 && c >= 0) { tris.Add(a); tris.Add(b); tris.Add(c); } }
            for (int r = 0; r < rows - 1; r++)
            for (int c = 0; c < cols - 1; c++)
            {
                if ((r & 1) == 0)
                {
                    Tri(index[r, c], index[r + 1, c], index[r, c + 1]);
                    Tri(index[r, c + 1], index[r + 1, c], index[r + 1, c + 1]);
                }
                else
                {
                    Tri(index[r, c], index[r + 1, c], index[r + 1, c + 1]);
                    Tri(index[r, c], index[r + 1, c + 1], index[r, c + 1]);
                }
            }

            var mesh = new Mesh { name = "WaterSheet", hideFlags = HideFlags.DontSave };
            if (pos.Count > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.MarkDynamic();
            var normals = new Vector3[pos.Count];
            for (int i = 0; i < normals.Length; i++) normals[i] = Vector3.up;
            var colors = new Color[pos.Count];
            mesh.SetVertices(pos);
            mesh.SetNormals(normals);
            mesh.SetUVs(0, uv);
            mesh.colors = colors;
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateBounds();
            ownMeshes.Add(mesh);

            var part = AddWaterPart(mesh, "WaterSheet");
            part.renderer.enabled = false;
            return new WaterSheet
            {
                part = part, mesh = mesh, colors = colors, wet = new float[pos.Count],
                at = pos.ToArray(), inside = inside.ToArray(), noise = noise.ToArray(), tile = tile.ToArray(), fromTile = from.ToArray(),
                water = new Color(0.4f, 0.36f, 0.26f, 0.85f), foam = new Color(0.9f, 0.88f, 0.8f, 0.9f), silt = new Color(0.25f, 0.2f, 0.13f, 0.5f),
            };
        }

        // Lumpy billows: a smooth ball pushed out into a few lobes of different sizes and dented
        // here and there, a little flattened, so a cloud of them reads as tumbling dust, not balls
        private static Mesh[] CreateClumps(int count)
        {
            var ball = CreateBall();
            var baseV = ball.vertices;
            var tris = ball.triangles;
            Object.Destroy(ball);
            var rnd = new System.Random(4321);
            float R(float a, float b) => a + (float)rnd.NextDouble() * (b - a);
            Vector3 Dir() => new Vector3(R(-1f, 1f), R(-0.5f, 1f), R(-1f, 1f)).normalized;
            var meshes = new Mesh[count];
            for (int m = 0; m < count; m++)
            {
                int lobes = 3 + rnd.Next(3);
                var axis = new Vector3[lobes + 2];
                var weight = new float[axis.Length];
                var power = new float[axis.Length];
                for (int k = 0; k < axis.Length; k++)
                {
                    axis[k] = Dir();
                    weight[k] = k < lobes ? R(0.3f, 0.75f) : -R(0.15f, 0.3f); // the last two are dents
                    power[k] = R(2.5f, 6f);
                }
                var v = new Vector3[baseV.Length];
                float reach = 0f;
                for (int i = 0; i < v.Length; i++)
                {
                    var d = baseV[i].normalized;
                    float r = 0.7f;
                    for (int k = 0; k < axis.Length; k++) r += weight[k] * Mathf.Pow(Mathf.Max(0f, Vector3.Dot(d, axis[k])), power[k]);
                    v[i] = new Vector3(d.x, d.y * 0.8f, d.z) * Mathf.Max(0.35f, r);
                    reach = Mathf.Max(reach, v[i].magnitude);
                }
                for (int i = 0; i < v.Length; i++) v[i] /= reach; // radius ~1, as the ball
                var mesh = new Mesh { name = $"FxClump{m}" };
                mesh.vertices = v;
                mesh.triangles = tris;
                var colors = new Color[v.Length];
                for (int i = 0; i < colors.Length; i++) colors[i] = Color.white;
                mesh.colors = colors;
                mesh.RecalculateNormals();
                mesh.RecalculateBounds();
                meshes[m] = mesh;
            }
            return meshes;
        }
    }
}
