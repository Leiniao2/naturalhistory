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
    //  - An animal attacking something on its prey list (FoodWeb.IsPrey; whatever the two eat or
    //    how big they are) eats it: the prey is wiped out whatever its HP, and the hunter heals by
    //    the HP the prey had left (up to its maximum).
    //  - A parasite (diet "Parasite", blood feeders included) attacking a tile goes for the biggest
    //    of its hosts there (FoodWeb.IsHost), in any layer and whatever its size, and never eats
    //    it: the host loses a share of its HP (at least HostShare of its maximum) and cannot
    //    strike back at the parasite feeding on it; a host attacking its parasite does so as if
    //    the two were no more than MaxSizeRatio apart.
    //  - A defender with an ink cloud (once a turn) slips away to a free neighbouring tile instead,
    //    and the tile it left is blacked out (Ink: nobody sees into it or attacks it) until the end
    //    of the next turn.
    //  - Otherwise the defender loses (attacker's attack / defender's defense) × the attacker's era
    //    factor (CombatStats.Era) × (attacker's size / defender's size) HP and, if it survives, the
    //    attacker takes back (defender's defense / attacker's attack) × the defender's era factor ×
    //    (defender's size / attacker's size); a group at 0 HP is wiped out.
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
            if (attacker == null || cell == null || colonies == null || Ink.Hides(cell)) return null;
            var host = colonies.GroupsAt(cell)
                .Where(g => g != null && g.Definition != null && Foes(attacker, g) && Parasitizes(attacker, g) && !AnimalActions.Hidden(g))
                .OrderByDescending(Size)
                .FirstOrDefault();
            if (host != null) return host; // a parasite goes for its biggest host there, in any layer
            return colonies.GroupsAt(cell)
                .Where(g => g != null && g.Definition != null && Foes(attacker, g) && SameLayer(attacker, g) && !AnimalActions.Hidden(g)) // not camouflaged (AnimalActions)
                .OrderByDescending(Size)
                .FirstOrDefault();
        }

        // Sizes close enough to fight, a swarm or blood feeder going for something bigger (Abilities),
        // or the attacker's prey, whatever its size, if it can be swallowed whole (Unswallowable)
        public static bool CanFight(ColonyGroup attacker, ColonyGroup defender) =>
            SizesMatch(attacker, defender) || Overwhelms(attacker, defender) || Swallows(attacker, defender)
            || Parasitizes(attacker, defender);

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

        // The defender is on the attacker's prey list (the list alone decides: FoodWeb.IsPrey)
        public static bool IsPredation(ColonyGroup attacker, ColonyGroup defender) =>
            attacker?.Definition != null && defender?.Definition != null
            && FoodWeb.IsPrey(attacker.Definition, defender.Definition);

        // The blow: the attacker's attack / the defender's defense × the attacker's era factor
        // (CombatStats.Era: HP grows with the era too, so equals need as many blows in every period,
        // and a later species hits an earlier one all the harder), harder with its player's realm
        // abilities (RealmAbilities.AttackBoost), softer on the defender's own biowork (Bioworks.Shelter)
        public static float Damage(ColonyGroup from, ColonyGroup to) =>
            (float)from.Stats.attack / Mathf.Max(1, to.Stats.defense) * CombatStats.Era(from.Definition) * BlowRatio(from, to) * Difficulty(from, to)
            * (1f + RealmAbilities.AttackBoost(from, to))
            * (1f - Bioworks.Shelter(to)); // less on the tile of the defender's own biowork

        // What the attacker takes back: the defender's defense / the attacker's attack × the defender's
        // era factor, so a strong attack on a weak defender costs little and a feeble one on a
        // well-defended foe costs a lot
        public static float BackDamage(ColonyGroup defender, ColonyGroup attacker) =>
            (float)defender.Stats.defense / Mathf.Max(1, attacker.Stats.attack) * CombatStats.Era(defender.Definition) * BlowRatio(defender, attacker) * Difficulty(defender, attacker);

        // What an attack would do, without doing it (the hover preview, UI/AttackPreview): the same
        // reckoning as Strike, but with no chance in it, so autotomy, poisons and holds over the next
        // turns are left out. `moved`: the attacker gets there by moving first (a charge, no ambush).
        // Keep in step with Strike.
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
            if (Ink.CanEscape(defender, attacker) || AnimalActions.Ignored(defender, attacker) || AnimalActions.Dodges(defender, true)) { f.flees = true; return f; }
            bool crush = Abilities.Has(attacker, Abilities.CrushingBite);
            if (Swallows(attacker, defender)) { f.eats = true; f.dealt = Mathf.Max(0f, defender.Hp); return f; }

            bool acted = attacker.ActedThisTurn || moved;
            float dealt = Damage(attacker, defender);
            if (overwhelm) dealt = Mathf.Max(dealt, 0.1f * defender.MaxHp);
            if (Parasitizes(attacker, defender)) dealt = Mathf.Max(dealt, HostShare * defender.MaxHp);
            if (Abilities.Has(attacker, Abilities.ElectricShock)) dealt *= 1.5f;
            if (Abilities.Has(attacker, Abilities.PackHunting) && FriendNear(attacker, defender.Cell, defender)) dealt *= 1.5f;
            if (Abilities.Has(attacker, Abilities.Charge) && acted) dealt *= 1.5f;
            dealt *= AnimalActions.AttackFactor(attacker);
            bool senses = Abilities.Has(attacker, Abilities.Echolocation) || Abilities.Has(attacker, Abilities.Electroreception);
            float guard = 1f;
            if (Abilities.Has(defender, Abilities.Camouflage) && !senses) guard *= 0.7f;
            if (Abilities.Has(defender, Abilities.Burrow) && !Abilities.Has(attacker, Abilities.Electroreception)) guard *= 0.5f;
            if (Abilities.Has(defender, Abilities.ShellRetreat) && !crush) guard *= 0.5f;
            else if (Abilities.Has(defender, Abilities.RollUp) && !crush) guard *= 0.6f;
            if ((Abilities.Has(defender, Abilities.Herding) || Abilities.Has(defender, Abilities.Schooling)) && FriendNear(defender, defender.Cell, attacker)) guard *= 0.7f;
            guard *= AnimalActions.Guard(defender);
            var shield = TraitBonuses.Effects(defender);
            guard *= 1f - shield.guard;
            if (shield.homeGuard > 0f && defender.Owner != null && TerritoryManager.Instance != null
                && TerritoryManager.Instance.OwnerOf(defender.Cell) == defender.Owner) guard *= 1f - shield.homeGuard;
            if (shield.friendGuard > 0f && FriendNear(defender, defender.Cell, attacker)) guard *= 1f - shield.friendGuard;
            f.dealt = defender.Loss(dealt * Mathf.Max(0.25f, guard), false);

            float hurt = 0f;
            if (Abilities.Has(defender, Abilities.StingingCells)) hurt += 0.25f * f.dealt;
            if (Abilities.Has(defender, Abilities.Spines)) hurt += 0.33f * f.dealt;
            if (Abilities.Has(defender, Abilities.ChemicalSpray)) hurt += 0.1f * attacker.MaxHp;
            if (f.dealt >= defender.Hp) { f.back = attacker.Loss(hurt, false); return f; } // no counterattack from the dead
            f.ambush = Abilities.Has(attacker, Abilities.Ambush) && !acted
                       && !Abilities.Has(defender, Abilities.Vigilance) && !shield.ambushImmune && !AnimalActions.Alerted(defender);
            float back = f.ambush || Parasitizes(attacker, defender) || AnimalActions.Sluggish(defender) ? 0f : BackDamage(defender, attacker) * (Abilities.Has(defender, Abilities.TailWeapon) ? 2f : 1f)
                                         * (1f + shield.counterBoost) * (1f - TraitBonuses.Effects(attacker).counterResist);
            f.back = attacker.Loss(back + hurt, false);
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
            T(attacker, "attack");
            if (SizesMatch(attacker, defender)) { T(attacker, "rival"); T(defender, "rival"); }
            if (Ink.Escape(defender, attacker))
            {
                T(defender, "escape");
                Report(Loc.F("{0} attacked the {1}, which squirted ink and slipped away", A, D), cell, mine);
                return;
            }
            if (AnimalActions.Dodges(defender))
            {
                T(defender, "escape");
                Report(Loc.F("{0} attacked the {1}, which leapt clear", A, D), cell, mine);
                return;
            }
            if (AnimalActions.Ignored(defender, attacker, look: false))
            {
                T(defender, "escape");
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
                    T(attacker, "eat");
                    T(attacker, "kill");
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
            if (Abilities.Has(attacker, Abilities.ElectricShock)) dealt *= 1.5f; // through half the defense, about
            if (Abilities.Has(attacker, Abilities.PackHunting) && FriendNear(attacker, defender.Cell, defender)) { dealt *= 1.5f; notes.Add(Loc.T("a pack attack")); }
            if (Abilities.Has(attacker, Abilities.Charge) && attacker.ActedThisTurn) { dealt *= 1.5f; notes.Add(Loc.F("the {0} charged", A)); }
            if (roll) { dealt *= 1.5f; notes.Add(Loc.F("the {0} rolled with it in its jaws", A)); }
            if (AnimalActions.AttackFactor(attacker) < 1f) { dealt *= AnimalActions.AttackFactor(attacker); notes.Add(Loc.F("the {0} was cowed", A)); }

            bool senses = Abilities.Has(attacker, Abilities.Echolocation) || Abilities.Has(attacker, Abilities.Electroreception);
            float guard = 1f;
            if (Abilities.Has(defender, Abilities.Camouflage) && !senses) { guard *= 0.7f; notes.Add(Loc.F("the {0} was hard to see", D)); }
            if (Abilities.Has(defender, Abilities.Burrow) && !Abilities.Has(attacker, Abilities.Electroreception)) { guard *= 0.5f; notes.Add(Loc.F("the {0} dived into its burrow", D)); }
            if (Abilities.Has(defender, Abilities.ShellRetreat) && !crush) { guard *= 0.5f; notes.Add(Loc.F("the {0} pulled into its shell", D)); }
            else if (Abilities.Has(defender, Abilities.RollUp) && !crush) { guard *= 0.6f; notes.Add(Loc.F("the {0} rolled up", D)); }
            if ((Abilities.Has(defender, Abilities.Herding) || Abilities.Has(defender, Abilities.Schooling)) && FriendNear(defender, defender.Cell, attacker))
            {
                guard *= 0.7f;
                notes.Add(Loc.F("the {0} had safety in numbers", D));
            }
            guard *= AnimalActions.Guard(defender, notes); // puffed up, or on guard after an alarm call
            if (crush && (Abilities.Has(defender, Abilities.ShellRetreat) || Abilities.Has(defender, Abilities.RollUp)))
                notes.Add(Loc.F("the {0} bit straight through", A));
            // the defender's items (TraitBonuses.Effects): less damage anyway, at home, or among friends
            var shield = TraitBonuses.Effects(defender);
            guard *= 1f - shield.guard;
            if (shield.homeGuard > 0f && defender.Owner != null && TerritoryManager.Instance != null
                && TerritoryManager.Instance.OwnerOf(defender.Cell) == defender.Owner)
            { guard *= 1f - shield.homeGuard; notes.Add(Loc.F("the {0} defended its home ground", D)); }
            if (shield.friendGuard > 0f && FriendNear(defender, defender.Cell, attacker)) guard *= 1f - shield.friendGuard;
            dealt = defender.Loss(dealt * Mathf.Max(0.25f, guard));

            defender.Hp -= dealt;
            if (defender.Hp <= 0f && !defender.LimbShed && Abilities.Has(defender, Abilities.Autotomy))
            {
                defender.Hp = 1f;
                defender.LimbShed = true;
                T(defender, "escape");
                notes.Add(Loc.F("the {0} shed a limb and got away", D));
            }
            if (Abilities.Has(attacker, Abilities.BloodFeeding))
            {
                attacker.Hp = Mathf.Min(attacker.MaxHp, attacker.Hp + attacker.Gain(0.5f * dealt));
                notes.Add(Loc.F("the {0} fed on its blood", A));
            }
            if (Abilities.Has(attacker, Abilities.Trample)) Trample(attacker, defender, 0.5f * dealt, notes);

            // touching the defender: what that costs the attacker, whether or not the defender survives
            float hurt = 0f;
            if (!predation && Abilities.Has(defender, Abilities.Poisonous)) Poison(attacker, A, notes);
            if (AnimalActions.Repel(defender, attacker) is string repelled) notes.Add(repelled); // bitter blood, slime (AnimalActions)
            if (Abilities.Has(defender, Abilities.StingingCells)) { hurt += 0.25f * dealt; notes.Add(Loc.F("the {0} was stung", A)); }
            if (Abilities.Has(defender, Abilities.Spines)) { hurt += 0.33f * dealt; notes.Add(Loc.F("the {0} was pricked by the spines", A)); }
            if (Abilities.Has(defender, Abilities.ChemicalSpray))
            {
                hurt += 0.1f * attacker.MaxHp;
                attacker.Hold();
                notes.Add(Loc.F("the {0} was sprayed and loses its next turn", A));
            }

            if (defender.Hp <= 0f)
            {
                T(attacker, "kill");
                Destroy(defender);
                attacker.Hp -= attacker.Loss(hurt);
                KillHeal(attacker);
                string won = Loc.F("{0} attacked the {1} ({2} damage) and wiped it out", A, D, Hp(dealt)) + Reward(attacker, defender);
                if (attacker.Hp <= 0f) { Destroy(attacker); notes.Add(Loc.F("the {0} died of its wounds", A)); }
                Report(won + Notes(notes), cell, mine);
                return;
            }

            // what the hit does to the survivor
            T(defender, "defend");
            if (dealt > 0f) T(defender, "hurt");
            int heldBefore = defender.HeldTurns, poisonBefore = defender.PoisonTurns;
            if (Abilities.Has(attacker, Abilities.Venom)) Poison(defender, D, notes);
            else if (Abilities.Has(attacker, Abilities.StingingCells)) { defender.Poison(); notes.Add(Loc.F("the {0} is poisoned", D)); }
            if (Abilities.Has(attacker, Abilities.Disease)) { defender.Poison(); notes.Add(Loc.F("the {0} is infected", D)); }
            if (Abilities.Has(attacker, Abilities.ElectricShock)) { defender.Hold(); notes.Add(Loc.F("the {0} is stunned and loses its next turn", D)); }
            else if (Abilities.Has(attacker, Abilities.StickyWeb)) { defender.Hold(); notes.Add(Loc.F("the {0} is caught in the web and loses its next turn", D)); }
            else if (Abilities.Has(attacker, Abilities.Constriction)) { defender.Hold(); notes.Add(Loc.F("the {0} is held in its coils and loses its next turn", D)); }
            else if (roll) { defender.Hold(); notes.Add(Loc.F("the {0} is held and loses its next turn", D)); }

            if (defender.HeldTurns > heldBefore || defender.PoisonTurns > poisonBefore) T(attacker, "subdue");

            bool ambush = Abilities.Has(attacker, Abilities.Ambush) && !attacker.ActedThisTurn;
            if (ambush && (Abilities.Has(defender, Abilities.Vigilance) || TraitBonuses.Effects(defender).ambushImmune || AnimalActions.Alerted(defender))) { ambush = false; notes.Add(Loc.F("the {0} saw the ambush coming", D)); }
            float back = ambush || roll || Parasitizes(attacker, defender) || AnimalActions.Sluggish(defender) ? 0f : BackDamage(defender, attacker) * (Abilities.Has(defender, Abilities.TailWeapon) ? 2f : 1f)
                                       * (1f + TraitBonuses.Effects(defender).counterBoost) * (1f - TraitBonuses.Effects(attacker).counterResist);
            if (ambush) notes.Add(Loc.T("an ambush: no counterattack"));
            else if (AnimalActions.Sluggish(defender)) notes.Add(Loc.F("the {0} was too sluggish to fight back", D));
            else if (Abilities.Has(defender, Abilities.TailWeapon)) notes.Add(Loc.F("the {0} swung its tail", D));
            float lost = attacker.Loss(back + hurt);
            attacker.Hp -= lost;
            if (attacker.Hp <= 0f)
            {
                T(defender, "kill");
                Destroy(attacker);
                KillHeal(defender);
                Report(Loc.F("{0} attacked the {1} ({2} damage) but was wiped out by its counterattack", A, D, Hp(dealt)) + Notes(notes) + Reward(defender, attacker), cell, mine);
                return;
            }
            Report(Loc.F("{0} attacked the {1}: {2} damage, {3} back", A, D, Hp(dealt), Hp(lost)) + Notes(notes), cell, mine);
        }

        private static void T(ColonyGroup g, string kind) => Progression.TreeTasks.Count(g, kind);

        // Spiny, rolled-up or shelled prey can't be eaten in one go: it is fought instead. A crushing
        // bite gets through. Items can make it unswallowable too (TraitEffects.swallowImmune: spines,
        // quills, warning colours...).
        private static bool Unswallowable(ColonyGroup g, bool crush) =>
            TraitBonuses.Effects(g).swallowImmune || AnimalActions.Unswallowable(g) ||
            (!crush && (Abilities.Has(g, Abilities.Spines) || Abilities.Has(g, Abilities.RollUp) || Abilities.Has(g, Abilities.ShellRetreat)));

        // Venom or a poisonous bite: a fifth of the victim's HP when the turn ends
        private static void Poison(ColonyGroup g, string name, List<string> notes)
        {
            g.Poison();
            notes.Add(Loc.F("the {0} is poisoned", name));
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
            if (shown) Reported?.Invoke(message, cell);
        }

        // A loss outside a fight (unsuited ground, TerrainStress), for the toast if it is the human's animal
        public static void ReportFor(ColonyGroup g, string message)
        {
            if (g?.Owner != null && g.Owner.IsHuman) Report(message, g.Cell);
            else Fought?.Invoke();
        }

        // Gone without a fight (eaten whole by a lunge feed, AnimalActions)
        internal static void Remove(ColonyGroup g) => Destroy(g);

        private static void Destroy(ColonyGroup g)
        {
            RealmAbilities.WipedOut(g); // its player's realm may make something of it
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
            foreach (var g in colonies.Groups.ToList())
            {
                if (g == null) continue;
                bool fed = !Diets.Starving(g), poisoned = g.PoisonTurns > 0;
                g.BeginTurn(fed);
                float unsuited = TerrainStress.LossOf(g, g.Cell); // a turn on ground it isn't made for
                if (unsuited > 0f && g.Hp > 0f) g.Hp -= unsuited;
                var (stung, by) = Bioworks.Sting(g); // a glowworm grotto's sticky threads, on its tile and next to it
                if (stung > 0f && g.Hp > 0f) g.Hp -= Mathf.Max(1f, Mathf.Round(stung * g.MaxHp));
                if (g.Hp > 0f) continue;
                var name = Loc.T(g.Definition.commonName);
                var cell = g.Cell;
                bool yours = g.Owner != null && g.Owner.IsHuman;
                Destroy(g);
                if (yours) Report(fed && poisoned ? Loc.F("Your {0} died of poison", name)
                                : fed && unsuited > 0f ? Loc.F("Your {0} died on ground it isn't made for", name)
                                : fed && stung > 0f && by != null ? Loc.F("Your {0} was caught in a {1}", name, Loc.T(by.Definition.name))
                                : Loc.F("Your {0} starved: no food on its tile or next to it", name), cell);
                else Debug.Log($"[Combat] A {g.Definition.commonName} died ({(fed ? "poison or unsuited ground" : "starved")})");
            }
        }
    }
}
