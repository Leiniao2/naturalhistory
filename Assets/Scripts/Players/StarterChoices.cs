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
    // omnivores; not hunters, scavengers or parasites, which need other animals near them), as near
    // the base of the evolution tree as the period allows (Depth: how many of their ancestors alive
    // in the period could be played instead). Similar animals (the same group, such as the
    // Cretaceous sauropods) are offered once, as the one from the player's realm
    // (species_regions.json) if there is one, otherwise the one nearest the base. Up to MaxOptions
    // are offered, the nearest the base first; among those, the ones new in the period, then those
    // that branch on into others, then the most of the tree ahead. A period with fewer groups than
    // that is filled up with more of the same groups, again the nearest the base first.
    public static class StarterChoices
    {
        public const int Count = 3;
        public const int MaxOptions = 10;

        // Lives off plants or what is everywhere (FoodWeb.SourceOf: plant eaters, omnivores that can,
        // filter feeders, detritus eaters), not off other animals
        public static bool SelfSufficient(SpeciesDefinition d) =>
            d != null && FoodWeb.SourceOf(d) is FoodWeb.FoodSource.Forage or FoodWeb.FoodSource.ForageOrPrey or FoodWeb.FoodSource.Anywhere;

        // The options for a game starting in `age` for a player of `faction`: those that feed
        // themselves first, then the most branching
        public static List<SpeciesDefinition> Options(GeologicalAge age, string faction)
        {
            if (age <= GeologicalAge.Ediacaran)
                return Territory.TerritoryManager.Starters.Select(GameDataLoader.GetSpecies).Where(d => d != null).ToList();
            var candidates = Candidates(age);
            var options = Ranked(candidates
                    .GroupBy(d => d.group)
                    .Select(g => g.OrderByDescending(d => FromRealm(d, faction)).ThenBy(d => Depth(d, age)).First()), age)
                .Take(MaxOptions)
                .ToList();
            if (options.Count < MaxOptions)
                options.AddRange(Ranked(candidates.Except(options), age).Take(MaxOptions - options.Count));
            return options;
        }

        // Nearest the base of the tree first; then new in the period, branching on, most of the tree ahead
        private static IEnumerable<SpeciesDefinition> Ranked(IEnumerable<SpeciesDefinition> species, GeologicalAge age) =>
            species.OrderBy(d => Depth(d, age))
                   .ThenByDescending(d => FirstAge(d) == age)
                   .ThenByDescending(d => EvolutionData.From(d.id).Any())
                   .ThenByDescending(Weight)
                   .ThenBy(d => d.commonName);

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

        // How far up the tree a species is in `age`: its ancestors alive in the period that could
        // be played (0 = the base of its branch there)
        private static int Depth(SpeciesDefinition d, GeologicalAge age)
        {
            static SpeciesDefinition Parent(string id) => EvolutionData.To(id).Select(l => GameDataLoader.GetSpecies(l.from)).FirstOrDefault(p => p != null);
            int depth = 0;
            var seen = new HashSet<string> { d.id };
            for (var p = Parent(d.id); p != null && AliveIn(p, age) && seen.Add(p.id); p = Parent(p.id)) // (guards against loops in the data)
                if (Playable(p)) depth++;
            return depth;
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
