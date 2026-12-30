using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Progression
{
    // Every group a player owns costs EP each turn, taken with the turn's income (ProgressionManager
    // for the human, AiPlayers for the others): PerItem (a third of an EP) for each Functions and
    // Behaviors item its species has (EvolutionManager.TraitsOf), so the more a species has evolved
    // the dearer each group of it. Items the player has switched off (EvolutionManager.SetOff) aren't
    // the species' and cost nothing. Each group's share is kept in fractions and the player's total
    // rounded once (For), so every item counts. Flat EP, not grown with the periods.
    // None at all for a group in its own habitats: on a tile whose terrain or present-day biome its
    // species lists (InHabitat; as SpeciesColonies.FitsHabitat), fliers by the ground below them,
    // and none on a habitat center's tile (anyone's: it feeds and spares every animal there too).
    // Some Functions and Behaviors items make it nothing on some ground (TraitEffects.upkeepFreeAt),
    // canadian_shield on and next to its habitat centers (red_beds_of_perm on dry land, amazon_rivers on rivers: RealmAbilities.UpkeepFree), and polar_night halves it.
    // When a player's EP is below 0 and still falling (the income doesn't cover the upkeep), their
    // groups die out, the costliest first (the weakest of those first), until the EP grows again.
    public static class Upkeep
    {
        public const float PerItem = 1f / 3f;

        // The items `def` has (switched-off ones aside): `owner`'s (each player has their own), the human's if null
        public static int Items(SpeciesDefinition def, Player owner = null)
        {
            var evolution = EvolutionManager.Instance;
            return def == null || evolution == null ? 0 : evolution.TraitsOf(owner?.Index ?? -1, def.id)?.Count ?? 0;
        }

        // EP a turn for a group of `def` (the human's)
        public static float Exact(SpeciesDefinition def) => Items(def) * PerItem;
        // ... owned by `owner`: halved with polar_night (RealmAbilities.HalfUpkeep)
        public static float Exact(SpeciesDefinition def, Player owner)
        {
            float ep = Items(def, owner) * PerItem;
            return RealmAbilities.Has(owner, RealmAbilities.HalfUpkeep) ? ep / 2f : ep;
        }
        // halved in the sky or underground with pterosaur_colony or burrow_town (World/WonderRewards)
        public static float Exact(ColonyGroup g) => ExactAt(g, g?.Cell);
        // ... were it on `cell` (a tile it might move to: MovePathView's badge)
        public static float ExactAt(ColonyGroup g, HexCell cell)
        {
            if (g == null || cell == null) return 0f;
            if (InHabitat(g.Definition, cell)) return 0f; // at home: its own habitats
            if (TerritoryManager.Instance?.CenterAt(cell) != null) return 0f; // on a habitat center's tile, which keeps it as it feeds it (Diets)
            if (RealmAbilities.UpkeepFree(g, cell)) return 0f; // canadian_shield, red_beds_of_perm, amazon_rivers: where they stand
            if (g.Owner != null && TraitBonuses.OnPlace(cell, TraitBonuses.Effects(g).upkeepFreeAt)) return 0f; // its items: none on this ground
            if (g.Owner != null && cell == g.Cell && TraitBonuses.Effects(g).upkeepFree) return 0f; // its items: none while it's cold, dry... where it stands
            if (Bioworks.UpkeepFree(g, cell)) return 0f; // a foram bank of its owner's on or next to its tile
            float ep = Exact(g.Definition, g.Owner);
            return WonderRewards.HalfUpkeep(g) ? ep / 2f : ep;
        }

        // Whether `cell` is one of `def`'s habitats (its terrain or its present-day biome listed)
        public static bool InHabitat(SpeciesDefinition def, HexCell cell) =>
            def?.habitats != null && cell?.Terrain != null &&
            (def.habitats.Contains(cell.Terrain.kind.ToString()) || def.habitats.Contains(cell.Biome.ToString()));

        // The same in whole EP, as shown on a tile or a badge (at least 1 where there is any)
        public static int Of(SpeciesDefinition def) => Whole(Exact(def));
        public static int Of(SpeciesDefinition def, Player owner) => Whole(Exact(def, owner));
        public static int Of(ColonyGroup g) => Whole(Exact(g));
        public static int At(ColonyGroup g, HexCell cell) => Whole(ExactAt(g, cell));
        private static int Whole(float ep) => ep <= 0f ? 0 : Mathf.Max(1, Mathf.RoundToInt(ep));

        // EP a turn for all of `player`'s groups
        public static int For(Player player) => player == null ? 0 : Mathf.RoundToInt(Owned(player).Sum(g => Exact(g)));

        // "2.3": a share in tenths of an EP
        public static string Text(float ep) => ep.ToString("0.#", System.Globalization.CultureInfo.InvariantCulture);

        private static IEnumerable<ColonyGroup> Owned(Player player)
        {
            var colonies = SpeciesColonies.Instance;
            return colonies == null ? Enumerable.Empty<ColonyGroup>()
                : colonies.Groups.Where(g => g != null && g.Owner != null && g.Owner.Index == player.Index);
        }

        // After the turn's income and upkeep: while `points` is below 0 and `income` (what the next
        // turn brings before upkeep) doesn't cover the upkeep, the costliest group dies out. Not while
        // a save is being loaded (its turn begins again, but nothing has happened).
        public static void Settle(Player player, int points, Func<int> income)
        {
            if (player == null || points >= 0 || TurnManager.Restoring) return;
            var lost = new List<string>();
            while (true)
            {
                int upkeep = For(player);
                if (upkeep == 0 || income() - upkeep > 0) break;
                var g = Owned(player).OrderByDescending(x => Exact(x)).ThenBy(x => x.Hp).First();
                lost.Add(Loc.T(g.Definition.commonName));
                Combat.ReportFor(g, Loc.F("{0} died out: your EP is below 0 and the upkeep of your animals is more than you earn.", Loc.T(g.Definition.commonName)));
                EvolutionManager.Instance?.RemoveCopy(g);
                SpeciesColonies.Instance?.DespawnColony(g);
                TerritoryManager.Instance?.Refresh();
            }
            if (lost.Count > 0) Debug.Log($"[Upkeep] {player.Index}: EP {points}, {lost.Count} groups died out ({string.Join(", ", lost)})");
        }
    }
}
