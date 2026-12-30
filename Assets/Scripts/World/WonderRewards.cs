using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using UnityEngine;

namespace NaturalHistory.World
{
    // What a biological wonder (Progression/Victory) gives the player who brings it about, for the
    // rest of the game (wonder_rewards.json, one line per reward, a wonder may have two). Every
    // reward is a number, so nama_reefs can double it (RealmAbilities.WonderRewardFactor):
    //  - once, when it is reached: items (each of the player's species gains that many random
    //    Functions or Behaviors), functions, behaviors (RealmAbilities.GiveRandomItems);
    //  - from then on, read where the game decides it: speciesCap (EvolutionManager.SpeciesCap),
    //    actions (more a turn, ColonyGroup.BeginTurn), jaws (another player's group starting a turn
    //    in the player's territory loses that share of its max HP, RealmAbilities.ClosingJaws), and
    //    the TraitEffects ones (heal, fieldHeal, guard, homeGuard, friendGuard, counterResist,
    //    counterBoost, attackBoost, starveResist, disasterResist, killHeal, evolveDiscount,
    //    breedDiscount, breedCooldown, vision), added with the realm abilities (RealmAbilities.For)
    //    and held to the same caps (TraitBonuses).
    // `where` limits a TraitEffects one to the player's groups in water, on land, under the
    // surface (the layer under it), in the sky, on tiles averaging below 5 °C ("cold"), or on one of
    // the player's bat roosts ("bat_roost": great_bat_cave's sight).
    public static class WonderRewards
    {
        [Serializable]
        public class Reward
        {
            public string wonder, kind, where;
            public string arg; // a place for restoreAt (TreeTasks.PlaceIs names: "Wetland", "Reef"...)
            public float value;
        }

        [Serializable] private class RewardsFile { public List<Reward> rewards; }

        private static List<Reward> all;
        public static IReadOnlyList<Reward> All => all ??= Load();

        private static List<Reward> Load()
        {
            var text = Resources.Load<TextAsset>("Data/wonder_rewards");
            return text != null ? JsonUtility.FromJson<RewardsFile>(text.text)?.rewards ?? new List<Reward>() : new List<Reward>();
        }

        public static IEnumerable<Reward> Of(string wonderId) => All.Where(r => r.wonder == wonderId);

        // The rewards of the wonders `p` has brought about
        private static IEnumerable<Reward> Held(Player p)
        {
            var victory = Victory.Instance;
            if (p == null || victory == null || victory.WonderCount(p) == 0) return Enumerable.Empty<Reward>();
            return All.Where(r => victory.HasWonder(p, r.wonder));
        }

        // A reward's number for `p` (doubled with nama_reefs)
        private static float Value(Reward r, Player p) => r.value * RealmAbilities.WonderRewardFactor(p);
        private static int Count(Reward r, Player p) => Mathf.RoundToInt(Value(r, p));

        // ---------- Once ----------

        // `p` has just brought `w` about: the one-time rewards, and a message for the human
        public static void Reached(Player p, WonderDefinition w)
        {
            if (p == null || w == null) return;
            var evolution = EvolutionManager.Instance;
            int items = 0, functions = 0, behaviors = 0;
            foreach (var r in Of(w.id))
                switch (r.kind)
                {
                    case "items":     items     += Count(r, p); break;
                    case "functions": functions += Count(r, p); break;
                    case "behaviors": behaviors += Count(r, p); break;
                }
            if (evolution != null && items + functions + behaviors > 0)
                foreach (var species in evolution.CopiesOf(p).Select(c => c.species).Distinct().ToList())
                    RealmAbilities.GiveRandomItems(p, species, functions, behaviors, items, Loc.T(w.name), announce: false);
            if (p.IsHuman) ProgressionManager.Instance?.Notify(Loc.F("{0}: {1}", Loc.T(w.name), Text(w, p)));
        }

        // ---------- From then on ----------

        // The TraitEffects of `g`'s owner's wonders where g is; false if none apply
        public static bool Apply(ColonyGroup g, TraitEffects e)
        {
            bool any = false;
            foreach (var r in Held(g?.Owner))
            {
                if (!Where(r.where, g)) continue;
                any |= AddEffect(r.kind, Value(r, g.Owner), e, r.arg);
            }
            return any;
        }

        private static bool Where(string where, ColonyGroup g)
        {
            var cell = g.Cell;
            if (cell == null) return false;
            return where switch
            {
                "water" => cell.IsWater,
                "land"  => !cell.IsWater,
                "under" => g.Layer == MapLayer.Under,
                "underground" => g.Layer == MapLayer.Under && !cell.IsWater,
                "sky"   => g.Layer == MapLayer.Sky,
                "cold"  => Climate.ClimateSystem.Instance != null && Climate.ClimateSystem.Instance.Get(cell).TemperatureC < 5f,
                "bat_roost" => Bioworks.OnOwn(g, "bat_roost"),
                _       => true,
            };
        }

        // Whether `g`'s upkeep is halved where it is (Progression/Upkeep): pterosaur_colony in the sky,
        // burrow_town underground
        public static bool HalfUpkeep(ColonyGroup g) => g != null && Held(g.Owner).Any(r => r.kind == "halfUpkeep" && Where(r.where, g));

