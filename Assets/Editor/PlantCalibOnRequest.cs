using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.World;
using UnityEditor;

namespace NaturalHistory.EditorTools
{
    // Calibration aid for the plant size rescale: a file Temp/nh_plantcalib.request lists plant ids
    // (plants.json), one per line, and the editor measures each one's canonical bounding reach and
    // height (MapFeatureMeshes.MeasureCanonicalSpan, PlantCalibration.cs), writing
    // id,layer,form,shape,reach,height to Temp/nh_plantcalib/report.csv.
    [InitializeOnLoad]
    public static class PlantCalibOnRequest
    {
        private const string Request = "Temp/nh_plantcalib.request", Out = "Temp/nh_plantcalib";

        static PlantCalibOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request) || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var ids = File.ReadAllLines(Request).Select(l => l.Trim()).Where(l => l.Length > 0 && !l.StartsWith("#")).ToList();
            File.Delete(Request);
            Directory.CreateDirectory(Out);
            var rows = new List<string> { "id,layer,form,shape,reach,height" };
            foreach (var id in ids)
            {
                var plant = PlantCatalog.All.FirstOrDefault(p => p.id == id);
                if (plant == null) { rows.Add($"{id},,,,missing,"); continue; }
                try
                {
                    var (reach, height) = MapFeatureMeshes.MeasureCanonicalSpan(plant, 12345);
                    rows.Add($"{id},{plant.layer},{plant.form},{plant.shape},{reach:0.0000},{height:0.0000}");
                }
                catch (System.Exception e) { rows.Add($"{id},{plant.layer},{plant.form},{plant.shape},ERROR,{e.Message.Replace(',', ';').Replace('\n', ' ')}"); }
            }
            File.WriteAllLines($"{Out}/report.csv", rows);
        }
    }
}
