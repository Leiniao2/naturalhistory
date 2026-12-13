using System.IO;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEditor;

namespace NaturalHistory.EditorTools
{
    // For the period-models skill: a file Temp/nh_keyspecies.request makes the editor (playing or
    // not) write Temp/nh_keyspecies.tsv, the tree's key species (EvolutionData.KeySpecies: the first
    // of each major group, the landmarks, the first of each tree tile) with the period each first
    // appears in and its model, oldest first: id, firstAge, lastAge, model, commonName, clade.
    [InitializeOnLoad]
    public static class KeySpeciesListOnRequest
    {
        private const string Request = "Temp/nh_keyspecies.request";

        static KeySpeciesListOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request)) return;
            File.Delete(Request);
            try
            {
                if (GameDataLoader.Species == null) GameDataLoader.Initialize();
                var rows = EvolutionData.KeySpecies
                    .Select(GameDataLoader.GetSpecies)
                    .Where(d => d != null)
                    .OrderBy(d => System.Enum.TryParse(d.firstAge, true, out GeologicalAge a) ? (int)a : 99)
                    .ThenBy(d => d.id)
                    .Select(d => string.Join("\t", d.id, d.firstAge, d.lastAge, d.model ?? "", d.commonName ?? "",
                                             EvolutionData.KeyClade(d.id) ?? "landmark"));
                File.WriteAllLines("Temp/nh_keyspecies.tsv", rows);
            }
            catch (System.Exception e) { File.WriteAllText("Temp/nh_keyspecies.tsv", "ERROR\t" + e); }
        }
    }
}