        // More actions a turn for `p`'s groups (ColonyGroup.BeginTurn)
        public static int Actions(Player p) => Held(p).Where(r => r.kind == "actions").Sum(r => Count(r, p));

        // More species `player` may hold at once (EvolutionManager.SpeciesCap)
        public static int SpeciesCap(int player)
        {
            var p = PlayerManager.Instance?.Players?.FirstOrDefault(x => x.Index == player);
            return Held(p).Where(r => r.kind == "speciesCap").Sum(r => Count(r, p));
        }

        // The share of max HP another player's group loses starting a turn in `holder`'s territory
        public static float Jaws(Player holder) => Held(holder).Where(r => r.kind == "jaws").Sum(r => Value(r, holder));

        // ---------- Words ----------

        // What `w` gives `p` (its numbers doubled with nama_reefs), in the current language
        public static string Text(WonderDefinition w, Player p = null) =>
            string.Join("; ", Of(w.id).Select(r => Line(r, p)).Where(s => !string.IsNullOrEmpty(s)));

        private static string Line(Reward r, Player p)
        {
            float v = Value(r, p);
            int n = Mathf.RoundToInt(v), pc = Mathf.RoundToInt(v * 100f);
            string what = r.kind switch
            {
                "items"          => Loc.F("each of your species gains {0} random Functions or Behaviors", n),
                "functions"      => Loc.F("each of your species gains {0} random Functions", n),
                "behaviors"      => Loc.F("each of your species gains {0} random Behaviors", n),
                "speciesCap"     => Loc.F("room for {0} more species at once", n),
                "actions"        => Loc.F("+{0} actions a turn for all your animals", n),
                "jaws"           => Loc.F("other players' groups that start a turn in your territory lose {0}% of their max HP", pc),
                "attackBoost"    => Loc.F("+{0}% attack", pc),
                "evolveDiscount" => Loc.F("evolving costs {0}% less EP", pc),
                "halfUpkeep"     => Loc.T("half the upkeep"),
                _                => null,
            };
            if (what == null)
            {
                var e = new TraitEffects();
                if (AddEffect(r.kind, v, e, r.arg)) what = TraitBonuses.EffectLines(e, true).FirstOrDefault();
            }
            if (string.IsNullOrEmpty(what)) return null;
            return r.where switch
            {
                "water" => Loc.F("in water: {0}", what),
                "land"  => Loc.F("on land: {0}", what),
                "under" => Loc.F("underground and on the seabed: {0}", what),
                "underground" => Loc.F("underground: {0}", what),
                "sky"   => Loc.F("in the sky: {0}", what),
                "cold"  => Loc.F("below 5 °C: {0}", what),
                "bat_roost" => Loc.F("on your bat roosts: {0}", what),
                _       => what,
            };
        }

        // Adds a TraitEffects reward's number to `e`; false for a kind that isn't one
        private static bool AddEffect(string kind, float v, TraitEffects e, string arg = null)
        {
            switch (kind)
            {
                case "heal":           e.heal += v; break;
                case "fieldHeal":      e.fieldHeal += v; break;
                case "guard":          e.guard += v; break;
                case "homeGuard":      e.homeGuard += v; break;
                case "friendGuard":    e.friendGuard += v; break;
                case "counterResist":  e.counterResist += v; break;
                case "counterBoost":   e.counterBoost += v; break;
                case "attackBoost":    e.attackBoost += v; break;
                case "starveResist":   e.starveResist += v; break;
                case "disasterResist": e.disasterResist += v; break;
                case "killHeal":       e.killHeal += v; break;
                case "evolveDiscount": e.evolveDiscount += v; break;
                case "breedDiscount":  e.breedDiscount += v; break;
                case "breedCooldown":  e.breedCooldown += Mathf.RoundToInt(v); break;
                case "vision":         e.vision += Mathf.RoundToInt(v); break;
                // the items' signature effects, a wonder giving one to all the player's animals
                case "freeHunt":       e.freeHunt = true; break;
                case "freeBreed":      e.freeBreed = true; break;
                case "breedEveryTurn": e.breedEveryTurn = true; break;
                case "kinBreedRefund": e.kinBreedRefund = true; break;
                case "riverBreedFree": e.riverBreedFree = true; break;
                case "evolveHalf":     e.evolveHalf = true; break;
                case "foundKeeps":     e.foundKeeps = true; break;
                case "holdImmune":     e.holdImmune = true; break;
                case "swallowImmune":  e.swallowImmune = true; break;
                case "ambushImmune":   e.ambushImmune = true; break;
                case "counterHalf":    e.counterHalf = true; break;
                case "kinGuard":       e.kinGuard = true; break;
                case "kinStrength":    e.kinStrength = true; break;
                case "bigGame":        e.bigGame = true; break;
                case "forestCloak":    e.forestCloak = true; break;
                case "groundFinds":    e.groundFinds = true; break;
                case "desertAdapted":  e.desertAdapted = true; break;
                case "coldAdapted":    e.coldAdapted = true; break;
                case "shallowSea":     e.swim = true; break;
                case "underMoves":     e.underMoves = true; break;
                case "restoreAt":      if (string.IsNullOrEmpty(arg)) return false; if (!e.restoreAt.Contains(arg)) e.restoreAt.Add(arg); break;
                default: return false;
            }
            return true;
        }
    }
}
