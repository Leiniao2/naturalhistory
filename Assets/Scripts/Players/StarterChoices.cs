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
    // ancestors that also first appears in it could be played. Similar animals (the same group,
    // such as the Cretaceous theropods) are offered once, as the one from the player's realm
    // (species_regions.json) if there is one, otherwise the one with the most of the tree still
    // ahead of it. Of those, at most MaxOptions are offered: first the ones that can feed
    // themselves off their habitat (SelfSufficient: grazers, filter feeders, detritivores,
    // omnivores; not hunters, scavengers or parasites, which need other animals near them) that
    // branch on into others, then hunters that do, then dead ends; each lot those with the most of
    // the tree ahead of them first, the ones nearest the base of their branch.
    public static class StarterChoices
    {
        public const int Count = 3;
        public const int MaxOptions = 6;

        // The order the options come in: those that live off their habitat and branch on into
        // others, then other animals that branch on (hunters), then dead ends
        private static int Tier(SpeciesDefinition d) =>
            !EvolutionData.From(d.id).Any() ? (SelfSufficient(d) ? 2 : 3) : SelfSufficient(d) ? 0 : 1;

        // Lives off its habitat alone (FoodWeb.SourceOf: foragers, and omnivores that can)
        public static bool SelfSufficient(SpeciesDefinition d) =>
            d != null && FoodWeb.SourceOf(d) is FoodWeb.FoodSource.Forage or FoodWeb.FoodSource.ForageOrPrey;

        // The options for a game starting in `age` for a player of `faction`: those that feed
        // themselves first, then the most branching
        public static List<SpeciesDefinition> Options(GeologicalAge age, string faction)
        {
            if (age <= GeologicalAge.Ediacaran)
                return Territory.TerritoryManager.Starters.Select(GameDataLoader.GetSpecies).Where(d => d != null).ToList();
            return Roots(age)
                .GroupBy(d => d.group)
                .Select(g => g.OrderByDescending(d => FromRealm(d, faction)).ThenByDescending(SelfSufficient).ThenByDescending(Weight).First())
                .OrderBy(Tier).ThenByDescending(Weight).ThenBy(d => d.commonName)
                .Take(MaxOptions)
                .ToList();
        }

        // What the screen suggests: the first three options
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
