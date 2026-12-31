using System;
using System.IO;
using System.Linq;
using System.Globalization;
using UnityEngine;
using NaturalHistory.World;

public static class Harness
{
    static void WritePly(Mesh m, string path, Vector3 offset)
    {
        var ci = CultureInfo.InvariantCulture;
        using var w = new StreamWriter(path);
        w.WriteLine("ply\nformat ascii 1.0");
        w.WriteLine($"element vertex {m.V.Count}\nproperty float x\nproperty float y\nproperty float z\nproperty float nx\nproperty float ny\nproperty float nz\nproperty uchar red\nproperty uchar green\nproperty uchar blue");
        w.WriteLine($"element face {m.T.Count / 3}\nproperty list uchar int vertex_indices\nend_header");
        for (int i = 0; i < m.V.Count; i++)
        {
            var v = m.V[i] + offset; var n = i < m.N.Count ? m.N[i] : Vector3.up; var c = i < m.C.Count ? m.C[i] : Color.white;
            int B(float f) => Math.Clamp((int)(Math.Pow(Math.Clamp(f, 0, 1), 1.0) * 255), 0, 255);
            // Unity is left-handed y-up: write (x, z, y) for Blender's z-up, which also flips handedness
            w.WriteLine(string.Format(ci, "{0} {1} {2} {3} {4} {5} {6} {7} {8}", v.x, v.z, v.y, n.x, n.z, n.y, B(c.r), B(c.g), B(c.b)));
        }
        for (int t = 0; t < m.T.Count; t += 3) w.WriteLine($"3 {m.T[t]} {m.T[t + 2]} {m.T[t + 1]}");
    }

