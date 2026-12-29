using System.Collections.Generic;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    // The abilities whose effect in a fight is all in their data (abilities.json), each working
    // through its type (DamageTypes): an attack type is stopped or weakened by the defenses of the
    // animal it works on; a defense type (armour, a thick hide) always works.
    //  hit       its attacks deal this much more, times the type's factor on the target
    //  onHit     "poison" or "hold": what its hit does to a target that survives, unless its defenses stop it
    //  guard     it takes this much less damage (an attack type's only if the attacker is open to it:
    //            eyespots don't startle an animal with no nerves)
    //  back      whatever attacks it takes back this share of the damage it deals, times the type's factor
    //  onTouch   "poison" or "hold": what attacking it does to the attacker, unless its defenses stop it
    //  counter   its counterattacks deal this much more, times the type's factor on the attacker
    //  deter     the first predator to go for it in a turn gives up (AnimalActions.Ignored), unless open to it
    //  withFriend  only with another group of its side (of its species, if wild) next to it
    // (abilities with their own code in Combat and AnimalActions have none of these fields)
    public static class TypedAbilities
    {
        private static IEnumerable<AbilityDefinition> Active(ColonyGroup g)
        {
            if (g?.Definition == null) yield break;
            foreach (var a in Abilities.Of(g.Definition))
                if (Abilities.Has(g, a.id)) yield return a;
        }

        private static bool Attack(AbilityDefinition a) => DamageTypes.IsAttack(a.type);

        private static string Named(string who, AbilityDefinition a) => Loc.F("the {0}: {1}", who, Loc.T(a.name));

        // How much harder g hits foe (1 for no difference); notes: the report's, null for the forecast
        public static float Hit(ColonyGroup g, ColonyGroup foe, List<string> notes = null, string name = null)
        {
            float f = 1f;
            foreach (var a in Active(g))
            {
                if (a.hit <= 0f || (a.withFriend && !Combat.FriendNear(g, foe.Cell, foe))) continue;
                float k = DamageTypes.Factor(foe, a.type);
                f *= 1f + a.hit * k;
                if (notes == null) continue;
                if (k > 0f) notes.Add(Named(name, a));
                if (DamageTypes.Note(foe, a.type) is string why) notes.Add(why);
            }
            return f;
        }

        // The share of the damage g still takes from attacker (1 for all of it)
        public static float Guard(ColonyGroup g, ColonyGroup attacker, List<string> notes = null, string name = null)
        {
            float f = 1f;
            foreach (var a in Active(g))
            {
                if (a.guard <= 0f || (a.withFriend && !Combat.FriendNear(g, g.Cell, attacker))) continue;
                if (Attack(a) && attacker != null && !Combat.Takes(attacker, a.type, notes)) continue;
                f *= 1f - a.guard;
                notes?.Add(Named(name, a));
            }
            return f;
        }

        // What attacking g costs the attacker in HP, for `dealt` damage; with apply, also its
        // poison or hold (the forecast leaves them out)
        public static float Back(ColonyGroup g, ColonyGroup attacker, float dealt, List<string> notes = null, string name = null, string attackerName = null, bool apply = false)
        {
            float hurt = 0f;
            foreach (var a in Active(g))
            {
                if ((a.back <= 0f && string.IsNullOrEmpty(a.onTouch)) || (a.withFriend && !Combat.FriendNear(g, g.Cell, attacker))) continue;
                if (a.back > 0f)
                {
                    float k = DamageTypes.Factor(attacker, a.type);
                    hurt += a.back * dealt * k;
                    if (notes != null && k > 0f) notes.Add(Named(name, a));
                    if (notes != null && DamageTypes.Note(attacker, a.type) is string why) notes.Add(why);
                }
                if (apply) Effect(attacker, a.onTouch, a.type, notes, attackerName);
            }
            return hurt;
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

        // How much harder g's counterattack on attacker is (1 for no difference)
        public static float Counter(ColonyGroup g, ColonyGroup attacker, List<string> notes = null, string name = null)
        {
            float f = 1f;
            foreach (var a in Active(g))
            {
                if (a.counter <= 0f || (a.withFriend && !Combat.FriendNear(g, g.Cell, attacker))) continue;
                float k = DamageTypes.Factor(attacker, a.type);
                f *= 1f + a.counter * k;
                if (notes != null && k > 0f) notes.Add(Named(name, a));
            }
            return f;
        }

        // The ability of g that puts off a predator going for it, or null (its once-a-turn is in AnimalActions)
        public static AbilityDefinition Deterrent(ColonyGroup g, ColonyGroup attacker)
        {
            foreach (var a in Active(g))
                if (a.deter && (!a.withFriend || Combat.FriendNear(g, g.Cell, attacker)) && DamageTypes.TakesEffect(attacker, a.type)) return a;
            return null;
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
            else
            {
                g.Hold();
                notes?.Add(Loc.F("the {0} is held: half its actions next turn", name));
            }
            return true;
        }
    }
}
