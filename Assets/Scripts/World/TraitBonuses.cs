using System.Collections.Generic;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Progression;
using UnityEngine;

namespace NaturalHistory.World
{
    // What the Functions and Behaviors items a player's species has acquired do for its groups
    // (tools/trees/bonuses.py chooses each from what the item is):
    //  - effects (TreeNodeDefinition.effects, most items): healing, resisting poison, hunger and
    //    disasters, taking less damage at home or among friends, cheaper or quicker breeding, cheaper
    //    evolution, eating without ending the turn, EP income... summed over the items to the caps in
    //    Effects, and applied in ColonyGroup.Stats, Combat, DisasterEffects, FogOfWar,
    //    EvolutionManager and ProgressionManager
    //  - signature effects (about fifty items, bonuses.py SIGNATURE): rules of their own, flags and
    //    place lists that don't sum but hold if any item has them: founding without losing the group,
    //    free moves over some ground, full healing in some places, taming, kin bonuses in fights,
    //    breeding every turn or for free beside kin, half-price evolving, extra discovery rewards
    //  - flat stats (TreeNodeDefinition.bonus, a few items: +1 attack, +1 defence, +2 HP or +1 action
    //    a turn). Like the base stats they grow with the era factor of the species
    //    (CombatStats.Era), so an item is worth the same share of a later species' strength.
    // A species has one set of items on the whole map (EvolutionManager.TraitsOf), so wild groups
    // get them too (EvolutionManager.WildPlayer). A group's effects also hold its player's realm abilities
    // where it stands (RealmAbilities.For), to the same caps. Version changes whenever items may
    // have changed, and ColonyGroup.Stats works its bonus out again then.
    public static class TraitBonuses
    {
        public static int Version { get; private set; }

        private static ProgressionManager hookedProgression;
        private static EvolutionManager hookedEvolution;
        private static readonly Dictionary<(int player, string species), (int version, CombatStats bonus)> cache = new();
        private static readonly Dictionary<(int player, string species), (int version, TraitEffects effects)> effectCache = new();
        private static readonly TraitEffects None = new();
        // the items of a player's species whose effects hold only on some ground (TreeNodeDefinition.at)
        private static readonly Dictionary<(int player, string species), (int version, List<TreeNodeDefinition> nodes)> placedCache = new();

        // Caps on the summed effects. Harder blows (attackBoost) and less damage taken (guard,
        // homeGuard, friendGuard) have none: the shares of less damage multiply (Add), so they never
        // reach all of it; births can get as cheap as free
        // poison and hunger never fall away altogether, however many items soften them
        private const float MaxAilmentResist = 0.75f;
        private const float MaxHeal = 0.3f, MaxFieldHeal = 0.15f, MaxResist = 1f, MaxCounterResist = 0.5f,
                            MaxCounterBoost = 1f, MaxKillHeal = 0.5f, MaxKillEp = 1f, MaxBreedDiscount = 1f,
                            MaxEvolveDiscount = 0.5f;
        private const int MaxBreedCooldown = 2, MaxVision = 2, MaxStartMoves = 2;

        // What `owner`'s items of `def` do for its groups; wild groups (no owner) have the wild's
        // items of their species (EvolutionManager.WildPlayer)
        public static TraitEffects Effects(SpeciesDefinition def, Players.Player owner) =>
            def == null ? None : Effects(def, owner?.Index ?? EvolutionManager.WildPlayer);

        // A group's: its species' items, and its player's realm abilities on its tile (RealmAbilities.For)
        public static TraitEffects Effects(ColonyGroup g)
        {
            if (g == null) return None;
            var items = Effects(g.Definition, g.Owner);
            var realm = RealmAbilities.For(g);
            var work = Bioworks.EffectsFor(g); // its owner's biowork on its tile (a tube reef, a crinoid garden...)
            var placed = Placed(g.Definition, g.Owner?.Index ?? EvolutionManager.WildPlayer);
            bool here = false;
            if (placed != null && g.Cell != null)
                foreach (var n in placed) if (Holds(g, n)) { here = true; break; }
            if (realm == null && work == null && !here) return items;
            var sum = new TraitEffects();
            Add(sum, items);
            if (here) foreach (var n in placed) if (Holds(g, n)) Add(sum, n.effects); // its items that hold on this ground, or now
            if (realm != null) Add(sum, realm);
            if (work != null) Add(sum, work);
            Cap(sum);
            return sum;
        }

