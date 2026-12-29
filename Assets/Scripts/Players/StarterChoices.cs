using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.World;

namespace NaturalHistory.Players
{
    // The animals a new game can start with, three per player (repeats allowed), picked on the New
    // Game screen. In the Ediacaran they are the three founding protists (TerritoryManager.Starters).
    // From the Cambrian on, the options are the playable animals alive in the starting period that
    // can feed themselves off their habitat (SelfSufficient: grazers, filter feeders, detritivores,
    // omnivores; not hunters, scavengers or parasites, which need other animals near them), chosen
    // so the options span as many different kinds of animal as possible: the animals are sorted
    // into their major group (Major: mammals and their kin, dinosaurs and birds, reptiles,
    // amphibians, fish, insects, crustaceans, arachnids, molluscs, echinoderms, sponges...), each
    // group offers its animal nearest its root alive in the period (the one with the most of the
    // tree ahead of it, then the fewest ancestors; it need not be new in the period), the groups
    // with the most ahead first; once every group has one, they offer their next ones, each from a
    // class (Clade) its group hasn't offered yet where it can. Similar animals (the same group) are
    // offered once, the one from the player's realm (species_regions.json) first among equals.
    // A period offers OptionsIn(age): 4 in the Cambrian, 5 in the Ordovician and 1 more in each
    // period after.
    public static class StarterChoices
    {
        public const int Count = 3;
        // How many animals a game starting in `age` offers (Cambrian 4, Ordovician 5, +1 a period)
        public static int OptionsIn(GeologicalAge age) => 4 + Math.Max(0, (int)age - (int)GeologicalAge.Cambrian);

        // Lives off plants or what is everywhere (FoodWeb.SourceOf: plant eaters, omnivores that can,
        // filter feeders, detritus eaters), not off other animals
        public static bool SelfSufficient(SpeciesDefinition d) =>
            d != null && FoodWeb.SourceOf(d) is FoodWeb.FoodSource.Forage or FoodWeb.FoodSource.ForageOrPrey or FoodWeb.FoodSource.Anywhere;

        // The options for a game starting in `age` for a player of `faction`: major group by major
        // group, each group's animal nearest its root first
        public static List<SpeciesDefinition> Options(GeologicalAge age, string faction)
        {
            if (age <= GeologicalAge.Ediacaran)
                return Territory.TerritoryManager.Starters.Select(GameDataLoader.GetSpecies).Where(d => d != null).ToList();
            int wanted = OptionsIn(age);
            var majors = Candidates(age)
                .GroupBy(Major)
                .Select(c => c.OrderByDescending(d => DescendantsOf(d.id).Count)
                              .ThenBy(RootDistance)
                              .ThenByDescending(d => FromRealm(d, faction))
                              .ThenBy(d => d.commonName).ToList())
                .OrderByDescending(c => DescendantsOf(c[0].id).Count)
                .ThenBy(c => RootDistance(c[0]))
                .ThenBy(c => c[0].commonName)
                .ToList();
            var options = new List<SpeciesDefinition>();
            var groups = new HashSet<string>();
            var classes = majors.Select(_ => new HashSet<string>()).ToList(); // the classes each major group has offered
            for (bool more = true; more && options.Count < wanted; )
            {
                more = false;
                for (int i = 0; i < majors.Count && options.Count < wanted; i++)
                {
                    var free = majors[i].Where(d => !options.Contains(d) && !groups.Contains(d.group ?? d.id)).ToList(); // a group once
                    if (free.Count == 0) continue;
                    var pick = free.FirstOrDefault(d => !classes[i].Contains(Clade(d))) ?? free[0]; // a class not yet offered
                    classes[i].Add(Clade(pick));
                    groups.Add(pick.group ?? pick.id);
                    options.Add(pick);
                    more = true;
                }
            }
            return options;
        }

        // The major group an animal is offered under: the first of these its lineage is in (the
        // vertebrates and arthropods split into their familiar groups), else its phylum, else its Clade
        private static readonly string[] Majors =
        {
            "Synapsida", "Dinosauria", "Sauropsida", "Tetrapoda", "Vertebrata", "Chordata",
            "Hexapoda", "Pancrustacea", "Myriapoda", "Chelicerata", "Trilobita", "Arthropoda",
        };
        private static readonly Dictionary<string, string> major = new();
        public static string Major(SpeciesDefinition d)
        {
            if (major.TryGetValue(d.id, out var m)) return m;
            var lineage = Taxonomy.LineageOf(d);
            m = Majors.FirstOrDefault(lineage.Contains);
            for (int i = lineage.Count - 1; i >= 0 && m == null; i--)
                if (Taxonomy.RankOf(lineage[i]) == "phylum") m = lineage[i];
            return major[d.id] = m ?? Clade(d);
        }

        // The class an animal counts as within its major group: its most specific familiar group
        // (mammals, birds, dinosaurs, pterosaurs, turtles, amphibians... for the backboned animals,
        // which the taxonomy groups by descent, Taxonomy.cs), else its class, else its phylum, else its group
        private static readonly HashSet<string> NamedClades = new()
        {
            "Mammalia", "Synapsida", "Aves", "Dinosauria", "Pterosauria", "Crocodylomorpha", "Archosauria", "Testudines",
            "Lepidosauria", "Ichthyosauria", "Sauropterygia", "Sauropsida", "Lissamphibia", "Tetrapoda",
        };
        private static readonly Dictionary<string, string> clade = new();
        public static string Clade(SpeciesDefinition d)
        {
            if (clade.TryGetValue(d.id, out var c)) return c;
            var lineage = Taxonomy.LineageOf(d);
            for (int i = lineage.Count - 1; i >= 0 && c == null; i--)
                if (NamedClades.Contains(lineage[i]) || Taxonomy.RankOf(lineage[i]) == "class") c = lineage[i];
            for (int i = lineage.Count - 1; i >= 0 && c == null; i--)
                if (Taxonomy.RankOf(lineage[i]) is "subphylum" or "phylum") c = lineage[i];
            return clade[d.id] = c ?? d.group ?? d.id;
        }

