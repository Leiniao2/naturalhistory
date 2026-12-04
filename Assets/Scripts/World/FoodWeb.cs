using System;
using System.Collections.Generic;
using NaturalHistory.Data;

namespace NaturalHistory.World
{
    // Where a species can live: a group has to find its food on its own tile or one of the six
    // around it (species.json "diet", "prey" and "hosts").
    //  - plant, fungus, plankton and detritus eaters need a tile whose type fits (their habitats),
    //    since that is where their food grows: a zebra can't go into the desert or tundra
    //  - hunters need a group of their prey on the tile or next to it: only what their "prey" list
    //    names (species ids, species groups or clade tags such as Insect or Cephalopod); a hunter
    //    with no list eats nothing, and nothing is found "all over its habitat"
    //  - omnivores manage with either (plants of their habitat, or their listed prey)
    //  - scavengers need some other animals on the tile or next to it
    //  - a biowork feeds the diets it lists on its tile and next to it, anyone's animals (Bioworks)
    //  - parasites (blood feeders included) need a group of their host on the tile or next to it
    //    ("hosts": species ids, species groups or clade tags); they never eat it (Combat: they take
    //    a share of its HP instead)
    public static class FoodWeb
    {
        public enum FoodSource { Forage, Prey, ForageOrPrey, Carrion, Host }

        public static FoodSource SourceOf(SpeciesDefinition def)
        {
            switch (def.diet)
            {
                case "Carnivore": return FoodSource.Prey;
                case "Omnivore":  return FoodSource.ForageOrPrey;
                case "Scavenger": return FoodSource.Carrion;
                case "Parasite":  return FoodSource.Host;
                default:          return FoodSource.Forage; // herbivores, filter feeders, detritivores, plants
            }
        }

        // Placement order, so food is on the map before whatever eats it: foragers, then hunters
        // (small before big, so a hunter's prey is usually placed by the time it is), scavengers, parasites.
        public static int Stage(SpeciesDefinition def) => SourceOf(def) switch
        {
            FoodSource.Forage       => 0,
            FoodSource.ForageOrPrey => 1,
            FoodSource.Prey         => 2,
            FoodSource.Carrion      => 3,
            _                       => 4,
        };

        // Whether a group of `def` (`self`, or null for one not placed yet) would find food on `cell`.
        public static bool HasFood(SpeciesDefinition def, HexCell cell, SpeciesColonies colonies, ColonyGroup self)
        {
            if (def == null || cell == null) return false;
            if (colonies == null) return true;
            if (Bioworks.Feeds(def, cell)) return true; // a reef, pond or nest that feeds its diet, on the tile or next to it
            return SourceOf(def) switch
            {
                FoodSource.Forage       => SpeciesColonies.FitsHabitat(def, cell),
                FoodSource.ForageOrPrey => SpeciesColonies.FitsHabitat(def, cell) || AnyNear(cell, colonies, self, other => IsPrey(def, other)),
                FoodSource.Prey         => AnyNear(cell, colonies, self, other => IsPrey(def, other)),
                FoodSource.Carrion      => AnyNear(cell, colonies, self, IsAnimal),
                FoodSource.Host         => AnyNear(cell, colonies, self, other => IsHost(def, other)),
                _                       => true,
            };
        }

        // Whether `other` is on the hunter's prey list (species ids, species groups or clade tags,
        // EvolutionData.TagsOf), whatever the two animals' diets and sizes. Nothing else is prey.
        public static bool IsPrey(SpeciesDefinition hunter, SpeciesDefinition other)
        {
            if (hunter?.prey == null || other == null || other.id == hunter.id || !IsAnimal(other)) return false;
            foreach (var p in hunter.prey)
                if (Matches(p, other) || HasTag(other, p)) return true;
            return false;
        }

        private static bool HasTag(SpeciesDefinition def, string tag)
        {
            foreach (var t in Evolution.EvolutionData.TagsOf(def)) if (Same(t, tag)) return true;
            return false;
        }

        // Whether `other` is on the parasite's host list (species ids, species groups or clade tags)
        public static bool IsHost(SpeciesDefinition parasite, SpeciesDefinition other)
        {
            if (parasite?.hosts == null || other == null || other.id == parasite.id) return false;
            foreach (var h in parasite.hosts)
                if (Matches(h, other) || HasTag(other, h)) return true;
            return false;
        }

        private static bool AnyNear(HexCell cell, SpeciesColonies colonies, ColonyGroup self, Func<SpeciesDefinition, bool> wanted)
        {
            // Any group on the tile or next door, whatever niche it holds
            foreach (var g in colonies.GroupsAt(cell)) if (Wanted(g, self, wanted)) return true;
            var grid = HexGrid.Instance;
            if (grid == null) return false;
            foreach (var n in grid.GetNeighbors(cell))
                foreach (var g in colonies.GroupsAt(n)) if (Wanted(g, self, wanted)) return true;
            return false;
        }

        private static bool Wanted(ColonyGroup group, ColonyGroup self, Func<SpeciesDefinition, bool> wanted) =>
            group != null && group != self && group.Definition != null && wanted(group.Definition);

        private static bool IsAnimal(SpeciesDefinition def) => def.kingdom is "Animalia" or "Protista";

        private static bool Matches(string token, SpeciesDefinition def) => Same(token, def.id) || Same(token, def.group);

        private static bool Same(string a, string b) => string.Equals(a, b, StringComparison.OrdinalIgnoreCase);
    }
}