        // player: the player's index (-1: the human's)
        public static TraitEffects Effects(SpeciesDefinition def, int player)
        {
            Hook();
            if (def == null) return None;
            var key = (player, def.id);
            if (effectCache.TryGetValue(key, out var known) && known.version == Version) return known.effects;

            var sum = new TraitEffects();
            var progression = ProgressionManager.Instance;
            var traits = EvolutionManager.Instance != null ? EvolutionManager.Instance.TraitsOf(player, def.id) : null;
            if (progression != null && traits != null)
            {
                // only what the species can have itself (EvolutionData.Keeps): an item kept from an
                // ancestor by an older save, or one its way of life rules out, does nothing
                foreach (var id in traits.functions) if (EvolutionData.Keeps(def, id, true)) AddUnplaced(sum, progression.Morphology.Get(id));
                foreach (var id in traits.behaviors) if (EvolutionData.Keeps(def, id, false)) AddUnplaced(sum, progression.Ethology.Get(id));
            }
            Cap(sum);
            effectCache[key] = (Version, sum);
            return sum;
        }

        private static void AddUnplaced(TraitEffects sum, TreeNodeDefinition node)
        {
            if (node != null && !Conditional(node)) Add(sum, node.effects);
        }

        // The species' items that hold only on some ground (null if none), for Effects(ColonyGroup)
        private static List<TreeNodeDefinition> Placed(SpeciesDefinition def, int player)
        {
            if (def == null) return null;
            var key = (player, def.id);
            if (placedCache.TryGetValue(key, out var known) && known.version == Version) return known.nodes;
            List<TreeNodeDefinition> nodes = null;
            var progression = ProgressionManager.Instance;
            var traits = EvolutionManager.Instance != null ? EvolutionManager.Instance.TraitsOf(player, def.id) : null;
            if (progression != null && traits != null)
            {
                void Take(TreeNodeDefinition n) { if (n?.effects != null && Conditional(n)) (nodes ??= new List<TreeNodeDefinition>()).Add(n); }
                foreach (var id in traits.functions) Take(progression.Morphology.Get(id));
                foreach (var id in traits.behaviors) Take(progression.Ethology.Get(id));
            }
            placedCache[key] = (Version, nodes);
            return nodes;
        }

        private static void Cap(TraitEffects sum)
        {
            sum.heal           = Mathf.Min(sum.heal, MaxHeal);
            sum.fieldHeal      = Mathf.Min(sum.fieldHeal, MaxFieldHeal);
            sum.poisonResist   = Mathf.Min(sum.poisonResist, MaxAilmentResist);
            sum.starveResist   = Mathf.Min(sum.starveResist, MaxAilmentResist);
            sum.disasterResist = Mathf.Min(sum.disasterResist, MaxResist);
            sum.counterResist  = Mathf.Min(sum.counterResist, MaxCounterResist);
            sum.counterBoost   = Mathf.Min(sum.counterBoost, MaxCounterBoost);
            sum.killHeal       = Mathf.Min(sum.killHeal, MaxKillHeal);
            sum.killEp         = Mathf.Min(sum.killEp, MaxKillEp);
            sum.breedDiscount  = Mathf.Min(sum.breedDiscount, MaxBreedDiscount);
            sum.evolveDiscount = Mathf.Min(sum.evolveDiscount, MaxEvolveDiscount);
            sum.breedCooldown  = Mathf.Min(sum.breedCooldown, MaxBreedCooldown);
            sum.startMoves     = Mathf.Min(sum.startMoves, MaxStartMoves);
            sum.vision         = Mathf.Min(sum.vision, MaxVision);
        }

        // An EP price for `player`'s `def` after its evolution discount
        public static int Discounted(int cost, SpeciesDefinition def, int player = -1)
        {
            if (cost <= 0 || def == null) return cost;
            return Discounted(cost, Effects(def, player).evolveDiscount);
        }

