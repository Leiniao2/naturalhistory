using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.World
{
    // The ground on a mountain tile's slopes: its animals live there, in the surface layer, so they
    // stand on the massif (and a volcano's cone or a saddle) rather than the tile's flat face under it
    // (GroundHeight, slopes: true). The top of the tile's feature meshes is sampled once per tile
    // into a small height grid, dropped when the features are rebuilt.
    public partial class HexGrid
    {
        private const int SlopeGrid = 33; // samples across the tile, per side
        private readonly Dictionary<HexCell, float[]> slopeTops = new();

        // Local Y, in `cell`'s space, of the mountain's surface over a point given from its centre;
        // NaN where no rock covers it
        private float MountainTop(HexCell cell, Vector2 p)
        {
            var top = SlopeTops(cell);
            float extent = SlopeExtent;
            float fx = (p.x / extent * 0.5f + 0.5f) * (SlopeGrid - 1), fz = (p.y / extent * 0.5f + 0.5f) * (SlopeGrid - 1);
            if (fx < 0f || fz < 0f || fx > SlopeGrid - 1 || fz > SlopeGrid - 1) return float.NaN;
            int x0 = Mathf.Min((int)fx, SlopeGrid - 2), z0 = Mathf.Min((int)fz, SlopeGrid - 2);
            float tx = fx - x0, tz = fz - z0;
            float a = top[z0 * SlopeGrid + x0], b = top[z0 * SlopeGrid + x0 + 1];
            float c = top[(z0 + 1) * SlopeGrid + x0], d = top[(z0 + 1) * SlopeGrid + x0 + 1];
            if (float.IsNaN(a) || float.IsNaN(b) || float.IsNaN(c) || float.IsNaN(d)) // at the massif's edge: the nearest sample
                return top[Mathf.RoundToInt(fz) * SlopeGrid + Mathf.RoundToInt(fx)];
            return Mathf.Lerp(Mathf.Lerp(a, b, tx), Mathf.Lerp(c, d, tx), tz);
        }

        private float SlopeExtent => cellSize * TileRadius * 1.05f;

        private float[] SlopeTops(HexCell cell)
        {
            if (slopeTops.TryGetValue(cell, out var top)) return top;
            top = new float[SlopeGrid * SlopeGrid];
            for (int i = 0; i < top.Length; i++) top[i] = float.NaN;
            float extent = SlopeExtent, step = 2f * extent / (SlopeGrid - 1);
            foreach (var go in featureObjects)
            {
                if (go == null || go.transform.parent != cell.transform) continue;
                var mesh = go.GetComponent<MeshFilter>()?.sharedMesh;
                if (mesh == null) continue;
                var toCell = Matrix4x4.TRS(go.transform.localPosition, go.transform.localRotation, go.transform.localScale);
                var verts = mesh.vertices;
                for (int v = 0; v < verts.Length; v++) verts[v] = toCell.MultiplyPoint3x4(verts[v]);
                var tris = mesh.triangles;
                for (int t = 0; t < tris.Length; t += 3)
                {
                    Vector3 v0 = verts[tris[t]], v1 = verts[tris[t + 1]], v2 = verts[tris[t + 2]];
                    float area = (v1.x - v0.x) * (v2.z - v0.z) - (v2.x - v0.x) * (v1.z - v0.z);
                    if (Mathf.Abs(area) < 1e-9f) continue; // edge-on (a cliff face): its neighbours cover it
                    int xa = Mathf.Max(0, Mathf.CeilToInt((Mathf.Min(v0.x, Mathf.Min(v1.x, v2.x)) + extent) / step));
                    int xb = Mathf.Min(SlopeGrid - 1, Mathf.FloorToInt((Mathf.Max(v0.x, Mathf.Max(v1.x, v2.x)) + extent) / step));
                    int za = Mathf.Max(0, Mathf.CeilToInt((Mathf.Min(v0.z, Mathf.Min(v1.z, v2.z)) + extent) / step));
                    int zb = Mathf.Min(SlopeGrid - 1, Mathf.FloorToInt((Mathf.Max(v0.z, Mathf.Max(v1.z, v2.z)) + extent) / step));
                    for (int z = za; z <= zb; z++)
                    for (int x = xa; x <= xb; x++)
                    {
                        float px = x * step - extent, pz = z * step - extent;
                        float w1 = ((px - v0.x) * (v2.z - v0.z) - (v2.x - v0.x) * (pz - v0.z)) / area;
                        float w2 = ((v1.x - v0.x) * (pz - v0.z) - (px - v0.x) * (v1.z - v0.z)) / area;
                        if (w1 < -1e-4f || w2 < -1e-4f || w1 + w2 > 1f + 1e-4f) continue;
                        float y = v0.y + w1 * (v1.y - v0.y) + w2 * (v2.y - v0.y);
                        int k = z * SlopeGrid + x;
                        if (float.IsNaN(top[k]) || y > top[k]) top[k] = y;
                    }
                }
            }
            top = Despike(top);
            slopeTops[cell] = top;
            return top;
        }

        // The massif mesh carries its trees and boulders too: each covers a sample or two, so the
        // median of every sample's 3×3 block keeps the slope and drops them
        private static float[] Despike(float[] top)
        {
            var smooth = new float[top.Length];
            var block = new List<float>(9);
            for (int z = 0; z < SlopeGrid; z++)
            for (int x = 0; x < SlopeGrid; x++)
            {
                int k = z * SlopeGrid + x;
                smooth[k] = top[k];
                if (float.IsNaN(top[k])) continue;
                block.Clear();
                for (int dz = -1; dz <= 1; dz++)
                for (int dx = -1; dx <= 1; dx++)
                {
                    int xx = x + dx, zz = z + dz;
                    if (xx < 0 || zz < 0 || xx >= SlopeGrid || zz >= SlopeGrid || float.IsNaN(top[zz * SlopeGrid + xx])) continue;
                    block.Add(top[zz * SlopeGrid + xx]);
                }
                block.Sort();
                smooth[k] = block[block.Count / 2];
            }
            return smooth;
        }
    }
}
