using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using UnityEngine;

namespace NaturalHistory.World
{
    // What a natural event (NaturalEvents.Struck) does to the animals on the tiles it hits. On the
    // tile it strikes hardest (the event's own tile; for a rockslide or avalanche the tile below the
    // slope) every group loses all its HP; on the rest of the tiles it hits (the ring around that
    // one, and a flood's river, a tsunami's low coast, a calving glacier's sea; for a sandstorm or
    // blizzard, the other tiles it sweeps over instead of the ring) half its maximum HP,
    // or three quarters for the layer an event hits hardest: winds (tornadoes, sandstorms,
    // blizzards) the fliers and animals in the sky, tsunamis everything living in the water,
    // earthquakes the animals underground and in the soil. A wildfire has no worst tile: every group
    // on the tiles it burns loses half. Some layers are out of reach (Spared): animals on the wing
    // only feel the winds, meteors and eruptions; the winds don't reach under the ground or the sea,
    // nor fire under the ground; a rockslide or avalanche only what lives on land (not the sea next
    // to the slope, nor the seabed or the ground beneath). A group at 0 HP is wiped out.
    //
    // Hard times drive evolution: for each of its groups that lives through the event, a player
    // gains EP (SurvivorPoints, up to MaxPointsPerEvent an event), the human through
    // ProgressionManager, the AI players through AiPlayers.
    public class DisasterEffects : MonoBehaviour
    {
        public const float Impact = 1f;             // the share lost on the tile an event strikes hardest
        public const float Ring   = 0.5f;           // the share lost on the other tiles it hits
        public const float Harder = 0.75f;          // …and by the layer an event hits hardest there
        public const int SurvivorPoints = 8;        // EP per group of a player that lives through it
        public const int MaxPointsPerEvent = 24;

