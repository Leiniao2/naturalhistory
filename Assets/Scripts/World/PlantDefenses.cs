using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace NaturalHistory.World
{
    // --- plant_defenses.json: the tags of a plant beside its poison (spines, silica, calcium, acid, stinging) ---

    [Serializable]
    public class PlantDefenseKind
    {
        public string kind;     // "spines", "silica", "calcium", "acid", "stinging"
        public string defense;  // the defense type of damage_types.json it is (an animal with it has the same), or empty
        public string attack;   // the attack type of damage_types.json it hits with, or empty
        public string description;
    }

    [Serializable]
    public class PlantDefense
    {
        public string id;     // a plant of plants.json
        public string kind;   // one of the kinds
        public string basis;  // "known" or "inferred" (a fossil in a lineage that all has it)
        public string note;   // the evidence, for the tools
    }

    [Serializable]
    public class PlantDefenseFile
    {
        public List<PlantDefenseKind> kinds = new();
        public List<PlantDefense> plants = new();
    }

    // What keeps a plant from being eaten, as tags the same attribute list as animals' (DamageTypes):
    // "toxic" (PlantToxins), and the file's spines, silica, calcium, acid and stinging. A species
    // feeding on a plant with a tag can be asked to cope with it (Progression/TreeTasks) and its
    // body looked at against it. A plant not in the files has none. tools/foodweb/plant_defenses.py
    // checks the file.
    public static class PlantDefenses
    {
        public const string Toxic = "toxic";

        private static Dictionary<string, HashSet<string>> tags;
        private static Dictionary<string, PlantDefenseKind> kinds;

        private static void Load()
        {
            if (tags != null) return;
            tags = new Dictionary<string, HashSet<string>>();
            kinds = new Dictionary<string, PlantDefenseKind>();
            var asset = Resources.Load<TextAsset>("Data/plant_defenses");
            var file = asset != null ? JsonUtility.FromJson<PlantDefenseFile>(asset.text) : null;
            if (file == null) return;
            foreach (var k in file.kinds ?? new List<PlantDefenseKind>())
                if (!string.IsNullOrEmpty(k?.kind)) kinds[k.kind] = k;
            foreach (var p in file.plants ?? new List<PlantDefense>())
            {
                if (string.IsNullOrEmpty(p?.id) || !kinds.ContainsKey(p.kind ?? "")) continue;
                if (!tags.TryGetValue(p.id, out var set)) tags[p.id] = set = new HashSet<string>();
                set.Add(p.kind);
            }
        }

        // Whether the plant has the tag ("toxic", or a kind of the file)
        public static bool Has(PlantDefinition plant, string kind)
        {
            if (plant == null || string.IsNullOrEmpty(kind)) return false;
            if (kind == Toxic) return PlantToxins.IsToxic(plant);
            Load();
            return tags.TryGetValue(plant.id, out var set) && set.Contains(kind);
        }

        // All its tags, "toxic" first
        public static IEnumerable<string> Of(PlantDefinition plant)
        {
            if (plant == null) yield break;
            if (PlantToxins.IsToxic(plant)) yield return Toxic;
            Load();
            if (tags.TryGetValue(plant.id, out var set))
                foreach (var k in kinds.Keys.Where(set.Contains)) yield return k;
        }

        // The defense type of damage_types.json a tag is (null if it is an attack, or unknown)
        public static string DefenseType(string kind)
        {
            if (kind == Toxic) return "toxic";
            Load();
            return kinds.TryGetValue(kind ?? "", out var k) && !string.IsNullOrEmpty(k.defense) ? k.defense : null;
        }

        // The attack type of damage_types.json a plant with the tag hits an eater with (null if none)
        public static string AttackType(string kind)
        {
            if (kind == Toxic) return "poison";
            Load();
            return kinds.TryGetValue(kind ?? "", out var k) && !string.IsNullOrEmpty(k.attack) ? k.attack : null;
        }
    }
}