    public static void Main(string[] a)
    {
        Resources.Root = Environment.GetEnvironmentVariable("NH_RESOURCES") ?? Path.GetFullPath("Assets/Resources");
        string mode = a[0], outPath = a[a.Length - 1];
        int seed = a.Length > 3 && int.TryParse(a[2], out var s) ? s : 1;
        var P = PlantCatalog.All.ToDictionary(p => p.id);
        foreach (var o in (Environment.GetEnvironmentVariable("SHAPES") ?? "").Split(",", StringSplitOptions.RemoveEmptyEntries)) { var kv = o.Split(":"); P[kv[0]].shape = kv[1]; }
        Mesh mesh = null;
        switch (mode)
        {
            case "specimen":
            {
                // several individuals side by side
                var all = new Mesh();
                int n = a.Length > 4 ? int.Parse(a[3]) : 3;
                float x = 0;
                for (int k = 0; k < n; k++)
                {
                    var m = MapFeatureMeshes.CreateSpecimen(P[a[1]], new System.Random(seed + k));
                    m.RecalculateBounds();
                    float w = m.bounds.size.x;
                    int baseIdx = all.V.Count;
                    var off = new Vector3(x + w * 0.5f - m.bounds.center.x, 0, 0);
                    all.V.AddRange(m.V.Select(v => v + off)); all.N.AddRange(m.N); all.C.AddRange(m.C);
                    all.T.AddRange(m.T.Select(t => t + baseIdx));
                    x += w * 1.02f;
                }
                mesh = all;
                break;
            }
            case "stand":
            {
                string[] ids = a[1].Split(',');
                var canopy = P[ids[0]];
                var climber = ids.Length > 1 && ids[1] != "" ? P[ids[1]] : null;
                var under = ids.Length > 2 && ids[2] != "" ? P[ids[2]] : null;
                MapFeatureMeshes.SetAgeBoost(canopy.First > NaturalHistory.Core.GeologicalAge.Jurassic ? canopy.First : NaturalHistory.Core.GeologicalAge.Neogene);
                mesh = MapFeatureMeshes.CreatePlantStand(new System.Random(seed), 1f, canopy, null, under, null, climber);
                break;
            }
            case "ground":
            {
                var p = P[a[1]];
                MapFeatureMeshes.SetAgeBoost(p.First);
                mesh = MapFeatureMeshes.CreatePlantGround(new System.Random(seed), 1f, p, null, TerrainKind.Desert, null, false, null);
                break;
            }
            case "host":
            {
                string[] ids = a[1].Split(",");
                var all = new Mesh(); float x = 0;
                for (int k = 0; k < 2; k++)
                {
                    var m = MapFeatureMeshes.HarnessHost(P[ids[0]], ids.Length > 1 ? P[ids[1]] : null, new System.Random(seed + k));
                    m.RecalculateBounds(); int bi = all.V.Count; var off = new Vector3(x + m.bounds.size.x * 0.5f - m.bounds.center.x, 0, 0);
                    all.V.AddRange(m.V.Select(v => v + off)); all.N.AddRange(m.N); all.C.AddRange(m.C); all.T.AddRange(m.T.Select(t => t + bi)); x += m.bounds.size.x * 1.05f;
                }
                mesh = all; break;
            }
            case "under":
            {
                var p = P[a[1]];
                MapFeatureMeshes.SetAgeBoost(p.First);
                var kind = p.terrains.Contains("Seabed") ? UnderKind.Seabed : p.terrains.Contains("Lakebed") ? UnderKind.Lakebed : UnderKind.Rock;
                mesh = MapFeatureMeshes.CreateUnderDetail(new System.Random(seed), 1f, kind, p, null);
                break;
            }
            case "feature":
            {
                // a landform tile (LandformMeshes.cs), exactly as EncyclopediaPictures.Feature calls
                // it, on flat ground: Yardang, Danxia, Mesa/Canyon forms, SaltLake, WhiteCliffs...
                float Flat(Vector2 _) => 0f;
                mesh = a[1] switch
                {
                    "yardang"      => MapFeatureMeshes.CreateYardang(new System.Random(seed), 1f, Flat),
                    "danxia"       => MapFeatureMeshes.CreateDanxia(new System.Random(seed), 1f, Flat),
                    "saltlake"     => MapFeatureMeshes.CreateSaltLake(new System.Random(seed), 1f, false, Flat),
                    "pinksaltlake" => MapFeatureMeshes.CreateSaltLake(new System.Random(seed), 1f, true, Flat),
                    "glacial"      => MapFeatureMeshes.CreateGlacial(new System.Random(seed), 1f, Flat),
                    var k when k.StartsWith("camp_") => MapFeatureMeshes.CreateCamp(new System.Random(seed), 1f,
                        Enum.Parse<CampStyle>(k.Substring(5).Split('-')[0], true),
                        k.Contains("-meat") ? CampFood.Meat : k.Contains("-sea") ? CampFood.Algae : k.Contains("-both") ? CampFood.Both : CampFood.Plants, true, k.Contains("-sea")),
                    var k when k.StartsWith("food_") => MapFeatureMeshes.CreateCampFood(new System.Random(seed), 1f,
                        k.Contains("meat") ? CampFood.Meat : k.Contains("sea") ? CampFood.Both : CampFood.Plants, k.Contains("sea")),
                    "sinkhole"     => MapFeatureMeshes.CreateKarst(new System.Random(seed), 1f, Flat, false, 0.8f, TerrainKind.Plain, MapFeatureMeshes.KarstForm.Sinkhole),
                    "karst"        => MapFeatureMeshes.CreateKarst(new System.Random(seed), 1f, Flat, false, 0.8f),
                    _ => throw new ArgumentException($"unknown feature '{a[1]}'"),
                };
                break;
            }
        }
        Console.WriteLine($"{mode} {a[1]}: {mesh.V.Count} verts, {mesh.T.Count / 3} tris");
        WritePly(mesh, outPath, Vector3.zero);
    }
}
namespace NaturalHistory.World
{
    public static partial class MapFeatureMeshes
    {
        // one host tree with the climber on it, for previews
        public static Mesh HarnessHost(PlantDefinition host, PlantDefinition climber, System.Random rng)
        {
            var b = new Builder { Foliage = true };
            smallBlobRadius = 0.09f;
            AddCanopyPlant(b, rng, Vector3.zero, host.size, host);
            { float top = 0, rim = 0; for (int i = 0; i < b.VertexCount; i++) top = Mathf.Max(top, b.Vertex(i).y); for (int i = 0; i < b.VertexCount; i++) { var v = b.Vertex(i); if (v.y > 0.5f * top) rim = Mathf.Max(rim, new Vector2(v.x, v.z).magnitude); } System.Console.WriteLine($"host top {top} rim {rim} size {host.size}"); }
            if (climber != null) AddClimber(b, rng, Vector3.zero, 0, host.size, climber);
            return b.ToMesh("host");
        }
    }
}

namespace NaturalHistory.World
{
    public static partial class MapFeatureMeshes
    {
        // BioworkDens.cs is not in the preview build: UnderFlora's one call to its lathe is drawn as a plain blob here
        static void DenLathe(Builder b, System.Random rng, Vector3 at, (float r, float y, Color c)[] profile, int segs, float jitter, float stretch = 0f, float toward = 0f)
        {
            AddBlob(b, rng, at + Vector3.up * profile[profile.Length - 1].y * 0.5f, profile[0].r, 0.7f, 0, profile[0].c);
        }
    }
}