        private NaturalEvents events;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<DisasterEffects>() != null) return;
            new GameObject("DisasterEffects").AddComponent<DisasterEffects>();
        }

        private void Update()
        {
            if (events != null || NaturalEvents.Instance == null) return;
            events = NaturalEvents.Instance; // it may start after this component
            events.Struck += OnStruck;
        }

        private void OnDestroy()
        {
            if (events != null) events.Struck -= OnStruck;
        }

        // Whether `kind` can't reach `g` where it lives: animals on the wing only feel the winds,
        // meteors and eruptions; the winds don't reach under the ground or the sea, nor fire under the
        // ground; slides (rockslides, avalanches) only the land's surface, not the water or below
        public static bool Spared(Phenomenon kind, ColonyGroup g)
        {
            bool winds = kind is Phenomenon.Tornado or Phenomenon.Sandstorm or Phenomenon.Blizzard;
            if (g.Niche == Niche.Air) return !(winds || kind is Phenomenon.Meteor or Phenomenon.Eruption);
            if (Slide(kind)) return g.Cell == null || g.Cell.IsWater || Niches.LayerOf(g.Niche) == MapLayer.Under;
            return (winds || kind == Phenomenon.Wildfire) && Niches.LayerOf(g.Niche) == MapLayer.Under;
        }

        private static bool Slide(Phenomenon kind) => kind is Phenomenon.Rockslide or Phenomenon.Avalanche;

        // Whether `kind` reaches any animal in `layer` (as Spared): the sky only the winds, meteors and
        // eruptions; under the ground or the sea everything but the winds, fire and slides
        public static bool Reaches(Phenomenon kind, MapLayer layer)
        {
            bool winds = kind is Phenomenon.Tornado or Phenomenon.Sandstorm or Phenomenon.Blizzard;
            return layer switch
            {
                MapLayer.Sky   => winds || kind is Phenomenon.Meteor or Phenomenon.Eruption,
                MapLayer.Under => !(winds || kind == Phenomenon.Wildfire || Slide(kind)),
                _              => true,
            };
        }

        // Whether the human player would care: one of their groups lives in a layer `kind` reaches (the
        // surface and the sky count as one view, as for discoveries); with no groups, always
        public static bool HumanFeels(Phenomenon kind)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || SpeciesColonies.SafariMode) return true;
            var layers = colonies.Groups.Where(g => g != null && g.Owner != null && g.Owner.IsHuman).Select(g => g.Layer).Distinct().ToList();
            if (layers.Count == 0) return true;
            return layers.Any(l => l == MapLayer.Under ? Reaches(kind, MapLayer.Under) : Reaches(kind, MapLayer.Surface) || Reaches(kind, MapLayer.Sky));
        }

        // Whether `g` is in the layer `kind` hits hardest
        public static bool HitHarder(Phenomenon kind, ColonyGroup g) => kind switch
        {
            Phenomenon.Tornado or Phenomenon.Sandstorm or Phenomenon.Blizzard => Niches.IsFlyer(g.Definition) || Niches.LayerOf(g.Niche) == MapLayer.Sky,
            Phenomenon.Tsunami    => g.Cell != null && g.Cell.IsWater,
            Phenomenon.Earthquake => g.Niche == Niche.Underground || Niches.InSoil(g.Definition),
            _ => false,
        };

        // The share of its maximum HP `g` loses to `kind` (0 when spared)
        public static float LossFor(Phenomenon kind, ColonyGroup g, HexCell impact)
        {
            if (Spared(kind, g)) return 0f;
            if (g.Cell == impact) return Impact;
            return HitHarder(kind, g) ? Harder : Ring;
        }

        private void OnStruck(Phenomenon kind, HexCell impact, IReadOnlyList<HexCell> area)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || area == null) return;
            var hit = new HashSet<HexCell>(area.Where(c => c != null));
            var groups = colonies.Groups.Where(g => g != null && g.Definition != null && g.Cell != null && hit.Contains(g.Cell)).ToList();
            if (groups.Count == 0) return;

            string name = NaturalEvents.InSentence(Loc.T(NaturalEvents.Names[(int)kind]));
            var survivors = new Dictionary<int, int>(); // player index -> groups that lived through it
            int humanLost = 0, humanWiped = 0;
            bool changed = false;
            foreach (var g in groups)
            {
                if (RealmAbilities.Has(g.Owner, RealmAbilities.NoDisasters)) continue; // kellwasser_survivors
                if (Bioworks.Shields(g, kind)) continue; // a shell bank or beaver pond of its owner's on or next to its tile
                float share = LossFor(kind, g, impact);
                if (share <= 0f) continue; // out of its reach: not hit, not a survivor either
                var e = TraitBonuses.Effects(g);
                if (e.disasterHalf.Contains(kind.ToString())) share *= 0.5f; // an item made for this one (TraitEffects.disasterHalf)
                float dealt = g.Loss(g.MaxHp * share * (1f - e.disasterResist)); // its items may soften it (whole points, ColonyGroup.Loss)
                g.Hp -= dealt;
                bool human = g.Owner != null && g.Owner.IsHuman;
                if (human) humanLost++;
                if (g.Hp <= 0f)
                {
                    if (human) humanWiped++;
                    EvolutionManager.Instance?.RemoveCopy(g);
                    colonies.DespawnColony(g);
                    changed = true;
                    continue;
                }
                if (g.Owner != null) survivors[g.Owner.Index] = survivors.TryGetValue(g.Owner.Index, out int n) ? n + 1 : 1;
                if (dealt > 0f) RealmAbilities.StruckByDisaster(g); // putorana_plateau: new forms out of the ashes
            }
            if (changed) TerritoryManager.Instance?.Refresh();

            var humanPlayer = PlayerManager.Instance != null ? PlayerManager.Instance.Human : null;
            foreach (var (player, count) in survivors)
            {
                int ep = Mathf.Min(MaxPointsPerEvent, count * SurvivorPoints);
                if (humanPlayer != null && player == humanPlayer.Index)
                {
                    ProgressionManager.Instance?.AddPoints(ep);
                    NaturalEvents.Announce(Loc.F("Your animals lived through the {0}: hardship drives evolution (+{1} EP)", name, ep), impact ?? area[0]);
                }
                else AiPlayers.Instance?.AddPoints(player, ep);
            }
            if (humanWiped > 0)
                NaturalEvents.Announce(Loc.F("The {0} wiped out {1} of your groups", name, humanWiped), impact ?? area[0]);
            else if (humanLost > 0 && !survivors.ContainsKey(humanPlayer?.Index ?? -1))
                NaturalEvents.Announce(Loc.F("The {0} hit {1} of your groups", name, humanLost), impact ?? area[0]);
        }
    }
}