        // A price `off` (a share) less
        public static int Discounted(int cost, float off) =>
            cost <= 0 || off <= 0f ? cost : Mathf.Max(1, Mathf.RoundToInt(cost * (1f - off)));

        // EP a turn the player's species give (TraitEffects.income), grown with the periods like the prices
        public static int Income(int player, IEnumerable<string> species)
        {
            int sum = 0;
            foreach (var id in new HashSet<string>(species))
                sum += Effects(GameDataLoader.GetSpecies(id), player).income;
            return sum <= 0 ? 0 : Mathf.RoundToInt(sum * EpCosts.Factor);
        }

        // Two shares of less damage together: what the one lets through, the other cuts again
        private static float Less(float a, float b) => 1f - (1f - a) * (1f - b);

        private static void Add(TraitEffects sum, TraitEffects e)
        {
            if (e == null) return;
            sum.heal += e.heal; sum.fieldHeal += e.fieldHeal;
            sum.poisonResist += e.poisonResist; sum.starveResist += e.starveResist; sum.disasterResist += e.disasterResist;
            sum.guard = Less(sum.guard, e.guard); sum.homeGuard = Less(sum.homeGuard, e.homeGuard); sum.friendGuard = Less(sum.friendGuard, e.friendGuard);
            sum.counterResist += e.counterResist; sum.counterBoost += e.counterBoost;
            sum.killHeal += e.killHeal; sum.killEp += e.killEp;
            sum.breedDiscount += e.breedDiscount; sum.evolveDiscount += e.evolveDiscount;
            sum.breedCooldown += e.breedCooldown; sum.vision += e.vision; sum.income += e.income; sum.attackBoost += e.attackBoost; sum.startMoves += e.startMoves;
            sum.freeHunt |= e.freeHunt; sum.freeBreed |= e.freeBreed; sum.freeEvolve |= e.freeEvolve;
            sum.holdImmune |= e.holdImmune; sum.swallowImmune |= e.swallowImmune; sum.ambushImmune |= e.ambushImmune;
            sum.foundKeeps |= e.foundKeeps; sum.tame |= e.tame; sum.kinGuard |= e.kinGuard; sum.kinStrength |= e.kinStrength;
            sum.breedEveryTurn |= e.breedEveryTurn; sum.kinBreedRefund |= e.kinBreedRefund; sum.evolveHalf |= e.evolveHalf;
            sum.kinFury |= e.kinFury; sum.homeFury |= e.homeFury; sum.speciesFinds |= e.speciesFinds; sum.groundFinds |= e.groundFinds;
            sum.cloak |= e.cloak; sum.centerFreeMove |= e.centerFreeMove; sum.fungusFood |= e.fungusFood;
            sum.underMoves |= e.underMoves; sum.skyMoves |= e.skyMoves; sum.rainMoves |= e.rainMoves;
            sum.rainBreedFree |= e.rainBreedFree; sum.riverBreedFree |= e.riverBreedFree;
            sum.desertAdapted |= e.desertAdapted; sum.coldAdapted |= e.coldAdapted; sum.bigGame |= e.bigGame;
            sum.underAccess |= e.underAccess; sum.swim |= e.swim; sum.dive |= e.dive; sum.skyAccess |= e.skyAccess;
            sum.forestCloak |= e.forestCloak; sum.snowCloak |= e.snowCloak; sum.mountainClimb |= e.mountainClimb; sum.counterHalf |= e.counterHalf; sum.counterQuarter |= e.counterQuarter;
            sum.restore |= e.restore; sum.upkeepFree |= e.upkeepFree; sum.freeDisengage |= e.freeDisengage; sum.breedRange |= e.breedRange;
            sum.poisonMemory |= e.poisonMemory; sum.healBlockImmune |= e.healBlockImmune; sum.newbornShield |= e.newbornShield;
            sum.unpalatable |= e.unpalatable; sum.kinFeed |= e.kinFeed;
            if (e.disasterHalf != null) foreach (var k in e.disasterHalf) if (!sum.disasterHalf.Contains(k)) sum.disasterHalf.Add(k);
            if (e.freeMove != null) foreach (var p in e.freeMove) if (!sum.freeMove.Contains(p)) sum.freeMove.Add(p);
            if (e.restoreAt != null) foreach (var p in e.restoreAt) if (!sum.restoreAt.Contains(p)) sum.restoreAt.Add(p);
            if (e.upkeepFreeAt != null) foreach (var p in e.upkeepFreeAt) if (!sum.upkeepFreeAt.Contains(p)) sum.upkeepFreeAt.Add(p);
        }

