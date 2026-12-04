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
    // From the Cambrian on, the options are the playable animals that first appear in the starting
    // period and are as near the root of the evolution tree as the period allows: none of their
    // ancestors that also first appears in it could be played. So later periods, with more new
    // animals, offer more. Similar animals (the same group, such as the Cretaceous theropods) are
    // offered once, as the one from the player's realm (species_regions.json) if there is one,
    // otherwise the one with the most of the tree still ahead of it.
    public static class StarterChoices
    {
        public const int Count = 3;

        // The options for a game starting in `age` for a player of `faction`, the most branching first
        public static List<SpeciesDefinition> Options(GeologicalAge age, string faction)
        {
            if (age <= GeologicalAge.Ediacaran)
                return Territory.TerritoryManager.Starters.Select(GameDataLoader.GetSpecies).Where(d => d != null).ToList();
            return Roots(age)
                .GroupBy(d => d.group)
                .Select(g => g.OrderByDescending(d => FromRealm(d, faction)).ThenByDescending(Weight).First())
                .OrderByDescending(Weight).ThenBy(d => d.commonName)
                .ToList();
        }

        // What the screen suggests: the three options with the most of the tree ahead of them
        public static List<string> Defaults(GeologicalAge age, string faction)
        {
            var options = Options(age, faction);
            return Enumerable.Range(0, Count).Select(i => options.Count == 0 ? null : options[Math.Min(i, options.Count - 1)].id)
                             .Where(id => id != null).ToList();
        }

        // `chosen` made to fit the period and realm: each one kept if it is an option, else swapped
        // for the option of its group (the same kind of animal from this realm), else the default
        // of its slot. Null or empty when there is nothing to choose from.
        public static List<string> Fit(IReadOnlyList<string> chosen, GeologicalAge age, string faction)
        {
            var options = Options(age, faction);
            var defaults = Defaults(age, faction);
            var result = new List<string>();
            for (int i = 0; i < defaults.Count; i++)
            {
                var id = chosen != null && i < chosen.Count ? chosen[i] : null;
                var def = id != null ? GameDataLoader.GetSpecies(id) : null;
                var pick = def == null ? null : options.FirstOrDefault(o => o.id == def.id) ?? options.FirstOrDefault(o => o.group == def.group);
                result.Add(pick?.id ?? defaults[i]);
            }
            return result;
        }

        // A player's chosen starters that may still begin a game in `age` (any realm's pick of a
        // group counts); null if none of them can
        public static List<string> Valid(IReadOnlyList<string> chosen, GeologicalAge age)
        {
            if (chosen == null || chosen.Count == 0) return null;
            var allowed = age <= GeologicalAge.Ediacaran
                ? new HashSet<string>(Territory.TerritoryManager.Starters)
                : new HashSet<string>(Roots(age).Select(d => d.id));
            var ids = chosen.Where(allowed.Contains).Take(Count).ToList();
            return ids.Count > 0 ? ids : null;
        }

        public static bool FromRealm(SpeciesDefinition species, string faction) =>
            species != null && faction != null && GameDataLoader.RegionsOf(species.id).Contains(faction);

        // How much of the evolution tree lies ahead of a species: everything it can become, and
        // its direct branches counted again
        public static int Weight(SpeciesDefinition d) => DescendantsOf(d.id).Count + 3 * EvolutionData.From(d.id).Count();

        // Every playable new animal of the period none of whose ancestors from the period is playable
        private static readonly Dictionary<GeologicalAge, List<SpeciesDefinition>> roots = new();
        private static List<SpeciesDefinition> Roots(GeologicalAge age)
        {
            if (roots.TryGetValue(age, out var list)) return list;
            roots[age] = list = GameDataLoader.Species.Where(d => Playable(d) && FirstAge(d) == age && !PlayableAncestorIn(d, age)).ToList();
            return list;
        }

        // A species a player can start with and move: a playable animal with a map model that isn't fixed in place
        private static bool Playable(SpeciesDefinition d) => d.playable && SpeciesColonies.CanTravel(d);

        private static GeologicalAge? FirstAge(SpeciesDefinition d) =>
            Enum.TryParse(d.firstAge, true, out GeologicalAge a) ? a : null;

        private static bool PlayableAncestorIn(SpeciesDefinition d, GeologicalAge age)
        {
            static SpeciesDefinition Parent(string id) => EvolutionData.To(id).Select(l => GameDataLoader.GetSpecies(l.from)).FirstOrDefault(p => p != null);
            var seen = new HashSet<string> { d.id };
            for (var p = Parent(d.id); p != null && FirstAge(p) == age && seen.Add(p.id); p = Parent(p.id)) // (guards against loops in the data)
                if (Playable(p)) return true;
            return false;
        }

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
