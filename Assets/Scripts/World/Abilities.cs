using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Progression;
using UnityEngine;

namespace NaturalHistory.World
{
    [Serializable]
    public class AbilityDefinition
    {
        public string id, name, description;
        public List<string> unlockFunctions = new(); // any one of these Functions (morphology) unlocks it
        public List<string> unlockBehaviors = new(); // or any one of these Behaviors (ethology)
        public List<string> groups = new();          // species.json groups that have it
        public List<string> species = new();         // and single species
        public List<string> tags = new();            // and species with one of these species.json tags
        public string gene;                          // and species expressing this gene
        public float minGene;                        //   at least this much
        public string type;                          // its attack or defense type (DamageTypes), "" for none
        // what it does in a fight through its type, for the abilities with no code of their own (TypedAbilities)
        public bool strikes;                         // its attacks and counterattacks are of its type
        public string onHit, onTouch;                // "poison" / "hold": on a target it hits / on whatever attacks it
        public bool withFriend;                      //   only with a friend next to it (or its target)
        public bool NeedsUnlock => unlockFunctions.Count > 0 || unlockBehaviors.Count > 0;
    }

    [Serializable]
    public class AbilitiesFile { public List<AbilityDefinition> abilities; }

    // Special abilities of animals, as in the real ones (Resources/Data/abilities.json): a species can
    // have none, one or several. They change no damage numbers: in a fight they work through their
    // type (DamageTypes, TypedAbilities): teeth, talons, tusks, clubs, a pack or a swarm make its
    // attacks and counterattacks of their type; armour, a hide or a coat give it a defense type; and
    // stuns, holds and poisons take hold unless the other animal's defenses stop their type.
    //  venom, stinging cells, disease   its hits poison; stinging cells poison attackers too
    //  poisonous, reflex bleeding, venomous spines   whatever attacks it is poisoned
    //  electric shock, sticky web, constriction, grasping arms, stunning clicks   hits stun or hold
    //  chemical spray, slime, blood squirt, itching hairs, a flash, eyespots   attackers are held
    //  ink cloud, silt cloud        escapes to a free tile next to it when attacked (Ink)
    //  burrow                       the attack misses, once a turn, unless the attacker has electric sense
    //  spines, placoid scales       twice the counterattack (Combat.SpineFactor): the only abilities that change a number
    //  roll up, shell, inflation, slime   can't be swallowed whole (a crushing bite still can);
    //                               herds and schools neither, with a friend next to them
    //  ambush                       no counterattack before it has moved that turn
    //  vigilance                    can't be ambushed
    //  trample                      hits a second foreign group on the target tile
    //  swarm, blood feeding         attack animals of any bigger size; blood feeding heals by its bites
    //  regeneration, autotomy, dormancy, blubber, prolific, sprint   healing, surviving, breeding, moving
    //  echolocation, electroreception, keen eyes   see a tile further (FogOfWar); the first two see
    //                               through camouflage and ink, electroreception through burrows too
    //  camouflage                   unseen in its own habitats, like protective colouring (Combat.Cloaked)
    //  trap                         a web, a lure or a pit: its prey that moves onto its tile or next
    //                               to it is eaten there, once a turn (Combat.Trapped, ColonyGroup.MoveAlong)
    //  thanatosis                   plays dead: the first predator to go for it in a turn gives up
    //  climbing                     the only way afoot up or down a sheer cliff or a waterfall
    //                               (ColonyGroup.CrossesCliff); a glider manages the same drop down
    // Some need a Function or Behavior first: a player's groups use them only once their species has
    // acquired it (unless the species can't acquire it at all); wild groups always have them. And
    // the other way round: a player's species that acquires an ability's item has that ability too,
    // even if its real counterpart hasn't (Gained): venom glands make any animal venomous.
    public static class Abilities
    {
        public const string Venom = "venom", StingingCells = "stinging_cells", Poisonous = "poisonous",
                            ElectricShock = "electric_shock", StickyWeb = "sticky_web", InkCloud = "ink_cloud",
                            ChemicalSpray = "chemical_spray", Spines = "spines", RollUp = "roll_up",
                            TailWeapon = "tail_weapon", PackHunting = "pack_hunting", Ambush = "ambush",
                            Constriction = "constriction", Regeneration = "regeneration", Autotomy = "autotomy",
                            Echolocation = "echolocation", Electroreception = "electroreception", KeenEyes = "keen_eyes",
                            Camouflage = "camouflage", Burrow = "burrow", ShellRetreat = "shell_retreat",
                            Herding = "herding", Schooling = "schooling", Vigilance = "vigilance", Charge = "charge",
                            CrushingBite = "crushing_bite", Trample = "trample", Sprint = "sprint", Swarm = "swarm",
                            BloodFeeding = "blood_feeding", Disease = "disease", Dormancy = "dormancy",
                            Blubber = "blubber", Prolific = "prolific",
                            Inflation = "inflation", Thanatosis = "thanatosis", ReflexBleeding = "reflex_bleeding",
                            BloodSquirt = "blood_squirt", Slime = "slime", Bioluminescence = "bioluminescence",
                            SiltCloud = "silt_cloud", Trap = "trap", PlacoidScales = "placoid_scales",
                            Phagocytosis = "phagocytosis", Toxicysts = "toxicysts", Encystment = "encystment",
                            Flagellum = "flagellum", Contractile = "contractile", Climbing = "climbing",
                            Aposematism = "aposematism", MimicryRing = "mimicry_ring";

