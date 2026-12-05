using System.IO;
using System.Linq;
using System.Text;
using NaturalHistory.Data;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Lists what LimbMeshes finds on every species model it marks: how many vertices move as
    // legs and as antennae, for checking the models after they change (a model listed with no
    // legs glides rigidly). Writes Temp/nh_limbs.txt. Natural History > Report Crawler Legs, or a
    // file Temp/nh_limbs.request (any content).
    [InitializeOnLoad]
    public static class LimbReport
    {
        private const string Request = "Temp/nh_limbs.request";
        private const string Report  = "Temp/nh_limbs.txt";

        static LimbReport() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request)) return;
            File.Delete(Request);
            try { Run(); }
            catch (System.Exception e) { File.WriteAllText(Report, e.ToString()); }
        }

        [MenuItem("Natural History/Report Crawler Legs")]
        public static void Run()
        {
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();
            var sb = new StringBuilder();
            int rigid = 0, total = 0;
            foreach (var def in GameDataLoader.Species.OrderBy(d => d.group).ThenBy(d => d.id))
            {
                var go = Resources.Load<GameObject>(def.model);
                var source = go != null ? go.GetComponentInChildren<MeshFilter>()?.sharedMesh : null;
                if (source == null) continue;
                if (!SpeciesColonies.Crawls(def)) continue;
                var mesh = LimbMeshes.For(source, SpeciesColonies.FusedLegs(def));
                total++;
                int legs = 0, antennae = 0;
                if (LimbMeshes.Crawls(mesh))
                {
                    var uv = new System.Collections.Generic.List<Vector4>();
                    mesh.GetUVs(3, uv);
                    legs = uv.Count(u => u.y > 1.5f && u.z > 0.001f);
                    antennae = uv.Count(u => u.y > 0.5f && u.y < 1.5f && u.z > 0.001f);
                }
                else rigid++;
                sb.AppendLine($"{def.id,-34} {def.group,-18} {source.vertexCount,6} verts  legs {legs,5}  antennae {antennae,5}{(legs + antennae == 0 ? "  (rigid)" : "")}");
            }
            File.WriteAllText(Report, $"Crawler legs: {total} species, {rigid} with nothing found\n" + sb);
            Debug.Log($"[LimbReport] {total} crawler species, {rigid} without legs found; see {Report}");
        }
    }
}
