using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Progression;
using UnityEngine;

namespace NaturalHistory.World
{
    // The special actions by which an animal learns from another kind next to it (AnimalActions):
    //  - Mimic (vocal_mimicry): mockingbirds, lyrebirds, parrots and ravens copy the sounds around
    //    them, so the species takes the neighbour's sounds: its special actions of the sound type
    //    and its roar (SongActions), and its abilities of the sound type and vigilance (SongAbilities)
    //  - Change colour (colour_change): chameleons, octopuses, cuttlefish, squid and flatfish take on
    //    the colours and patterns of what is round them, so the species takes the neighbour's colour
    //    traits: warning colours, mimicry and structural colour (Functions: ColourItems), and
    //    camouflage, eyespots and hypnotic displays (ColourAbilities)
    //  - Copy blows (blow_mimicry): apes and macaques watch how another kind strikes and try it
    //    themselves, so the species takes the neighbour's blows that hands and feet could do: its
    //    special actions of the strike type (not a tail's sweep) and the club strike and powerful
    //    kick abilities (BlowActions, BlowAbilities)
    // All of those the neighbour knows and the learner doesn't, at once, for good, even ones its kind
    // could never have by itself: an action as learnt (SpeciesTraits.learnt), an ability as engulfing
    // keeps one (SpeciesTraits.absorbed), an item without its prerequisites. What a player's group
    // knows is its player's for its species. The wild is one more player, with one set for all its
    // species: what any wild animal on the map has, and what the wild has learnt this way
    // (EvolutionManager.WildShared). So the wild learns from the players' animals and they from it,
    // and a wild animal has nothing to learn from another.
    public static class Imitation
    {
        public const string Mimic = "vocal_mimicry", ColourChange = "colour_change", CopyBlows = "blow_mimicry";

        // the sounds: special actions of the sound type, the roar, and the abilities of the sound type and vigilance
        private static readonly string[] SongActions = { AnimalActions.ThreatDisplay };
        private static readonly string[] SongAbilities = { Abilities.Vigilance };
        // the colours: warning, mimicking and structural colours (Functions), camouflage, eyespots, hypnotic displays
        private static readonly string[] ColourItems =
            { "warning_colours", "mimicry", "batesian_mimicry", "mullerian_mimicry", "structural_colour" };
        private static readonly string[] ColourAbilities = { Abilities.Camouflage, "eyespots", "hypnotic_display" };

        // the blows: kick, shell smash (a stone for a hammer) and stampede (a charging display), and two abilities
        private static readonly string[] BlowActions = { "kick", "shell_smash", "stampede" };
        private static readonly string[] BlowAbilities = { "club_strike", "powerful_kick" };

        public static bool Is(string actionId) => actionId is Mimic or ColourChange or CopyBlows;

        private static bool Teaches(string actionId, ActionDefinition a) =>
            actionId == Mimic ? a.id != Mimic && (a.type == "sound" || SongActions.Contains(a.id))
            : actionId == CopyBlows && a.type == "strike" && BlowActions.Contains(a.id);

        private static bool Teaches(string actionId, AbilityDefinition a) =>
            actionId == Mimic ? a.type == "sound" || SongAbilities.Contains(a.id)
            : actionId == CopyBlows ? BlowAbilities.Contains(a.id) : ColourAbilities.Contains(a.id);

        // The set a group's learning goes to: its player's for its species, or the wild's for all of it
        private static SpeciesTraits Store(ColonyGroup g) =>
            EvolutionManager.Instance?.TraitsOf(g.Owner != null ? g.Owner.Index : EvolutionManager.WildPlayer,
                                                g.Owner != null ? g.Definition.id : EvolutionManager.WildShared);

        // Whether g's species (or the wild, for a wild group) has learnt action `id`
        public static bool Learnt(ColonyGroup g, string id) =>
            g?.Definition != null && EvolutionManager.Instance != null && Store(g) is SpeciesTraits t && t.learnt.Count > 0 && t.learnt.Contains(id);

        // What a group knows: its special actions, abilities and Functions items. The wild's, for
        // every wild group, worked out once a frame.
        private sealed class Knowledge { public readonly HashSet<string> actions = new(), abilities = new(), functions = new(); }
        private static Knowledge wild;
        private static int wildFrame = -1;