        private static List<AbilityDefinition> all;
        private static readonly Dictionary<string, List<AbilityDefinition>> bySpecies = new();

        public static IReadOnlyList<AbilityDefinition> All
        {
            get
            {
                if (all != null) return all;
                var asset = Resources.Load<TextAsset>("Data/abilities");
                all = asset != null ? JsonUtility.FromJson<AbilitiesFile>(asset.text)?.abilities ?? new() : new();
                if (asset == null) Debug.LogWarning("[Abilities] Resources/Data/abilities.json not found.");
                return all;
            }
        }

        private static float Gene(SpeciesDefinition def, string id)
        {
            if (def.genes == null) return 0f;
            foreach (var g in def.genes) if (g.gene == id) return g.expression;
            return 0f;
        }

        public static AbilityDefinition Get(string id) => All.FirstOrDefault(a => a.id == id);

        // Every ability the species has (unlocked or not)
        public static IReadOnlyList<AbilityDefinition> Of(SpeciesDefinition def)
        {
            if (def == null) return Array.Empty<AbilityDefinition>();
            if (bySpecies.TryGetValue(def.id, out var list)) return list;
            list = All.Where(a => a.species.Contains(def.id) || a.groups.Contains(def.group ?? "")
                               || (def.tags != null && a.tags.Any(def.tags.Contains))
                               || (!string.IsNullOrEmpty(a.gene) && Gene(def, a.gene) >= a.minGene)).ToList();
            bySpecies[def.id] = list;
            return list;
        }

        // The group's abilities (unlocked or not): its species' own, and for a player's group the
        // ones its player's items of the species give it besides (Gained)
        public static IReadOnlyList<AbilityDefinition> Of(ColonyGroup g)
        {
            if (g?.Definition == null) return Array.Empty<AbilityDefinition>();
            var own = Of(g.Definition);
            var gained = Gained(g.Definition, g.Owner != null ? g.Owner.Index : EvolutionManager.WildPlayer); // (the wild's: only what it learnt, Imitation)
            return gained.Count == 0 ? own : own.Concat(gained).ToList();
        }

