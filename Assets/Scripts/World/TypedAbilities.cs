using System.Collections.Generic;
using NaturalHistory.Core;

namespace NaturalHistory.World
{
    // What abilities do in a fight through their type (DamageTypes), from their data (abilities.json).
    // Abilities change no numbers: damage is the normal blow, times how its type stands against
    // the other animal's defenses (no effect / resisted: half / strong: half again).
    //  strikes     its attacks and counterattacks are of its type (an animal with several: the one
    //              that does best against that foe; with none, they have no type)
    //  onHit       "poison", "hold" or "noheal": the ailment its hit gives a target that survives, unless its defenses stop it
    //  onTouch     "poison", "hold" or "noheal": the ailment attacking it gives the attacker, unless its defenses stop it
    //  withFriend  only with another group of its side (of its species, if wild) next to it (or its target)
    // A defense type's ability (armour, a thick hide) gives that defense type (damage_types.json).
    public static class TypedAbilities
    {
        private static IEnumerable<AbilityDefinition> Active(ColonyGroup g)
        {
            if (g?.Definition == null) yield break;
            foreach (var a in Abilities.Of(g)) // (and those its player's items give it: Abilities.Gained)
                if (Abilities.Has(g, a.id)) yield return a;
        }

        private static string Named(string who, AbilityDefinition a) => Loc.F("the {0}: {1}", who, Loc.T(a.name));

        // The type of g's blows on foe (null for none) and its damage factor; at: where the friend
        // must be for a withFriend ability (the foe's tile when attacking, g's own when striking back);
        // forced: the type of this one attack (a death roll shears)
        public static string Strike(ColonyGroup g, ColonyGroup foe, HexCell at, out float factor, string forced = null)
        {
            factor = 1f;
            if (g == null || foe == null) return null;
            if (!string.IsNullOrEmpty(forced)) { factor = DamageTypes.Factor(foe, forced); return forced; }
            string best = null;
            foreach (var a in Active(g))
            {
                if (!a.strikes || !DamageTypes.IsAttack(a.type) || (a.withFriend && !Combat.FriendNear(g, at, foe))) continue;
                float k = DamageTypes.Factor(foe, a.type);
                if (best == null || k > factor) { best = a.type; factor = k; }
            }
            if (best == null) factor = 1f;
            return best;
        }

        // What attacking g does to the attacker: poisoned or held
        public static void Touch(ColonyGroup g, ColonyGroup attacker, List<string> notes, string name, string attackerName)
        {
            foreach (var a in Active(g))
            {
                if (string.IsNullOrEmpty(a.onTouch) || (a.withFriend && !Combat.FriendNear(g, g.Cell, attacker))) continue;
                if (Effect(attacker, a.onTouch, a.type, notes, attackerName)) notes?.Add(Named(name, a));
            }
        }

        // What g's hit does to a foe that survives it
        public static void OnHit(ColonyGroup g, ColonyGroup foe, List<string> notes, string name, string foeName)
        {
            foreach (var a in Active(g))
            {
                if (string.IsNullOrEmpty(a.onHit) || (a.withFriend && !Combat.FriendNear(g, foe.Cell, foe))) continue;
                if (Effect(foe, a.onHit, a.type, notes, foeName)) notes?.Add(Named(name, a));
            }
        }

        // Poisons or holds g, unless its defenses stop the type; whether it took hold
        private static bool Effect(ColonyGroup g, string effect, string type, List<string> notes, string name)
        {
            if (string.IsNullOrEmpty(effect) || g == null) return false;
            if (!Combat.Takes(g, type, notes)) return false;
            if (effect == "poison")
            {
                g.Poison();
                notes?.Add(Loc.F("the {0} is poisoned", name));
            }
            else if (effect == "noheal")
            {
                g.StopHealing();
                notes?.Add(Loc.F("the {0} can't heal next turn", name));
            }
            else
            {
                g.Hold();
                notes?.Add(Loc.F("the {0} is held: half its actions next turn", name));
            }
            return true;
        }
    }
}
