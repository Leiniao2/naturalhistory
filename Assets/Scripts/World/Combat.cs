using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Territory;
using UnityEngine;

namespace NaturalHistory.World
{
    // Fights between groups (see CombatStats, ColonyGroup.Stats):
    //  - Moving at a tile that holds a wild group or another player's in the same layer is an attack.
    //    The tile's biggest such group defends first; the next only once it has been wiped out.
    //  - Animals more than MaxSizeRatio times apart in size can't fight: the attack can't be made,
    //    unless the defender is on the attacker's prey list.
    //  - An animal attacking its prey (FoodWeb.IsPrey: on its prey list, and no bigger than it can
    //    take for that kind of prey, MaxPreySize) eats it: the prey is wiped out whatever its HP,
    //    and the hunter heals by the HP the prey had left (up to its maximum). A listed animal too
    //    big to take is fought like any other.
    //  - A parasite (diet "Parasite", blood feeders included) attacking a tile goes for the biggest
    //    of its hosts there (FoodWeb.IsHost), in any layer and whatever its size, and never eats
    //    it: the host loses a share of its HP (at least HostShare of its maximum) and cannot
    //    strike back at the parasite feeding on it; a host attacking its parasite does so as if
    //    the two were no more than MaxSizeRatio apart.
    //  - A defender with an ink cloud (once a turn) slips away to a free neighbouring tile instead,
    //    and the tile it left is blacked out (Ink: nobody sees into it or attacks it) until the end
    //    of the next turn.
    //  - Otherwise the defender loses (attacker's attack / defender's defense) × the attacker's era
    //    factor (CombatStats.Era) × (attacker's size / defender's size) × FightScale HP and, if it
    //    survives, the attacker takes back (defender's defense / attacker's attack) × the defender's
    //    era factor × (defender's size / attacker's size) × FightScale; a group at 0 HP is wiped out.
    //    FightScale is the same both ways, so it sets how many blows a fight takes (about BlowShare
    //    of the HP a blow between equals, in every period) and not who wins.
    //  - A group attacks at most once a turn, and attacking uses up the rest of its actions.
    // Each turn every group gets its actions back and heals a little, or, finding no food on its tile
    // or next to it, loses HP and may starve to death (BeginTurn, Diets).
    public static class Combat
    {
        public const float MaxSizeRatio = 10f;
        public const float HostShare = 0.1f; // of the host's maximum HP, at least, when a parasite strikes it

        // Every loss and gain of HP is whole points. A group's own (blows, counterattacks, stings and
        // spines, poison, hunger, disasters and healing of every kind) round to the nearest with the
        // rest carried to its next one (ColonyGroup.Loss, Gain); anything else rounds up (a hair
        // over a whole number doesn't count as the next one)
        public static float Whole(float amount) => amount <= 0f ? 0f : Mathf.Ceil(amount - 1e-4f);

        public static event Action<string, HexCell> Reported; // what happened, for the toast (fights the human player's animals are in)
        public static event Action Fought;                     // any fight or loss (health changed)
        public static event Action<string, HexCell, SpeciesDefinition> Logged; // just before Reported, with the other animal in it, or your own lost one (the turn log's picture)
        private static ColonyGroup about; // that animal, for the fight or loss being reported

        private static float Size(ColonyGroup g) => Mathf.Max(g?.Definition?.sizeCm ?? 1f, 0.0001f);

        public static float SizeRatio(ColonyGroup a, ColonyGroup b) => Size(a) / Size(b);

        public static bool SizesMatch(ColonyGroup a, ColonyGroup b)
        {
            float r = SizeRatio(a, b);
            return r <= MaxSizeRatio && r >= 1f / MaxSizeRatio;
        }

        private static bool Foes(ColonyGroup a, ColonyGroup b) =>
            a != b && (a.Owner == null || b.Owner == null || a.Owner != b.Owner);

        private static bool SameLayer(ColonyGroup a, ColonyGroup b) =>
            Niches.LayerOf(a.Niche) == Niches.LayerOf(b.Niche);

        // Who defends `cell` against `attacker`: the biggest foreign group in its layer there, or null
        // (null too while the tile is blacked out by ink)
        public static ColonyGroup Defender(ColonyGroup attacker, HexCell cell)
        {
            var colonies = SpeciesColonies.Instance;
            if (attacker == null || cell == null || colonies == null || Ink.HidesFrom(cell, attacker)) return null;
            var host = colonies.GroupsAt(cell)
                .Where(g => g != null && g.Definition != null && Foes(attacker, g) && Parasitizes(attacker, g) && !AnimalActions.Hidden(g) && !Unseen(attacker, g))
                .OrderByDescending(Size)
                .FirstOrDefault();
            if (host != null) return host; // a parasite goes for its biggest host there, in any layer
            return colonies.GroupsAt(cell)
                .Where(g => g != null && g.Definition != null && Foes(attacker, g) && SameLayer(attacker, g) && !AnimalActions.Hidden(g) // not camouflaged (AnimalActions)
                            && !Unseen(attacker, g) // nor in protective colouring (an item's)
                            && !Shunned(attacker, g)) // nor unpalatable to an AI or wild attacker (an item's)
                .OrderByDescending(Size)
                .FirstOrDefault();
        }

        // Sizes close enough to fight, a swarm or blood feeder going for something bigger (Abilities),
        // or the attacker's prey (FoodWeb.IsPrey: small enough to take), if it can be swallowed whole (Unswallowable)
        public static bool CanFight(ColonyGroup attacker, ColonyGroup defender) =>
            SizesMatch(attacker, defender) || Overwhelms(attacker, defender) || Swallows(attacker, defender)
            || Parasitizes(attacker, defender) || BigGame(attacker, defender);

