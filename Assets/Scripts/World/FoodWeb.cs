using System;
using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // Where a species can live: a group has to find its food on its own tile or one of the six
    // around it (species.json "diet", "prey" and "hosts").
    //  - plant eaters need a plant they eat (PlantFood: plant_food.json) growing on the tile or
    //    next to it: a zebra finds no grass in the desert or on the ice
    //  - filter feeders, detritus eaters and photosynthesizers always find food: plankton, dead
    //    matter and sunlight are everywhere they can live
    //  - hunters need a group of their prey on the tile or next to it: only what their "prey" list
    //    names (species ids, species groups or clade tags such as Insect or Cephalopod), and only
    //    as big as the hunter can take (MaxPreySize); a hunter with no list eats nothing, and
    //    nothing is found "all over its habitat"
    //  - omnivores manage with either (plants they eat, or their listed prey)
    //  - scavengers need some other animals on the tile or next to it
    //  - a biowork feeds the diets it lists on its tile and next to it, anyone's animals (Bioworks)
    //  - parasites (blood feeders included) need a group of their host on the tile or next to it
    //    ("hosts": species ids, species groups or clade tags); they never eat it (Combat: they take
    //    a share of its HP instead)
    public static class FoodWeb
    {
        public enum FoodSource { Forage, Prey, ForageOrPrey, Carrion, Host, Anywhere }

        public static FoodSource SourceOf(SpeciesDefinition def)
        {
            switch (def.diet)
            {
                case "Carnivore": return FoodSource.Prey;
                case "Omnivore":  return FoodSource.ForageOrPrey;
                case "Scavenger": return FoodSource.Carrion;
                case "Parasite":  return FoodSource.Host;
                case "Herbivore": return FoodSource.Forage;
                default:          return FoodSource.Anywhere; // filter feeders, detritivores, photosynthesizers
            }
        }

        // Placement order, so food is on the map before whatever eats it: foragers, then hunters
        // (small before big, so a hunter's prey is usually placed by the time it is), scavengers, parasites.
        public static int Stage(SpeciesDefinition def) => SourceOf(def) switch
        {
            FoodSource.Forage       => 0,
            FoodSource.Anywhere     => 0,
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
                FoodSource.Forage       => PlantFood.Near(def, cell),
                FoodSource.ForageOrPrey => PlantFood.Near(def, cell) || AnyNear(cell, colonies, self, other => IsPrey(def, other)),
                FoodSource.Prey         => AnyNear(cell, colonies, self, other => IsPrey(def, other)),
                FoodSource.Carrion      => AnyNear(cell, colonies, self, IsAnimal),
                FoodSource.Host         => AnyNear(cell, colonies, self, other => IsHost(def, other)),
                _                       => true,
            };
        }

        // Whether a forager (or an omnivore) finds its plants on `cell` itself (RealmAbilities.FedWithin)
        public static bool ForagesOn(SpeciesDefinition def, HexCell cell) =>
            def != null && cell != null && SourceOf(def) is FoodSource.Forage or FoodSource.ForageOrPrey && PlantFood.On(def, cell);

        // Whether the hunter can take `other`: it is on the hunter's prey list (species ids, species
        // groups or clade tags, EvolutionData.TagsOf), whatever the two animals' diets, and no
        // bigger than the hunter can manage (MaxPreySize). Nothing else is prey.
        public static bool IsPrey(SpeciesDefinition hunter, SpeciesDefinition other) =>
            Listed(hunter, other) && other.sizeCm <= MaxPreySize(hunter, other);

        // On the prey list, whatever its size
        public static bool Listed(SpeciesDefinition hunter, SpeciesDefinition other)
        {
            if (hunter?.prey == null || other == null || other.id == hunter.id || !IsAnimal(other)) return false;
            foreach (var p in hunter.prey)
                if (Matches(p, other) || HasTag(other, p)) return true;
            return false;
        }

        // The biggest of `prey`'s kind the hunter can take, in body length (sizeCm): its own length ×
        // a share by what the prey is (PreyShare), × more for a hunter that kills things bigger than
        // itself (HunterReach). A listed animal over it is no prey: neither eaten nor food.
        // Prey that can't move off (map style Fixed: corals, sponges, sea lilies…) is grazed, not
        // swallowed, so its size doesn't count.
        public static float MaxPreySize(SpeciesDefinition hunter, SpeciesDefinition prey) =>
            prey.mapStyle == "Fixed" ? float.MaxValue
            : Mathf.Max(hunter.sizeCm, 0.0001f) * PreyShare(prey) * HunterReach(hunter);

        //  mammals 1.5 (a big cat takes prey about its own length, a little more); birds, reptiles and
        //  amphibians 1; fish 0.5 (swallowed whole, so the gape decides); worms 2 (long and thin);
        //  insects, other invertebrates and microbes 1
        public static float PreyShare(SpeciesDefinition prey)
        {
            if (HasTag(prey, "Mammal")) return 1.5f;
            if (HasTag(prey, "Tetrapod")) return 1f;
            if (HasTag(prey, "Vertebrate") || HasTag(prey, "Fish")) return 0.5f;
            if (HasTag(prey, "Worm") || Same(prey.group, "Annelid")) return 2f;
            return 1f;
        }

        //  a swarm × 10; pack hunting × 2; a web × 2; venom, stinging cells or constriction × 1.5;
        //  species.json "preyReach" for a real specialist (the strongest counts)
        public static float HunterReach(SpeciesDefinition hunter)
        {
            float k = Mathf.Max(1f, hunter.preyReach);
            foreach (var a in Abilities.Of(hunter))
                k = Mathf.Max(k, a.id switch
                {
                    Abilities.Swarm => 10f,
                    Abilities.PackHunting or Abilities.StickyWeb => 2f,
                    Abilities.Venom or Abilities.StingingCells or Abilities.Constriction => 1.5f,
                    _ => 1f,
                });
            return k;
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
