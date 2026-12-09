using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.Evolution
{
    // --- tree_groups.json: the tiles of the Evolution Tree's All species tab ---

    [Serializable]
    public class TreeGroup
    {
        public string taxon; // a group of taxonomy.json: the tile's name (Loc.T(taxon): 哺乳纲...)
        public string name;  // names it instead of the taxon, when given (Protozoa)
        public List<string> exclude = new(); // groups of the taxon left out (Protozoa: Metazoa)
        public string face;  // its best-known species, on the tile
    }

    [Serializable]
    public class TreeGroupsFile
    {
        public List<TreeGroup> groups = new();
    }

    // The groups of the classification (Taxonomy) the All species tab opens on. Each is every
    // species of its taxon (Members) less any groups it excludes (Protozoa: Eukaryota less
    // Metazoa), so one may cover another (Synapsida covers Mammalia). A species' own tile (Of) is
    // the deepest one it is in; a species on none is still in the tree, a click from a neighbour. Each group's tree opens on its first species (Start);
    // from there it is the one tree, walked back and forth as anywhere else.
    // tools/evolution/tree_groups.py checks the file.
    public static class TreeGroups
    {
        private static List<TreeGroup> groups;
        private static Dictionary<string, TreeGroup> byId;
        private static Dictionary<string, TreeGroup> ofSpecies;
        private static Dictionary<string, List<string>> members, own;
        private static readonly Dictionary<string, string> starts = new();

        public static IReadOnlyList<TreeGroup> All { get { Load(); return groups; } }

        private static void Load()
        {
            if (groups != null) return;
            groups = new List<TreeGroup>();
            var asset = Resources.Load<TextAsset>("Data/tree_groups");
            if (asset != null) groups = JsonUtility.FromJson<TreeGroupsFile>(asset.text)?.groups ?? groups;
            groups.RemoveAll(g => g == null || string.IsNullOrEmpty(g.taxon));
            byId = groups.ToDictionary(g => g.taxon);

            ofSpecies = new Dictionary<string, TreeGroup>();
            members = groups.ToDictionary(g => g.taxon, _ => new List<string>());
            own     = groups.ToDictionary(g => g.taxon, _ => new List<string>());
            foreach (var def in GameDataLoader.Species)
            {
                if (def == null) continue;
                TreeGroup group = null;
                var path = Taxonomy.LineageOf(def);
                int depth = -1;
                foreach (var g in groups)
                {
                    int at = path.IndexOf(g.taxon);
                    if (at < 0 || g.exclude.Any(path.Contains)) continue;
                    members[g.taxon].Add(def.id);
                    if (at > depth) { depth = at; group = g; }
                }
                if (group == null) continue; // on no tile: still in the tree, reached from a neighbour
                ofSpecies[def.id] = group;
                own[group.taxon].Add(def.id);
            }
        }

        public static TreeGroup Get(string taxon) { Load(); return taxon != null && byId.TryGetValue(taxon, out var g) ? g : null; }

        // The tile's name: the taxon's, translated (Arthropoda: 节肢动物门)
        public static string Name(TreeGroup group) => group == null ? "" : Loc.T(string.IsNullOrEmpty(group.name) ? group.taxon : group.name);

        public static TreeGroup Of(string speciesId)
        {
            Load();
            return speciesId != null && ofSpecies.TryGetValue(speciesId, out var g) ? g : null;
        }

        // The tile that covers this one most closely (Mammalia: Synapsida): the smallest holding all
        // its species, or null
        public static TreeGroup Parent(TreeGroup group)
        {
            Load();
            var mine = Members(group);
            if (mine.Count == 0) return null;
            return groups.Where(g => g != group && Members(g).Count > mine.Count && mine.All(new HashSet<string>(Members(g)).Contains))
                         .OrderBy(g => Members(g).Count).FirstOrDefault();
        }

        // Its species not in any tile inside it
        public static IReadOnlyList<string> Own(TreeGroup group)
        {
            Load();
            return group != null && own.TryGetValue(group.taxon, out var m) ? m : Array.Empty<string>();
        }

        // Every species of the group, those of the tiles inside it too
        public static IReadOnlyList<string> Members(TreeGroup group)
        {
            Load();
            return group != null && members.TryGetValue(group.taxon, out var m) ? m : Array.Empty<string>();
        }

        // Where the group's tree opens: of its species with no ancestor in the group (where it
        // came in) whose branch in the group is at least half the largest such branch, so not a
        // lone early dead end, the earliest; the larger branch on a tie
        public static string Start(TreeGroup group)
        {
            if (group == null) return null;
            if (starts.TryGetValue(group.taxon, out var known)) return known;
            var mine = new HashSet<string>(Members(group));
            var roots = mine.Where(s => !EvolutionData.To(s).Any(l => mine.Contains(l.from))).ToList();
            var branch = roots.ToDictionary(r => r, r => Branch(r, mine));
            int biggest = branch.Values.DefaultIfEmpty(0).Max();
            var start = roots.Where(r => branch[r] * 2 >= biggest)
                             .OrderBy(AgeIndex).ThenByDescending(r => branch[r]).ThenBy(r => r, StringComparer.Ordinal)
                             .FirstOrDefault() ?? group.face;
            starts[group.taxon] = start;
            return start;
        }

        // How many of the group's species are this one or descend from it inside the group
        private static int Branch(string root, HashSet<string> inGroup)
        {
            var seen = new HashSet<string>();
            var todo = new Stack<string>();
            todo.Push(root);
            while (todo.Count > 0)
            {
                var s = todo.Pop();
                if (!inGroup.Contains(s) || !seen.Add(s)) continue;
                foreach (var l in EvolutionData.From(s)) todo.Push(l.to);
            }
            return seen.Count;
        }

        private static int AgeIndex(string id) =>
            Enum.TryParse(GameDataLoader.GetSpecies(id)?.firstAge, true, out GeologicalAge a) ? (int)a : 0;
    }
}
