using System;
using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // --- plant_toxins.json: which plants defend themselves with a poison, and which ---

    [Serializable]
    public class PlantToxin
    {
        public string id;     // a plant of plants.json
        public string toxin;  // its main defensive compound: "cycasin", "cardenolides"… (Loc.T: its name)
        public string basis;  // "known" (the species or its uniformly toxic genus) or "inferred" (a fossil in a lineage that all makes it)
        public string note;   // the evidence, for the tools
    }

    [Serializable]
    public class PlantToxinFile
    {
        public List<PlantToxin> plants = new();
    }

    // The plants that are poisonous to eat (cycads' cycasin, milkweeds' cardenolides, bracken's
    // ptaquiloside, toxic cyanobacteria's microcystins...): a plant eater that feeds on one acquires
    // the items for coping with it (Progression/TreeTasks "toxic"). A plant not in the file isn't.
    // tools/foodweb/plant_toxins.py checks the file.
    public static class PlantToxins
    {
        private static Dictionary<string, string> toxins;

        private static void Load()
        {
            if (toxins != null) return;
            toxins = new Dictionary<string, string>();
            var asset = Resources.Load<TextAsset>("Data/plant_toxins");
            var file = asset != null ? JsonUtility.FromJson<PlantToxinFile>(asset.text) : null;
            if (file?.plants == null) return;
            foreach (var p in file.plants)
                if (!string.IsNullOrEmpty(p?.id) && !string.IsNullOrEmpty(p.toxin)) toxins[p.id] = p.toxin;
        }

        // Its poison, or null if it has none
        public static string Of(PlantDefinition plant)
        {
            Load();
            return plant != null && toxins.TryGetValue(plant.id, out var t) ? t : null;
        }

        public static bool IsToxic(PlantDefinition plant) => Of(plant) != null;
    }
}
