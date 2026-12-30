using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using UnityEngine;

namespace NaturalHistory.World
{
    [Serializable]
    public class DamageTypeDefinition
    {
        public string id, name, color, description;
        // a defense: which animals have it (any one of these), and how it stands against attack types
        public List<string> tags = new(), groups = new(), except = new(), species = new(), abilities = new();
        public string gene;
        public float minGene;
        public List<string> immune = new(), resist = new(), weak = new();
        public Color Color => ColorUtility.TryParseHtmlString(color, out var c) ? c : Color.white;
    }

    [Serializable]
    public class DamageTypesFile { public List<DamageTypeDefinition> attacks, defenses; }

    // Attack and defense types (Resources/Data/damage_types.json): each special action and each
    // ability whose effect hits another animal has an attack type (light, acid, electricity, sound,
    // water, shearing, blunt force, piercing, entangling, poison, heat, mind, mass attack, smoke and
    // ink); an animal's body gives it defense types (spiny, hair, chitin, calcium or keratin armour,
    // a toxic body, silica armour, insensitive, ultrasound, electric sense, a fat layer). Against
    // its defenses an attack type is
    //   immune: nothing happens (special actions can't be aimed at it; ink doesn't hide from it)
    //   resist: half damage, and a stun, hold or poison doesn't take hold
    //   weak:   half again as much damage
    // With several defenses, each resist cancels a weak and any immune wins. Ordinary attacks have
    // no type: only special actions and the abilities' extra effects (venom, a stun, a web, spines
    // and sprays that hurt the attacker...) go by it.
    public static class DamageTypes
    {
        public enum Stand { Immune, Resist, Normal, Weak }

        public const float ResistFactor = 0.5f, WeakFactor = 1.5f;

        private static DamageTypesFile file;
        private static Dictionary<string, DamageTypeDefinition> byId;
        private static readonly Dictionary<string, List<DamageTypeDefinition>> bySpecies = new();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void Reset() { file = null; byId = null; bySpecies.Clear(); }

        private static DamageTypesFile File
        {
            get
            {
                if (file != null) return file;
                var asset = Resources.Load<TextAsset>("Data/damage_types");
                file = asset != null ? JsonUtility.FromJson<DamageTypesFile>(asset.text) : null;
                file ??= new DamageTypesFile();
                file.attacks ??= new(); file.defenses ??= new();
                byId = new();
                foreach (var t in file.attacks.Concat(file.defenses)) byId[t.id] = t;
                return file;
            }
        }

        public static IReadOnlyList<DamageTypeDefinition> Attacks => File.attacks;
        public static IReadOnlyList<DamageTypeDefinition> Defenses => File.defenses;

        public static DamageTypeDefinition Get(string id)
        {
            if (string.IsNullOrEmpty(id)) return null;
            _ = File;
            return byId.TryGetValue(id, out var t) ? t : null;
        }

        public static bool IsAttack(string id) => File.attacks.Any(t => t.id == id);

        // Its icon: a round badge for an attack type, a shield for a defense type
        public static Texture2D Icon(string id) => string.IsNullOrEmpty(id) ? null : Resources.Load<Texture2D>("UI/Types/" + id);

        // "Poison", translated
        public static string Name(string id) => Get(id) is { } t ? Loc.T(t.name) : "";

        // The defense types the species' body gives it (abilities its players' groups have only once unlocked: DefensesOf(group))
        public static List<DamageTypeDefinition> DefensesOf(SpeciesDefinition def)
        {
            if (def == null) return new();
            if (bySpecies.TryGetValue(def.id, out var list)) return list;
            var tags = EvolutionData.TagsOf(def);
            // (`except` leaves out a group's body, not an ability: a mammoth's thick coat is still hair)
            list = File.defenses.Where(d =>
                (!d.except.Contains(def.group ?? "") &&
                 (d.species.Contains(def.id) || d.groups.Contains(def.group ?? "") || d.tags.Any(tags.Contains)
                  || (!string.IsNullOrEmpty(d.gene) && Gene(def, d.gene) >= d.minGene)))
                || d.abilities.Any(a => Abilities.Of(def).Any(x => x.id == a))).ToList();
            bySpecies[def.id] = list;
            return list;
        }

        // The group's defense types now: an ability's only once its players' group has it, and the
        // ones of the abilities its player's items give it besides (Abilities.Gained)
        public static List<DamageTypeDefinition> DefensesOf(ColonyGroup g)
        {
            if (g?.Definition == null) return new();
            var list = DefensesOf(g.Definition).Where(d => ByBody(g.Definition, d) || d.abilities.Any(a => Abilities.Has(g, a))).ToList();
            var gained = g.Owner != null ? Abilities.Gained(g.Definition, g.Owner.Index) : null;
            if (gained is { Count: > 0 })
                list.AddRange(File.defenses.Where(d => !list.Contains(d) && d.abilities.Any(a => gained.Any(x => x.id == a))));
            return list;
        }