        // How many ancestors up the evolution tree an animal is from its root (fewest steps)
        private static readonly Dictionary<string, int> rootDistance = new();
        private static int RootDistance(SpeciesDefinition d) => RootDistance(d.id, new HashSet<string>());
        private static int RootDistance(string id, HashSet<string> seen)
        {
            if (rootDistance.TryGetValue(id, out int known)) return known;
            if (!seen.Add(id)) return 0; // (guards against loops in the data)
            var parents = EvolutionData.To(id).Select(l => l.from).Where(p => p != id).ToList();
            int depth = parents.Count == 0 ? 0 : 1 + parents.Min(p => RootDistance(p, seen));
            return rootDistance[id] = depth;
        }

        // What the screen suggests: the first three options
        public static List<string> Defaults(GeologicalAge age, string faction)
        {
            var options = Options(age, faction);
            return Enumerable.Range(0, Count).Select(i => options.Count == 0 ? null : options[Math.Min(i, options.Count - 1)].id)
                             .Where(id => id != null).ToList();
        }

        // `chosen` made to fit the period and realm: each one kept if it is an option (a repeat the
        // player picked stays), else swapped for the option of its group (the same kind of animal
        // from this realm), else the default of its slot; a swapped one never repeats another slot,
        // taking the next option no slot has instead. Null or empty when there is nothing to choose from.
        public static List<string> Fit(IReadOnlyList<string> chosen, GeologicalAge age, string faction)
        {
            var options = Options(age, faction);
            var defaults = Defaults(age, faction);
            var result = new string[defaults.Count];
            for (int i = 0; i < result.Length; i++)
            {
                var id = chosen != null && i < chosen.Count ? chosen[i] : null;
                if (id != null && options.Any(o => o.id == id)) result[i] = id;
            }
            for (int i = 0; i < result.Length; i++)
            {
                if (result[i] != null) continue;
                var id = chosen != null && i < chosen.Count ? chosen[i] : null;
                var def = id != null ? GameDataLoader.GetSpecies(id) : null;
                bool Free(string o) => !result.Contains(o);
                result[i] = options.Where(o => def != null && o.group == def.group).Select(o => o.id).FirstOrDefault(Free)
                         ?? (Free(defaults[i]) ? defaults[i] : null)
                         ?? defaults.Concat(options.Select(o => o.id)).FirstOrDefault(Free)
                         ?? defaults[i]; // fewer options than slots
            }
            return result.ToList();
        }

        // A player's chosen starters that may still begin a game in `age` (any realm's pick of a
        // group counts); null if none of them can
        public static List<string> Valid(IReadOnlyList<string> chosen, GeologicalAge age)
        {
            if (chosen == null || chosen.Count == 0) return null;
            var allowed = age <= GeologicalAge.Ediacaran
                ? new HashSet<string>(Territory.TerritoryManager.Starters)
                : new HashSet<string>(Candidates(age).Select(d => d.id));
            var ids = chosen.Where(allowed.Contains).Take(Count).ToList();
            return ids.Count > 0 ? ids : null;
        }

        public static bool FromRealm(SpeciesDefinition species, string faction) =>
            species != null && faction != null && GameDataLoader.RegionsOf(species.id).Contains(faction);

        // How much of the evolution tree lies ahead of a species: everything it can become, and
        // its direct branches counted again
        public static int Weight(SpeciesDefinition d) => DescendantsOf(d.id).Count + 3 * EvolutionData.From(d.id).Count();

        // Every playable animal alive in the period that feeds itself off its habitat
        private static readonly Dictionary<GeologicalAge, List<SpeciesDefinition>> candidates = new();
        private static List<SpeciesDefinition> Candidates(GeologicalAge age)
        {
            if (candidates.TryGetValue(age, out var list)) return list;
            candidates[age] = list = GameDataLoader.Species
                .Where(d => Playable(d) && d.kingdom == "Animalia" && AliveIn(d, age) && SelfSufficient(d)).ToList();
            return list;
        }

        // A species a player can start with: a playable animal with a map model (fixed colonies too)
        private static bool Playable(SpeciesDefinition d) => d.playable && SpeciesColonies.HasModel(d);

        private static GeologicalAge? FirstAge(SpeciesDefinition d) =>
            Enum.TryParse(d.firstAge, true, out GeologicalAge a) ? a : null;

        private static bool AliveIn(SpeciesDefinition d, GeologicalAge age) =>
            !(FirstAge(d) is { } first && age < first) && !(Enum.TryParse(d.lastAge, true, out GeologicalAge last) && age > last);

        // Every species that descends from one in the evolution tree (EvolutionData links)
        private static Dictionary<string, HashSet<string>> descendants;
        public static HashSet<string> DescendantsOf(string id)
        {
            descendants ??= new Dictionary<string, HashSet<string>>();
            if (descendants.TryGetValue(id, out var set)) return set;
            set = new HashSet<string>();
            descendants[id] = set; // (guards against loops in the data)
            foreach (var link in EvolutionData.From(id))
                if (link.to != id && set.Add(link.to)) set.UnionWith(DescendantsOf(link.to));
            return set;
        }
    }
}
