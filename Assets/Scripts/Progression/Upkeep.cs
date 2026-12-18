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
    // for the human, AiPlayers for the others): 1 EP, plus 1 for each species before it in its line
    // back to the first single-celled animals (EvolutionData's links: one of the three starting
    // protists costs 1, a species two evolutions from one 3). Flat EP, not grown with the periods.
    // Some Functions and Behaviors items make it nothing on some ground (TraitEffects.upkeepFreeAt),
    // canadian_shield on and next to its habitat centers (ice_fortress in polar seas,
    // red_beds_of_perm on dry land, amazon_rivers on rivers: RealmAbilities.UpkeepFree), and polar_night halves it.
    // When a player's EP is below 0 and still falling (the income doesn't cover the upkeep), their
    // groups die out, the costliest first (the weakest of those first), until the EP grows again.
    public static class Upkeep
    {
        private static Dictionary<string, int> depth;

        // EP a turn for a group of `def`
        public static int Of(SpeciesDefinition def) => def == null ? 0 : 1 + Depth(def.id);
        // ... owned by `owner`: halved (rounded up) with polar_night (RealmAbilities.HalfUpkeep)
        public static int Of(SpeciesDefinition def, Player owner)
        {
            int ep = Of(def);
            return RealmAbilities.Has(owner, RealmAbilities.HalfUpkeep) ? (ep + 1) / 2 : ep;
        }
        // halved (rounded up) in the sky or underground with pterosaur_colony or burrow_town (World/WonderRewards)
        public static int Of(ColonyGroup g) => At(g, g?.Cell);
        // ... were it on `cell` (a tile it might move to: MovePathView's badge)
        public static int At(ColonyGroup g, HexCell cell)
        {
            if (g == null || cell == null) return 0;
            if (RealmAbilities.UpkeepFree(g, cell)) return 0; // canadian_shield, ice_fortress, red_beds_of_perm, amazon_rivers: where they stand
            if (g.Owner != null && TraitBonuses.OnPlace(cell, TraitBonuses.Effects(g).upkeepFreeAt)) return 0; // its items: none on this ground
            if (Bioworks.UpkeepFree(g, cell)) return 0; // a foram bank of its owner's on or next to its tile
            int ep = Of(g.Definition, g.Owner);
            return WonderRewards.HalfUpkeep(g) ? (ep + 1) / 2 : ep;
        }

        // EP a turn for all of `player`'s groups
        public static int For(Player player) => player == null ? 0 : Owned(player).Sum(Of);

        // Species before `id` in its line, back to a root of the evolution tree
        public static int Depth(string id)
        {
            if (depth == null)
            {
                depth = new Dictionary<string, int>();
                var parent = new Dictionary<string, string>();
                foreach (var l in EvolutionData.Links) parent[l.to] = l.from;
                foreach (var start in parent.Keys.Concat(parent.Values).Distinct())
                {
                    int n = 0;
                    for (var at = start; parent.TryGetValue(at, out var up) && n < 1000; at = up) n++;
                    depth[start] = n;
                }
            }
            return id != null && depth.TryGetValue(id, out int d) ? d : 0;
        }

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
                var g = Owned(player).OrderByDescending(Of).ThenBy(x => x.Hp).First();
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
