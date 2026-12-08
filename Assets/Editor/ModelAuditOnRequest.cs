using System.Globalization;
using System.IO;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Debugging aid: a file Temp/nh_models.request makes the editor (playing or not) load every
    // species' map model the way SpeciesColonies does (the first MeshFilter under the model) and
    // write Temp/nh_models.tsv: per species its model, style, how it loads (missing, no mesh, empty,
    // skinned only), its vertices and bounds, its map size in its first period (MemberSpan) and how
    // tall and wide that draws it, so models that show as an empty tile can be found.
    [InitializeOnLoad]
    public static class ModelAuditOnRequest
    {
        private const string Request = "Temp/nh_models.request";

        static ModelAuditOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request)) return;
            File.Delete(Request);
            try { Audit(); }
            catch (System.Exception e) { File.WriteAllText("Temp/nh_models.tsv", e.ToString()); }
        }

        private static void Audit()
        {
            if (GameDataLoader.Species == null) GameDataLoader.Initialize();
            var inv = CultureInfo.InvariantCulture;
            using var w = new StringWriter();
            w.WriteLine("id\tmodel\tstyle\tseabed\tstatus\tverts\tsizeX\tsizeY\tsizeZ\tspan\tdrawnHeight\tdrawnWidth\tage");
            foreach (var def in GameDataLoader.Species.Where(d => !string.IsNullOrEmpty(d.model)))
            {
                var go = Resources.Load<GameObject>(def.model);
                var mesh = go != null ? go.GetComponentInChildren<MeshFilter>()?.sharedMesh : null;
                string status = go == null ? "missing"
                              : mesh == null ? (go.GetComponentInChildren<SkinnedMeshRenderer>() != null ? "skinned-only" : "no-mesh")
                              : mesh.vertexCount == 0 ? "empty" : "ok";
                if (!System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style)) style = ColonyStyle.Drift;
                if (!System.Enum.TryParse(def.firstAge, true, out GeologicalAge age)) age = GeologicalAge.Quaternary;
                string row = $"{def.id}\t{def.model}\t{style}\t{Niches.OnSeabed(def)}\t{status}";
                if (mesh != null && mesh.vertexCount > 0)
                {
                    var s = mesh.bounds.size;
                    int count = 1;
                    float span = SpeciesColonies.MemberSpan(def, mesh, style, age, ref count);
                    bool anyAxis = style is ColonyStyle.Drift or ColonyStyle.Swarm;
                    float meshSpan = Mathf.Max(anyAxis ? Mathf.Max(s.x, s.y, s.z) : Mathf.Max(s.x, s.z), 1e-6f);
                    float k = span / meshSpan;
                    row += string.Format(inv, "\t{0}\t{1:0.###}\t{2:0.###}\t{3:0.###}\t{4:0.###}\t{5:0.####}\t{6:0.####}\t{7}",
                                         mesh.vertexCount, s.x, s.y, s.z, span, s.y * k, Mathf.Max(s.x, s.z) * k, age);
                }
                w.WriteLine(row);
            }
            File.WriteAllText("Temp/nh_models.tsv", w.ToString());
        }
    }
}
