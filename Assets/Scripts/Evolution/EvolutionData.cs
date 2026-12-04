using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.Evolution
{
    // --- trait_rules.json: which tree items each species can acquire ---

    [Serializable]
    public class TraitTagRule
    {
        public string group;          // species.json group (in "groups")
        public string item;           // tree node id (in "functions" / "behaviors")
        public List<string> tags;
    }

    // Items a species has from the start, by a tag or group (tools/evolution/rules.py INNATE)
    [Serializable]
    public class InnateRule
    {
        public string key;
        public List<string> functions;
        public List<string> behaviors;
    }

    // … and by a gene it expresses at `min` or more (GENE_INNATE); one: only the first it can have
    [Serializable]
    public class GeneInnateRule
    {
        public string gene;
        public float min;
        public List<string> functions;
        public List<string> behaviors;
        public bool one;
    }

    [Serializable]
    public class TraitRulesFile
    {
        public List<TraitTagRule> groups;
        public List<TraitTagRule> functions;
        public List<TraitTagRule> behaviors;
        public List<InnateRule> innate;
        public List<GeneInnateRule> geneInnate;
    }

    // --- evolution.json: which species evolve into which ---

    [Serializable]
    public class EvolutionLink
    {
        public string from;                 // species id
        public string to;
        public List<string> functions;      // required items of the origin species' Function (morphology) tree
        public List<string> behaviors;      // … and Behavior (ethology) tree
        public List<string> grantFunctions; // acquired automatically on evolving
        public List<string> grantBehaviors;
        public string description;

        public string Key => $"{from}>{to}";
    }

    [Serializable]
    public class EvolutionFile
    {
        public List<EvolutionLink> links;
    }

    // Loads trait_rules.json and evolution.json (Resources/Data) on first use.
    //
    // A species' tags come from its group (e.g. "Theropod dinosaur" → Animal, Vertebrate, Amniote,
    // Reptile, Archosaur, Dinosaur, Theropod). A Function or Behavior item can be acquired by a
    // species that has any of the item's tags; items not listed need "Animal".
    public static class EvolutionData
    {
        private static Dictionary<string, HashSet<string>> groupTags;
        private static Dictionary<string, HashSet<string>> functionTags;
        private static Dictionary<string, HashSet<string>> behaviorTags;
        private static List<EvolutionLink> links;
        private static List<InnateRule> innate;
        private static List<GeneInnateRule> geneInnate;
        private static readonly HashSet<string> Animal = new() { "Animal" };

        public static IReadOnlyList<EvolutionLink> Links { get { Load(); return links; } }

        public static IEnumerable<EvolutionLink> From(string speciesId) => Links.Where(l => l.from == speciesId);
        public static IEnumerable<EvolutionLink> To(string speciesId)   => Links.Where(l => l.to == speciesId);

        public static IReadOnlyCollection<string> TagsOf(SpeciesDefinition species)
        {
            Load();
            return species != null && species.group != null && groupTags.TryGetValue(species.group, out var tags) ? tags : Animal;
        }

        // The major groups (a phylum, class... ) by the trait tag that marks them (trait_rules.json),
        // broadest first: a species with a tag its ancestor lacks starts that group. The Evolution
        // Tree gives each its own card (ZoologyPanel), and a species one starts from is a key species.
        public static readonly (string tag, string name)[] Clades =
        {
            ("Arthropod",     "Phylum Arthropoda"),
            ("Chelicerate",   "Subphylum Chelicerata"),
            ("Myriapod",      "Subphylum Myriapoda"),
            ("Insect",        "Class Insecta"),
            ("Mollusc",       "Phylum Mollusca"),
            ("Cephalopod",    "Class Cephalopoda"),
            ("Chordate",      "Phylum Chordata"),
            ("Vertebrate",    "Subphylum Vertebrata"),
            ("Cartilaginous", "Class Chondrichthyes"),
            ("Bony fish",     "Class Osteichthyes"),
            ("Amphibian",     "Class Amphibia"),
            ("Reptile",       "Class Reptilia"),
            ("Dinosaur",      "Superorder Dinosauria"),
            ("Bird",          "Class Aves"),
            ("Mammal",        "Class Mammalia"),
        };

        // The first major group (index into Clades) `child` belongs to and `parent` doesn't, or -1
        public static int NewClade(string parent, string child)
        {
            var had = TagsOf(GameDataLoader.GetSpecies(parent));
            var has = TagsOf(GameDataLoader.GetSpecies(child));
            for (int i = 0; i < Clades.Length; i++)
                if (has.Contains(Clades[i].tag) && !had.Contains(Clades[i].tag)) return i;
            return -1;
        }

        // The key species of the tree: the first species of each major group (Clades), the one
        // whose descendants make most of the group where several start it. About fifteen in all;
        // any of them can be brought back once its period has begun (EvolutionManager.Reappear).
        private static Dictionary<string, int> keys; // species → its group (index into Clades)
        public static IReadOnlyCollection<string> KeySpecies { get { FindKeys(); return keys.Keys; } }
        public static bool IsKeySpecies(string id) { FindKeys(); return id != null && keys.ContainsKey(id); }

        // The name of the major group a key species starts ("Class Mammalia"), or null
        public static string KeyClade(string id) { FindKeys(); return id != null && keys.TryGetValue(id, out var i) ? Clades[i].name : null; }

        private static void FindKeys()
        {
            if (keys != null) return;
            keys = new Dictionary<string, int>();
            var parent = new Dictionary<string, string>();
            foreach (var l in Links) parent[l.to] = l.from;
            int Descendants(string id)
            {
                var seen = new HashSet<string>();
                var todo = new Stack<string>(new[] { id });
                while (todo.Count > 0)
                    foreach (var l in From(todo.Pop())) if (seen.Add(l.to)) todo.Push(l.to);
                return seen.Count;
            }
            for (int i = 0; i < Clades.Length; i++)
            {
                var tag = Clades[i].tag;
                var first = GameDataLoader.Species
                    .Where(d => d != null && TagsOf(d).Contains(tag) && parent.TryGetValue(d.id, out var p) && !TagsOf(GameDataLoader.GetSpecies(p)).Contains(tag))
                    .OrderByDescending(d => Descendants(d.id)).FirstOrDefault();
                if (first != null && !keys.ContainsKey(first.id)) keys[first.id] = i;
            }
        }

        // Whether `species` can ever acquire `node` (isFunction: Function/morphology tree, else Behavior/ethology).
        public static bool CanAcquire(SpeciesDefinition species, TreeNodeDefinition node, bool isFunction)
        {
            if (species == null || node == null) return true;
            Load();
            var table = isFunction ? functionTags : behaviorTags;
            var needed = table.TryGetValue(node.id, out var t) ? t : Animal;
            var tags = TagsOf(species);
            return needed.Any(tags.Contains);
        }

        // The items the species has from the start (what real members of its clade are known for:
        // trait_rules.json "innate" by its tags and group, and "geneInnate" by its genes), among those
        // it can acquire. Prerequisites, periods, abilities and diet are added by EvolutionManager.
        public static (List<string> functions, List<string> behaviors) Innate(SpeciesDefinition species)
        {
            var f = new List<string>();
            var b = new List<string>();
            if (species == null) return (f, b);
            Load();
            var tags = TagsOf(species);
            foreach (var r in innate ?? new List<InnateRule>())
            {
                if (r.key != species.group && !tags.Contains(r.key)) continue;
                if (r.functions != null) f.AddRange(r.functions);
                if (r.behaviors != null) b.AddRange(r.behaviors);
            }
            foreach (var r in geneInnate ?? new List<GeneInnateRule>())
            {
                float level = species.genes?.FirstOrDefault(g => g.gene == r.gene)?.expression ?? 0f;
                if (level < r.min) continue;
                foreach (var (ids, isFunction, into) in new[] { (r.functions, true, f), (r.behaviors, false, b) })
                {
                    if (ids == null) continue;
                    foreach (var id in ids)
                    {
                        if (!CanHave(species, id, isFunction)) continue;
                        into.Add(id);
                        if (r.one) break;
                    }
                }
            }
            return (f.Distinct().ToList(), b.Distinct().ToList());
        }

        // CanAcquire by item id (only the item's tags matter)
        private static bool CanHave(SpeciesDefinition species, string id, bool isFunction)
        {
            var table = isFunction ? functionTags : behaviorTags;
            var needed = table.TryGetValue(id, out var t) ? t : Animal;
            var tags = TagsOf(species);
            return needed.Any(tags.Contains);
        }

        // Whether a prerequisite holds `species` back: one its body plan can never have doesn't (a
        // sponge grows spicules without a chitin cuticle), so no item it can have is out of reach
        public static bool Blocks(SpeciesDefinition species, TreeNodeDefinition prerequisite, bool isFunction) =>
            prerequisite == null || CanAcquire(species, prerequisite, isFunction);

        private static void Load()
        {
            if (links != null) return;
            groupTags    = new Dictionary<string, HashSet<string>>();
            functionTags = new Dictionary<string, HashSet<string>>();
            behaviorTags = new Dictionary<string, HashSet<string>>();
            links        = new List<EvolutionLink>();

            var rules = Read<TraitRulesFile>("Data/trait_rules");
            if (rules != null)
            {
                Fill(groupTags,    rules.groups,    r => r.group);
                Fill(functionTags, rules.functions, r => r.item);
                Fill(behaviorTags, rules.behaviors, r => r.item);
                innate     = rules.innate ?? new List<InnateRule>();
                geneInnate = rules.geneInnate ?? new List<GeneInnateRule>();
            }

            var evolution = Read<EvolutionFile>("Data/evolution");
            if (evolution?.links != null)
                foreach (var l in evolution.links)
                {
                    if (string.IsNullOrEmpty(l.from) || string.IsNullOrEmpty(l.to)) continue;
                    l.functions      ??= new List<string>();
                    l.behaviors      ??= new List<string>();
                    l.grantFunctions ??= new List<string>();
                    l.grantBehaviors ??= new List<string>();
                    links.Add(l);
                }
            Debug.Log($"[EvolutionData] {links.Count} evolution links, {groupTags.Count} species groups with trait tags");
        }

        private static void Fill(Dictionary<string, HashSet<string>> into, List<TraitTagRule> rules, Func<TraitTagRule, string> key)
        {
            if (rules == null) return;
            foreach (var r in rules)
                if (!string.IsNullOrEmpty(key(r))) into[key(r)] = new HashSet<string>(r.tags ?? new List<string>());
        }

        private static T Read<T>(string path) where T : class
        {
            var asset = Resources.Load<TextAsset>(path);
            if (asset == null) { Debug.LogError($"[EvolutionData] Missing Resources/{path}.json"); return null; }
            try { return JsonUtility.FromJson<T>(asset.text); }
            catch (Exception e) { Debug.LogError($"[EvolutionData] Could not parse {path}.json: {e.Message}"); return null; }
        }
    }
}
