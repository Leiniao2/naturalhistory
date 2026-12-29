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
    //    them, so the player's species takes one of the neighbour's sounds: a call, a song or a
    //    sound-type ability (SongItems, SongAbilities)
    //  - Change colour (colour_change): chameleons, octopuses, cuttlefish, squid and flatfish take on
    //    the colours and patterns of what is round them, so the species takes one of the neighbour's
    //    colour traits: warning colours, mimicry, camouflage, eyespots (ColourItems, ColourAbilities)
    // One of those the neighbour has (its player's items for the species, or the wild's: the ones it
    // is born with) and the species lacks, at random, for good: an item is had without its
    // prerequisites (an ability is kept as engulfing keeps one, SpeciesTraits.absorbed). An item the
    // species can't have at all (EvolutionData.CanAcquire) isn't taken. Only a player's groups
    // learn: a wild one's action has no one to keep it.
    public static class Imitation
    {
        public const string Mimic = "vocal_mimicry", ColourChange = "colour_change";

        // the sounds: calls and songs (Behaviors), and the abilities of the sound type
        private static readonly string[] SongItems =
            { "vocal_communication", "alarm_calls", "referential_calls", "duets", "learned_song", "whale_song", "infrasound", "stridulation" };
        private static readonly string[] SongAbilities = { Abilities.Vigilance }; // and every ability of the "sound" type
        // the colours: warning, mimicking and display colours (Functions, Behaviors), camouflage and eyespots
        private static readonly string[] ColourItems =
            { "warning_colours", "mimicry", "batesian_mimicry", "mullerian_mimicry", "structural_colour", "colour_signals", "eyespot_display" };
        private static readonly string[] ColourAbilities = { Abilities.Camouflage, "eyespots" };

        public static bool Is(string actionId) => actionId is Mimic or ColourChange;

        // What `from` could teach `g` by `actionId`: abilities, and items with whether each is a Function
        private static (List<AbilityDefinition> abilities, List<(TreeNodeDefinition node, bool isFunction)> items) Lessons(ColonyGroup g, ColonyGroup from, string actionId)
        {
            var abilities = new List<AbilityDefinition>();
            var items = new List<(TreeNodeDefinition, bool)>();
            var evolution = EvolutionManager.Instance;
            var progression = ProgressionManager.Instance;
            if (g?.Owner == null || g.Definition == null || from?.Definition == null || evolution == null || progression == null) return (abilities, items);
            bool song = actionId == Mimic;
            foreach (var a in Abilities.Of(from))
                if (Abilities.Has(from, a.id) && !Abilities.Has(g, a.id)
                    && (song ? a.type == "sound" || SongAbilities.Contains(a.id) : ColourAbilities.Contains(a.id)))
                    abilities.Add(a);
            var mine = evolution.TraitsOf(g.Owner.Index, g.Definition.id);
            var theirs = evolution.TraitsOf(from.Owner != null ? from.Owner.Index : EvolutionManager.WildPlayer, from.Definition.id);
            if (mine == null || theirs == null) return (abilities, items);
            foreach (var id in song ? SongItems : ColourItems)
                foreach (var (tree, isFunction, had, has) in new[]
                         {
                             (progression.Morphology, true, theirs.functions, mine.functions),
                             (progression.Ethology, false, theirs.behaviors, mine.behaviors),
                         })
                    if (had.Contains(id) && !has.Contains(id) && tree.Get(id) is TreeNodeDefinition node && EvolutionData.CanAcquire(g.Definition, node, isFunction))
                        items.Add((node, isFunction));
            return (abilities, items);
        }

        // An animal of another kind on `cell` that has something to teach g, or null
        public static ColonyGroup Teacher(ColonyGroup g, HexCell cell, string actionId)
        {
            var colonies = SpeciesColonies.Instance;
            if (g?.Definition == null || cell == null || colonies == null) return null;
            foreach (var o in colonies.GroupsAt(cell))
            {
                if (o == null || o == g || o.Definition == null || o.Definition.id == g.Definition.id) continue;
                var (abilities, items) = Lessons(g, o, actionId);
                if (abilities.Count + items.Count > 0) return o;
            }
            return null;
        }

        // g learns one thing from `from`, for good; its name, or null if there was nothing
        public static string Learn(ColonyGroup g, ColonyGroup from, string actionId, System.Random rng)
        {
            var (abilities, items) = Lessons(g, from, actionId);
            int n = abilities.Count + items.Count;
            if (n == 0) return null;
            int pick = rng.Next(n);
            var evolution = EvolutionManager.Instance;
            var traits = evolution.TraitsOf(g.Owner.Index, g.Definition.id);
            string name;
            if (pick < abilities.Count)
            {
                traits.absorbed.Add(abilities[pick].id);
                name = Loc.T(abilities[pick].name);
            }
            else
            {
                var (node, isFunction) = items[pick - abilities.Count];
                (isFunction ? traits.functions : traits.behaviors).Add(node.id);
                name = Loc.T(node.displayName);
            }
            ProgressionManager.Instance?.ItemsAcquired(); // its groups' abilities and bonuses change (TraitBonuses.Version)
            TreeTasks.Recheck(g.Owner.Index, g.Definition.id); // items after it may follow
            return name;
        }
    }
}