        // Protective colouring (TraitEffects.cloak, an item's signature effect): other players don't see
        // the group (FogOfWar.Reveals), AI players and wild animals don't go for it, and its attacks
        // are ambushes. Echolocation and electroreception see through it, for whoever has them; the
        // human goes for it when one of their groups with either is near enough to show it. Up close
        // it shows anyway: an animal on its tile or next to it, in the same sight, sees it (Touching).
        // Colouring of one kind of ground (forestCloak, snowCloak) hides it only there, the
        // camouflage ability (Abilities) on any ground of its own habitats.
        public static bool Cloaked(ColonyGroup g)
        {
            if (g == null) return false;
            var e = TraitBonuses.Effects(g);
            return e.cloak || (e.forestCloak && InForest(g.Cell)) || (e.snowCloak && OnSnow(g.Cell))
                || (Abilities.Has(g, Abilities.Camouflage) && SpeciesColonies.FitsHabitat(g.Definition, g.Cell));
        }
        public static bool InForest(HexCell c) =>
            c != null && (c.Feature is TerrainFeature.BroadleafForest or TerrainFeature.ConiferForest or TerrainFeature.Jungle || c.Terrain?.kind == TerrainKind.Rainforest);
        public static bool OnSnow(HexCell c) => c?.Terrain != null && c.Terrain.kind is TerrainKind.IceSheet or TerrainKind.Tundra;
        public static bool SeesThrough(ColonyGroup g) =>
            g != null && (Abilities.Has(g, Abilities.Echolocation) || Abilities.Has(g, Abilities.Electroreception));
        private static bool Unseen(ColonyGroup attacker, ColonyGroup g) =>
            Cloaked(g) && !SeesThrough(attacker) && !Touching(attacker, g) && !(attacker.Owner != null && attacker.Owner.IsHuman && FogOfWar.Reveals(g));

        // Warning colours (Abilities.Aposematism, MimicryRing): an AI player's or wild species that
        // has attacked an animal in them has learnt (SpeciesTraits.wary, Teach) and goes for none
        // again, nor for their harmless mimics (TraitEffects.unpalatable: Batesian mimicry), though
        // it sees them. The human's animals learn nothing: the player decides
        public static bool Warns(ColonyGroup g) =>
            g != null && (Abilities.Has(g, Abilities.Aposematism) || Abilities.Has(g, Abilities.MimicryRing));
        private static bool Shunned(ColonyGroup attacker, ColonyGroup g) =>
            (attacker.Owner == null || !attacker.Owner.IsHuman) && (Warns(g) || TraitBonuses.Effects(g).unpalatable) && Traits(attacker) is { wary: true };

        // `attacker` went for `defender`: if it wears warning colours the attacker's species learns,
        // and with a mimicry ring (one pattern shared by many poisonous species, so hunters learn it
        // faster) so does every AI or wild species with a group on its tile or next to it
        private static void Teach(ColonyGroup attacker, ColonyGroup defender, List<string> notes, string A)
        {
            if (!Warns(defender)) return;
            if (Learn(attacker)) notes.Add(Loc.F("the {0} learnt to fear its warning colours", A));
            if (!Abilities.Has(defender, Abilities.MimicryRing)) return;
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null || defender.Cell == null) return;
            foreach (var t in new List<HexCell>(grid.GetNeighbors(defender.Cell)) { defender.Cell })
                foreach (var other in colonies.GroupsAt(t))
                    if (other != attacker && other != defender && Foes(other, defender)) Learn(other);
        }
        private static bool Learn(ColonyGroup g)
        {
            if (g?.Owner != null && g.Owner.IsHuman) return false;
            var t = Traits(g);
            if (t == null || t.wary) return false;
            t.wary = true;
            return true;
        }
        private static Evolution.SpeciesTraits Traits(ColonyGroup g) =>
            g?.Definition == null || Evolution.EvolutionManager.Instance == null ? null
            : Evolution.EvolutionManager.Instance.TraitsOf(g.Owner != null ? g.Owner.Index : Evolution.EvolutionManager.WildPlayer, g.Definition.id);

        // A newborn group's share of the damage with TraitEffects.newbornShield (ColonyGroup.Newborn)
        public const float NewbornGuard = 0.5f;

        // On the same tile or next to it, in the same sight (FogOfWar.SameSight): close enough to see through any colouring
        public static bool Touching(ColonyGroup a, ColonyGroup b) =>
            a?.Cell != null && b?.Cell != null && Near(a.Cell, b.Cell, 1) && FogOfWar.SameSight(a.Layer, b.Layer);

        private static bool Near(HexCell a, HexCell b, int reach) =>
            (TerritoryManager.Instance != null ? TerritoryManager.Instance.Distance(a, b) : a.Coordinates.DistanceTo(b.Coordinates)) <= reach;

