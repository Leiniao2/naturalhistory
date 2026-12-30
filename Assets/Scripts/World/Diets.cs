using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;

namespace NaturalHistory.World
{
    // What a species eats, in words for the animal card and the Encyclopedia, following the rules
    // FoodWeb applies (species.json "diet", "prey", "hosts"); and hunger: a group with no food on its
    // tile or next to it (FoodWeb.HasFood) loses StarveLoss of its HP each turn instead of healing,
    // and starves to death at 0 (Combat.BeginTurn).
    public static class Diets
    {
        public const float StarveLoss = 0.25f; // of the maximum HP, per turn without food

        // (never on a habitat center's tile, anyone's: it keeps every animal standing on it fed, wild ones too)
        public static bool Starving(ColonyGroup g) => g != null && StarvingAt(g, g.Cell);

        // Whether the group would go hungry on `cell` (where it is, or a tile it might move to: the
        // move preview, MovePathView, and ColonyGroup.CanLiveAt), by the same rules as Starving
        public static bool StarvingAt(ColonyGroup g, HexCell cell) =>
            g != null && g.Definition != null && cell != null && SpeciesColonies.Instance != null
            && Territory.TerritoryManager.Instance?.CenterAt(cell) == null && !RealmAbilities.FedNearCenter(g, cell) // billabongs: next to one's own too
            && !RealmAbilities.FedAtSea(g, cell)    // southern_ocean_upwelling: on the sea
            && !FoodWeb.HasFood(g.Definition, cell, SpeciesColonies.Instance, g)
            && !EatsFungi(g, cell)
            && !RealmAbilities.FedWithin(g, cell) // serengeti: food it sees within two tiles
            && !Bioworks.Nourishes(g, cell) // a bioturbated seabed of its owner's on or next to it
            && !KinFeeds(g, cell);

        // An item's (TraitEffects.kinFeed: feeding the young, sharing): one of its player's groups of
        // its species next to `cell` finds food, and shares it
        private static bool KinFeeds(ColonyGroup g, HexCell cell)
        {
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (g.Owner == null || grid == null || !TraitBonuses.Effects(g).kinFeed) return false;
            foreach (var n in grid.GetNeighbors(cell))
                if (n != null)
                    foreach (var other in colonies.GroupsAt(n))
                        if (other != g && other.Owner == g.Owner && other.Definition == g.Definition && FoodWeb.HasFood(other.Definition, n, colonies, other)) return true;
            return false;
        }

        // An item's signature effect (TraitEffects.fungusFood): fungi on or next to its tile feed it
        private static bool EatsFungi(ColonyGroup g, HexCell cell)
        {
            if (g.Owner == null || !TraitBonuses.Effects(g).fungusFood) return false;
            if (HasFungus(cell)) return true;
            var grid = HexGrid.Instance;
            if (grid != null) foreach (var n in grid.GetNeighbors(cell)) if (HasFungus(n)) return true;
            return false;
        }

        private static bool HasFungus(HexCell c)
        {
            if (c == null) return false;
            foreach (var p in c.Plants) if (p != null && p.group == "Fungus") return true;
            foreach (var p in c.UnderPlants) if (p != null && p.group == "Fungus") return true;
            return false;
        }

        // max: how many names a list shows before "and N more" (the Encyclopedia shows them all)
        public static string Describe(SpeciesDefinition def, int max = 6)
        {
            if (def == null) return "";
            var habitats = Habitats(def);
            switch (def.diet)
            {
                case "Herbivore":      return Loc.F("Eats {0} on its tile or next to it", PlantFood.Describe(def));
                case "Filter feeder":  return Loc.F("Filters plankton and particles from the water of its tile ({0})", habitats);
                case "Detritivore":    return Loc.F("Eats dead matter and microbes on its tile ({0})", habitats);
                case "Photosynthetic": return Loc.T("Lives on sunlight");
                case "Scavenger":      return Loc.T("Eats carcasses and leftovers of any animal on its tile or next to it");
                case "Parasite":       return Loc.F("Lives on or in its host, which must be on its tile or next to it: {0}", Names(def.hosts, max));
                case "Omnivore":       return Loc.F("Eats {0} on its tile or next to it, or hunts: {1}", PlantFood.Describe(def), Prey(def, max));
                case "Carnivore":      return Loc.F("Hunts: {0}", Prey(def, max));
                default:               return Loc.T(def.diet ?? "");
            }
        }

        // The hunter's prey as the food web sees it: its list and nothing else (FoodWeb.IsPrey)
        private static string Prey(SpeciesDefinition def, int max) =>
            def.prey is { Count: > 0 } ? Loc.F("{0}, on its tile or next to it", Names(def.prey, max)) : Loc.T("none");

        // The other side of the food web, for the Encyclopedia: the species living at the same time
        // that hunt this one (FoodWeb.IsPrey) and that live on it (FoodWeb.IsHost); empty lines left out
        public static IEnumerable<string> Enemies(SpeciesDefinition def, int max = 12)
        {
            if (def == null || GameDataLoader.Species == null) yield break;
            var mates = GameDataLoader.Species.Where(o => o != null && o.id != def.id && Overlap(o, def)).ToList();
            var hunters = mates.Where(o => FoodWeb.IsPrey(o, def)).Select(o => o.commonName);
            var parasites = mates.Where(o => o.diet == "Parasite" && FoodWeb.IsHost(o, def)).Select(o => o.commonName);
            if (hunters.Any()) yield return Loc.F("Hunted by: {0}", Names(hunters, max));
            if (parasites.Any()) yield return Loc.F("Parasites: {0}", Names(parasites, max));
        }

        private static int Age(string age, int empty) =>
            string.IsNullOrEmpty(age) ? empty : System.Enum.TryParse(age, true, out GeologicalAge a) ? (int)a : 0;
        private static bool Overlap(SpeciesDefinition a, SpeciesDefinition b) =>
            Age(a.firstAge, 0) <= Age(b.lastAge, (int)GeologicalAge.Quaternary)
            && Age(b.firstAge, 0) <= Age(a.lastAge, (int)GeologicalAge.Quaternary);

        // species ids, common names and groups, by name; past max, "and N more"
        private static string Names(IEnumerable<string> tokens, int max = 6)
        {
            var names = (tokens ?? Enumerable.Empty<string>())
                .Select(t => GameDataLoader.GetSpecies(t) is { } s ? Loc.T(s.commonName) : Loc.T(t))
                .Distinct().ToList();
            if (names.Count == 0) return Loc.T("none");
            return names.Count > max ? Loc.F("{0} and {1} more", string.Join(", ", names.Take(max)), names.Count - max)
                                     : string.Join(", ", names);
        }

        private static string Habitats(SpeciesDefinition def) =>
            def.habitats is { Count: > 0 }
                ? string.Join(", ", def.habitats.Select(h => System.Enum.TryParse(h, out TerrainKind k) ? EraFlora.DisplayName(k) : h))
                : Loc.T("a suitable tile");

    }
}
