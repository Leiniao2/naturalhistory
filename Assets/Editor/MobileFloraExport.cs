using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using NaturalHistory.Core;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // The mobile game's plants and ground cover (tools/mobile/ASSETS.md), run in batch mode:
    //   Unity -batchmode -quit -nographics -projectPath . -executeMethod NaturalHistory.EditorTools.MobileFloraExport.Run -floraOut DIR
    // For every period and every terrain kind the mobile board uses, two variants of a whole tile of
    // cover, built by the map's own flora builders with the period's commonest plants (as the
    // encyclopedia's ground pictures pick them): forests for rainforest, plant cover for the other
    // land, the period's bare-ground details where no plant fits, reefs at sea, a massif on mountains.
    // Writes DIR/<age>_<Kind>_<variant>.nhm; kinds with nothing on them are skipped.
    public static class MobileFloraExport
    {
        static readonly TerrainKind[] Kinds =
        {
            TerrainKind.SaltWater, TerrainKind.FreshWater, TerrainKind.Plain, TerrainKind.Wetland, TerrainKind.Rainforest,
            TerrainKind.Savanna, TerrainKind.Steppe, TerrainKind.Hill, TerrainKind.Desert, TerrainKind.Tundra, TerrainKind.Mountain,
        };
        const int Variants = 2;

        public static void Run()
        {
            var args = Environment.GetCommandLineArgs();
            int at = Array.IndexOf(args, "-floraOut");
            string dir = at >= 0 && at + 1 < args.Length ? args[at + 1] : "MobileFlora";
            Directory.CreateDirectory(dir);
            int written = 0;
            foreach (GeologicalAge age in Enum.GetValues(typeof(GeologicalAge)))
                foreach (var kind in Kinds)
                    for (int v = 0; v < Variants; v++)
                    {
                        var rng = new System.Random($"{age}|{kind}|{v}".GetHashCode() & 0x7fffffff);
                        Mesh mesh;
                        try { mesh = Build(rng, age, kind, v); }
                        catch (Exception e) { Debug.LogWarning($"[MobileFlora] {age} {kind} {v}: {e.Message}"); continue; }
                        if (mesh == null || mesh.vertexCount == 0) continue;
                        Write(mesh, Path.Combine(dir, $"{(int)age}_{kind}_{v}.nhm"));
                        Debug.Log($"[MobileFlora] {age} {kind} {v}: {mesh.vertexCount}v {mesh.triangles.Length / 3}t");
                        written++;
                    }
            Debug.Log($"[MobileFlora] wrote {written} tiles to {dir}");
        }

        static List<PlantDefinition> Typical(GeologicalAge age, Func<PlantDefinition, bool> which) =>
            PlantCatalog.AliveIn(age).Where(which).OrderBy(p => p.rarity).ThenBy(p => p.id, StringComparer.Ordinal).ToList();

        static Mesh Build(System.Random rng, GeologicalAge age, TerrainKind kind, int v)
        {
            string k = kind.ToString();
            switch (kind)
            {
                case TerrainKind.FreshWater: return null;
                case TerrainKind.SaltWater: return v == 0 ? MapFeatureMeshes.CreateEraReef(rng, 1f, age) : null;
                case TerrainKind.Mountain:
                    // the encyclopedia's lone massif (private there)
                    var massif = typeof(NaturalHistory.UI.EncyclopediaPictures).GetMethod("Massif", BindingFlags.NonPublic | BindingFlags.Static);
                    return massif?.Invoke(null, new object[] { rng, v == 1 }) as Mesh;
            }
            MapFeatureMeshes.SetAgeBoost(age);
            try
            {
                if (kind == TerrainKind.Rainforest)
                {
                    var trees = Typical(age, p => p.IsCanopy && (p.terrains.Contains(k) || p.forests.Contains("Jungle")));
                    if (trees.Count > 0)
                    {
                        var under = Typical(age, p => p.layer == "ground" && p.terrains.Contains(k)).FirstOrDefault();
                        return MapFeatureMeshes.CreatePlantStand(rng, 1f, trees[v % trees.Count], trees.ElementAtOrDefault(v + 1), under);
                    }
                }
                var plants = Typical(age, p => p.layer == "ground" && p.terrains.Contains(k));
                if (plants.Count > 0)
                    return MapFeatureMeshes.CreatePlantGround(rng, 1f, plants[v % plants.Count], plants.ElementAtOrDefault(v + 1), kind, null, sparse: kind is TerrainKind.Desert or TerrainKind.Tundra);
                return MapFeatureMeshes.CreateEraDetail(rng, 1f, kind, age);
            }
            finally { MapFeatureMeshes.SetAgeBoost(GeologicalAge.Quaternary); }
        }

        // .nhm: Unity is left-handed, the apps right-handed, so x is mirrored (which also turns
        // Unity's clockwise front faces counter-clockwise). One colour per triangle: its corners' mean.
        static void Write(Mesh mesh, string path)
        {
            var verts = mesh.vertices;
            var cols = mesh.colors;
            var tris = mesh.triangles;
            for (int i = 0; i < verts.Length; i++) verts[i].x = -verts[i].x;
            var min = verts[0]; var max = verts[0];
            foreach (var p in verts) { min = Vector3.Min(min, p); max = Vector3.Max(max, p); }
            var size = Vector3.Max(max - min, Vector3.one * 1e-6f);
            bool wide = verts.Length > 65535;
            using var w = new BinaryWriter(File.Create(path));
            w.Write(new[] { (byte)'N', (byte)'H', (byte)'M', (byte)'1' });
            w.Write((uint)verts.Length); w.Write((uint)(tris.Length / 3));
            w.Write(min.x); w.Write(min.y); w.Write(min.z);
            w.Write(size.x); w.Write(size.y); w.Write(size.z);
            foreach (var p in verts)
            {
                w.Write((ushort)Mathf.RoundToInt((p.x - min.x) / size.x * 65535f));
                w.Write((ushort)Mathf.RoundToInt((p.y - min.y) / size.y * 65535f));
                w.Write((ushort)Mathf.RoundToInt((p.z - min.z) / size.z * 65535f));
            }
            foreach (int t in tris) { if (wide) w.Write((uint)t); else w.Write((ushort)t); }
            for (int t = 0; t < tris.Length; t += 3)
            {
                Color c = cols.Length == verts.Length ? (cols[tris[t]] + cols[tris[t + 1]] + cols[tris[t + 2]]) / 3f : new Color(0.4f, 0.55f, 0.3f);
                w.Write((byte)Mathf.RoundToInt(Mathf.Clamp01(c.r) * 255f));
                w.Write((byte)Mathf.RoundToInt(Mathf.Clamp01(c.g) * 255f));
                w.Write((byte)Mathf.RoundToInt(Mathf.Clamp01(c.b) * 255f));
            }
        }
    }
}