        // Whether a group of the human's touches `g` (Touching)
        public static bool HumanTouches(ColonyGroup g)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || g?.Cell == null) return false;
            foreach (var h in colonies.Groups)
                if (h?.Owner != null && h.Owner.IsHuman && Touching(h, g)) return true;
            return false;
        }

        // Whether a group of the human's with echolocation or electroreception is within `reach` of `cell`
        // (and, given a layer, sees into it: FogOfWar.SameSight)
        public static bool HumanSensesNear(HexCell cell, int reach = 2, MapLayer? layer = null)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || cell == null) return false;
            foreach (var g in colonies.Groups)
                if (g?.Owner != null && g.Owner.IsHuman && g.Cell != null && g.Cell.Coordinates.DistanceTo(cell.Coordinates) <= reach && SeesThrough(g)
                    && (layer == null || FogOfWar.SameSight(g.Layer, layer.Value)))
                    return true;
            return false;
        }

        // bigGame (an item's signature effect): it can go for animals up to BigGameRatio times smaller
        public const float BigGameRatio = 100f;
        private static bool BigGame(ColonyGroup attacker, ColonyGroup defender)
        {
            if (attacker?.Owner == null || defender == null) return false;
            float r = SizeRatio(attacker, defender);
            return r >= 1f && r <= BigGameRatio && TraitBonuses.Effects(attacker).bigGame;
        }

        // A parasite attacking one of its hosts (FoodWeb.IsHost): any size, any layer, never eaten
        public static bool Parasitizes(ColonyGroup attacker, ColonyGroup defender) =>
            attacker?.Definition != null && defender?.Definition != null && attacker.Definition.diet == "Parasite"
            && FoodWeb.IsHost(attacker.Definition, defender.Definition);

        // Size ratio for the blow between `from` and `to`: a parasite and its host count as no more
        // than MaxSizeRatio apart either way (a flea neither fells nor is felled by a whale's bulk)
        private static float BlowRatio(ColonyGroup from, ColonyGroup to)
        {
            float r = SizeRatio(from, to);
            return Parasitizes(from, to) || Parasitizes(to, from) ? Mathf.Clamp(r, 1f / MaxSizeRatio, MaxSizeRatio) : r;
        }

        // The attacker eats the defender whole: its prey, and not spiny, rolled up or shelled against it
        public static bool Swallows(ColonyGroup attacker, ColonyGroup defender) =>
            IsPredation(attacker, defender) && !Unswallowable(defender, Abilities.Has(attacker, Abilities.CrushingBite));

        private static bool Overwhelms(ColonyGroup attacker, ColonyGroup defender) =>
            SizeRatio(attacker, defender) < 1f && (Abilities.Has(attacker, Abilities.Swarm) || Abilities.Has(attacker, Abilities.BloodFeeding));

        // The defender is the attacker's prey: on its list and small enough to take (FoodWeb.IsPrey)
        public static bool IsPredation(ColonyGroup attacker, ColonyGroup defender) =>
            attacker?.Definition != null && defender?.Definition != null
            && FoodWeb.IsPrey(attacker.Definition, defender.Definition);

        // The blow: the attacker's attack / the defender's defense × the attacker's era factor
        // (CombatStats.Era: a later species hits an earlier one all the harder) × FightScale (how
        // many blows a fight takes), harder with its player's realm
        // abilities (RealmAbilities.AttackBoost), softer on the defender's own biowork (Bioworks.Shelter)
        public static float Damage(ColonyGroup from, ColonyGroup to) =>
            AttackOf(from, to) / Mathf.Max(1f, DefenseOf(to)) * CombatStats.Era(from.Definition) * BlowRatio(from, to) * Difficulty(from, to)
            * FightScale(from, to)
            * (1f + RealmAbilities.AttackBoost(from, to))
            * (1f - Bioworks.Shelter(to)); // less on the tile of the defender's own biowork

        // What the attacker takes back: the defender's defense / the attacker's attack × the defender's
        // era factor, so a strong attack on a weak defender costs little and a feeble one on a
        // well-defended foe costs a lot
        public static float BackDamage(ColonyGroup defender, ColonyGroup attacker) =>
            DefenseOf(defender) / Mathf.Max(1f, AttackOf(attacker, defender)) * CombatStats.Era(defender.Definition) * BlowRatio(defender, attacker) * Difficulty(defender, attacker)
            * FightScale(defender, attacker);

        // Share of its HP an even blow takes (equal animals, attack = defense in their period: about
        // three or four blows to a fight)
        public const float BlowShare = 0.3f;

        // How hard both of two fighters' blows land, the same either way (so it changes how many
        // blows a fight takes, never who wins it or by how much): BlowShare × the square root of their
        // maximum HP over their era factors, times their periods' CombatStats.Pace. HP grows with the
        // era and with items (TraitBonuses: a vertebrate has a dozen HP items from the start), attack
        // much less, so a blow grown with the era alone took a twentieth of a late animal's HP
        public static float FightScale(ColonyGroup a, ColonyGroup b) =>
            BlowShare * Mathf.Sqrt(Mathf.Max(1, a.MaxHp) * Mathf.Max(1, b.MaxHp)
                                   * CombatStats.Pace(a.Definition) * CombatStats.Pace(b.Definition)
                                   / (CombatStats.Era(a.Definition) * CombatStats.Era(b.Definition)));

        // Signature effects of the groups' items (TraitEffects) that change attack and defense in a fight:
        //  - kinStrength / kinGuard: +KinBonus attack / defense (grown with the era like the items' flat
        //    stats) for each of its owner's groups of its species next to it
        //  - kinFury: three times the attack on an animal of its own species (a rival's or a wild one)
        //  - homeFury: twice the attack standing on its owner's habitat center or biowork
        public const int KinBonus = 2;

        public static float AttackOf(ColonyGroup g, ColonyGroup foe)
        {
            float a = g.Stats.attack;
            if (g.Owner == null) return a;
            var e = TraitBonuses.Effects(g);
            if (e.kinStrength) a += KinBonus * CombatStats.Era(g.Definition) * KinNear(g);
            if (e.kinFury && foe != null && foe.Definition == g.Definition) a *= 3f;
            if (e.homeFury && OnOwnGround(g)) a *= 2f;
            return a;
        }

        public static float DefenseOf(ColonyGroup g)
        {
            float d = g.Stats.defense;
            if (g.Owner != null && TraitBonuses.Effects(g).kinGuard) d += KinBonus * CombatStats.Era(g.Definition) * KinNear(g);
            return d;
        }

        // Its owner's other groups of its species on the tiles next to it
        public static int KinNear(ColonyGroup g)
        {
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null || g?.Cell == null || g.Owner == null) return 0;
            int n = 0;
            foreach (var t in grid.GetNeighbors(g.Cell))
                if (t != null)
                    foreach (var other in colonies.GroupsAt(t))
                        if (other != g && other.Owner == g.Owner && other.Definition == g.Definition) n++;
            return n;
        }

        // On its owner's habitat center or biowork
        public static bool OnOwnGround(ColonyGroup g)
        {
            if (g?.Cell == null || g.Owner == null) return false;
            if (TerritoryManager.Instance?.CenterAt(g.Cell, g.HoldLayer)?.Owner == g.Owner) return true;
            return Bioworks.Instance?.At(g.Cell) is Biowork work && work.Owner == g.Owner;
        }

        // The share of the counterattack the attacker takes: less with its items (counterResist), half
        // or a quarter with a signature effect or armoured_fishes (counterHalf, counterQuarter)
        public static float CounterTaken(ColonyGroup attacker)
        {
            var e = TraitBonuses.Effects(attacker);
            return (1f - e.counterResist) * (e.counterQuarter ? 0.25f : e.counterHalf ? 0.5f : 1f);
        }

        // What an attack would do, without doing it (the hover preview, UI/AttackPreview): the same
        // reckoning as Strike, but with no chance in it, so autotomy, poisons and holds over the next
        // turns are left out. `moved`: the attacker gets there by moving first (a charge, no ambush).
        // Keep in step with Strike.
        // An ambush (an ambusher or one in cover that hasn't moved or acted this turn, against a target that isn't
        // on its guard) hits harder
        public const float AmbushBonus = 1.25f;

        // Whether `attacker`, which has `acted` or not this turn, ambushes `defender`
        private static bool Ambushes(ColonyGroup attacker, ColonyGroup defender, bool acted) =>
            (Abilities.Has(attacker, Abilities.Ambush) || Bioworks.Lurks(attacker) || (Cloaked(attacker) && !SeesThrough(defender))) && !acted
            && !Abilities.Has(defender, Abilities.Vigilance) && !TraitBonuses.Effects(defender).ambushImmune && !AnimalActions.Alerted(defender);

        public struct Forecast
        {
            public bool canFight, eats, ambush, flees;
            public float dealt, back; // HP the defender loses; HP the attacker loses (counterattack and touching it)
            public bool Kills(ColonyGroup defender) => !flees && (eats || dealt >= defender.Hp);
        }

        public static Forecast Predict(ColonyGroup attacker, ColonyGroup defender, bool moved)
        {
            var f = new Forecast();
            if (attacker == null || defender == null) return f;
            bool overwhelm = !SizesMatch(attacker, defender) && Overwhelms(attacker, defender);
            f.canFight = CanFight(attacker, defender);
            if (!f.canFight) return f;
            if (Ink.CanEscape(defender, attacker) || AnimalActions.Ignored(defender, attacker) || AnimalActions.Dodges(defender, true) || AnimalActions.Encysted(defender)
                || AnimalActions.Burrows(defender, attacker)) { f.flees = true; return f; }
            if (Swallows(attacker, defender)) { f.eats = true; f.dealt = Mathf.Max(0f, defender.Hp); return f; }

            bool acted = attacker.ActedThisTurn || moved;
            float dealt = Damage(attacker, defender);
            if (overwhelm) dealt = Mathf.Max(dealt, 0.1f * defender.MaxHp);
            if (Parasitizes(attacker, defender)) dealt = Mathf.Max(dealt, HostShare * defender.MaxHp);
            TypedAbilities.Strike(attacker, defender, defender.Cell, out float typed); // its type against the defender's defenses
            dealt *= typed;
            f.ambush = Ambushes(attacker, defender, acted);
            if (f.ambush) dealt *= AmbushBonus;
            float guard = 1f;
            var shield = TraitBonuses.Effects(defender);
            guard *= 1f - shield.guard;
            if (shield.homeGuard > 0f && defender.Owner != null && TerritoryManager.Instance != null
                && TerritoryManager.Instance.OwnerOf(defender) == defender.Owner) guard *= 1f - shield.homeGuard;
            if (shield.friendGuard > 0f && FriendNear(defender, defender.Cell, attacker)) guard *= 1f - shield.friendGuard;
            if (shield.newbornShield && defender.Newborn) guard *= NewbornGuard;
            f.dealt = defender.Loss(dealt * guard, false); // no floor: protection has no cap

            if (f.dealt >= defender.Hp) return f; // no counterattack from the dead
            TypedAbilities.Strike(defender, attacker, defender.Cell, out float typedBack);
            float back = Parasitizes(attacker, defender) ? 0f : BackDamage(defender, attacker)
                                         * (1f + shield.counterBoost) * CounterTaken(attacker) * typedBack * SpineFactor(defender);
            f.back = attacker.Loss(back, false);
            return f;
        }

        // rival or wild animals hit the human player's harder on harder difficulties
        private static float Difficulty(ColonyGroup from, ColonyGroup to) =>
            to.Owner != null && to.Owner.IsHuman && from.Owner != to.Owner ? GameOptions.FoeDamageShare : 1f;

        // Called when the attacker's blow lands on `cell`. Abilities (see Abilities) change the fight:
        //  - an ink cloud: the defender slips away before anything else happens (Ink)
        //  - swallowing whole: spines, rolling up or a shell stop it (a crushing bite gets through);
        //    poison only hurts attackers that don't eat the defender
        //  - damage: a pack, a charge or a shock add to it; camouflage, a burrow, a shell, rolling
        //    up or a herd or school take from it (to no less than a quarter)
        //  - the hit poisons, infects, stuns or holds the survivor, blood feeding heals the attacker,
        //    trampling hurts a second group; touching a poisonous, stinging, spiny or spraying defender
        //    hurts the attacker back
        //  - an ambush (not on the vigilant) gets no counterattack; a tail weapon doubles it
        // Swarms and blood feeders can take on animals of any bigger size. The groups' Functions and
        // Behaviors items (TraitBonuses.Effects) add: less damage taken (anyway, at home, among
        // friends), softer or harder counterattacks, no swallowing whole or ambush, healing and more
        // EP on a kill, and eating prey without ending the turn.
        public static void Strike(ColonyGroup attacker, HexCell cell)
        {
            var defender = Defender(attacker, cell);
            bool roll = AnimalActions.TakeRoll(attacker); // a death roll (AnimalActions)
            AnimalActions.Reveal(attacker); // attacking gives a camouflaged animal away
            if (attacker == null || defender == null) return;
            about = attacker.Owner != null && attacker.Owner.IsHuman ? defender : attacker;
            defender.LastAttacker = attacker; // it remembers (wild groups strike back)
            defender.LastAttackedTurn = Core.TurnManager.Instance != null ? Core.TurnManager.Instance.CurrentTurn : 0;
            string A = Loc.T(attacker.Definition.commonName), D = Loc.T(defender.Definition.commonName);
            bool mine = (attacker.Owner != null && attacker.Owner.IsHuman) || (defender.Owner != null && defender.Owner.IsHuman); // others' fights: no message
            bool predation = IsPredation(attacker, defender);
            bool overwhelm = !SizesMatch(attacker, defender) && Overwhelms(attacker, defender);
            if (!CanFight(attacker, defender))
            {
                Report(Loc.F("{0} and {1} are too different in size to fight", A, D), cell, mine);
                return;
            }
            // what the fight counts for, for both sides' item tasks (Progression/TreeTasks)
            T(attacker, "attack", defender);
            if (SizesMatch(attacker, defender)) { T(attacker, "rival", defender); T(defender, "rival", attacker); }
            if (Ink.Escape(defender, attacker))
            {
                T(defender, "escape", attacker);
                Report(Loc.F("{0} attacked the {1}, which squirted ink and slipped away", A, D), cell, mine);
                return;
            }
            if (AnimalActions.Encysted(defender))
            {
                Report(Loc.F("{0} attacked the {1}, but it is sealed in its cyst", A, D), cell, mine);
                return;
            }
            if (AnimalActions.Dodges(defender))
            {
                T(defender, "escape", attacker);
                Report(Loc.F("{0} attacked the {1}, which leapt clear", A, D), cell, mine);
                return;
            }
            if (AnimalActions.Burrows(defender, attacker, look: false))
            {
                T(defender, "escape", attacker);
                Report(Loc.F("{0} attacked the {1}, which dived into its burrow", A, D), cell, mine);
                return;
            }
            if (AnimalActions.Ignored(defender, attacker, look: false))
            {
                T(defender, "escape", attacker);
                Report(Loc.F("{0} went for the {1}, which played dead: it lost interest", A, D), cell, mine);
                return;
            }
            AnimalActions.Struck(defender);
            var notes = new List<string>();
            bool crush = Abilities.Has(attacker, Abilities.CrushingBite);

            if (predation)
            {
                if (!Unswallowable(defender, crush))
                {
                    float gained = Mathf.Max(0f, defender.Hp);
                    attacker.Hp = Mathf.Min(attacker.MaxHp, attacker.Hp + attacker.Gain(gained));
                    T(attacker, "eat", defender);
                    T(attacker, "kill", defender);
                    Destroy(defender);
                    if (TraitBonuses.Effects(attacker).freeHunt) { attacker.RefundHuntActions(); notes.Add(Loc.F("the {0} can still act", A)); }
                    Report(Loc.F("{0} ate the {1} (+{2} HP)", A, D, Hp(gained)) + Notes(notes) + Reward(attacker, defender), cell, mine);
                    return;
                }
                notes.Add(Loc.F("the {0} couldn't swallow it whole", A));
            }

            float dealt = Damage(attacker, defender);
            if (overwhelm) dealt = Mathf.Max(dealt, 0.1f * defender.MaxHp); // many small bites still add up
            if (Parasitizes(attacker, defender)) { dealt = Mathf.Max(dealt, HostShare * defender.MaxHp); notes.Add(Loc.F("the {0} fed on its host", A)); }
            if (roll) notes.Add(Loc.F("the {0} rolled with it in its jaws", A));
            // the attack's type (its abilities: teeth, talons, tusks...; a death roll shears) against the
            // defender's defense types: no effect, half, or half again (DamageTypes)
            string type = TypedAbilities.Strike(attacker, defender, defender.Cell, out float typed, roll ? "shear" : null);
            dealt *= typed;
            if (type != null && DamageTypes.Note(defender, type) is string how) notes.Add(how);
            bool ambush = Ambushes(attacker, defender, attacker.ActedThisTurn); // a gator hole: from the water's edge
            if (ambush) { dealt *= AmbushBonus; notes.Add(Loc.T("an ambush: 25% more damage")); }
            else if ((Abilities.Has(attacker, Abilities.Ambush) || Bioworks.Lurks(attacker) || (Cloaked(attacker) && !SeesThrough(defender))) && !attacker.ActedThisTurn)
                notes.Add(Loc.F("the {0} saw the ambush coming", D));

            float guard = 1f;
            // the defender's items (TraitBonuses.Effects): less damage anyway, at home, or among friends
            var shield = TraitBonuses.Effects(defender);
            guard *= 1f - shield.guard;
            if (shield.homeGuard > 0f && defender.Owner != null && TerritoryManager.Instance != null
                && TerritoryManager.Instance.OwnerOf(defender) == defender.Owner)
            { guard *= 1f - shield.homeGuard; notes.Add(Loc.F("the {0} defended its home ground", D)); }
            if (shield.friendGuard > 0f && FriendNear(defender, defender.Cell, attacker)) guard *= 1f - shield.friendGuard;
            if (shield.newbornShield && defender.Newborn) { guard *= NewbornGuard; notes.Add(Loc.F("the young {0} was shielded", D)); }
            dealt = defender.Loss(dealt * guard); // no floor: protection has no cap

            float hpBefore = defender.Hp;
            defender.Hp -= dealt;
            if (defender.Hp <= 0f && hpBefore > 1f && Bioworks.HardShell(defender)) // a brachiopod bank: no killing it in one blow
            {
                defender.Hp = 1f;
                notes.Add(Loc.F("the {0} held on in its shell bed", D));
            }
            if (defender.Hp <= 0f && !defender.LimbShed && Abilities.Has(defender, Abilities.Autotomy))
            {
                defender.Hp = 1f;
                defender.LimbShed = true;
                T(defender, "escape", attacker);
                notes.Add(Loc.F("the {0} shed a limb and got away", D));
            }
            if (Abilities.Has(attacker, Abilities.BloodFeeding))
            {
                attacker.Hp = Mathf.Min(attacker.MaxHp, attacker.Hp + attacker.Gain(0.5f * dealt));
                notes.Add(Loc.F("the {0} fed on its blood", A));
            }
            if (Abilities.Has(attacker, Abilities.Trample)) Trample(attacker, defender, dealt, notes);

            // touching the defender: what that costs the attacker, whether or not the defender survives
            if (!predation && Abilities.Has(defender, Abilities.Poisonous)) Poison(attacker, A, notes, defender);
            else if (Bioworks.Spicules(defender)) Poison(attacker, A, notes); // a sponge reef's spicules
            if (AnimalActions.Repel(defender, attacker) is string repelled) notes.Add(repelled); // bitter blood, slime (AnimalActions)
            if (Abilities.Has(defender, Abilities.ChemicalSpray) && Takes(attacker, "acid", notes))
            { attacker.StopHealing(); notes.Add(Loc.F("the {0} was sprayed with a foul chemical: it can't heal next turn", A)); }
            Teach(attacker, defender, notes, A); // warning colours
            TypedAbilities.Touch(defender, attacker, notes, D, A); // stinging cells, venomous spines, itching hairs, a flash... (abilities.json)

            if (defender.Hp <= 0f && RealmAbilities.WinsOver(attacker, defender))
            {
                T(attacker, "kill", defender);
                string side = WinOver(attacker, defender);
                Report(Loc.F("{0} attacked the {1} ({2} damage) and beat it: it went over to {3}", A, D, Hp(dealt), side) + Notes(notes), cell, mine);
                return;
            }
            if (defender.Hp <= 0f)
            {
                T(attacker, "kill", defender);
                Destroy(defender);
                KillHeal(attacker);
                string won = Loc.F("{0} attacked the {1} ({2} damage) and wiped it out", A, D, Hp(dealt)) + Reward(attacker, defender);
                Report(won + Notes(notes), cell, mine);
                return;
            }

            // what the hit does to the survivor
            T(defender, "defend", attacker);
            if (defender.Hp < 0.25f * defender.MaxHp) T(defender, "close_call", attacker); // a close call
            int heldBefore = defender.HeldTurns, poisonBefore = defender.PoisonTurns, noHealBefore = defender.NoHealTurns;
            if (Abilities.Has(attacker, Abilities.Venom)) Poison(defender, D, notes, attacker);
            else if (Abilities.Has(attacker, Abilities.StingingCells)) Poison(defender, D, notes, attacker);
            if (Abilities.Has(attacker, Abilities.Disease) && Takes(defender, "poison", notes)) { defender.Poison(attacker); notes.Add(Loc.F("the {0} is infected", D)); }
            if (Abilities.Has(attacker, Abilities.ElectricShock)) { if (Takes(defender, "electric", notes)) { defender.Hold(); notes.Add(Loc.F("the {0} is stunned: half its actions next turn", D)); } }
            else if (Abilities.Has(attacker, Abilities.StickyWeb)) { if (Takes(defender, "entangle", notes)) { defender.Hold(); notes.Add(Loc.F("the {0} is caught in the web: half its actions next turn", D)); } }
            else if (Abilities.Has(attacker, Abilities.Constriction)) { if (Takes(defender, "entangle", notes)) { defender.Hold(); notes.Add(Loc.F("the {0} is held in its coils: half its actions next turn", D)); } }
            else if (roll && Takes(defender, "shear", notes)) { defender.Hold(); notes.Add(Loc.F("the {0} is held: half its actions next turn", D)); }
            TypedAbilities.OnHit(attacker, defender, notes, A, D); // grasping arms, stunning clicks... (abilities.json)

            if (defender.HeldTurns > heldBefore || defender.PoisonTurns > poisonBefore || defender.NoHealTurns > noHealBefore) T(attacker, "subdue", defender);

            bool fightsBack = !(roll || Parasitizes(attacker, defender));
            float back = 0f;
            if (fightsBack)
            {
                // the counterattack's type, the defender's, against the attacker's defenses
                string backType = TypedAbilities.Strike(defender, attacker, defender.Cell, out float typedBack);
                back = BackDamage(defender, attacker) * (1f + TraitBonuses.Effects(defender).counterBoost) * CounterTaken(attacker) * typedBack * SpineFactor(defender);
                if (backType != null && DamageTypes.Note(attacker, backType) is string howBack) notes.Add(howBack);
                if (back > 0f && Abilities.Has(defender, Abilities.Spines)) notes.Add(Loc.F("the {0}'s spines doubled its counterattack", D));
                else if (back > 0f && Abilities.Has(defender, Abilities.PlacoidScales)) notes.Add(Loc.F("the {0}'s toothed skin doubled its counterattack", D));
            }
            float lost = attacker.Loss(back);
            attacker.Hp -= lost;
            if (attacker.Hp <= 0f && RealmAbilities.WinsOver(defender, attacker))
            {
                T(defender, "kill", attacker);
                string side = WinOver(defender, attacker);
                Report(Loc.F("{0} attacked the {1} ({2} damage) but was beaten by its counterattack: it went over to {3}", A, D, Hp(dealt), side) + Notes(notes), cell, mine);
                return;
            }
            if (attacker.Hp <= 0f)
            {
                T(defender, "kill", attacker);
                Destroy(attacker);
                KillHeal(defender);
                Report(Loc.F("{0} attacked the {1} ({2} damage) but was wiped out by its counterattack", A, D, Hp(dealt)) + Notes(notes) + Reward(defender, attacker), cell, mine);
                return;
            }
            // the attacker came through the counterattack: it counts as a fight lived through, and a close
            // call if it was left badly hurt, so these tasks can be done by going after foes, not only waiting for them
            if (lost > 0f)
            {
                T(attacker, "defend", defender);
                if (attacker.Hp < 0.25f * attacker.MaxHp) T(attacker, "close_call", defender);
            }
            Report(Loc.F("{0} attacked the {1}: {2} damage, {3} back", A, D, Hp(dealt), Hp(lost)) + Notes(notes), cell, mine);
        }

        private static void T(ColonyGroup g, string kind, ColonyGroup foe) => Progression.TreeTasks.Count(g, kind, foe);

        // Spiny, rolled-up or shelled prey can't be eaten in one go: it is fought instead. A crushing
        // bite gets through. Items can make it unswallowable too (TraitEffects.swallowImmune: spines,
        // quills...), and nothing swallows an animal in warning colours. A herd or school with a friend next to it can't be singled out.
        private static bool Unswallowable(ColonyGroup g, bool crush) =>
            TraitBonuses.Effects(g).swallowImmune || AnimalActions.Unswallowable(g) || Warns(g) ||
            (!crush && (Abilities.Has(g, Abilities.RollUp) || Abilities.Has(g, Abilities.ShellRetreat))) ||
            ((Abilities.Has(g, Abilities.Herding) || Abilities.Has(g, Abilities.Schooling)) && FriendNear(g, g.Cell, null));

        // Spines or placoid scales (Abilities): attacking it costs twice the counterattack
        private static float SpineFactor(ColonyGroup defender) =>
            Abilities.Has(defender, Abilities.Spines) || Abilities.Has(defender, Abilities.PlacoidScales) ? 2f : 1f;

        // Venom or a poisonous bite: a fifth of the victim's HP when the turn ends
        private static void Poison(ColonyGroup g, string name, List<string> notes, ColonyGroup from = null)
        {
            if (!Takes(g, "poison", notes)) return;
            if (!g.Poison(from)) return; // its immune memory knows this one
            notes.Add(Loc.F("the {0} is poisoned", name));
        }

        // Whether a stun, hold or poison of attack type `type` (DamageTypes) takes hold on g; if its
        // defenses stop it, the report says so
        internal static bool Takes(ColonyGroup g, string type, List<string> notes)
        {
            if (DamageTypes.TakesEffect(g, type)) return true;
            if (DamageTypes.Note(g, type) is string why) notes?.Add(why);
            return false;
        }

        // Another group of g's side (of its species, for wild ones) on or next to `at`, other than `except`
        internal static bool FriendNear(ColonyGroup g, HexCell at, ColonyGroup except)
        {
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null || at == null) return false;
            var tiles = new List<HexCell>(grid.GetNeighbors(at)) { at };
            foreach (var t in tiles)
                foreach (var other in colonies.GroupsAt(t))
                    if (other != g && other != except &&
                        (g.Owner != null ? other.Owner == g.Owner : other.Owner == null && other.Definition == g.Definition))
                        return true;
            return false;
        }

        // Another foreign group in the defender's layer on its tile takes `damage` too
        private static void Trample(ColonyGroup attacker, ColonyGroup defender, float damage, List<string> notes)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || defender.Cell == null) return;
            var other = colonies.GroupsAt(defender.Cell)
                .FirstOrDefault(g => g != null && g != defender && g.Definition != null && Foes(attacker, g) && SameLayer(attacker, g));
            if (other == null) return;
            string O = Loc.T(other.Definition.commonName);
            damage = other.Loss(damage);
            other.Hp -= damage;
            if (other.Hp > 0f) { notes.Add(Loc.F("the {0} was trampled ({1} damage)", O, Hp(damage))); return; }
            Destroy(other);
            notes.Add(Loc.F("the {0} was trampled to death", O) + Reward(attacker, other));
        }

        // A winner's items may heal it (TraitEffects.killHeal)
        private static void KillHeal(ColonyGroup winner)
        {
            float share = TraitBonuses.Effects(winner).killHeal;
            if (share > 0f && winner.Hp > 0f) winner.Hp = Mathf.Min(winner.MaxHp, winner.Hp + winner.Gain(share * winner.MaxHp));
        }

        // An animal a special action (AnimalActions) wore down to nothing, as a fight's kill (Strike):
        // a shell bed (if it had more than 1 HP before the action) or a shed limb may still save it,
        // bone_wars wins it over; otherwise the kill counts for the attacker (tasks, heal, EP) and
        // it returns true: the caller removes it (Remove) once the action's effect has set off.
        // `note`: what happened, for the action's report
        internal static bool Fell(ColonyGroup attacker, ColonyGroup defender, float hpBefore, out string note)
        {
            note = null;
            if (defender == null || defender.Hp > 0f) return false;
            string D = Loc.T(defender.Definition.commonName);
            if (hpBefore > 1f && Bioworks.HardShell(defender))
            {
                defender.Hp = 1f;
                note = Loc.F("the {0} held on in its shell bed", D);
                return false;
            }
            if (!defender.LimbShed && Abilities.Has(defender, Abilities.Autotomy))
            {
                defender.Hp = 1f;
                defender.LimbShed = true;
                T(defender, "escape", attacker);
                note = Loc.F("the {0} shed a limb and got away", D);
                return false;
            }
            T(attacker, "kill", defender);
            if (RealmAbilities.WinsOver(attacker, defender))
            {
                note = Loc.F("the {0} was beaten: it went over to {1}", D, WinOver(attacker, defender));
                return false;
            }
            KillHeal(attacker);
            note = Loc.F("the {0} was wiped out", D) + Reward(attacker, defender);
            return true;
        }

        private static string Notes(List<string> notes) => notes.Count == 0 ? "" : " — " + string.Join("; ", notes);

        // A player earns EP when one of their groups wipes out a foreign one: more for a stronger foe
        // (ProgressionManager.KillRewardFor)
        // (attacking, eating it, or in a counterattack); the text to add to the report
        private static string Reward(ColonyGroup winner, ColonyGroup loser)
        {
            var progression = Progression.ProgressionManager.Instance;
            if (winner.Owner != null && !winner.Owner.IsHuman && loser.Owner != winner.Owner) // AI players earn the same
            {
                Players.AiPlayers.Instance?.AddPoints(winner.Owner.Index, KillReward(winner, loser));
                return "";
            }
            if (progression == null || winner.Owner == null || !winner.Owner.IsHuman || loser.Owner == winner.Owner) return "";
            int ep = KillReward(winner, loser);
            progression.AddPoints(ep);
            return Loc.F(" (+{0} EP)", ep);
        }

        // More with the winner's items (TraitEffects.killEp)
        private static int KillReward(ColonyGroup winner, ColonyGroup loser) =>
            Mathf.RoundToInt(Progression.ProgressionManager.KillRewardFor(loser) * (1f + TraitBonuses.Effects(winner).killEp));

        private static string Hp(float v) => v.ToString(v < 10f ? "0.#" : "0");

        private static void Report(string message, HexCell cell, bool shown = true)
        {
            Debug.Log($"[Combat] {message}");
            Fought?.Invoke();
            if (shown) Logged?.Invoke(message, cell, about?.Definition); // first: the turn log notes its picture before the toast's copy of it
            if (shown) Reported?.Invoke(message, cell);
            about = null;
        }

        // A loss outside a fight (unsuited ground, TerrainStress), for the toast if it is the human's animal
        public static void ReportFor(ColonyGroup g, string message)
        {
            if (g?.Owner != null && g.Owner.IsHuman) { about = g; Report(message, g.Cell); }
            else Fought?.Invoke();
        }

        // Gone without a fight (eaten whole by a lunge feed, AnimalActions)
        internal static void Remove(ColonyGroup g) => Destroy(g);

        // bone_wars (RealmAbilities.WinsOver): the beaten group joins the winner's side with a quarter of
        // its HP, acting for its new player from the next turn; the side's name, for the report
        private static string WinOver(ColonyGroup winner, ColonyGroup loser)
        {
            loser.Hp = Mathf.Max(1f, 0.25f * loser.MaxHp);
            if (EvolutionManager.Instance != null) EvolutionManager.Instance.ChangeOwner(loser, winner.Owner);
            else loser.Owner = winner.Owner;
            loser.BornTurn = Core.TurnManager.Instance != null ? Core.TurnManager.Instance.CurrentTurn : 0;
            TerritoryManager.Instance?.Refresh();
            return winner.Owner.IsHuman ? Loc.T("your side") : Loc.T(winner.Owner.Name);
        }

        // ---------- Traps (Abilities.Trap: an orb web, an anglerfish's lure, an antlion's pit) ----------
        // Moving along `path`, `g` is caught at the first tile on or next to which a foreign trapper
        // waits that can swallow it whole (its prey, not spiny or shelled against it), in its layer:
        // the index of that tile in the path, or -1. Each trapper springs once a turn.
        private static readonly Dictionary<ColonyGroup, int> sprung = new();
        public static int Trapped(ColonyGroup g, IReadOnlyList<HexCell> path, out ColonyGroup trapper)
        {
            trapper = null;
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (g?.Definition == null || path == null || colonies == null || grid == null) return -1;
            int turn = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            for (int i = 0; i < path.Count; i++)
                foreach (var c in grid.GetNeighbors(path[i]).Append(path[i]))
                    foreach (var t in colonies.GroupsAt(c))
                        if (t != null && t.Definition != null && Foes(t, g) && t.Layer == g.Layer && t.Hp > 0f
                            && Abilities.Has(t, Abilities.Trap) && !(sprung.TryGetValue(t, out int s) && s == turn)
                            && Swallows(t, g))
                        {
                            trapper = t;
                            return i;
                        }
            return -1;
        }

        // The trap springs: the trapper eats `prey` where it walked in
        public static void Spring(ColonyGroup trapper, ColonyGroup prey)
        {
            if (trapper == null || prey == null) return;
            sprung[trapper] = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            string A = Loc.T(trapper.Definition.commonName), D = Loc.T(prey.Definition.commonName);
            bool mine = (trapper.Owner != null && trapper.Owner.IsHuman) || (prey.Owner != null && prey.Owner.IsHuman);
            about = trapper.Owner != null && trapper.Owner.IsHuman ? prey : trapper;
            float gained = Mathf.Max(0f, prey.Hp);
            trapper.Hp = Mathf.Min(trapper.MaxHp, trapper.Hp + trapper.Gain(gained));
            T(trapper, "eat", prey);
            T(trapper, "kill", prey);
            var cell = prey.Cell;
            string reward = Reward(trapper, prey);
            Destroy(prey);
            Report(Loc.F("The {1} walked into the {0}'s trap and was eaten (+{2} HP)", A, D, Hp(gained)) + reward, cell, mine);
        }

        private static void Destroy(ColonyGroup g)
        {
            EvolutionManager.Instance?.RemoveCopy(g);
            SpeciesColonies.Instance?.DespawnColony(g);
            TerritoryManager.Instance?.Refresh();
        }

        // ---------- Turns ----------

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Hook()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += BeginTurn;
            // SpeciesColonies is also made at scene load, maybe after this: hook it whenever it comes,
            // or the players' groups would come back after a map rebuild with old HP, actions and stations
            SpeciesColonies.Created -= HookColonies;
            SpeciesColonies.Created += HookColonies;
            if (SpeciesColonies.Instance != null) HookColonies(SpeciesColonies.Instance);
            wild.Clear();
        }

        private static void HookColonies(SpeciesColonies colonies)
        {
            colonies.ColoniesClearing -= Remember;
            colonies.ColoniesClearing += Remember;
        }

        // ---------- Across re-spawns ----------

        // Just before the map's groups are cleared: the players' copies keep their group's state
        // (OwnedCopy.combat, put back by EvolutionManager.Respawn), the wild ones by species and
        // tile, picked up again as WildBirths puts them back (Carried).
        private static readonly Dictionary<(string species, HexCell cell), CombatState> wild = new();

        private static void Remember()
        {
            var colonies = SpeciesColonies.Instance;
            var evolution = EvolutionManager.Instance;
            wild.Clear();
            foreach (var g in colonies.Groups)
            {
                if (g == null || g.Definition == null) continue;
                var copy = evolution != null ? evolution.CopyOf(g) : null;
                if (copy != null) copy.combat = g.CombatNow;
                else if (g.Cell != null) wild[(g.Definition.id, g.Cell)] = g.CombatNow;
            }
        }

        // The state a wild group of `def` re-spawned on `cell` had (once), else one of its species
        internal static CombatState Carried(SpeciesDefinition def, HexCell cell)
        {
            if (def == null || wild.Count == 0) return null;
            (string species, HexCell cell) key = (def.id, cell);
            if (!wild.TryGetValue(key, out var state))
            {
                key = wild.Keys.FirstOrDefault(k => k.species == def.id);
                if (key.species == null || !wild.TryGetValue(key, out state)) return null;
            }
            wild.Remove(key);
            return state;
        }

        private static void BeginTurn(int turn)
        {
            wild.Clear(); // a turn on, the wild groups that were going to come back have
            var colonies = SpeciesColonies.Instance;
            if (colonies == null) return;
            colonies.EvictUnsuited(); // wild groups the ground changed under move off or are gone
            foreach (var g in colonies.Groups.ToList())
            {
                if (g == null) continue;
                bool fed = !Diets.Starving(g), poisoned = g.PoisonTurns > 0;
                g.BeginTurn(fed);
                float unsuited = TerrainStress.LossOf(g, g.Cell); // a turn on ground it isn't made for
                if (unsuited > 0f && g.Hp > 0f) g.Hp -= unsuited;
                var (stung, by) = Bioworks.Sting(g); // a glowworm grotto's sticky threads, on its tile and next to it
                if (stung > 0f && g.Hp > 0f) g.Hp -= Mathf.Max(1f, Mathf.Round(stung * g.MaxHp));
                // left up in the sky without wings to stay there (an insect, a glider, a ballooner), or down on
                // the bed of the water (a land or sky animal that dived): all its HP is lost
                bool blown = Niches.Stranded(g) && g.Hp > 0f;
                bool drowned = Niches.Submerged(g) && g.Hp > 0f;
                if (blown || drowned) g.Hp = 0f;
                if (g.Hp > 0f) continue;
                var name = Loc.T(g.Definition.commonName);
                var cell = g.Cell;
                bool yours = g.Owner != null && g.Owner.IsHuman;
                Destroy(g);
                about = g;
                if (yours) Report(blown ? Loc.F("Your {0} was left up in the sky and lost", name)
                                : drowned ? Loc.F("Your {0} was left on the bed of the water and drowned", name)
                                : fed && poisoned ? Loc.F("Your {0} died of poison", name)
                                : fed && unsuited > 0f ? Loc.F("Your {0} died on ground it isn't made for", name)
                                : fed && stung > 0f && by != null ? Loc.F("Your {0} was caught in a {1}", name, Loc.T(by.Definition.name))
                                : Loc.F("Your {0} starved: no food on its tile or next to it", name), cell);
                else Debug.Log($"[Combat] A {g.Definition.commonName} died ({(fed ? "poison or unsuited ground" : "starved")})");
            }
        }
    }
}
