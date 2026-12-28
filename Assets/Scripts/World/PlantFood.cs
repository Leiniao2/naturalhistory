using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // --- plant_food.json: which plants each plant eater eats ---

    [Serializable]
    public class PlantFoodKind
    {
        public string kind;                      // "algae", "grasses"… (Loc.T: its name)
        public List<string> groups = new();      // the plant groups of plants.json it covers
    }

    [Serializable]
    public class PlantFoodEats
    {
        public string id;                        // a herbivore or omnivore of species.json
        public List<string> kinds = new();       // the kinds of plants it eats
    }

    [Serializable]
    public class PlantFoodFile
    {
        public List<PlantFoodKind> kinds = new();
        public List<PlantFoodEats> eats = new();
    }

    // The plant groups (plants.json "group") come in a dozen kinds (microbial mats, algae, mosses,
    // ferns, grasses…), and each herbivore and omnivore eats some of them, judged by species. A
    // plant eater has food where a plant of one of its kinds grows on its tile or next to it
    // (FoodWeb.HasFood): on the ground or in the canopy (HexCell.Plants) or on the sea or lake
    // floor below (HexCell.UnderPlants). A species the file doesn't list eats any plant.
    // tools/foodweb/plant_food.py checks the file.
    public static class PlantFood
    {
        private static Dictionary<string, string> kindOfGroup;
        private static Dictionary<string, List<string>> eats;

        private static void Load()
        {
            if (kindOfGroup != null) return;
            kindOfGroup = new Dictionary<string, string>();
            eats = new Dictionary<string, List<string>>();
            var asset = Resources.Load<TextAsset>("Data/plant_food");
            var file = asset != null ? JsonUtility.FromJson<PlantFoodFile>(asset.text) : null;
            if (file == null) return;
            foreach (var k in file.kinds)
                if (k?.groups != null) foreach (var g in k.groups) kindOfGroup[g] = k.kind;
            foreach (var e in file.eats)
                if (!string.IsNullOrEmpty(e?.id) && e.kinds != null) eats[e.id] = e.kinds;
        }

        // The kinds of plants `def` eats (null: any)
        public static List<string> Kinds(SpeciesDefinition def)
        {
            Load();
            return def != null && eats.TryGetValue(def.id, out var k) ? k : null;
        }

        // Whether `def` eats `plant`
        public static bool Eats(SpeciesDefinition def, PlantDefinition plant)
        {
            if (plant == null) return false;
            var kinds = Kinds(def);
            return kinds == null || (kindOfGroup.TryGetValue(plant.group ?? "", out var kind) && kinds.Contains(kind));
        }

        // A plant `def` eats on `cell` itself
        public static bool On(SpeciesDefinition def, HexCell cell)
        {
            if (def == null || cell == null) return false;
            foreach (var p in cell.Plants) if (Eats(def, p)) return true;
            foreach (var p in cell.UnderPlants) if (Eats(def, p)) return true;
            return false;
        }

        // ... on `cell` or one of the six around it
        public static bool Near(SpeciesDefinition def, HexCell cell)
        {
            if (On(def, cell)) return true;
            var grid = HexGrid.Instance;
            if (grid == null || cell == null) return false;
            foreach (var n in grid.GetNeighbors(cell)) if (On(def, n)) return true;
            return false;
        }

        // "algae, seagrass" for the animal card and the Encyclopedia
        public static string Describe(SpeciesDefinition def)
        {
            var kinds = Kinds(def);
            return kinds is { Count: > 0 } ? string.Join(", ", kinds.Select(Loc.T)) : Loc.T("plants");
        }
    }
}