        private static bool ByBody(SpeciesDefinition def, DamageTypeDefinition d) =>
            !d.except.Contains(def.group ?? "") && (d.species.Contains(def.id) || d.groups.Contains(def.group ?? "") || d.tags.Any(EvolutionData.TagsOf(def).Contains)
            || (!string.IsNullOrEmpty(d.gene) && Gene(def, d.gene) >= d.minGene));

        private static float Gene(SpeciesDefinition def, string gene)
        {
            if (def.genes == null) return 0f;
            foreach (var v in def.genes) if (v != null && v.gene == gene) return v.expression;
            return 0f;
        }

        // How the group stands against an attack type (Normal for none); `by`: the defense that decides it
        public static Stand Against(ColonyGroup g, string attack, out DamageTypeDefinition by)
        {
            by = null;
            if (string.IsNullOrEmpty(attack) || g == null) return Stand.Normal;
            int net = 0;
            foreach (var d in DefensesOf(g))
            {
                if (d.immune.Contains(attack)) { by = d; return Stand.Immune; }
                if (d.resist.Contains(attack)) { net--; if (net < 0) by = d; }
                if (d.weak.Contains(attack)) { net++; if (net > 0) by = d; }
            }
            return net < 0 ? Stand.Resist : net > 0 ? Stand.Weak : Stand.Normal;
        }

        public static Stand Against(ColonyGroup g, string attack) => Against(g, attack, out _);

        public static float Factor(Stand s) => s switch { Stand.Immune => 0f, Stand.Resist => ResistFactor, Stand.Weak => WeakFactor, _ => 1f };

        // The damage factor of an attack type on the group
        public static float Factor(ColonyGroup g, string attack) => Factor(Against(g, attack));

        // Whether a stun, hold or poison of this type takes hold on it
        public static bool TakesEffect(ColonyGroup g, string attack) => Against(g, attack) >= Stand.Normal;

        // A note for the fight report on how its defenses met the attack, or null
        public static string Note(ColonyGroup g, string attack)
        {
            var s = Against(g, attack, out var by);
            if (by == null || s == Stand.Normal) return null;
            string who = Loc.T(g.Definition?.commonName ?? "?"), what = Name(attack), how = Loc.T(by.name);
            return s switch
            {
                Stand.Immune => Loc.F("the {0} is immune to {1} ({2})", who, what, how),
                Stand.Resist => Loc.F("the {0} resists {1} ({2})", who, what, how),
                _            => Loc.F("the {0} is weak to {1} ({2})", who, what, how),
            };
        }

        // A type's counters on one line, after an ability's or action's description:
        // "Shearing · Resisted by: Hair, Chitin armour..."
        public static string Brief(string type)
        {
            var d = Get(type);
            if (d == null) return "";
            var lines = Counters(d);
            return lines.Count == 0 ? Loc.T(d.name) : Loc.T(d.name) + " · " + string.Join("; ", lines);
        }

        // What a defense type does, for its tooltip: "Immune to Smoke and ink. Resists ... Weak to ..."
        public static string Describe(DamageTypeDefinition d) =>
            d == null ? "" : string.Join("\n", new[] { Loc.T(d.description) }.Concat(Counters(d)));

        // What the type beats and what beats it, one line each (an attack type: no effect on, resisted by,
        // strong against; a defense type: immune to, resists, weak to)
        public static List<string> Relations(string type) => Get(type) is { } d ? Counters(d) : new();

        private static List<string> Counters(DamageTypeDefinition d)
        {
            var parts = new List<string>();
            string Names(List<string> ids) => string.Join(Loc.T(", "), ids.Select(Name));
            if (d.immune.Count > 0) parts.Add(Loc.F("Immune to: {0}", Names(d.immune)));
            if (d.resist.Count > 0) parts.Add(Loc.F("Resists (half damage, no stun or poison): {0}", Names(d.resist)));
            if (d.weak.Count > 0) parts.Add(Loc.F("Weak to (half again the damage): {0}", Names(d.weak)));
            if (IsAttack(d.id))
            {
                var immune = File.defenses.Where(x => x.immune.Contains(d.id)).Select(x => x.id).ToList();
                var resist = File.defenses.Where(x => x.resist.Contains(d.id)).Select(x => x.id).ToList();
                var weak = File.defenses.Where(x => x.weak.Contains(d.id)).Select(x => x.id).ToList();
                if (immune.Count > 0) parts.Add(Loc.F("No effect on: {0}", Names(immune)));
                if (resist.Count > 0) parts.Add(Loc.F("Resisted by: {0}", Names(resist)));
                if (weak.Count > 0) parts.Add(Loc.F("Strong against: {0}", Names(weak)));
            }
            return parts;
        }
    }
}