        public const int SignatureMoves = 2; // underMoves, skyMoves, rainMoves

        // Whether moving onto `cell` takes `g` no action: ground its items cross free (freeMove), or
        // its player's habitat centers and the tiles next to them (centerFreeMove)
        public static bool FreeStep(ColonyGroup g, HexCell cell, TraitEffects e)
        {
            if (cell == null || e == null) return false;
            if (OnPlace(cell, e.freeMove)) return true;
            if (!e.centerFreeMove || g?.Owner == null || Territory.TerritoryManager.Instance == null) return false;
            var territory = Territory.TerritoryManager.Instance;
            if (territory.IsOwnCenter(cell, g.Owner)) return true;
            var grid = HexGrid.Instance;
            if (grid != null) foreach (var n in grid.GetNeighbors(cell)) if (n != null && territory.IsOwnCenter(n, g.Owner)) return true;
            return false;
        }

        // Whether `cell` is one of `places` (TreeTasks.PlaceIs names)
        public static bool OnPlace(HexCell cell, List<string> places)
        {
            if (cell == null || places == null || places.Count == 0) return false;
            foreach (var p in places) if (TreeTasks.PlaceIs(cell, p)) return true;
            return false;
        }

        // The disasters' names in a sentence ("wildfires", "floods and tsunamis")
        private static string DisasterList(List<string> kinds)
        {
            var names = new List<string>();
            foreach (var k in kinds)
                if (System.Enum.TryParse(k, out Phenomenon p)) names.Add(NaturalEvents.InSentence(Loc.T(NaturalEvents.Names[(int)p])));
            return string.Join(Loc.T(", "), names);
        }

        // Signature effects: what the places are called on the cards ("forests", "caves")
        private static string PlaceList(List<string> places) =>
            string.Join(Loc.T(" or "), System.Linq.Enumerable.Distinct(System.Linq.Enumerable.Select(places, TreeTasks.PlaceName)));

        // ---------- When an item holds (TreeNodeDefinition.when) ----------
        // The conditions, by the group's tile (its climate, ClimateSystem) or its state, and how the
        // cards say them. An item with several holds when any one does.
        public const float HighO2 = 25f, LowO2 = 17f;   // % oxygen on the tile
        public const float Hot = 20f, Cold = 10f;       // °C, the tile's annual mean
        public const float Humid = 75f, Dry = 35f;      // % relative humidity
        public static readonly Dictionary<string, string> Conditions = new()
        {
            ["highO2"] = "When oxygen is high", ["lowO2"] = "When oxygen is low",
            ["hot"] = "When it's hot", ["cold"] = "When it's cold", ["wet"] = "When it's humid", ["dry"] = "When it's dry",
            ["wounded"] = "When under half its HP", ["hungry"] = "When hungry", ["poisoned"] = "When poisoned",
            ["crowd"] = "Next to another of your groups", ["alone"] = "With none of your groups next to it",
            ["water"] = "In water", ["home"] = "In your territory", ["still"] = "While stationed",
        };

        private static bool Conditional(TreeNodeDefinition n) => n.at is { Count: > 0 } || n.when is { Count: > 0 };

        // Whether `n`'s effects hold for g where it is now: on its ground (at) and in one of its conditions (when)
        private static bool Holds(ColonyGroup g, TreeNodeDefinition n)
        {
            if (g?.Cell == null) return false;
            if (n.at is { Count: > 0 } && !OnPlace(g.Cell, n.at)) return false;
            if (n.when is not { Count: > 0 }) return true;
            foreach (var c in n.when) if (Holds(g, c)) return true;
            return false;
        }