        // The abilities `player`'s items of `def` give it that its species hasn't by nature: each
        // one whose unlocking Function or Behavior they have acquired, and each it has taken in by
        // engulfing (SpeciesTraits.absorbed: Absorb) or learning (World/Imitation) (player: -1 the
        // human's; the wild, EvolutionManager.WildPlayer, has only what it learnt: its items are its own)
        private static readonly Dictionary<(int player, string species), (int version, List<AbilityDefinition> list)> gained = new();
        public static List<AbilityDefinition> Gained(SpeciesDefinition def, int player = -1)
        {
            if (def == null) return new();
            var key = (player, def.id);
            if (gained.TryGetValue(key, out var known) && known.version == TraitBonuses.Version) return known.list;
            var traits = EvolutionManager.Instance == null ? null
                       : EvolutionManager.Instance.TraitsOf(player, player == EvolutionManager.WildPlayer ? EvolutionManager.WildShared : def.id);
            var own = Of(def);
            var list = traits == null ? new List<AbilityDefinition>()
                : All.Where(a => !own.Contains(a) && (traits.absorbed.Contains(a.id) || (a.NeedsUnlock && player != EvolutionManager.WildPlayer
                                 && (a.unlockFunctions.Any(traits.functions.Contains) || a.unlockBehaviors.Any(traits.behaviors.Contains))))).ToList();
            gained[key] = (TraitBonuses.Version, list);
            return list;
        }

        // `eater` (a player's group) has engulfed `prey`: its player's species takes in one of the
        // prey's abilities it hasn't got, at random, for good (SpeciesTraits.absorbed); its name, or null
        public static string Absorb(ColonyGroup eater, ColonyGroup prey, System.Random rng)
        {
            var evolution = EvolutionManager.Instance;
            if (eater?.Owner == null || eater.Definition == null || prey?.Definition == null || evolution == null) return null;
            var options = Of(prey).Where(a => Has(prey, a.id) && !Has(eater, a.id)).ToList();
            if (options.Count == 0) return null;
            var pick = options[rng.Next(options.Count)];
            evolution.TraitsOf(eater.Owner.Index, eater.Definition.id).absorbed.Add(pick.id);
            ProgressionManager.Instance?.ItemsAcquired(); // its groups' abilities change (TraitBonuses.Version)
            return Loc.T(pick.name);
        }

        // Whether the group can use the ability now
        public static bool Has(ColonyGroup g, string id)
        {
            if (g == null || g.Definition == null) return false;
            foreach (var a in Of(g.Definition))
                if (a.id == id) return g.Owner == null || Unlocked(g.Definition, a, g.Owner.Index);
            return Gained(g.Definition, g.Owner != null ? g.Owner.Index : EvolutionManager.WildPlayer).Any(a => a.id == id);
        }

        // Unlocked for the players' groups of the species: it needs nothing, its species has acquired
        // one of the items that unlock it, or it can't acquire any of them (then it's innate)
        // player: whose items count (an AI player's own; -1 the human's)
        public static bool Unlocked(SpeciesDefinition def, AbilityDefinition a, int player = -1)
        {
            if (!a.NeedsUnlock) return true;
            var progression = ProgressionManager.Instance;
            var traits = EvolutionManager.Instance != null ? EvolutionManager.Instance.TraitsOf(player, def.id) : null;
            if (progression == null || traits == null) return true;
            bool any = false;
            foreach (var id in a.unlockFunctions)
            {
                var node = progression.Morphology.Get(id);
                if (node == null || !EvolutionData.CanAcquire(def, node, true)) continue;
                any = true;
                if (traits.functions.Contains(id)) return true;
            }
            foreach (var id in a.unlockBehaviors)
            {
                var node = progression.Ethology.Get(id);
                if (node == null || !EvolutionData.CanAcquire(def, node, false)) continue;
                any = true;
                if (traits.behaviors.Contains(id)) return true;
            }
            return !any;
        }