        private static Knowledge Knows(ColonyGroup g)
        {
            var evolution = EvolutionManager.Instance;
            if (g.Owner != null)
            {
                var k = new Knowledge();
                k.actions.UnionWith(AnimalActions.Of(g).Select(a => a.id));
                k.abilities.UnionWith(Abilities.Of(g).Where(a => Abilities.Has(g, a.id)).Select(a => a.id));
                k.functions.UnionWith(evolution.TraitsOf(g.Owner.Index, g.Definition.id).functions);
                return k;
            }
            if (wildFrame == Time.frameCount && wild != null) return wild;
            var w = new Knowledge();
            var shared = evolution.TraitsOf(EvolutionManager.WildPlayer, EvolutionManager.WildShared);
            w.actions.UnionWith(shared.learnt);
            w.abilities.UnionWith(shared.absorbed);
            w.functions.UnionWith(shared.functions);
            var seen = new HashSet<string>();
            foreach (var o in SpeciesColonies.Instance != null ? SpeciesColonies.Instance.Groups : new List<ColonyGroup>())
            {
                if (o == null || o.Owner != null || o.Definition == null || !seen.Add(o.Definition.id)) continue;
                w.actions.UnionWith(AnimalActions.Of(o).Select(a => a.id));
                w.abilities.UnionWith(Abilities.Of(o.Definition).Select(a => a.id));
                if (evolution.TraitsOf(EvolutionManager.WildPlayer, o.Definition.id) is SpeciesTraits t) w.functions.UnionWith(t.functions);
            }
            wildFrame = Time.frameCount;
            return wild = w;
        }

        // What `from` could teach `g` by `actionId`
        private static (List<ActionDefinition> actions, List<AbilityDefinition> abilities, List<TreeNodeDefinition> items) Lessons(ColonyGroup g, ColonyGroup from, string actionId)
        {
            var actions = new List<ActionDefinition>();
            var abilities = new List<AbilityDefinition>();
            var items = new List<TreeNodeDefinition>();
            var progression = ProgressionManager.Instance;
            if (g?.Definition == null || from?.Definition == null || EvolutionManager.Instance == null || progression == null) return (actions, abilities, items);
            if (g.Owner == null && from.Owner == null) return (actions, abilities, items); // the wild knows what the wild knows
            var mine = Knows(g);
            var theirs = Knows(from);
            foreach (var id in theirs.actions)
                if (!mine.actions.Contains(id) && AnimalActions.Get(id) is ActionDefinition a && Teaches(actionId, a)) actions.Add(a);
            foreach (var id in theirs.abilities)
                if (!mine.abilities.Contains(id) && Abilities.Get(id) is AbilityDefinition a && Teaches(actionId, a)) abilities.Add(a);
            if (actionId == ColourChange)
                foreach (var id in ColourItems)
                    if (theirs.functions.Contains(id) && !mine.functions.Contains(id) && progression.Morphology.Get(id) is TreeNodeDefinition node) items.Add(node);
            return (actions, abilities, items);
        }

        // An animal of another kind on `cell` that has something to teach g, or null
        public static ColonyGroup Teacher(ColonyGroup g, HexCell cell, string actionId)
        {
            var colonies = SpeciesColonies.Instance;
            if (g?.Definition == null || cell == null || colonies == null) return null;
            foreach (var o in colonies.GroupsAt(cell))
            {
                if (o == null || o == g || o.Definition == null || o.Definition.id == g.Definition.id) continue;
                var (actions, abilities, items) = Lessons(g, o, actionId);
                if (actions.Count + abilities.Count + items.Count > 0) return o;
            }
            return null;
        }

        // g learns everything `from` has to teach it, for good; their names, or null if there was nothing
        public static string Learn(ColonyGroup g, ColonyGroup from, string actionId)
        {
            var (actions, abilities, items) = Lessons(g, from, actionId);
            if (actions.Count + abilities.Count + items.Count == 0) return null;
            var store = Store(g);
            var names = new List<string>();
            foreach (var a in actions) { store.learnt.Add(a.id); names.Add(Loc.T(a.name)); }
            foreach (var a in abilities) { store.absorbed.Add(a.id); names.Add(Loc.T(a.name)); }
            foreach (var n in items) { store.functions.Add(n.id); names.Add(Loc.T(n.displayName)); }
            wildFrame = -1;
            ProgressionManager.Instance?.ItemsAcquired(); // its groups' abilities and bonuses change (TraitBonuses.Version)
            if (g.Owner != null) TreeTasks.Recheck(g.Owner.Index, g.Definition.id); // items after it may follow
            return string.Join(", ", names);
        }
    }
}