        public static bool Holds(ColonyGroup g, string condition)
        {
            var cell = g?.Cell;
            if (cell == null) return false;
            switch (condition)
            {
                case "wounded":  return g.Hp < 0.5f * g.MaxHp;
                case "hungry":   return g.Starved; // (as of the turn's start: Diets.Starving asks the items again)
                case "poisoned": return g.PoisonTurns > 0;
                case "crowd":    return Combat.FriendNear(g, cell, null);
                case "alone":    return !Combat.FriendNear(g, cell, null);
                case "water":    return cell.IsWater;
                case "still":    return g.Stationed;
                case "home":     return g.Owner != null && Territory.TerritoryManager.Instance != null && Territory.TerritoryManager.Instance.OwnerOf(g, cell) == g.Owner;
            }
            var climate = Climate.ClimateSystem.Instance;
            if (climate == null || !climate.HasData) return false;
            var t = climate.Get(cell);
            return condition switch
            {
                "highO2" => t.O2Percent >= HighO2,
                "lowO2"  => t.O2Percent <= LowO2,
                "hot"    => t.TemperatureC >= Hot,
                "cold"   => t.TemperatureC <= Cold,
                "wet"    => t.Humidity >= Humid,
                "dry"    => t.Humidity <= Dry,
                _        => false,
            };
        }

        // "When it's cold or when oxygen is low"
        private static string WhenList(List<string> when)
        {
            var parts = new List<string>();
            foreach (var c in when) if (Conditions.TryGetValue(c, out var phrase)) parts.Add(parts.Count == 0 ? Loc.T(phrase) : MidSentence(Loc.T(phrase)));
            return string.Join(Loc.T(" or "), parts);
        }

        // The abilities an item switches on (World.Abilities: unlockFunctions / unlockBehaviors; the
        // two trees' ids are all different)
        public static List<AbilityDefinition> Unlocks(TreeNodeDefinition node)
        {
            var list = new List<AbilityDefinition>();
            if (node == null) return list;
            foreach (var a in Abilities.All)
                if (a.unlockFunctions.Contains(node.id) || a.unlockBehaviors.Contains(node.id)) list.Add(a);
            return list;
        }

        // One item's effects for the cards, one phrase each ("Heals 5% more when resting")
        // brief: the cards' short form of the long rules (hidden by its colours), the rest as they are
        // An item's: the abilities it unlocks, then its effects, each "On rivers: ..." when it holds only
        // on some ground (TreeNodeDefinition.at) and "When it's cold: ..." only then (when)
        public static List<string> EffectLines(TreeNodeDefinition node, bool brief = false)
        {
            var unlocks = Unlocks(node);
            var head = unlocks.Count == 0 ? null
                : Loc.F("Unlocks ability: {0}", string.Join(Loc.T(", "), System.Linq.Enumerable.Select(unlocks, a => Loc.T(a.name))));
            var lines = EffectLines(node?.effects, brief);
            string where = node?.at is { Count: > 0 } ? PlaceList(node.at) : null;
            string when = node?.when is { Count: > 0 } ? WhenList(node.when) : null;
            if (lines.Count > 0 && (where != null || when != null))
            {
                string Prefix(string line)
                {
                    if (where != null) line = Loc.F("On {0}: {1}", where, line);
                    if (when != null) line = Loc.F("{0}: {1}", when, where != null ? line : MidSentence(line));
                    return line;
                }
                if (brief && lines.Count > 1) // the card: the ground or the moment named once, the effects in one phrase
                {
                    for (int i = 1; i < lines.Count; i++) lines[i] = MidSentence(lines[i]);
                    lines = new List<string> { Prefix(string.Join(Loc.T(", "), lines)) };
                }
                else for (int i = 0; i < lines.Count; i++) lines[i] = Prefix(lines[i]);
            }
            if (head != null) lines.Insert(0, head);
            return lines;
        }

        // An effect line after a comma: lower case first ("Half the damage" -> "half the damage"), not
        // in German (nouns) nor where the word is an abbreviation ("EP", "HP")
        private static string MidSentence(string s) =>
            Loc.Current == "de" || s.Length < 2 || !char.IsUpper(s[0]) || char.IsUpper(s[1]) ? s : char.ToLowerInvariant(s[0]) + s.Substring(1);