        // Whether the species' players have to unlock it: it lists an item the species can acquire
        public static bool RequiresUnlock(SpeciesDefinition def, AbilityDefinition a)
        {
            if (!a.NeedsUnlock) return false;
            var progression = ProgressionManager.Instance;
            if (progression == null) return true;
            return a.unlockFunctions.Any(id => progression.Morphology.Get(id) is { } n && EvolutionData.CanAcquire(def, n, true))
                || a.unlockBehaviors.Any(id => progression.Ethology.Get(id) is { } n && EvolutionData.CanAcquire(def, n, false));
        }

        // What unlocks it, for the cards: "Function: Venom glands" / "Behavior: Silk traps", joined by "or"
        public static string UnlockText(AbilityDefinition a)
        {
            var progression = ProgressionManager.Instance;
            var parts = new List<string>();
            foreach (var id in a.unlockFunctions)
                parts.Add(Loc.F("Function: {0}", Loc.T(progression?.Morphology.Get(id)?.displayName ?? id)));
            foreach (var id in a.unlockBehaviors)
                parts.Add(Loc.F("Behavior: {0}", Loc.T(progression?.Ethology.Get(id)?.displayName ?? id)));
            return string.Join(" " + Loc.T("or") + " ", parts);
        }

        // Its description, then its type's counters (DamageTypes.Brief)
        public static string Text(AbilityDefinition a) =>
            Loc.T(a.description) + (string.IsNullOrEmpty(a.type) ? "" : "\n   " + DamageTypes.Brief(a.type));

        // The species' abilities for a card, one per line: name, what it does, and, for a player's
        // species, what it still needs (owned: judged for `player`'s groups, -1 the human's), then
        // the ones that player's items give it besides (Gained)
        public static string Describe(SpeciesDefinition def, bool owned, int player = -1)
        {
            var list = Of(def);
            var extra = owned ? Gained(def, player) : new List<AbilityDefinition>();
            if (list.Count == 0 && extra.Count == 0) return "";
            var lines = new List<string>();
            foreach (var a in list)
            {
                string line = $"• {Loc.T(a.name)}: {Text(a)}";
                if (RequiresUnlock(def, a) && !(owned && Unlocked(def, a, player)))
                    line += "\n   " + (owned ? Loc.F("Locked: needs {0}", UnlockText(a)) : Loc.F("Players need {0}", UnlockText(a)));
                lines.Add(line);
            }
            foreach (var a in extra)
                lines.Add($"• {Loc.T(a.name)}: {Text(a)}\n   " + Loc.F("Gained with {0}", UnlockText(a)));
            return Loc.T("Abilities") + "\n" + string.Join("\n", lines);
        }

        // What the abilities of others have done to the group: poisoned, held or stunned ("" if neither)
        // Tiles more it sees (FogOfWar.Vision)
        public static int VisionBonus(ColonyGroup g) =>
            ((Has(g, Echolocation) || Has(g, Electroreception) || Has(g, KeenEyes)) ? 1 : 0);

        // Turns between births: one fewer for prolific breeders, and fewer with the species' items
        // (TraitEffects.breedCooldown), but at least one
        public static int ReproduceCooldown(ColonyGroup g, int normal) =>
            Mathf.Max(1, (Has(g, Prolific) ? normal - 1 : normal) - TraitBonuses.Effects(g).breedCooldown);

        public static string Status(ColonyGroup g)
        {
            var parts = new List<string>();
            if (g.PoisonTurns > 0)
                parts.Add(Loc.F(g.PoisonTurns == 1 ? "Poisoned: loses {0} HP next turn" : "Poisoned: loses {0} HP a turn for {1} turns",
                                Mathf.CeilToInt(g.PoisonPerTurn), g.PoisonTurns));
            if (g.HeldTurns > 0) parts.Add(Loc.T("Held or stunned: half its actions next turn"));
            if (g.NoHealTurns > 0) parts.Add(Loc.T("Can't heal next turn"));
            return string.Join("\n", parts);
        }
    }
}
