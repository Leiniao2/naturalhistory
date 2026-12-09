using System;
using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.Evolution
{
    // --- taxonomy.json: the tree of life every species sits in ---

    // A group of the tree: its formal (Latin) name, unique in the file, the group it belongs to
    // and its rank ("clade" for the unranked ones: Bilateria, Amniota, Dinosauria...)
    [Serializable]
    public class TaxonEntry
    {
        public string name;
        public string parent; // null for the root
        public string rank;   // domain, supergroup, clade, phylum, subphylum, superclass, class, … order, suborder, family
    }

    // The deepest group a species is in (its family, or as far down as it is known)
    [Serializable]
    public class SpeciesTaxon
    {
        public string id;
        public string taxon;
    }

    [Serializable]
    public class TaxonomyFile
    {
        public List<TaxonEntry> taxa = new();
        public List<SpeciesTaxon> species = new();
    }

    // The Evolution Tree's classification (ZoologyPanel.Full): one tree rooted at the eukaryotes,
    // protists and animals together, branching through the major clades and the ranks, phylum to
    // family. The names are the formal Latin ones, translated as keys (Loc.T("Arthropoda") is
    // 节肢动物门 in Chinese); a species missing from the file sits right under the root.
    public static class Taxonomy
    {
        public const string Root = "Eukaryota";

        private static Dictionary<string, TaxonEntry> taxa;
        private static Dictionary<string, string> speciesTaxon;

        private static void Load()
        {
            if (taxa != null) return;
            taxa = new Dictionary<string, TaxonEntry>();
            speciesTaxon = new Dictionary<string, string>();
            // the base game's classification, then what each content pack adds to it (ContentPacks)
            foreach (var file in ContentPacks.Layers<TaxonomyFile>("Data/taxonomy"))
            {
                var oldTaxa = new HashSet<string>(taxa.Keys); var oldSpecies = new HashSet<string>(speciesTaxon.Keys); // a pack only adds
                foreach (var t in file.taxa ?? new List<TaxonEntry>()) if (!string.IsNullOrEmpty(t.name) && !oldTaxa.Contains(t.name)) taxa[t.name] = t;
                foreach (var s in file.species ?? new List<SpeciesTaxon>()) if (!string.IsNullOrEmpty(s.id) && !oldSpecies.Contains(s.id)) speciesTaxon[s.id] = s.taxon;
            }
        }

        // The groups a species is in, from the root down to the deepest
        public static List<string> LineageOf(SpeciesDefinition def)
        {
            Load();
            var path = new List<string>();
            speciesTaxon.TryGetValue(def.id, out var name);
            var seen = new HashSet<string>();
            while (!string.IsNullOrEmpty(name) && taxa.TryGetValue(name, out var t) && seen.Add(name))
            {
                path.Add(name);
                name = t.parent;
            }
            path.Reverse();
            if (path.Count == 0 || path[0] != Root) path.Insert(0, Root);
            return path;
        }

        public static string RankOf(string name)
        {
            Load();
            return taxa.TryGetValue(name, out var t) && !string.IsNullOrEmpty(t.rank) ? t.rank : "clade";
        }

        // The rank as shown on a card: "Superclass", "Clade"… (a key for Loc.T)
        public static string RankTitle(string rank) =>
            string.IsNullOrEmpty(rank) ? "Clade" : char.ToUpperInvariant(rank[0]) + rank.Substring(1);

        // The ranks the tooltip names a species by (phylum › class › order › family)
        public static bool IsMainRank(string rank) => rank is "phylum" or "class" or "order" or "family";
    }
}