        public static List<string> EffectLines(TraitEffects e, bool brief = false)
        {
            var lines = new List<string>();
            if (e == null) return lines;
            static string P(float f) => Mathf.RoundToInt(f * 100f).ToString();
            if (e.heal > 0f)           lines.Add(Loc.F("Heals {0}% more of its HP when resting", P(e.heal)));
            if (e.fieldHeal > 0f)      lines.Add(Loc.F("Heals {0}% of its HP each turn, even after acting", P(e.fieldHeal)));
            if (e.poisonResist > 0f)   lines.Add(Loc.F("{0}% less harm from poison and infection", P(e.poisonResist)));
            if (e.starveResist > 0f)   lines.Add(Loc.F("{0}% less HP lost when it finds no food", P(e.starveResist)));
            if (e.disasterResist > 0f) lines.Add(Loc.F("{0}% less harm from disasters", P(e.disasterResist)));
            if (e.guard > 0f)          lines.Add(Loc.F("{0}% less damage taken", P(e.guard)));
            else if (e.guard < 0f)     lines.Add(Loc.F("{0}% more damage taken", P(-e.guard)));
            if (e.homeGuard > 0f)      lines.Add(Loc.F("{0}% less damage taken in your territory", P(e.homeGuard)));
            if (e.friendGuard > 0f)    lines.Add(Loc.F("{0}% less damage taken with a friendly group next to it", P(e.friendGuard)));
            if (e.counterResist > 0f)  lines.Add(Loc.F("{0}% less damage back when it attacks", P(e.counterResist)));
            if (e.counterBoost > 0f)   lines.Add(Loc.F("Counterattacks {0}% harder", P(e.counterBoost)));
            if (e.attackBoost > 0f)    lines.Add(Loc.F("Attacks {0}% harder", P(e.attackBoost)));
            else if (e.attackBoost < 0f) lines.Add(Loc.F("Attacks {0}% weaker", P(-e.attackBoost)));
            if (e.startMoves > 0)      lines.Add(Loc.F(e.startMoves == 1 ? "+{0} action at the start of the turn" : "+{0} actions at the start of the turn", e.startMoves));
            if (e.killHeal > 0f)       lines.Add(Loc.F("Heals {0}% of its HP when it wipes out a foe", P(e.killHeal)));
            if (e.killEp > 0f)         lines.Add(Loc.F("{0}% more EP for wiping out a foe", P(e.killEp)));
            if (e.breedDiscount > 0f)  lines.Add(Loc.F("Reproducing costs {0}% less EP", P(e.breedDiscount)));
            if (e.evolveDiscount > 0f) lines.Add(Loc.F(brief ? "Evolving {0}% cheaper" : "Evolving this species costs {0}% less EP", P(e.evolveDiscount)));
            if (e.breedCooldown > 0)   lines.Add(Loc.F(e.breedCooldown == 1 ? "Reproduces {0} turn sooner" : "Reproduces {0} turns sooner", e.breedCooldown));
            if (e.vision > 0)          lines.Add(Loc.F(e.vision == 1 ? "Sees {0} tile further" : "Sees {0} tiles further", e.vision));
            if (e.income > 0)          lines.Add(Loc.F("+{0} EP a turn while you have the species", Mathf.RoundToInt(e.income * EpCosts.Factor)));
            if (e.freeHunt)            lines.Add(Loc.T("Eating prey doesn't end its turn"));
            if (e.freeBreed)           lines.Add(Loc.T("Reproducing takes no action"));
            if (e.freeEvolve)          lines.Add(Loc.T("Evolving takes no action"));
            if (e.holdImmune)          lines.Add(Loc.T("Can't be held or stunned"));
            if (e.swallowImmune)       lines.Add(Loc.T("Can't be swallowed whole"));
            if (e.ambushImmune)        lines.Add(Loc.T("Can't be ambushed"));
            if (e.foundKeeps)          lines.Add(Loc.T("Settling a habitat center costs EP instead of the group, which stays"));
            if (e.freeMove?.Count > 0) lines.Add(Loc.F("Moving onto {0} takes no action", PlaceList(e.freeMove)));
            if (e.restoreAt?.Count > 0) lines.Add(Loc.F("Resting a turn on {0} heals it to full", PlaceList(e.restoreAt)));
            if (e.upkeepFreeAt?.Count > 0) lines.Add(Loc.F("No EP upkeep on {0}", PlaceList(e.upkeepFreeAt)));
            if (e.tame)                lines.Add(Loc.T(brief ? "Can tame a wild neighbour for EP" : "Can tame a wild group next to it for EP: it joins you"));
            if (e.kinGuard)            lines.Add(Loc.F("+{0} defense for each of your groups of its species next to it", Combat.KinBonus));
            if (e.kinStrength)         lines.Add(Loc.F("+{0} attack for each of your groups of its species next to it", Combat.KinBonus));
            if (e.breedEveryTurn)      lines.Add(Loc.T("Reproduces with no wait, but each group once a turn"));
            if (e.kinBreedRefund)      lines.Add(Loc.T("Reproducing next to another of your groups of its species costs no EP"));
            if (e.evolveHalf)          lines.Add(Loc.T("Evolving this species costs half the EP"));
            if (e.kinFury)             lines.Add(Loc.T("Three times the attack on animals of its own species"));
            if (e.homeFury)            lines.Add(Loc.T("Twice the attack on your own centers and bioworks"));
            if (e.speciesFinds)        lines.Add(Loc.T("One more reward for each new species it discovers"));
            if (e.groundFinds)         lines.Add(Loc.T("One more reward for each new kind of ground it discovers"));
            if (e.cloak && brief)      lines.Add(Loc.T("Hard to spot"));
            else if (e.cloak)          lines.Add(Loc.T("Hidden: other players can't see it and AI players and wild animals don't attack it; its attacks are ambushes. Echolocation and electroreception see through it"));
            if (e.centerFreeMove)      lines.Add(Loc.T("Moving onto your habitat centers and the tiles next to them takes no action"));
            if (e.fungusFood)          lines.Add(Loc.T("Fungi on or next to its tile are food: it doesn't go hungry there"));
            if (e.underMoves)          lines.Add(Loc.F("+{0} actions on a turn it starts underground or on the seabed", SignatureMoves));
            if (e.skyMoves)            lines.Add(Loc.F("+{0} actions on a turn it starts in the sky", SignatureMoves));
            if (e.rainMoves)           lines.Add(Loc.F("+{0} actions on a turn it starts in the rain", SignatureMoves));
            if (e.rainBreedFree)       lines.Add(Loc.T("Reproducing in the rain costs no EP"));
            if (e.riverBreedFree)      lines.Add(Loc.T("Reproducing on a river or waterfall costs no EP"));
            if (e.desertAdapted)       lines.Add(Loc.T("Deserts aren't unsuited ground for it"));
            if (e.coldAdapted)         lines.Add(Loc.T("Tundra, ice and mountains aren't unsuited ground for it, and it can climb mountains"));
            if (e.bigGame)             lines.Add(Loc.F("Can attack animals up to {0} times smaller than itself", Mathf.RoundToInt(Combat.BigGameRatio)));
            if (e.disasterHalf?.Count > 0) lines.Add(Loc.F("Half the harm from {0}", DisasterList(e.disasterHalf)));
            if (e.underAccess)         lines.Add(Loc.T("Can go underground"));
            if (e.swim)                lines.Add(Loc.T("Can swim out onto the shallow sea along the coast and onto lakes, unharmed"));
            if (e.dive)                lines.Add(Loc.T("Can dive to the bed of shallow water, but loses all its HP if it ends a turn there"));
            if (e.skyAccess)           lines.Add(Loc.T("Can rise into the sky, but without wings it loses all its HP if it ends a turn there"));
            if (e.forestCloak && brief) lines.Add(Loc.T("Unseen in forests and jungle"));
            else if (e.forestCloak)    lines.Add(Loc.T("Unseen in forests and jungle: other players can't see it there and AI players and wild animals don't attack it; its attacks there are ambushes"));
            if (e.snowCloak && brief)  lines.Add(Loc.T("Unseen on ice and tundra"));
            else if (e.snowCloak)      lines.Add(Loc.T("Unseen on ice and tundra: other players can't see it there and AI players and wild animals don't attack it; its attacks there are ambushes"));
            if (e.mountainClimb)       lines.Add(Loc.T("Can climb mountains"));
            if (e.counterHalf)         lines.Add(Loc.T("Half the damage back when it attacks"));
            if (e.counterQuarter)      lines.Add(Loc.T("A quarter of the damage back when it attacks"));
            if (e.restore)             lines.Add(Loc.T("Resting a turn heals it to full"));
            if (e.upkeepFree)          lines.Add(Loc.T("No EP upkeep"));
            if (e.freeDisengage)       lines.Add(Loc.T("Stepping away from a foe next to it takes no action"));
            if (e.breedRange)          lines.Add(Loc.T("Its young can be put down up to two tiles away"));
            if (e.poisonMemory)        lines.Add(Loc.T(brief ? "Poisoned once by a species, immune to it after" : "Once a species has poisoned it, that species' poison never takes hold of it again"));
            if (e.healBlockImmune)     lines.Add(Loc.T("Nothing stops it healing"));
            if (e.newbornShield)       lines.Add(Loc.F("Its newborn groups take half the damage for {0} turns", ColonyGroup.NewbornTurns));
            if (e.unpalatable)         lines.Add(Loc.T("AI players and wild animals that have learnt to fear warning colours don't attack it"));
            if (e.kinFeed)             lines.Add(Loc.T("Doesn't go hungry while a group of its species next to it finds food"));
            return lines;
        }

        // The bonus `owner`'s groups of `def` get, era factor included (wild groups: the wild's items of it)
        public static CombatStats For(SpeciesDefinition def, Players.Player owner)
        {
            Hook();
            if (def == null) return default;
            int player = owner?.Index ?? EvolutionManager.WildPlayer;
            var key = (player, def.id);
            if (cache.TryGetValue(key, out var known) && known.version == Version) return known.bonus;

            var sum = new TraitBonus();
            var progression = ProgressionManager.Instance;
            var traits = EvolutionManager.Instance != null ? EvolutionManager.Instance.TraitsOf(player, def.id) : null;
            if (progression != null && traits != null)
            {
                foreach (var id in traits.functions) Add(sum, progression.Morphology.Get(id));
                foreach (var id in traits.behaviors) Add(sum, progression.Ethology.Get(id));
            }
            float era = CombatStats.Era(def);
            var bonus = new CombatStats
            {
                attack  = Mathf.RoundToInt(sum.attack  * era),
                defense = Mathf.RoundToInt(sum.defense * era),
                hp      = Mathf.RoundToInt(sum.hp      * era),
                moves   = sum.moves, // actions a turn don't grow with the era
            };
            cache[key] = (Version, bonus);
            return bonus;
        }

        // The bonus one item gives a species, era factor included (for the trees' cards)
        public static TraitBonus Scaled(TreeNodeDefinition node, SpeciesDefinition def)
        {
            if (node?.bonus == null || !node.bonus.Any) return null;
            float era = CombatStats.Era(def);
            return new TraitBonus
            {
                attack  = Mathf.RoundToInt(node.bonus.attack  * era),
                defense = Mathf.RoundToInt(node.bonus.defense * era),
                hp      = Mathf.RoundToInt(node.bonus.hp      * era),
                moves   = node.bonus.moves,
            };
        }

        private static void Add(TraitBonus sum, TreeNodeDefinition node)
        {
            var b = node?.bonus;
            if (b == null) return;
            sum.attack += b.attack; sum.defense += b.defense; sum.hp += b.hp; sum.moves += b.moves;
        }

        // Items change when one is acquired, a copy evolves (granted items) or a game is loaded; a
        // new date may change what a realm ability does (RealmAbilities)
        private static AgeManager hookedAges;
        private static void Hook()
        {
            var progression = ProgressionManager.Instance;
            if (progression != hookedProgression)
            {
                if (progression != null) { progression.NodeUnlocked += (_, _) => Version++; progression.Changed += () => Version++; }
                hookedProgression = progression;
                Version++;
            }
            var evolution = EvolutionManager.Instance;
            if (evolution != hookedEvolution)
            {
                if (evolution != null) evolution.Changed += () => Version++;
                hookedEvolution = evolution;
                Version++;
            }
            var ages = AgeManager.Instance;
            if (ages != hookedAges)
            {
                if (ages != null) ages.TimeChanged += () => Version++;
                hookedAges = ages;
                Version++;
            }
        }
    }
}
